# Subagent Graph Context Packet (`--format handoff`)

> Use when dispatching a per-scenario read-only inspection subagent (`self` or `research` in Phase 2) or delegating follow-up coding/review work with shared index & coverage context (per `references/subagent-handoff.md`; `--format handoff` omits `CBM-REVIEW-SUMMARY`).

## 1. Index & Coverage Snapshot

- **Project**: `<project_name>` | **Tier**: `Scout | Verify | Auditor` | **Freshness**: `<indexed_at / metadata.generation or unknown>`
- **Coverage Gaps** (`check_index_coverage`): `<none, or exact partial/skipped/excluded paths & missed line ranges>`

## 2. Target Symbols & Verified Snippets

| Symbol | File (`file:start_line..end_line`) | Role / Contract Summary | Source Verified (`get_code_snippet`) |
|---|---|---|---|
| `target_fn` | `src/mod.py:10..55` | `<signature & invariants>` | Yes |

## 3. Upstream Callers, Downstream Callees & Test/Service Refs

- **Callers (`trace_path inbound`)**:
  - `caller_a` (`src/routes.py:88`)
- **Callees (`trace_path outbound`)**:
  - `callee_b` (`src/store.py:42`)
- **Cross-Service (`HTTP_CALLS`)**:
  - `<endpoint or none>`
- **Test Refs & Mocks (`include_tests=true`)**:
  - `tests/test_mod.py:15` (`<mocked symbols if any>`)

## 4. Constraints & Return / Handoff Contract

- **Invariants / checklists**: `<scenario checklist path (`references/scenarios/<scenario>.md`), contracts, error paths, boundaries>`
- **Allowed scope**: `<read-only inspection scope (Phase 2: do NOT modify files; verify file:line & coverage gaps; omit CBM-REVIEW-SUMMARY) OR bounded edit scope for downstream Action A1-A12 handoff>`
- **Verification**: `<checks/tests to run or record; parent aggregates or re-verifies impact after return>`
