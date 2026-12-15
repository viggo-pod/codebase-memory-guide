# Scenario: `coverage` — Constants, Config, i18n & Optional UI Token Scan

Default Evidence Tier: **Hybrid (`Text Scan` + `Tier 2 Verify`)**

## 1. Intent & Triggers

- Detect hardcoded business constants, magic thresholds, and sample `placeholder` values (candidates for centralized domain constants or typed config modules).
- Detect hardcoded runtime/deployment parameters such as ports, hosts, URLs, timeouts, feature flags, or secret placeholders (candidates for `.env` / `.env.example`).
- Measure localization coverage (`i18n-wrapped user-facing strings / total user-facing strings`), mixed-locale literals, unwrapped copy, or high string-literal ratio files.
- When inspecting Web UI / frontend modules (`--scope` includes UI/CSS files): measure design-token CSS coverage (`tokenized CSS declarations / total color+spacing+radius declarations` against project-supplied targets or configurable defaults such as `CSS >= 90%`, `i18n >= 95%`) and audit UI quality/accessibility gaps per `references/a4-ui-rules.md`.

## 2. Tool Boundary & Anti-Patterns

- **CRITICAL**: `codebase-memory-mcp` indexes AST structure and symbol edges — **it does NOT index arbitrary string literals, CSS property values, DOM nesting depth, unused CSS rules, i18n text content, or browser runtime states** (computed CSS occlusion/`z-index`/`boundingBox`, runtime conditional visibility, or live HTTP API responsiveness).
- Never fabricate pixel occlusion or live HTTP response statuses from static scans; mark UI runtime states as `Static Heuristic (Needs Browser Verification)` and hand off to browser QA (`Action A8`).
- Never ask `search_graph` or `query_graph` to compute CSS/i18n/string ratios directly.
- Never repeat `index_repository` before running a coverage scan.

## 3. Execution Steps

1. **Text / lexical scan first** (via `scripts/scan_literals.py [--max-findings N] [--include-tests]` default `200`, omitting test files by default and emitting `top_string_heavy_files`, `scripts/scan_ui_elements.py [--include-inputs|--inputs-only] [--max-elements N]` default `300` when UI markup or form inputs `<input>`/`<textarea>`/`<select>` are in scope — both exit `2` on missing target, `search_code(project=..., pattern=..., path_filter=<scope>, regex=true)` / `grep`):
   - **Constants & runtime env literals**: hardcoded ports, hosts, URLs, magic business thresholds, sample placeholders, and env fallback defaults (classify into domain config vs. `.env`).
   - **i18n & string density**: mixed-locale string literals, untranslated localization keys, unwrapped user-facing text, duplicated headings/microcopy, and source files with high string-literal ratios.
   - **Frontend UI & CSS tokens (apply only when `--scope` covers frontend/UI modules)**: hardcoded colors (`#[0-9a-fA-F]{3,8}`, `rgb(`, `hsl(`, raw palette classes outside design tokens), hardcoded spacing/radii, unscoped descendant CSS selectors, missing scroll clearance or overflow guards (`min-w-0`), unused CSS selectors (`dead CSS`), control/feedback/a11y omissions, deep wrapper nesting, and contrast (`< 4.5:1`) or `DESIGN.md` violations (checklist in `references/a4-ui-rules.md`).
2. **Graph-assisted denoising & prioritization** (`Tier 2 Verify`):
   - Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)` (no re-index).
   - Use `search_graph(project=..., file_pattern=<scope>)`, `trace_path(project=..., function_name=..., direction="inbound")`, `get_architecture(project=..., aspects=["hotspots"], path=<scope>)`, or `query_graph` zero-inbound templates (`references/cypher-templates.md` §1) to separate **live high-fan-in modules/components** from **dead/unused code** (exclude dead code from P0/P1 remediation).
3. Run `check_index_coverage(project=..., paths=[...], scopes=[...])` on prioritized live paths when making cross-file refactor recommendations.

## 4. Verification Gate

- Confirm sampled hardcoded literals, config/i18n gaps, and live call sites directly in source files (`read_file` / `get_code_snippet`).

## 5. Output & Next Steps

- Fill `example/report-full.md` or `example/audit-report.md` with coverage metrics (numerator/denominator counts, string-heavy file ranking, classified constants vs. env params, dead-code exclusions, and when UI elements/inputs are scanned: the 6 trigger categories, `interactive_rate`, `a11y_label_gaps`, `async_guard_missing_gaps`, `non_button_async_gaps`, plus `form_controls` counts/coverage when `--include-inputs` or `--inputs-only` is enabled, and `Static Heuristic (Needs Browser Verification)` labels) and compute the score via `scripts/score_and_gate.py` (passing `--tier verify`).
- **Next Steps**:
  - For hardcoded domain constants vs. runtime env params: hand off via **Action A3** (`references/action-handoffs.md` -> host edit tools + `simplify` -> `impact`).
  - For live frontend UI/CSS/copy gaps: hand off via **Action A4** (`references/action-handoffs.md` + `references/a4-ui-rules.md`), and defer or delete dead files found during denoising via **Action A5**.
