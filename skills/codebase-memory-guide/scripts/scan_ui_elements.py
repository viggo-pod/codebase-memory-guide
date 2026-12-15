#!/usr/bin/env python3
"""确定性 UI 交互入口与静态可见性/API/防连点信号扫描脚本（支持 HTML/JSX/TSX/Vue/Svelte）。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".next", "coverage"}
UI_MARKUP_EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}

TARGET_TAGS = {"button", "a", "link", "i", "img"}
INPUT_TAGS = {"input", "textarea", "select"}
INPUT_ROLE_RE = re.compile(r'\brole\s*=\s*["\'](?:textbox|combobox|searchbox|spinbutton)["\']', re.IGNORECASE)
LABEL_FOR_RE = re.compile(r'<label\b[^>]*\b(?:for|htmlFor)\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
ATTR_ID_RE = re.compile(r'\bid\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
PLACEHOLDER_VAL_RE = re.compile(r'\bplaceholder\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
INPUT_LABEL_ATTR_RE = re.compile(r'\b(?:aria-label|aria-labelledby|label|title)\s*=', re.IGNORECASE)
INPUT_BINDING_RE = re.compile(
    r'(?:\b(?:value|defaultValue|v-model|onChange|onInput|@input|@change|v-on:input|v-on:change|register)\b|\{\.\.\.)'
)
INPUT_CONSTRAINT_RE = re.compile(
    r'(?:\b(?:required|pattern|minLength|maxLength|min|max|rules|schema|aria-invalid|aria-errormessage|aria-describedby|error|helperText)\b|\btype\s*=\s*["\'](?:email|url|number|tel|date|datetime-local|password)["\'])',
    re.IGNORECASE,
)
FINITE_SET_HINT_RE = re.compile(
    r'\b(?:currency|timezone|time_zone|locale|country|language|region)\b',
    re.IGNORECASE,
)
NAME_LIKE_ATTR_RE = re.compile(r'\b(?:name|id|v-model|formControlName)\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
INPUT_TYPE_RE = re.compile(r'\btype\s*=\s*["\']([A-Za-z-]+)["\']', re.IGNORECASE)
ACTION_INPUT_TYPES = {"submit", "button", "reset", "image"}
CHOICE_INPUT_TYPES = {"checkbox", "radio", "file", "range", "color"}
SAMPLE_PLACEHOLDER_RE = re.compile(
    r'(?:\be\.g\.|\bexample\b|\bUSD\b|\bEUR\b|\bCNY\b|\bUTC\b|Asia/|America/|en-US|zh-CN)',
    re.IGNORECASE,
)
HIDDEN_INPUT_TYPE_RE = re.compile(r'\btype\s*=\s*["\']hidden["\']', re.IGNORECASE)
HANDLER_RE = re.compile(r"(?:\bon[A-Z][a-zA-Z0-9_]*|@[a-zA-Z0-9_.-]+|v-on:[a-zA-Z0-9_.-]+|addEventListener)")
SUBMIT_OR_ASCHILD_RE = re.compile(r"(?:\btype\s*=\s*[\"']submit[\"']|\basChild\b)")
NOOP_HANDLER_RE = re.compile(r"(?:=>\s*\{\s*\}|javascript:\s*void\(0\)|href\s*=\s*[\"']#[\"'])", re.IGNORECASE)
HIDDEN_OR_DISABLED_RE = re.compile(
    r"(?:\bdisabled\b(?!\s*=\s*\{)|\bhidden\b|aria-hidden\s*=\s*[\"']true[\"']|display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0\b|pointer-events\s*:\s*none|sr-only)",
    re.IGNORECASE,
)
DYNAMIC_DISABLED_RE = re.compile(r"\bdisabled\s*=\s*\{")
CONDITIONAL_RE = re.compile(r"(?:\bv-if\b|\bv-show\b|\{#if\b|\?\s*<|&&\s*<)")
API_CALL_RE = re.compile(r"(?:\bfetch\s*\(|\baxios\.|\brequest\s*\(|/api/|\buseMutation\b|\buseQuery\b|ApiGateway\.)")
POTENTIAL_BUG_RE = re.compile(r"(?:catch\s*(?:\([^)]*\))?\s*\{\s*\}|\bTODO\b|\bFIXME\b|console\.error\([^)]*\)\s*;?\s*\})")
HANDLERS_NAME_RE = re.compile(
    r"(?:onClick|@click|v-on:click|onSubmit|@submit)\s*=\s*\{?\s*(?:\([^)]*\)\s*=>\s*(?:void\s+)?)?([A-Za-z_][A-Za-z0-9_.]*)"
)


def is_binary_file(path: Path) -> bool:
    """检测 NUL 字节，安全跳过二进制文件。"""
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(4096)
    except OSError:
        return True


def _strip_quoted_strings(line: str) -> str:
    """移除单行引号字符串，降低花括号深度计数的误判。"""
    return re.sub(r"""(?:"[^"\\]*(?:\\.[^"\\]*)*"|'[^'\\]*(?:\\.[^'\\]*)*')""", "", line)


def collect_function_bodies(text: str) -> tuple[dict[str, str], set[str]]:
    """按花括号深度提取同文件函数体与 async 函数集合，避免跨函数串扰。"""
    bodies: dict[str, str] = {}
    async_fns: set[str] = set()
    lines = text.splitlines()
    fn_re = re.compile(r"(async\s+)?(?:function\s+([A-Za-z_][A-Za-z0-9_]*)|const\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(async\s*)?\()")
    for idx, line in enumerate(lines):
        m = fn_re.search(line)
        if not m:
            continue
        is_async = bool(m.group(1) or m.group(4))
        name = m.group(2) or m.group(3)
        if not name:
            continue
        if is_async:
            async_fns.add(name)
        depth = 0
        started = False
        collected: list[str] = []
        for sub in lines[idx : min(len(lines), idx + 150)]:
            collected.append(sub)
            cleaned = _strip_quoted_strings(sub)
            opens = cleaned.count("{")
            closes = cleaned.count("}")
            if opens > 0:
                started = True
            depth += opens - closes
            if started and depth <= 0:
                break
        bodies[name] = "\n".join(collected)
    return bodies, async_fns


def has_enclosing_label(lines: list[str], lineno: int) -> bool:
    """判断当前元素是否处于跨行包裹式 <label>...</label> 内部。"""
    idx = lineno - 1
    current = lines[idx] if 0 <= idx < len(lines) else ""
    if "<label" in current.lower():
        return True
    before = "\n".join(lines[max(0, idx - 6) : idx]).lower()
    last_open = before.rfind("<label")
    if last_open == -1:
        return False
    # 若前面最近一个 <label 在其后没有闭合 </label>，则当前元素仍在 label 包裹内
    last_close = before.rfind("</label")
    if last_close > last_open:
        return False
    after = "\n".join(lines[idx : min(len(lines), idx + 6)]).lower()
    return "</label" in after


def has_multiline_conditional(lines: list[str], lineno: int) -> bool:
    """检查当前行及其前 3 行开括号内是否存在条件渲染信号。"""
    idx = lineno - 1
    if 0 <= idx < len(lines) and CONDITIONAL_RE.search(lines[idx]):
        return True
    before = "\n".join(lines[max(0, idx - 3) : idx])
    return bool(re.search(r"(?:\bv-if\b|\bv-show\b|\{#if\b|&&\s*\($|\?\s*\($)", before.rstrip(), re.MULTILINE))


def extract_opening_tags(text: str) -> tuple[list[tuple[int, str, str]], list[tuple[int, str, str]]]:
    """词法级扫描开标签，正确跳过 JSX `{...}`、引号与 `=>` 中的 `>`。"""
    trigger_results: list[tuple[int, str, str]] = []
    input_results: list[tuple[int, str, str]] = []
    tag_start_re = re.compile(r"<([A-Za-z][A-Za-z0-9_-]*)(?=[\s/>])")
    n = len(text)
    pos = 0

    while pos < n:
        m = tag_start_re.search(text, pos)
        if not m:
            break
        raw_tag = m.group(1)
        i = m.end()
        brace_depth = 0
        quote: str | None = None

        while i < n:
            ch = text[i]
            if quote is not None:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == quote:
                    quote = None
                i += 1
                continue

            if ch in ('"', "'", "`"):
                quote = ch
            elif ch == "{":
                brace_depth += 1
            elif ch == "}" and brace_depth > 0:
                brace_depth -= 1
            elif ch == ">" and brace_depth == 0:
                attrs = text[m.end() : i]
                lower = raw_tag.lower()
                is_trigger = lower in TARGET_TAGS or bool(re.search(r'\brole\s*=\s*["\']button["\']', attrs, re.IGNORECASE))
                is_input = lower in INPUT_TAGS or bool(INPUT_ROLE_RE.search(attrs))
                if is_trigger or is_input:
                    lineno = text.count("\n", 0, m.start()) + 1
                    if is_trigger:
                        trigger_results.append((lineno, raw_tag, attrs))
                    if is_input:
                        input_results.append((lineno, raw_tag, attrs))
                i += 1
                break
            i += 1
        pos = max(m.end(), i)
    return trigger_results, input_results


def classify_element(
    raw_tag: str,
    attrs: str,
    is_conditional: bool,
    fn_bodies: dict[str, str],
    async_fns: set[str],
) -> dict:
    """依据静态源码信号对交互入口进行近似分类。"""
    lower_tag = raw_tag.lower()
    is_link_tag = lower_tag in ("a", "link")
    has_link_target = is_link_tag and ("href=" in attrs.lower() or "to=" in attrs.lower())
    has_submit_or_aschild = lower_tag == "button" and bool(SUBMIT_OR_ASCHILD_RE.search(attrs))
    has_handler = bool(HANDLER_RE.search(attrs)) or has_link_target or has_submit_or_aschild
    is_noop = bool(NOOP_HANDLER_RE.search(attrs))
    is_static_hidden = bool(HIDDEN_OR_DISABLED_RE.search(attrs))
    has_dynamic_disabled = bool(DYNAMIC_DISABLED_RE.search(attrs))

    handler_name = None
    hm = HANDLERS_NAME_RE.search(attrs)
    if hm:
        candidate = hm.group(1).split(".")[-1]
        if candidate not in ("void", "async", "return"):
            handler_name = candidate

    handler_body = fn_bodies.get(handler_name or "", "") + "\n" + attrs
    has_api = bool(API_CALL_RE.search(handler_body))
    is_async_action = (
        (handler_name in async_fns)
        or ("async " in attrs)
        or has_api
    )
    async_guard_missing = bool(
        lower_tag == "button"
        and has_handler
        and not is_noop
        and is_async_action
        and not has_dynamic_disabled
        and not is_static_hidden
    )
    non_button_async_action = bool(
        lower_tag != "button"
        and has_handler
        and not is_noop
        and is_async_action
    )
    has_bug_signal = bool(POTENTIAL_BUG_RE.search(handler_body)) or is_noop

    if not has_handler or is_noop:
        if is_static_hidden:
            category = "no_interaction_hidden_or_disabled"
        elif is_conditional:
            category = "no_interaction_conditional"
        else:
            category = "no_interaction_visible_static"
    else:
        if has_bug_signal:
            category = "interactive_potential_bug"
        elif has_api:
            category = "interactive_with_api_ref"
        else:
            category = "interactive_no_api_ref"

    return {
        "tag": raw_tag,
        "has_handler": has_handler and not is_noop,
        "handler_name": handler_name,
        "category": category,
        "async_guard_missing": async_guard_missing,
        "non_button_async_action": non_button_async_action,
        "a11y_missing_label": (
            lower_tag in ("i", "img")
            and has_handler
            and "aria-label" not in attrs.lower()
            and "alt=" not in attrs.lower()
        ),
    }


def classify_form_control(
    raw_tag: str,
    attrs: str,
    has_inline_label: bool,
    label_for_ids: set[str],
) -> dict:
    """依据静态源码信号对表单输入控件（input/textarea/select）进行分类与缺口检测。"""
    lower_tag = raw_tag.lower()
    type_match = INPUT_TYPE_RE.search(attrs)
    input_type = type_match.group(1).lower() if (type_match and lower_tag == "input") else None
    if input_type in ACTION_INPUT_TYPES:
        return {
            "tag": raw_tag,
            "category": "non_text_control",
            "has_binding": False,
            "has_constraint": False,
            "missing_accessible_label": False,
            "placeholder_only_label": False,
            "finite_set_select_candidate": False,
            "validation_or_error_gap": False,
        }
    is_choice_input = input_type in CHOICE_INPUT_TYPES
    is_hidden_or_disabled = bool(
        HIDDEN_INPUT_TYPE_RE.search(attrs)
        or HIDDEN_OR_DISABLED_RE.search(attrs)
        or re.search(r'\breadOnly\b|\breadonly\b', attrs)
    )
    id_match = ATTR_ID_RE.search(attrs)
    elem_id = id_match.group(1) if id_match else None
    has_for_label = bool(elem_id and elem_id in label_for_ids)
    has_label = bool(INPUT_LABEL_ATTR_RE.search(attrs)) or has_for_label or has_inline_label

    ph_match = PLACEHOLDER_VAL_RE.search(attrs)
    placeholder_text = ph_match.group(1) if ph_match else None
    has_binding = bool(INPUT_BINDING_RE.search(attrs))
    has_constraint = (lower_tag == "select") or bool(INPUT_CONSTRAINT_RE.search(attrs))

    missing_accessible_label = (not is_hidden_or_disabled) and (not has_label)
    placeholder_only_label = bool(missing_accessible_label and placeholder_text)
    finite_set_select_candidate = bool(
        lower_tag != "select"
        and not HIDDEN_INPUT_TYPE_RE.search(attrs)
        and (
            bool(FINITE_SET_HINT_RE.search(" ".join(NAME_LIKE_ATTR_RE.findall(attrs))))
            or bool(placeholder_text and SAMPLE_PLACEHOLDER_RE.search(placeholder_text))
        )
    )
    validation_or_error_gap = bool(
        (not is_hidden_or_disabled)
        and lower_tag in ("input", "textarea")
        and (not is_choice_input)
        and (not has_constraint)
    )

    if is_hidden_or_disabled:
        category = "hidden_or_disabled"
    elif not has_binding:
        category = "uncontrolled_or_unbound"
    elif has_constraint:
        category = "bound_with_constraints"
    else:
        category = "bound_no_validation"

    return {
        "tag": raw_tag,
        "category": category,
        "has_binding": has_binding,
        "has_constraint": has_constraint,
        "missing_accessible_label": missing_accessible_label,
        "placeholder_only_label": placeholder_only_label,
        "finite_set_select_candidate": finite_set_select_candidate,
        "validation_or_error_gap": validation_or_error_gap,
    }


def scan_ui_target(
    target: Path,
    max_elements: int = 300,
    include_inputs: bool = False,
    inputs_only: bool = False,
) -> dict:
    """扫描目标目录中的前端交互标签（以及可选表单输入控件）并统计静态覆盖率。"""
    categories = {
        "no_interaction_hidden_or_disabled": 0,
        "no_interaction_conditional": 0,
        "no_interaction_visible_static": 0,
        "interactive_with_api_ref": 0,
        "interactive_no_api_ref": 0,
        "interactive_potential_bug": 0,
    }
    form_categories = {
        "hidden_or_disabled": 0,
        "uncontrolled_or_unbound": 0,
        "bound_no_validation": 0,
        "bound_with_constraints": 0,
        "non_text_control": 0,
    }
    elements: list[dict] = []
    form_elements: list[dict] = []
    scanned_files = 0
    a11y_gaps = 0
    async_guard_gaps = 0
    non_button_async_gaps = 0
    detected_input_tags = 0
    input_missing_label_gaps = 0
    input_placeholder_only_gaps = 0
    input_finite_set_candidates = 0
    input_validation_gaps = 0

    files_to_scan = [target] if target.is_file() else []
    if target.is_dir():
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in sorted(files):
                files_to_scan.append(Path(root) / name)

    emit_form = include_inputs or inputs_only

    for fpath in files_to_scan:
        if fpath.suffix.lower() not in UI_MARKUP_EXTS or fpath.name.endswith((".test.tsx", ".test.jsx", ".spec.tsx", ".spec.jsx")) or is_binary_file(fpath):
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        scanned_files += 1
        fn_bodies, async_fns = collect_function_bodies(text)
        lines = text.splitlines()
        label_for_ids = {m.group(1) for m in LABEL_FOR_RE.finditer(text)} if emit_form else set()
        trigger_tags, input_tags = extract_opening_tags(text)
        detected_input_tags += len(input_tags)

        if not inputs_only:
            for lineno, raw_tag, attrs in trigger_tags:
                info = classify_element(
                    raw_tag,
                    attrs,
                    has_multiline_conditional(lines, lineno),
                    fn_bodies,
                    async_fns,
                )
                categories[info["category"]] += 1
                if info["a11y_missing_label"]:
                    a11y_gaps += 1
                if info["async_guard_missing"]:
                    async_guard_gaps += 1
                if info["non_button_async_action"]:
                    non_button_async_gaps += 1
                if len(elements) < max_elements:
                    elements.append({"file": str(fpath), "line": lineno, **info})

        if emit_form:
            for lineno, raw_tag, attrs in input_tags:
                finfo = classify_form_control(
                    raw_tag,
                    attrs,
                    has_enclosing_label(lines, lineno),
                    label_for_ids,
                )
                form_categories[finfo["category"]] += 1
                if finfo["missing_accessible_label"]:
                    input_missing_label_gaps += 1
                if finfo["placeholder_only_label"]:
                    input_placeholder_only_gaps += 1
                if finfo["finite_set_select_candidate"]:
                    input_finite_set_candidates += 1
                if finfo["validation_or_error_gap"]:
                    input_validation_gaps += 1
                if len(form_elements) < max_elements:
                    form_elements.append({"file": str(fpath), "line": lineno, **finfo})

    total = sum(categories.values())
    interactive_total = (
        categories["interactive_with_api_ref"]
        + categories["interactive_no_api_ref"]
        + categories["interactive_potential_bug"]
    )
    payload: dict = {
        "target": str(target),
        "scanned_files": scanned_files,
        "total_elements": total,
        "interactive_total": interactive_total,
        "interactive_rate": round(interactive_total / total, 4) if total else 0.0,
        "a11y_label_gaps": a11y_gaps,
        "async_guard_missing_gaps": async_guard_gaps,
        "non_button_async_gaps": non_button_async_gaps,
        "categories": categories,
        "elements": elements,
        "detected_input_tags": detected_input_tags,
        "runtime_verification_required": True,
        "static_limitations": [
            "CSS computed occlusion/overlap (z-index, overflow, getBoundingClientRect) requires browser runtime QA.",
            "Conditional visibility evaluation, schema resolver validation, and live HTTP 2xx/4xx/timeout API responses require browser/E2E verification.",
        ],
    }
    if emit_form:
        total_inputs = sum(form_categories.values())
        interactive_inputs = total_inputs - form_categories["hidden_or_disabled"] - form_categories["non_text_control"]
        payload["form_controls"] = {
            "total_inputs": total_inputs,
            "interactive_inputs": interactive_inputs,
            "accessible_label_coverage": round((interactive_inputs - input_missing_label_gaps) / interactive_inputs, 4) if interactive_inputs else 1.0,
            "missing_label_gaps": input_missing_label_gaps,
            "placeholder_only_gaps": input_placeholder_only_gaps,
            "finite_set_select_candidates": input_finite_set_candidates,
            "validation_or_error_gaps": input_validation_gaps,
            "categories": form_categories,
            "elements": form_elements,
        }
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Static UI interactive element & form-control coverage scanner.")
    parser.add_argument("target", help="Frontend file or directory to scan")
    parser.add_argument("--max-elements", type=int, default=300, help="Max element entries to emit")
    parser.add_argument("--include-inputs", action="store_true", help="Include <input>/<textarea>/<select> form-control scan")
    parser.add_argument("--inputs-only", action="store_true", help="Scan form inputs only (omit button/a/link/i/img elements)")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: Target path does not exist: {args.target}", file=sys.stderr)
        return 2

    result = scan_ui_target(
        target,
        max_elements=max(1, args.max_elements),
        include_inputs=args.include_inputs,
        inputs_only=args.inputs_only,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
