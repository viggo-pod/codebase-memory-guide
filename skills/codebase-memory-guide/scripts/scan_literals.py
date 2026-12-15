#!/usr/bin/env python3
"""确定性字面量与覆盖率扫描脚本（辅助 coverage / doc-drift / security 场景）。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".next", "coverage"}
CODE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte",
    ".go", ".rs", ".java", ".kt", ".rb", ".php", ".sh", ".yaml", ".yml", ".json", ".toml", ".env",
}
UI_EXTS = {".css", ".scss", ".less", ".vue", ".svelte", ".tsx", ".jsx", ".html"}

PATTERNS = {
    "hardcoded_url": re.compile(
        r"https?://(?!localhost\b|127\.0\.0\.1\b|example\.com\b|www\.w3\.org\b|json-schema\.org\b|schemas\.openxmlformats\.org\b)[^\s'\"`<>]+"
    ),
    "hardcoded_localhost_port": re.compile(r"(?:localhost|127\.0\.0\.1|0\.0\.0\.0):\d{2,5}"),
    "env_lookup": re.compile(r"(?:os\.environ(?:\.get)?\(|os\.getenv\(|process\.env\.[A-Z0-9_]+|import\.meta\.env\.[A-Z0-9_]+)"),
    "mixed_i18n_keys": re.compile(r"\b(?:text_zh|text_en|label_zh|label_en|title_zh|title_en)\b"),
    "hardcoded_hex_color": re.compile(r"#[0-9a-fA-F]{3,8}\b"),
    "css_var_usage": re.compile(r"var\(--[a-zA-Z0-9_-]+\)"),
}
STRING_LITERAL_RE = re.compile(r"""(?:"[^"\n]{4,}"|'[^'\n]{4,}')""")
COMMENT_LINE_RE = re.compile(r"^(?://|#\s|/\*|\*)")
TEST_FILE_RE = re.compile(r"(?:\.(?:test|spec)\.[^.]+$|^test_.*\.py$|_test\.(?:py|go)$)", re.IGNORECASE)


def is_test_file(path: Path) -> bool:
    """判断是否为测试文件（默认跳过以降低覆盖率噪音）。"""
    return bool(TEST_FILE_RE.search(path.name)) or "tests" in path.parts[:-1] or "__tests__" in path.parts[:-1]


def is_binary_file(path: Path) -> bool:
    """通过 NUL 字节检测跳过二进制文件。"""
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" in chunk
    except OSError:
        return True


def scan_directory(target: Path, max_findings: int = 200, include_tests: bool = False) -> dict:
    """扫描目标目录中的字面量、环境变量与 UI token 覆盖指标，并统计字符串密集文件排行。"""
    counts = {key: 0 for key in PATTERNS}
    findings: list[dict] = []
    file_stats: dict[str, dict[str, int]] = {}
    scanned_files = 0
    skipped_binary = 0
    skipped_tests = 0
    ui_files = 0

    files_to_scan = [target] if target.is_file() else []
    if target.is_dir():
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in sorted(files):
                files_to_scan.append(Path(root) / name)

    for fpath in files_to_scan:
        ext = fpath.suffix.lower()
        is_env_file = fpath.name == ".env" or fpath.name.startswith(".env.")
        if ext not in CODE_EXTS and ext not in UI_EXTS and not is_env_file:
            continue
        if (not include_tests) and target.is_dir() and is_test_file(fpath):
            skipped_tests += 1
            continue
        if is_binary_file(fpath):
            skipped_binary += 1
            continue

        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        scanned_files += 1
        is_ui = ext in UI_EXTS
        if is_ui:
            ui_files += 1

        rel = str(fpath)
        file_hits = 0
        string_literals = 0
        for lineno, line in enumerate(text.splitlines(), start=1):
            stripped_line = line.lstrip()
            is_comment = bool(COMMENT_LINE_RE.match(stripped_line))
            is_css_token_def = stripped_line.startswith("--") and ":" in stripped_line
            if not is_comment:
                string_literals += len(STRING_LITERAL_RE.findall(line))
            for key, regex in PATTERNS.items():
                if key == "hardcoded_url" and is_comment:
                    continue
                if key in ("hardcoded_hex_color", "css_var_usage") and not is_ui:
                    continue
                if key == "hardcoded_hex_color" and is_css_token_def:
                    continue
                for match in regex.finditer(line):
                    counts[key] += 1
                    if key != "css_var_usage":
                        file_hits += 1
                        if len(findings) < max_findings:
                            findings.append({
                                "category": key,
                                "file": rel,
                                "line": lineno,
                                "snippet": match.group(0)[:120],
                            })

        if file_hits > 0 or string_literals > 0:
            file_stats[rel] = {"literal_findings": file_hits, "string_literals": string_literals}

    top_string_heavy_files = [
        {"file": fpath, **stats}
        for fpath, stats in sorted(
            file_stats.items(),
            key=lambda kv: (kv[1]["string_literals"] + kv[1]["literal_findings"] * 3, kv[1]["literal_findings"]),
            reverse=True,
        )[:10]
    ]

    return {
        "target": str(target),
        "scanned_files": scanned_files,
        "ui_files": ui_files,
        "skipped_binary": skipped_binary,
        "skipped_tests": skipped_tests,
        "counts": counts,
        "top_string_heavy_files": top_string_heavy_files,
        "findings": findings,
        "truncated": len(findings) >= max_findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic literal/env/UI coverage scanner.")
    parser.add_argument("target", help="File or directory to scan")
    parser.add_argument("--max-findings", type=int, default=200, help="Max findings to include")
    parser.add_argument("--include-tests", action="store_true", help="Include test files in literal scan")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: Target path does not exist: {args.target}", file=sys.stderr)
        return 2

    result = scan_directory(target, max_findings=max(1, args.max_findings), include_tests=args.include_tests)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
