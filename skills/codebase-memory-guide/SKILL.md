---
name: codebase-memory-guide
description: 'Read-only, graph-first code intelligence workflow for codebase-memory-mcp across 10 inspection scenarios (scout, trace, impact, arch, audit, pattern, coverage, security, test-gap, doc-drift) with Evidence Tiers and 12 Action Scenario handoffs. Use whenever orienting in a repo, tracing call chains or ports, assessing diff blast radius, auditing dead code/cycles/boundaries/security sinks/test gaps/doc drift/i18n-CSS literals, or running multi-scenario parallel inspections and --solo CI health gates. Interactive natural-language prompts first pass a read-only prompt-quality gate (underspecified requests are clarified through the built-in read-only use-base interview; pure document-quality requests route to md-review) and then an inspection-plan confirmation gate.'
license: MIT
allowed-tools: Read, Glob, Grep, Bash, Write
metadata:
  author: viggo-pod
  version: "1.3.0"
  category: code-intelligence
  related_skills: [open-code-review-delegate, ask-matt, gstack-router, tdd, prior-art, md-review, openspec-sync-specs, openspec-update-change, reverse-skill-router, dev-quick-test, simplify, ponytail, archify, project-cairn, oil-ui, impeccable, ui-ux-pro-max, design-taste-frontend, modern-web-guidance, chrome-extensions]
---

# Codebase Memory Guide (codebase-memory-mcp)

Read-only, graph-first code intelligence workflow. **Core positioning: use the knowledge graph as a discovery accelerator, verify findings against exact source (`get_code_snippet` / local files) and `check_index_coverage`, and delegate all edits or directory reorganizations to the `Next Steps` handoff section.**

## Inspection Scenarios (Read-Only)

Load only the matching checklist under `references/scenarios/<scenario>.md` when running a scenario.

| Scenario | Focus | Merged Scope | Default Tier | Primary Tools |
|---|---|---|---|---|
| `scout` | Repo orientation | Onboarding, module overview, hotspots, entry points | Tier 1 (`Scout`) | `list_projects`, `index_status`, `get_architecture`, `search_graph` |
| `trace` | Call chains & literal origins | Who calls X, callees, cross-service `HTTP_CALLS`, port/config/route tracing | Tier 2 (`Verify`) | `search_code`/`grep`, `trace_path`, `get_code_snippet` |
| `impact` | Blast radius & regression | Pre-edit `detect_changes`, upstream caller checks, post-edit `compare_graphs` | Tier 2 (`Verify`) | `detect_changes`, `trace_path(inbound)`, `compare_graphs`, `check_index_coverage` |
| `arch` | Boundaries, depth & migration | Module `boundaries`/`clusters`/`cycles`, directory depth, shared boundary/gateway/DTO isolation, multi-tier UI route anchoring (when UI exists), legacy checks, ADR notes | Tier 3 (`Auditor`) | `get_architecture`, `query_graph`, `manage_adr` |
| `audit` | Graph health & code smells | Dead code (zero inbound), isolated nodes, callback/recursion hotspots, bloated/tiny/similar functions, dangling refs | Tier 3 (`Auditor`) | `query_graph`, `check_index_coverage`, `get_code_snippet` |
| `pattern` | Contract & anti-pattern scan | Missing input validation, strict/nullable DTO & DB mismatches, amplification/retry/OOM/resource-leak loops, idempotency & error-path gaps (non-logic bugs) | Tier 2 (`Verify`; Tier 3 for exhaustive) | `search_graph`, `search_code`/`grep`, `trace_path` |
| `coverage` | Constants/env/i18n/optional-UI scan | Hardcoded constants & `.env` params, i18n/string density, plus optional Web UI CSS token/interactive/a11y checks (`references/a4-ui-rules.md`) when UI files are in scope | Hybrid (`Text` + `Tier 2 Verify`) | `scan_literals.py`, `scan_ui_elements.py`, `search_code`/`grep`, `search_graph` |
| `security` | Attack surface & trust boundary | External entries to sensitive sinks (command/SQL/SSRF/path-traversal/upload/deser/privileged-config/DoS), auth & rate-limit trace | Tier 2 (`Verify`; Tier 3 for full audit) | `get_architecture`, `search_code`/`grep`, `trace_path` |
| `test-gap` | Untested high-risk symbols | High-fan-in/complex/changed symbols lacking test callers or fixtures | Tier 2 (`Verify`; Tier 3 for full audit) | `get_architecture(hotspots)`, `query_graph`, `trace_path(inbound, include_tests=true)`, `grep` |
| `doc-drift` | Doc vs. graph consistency | Stale `README`/`ADR`/`API` module, symbol, route, or port claims vs. actual graph | Hybrid (`Doc` + `Tier 2 Verify`) | `read_file`/`grep`, `get_architecture`, `search_graph` |

