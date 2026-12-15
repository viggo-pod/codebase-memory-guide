# Codebase Memory Report (<scenario>)

> Template for `arch`, `audit`, `pattern`, `coverage`, `security`, `test-gap`, and `doc-drift` scenarios. Keep all findings read-only and place every modification, refactor, or directory move in **Next Steps**. When `json` is requested, emit `{project, scenario, tier, coverage_gaps, counts, findings[], next_steps[]}`.

## Scope & Index Verification

- **Project**: `<project_name>` | **Scope**: `<--scope or full repo>` | **Tier**: `Scout | Verify | Auditor | Hybrid`
- **Index Status**: `<freshness / indexed_at>` (`index_status` verified; no redundant re-index)
- **Coverage Status** (`check_index_coverage`): `no_recorded_issue` / `resolved_locally` (`--coverage-gaps 0` once 100% locally verified) / unresolved gaps: `<paths or none>`

## Executive Summary

2-4 sentences summarizing structural health, top risk areas, and confirmed vs. provisional findings.

## Findings

| # | Severity | Category | Location (`file:line`) | Symbol / Target | Graph / Scan Signal | Source Verification |
|---|---|---|---|---|---|---|
| 1 | P1 | Dead Code | `src/foo.py:42` | `legacy_handler` | `in=0`, `exported=false`, `lines=42` | Verified via `get_code_snippet` (no FFI/CLI/override entry) |

> Categories by scenario:
> - `audit`: Dead Code, Isolated Node, Dangling Ref, Bloated/Complex, Callback-Nesting Candidate, Tiny Function, Similar Clone
> - `arch`: Boundary Violation, Cycle, Directory Nesting Depth, Shared Boundary / Gateway / Route Anchoring Drift, Strict Write-DTO Leak, Legacy Remnant
> - `pattern`: Missing Input Constraint, Strict/Nullable Contract Mismatch, Amplification/Retry Loop, Resource Leak / Missing Idempotency, Passive Timeout/Wait / OOM Bound, Unhandled Error Path
> - `coverage`: Hardcoded Constant/Env/Placeholder, Unwrapped i18n, Mixed-Locale Literal, High String Ratio, Optional Web UI (`references/a4-ui-rules.md` CSS Token/Contrast/Scoped Selector/a11y/Dead CSS)
> - `security`: Unauthenticated Entry->Sink, Missing Validation Boundary, Command/SQL Injection, SSRF / Path Traversal, Unsafe Upload/Deser, Exposed Secret/Config Boundary, Missing Rate/OOM Cap
> - `test-gap`: Untested Hotspot, Missing Regression Test, Excluded Test Scope
> - `doc-drift`: Stale Symbol/Path Claim, Undocumented Module/Entry, Port/Route Mismatch

## Directory / Refactor Mapping (Optional, `arch` only — Action A1)

| Current Path | Target Path | Reason (Depth / Coupling / Layer) | Affected Callers |
|---|---|---|---|
| `src/a/b/c/d/helper.py` | `src/core/helper.py` | Excessive nesting & cross-layer import | 4 callers via `trace_path` |

## Next Steps (Action Handoffs — Read-Only Boundary)

> Select matching Action Scenarios (`A1`-`A12` in `references/action-handoffs.md`) by scenario & finding type:
- **P0 (Do first)**: `<concrete action>` — Recommended Action / skill: `<e.g. Action A10 / A7 / A5; for diff review use open-code-review-delegate via ocr delegate preview --format json & ocr delegate rule --format json <files>>`
- **P1 (Recommended)**: `<concrete action>` — Recommended Action / skill: `<e.g. Action A5 host edit tools (delete after zero-inbound re-check) | Action A2 simplify | Action A1 git mv>`
- **P2 (Optional / Follow-up)**: Re-run `/codebase-memory-guide impact <base_branch>` after applying changes to verify no new cycles or dangling refs.

---

CBM-REVIEW-SUMMARY
Project: <name> | Scenario: <scenario> | P0: N | Coverage gaps: N | Actions: N | Generated: <timestamp>
