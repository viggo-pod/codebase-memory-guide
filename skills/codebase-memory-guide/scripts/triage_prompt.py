#!/usr/bin/env python3
"""Phase 0 自然语言 prompt 确定性初筛（仅给出路由提示，语义体检仍由 Agent 完成）。"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_scope import parse_scenarios  # noqa: E402

DOC_TERMS_RE = re.compile(r"(?:readme|\badr\b|\bprd\b|\.md\b|文档|document|\bapi\s*doc)", re.IGNORECASE)
QUALITY_TERMS_RE = re.compile(
    r"(?:逻辑|漏洞|章节|格式|完整|质量|冗余|排版|可读性|拼写|错别字|completeness|structure|lint|proofread|typo|readability|clarity)",
    re.IGNORECASE,
)
CODE_COMPARE_RE = re.compile(
    r"(?:代码|对照|一致|漂移|模块|路由|端口|符号|后端|前端|接口|字段|\bcode\b|drift|symbol|route|endpoint|\bport\b|\bdto\b|\bschema\b)",
    re.IGNORECASE,
)
PATH_LIKE_RE = re.compile(r"[\w.-]+/[\w./-]*")
VALUE_FLAGS = {"--scope", "--tier", "--format", "--output", "--pass-threshold"}


def _first_positional(tokens: list[str]) -> str:
    """提取首个位置参数，正确跳过带值 flag（如 --scope src/）与布尔 flag。"""
    skip_next = False
    for tok in tokens:
        if skip_next:
            skip_next = False
            continue
        if tok in VALUE_FLAGS:
            skip_next = True
            continue
        if tok.startswith("--"):
            continue
        return tok
    return ""


def triage(prompt: str) -> dict:
    try:
        tokens = shlex.split(prompt)
    except ValueError:
        tokens = prompt.split()
    tokens = [t for t in tokens if not t.startswith("/codebase-memory-guide")]
    has_scope = "--scope" in tokens or any(t.startswith("--scope=") for t in tokens) or bool(PATH_LIKE_RE.search(prompt))
    first = _first_positional(tokens)

    scenarios: list[str] = []
    try:
        scenarios = parse_scenarios(first) if first else []
    except ValueError:
        scenarios = []

    is_solo = "--solo" in tokens
    if scenarios:
        route = "explicit_cli"
    elif DOC_TERMS_RE.search(prompt) and QUALITY_TERMS_RE.search(prompt) and not CODE_COMPARE_RE.search(prompt):
        route = "md_review"
    else:
        route = "agent_triage"
    return {
        "route": route,
        "scenarios": scenarios,
        "has_scope": has_scope,
        "solo": is_solo,
        "solo_missing_scenario": bool(is_solo and route != "explicit_cli"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Phase 0 prompt pre-triage (routing hint only).")
    parser.add_argument("--prompt", required=True, help="Raw user prompt (including flags)")
    args = parser.parse_args()
    if not args.prompt.strip():
        print("ERROR: empty prompt", file=sys.stderr)
        return 2
    print(json.dumps(triage(args.prompt), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