## Action Scenarios (Post-Inspection Handoffs)

**Always finish an Inspection Scenario above first**, then recommend matching **Action Scenarios** in `Next Steps` (load `references/action-handoffs.md` on demand):

- **A1 Directory & architecture alignment** (`arch` -> `prior-art` -> [in-session `use-base` interview] -> host edit tools / `git mv` -> `impact`)
- **A2 Code simplification & polish** (`audit` / `impact` -> `simplify` / `ponytail` -> `impact`)
- **A3 Constants (`const.*`/`config.*`) & `.env` extraction** (`coverage` + `trace` -> host edit tools -> `simplify` -> `impact`)
- **A4 UI / CSS / copy redesign** (`coverage` / `arch` -> routed UI skill per `references/action-handoffs.md` [+ `modern-web-guidance` / `chrome-extensions`] -> `simplify` -> `impact`)
- **A5 Dead code & semantic review** (`audit` / `pattern` -> host edit tools / `open-code-review-delegate` / `ponytail-review`)
- **A6 Deep-module & domain modeling** (`arch` / `audit` -> [in-session `use-base` interview] -> `ask-matt` (`improve-codebase-architecture` / `codebase-design` / `domain-modeling`) -> `tdd` -> `impact`)
- **A7 Complex bug triage & fix** (`trace` / `pattern` -> `ask-matt` (`diagnosing-bugs`) -> `tdd` -> `open-code-review-delegate`)
- **A8 Test-gap closure & QA** (`test-gap` / `impact` -> `gstack-router` (`test-audit` / `qa`) / `tdd` [+ `dev-quick-test`])
- **A9 Documentation & spec sync** (`doc-drift` / `arch` -> `md-review` [per-document read-only] + host edit tools [+ `openspec-sync-specs` / `openspec-update-change`] -> `doc-drift`)
- **A10 Security & protocol deep dive** (`security` / `pattern` -> `reverse-skill-router` + `gstack-router` (`careful` / `guard`))
- **A11 Shared-lib dedup & modernization** (`audit` -> `gstack-router` (`deslop-shared-libs` / `modernize`) / `modern-web-guidance` [`legacy-scan`] -> `simplify` -> `impact`)
- **A12 Live architecture diagramming & project memory** (`arch` / `doc-drift` -> `archify` + `project-cairn`)

## Usage

```text
/codebase-memory-guide <scenario: scout|trace|impact|arch|audit|pattern|coverage|security|test-gap|doc-drift|s1,s2|full|all> [target] [--tier scout|verify|auditor] [--format full|summary|handoff] [--scope <path>] [--parallel] [--solo] [--pass-threshold N] [--fail-on-p0] [--output <file>] [json]
```

- **scenario** — one of the 10 read-only inspection modes above, a comma-separated list (`arch,security,test-gap`), or `full`/`all` (expands to the 7-scenario suite `arch,audit,pattern,coverage,security,test-gap,doc-drift`; if omitted in natural-language prompts, Phase 0 intent recognition maps the prompt to recommended scenario(s) before confirmation)
- **target** — optional symbol name, file/directory path, literal/port/config key, or `base_branch`
- `--tier` — override default Evidence Tier (`scout` | `verify` | `auditor`; when omitted, `validate_scope.py` picks the highest default tier across selected scenarios: `scout -> scout`, `arch/audit -> auditor`, `Hybrid`/others -> `verify`, upgrading `verify` -> `auditor` whenever exhaustive claims or `has_more` / coverage gaps apply)
- `--format` — `full` (complete report with `Next Steps`, default) | `summary` (compact table + `CBM-REVIEW-SUMMARY`) | `handoff` (subagent context packet, no `CBM-REVIEW-SUMMARY`)
- `--scope` — restrict queries to a subdirectory or module path (`get_architecture.path`, `search_code.path_filter`, `search_graph.file_pattern`, `query_graph` `f.file_path STARTS WITH '<scope>'`, and `check_index_coverage.scopes`; distinct from `detect_changes.scope`)
- `--parallel` — dispatch one strictly read-only `invoke_subagent` worker per confirmed scenario concurrently (default execution pattern for confirmed interactive plans and multi-scenario / `full` runs)
- `--solo` — non-interactive mode for CI/automation: skips the Phase 0 inspection-plan confirmation gate and returns exit code `0` (pass), `1` (P0/threshold gate failed), or `2` (error)
- `--pass-threshold` — CI gate minimum health score `0-100` (default `75`, evaluated by `scripts/score_and_gate.py`)
- `--fail-on-p0` — fail the `--solo` CI gate whenever `P0 > 0`
- `--output` — write the report to a file (recommended for large `audit`/`coverage` outputs to prevent truncation)
- `json` — append to also emit machine-readable `{project, scenario, tier, coverage_gaps, counts, findings[], next_steps[]}`

