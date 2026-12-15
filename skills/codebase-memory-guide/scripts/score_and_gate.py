#!/usr/bin/env python3
"""健康度评分与 CI 门禁退出码计算脚本（对应 md-review/scripts/score.py）。"""

from __future__ import annotations

import argparse
import json
import sys


def compute_score(p0: int, p1: int, p2: int, coverage_gaps: int, tier: str) -> dict:
    """根据 P0/P1/P2、覆盖盲区与 Tier 计算 0-100 健康分和风险等级。"""
    if min(p0, p1, p2, coverage_gaps) < 0:
        raise ValueError("Counts (p0, p1, p2, coverage_gaps) must be >= 0.")

    p0_penalty = p0 * 25
    p1_penalty = p1 * 8
    # 对低优先级 P2 设扣分上限 20，避免大量同类提示（如缺 disabled 防连点）将无 P0/P1 仓库压成 0 分
    p2_penalty = min(p2 * 2, 20)
    coverage_penalty = coverage_gaps * 5
    penalty = p0_penalty + p1_penalty + p2_penalty + coverage_penalty
    overall = max(0, min(100, 100 - penalty))

    if overall >= 90 and p0 == 0:
        grade = "Excellent"
    elif overall >= 75 and p0 == 0:
        grade = "Good"
    elif overall >= 60:
        grade = "Passing"
    else:
        grade = "Failing"

    if overall >= 80 and p0 == 0:
        risk = "Low"
    elif overall >= 60:
        risk = "Medium"
    elif overall >= 40:
        risk = "High"
    else:
        risk = "Critical"

    return {
        "overall": overall,
        "grade": grade,
        "risk": risk,
        "tier": tier,
        "counts": {"p0": p0, "p1": p1, "p2": p2, "coverage_gaps": coverage_gaps},
        "penalty_breakdown": {
            "p0_penalty": p0_penalty,
            "p1_penalty": p1_penalty,
            "p2_penalty": p2_penalty,
            "coverage_penalty": coverage_penalty,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute codebase inspection health score and CI gate.")
    parser.add_argument("--p0", type=int, required=True, help="P0 blocking findings count")
    parser.add_argument("--p1", type=int, default=0, help="P1 findings count")
    parser.add_argument("--p2", type=int, default=0, help="P2 findings count")
    parser.add_argument(
        "--coverage-gaps",
        type=int,
        default=0,
        help="Unresolved coverage gaps (0 if excluded paths were 100% verified locally; else 1 per unverified subtree/binary unit)",
    )
    parser.add_argument("--tier", default="verify", choices=("scout", "verify", "auditor"), help="Evidence tier")
    parser.add_argument("--pass-threshold", type=int, default=75, help="Solo gate pass threshold (0-100)")
    parser.add_argument("--fail-on-p0", action="store_true", help="Fail gate whenever P0 > 0")
    parser.add_argument("--solo", action="store_true", help="Return exit code 1 when gate fails")
    args = parser.parse_args()

    if not (0 <= args.pass_threshold <= 100):
        print(f"ERROR: --pass-threshold must be 0..100, got {args.pass_threshold}", file=sys.stderr)
        return 2

    try:
        res = compute_score(args.p0, args.p1, args.p2, args.coverage_gaps, args.tier)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    gate_passed = res["overall"] >= args.pass_threshold and not (args.fail_on_p0 and args.p0 > 0)
    res["pass_threshold"] = args.pass_threshold
    res["fail_on_p0"] = bool(args.fail_on_p0)
    res["gate_passed"] = gate_passed

    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.solo and not gate_passed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
