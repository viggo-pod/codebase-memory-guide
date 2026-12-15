# Scenario: `trace` — Call Chains & Literal Origins

Default Evidence Tier: **Tier 2 (`Verify`)**

## 1. Intent & Triggers

- "Who calls X?", "what does X call?", "trace HTTP/RPC cross-service path".
- Literal/config/port/route origin tracing (e.g., "where is port `18765` used across the repo?").

## 2. Tool Boundary & Anti-Patterns

- Never rely solely on `search_graph` for raw port numbers, URLs, error strings, or env keys — use `search_code(project=..., pattern=...)` / `grep` first to locate defining/referencing symbols, then `trace_path` for callers/callees.
- Never use `trace_path(direction="both")` when specifically asking "who calls X?" (callers are paged after all callees, so page 1 may hide callers). Always use `direction="inbound"`.
- Never mix `query` and `semantic_query` in a single `search_graph` call.

## 3. Execution Steps

1. Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)`.
2. Locate target:
   - If symbol is known: `search_graph(project=..., name_pattern=...)` (add `file_pattern` if `--scope` is set).
   - If literal/port/config/error string: `search_code(project=..., pattern=..., path_filter=...)` (set `regex=true` for regex patterns) or local `grep` to find exact files/lines, then map enclosing functions via `get_file_outline(project=..., file_path=...)` or `search_graph`.
3. Trace topology (`trace_path` requires `project` and `function_name`; `depth` is an integer 1–15, default 3):
   - Callers: `trace_path(project=..., function_name=..., direction="inbound", depth=3)` (increase up to `depth=5` and set `include_tests=true` if test callers are in scope).
   - Callees: `trace_path(project=..., function_name=..., direction="outbound", depth=3)` (up to `5` as needed).
   - Cross-service: `trace_path(project=..., function_name=..., mode="cross_service")` or `query_graph(project=..., query=...)` using `references/cypher-templates.md` §4 (`HTTP_CALLS`).
4. Paginate all `has_more` / `next_cursor` streams until exhausted or bounded, keeping traversal arguments unchanged when passing `cursor`.

## 4. Verification Gate

- Read target and critical caller bodies with `get_code_snippet(project=..., qualified_name=..., source_mode="auto")` (use `source_mode="full"` if >200 lines).
- Run `check_index_coverage(project=..., paths=[...], scopes=[...])` on all cited paths before concluding impact or editing.

## 5. Output & Next Steps

- Output caller/callee chain table with exact file paths, symbol names, and line numbers (or use `example/summary-table.md` for `--format summary`).
- **Next Steps**: if planning edits to the traced symbol, recommend running `impact` first or handing off exact targets to host edit tools for signature/reference updates.