## Examples

- `/codebase-memory-guide scout` — Orient in a new repo, list hotspots and entry points.
- `/codebase-memory-guide trace 18765 --scope src/` — Find all references to port `18765` and trace upstream callers.
- `/codebase-memory-guide impact main` — Assess blast radius of current git diff before editing or after refactoring.
- `/codebase-memory-guide arch legacy-adapter` — Verify deprecated module removal, check cycles/boundaries and directory nesting depth.
- `/codebase-memory-guide audit src/ --output audit-report.md` — Scan dead code, isolated nodes, complexity/callback hotspots, and save full report.
- `/codebase-memory-guide pattern "missing input validation" --scope api/` — Locate public/executor handlers lacking input constraints.
- `/codebase-memory-guide coverage i18n --scope frontend/` — Measure i18n/CSS coverage via text scan and filter dead code via graph.
- `/codebase-memory-guide "scan interactive UI buttons/links and API error handling" --scope frontend/` — Natural-language composite prompt: Phase 0 intent recognition -> preflight/MCP probes -> `example/inspection-plan.md` pre-allocation confirmation -> 1 read-only subagent per confirmed scenario (`coverage`, `trace`, `pattern`).

## Evidence Tiers

- **Scout (Tier 1)**: fast orientation via `get_architecture` / `search_graph`. Skip `check_index_coverage`; mark findings provisional; never make absence or dead-code claims.
- **Verify (Tier 2 — default for coding prep)**: verify `index_status`, trace relevant directions (`trace_path`), read `get_code_snippet` bodies, finish pagination, and run `check_index_coverage` on cited paths before cross-file edits.
- **Auditor (Tier 3 — exhaustive / structural claims)**: require current index generation (`indexed_at` / `metadata.generation`), bounded scope, full pagination (`has_more` / `next_cursor`), `check_index_coverage(project=..., paths=[...], scopes=[...])`, and direct local source reads/greps for every `partial`, `skipped`, `excluded`, `stale`, or `coverage_unavailable` gap.

## Modes

### Interactive Mode (default)

Applies to **all interactive invocations** (single-scenario, multi-scenario, or natural-language prompts):

- **Phase 0 prompt-quality gate & built-in interview (`Facts First, Zero Silent Assumptions`)**: first run lightweight read-only workspace/MCP/index status probes (never `index_repository` or heavy scans) and triage natural-language prompts across **Target Clarity**, **Dimension & Coverage Completeness**, **Scenario Determinacy**, and **Scope Boundability** (explicit valid `<scenario>` CLI invocations bypass triage). If the prompt fails clarity/coverage triage, **STOP scanning immediately** (do not emit `example/inspection-plan.md`, run `index_repository`, or spawn workers), and run the built-in read-only interview in `use-base/demand-shaping-grill.md` (always used; no external grill-skill detection or handoff packet) until the prompt passes triage.
- **Phase 0 plan confirmation**: once the prompt passes triage and preflight probes (`validate_scope.py`, `check_preflight.py`, `list_projects`, `index_status`), present the filled `example/inspection-plan.md` recommending verified candidate scenarios (`1` or more) and boundary warnings, and **STOP to wait for the user to confirm which scenarios to run**.
- **After confirmation**: lock the confirmed scenarios and dispatch **1 strictly read-only `invoke_subagent` per confirmed scenario** (see Phase 2 and `references/subagent-handoff.md`), then aggregate and hand off any edits/fixes via `Next Steps` (`Action A1`–`A12`).

