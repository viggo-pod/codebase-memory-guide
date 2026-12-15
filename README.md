<div align="center">

# 🧠 codebase-memory-guide

Scenario-aware, read-only code intelligence skill for [codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) (`v0.11.0+` / `v0.12.1`).

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)](skills/codebase-memory-guide/SKILL.md)

**[English](README.md) · [简体中文](README-zh.md)**

</div>

## Key Principles

- **Strictly Read-Only Inspection**: Never modifies source files, deletes dead code, or moves directories inside the skill. All edit/refactor/reorganization actions are emitted as prioritized **Next Steps** handoffs (`example/handoff-plan.md`, e.g., for host edit tools, `simplify`, or `open-code-review-delegate`).
- **Pre-Flight Gate, Built-In Demand Shaping & CI Solo Mode**: Runs read-only workspace/MCP/index fact probes first (`Facts First`) and triages natural-language prompts across Target Clarity, Dimension & Coverage Completeness, Scenario Determinacy, and Scope Boundability (`SKILL.md` Phase 0); explicit valid `<scenario>` CLI invocations bypass triage, while underspecified prompts pause before `index_repository`, `example/inspection-plan.md`, or subagents and run the built-in read-only interview in `use-base/demand-shaping-grill.md` (adapted from third-party MIT-licensed skills; notice in `use-base/LICENSE-mattpocock-skills`). Clear prompts validate arguments/scopes (`validate_scope.py`), probe freshness (`check_preflight.py`), present `example/inspection-plan.md` across all interactive invocations and wait for confirmation (`--solo` skips confirmation), then compute health scores/CI exit codes (`score_and_gate.py`, exit `0`/`1`/`2`) and validate outputs (`validate_report.py`).
- **Per-Scenario Subagent Orchestration**: Supports single scenarios, comma-separated scenarios, or `full`/`all` suite (`arch,audit,pattern,coverage,security,test-gap,doc-drift`), dispatching 1 strictly read-only subagent per confirmed scenario (`references/subagent-handoff.md`) with parent-side index/coverage snapshot sharing and deduplication.
- **Scenario-Aware On-Demand Loading**: Follows a modular layout (`SKILL.md` router + `references/scenarios/*.md` + `use-base/*.md` built-in external-origin fallbacks + `example/*.md` + `scripts/*.py`) to keep prompt context lean.
- **Graph vs. Text & Runtime Boundary**: Uses graph topology for structure, call chains, impact, and dead/complex candidates; uses `search_code` / `grep` / `scan_literals.py` / `scan_ui_elements.py` for string literals, CSS/i18n coverage, static UI interaction entry points, and semantic patterns (browser runtime occlusion/HTTP checks are handed off via `Action A8`).

## 10 Inspection Scenarios (+ 11 Action Handoffs)

| Scenario | Focus | Default Tier |
|---|---|---|
| `scout` | Repo orientation, modules, hotspots | Tier 1 (`Scout`) |
| `trace` | Inbound/outbound call chains, cross-service HTTP, literal/port origins | Tier 2 (`Verify`) |
| `impact` | Pre-edit `detect_changes` blast radius & post-edit `compare_graphs` regression | Tier 2 (`Verify`) |
| `arch` | Boundaries, clusters, cycles, directory depth, legacy migration checks | Tier 3 (`Auditor`) |
| `audit` | Dead code, isolated nodes, dangling refs, complexity/callback hotspots, clones | Tier 3 (`Auditor`) |
| `pattern` | Missing input validation, passive `timeout` waits, structural error-path gaps | Tier 2 / Tier 3 |
| `coverage` | CSS/theme/i18n coverage, UI interactive & form-input controls (`scan_ui_elements.py [--include-inputs\|--inputs-only]`, `references/a4-ui-rules.md`), hardcoded constants/env params, string-heavy files | Hybrid |
| `security` | External entry-to-sink paths, missing auth/validation trust boundaries | Tier 2 / Tier 3 |
| `test-gap` | High-fan-in/complex/changed core symbols lacking test callers | Tier 2 / Tier 3 |
| `doc-drift` | Stale `README`/`ADR`/`API` claims vs. actual code graph (document-quality review is delegated to `md-review`) | Hybrid |

## 12 Post-Inspection Action Handoffs (`references/action-handoffs.md`)

