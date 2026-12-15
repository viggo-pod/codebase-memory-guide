# Scenario: `doc-drift` — Documentation vs. Code Graph Drift

Default Evidence Tier: **Hybrid (`Doc Scan` + `Tier 2 Verify`)**

## 1. Intent & Triggers

- Check whether `README.md`, `ADR`, `API`, or architecture docs match actual modules, entry points, routes, ports, or directory layout in the code graph.
- Detect stale symbol names, removed files, or undocumented new services/endpoints.

## 2. Tool Boundary & Anti-Patterns

- **CBM does not judge prose quality**: use CBM to verify symbol, module, route, and edge existence; delegate prose/structure/completeness review of Markdown files to `md-review` in `Next Steps`. Never embed or emulate `md-review` rules in this scenario, and never recommend `md-review --format fix` from here (this skill stays read-only).
- **Division of labor**: `doc-drift` owns *doc claim vs. code* (needs the graph); `md-review` owns *single-document quality* (logic, scenario completeness, sections, references, redundancy, format; one document per invocation). Prompts that only ask for document quality are routed to `md-review` at Phase 0 instead of running this scenario.
- **Never trigger `index_repository` to read docs**: inspect local `.md` files directly via `read_file` / `grep` (you may inspect `index_status(project=...).doc_links` if the project is already indexed).

## 3. Execution Steps

1. Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)`.
2. **Extract documented claims**:
   - Read target docs (`README*`, `docs/`, `ADR`, `API`), package/build manifests (`package.json`, `pyproject.toml`, `Makefile`), API specs (`OpenAPI`/`Protobuf`), and `.env.example` via `read_file` / `grep` to list claimed module paths, entry symbols, CLI commands, ports, env keys, and API routes.
3. **Verify against graph & source** (`Tier 2 Verify`):
   - Run `get_architecture(project=..., aspects=["overview", "boundaries", "entry_points", "routes", "hotspots"], path=<scope>)` to compare actual modules, routes, and entry points vs. documented claims.
   - Verify claimed symbols via `search_graph(project=..., name_pattern=...)`, and ports/routes/paths via `search_code(project=..., pattern=..., regex=true)` / local `read_file`.
   - Identify major new entry points/hotspots in the graph that are absent from docs.
   - **Lifecycle-Aware Gate (optional, when a lifecycle/interaction contract doc such as `docs/lifecycle.md` exists)**: extract declared chain IDs, entry routes/handlers, and confirmation-policy markers; verify cited routes/handlers via `get_architecture` / `search_graph`, and cross-check confirmation-hook callers via `trace_path(project=..., function_name=..., direction="inbound")` and `search_code` / `grep` against the documented policy table.
4. Run `check_index_coverage(project=..., paths=[...])` on cited code paths and confirm target snippets via `get_code_snippet` / `read_file` before flagging drift.

## 4. Verification Gate

- Confirm every reported stale reference or missing module against both the exact doc line and actual repository files/code.

## 5. Output & Next Steps

- Fill `example/audit-report.md` with `Stale Claim`, `Undocumented Module/Entry`, and exact doc/code locations.
- **Next Steps**: hand off doc quality, doc sync, and spec sync via **Action A9** (`references/action-handoffs.md` -> `md-review` for doc quality + `host edit tools` for syncing verified doc claims [+ `openspec-sync-specs` / `openspec-update-change` when `openspec/` specs drift] -> `doc-drift`), and optionally hand off live HTML diagrams or enduring project memory via **Action A12** (`archify` + `project-cairn`). Run `doc-drift` first, then emit the **Per-Document `md-review` Handoff** table defined in A9 (one `/md-review <path> [scenario] --dimensions ... --format summary` line per document, carrying the verified stale claims as input). If `md-review` is not installed, output the table plus a note that document-quality review requires `md-review`; do not substitute local rules.
