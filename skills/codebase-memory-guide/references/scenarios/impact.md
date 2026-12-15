# Scenario: `impact` — Blast Radius & Regression Diff

Default Evidence Tier: **Tier 2 (`Verify`)**

## 1. Intent & Triggers

- Pre-edit blast radius check ("what breaks if I change these files/functions?").
- Post-edit / post-refactor regression verification ("check regressions after optimization", "compare before/after snapshots").

## 2. Tool Boundary & Anti-Patterns

- Never re-run `index_repository` after edits if the background watcher is active (`watch.watched=true` in `index_status`); verify freshness with `index_status(project=...)`.
- When using `compare_graphs`, check truncation reasons (`limit`/`512 KiB` budget) and strip project-snapshot prefixes if present before reporting real diffs.
- Never claim "no impact" without running `check_index_coverage(project=..., paths=[...], scopes=[...])` on modified and caller paths.

## 3. Execution Steps

1. Run `list_projects` (get `project`) + `index_status(project=...)`.
2. **Working tree / branch blast radius**: run `detect_changes(project=..., scope="impact")` (pass `base_branch=...` explicitly if targeting a branch other than the auto-detected `origin/HEAD -> main -> master -> upstream`; use `since` / `seeds="list"` / `scope="tests"` as needed, noting `detect_changes.scope` is distinct from `--scope`).
3. For affected / high-fan-in symbols, run `trace_path(project=..., function_name=..., direction="inbound", include_tests=true)` to list upstream callers and test references (`trace_path` excludes tests by default). When a lifecycle/interaction contract doc (e.g., `docs/lifecycle.md`) exists, map affected routes/handlers back to documented chain IDs and populate the optional `Affected Lifecycle Chains` section in `example/impact-report.md`.
4. **Snapshot regression (when two indexed projects/snapshots exist)**: run `compare_graphs(base_project=..., target_project=...)` to inspect added/removed nodes and edges, and run `get_architecture(project=..., aspects=["cycles"])` to check for new cycles.
5. Run `check_index_coverage(project=..., paths=[...], scopes=[...])` on all modified and affected paths.

## 4. Verification Gate

- Confirm critical affected callers via `get_code_snippet(project=..., qualified_name=...)`.
- Verify any coverage gap (`partial`, `skipped`, `excluded`) with direct local `grep` / `read_file`.

## 5. Output & Next Steps

- Fill `example/impact-report.md`.
- **Next Steps** (`references/action-handoffs.md`): list tests to run, callers/mocks requiring updates (hand off to host edit tools for signature propagation), follow-up **Action A2** (`simplify`) / **Action A8** (`test-gap` / QA verification), or `audit` if new orphan/cycle risks appeared.
