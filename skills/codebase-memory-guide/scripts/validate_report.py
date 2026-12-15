#!/usr/bin/env python3
"""Phase 4 报告输出与 JSON 契约自检脚本。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SUMMARY_LINE_RE = re.compile(
    r"^Project:\s+.+\|\s+Scenario:\s+.+\|\s+P0:\s+\d+\s+\|\s+Coverage gaps:\s+\d+\s+\|\s+Actions:\s+\d+\s+\|\s+Generated:\s+.+$"
)
REQUIRED_JSON_KEYS = ("project", "scenario", "tier", "coverage_gaps", "counts", "findings", "next_steps")


def validate_markdown_report(path: Path, fmt: str) -> list[str]:
    """校验 Markdown 报告非空与末行 CBM-REVIEW-SUMMARY 契约。"""
    errors: list[str] = []
    if not path.exists() or not path.is_file():
        return [f"Report file does not exist: {path}"]

    text = path.read_text(encoding="utf-8", errors="replace").strip()
    if not text:
        return [f"Report file is empty: {path}"]

    non_empty = [line.strip() for line in text.splitlines() if line.strip()]
    if fmt in ("full", "summary"):
        if len(non_empty) < 2 or non_empty[-2] != "CBM-REVIEW-SUMMARY":
            errors.append("Missing 'CBM-REVIEW-SUMMARY' header on the second-to-last non-empty line.")
        elif not SUMMARY_LINE_RE.match(non_empty[-1]):
            errors.append(f"Invalid CBM-REVIEW-SUMMARY payload line: {non_empty[-1]}")

    if fmt == "handoff" and "CBM-REVIEW-SUMMARY" in text:
        errors.append("--format handoff must omit CBM-REVIEW-SUMMARY.")

    return errors


def validate_json_report(path: Path) -> list[str]:
    """校验伴随 JSON 输出的必需字段结构。"""
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Invalid JSON file {path}: {exc}"]

    if not isinstance(data, dict):
        return ["JSON root must be an object."]

    missing = [k for k in REQUIRED_JSON_KEYS if k not in data]
    if missing:
        errors.append(f"Missing required JSON keys: {', '.join(missing)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate codebase-memory-guide report output.")
    parser.add_argument("report", help="Path to generated Markdown report")
    parser.add_argument("--format", default="full", choices=("full", "summary", "handoff"), help="Report format")
    parser.add_argument("--json-file", default=None, help="Optional accompanying JSON file to validate")
    args = parser.parse_args()

    errors = validate_markdown_report(Path(args.report), args.format)
    if args.json_file:
        errors.extend(validate_json_report(Path(args.json_file)))

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(json.dumps({"valid": True, "report": args.report, "format": args.format}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
