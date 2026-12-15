#!/usr/bin/env python3
"""Phase 0 本地前置探针：检测 codebase-memory-mcp 配置与仓库最新代码时间戳。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}


def run_git(repo: Path, args: list[str]) -> tuple[int, str]:
    """在目标仓库目录执行只读 git 命令（保留行首空格以兼容 porcelain 格式）。"""
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )
    return proc.returncode, proc.stdout.rstrip("\r\n")


def parse_iso(ts: str) -> datetime | None:
    """解析 ISO-8601 时间戳（兼容 Z 后缀）。"""
    if not ts:
        return None
    normalized = ts.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def detect_mcp_config(repo: Path) -> dict:
    """向上回溯工作区父目录 .mcp.json/.vscode 与常见宿主客户端配置，检测 codebase-memory-mcp 声明。"""
    candidates: list[Path] = []
    for d in (repo, *repo.parents):
        candidates.append(d / ".mcp.json")
        candidates.append(d / ".vscode" / "mcp.json")
    candidates.extend([
        Path.home() / ".mcp.json",
        Path.home() / ".claude.json",
        Path.home() / ".claude" / "settings.json",
        Path.home() / ".cursor" / "mcp.json",
        Path.home() / ".codex" / "config.toml",
        Path.home() / ".config" / "antigravity" / "mcp_config.json",
        Path.home() / ".gemini" / "antigravity" / "mcp_config.json",
        Path.home() / ".config" / "gemini-multi" / "profiles" / "4" / ".gemini" / "antigravity-cli" / "mcp_config.json",
    ])
    candidates.extend(
        sorted((Path.home() / ".config" / "gemini-multi" / "profiles").glob("*/.gemini/antigravity-cli/mcp_config.json"))
    )

    seen: set[Path] = set()
    found_in: list[str] = []
    for cfg in candidates:
        if cfg in seen:
            continue
        seen.add(cfg)
        if not cfg.is_file():
            continue
        try:
            text = cfg.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "codebase-memory-mcp" in text:
            found_in.append(str(cfg))

    return {
        "configured": len(found_in) > 0,
        "config_paths": found_in,
    }


def collect_repo_freshness(repo: Path, exclude_dirs: list[str] | None = None) -> dict:
    """采集 Git HEAD、最新 commit 时间与未提交文件最大 mtime（支持排除未索引目录）。"""
    excludes = [p.strip().strip("/") for p in (exclude_dirs or []) if p.strip()]

    def is_excluded(rel_path: str) -> bool:
        norm = rel_path.strip().lstrip("./")
        return any(norm == ex or norm.startswith(ex + "/") for ex in excludes)

    rc, is_git = run_git(repo, ["rev-parse", "--is-inside-work-tree"])
    if rc == 0 and is_git == "true":
        _, head_sha = run_git(repo, ["rev-parse", "--short", "HEAD"])
        _, commit_iso = run_git(repo, ["log", "-1", "--format=%cI"])
        _, porcelain = run_git(repo, ["status", "--porcelain", "-uall"])

        dirty_files: list[str] = []
        skipped_dirty_files: list[str] = []
        latest_dirty_dt: datetime | None = None
        for line in porcelain.splitlines():
            if len(line) < 4:
                continue
            rel = line[3:].strip().strip('"')
            if " -> " in rel:
                rel = rel.split(" -> ", 1)[1].strip()
            if is_excluded(rel):
                skipped_dirty_files.append(rel)
                continue
            dirty_files.append(rel)
            fpath = repo / rel
            if fpath.exists():
                try:
                    mtime = datetime.fromtimestamp(fpath.stat().st_mtime, tz=timezone.utc)
                    if latest_dirty_dt is None or mtime > latest_dirty_dt:
                        latest_dirty_dt = mtime
                except OSError:
                    pass

        commit_dt = parse_iso(commit_iso)
        candidates = [dt for dt in (commit_dt, latest_dirty_dt) if dt is not None]
        repo_latest_dt = max(candidates) if candidates else None

        return {
            "is_git": True,
            "head_sha": head_sha or None,
            "latest_commit_at": commit_dt.isoformat() if commit_dt else None,
            "dirty_file_count": len(dirty_files),
            "skipped_dirty_count": len(skipped_dirty_files),
            "latest_dirty_mtime": latest_dirty_dt.isoformat() if latest_dirty_dt else None,
            "repo_latest_at": repo_latest_dt.isoformat() if repo_latest_dt else None,
        }

    # 非 Git 目录兜底：扫描最近修改的文件 mtime（同样尊重 --exclude-dir）
    latest_dt: datetime | None = None
    skipped_non_git = 0
    for root, dirs, files in os.walk(repo):
        rel_root = Path(root).relative_to(repo).as_posix()
        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRS and not is_excluded(d if rel_root == "." else f"{rel_root}/{d}")
        ]
        for name in files:
            rel_file = name if rel_root == "." else f"{rel_root}/{name}"
            if is_excluded(rel_file):
                skipped_non_git += 1
                continue
            fpath = Path(root) / name
            try:
                mtime = datetime.fromtimestamp(fpath.stat().st_mtime, tz=timezone.utc)
                if latest_dt is None or mtime > latest_dt:
                    latest_dt = mtime
            except OSError:
                continue

    return {
        "is_git": False,
        "head_sha": None,
        "latest_commit_at": None,
        "dirty_file_count": 0,
        "skipped_dirty_count": skipped_non_git,
        "latest_dirty_mtime": None,
        "repo_latest_at": latest_dt.isoformat() if latest_dt else None,
    }


def evaluate_index_freshness(repo_latest_at: str | None, indexed_at: str | None, watch: bool) -> dict:
    """比对索引时间与仓库最新时间，判定 fresh / stale / unknown。"""
    if not indexed_at:
        return {"freshness": "unknown", "needs_refresh": False, "reason": "indexed_at not provided"}

    idx_dt = parse_iso(indexed_at)
    repo_dt = parse_iso(repo_latest_at) if repo_latest_at else None
    if idx_dt is None:
        return {"freshness": "unknown", "needs_refresh": False, "reason": f"invalid indexed_at: {indexed_at}"}
    if repo_dt is None:
        return {"freshness": "fresh", "needs_refresh": False, "reason": "no newer repo timestamp found"}

    if idx_dt >= repo_dt:
        return {"freshness": "fresh", "needs_refresh": False, "reason": "index is up-to-date"}
    if watch:
        return {
            "freshness": "possibly_stale_watch_active",
            "needs_refresh": False,
            "reason": "indexed_at lags repo_latest_at, verify watcher caught latest changes",
        }
    return {
        "freshness": "stale",
        "needs_refresh": True,
        "reason": f"indexed_at ({idx_dt.isoformat()}) < repo_latest_at ({repo_dt.isoformat()}) and watch=false",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight check for codebase-memory-mcp & repo freshness.")
    parser.add_argument("--repo", default=".", help="Repository root path (default: .)")
    parser.add_argument("--indexed-at", default=None, help="Optional ISO-8601 indexed_at from index_status")
    parser.add_argument("--watch", default="false", choices=("true", "false"), help="Watcher state from index_status")
    parser.add_argument("--exclude-dir", action="append", default=[], help="Relative directory prefix to exclude from dirty freshness checks")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.exists() or not repo.is_dir():
        print(f"ERROR: Repository root does not exist or is not a directory: {args.repo}", file=sys.stderr)
        return 2

    mcp = detect_mcp_config(repo)
    repo_info = collect_repo_freshness(repo, exclude_dirs=args.exclude_dir)
    freshness = evaluate_index_freshness(
        repo_info["repo_latest_at"],
        args.indexed_at,
        watch=(args.watch == "true"),
    )

    payload = {
        "repo": str(repo),
        "mcp": mcp,
        "git_and_fs": repo_info,
        "index_check": freshness,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
