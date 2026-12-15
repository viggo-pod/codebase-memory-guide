# Scenario: `scout` — Repo Orientation

Default Evidence Tier: **Tier 1 (`Scout`)**

## 1. Intent & Triggers

- Quick onboarding in an unfamiliar repository or module.
- "Map this repo", "where are the entry points / hotspots?", "which files handle X?".

## 2. Tool Boundary & Anti-Patterns

- Never make dead-code, absence, or exhaustive claims at Tier 1 (`Scout`).
- Mark all findings provisional unless upgraded to `Verify` via `get_code_snippet` + `check_index_coverage`.
- Never call `index_repository` if `list_projects` + `index_status` already show a live index.

## 3. Execution Steps

1. Run `list_projects` -> match `root_path` to get `project` -> run `index_status(project=...)`.
2. Run `get_architecture(project=..., aspects=["overview", "hotspots"])` (add `"boundaries"` if multi-package; pass `path` if `--scope` is set).
3. Run targeted `search_graph(project=..., name_pattern=...)` or `search_graph(project=..., query=...)` for user-named concepts (pass `file_pattern` if `--scope` is set).
4. For key entry symbols, optionally call `get_file_outline(project=..., file_path=...)` or `get_code_snippet(project=..., qualified_name=...)` to confirm signatures.

## 4. Verification Gate

- `check_index_coverage` is skipped at Tier 1; explicitly label output as `Tier 1 (Provisional)`.

## 5. Output & Next Steps

- Emit a concise module map, top hotspots, and entry points (use `--format summary` with `example/summary-table.md` when a compact overview is requested).
- **Next Steps**: suggest switching to `trace <symbol>` before editing, `arch` for boundary review, or `--format handoff` (`example/subagent-packet.md`) to delegate context to a subagent.