### Solo Mode (`--solo`)

Non-interactive, for CI pipelines and headless runs:

- Runs Phase 0 argument validation, MCP liveness check, and index freshness check **without triggering interactive demand shaping, printing `example/inspection-plan.md`, or waiting for user confirmation** (`exit 2` when no valid `<scenario>` or valid target is supplied) — proceeds directly to Phase 1–4 and exits `0` / `1` / `2`.

## Workflow (Strictly Read-Only)

**Core principle: `codebase-memory-guide` performs read-only inspection only.** Never edit source files, delete dead code, or move directories inside this skill. Emit all recommended edits, refactors, directory reorganizations, or semantic logic reviews in `Next Steps` (handing off to host edit tools, `simplify`, or `open-code-review-delegate`).

### Phase 0: Read-Only Fact Probe, Demand-Shaping Gate & Scenario Pre-Allocation

1. **Exemptions & read-only Facts-First probe (BEFORE any index write or scan)**:
   - Explicit CLI invocations carrying a valid `<scenario>` token (`scout`, `impact main`, `audit src/`, `full`, etc.) and `--solo` headless runs skip natural-language ambiguity gating and move directly to Step 3 (`--solo` without valid scenario exits `2`).
   - **Deterministic pre-check (hint only)**: run `python3 <skill-dir>/scripts/triage_prompt.py --prompt "<raw prompt>"`. Route `explicit_cli` bypasses natural-language triage; `md_review` is the recommended route for pure document-quality prompts (the Agent confirms); `agent_triage` means the Agent performs the 4-dimension triage below. The script never replaces semantic judgment.
   - **Pure document-quality intent -> `md-review` (no code-graph claim to verify)**: when the prompt only asks to review a Markdown document's own logic, completeness, sections, references, redundancy, or format (e.g., PRD/ADR/API/README quality) with no request to compare it against code, modules, routes, or ports, do **not** map it to `doc-drift`; STOP and recommend `md-review` (`/md-review <path> [scenario]`, one document per invocation) instead. If `md-review` is not installed, state that document-quality review requires it and stop — never emulate its rules inside this skill. Prompts that ask whether docs match the code remain `doc-drift`.
   - For natural-language prompts, silently gather local facts first so downstream tools never ask the user what tools can verify: inspect workspace directories/tech stack, check `GLOSSARY.md` / `docs/adr/` presence, and optionally run read-only `list_projects` + `index_status` (`--scope` match check).
   - **Never** run `index_repository`, `check_index_coverage`, `scan_literals.py`, `scan_ui_elements.py`, `query_graph`, or spawn scanning subagents before Phase 0 gates pass.
2. **4-dimension prompt quality triage (built-in interview gate)**:
   - Evaluate natural-language requests across four indicators without guessing missing intent:
     1. **Target Clarity**: identifies concrete modules, symbols, endpoints, or UI control families — not a bare ambiguous noun (e.g., `"scan inputs"` / `"扫描 输入框"`).
     2. **Dimension & Coverage Completeness**: specifies what defect classes, contracts, or metrics to measure (e.g., accessibility/label coverage, placeholder i18n, form validation, XSS boundary) — not generic `"scan X"` or `"optimize code"`.
     3. **Scenario Determinacy**: maps cleanly to a small unambiguous set of scenarios rather than 3+ competing interpretations.
     4. **Scope Boundability**: `--scope` or target subtree can be bounded unambiguously from the prompt or workspace layout.
   - **Built-in interview trigger**: if any core indicator `(1)–(3)` is missing or ambiguous, or `(4)` leaves conflicting scope candidates, **pause scanning immediately** — do **not** emit `example/inspection-plan.md`, do **not** trigger `index_repository`, and do **not** invent expansion guesses. Load `use-base/demand-shaping-grill.md` and run its read-only Frontier Q&A (inline diagnosis of the Step 1 facts + failed dimensions, then questions with recommended answers). Re-enter Step 3 once all four dimensions pass.
3. **Candidate scenario mapping (prompts passing Step 2)**:
   - Map clear, multi-dimension prompts across the 10 orthogonal scenarios (`scout`, `trace`, `impact`, `arch`, `audit`, `pattern`, `coverage`, `security`, `test-gap`, `doc-drift`), extract `--scope`, `--tier`, output flags, and flag any runtime/semantic requirements outside CBM/static reach for downstream `Action A8` in `Next Steps`. Keep planned scenarios strictly faithful to verified user intent.