| ID | Action | Downstream Skill Chain |
|---|---|---|
| `A1` | Directory cleanup & architecture alignment | `prior-art` -> [in-session `use-base` interview] -> host edit tools / `git mv` -> `impact` |
| `A2` | Code simplification & polish | `simplify` -> `impact` |
| `A3` | Extract constants (`const.*`/`config.*`) & `.env` params | host edit tools -> `simplify` -> `impact` |
| `A4` | UI / CSS / copy redesign | `design-taste-frontend` / `impeccable` / `oil-ui` / `ui-ux-pro-max` (+ `modern-web-guidance` / `chrome-extensions`) -> `simplify` -> `impact` |
| `A5` | Dead code removal & semantic diff review | host edit tools / `open-code-review-delegate` / `ponytail-review` |
| `A6` | Deep-module refactoring & domain modeling | [in-session `use-base` interview] -> `ask-matt` (`improve-codebase-architecture` / `domain-modeling`) -> `tdd` -> `impact` |
| `A7` | Complex bug triage & root-cause fix | `ask-matt` (`diagnosing-bugs`) -> `tdd` -> `open-code-review-delegate` |
| `A8` | Test-gap closure & QA verification | `gstack-router` (`test-audit` / `qa`) / `tdd` / `rpa-wsl devtools` (or on-demand `chrome-devtools` / Playwright) (+ `dev-quick-test`) |
| `A9` | Documentation & spec sync | `md-review` (per-document read-only `--format summary`) + host edit tools (+ `openspec-sync-specs` / `openspec-update-change`) -> `doc-drift` |
| `A10` | Security hardening & deep protocol review | `reverse-skill-router` + `gstack-router` (`careful` / `guard`) |
| `A11` | Shared-lib deduplication & modernization | `gstack-router` (`deslop-shared-libs` / `modernize`) / `modern-web-guidance` (`legacy-scan`) -> `simplify` -> `impact` |
| `A12` | Live architecture diagramming & project memory | `archify` + `project-cairn` |

## Modes & Workflow

- **Interactive Mode (default — all non-`--solo` invocations)**:
  1. **Phase 0 Read-Only Fact Probe & Demand-Shaping Gate**: Inspects local stack/`GLOSSARY.md` and read-only `list_projects` / `index_status` first (no `index_repository` or scans), then triages natural-language prompts on Target Clarity, Dimension/Coverage Completeness, Scenario Determinacy, and Scope Boundability. Underspecified requests pause and run the built-in read-only interview `use-base/demand-shaping-grill.md` (explicit valid `<scenario>` commands skip natural-language gating).
  2. **Preflight & Pre-Allocation Gate (`example/inspection-plan.md`)**: Once clear, maps verified scenarios, runs `validate_scope.py` + `check_preflight.py` + index freshness checks, prints the filled pre-allocation plan (`1 Subagent` per scenario, risk warnings), and **STOPS for user confirmation** before heavy scanning or spawning workers.
  3. **Per-Scenario Subagent Execution**: Parent shares `check_index_coverage` snapshot (`example/subagent-packet.md`) and dispatches **1 strictly read-only subagent per confirmed scenario** (`self` whenever `scan_*.py` or CBM MCP queries are needed, `research` strictly for parent-supplied source-only checks), deduplicates findings, scores via `score_and_gate.py` with standardized `P0/P1/P2` + `--coverage-gaps` rules (`0` once `excluded`/`stale` paths are `resolved_locally`), and outputs `Next Steps` (`Action A1`–`A12`) + `CBM-REVIEW-SUMMARY`.
- **Solo Mode (`--solo`)**: Non-interactive CI/headless mode skipping the Phase 0 confirmation gate, running inspection + scoring directly, and returning exit code `0` / `1` / `2`.

## Usage Examples

```text
/codebase-memory-guide "scan all interactive buttons/links and check API error paths" --scope apps/web/
/codebase-memory-guide scout
/codebase-memory-guide trace 18765 --scope src/
/codebase-memory-guide impact main --tier verify
/codebase-memory-guide arch,security,test-gap --scope src/ --parallel
/codebase-memory-guide audit src/ --tier auditor --solo --pass-threshold 75 --fail-on-p0 --output audit-report.md json
/codebase-memory-guide pattern "missing input validation" --scope api/
/codebase-memory-guide coverage i18n --scope frontend/ --format handoff
/codebase-memory-guide security --scope api/
/codebase-memory-guide test-gap --scope src/
/codebase-memory-guide doc-drift
```

## Layout

```text
├── CHANGELOG.md
├── LICENSE
├── README.md
├── README-zh.md
├── evals/
│   ├── evals.json
│   ├── run_self_test.sh
│   ├── trigger-eval-set.json
│   ├── fixtures/
│   │   ├── bad-reports/
│   │   ├── clean-repo/
│   │   └── defect-repo/
│   └── scripts/
│       └── verify_scripts.py
└── skills/codebase-memory-guide/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── example/
    │   ├── audit-report.md
    │   ├── delta-table.md
    │   ├── handoff-plan.md
    │   ├── impact-report.md
    │   ├── inspection-plan.md
    │   ├── report-full.md
    │   ├── subagent-packet.md
    │   └── summary-table.md
    ├── references/
    │   ├── a4-ui-rules.md
    │   ├── action-handoffs.md
    │   ├── cypher-templates.md
    │   ├── guardrails-v0.11.md
    │   ├── subagent-handoff.md
    │   └── scenarios/
    │       ├── arch.md
    │       ├── audit.md
    │       ├── coverage.md
    │       ├── doc-drift.md
    │       ├── impact.md
    │       ├── pattern.md
    │       ├── scout.md
    │       ├── security.md
    │       ├── test-gap.md
    │       └── trace.md
    ├── use-base/
    │   ├── LICENSE-mattpocock-skills
    │   └── demand-shaping-grill.md
    └── scripts/
        ├── check_preflight.py
        ├── scan_literals.py
        ├── scan_ui_elements.py
        ├── score_and_gate.py
        ├── triage_prompt.py
        ├── validate_report.py
        └── validate_scope.py
```

## License

MIT
