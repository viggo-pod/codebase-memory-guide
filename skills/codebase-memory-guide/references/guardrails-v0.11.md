# Detailed Guardrails (v0.11.0+)

## Pagination Rules
- `search_graph`: default 50 rows; continue via `offset=next_offset` while `has_more` is `true`. Page `semantic_query` independently via `semantic_offset=semantic_next_offset` while `semantic_has_more` is `true`.
- `query_graph`: `LIMIT` bounds query computation; `max_rows` (default 200) controls visible page size. Continue via `cursor=next_cursor` keeping `query`/`project`/`graph` unchanged. On `stale_cursor`, re-run without `cursor`.
- `search_code`: pages 3 streams independently (`result_offset`, `raw_offset`, `directory_offset` with their reported next offsets).
- `get_file_outline`: continue via `offset += returned` while `has_more` is `true`.
- `trace_path`: continue via `cursor=next` (tree) or `cursor=next_cursor` (json) with traversal arguments unchanged (`budget` may increase). Defaults exclude tests (`include_tests=false`).
- `detect_changes`: pages snapshot sections independently via `changed_cursor`, `impact_cursor`, `module_cursor`, and `seed_cursor` (for `seeds="list"`).

## `check_index_coverage` Path Statuses (Observed v0.11.x)
> Always pass `paths=[...]` and/or `scopes=[...]` (at least one is required). Inspect `diagnostics="full"` raw output if statuses differ across versions.
- `no_recorded_issue`: no recorded gap (still not absolute proof; pair with `metadata.generation_matches` / `index_status`).
- `partial`: read the listed missed line ranges directly from source.
- `unusable` / `skipped`: read the source file directly via local tools.
- `excluded`: read the source or inspect `.gitignore` / `.cbmignore`.
- `coverage_unavailable`: metadata cannot answer; read source and reindex if unindexed.
- `outside_project` / `invalid_path`: request path syntax issue (project-relative path expected) or symlink escaping canonical root (do not follow outside root).

## `compare_graphs` & `manage_adr`
- `compare_graphs(base_project, target_project)`: per schema, returns deterministic target-only additions and base-only removals of stable node/edge identities, each capped by `limit` (default 200, max 1000) and a 512 KiB budget with exact totals and truncation reasons (and `scan_limit`, default 2,000,000). Check truncation reasons before assuming completeness; in v0.11.x, if qualified names include project prefixes, strip prefixes and cancel matching pairs before reporting real diffs.
- `manage_adr`: read first via `mode="outline"` or `mode="get"`. When modifying an existing ADR, prefer `mode="set_sections"` (`section_updates={exact "## heading": new_body}`, idempotent/safe to retry) over `mode="update"` (which overwrites the entire ADR document; reserve `mode="update"` for initial creation when no ADR exists).