4. **Argument & local preflight gate**: pass `--repo <active_workspace>` and the candidate `--scenario` list to `python3 <skill-dir>/scripts/validate_scope.py --repo <repo> --scenario <scenario> [--scope <path>] [--tier <tier>] [--format <format>] [--output <file>] [--solo] [--parallel] [--pass-threshold N] [--fail-on-p0]` AND `python3 <skill-dir>/scripts/check_preflight.py --repo <repo>`. Proceed only if both exit `0` (exit `2` on invalid scenario/scope/repo).
5. **MCP online liveness & index readiness probe**: call `list_projects` and match `root_path` to the active working directory; pass that exact `name` as `project` in every subsequent CBM tool call. Then call `index_status(project=...)` and re-run `python3 <skill-dir>/scripts/check_preflight.py --repo <repo> --indexed-at <indexed_at> --watch <true|false> [--exclude-dir <not_indexed_dir> ...]`:
   - **If `codebase-memory-mcp` is offline, unreachable, or missing**: `--solo` or `Auditor` tier **aborts immediately with exit `2`** (`MCP_OFFLINE`); interactive `Scout` / `Verify` warns `MCP_OFFLINE`, records `mcp.configured`, and asks inside the pre-allocation confirmation whether to fall back to local-only mode (`Provisional (MCP Offline)`).
   - `not_indexed`: call `index_repository(repo_path=..., mode="moderate")` once (reserve `mode="full"` for C macros or full scripts/docs).
   - `in_progress`: wait until ready (`--solo` applies bounded wait) or allow `Scout`-only provisional fallback.
   - `stale` (`needs_refresh=true`, i.e., `indexed_at < repo_latest_at` and `watch=false`): **skip `index_repository` if `--scope` is already covered by `not_indexed.dirs`** (an intentionally excluded subtree — record `excluded_subtree` directly in the plan); otherwise attempt once with `index_repository(repo_path=..., mode="moderate")`. If host `[CBM Guard]` skips re-indexing, record `guarded_skip` and note dirty/changed files for direct `read_file` verification without retrying `index_repository`. **Never repeat `index_repository` across normal editing rounds.**
6. **Print pre-allocation plan and STOP for confirmation (all interactive runs passing Step 2)**: load `example/inspection-plan.md`, fill in `MCP Status`, `Repo Latest`, `Index Freshness`, prompt-to-scenario pre-allocation table (`1 Subagent` per candidate scenario), `Scope`, `Evidence Tier`, and boundary/coverage risk warnings, then **wait for the user to confirm which scenarios to run** (`--solo` skips printing and confirmation and goes straight to Phase 1).

### Phase 1: Scenario Lock & Checklist Loading (Post-Confirmation)

1. Lock the user-confirmed `<scenario>` list (or `--solo` resolved list) and flags (`--scope`, `--tier`, `--format`, `--parallel`, `--solo`, `--output`, `json`).
2. Load the matching `references/scenarios/<scenario>.md` checklist(s) (and `references/cypher-templates.md` if `query_graph` is needed).

### Phase 2: Per-Scenario Subagent Dispatch & Graph/Literal Execution

- **Excluded-scope shortcut**: if `index_status.not_indexed.dirs` already covers `--scope`, run `check_index_coverage(project=..., scopes=[<scope>])` once for evidence and inspect locally (`scan_literals.py` + `scan_ui_elements.py` + `read_file` / `grep`) instead of running redundant graph queries that return zero nodes.
- **Confirmed-scenario subagent dispatch (interactive default; also when `--parallel` is set in `--solo`)**: parent session runs `check_index_coverage(project=..., paths=[...], scopes=[...])` once, packages the shared index/coverage snapshot per `references/subagent-handoff.md` and `example/subagent-packet.md`, and spawns **1 strictly read-only `invoke_subagent` per confirmed scenario** concurrently (even if only `1` scenario was confirmed, isolating code-heavy scans out of the parent context): use `TypeName: "self"` (with explicit read-only constraints) whenever the scenario runs `scripts/scan_*.py` or direct CBM MCP queries; use `TypeName: "research"` strictly for pure local source reading where parent already passed all graph/script outputs. Parent session aggregates and deduplicates findings across workers.
- **Inline `--solo` single-scenario path**: in non-interactive `--solo` mode with a single scenario (without `--parallel`), may execute the scenario's tool sequence directly inline while obeying v0.11.0+ Guardrails; for `coverage` / literal scans, run `python3 <skill-dir>/scripts/scan_literals.py <target>` (and `python3 <skill-dir>/scripts/scan_ui_elements.py <target> [--include-inputs|--inputs-only] [--max-elements N]` when UI markup is in scope) first.

