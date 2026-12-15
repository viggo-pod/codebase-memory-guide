# Full Inspection Report Template (`--format full`)

Use this template for single-scenario (`scout`, `trace`, `arch`, `pattern`, `coverage`, `security`, `test-gap`, `doc-drift`) or multi-scenario subagent-aggregated reports (`audit-report.md` and `impact-report.md` provide specialized `audit`/`impact` layouts).

# Codebase Inspection Report — `<project_name>`

## 1. Executive Summary & Score

- **Project**: `<project_name>` | **Scenarios**: `<scenario(s)>` | **Tier**: `<Scout | Verify | Auditor | Hybrid>`
- **Scope**: `<--scope or full repo>` | **Index Freshness**: `<indexed_at / metadata.generation>`
- **Health Score**: `<overall>/100` (`penalty_breakdown`: `p0*25 + p1*8 + min(p2*2, 20) + coverage_gaps*5`) | **Grade**: `<Excellent | Good | Passing | Failing>` | **Risk**: `<Low | Medium | High | Critical>`
- **Coverage Gaps**: `<N unresolved gaps (`0` when all excluded/stale paths are resolved_locally, else 1 per unverified subtree/binary unit)>`

| Severity | Count | Key Highlights |
|---|---|---|
| P0 (Blocking) | `N` | `<summary>` |
| P1 (High/Medium) | `N` | `<summary>` |
| P2 (Low/Advisory) | `N` | `<summary>` |

## 2. Coverage & Verification Snapshot

- **`check_index_coverage`**: `<status, exact partial/skipped/excluded paths, or resolved_locally>`
- **Direct Local Fallbacks**: `<files/ranges verified via read_file / scan_literals.py / scan_ui_elements.py>`

## 3. Findings by Scenario

### `<scenario_1>`

| ID | Severity | Location (`file:line`) | Symbol / Pattern | Evidence (`get_code_snippet` / source) | Recommended Action |
|---|---|---|---|---|---|
| `F-01` | `P0` | `src/mod.py:42` | `<symbol>` | `<verified snippet or trace>` | `<A1-A12 or fix hint>` |

## 4. Next Steps (Action Scenario Handoffs)

- **Action `<A#>`**: `<target scope>` -> `<downstream skill(s) per references/action-handoffs.md>`

CBM-REVIEW-SUMMARY
Project: <name> | Scenario: <scenario> | P0: N | Coverage gaps: N | Actions: N | Generated: <timestamp>
