# Codebase Impact Report

> Template for `impact` scenarios (`trace` uses a caller/callee chain table or `--format summary`). Keep findings read-only and delegate code/test updates to **Next Steps**.

## Scope & Freshness

- **Project**: `<project_name>` | **Base Branch**: `<base_branch or auto-detected origin/HEAD/main/master/upstream>` | **Tier**: `Verify`
- **Index Status**: `<freshness / indexed_at>` | **Coverage Status**: `<paths checked via check_index_coverage>`

## Blast Radius (`detect_changes` + `trace_path`)

> Risk is derived from blast radius (`detect_changes` / fan-in count) and absence of test callers (`HIGH` / `MEDIUM` / `LOW`).

| Risk | Symbol | File (`file:line`) | Upstream Callers (`trace_path inbound`) | Test References (`include_tests=true`) |
|---|---|---|---|---|
| HIGH | `parse_payload` | `src/api/parser.py:18` | `handle_request`, `batch_import` | `tests/test_parser.py` |

## Cross-Service / Snapshot Diff (Optional)

- **Cross-Service (`HTTP_CALLS`)**: `<routes or endpoints affected, or none>`
- **Snapshot Regression (`compare_graphs(base_project, target_project)`)**: Added: `N` | Removed: `N` (truncated: `<yes/no>`; prefixes stripped)
- **Cycles (`get_architecture(aspects=["cycles"])`)**: `<count / new cycles or none>`
- **Affected Lifecycle Chains (Optional, when lifecycle contract doc exists)**: `<chain IDs -> mapped E2E specs, or none>`

## Next Steps (Action Handoffs — Priority Order, Distinct from `P0: N` Finding Count)

- **Action Priority 1 (Immediate)**: Update or verify upstream callers & mocks listed above (apply signature changes with host edit tools).
- **Action Priority 2 (Verify)**: Run targeted tests covering `HIGH` risk symbols (`<test commands>`).
- **Action Priority 3 (Follow-up)**: After fixes, check `index_status` and re-run `/codebase-memory-guide impact` if scope expanded.

---

CBM-REVIEW-SUMMARY
Project: <name> | Scenario: impact | P0: N | Coverage gaps: N | Actions: N | Generated: <timestamp>