### Phase 3: Verification, Scoring & Report Generation

1. For `Verify` and `Auditor`, confirm graph findings with `get_code_snippet` (`source_mode="auto"`, or `"full"` for >200-line bodies) or local source reads, and run `check_index_coverage(project=..., paths=[...], scopes=[...])`.
2. Discard confirmed false positives (FFI/CLI entry points, dynamic hooks, test fixtures) before reporting.
3. **Standardize severity & `--coverage-gaps` counts before scoring**:
   - **Severity rubric**: `P0` = exploitable security sink / dependency cycle / broken mutation or error-swallow causing silent data loss / untested critical security entry; `P1` = missing input or DTO boundary, hardcoded internal URL/port/secret fallback, unanchored mutating route or missing gateway isolation, missing exported-handler test, `a11y`/CSS-token violations, or non-`<button>` async API triggers; `P2` = missing `<button disabled={pending}>` re-entry lock, unused CSS/dead helper, doc drift, or small-function smells.
   - **`--coverage-gaps` granularity**: count `0` for `excluded`/`stale` paths once 100% of files in `--scope` are directly verified via local `read_file`/`scan_*.py` (note them as `resolved_locally`); otherwise count `1` per unverified gap subtree or skipped binary/unparseable unit.
4. Compute deterministic health score & CI gate via `python3 <skill-dir>/scripts/score_and_gate.py --p0 N --p1 N --p2 N --coverage-gaps N --tier <scout|verify|auditor> [--pass-threshold N] [--fail-on-p0] [--solo]` (pass `--tier verify` for `Hybrid` scenarios; formula: `100 - (p0*25 + p1*8 + min(p2*2, 20) + coverage_gaps*5)` with `penalty_breakdown` emitted).
5. Format output using `example/report-full.md` (general/multi-scenario), `example/audit-report.md`, `example/impact-report.md`, `example/summary-table.md` (`--format summary`), or `example/subagent-packet.md` (`--format handoff`).
6. End `full` and `summary` outputs with the two-line `CBM-REVIEW-SUMMARY` block (`handoff` omits it):
   ```text
   CBM-REVIEW-SUMMARY
   Project: <name> | Scenario: <scenario> | P0: N | Coverage gaps: N | Actions: N | Generated: <timestamp>
   ```

### Phase 4: Output Self-Check & Follow-Up

1. **Output self-check**: when `--output <file>` is set for a Markdown report (`full`/`summary`/`handoff`), run `python3 <skill-dir>/scripts/validate_report.py <file> --format <format> [--json-file <json>]` to verify the file exists, is non-empty, and satisfies the `CBM-REVIEW-SUMMARY` / JSON contract (standalone `json`-only regeneration omits Markdown validation). If writing fails, print to stdout and state the write failure explicitly.
2. **Solo CI exit codes**: `0` = gate passed (`overall >= --pass-threshold` and `P0 == 0` when `--fail-on-p0`), `1` = gate failed or report validation failed, `2` = invalid arguments/scenario/tier/format/repo/scope/output, negative counts, out-of-range `--pass-threshold`, or `MCP_OFFLINE`.
3. **Next Steps vs. Follow-Up**:
   - **Next Steps** (end of Phase 3 report): keep human-readable recommendations concise in the main report and place detailed multi-skill routing chains inside `example/handoff-plan.md` (or `--format handoff`) when recommending **Action Scenarios** (`A1`-`A12` in `references/action-handoffs.md`).
   - **Follow-Up** (in-session, still read-only, avoid redundant re-runs):
     - **Explain findings** — answer using already-fetched `get_code_snippet` / graph metrics; do not re-run the scan.
     - **Focused re-check** — re-inspect only the changed scope/symbols after fixes.
     - **Full delta comparison** — load `example/delta-table.md` and report before/after counts (resolved / remaining / new).
     - **Regenerate format** — convert existing findings into `full`, `summary`, `handoff`, or `json` only without re-querying the graph (distinct from appending `json` on the initial run, which emits JSON alongside the primary report).

