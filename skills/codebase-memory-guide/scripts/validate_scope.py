#!/usr/bin/env python3
"""Phase 0 入参、场景与作用域校验门禁（对应 md-review/scripts/validate_path.py）。"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

VALID_SCENARIOS = (
    "scout",
    "trace",
    "impact",
    "arch",
    "audit",
    "pattern",
    "coverage",
    "security",
    "test-gap",
    "doc-drift",
)
VALID_TIERS = ("scout", "verify", "auditor")
VALID_FORMATS = ("full", "summary", "handoff")
FULL_SUITE_SCENARIOS = ("arch", "audit", "pattern", "coverage", "security", "test-gap", "doc-drift")
DEFAULT_SCENARIO_TIERS = {
    "scout": "scout",
    "trace": "verify",
    "impact": "verify",
    "arch": "auditor",
    "audit": "auditor",
    "pattern": "verify",
    "coverage": "verify",
    "security": "verify",
    "test-gap": "verify",
    "doc-drift": "verify",
}
TIER_RANK = {"scout": 1, "verify": 2, "auditor": 3}


def parse_scenarios(raw: str) -> list[str]:
    """解析单个、逗号分隔或 full/all 场景别名。"""
    token = raw.strip().lower()
    if not token:
        raise ValueError("Empty scenario value.")
    if token in ("full", "all"):
        return list(FULL_SUITE_SCENARIOS)

    items = [part.strip().lower() for part in token.split(",") if part.strip()]
    if not items:
        raise ValueError("No valid scenarios provided.")

    expanded: list[str] = []
    for item in items:
        if item in ("full", "all"):
            expanded.extend(FULL_SUITE_SCENARIOS)
        else:
            expanded.append(item)

    invalid = [item for item in expanded if item not in VALID_SCENARIOS]
    if invalid:
        valid_list = ", ".join(VALID_SCENARIOS)
        raise ValueError(
            f"Invalid scenario(s): {', '.join(invalid)}. Valid scenarios: {valid_list} (or 'full'/'all')."
        )
    # 保持顺序去重
    return list(dict.fromkeys(expanded))


def resolve_default_tier(scenarios: list[str]) -> str:
    """未显式指定 --tier 时，取所选场景中的最高默认 Evidence Tier。"""
    return max((DEFAULT_SCENARIO_TIERS[s] for s in scenarios), key=lambda t: TIER_RANK[t])


def validate_args(args: argparse.Namespace) -> dict:
    """校验所有 CLI 参数与本地路径约束，失败抛出 ValueError。"""
    scenarios = parse_scenarios(args.scenario)

    raw_tier = args.tier.strip().lower() if args.tier else resolve_default_tier(scenarios)
    tier = raw_tier
    if tier not in VALID_TIERS:
        raise ValueError(f"Invalid --tier '{args.tier}'. Valid values: {', '.join(VALID_TIERS)}.")

    fmt = args.format.strip().lower()
    if fmt not in VALID_FORMATS:
        raise ValueError(f"Invalid --format '{args.format}'. Valid values: {', '.join(VALID_FORMATS)}.")

    if not (0 <= args.pass_threshold <= 100):
        raise ValueError(f"Invalid --pass-threshold {args.pass_threshold}. Must be between 0 and 100.")

    repo_root = Path(args.repo).resolve()
    if not repo_root.exists() or not repo_root.is_dir():
        raise ValueError(f"Repository root does not exist or is not a directory: {args.repo}")

    scope_path = None
    if args.scope:
        candidate = (repo_root / args.scope).resolve() if not os.path.isabs(args.scope) else Path(args.scope).resolve()
        if not candidate.exists():
            raise ValueError(f"--scope target does not exist: {args.scope}")
        if not candidate.is_relative_to(repo_root):
            raise ValueError(f"--scope target escapes repository root: {args.scope}")
        scope_path = str(candidate)

    output_path = None
    if args.output:
        out_p = Path(args.output)
        parent = out_p.parent if out_p.parent != Path("") else Path(".")
        if not parent.exists():
            raise ValueError(f"--output parent directory does not exist: {parent}")
        if out_p.exists() and out_p.is_dir():
            raise ValueError(f"--output points to a directory, expected a file path: {args.output}")
        output_path = str(out_p)

    return {
        "valid": True,
        "repo": str(repo_root),
        "scenarios": scenarios,
        "is_multi_scenario": len(scenarios) > 1,
        "tier": tier,
        "format": fmt,
        "scope": args.scope,
        "resolved_scope": scope_path,
        "output": output_path,
        "solo": bool(args.solo),
        "parallel": bool(args.parallel or len(scenarios) > 1),
        "pass_threshold": args.pass_threshold,
        "fail_on_p0": bool(args.fail_on_p0),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate codebase-memory-guide invocation arguments.")
    parser.add_argument("--scenario", required=True, help="Scenario name, comma-separated list, or full/all")
    parser.add_argument("--repo", default=".", help="Repository root path (default: .)")
    parser.add_argument("--scope", default=None, help="Optional subdirectory or file scope")
    parser.add_argument("--tier", default=None, help="Evidence tier override: scout|verify|auditor")
    parser.add_argument("--format", default="full", help="Output format: full|summary|handoff")
    parser.add_argument("--output", default=None, help="Optional report output file path")
    parser.add_argument("--solo", action="store_true", help="Non-interactive mode (skip plan approval)")
    parser.add_argument("--parallel", action="store_true", help="Enable concurrent subagent execution")
    parser.add_argument("--pass-threshold", type=int, default=75, help="CI gate pass threshold (0-100)")
    parser.add_argument("--fail-on-p0", action="store_true", help="Fail gate when P0 > 0")
    args = parser.parse_args()

    try:
        result = validate_args(args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
