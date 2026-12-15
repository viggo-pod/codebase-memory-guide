# Changelog

## [1.3.0]

### Added
- Phase 0 read-only fact probe and 4-dimension prompt-quality gate (Target Clarity, Dimension & Coverage, Scenario Determinacy, Scope Boundability).
- Built-in read-only grill interview `use-base/demand-shaping-grill.md` (adapted from `grilling` / `grill-me` / `grill-with-docs`, MIT; notice in `use-base/LICENSE-mattpocock-skills`), always used for Phase 0 demand shaping and Actions A1 / A6.
- Pure document-quality prompts route to `md-review`; Action A9 handles documentation & spec sync (`md-review` per-document read-only table + host edit tools + optional `openspec-sync-specs` / `openspec-update-change` -> `doc-drift`), and Action A12 handles live architecture diagramming & project memory (`archify` + `project-cairn`).
- `scripts/triage_prompt.py` deterministic prompt pre-check (routing hint only, supporting flag-before-positional forms and `--solo` missing-scenario checks).
- `scripts/scan_literals.py` `top_string_heavy_files` ranking, `.env.*` variant checks, and default test-file exclusion (`--include-tests` opt-in).
- `scripts/scan_ui_elements.py --include-inputs` / `--inputs-only` form-control scan (`form_controls` metrics) with multiline `<label>` / conditional rendering detection.
- `scripts/check_preflight.py` multi-client MCP config detection (`.vscode/mcp.json`, Claude Code, Cursor, Codex, Antigravity) and `validate_scope.py` repository-boundary guard.
- Missing downstream skills fallback contract in `references/action-handoffs.md`.
- Evals 9-15 and form-control fixture.

### Changed
- Interactive invocations always stop at `example/inspection-plan.md` for confirmation; `--solo` skips both gates.