## Critical Guardrails (v0.11.0+)

1. **`search_graph` has NO `direction` filter**: `min_degree` / `max_degree` count combined `in + out` degree across `CALLS`, `USAGE`, `CALL_REFERENCE`, `INHERITS`, `IMPLEMENTS` (as documented in schema `in/out` fields). For inbound-only / dead-code / isolated-node checks, use `query_graph` Cypher.
2. **Mutually exclusive search modes**: `query` and `semantic_query` cannot be passed together in `search_graph`; run separate calls and paginate independently.
3. **`trace_path(direction="both")` paging & test exclusion**: callers are paged after all callees, so page 1 can show zero callers even when `callers_total > 0`. Prefer `direction="inbound"` when asking "who calls X?", and pass `include_tests=true` whenever test callers matter (defaults to `false`).
4. **`system_structure` & `cycles` scoping**: per schema, `system_structure` takes no `path` and must run alone; observed in v0.11.x, `cycles` also scans the full call graph regardless of `path`, so verify module-local cycles against source.
5. **Graph, Text & Runtime Boundary**: CBM indexes AST structure, calls, and config/script symbols — **not arbitrary string literals, CSS values, business logic correctness, or browser runtime DOM/network states**. Use `search_code` / `grep` / `scan_literals.py` / `scan_ui_elements.py` for static literals and UI declarations, hand off pure semantic logic bugs to `open-code-review-delegate`, and hand off computed DOM occlusion / live HTTP API verification (`rpa-wsl devtools` / `gstack-router` `qa` / Playwright) via `Action A8` — never fabricate pixel occlusion or live HTTP status metrics from static scans.

## Error Handling

- **MCP offline / unreachable**: `--solo` and `Auditor` exit `2` (`MCP_OFFLINE`); interactive `Scout`/`Verify` require explicit user confirmation before local-only fallback (`Provisional (MCP Offline)`).
- **Project not indexed / stale index**: run `index_repository(repo_path=..., mode="moderate")` once when `not_indexed` or `needs_refresh=true` (skip if `--scope` is already inside `index_status.not_indexed.dirs`, and never retry after `[CBM Guard]` `guarded_skip`); if indexing is still `in_progress`, wait (`status=true` if `async=true`) or fall back to Tier 1 `grep`/`read_file` for urgent lookups and mark findings provisional.
- **Invalid scenario**: list valid values (`scout`, `trace`, `impact`, `arch`, `audit`, `pattern`, `coverage`, `security`, `test-gap`, `doc-drift`) and stop.
- **`query_graph` / `stale_cursor` error**: inspect `get_graph_schema(project=..., diagnostics="full")` for property/edge names; on `stale_cursor`, re-run the query without `cursor`.
- **Coverage unavailable / partial**: treat flagged paths as unindexed and verify directly with `read_file` / `grep` before making negative claims.

## References, Built-In Base & Templates (Load on Demand)

- `use-base/demand-shaping-grill.md` — Built-in read-only grill interview (adapted from third-party MIT-licensed skills; license in `use-base/LICENSE-mattpocock-skills`), used for Phase 0 demand shaping and Actions A1 / A6
- `references/scenarios/{scout,trace,impact,arch,audit,pattern,coverage,security,test-gap,doc-drift}.md` — Scenario checklists
- `references/a4-ui-rules.md` — Optional Web UI / CSS / accessibility stack addendum (used when `coverage` scans UI files or in `A4`)
- `references/cypher-templates.md` — Standard openCypher queries
- `references/guardrails-v0.11.md` — Pagination rules, `check_index_coverage` codes, `compare_graphs` & `manage_adr` gotchas
- `references/subagent-handoff.md` — Per-scenario read-only subagent dispatch (`1 scenario = 1 subagent`), `self` vs. `research` boundary, and shared context packet protocol
- `references/action-handoffs.md` — Action Scenarios (`A1`-`A12`) & downstream skill handoff contracts
- `scripts/{validate_scope,check_preflight,triage_prompt,scan_literals,scan_ui_elements,score_and_gate,validate_report}.py` — Deterministic argument gate, MCP/freshness preflight, literal & UI interaction scanners, CI score gate, and report validator
- `example/inspection-plan.md` | `example/report-full.md` | `example/audit-report.md` | `example/impact-report.md` | `example/summary-table.md` | `example/delta-table.md` | `example/subagent-packet.md` | `example/handoff-plan.md`
