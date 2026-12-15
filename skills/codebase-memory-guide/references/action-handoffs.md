# Action Scenarios & Downstream Skill Handoffs

`codebase-memory-guide` is strictly read-only. **Always complete the Inspection Scenario (`scout|trace|impact|arch|audit|pattern|coverage|security|test-gap|doc-drift`) first**, verify findings with `get_code_snippet` and `check_index_coverage`, and then recommend the matching **Action Scenario** below in `Next Steps`.

**Notation**: `[in-session ...]` marks a step this skill runs itself (read-only, via `use-base/`); every other item is a downstream handoff. `host edit tools` means the host agent's native editing capabilities, which require no extra skill or MCP.

**Missing downstream skills fallback**: If any downstream external skill (`simplify`, `prior-art`, `archify`, `md-review`, `project-cairn`, `openspec-sync-specs`, `openspec-update-change`, `open-code-review-delegate`, `reverse-skill-router`, `tdd`, `ask-matt`, `gstack-router`, UI skills, etc.) is not installed in the host environment, do **not** emulate its private rules inside `codebase-memory-guide`; explicitly name the missing skill and emit a self-contained structured handoff block (verified `file:line`, symbols, invariants, and verification commands) that the host agent or user can act on directly.

**AGY Dispatch Protocol (User Slash vs. Agent JIT/MOUNT)**:
- **User-facing recommendations (`Next Steps`)**: slash commands (`/md-review <path> ...`, `/codebase-memory-guide impact`, `/tdd`, `/openspec-sync-specs`) are user-only chat shortcuts — emit them for the user to confirm or run, never attempt to execute slash commands as an agent.
- **Hot-enabled global skills** (`tdd`, `md-review`, `open-code-review-delegate`, `openspec-sync-specs`, `openspec-update-change`, `prior-art`, `reverse-skill-router`, `dev-quick-test`): when continuing after user approval, `read_file` the target skill's `SKILL.md` absolute path directly.
- **`ask-matt (<subskill>)`**: resolve via `helper ask-matt <subskill>` (or `helper expand ask-matt <subskill>`) and `read_file` the returned `SKILL.md` path.
- **`gstack-router (<subskill>)`**: resolve via `helper gstack-router <subskill>` (or `helper expand gstack-router <subskill>`) and `read_file` the returned `SKILL.md` path.
- **Cold-stored JIT/MOUNT skills** (`simplify`, `ponytail`, `ponytail-review`, `archify`, `project-cairn`, `ui-ux-pro-max`, `oil-ui`, `impeccable`, `design-taste-frontend`, `modern-web-guidance`, `chrome-extensions`): invoke `helper <name>` (`MOUNT` skills can be unmounted afterward with `helper reset`).

## Action Routing Table

| ID | Action Scenario | Prerequisite Inspection | Downstream Skill Chain | Required Handoff Context |
|---|---|---|---|---|
| **A1** | Directory cleanup & architecture alignment (community / big-tech patterns) | `arch` | `prior-art` -> [in-session `use-base` interview] -> host edit tools / `git mv` -> `impact` | Tech stack, directory depth/cycles, `Current -> Target` candidates, architectural trade-offs/open questions for the in-session `use-base` interview |
| **A2** | Code simplification & post-edit polish | `audit` or `impact` | `simplify` / `ponytail` -> `impact` | Exact `file:line`, bloated/clone/tiny symbols, cognitive/line metrics, invariant behavior constraints |
| **A3** | Extract hardcoded constants (`const.*`/`config.*`) & env params (`.env`) | `coverage` + `trace` | host edit tools -> `simplify` -> `impact` | Classified literals: business constants (`const.*`/`config.*`) vs. runtime env params (`.env` + `.env.example`), live callers from `trace_path` |
| **A4** | UI / CSS token / copy redesign | `coverage` or `arch` | Routed UI skill (see A4 Routing Matrix) [+ `modern-web-guidance` / `chrome-extensions`] -> `simplify` -> `impact` | Live high-fan-in UI components (dead UI excluded), `DESIGN.md` conflicts, Baseline target, MV3 extension scope (if `manifest.json`/`chrome.*`), and itemized UI/CSS/a11y gaps per `references/a4-ui-rules.md` |
| **A5** | Dead code removal & semantic bug review | `audit` or `pattern` | host edit tools / `open-code-review-delegate` / `ponytail-review` | Zero-inbound verified symbols (non-FFI/CLI/exported), `knip` unused files/exports/deps (JS/TS), or diff/rule scope for `ocr delegate` |
| **A6** | Deep-module refactoring & domain modeling | `arch` or `audit` | [in-session `use-base` interview] -> `ask-matt` (`improve-codebase-architecture` / `codebase-design` / `domain-modeling`) -> `tdd` -> `impact` | Coupling boundaries, deep-module seam candidates, domain glossary/ADR gaps |
| **A7** | Complex bug triage & root-cause fix | `trace` or `pattern` | `ask-matt` (`diagnosing-bugs`) -> `tdd` -> `open-code-review-delegate` | Repro call chain, strict-schema / nullability exceptions, amplification/retry loops, resource leaks, upstream boundary checks |
| **A8** | Test-gap closure & QA verification | `test-gap` or `impact` | `gstack-router` (`test-audit` / `qa`) / `tdd` (+ `dev-quick-test`) | Untested high-fan-in/complex symbols, callers/mocks affected by changes, and (when a lifecycle contract doc exists) missing chain E2E & confirmation-policy assertions |
| **A9** | Documentation & spec sync | `doc-drift` or `arch` | `md-review` + host edit tools [+ `openspec-sync-specs` / `openspec-update-change`] -> `doc-drift` | Stale doc claims, undocumented entry points, lifecycle contract (`chain` / confirmation-policy) drift, and `openspec/` spec-vs-code drift |
| **A10** | Security hardening & deep protocol/exploit review | `security` or `pattern` | `reverse-skill-router` + `gstack-router` (`careful` / `guard`) | Entry-to-sink traces, auth/rate/origin/OOM guards, privileged config boundaries, upload/parser caps |
| **A11** | Shared-lib deduplication & modernization | `audit` | `gstack-router` (`deslop-shared-libs` / `modernize`) / `modern-web-guidance` (`legacy-scan`) -> `simplify` / `ponytail` -> `impact` | `SIMILAR_TO` clones, tiny over-split helpers, legacy bridge callers, and frontend legacy Web API patterns |
| **A12** | Live architecture diagramming & project memory | `arch` or `doc-drift` | `archify` + `project-cairn` | Verified module topology/`HTTP_CALLS`, architectural boundaries/rules, and enduring cross-session knowledge |

## Handoff Contracts by Action

### A1: Directory Reorganization (`arch` -> `prior-art` -> [in-session `use-base` interview] -> host edit tools / `git mv` -> `impact`)
1. Complete `arch` first to map directory nesting depth, cycles, boundaries, and legacy remnants.
2. When multiple valid layouts exist (e.g., feature-based vs. layered, barrel re-exports vs. direct imports, big-bang vs. phased migration), **do not pick arbitrarily** — run the in-session `use-base` interview (`use-base/demand-shaping-grill.md`; findings and trade-offs as input, optionally benchmarked via `prior-art`) so the user settles the target architecture before any file is moved. This step is performed by this skill, not handed off.
3. After user confirmation, apply symbol moves/renames with host edit tools or `git mv` and verify with `/codebase-memory-guide impact`.

### A2: Code Polish (`audit` / `impact` -> `simplify` / `ponytail` -> `impact`)
1. Complete `audit` (bloated, deep-nesting, tiny, or `SIMILAR_TO` clones) or `impact` (recently modified files).
2. Hand off the bounded file list, symbol names, and behavior-preservation invariants to `simplify` (or `ponytail` via `helper ponytail` when aggressive reuse ladder & minimal-test discipline are desired) to reduce complexity and duplication, then re-run `impact`.

### A3: Hardcoded Constants & Env Extraction (`coverage` + `trace` -> host edit tools -> `simplify` -> `impact`)
1. Complete `coverage` (lexical/AST literal scan + graph denoising) and `trace` (caller/config origin tracing).
2. Classify verified live literals before handing off:
   - **Business constants / enums / domain thresholds** -> target `const.*` or `config.*` module.
   - **Runtime / deployment parameters (ports, hosts, API URLs, timeouts, feature flags, secret placeholders)** -> target `.env` + `.env.example` + typed config loader (never commit real secrets).
3. Hand off exact `file:line` sites and upstream callers to host edit tools for cross-file extraction (with `.env.example` placeholder / credential setup notes when secrets are involved), `simplify` for cleanup, and re-run `impact`.

### A4-A5: UI Redesign & Dead-Code / Diff Review
- **A4 (Routed UI Redesign -> `simplify` -> `impact`)**:
  1. **Triage & sequence first**: if scope trimming, retired feature/style removal, monolithic route splitting (`A1`), shared boundary/gateway consolidation (`A6`), or dead-code / dead-UI elimination (`A5`) co-occur with UI redesign, settle scope and structural boundaries first and freeze `DESIGN.md` conflicts before running `A4` to prevent multi-round CSS/DOM churn. For narrow, explicit edits (copy tweak, single color/spacing change), skip `A4` and apply directly or route to `A2`.
  2. **Package exact `coverage`/`arch` context**: pass only live high-fan-in UI components (excluding dead UI) plus verified gaps from `references/a4-ui-rules.md` (gamut/polarity/stepped-surface/`scroll-padding`, scoped selectors/controls/Toast/chevron/drawer triad, a11y/label-parity/DOM-depth/dead-CSS).
  3. **A4 Routing Matrix — select ONE primary design workflow (mutually exclusive)**:
     - Commercial landing page, company showcase, or marketing site -> `design-taste-frontend` (`taste-skill`).
     - Existing product UI refinement, multi-surface / native iOS or Android, or targeted passes (`polish`, `harden`, `critique`, `audit`, `distill`) -> `impeccable`.
     - Three-direction side-by-side comparison, screenshot/prototype fidelity, or tool/dashboard workflow redesign -> `oil-ui`.
     - Palette, typography, chart-type, or stack-token lookup only -> `ui-ux-pro-max` (`scripts/search.py` as read-only reference; do not stack with another primary design workflow).
  4. **Orthogonal Web & Extension Layer (additive when applicable)**:
     - Web frontend (`HTML`/`CSS`/client `JS`): run `modern-web-guidance` (`search` -> `retrieve`) **before** authoring UI code to enforce native platform APIs and Baseline-target fallbacks (check project `AGENTS.md`/`CLAUDE.md` Baseline policy).
     - Chrome extension (`manifest.json`, `chrome.*`, `service_worker`, `side_panel`, `content_scripts`): pair with `chrome-extensions` for MV3, CSP, and gesture/state constraints.
  5. **Close with `simplify` -> `impact`**: prune unused CSS module classes and redundant DOM wrapper nesting after UI edits, then verify build/tests and target coverage thresholds (`CSS` / `i18n` / contrast).
- **A5 (`audit` / `pattern` -> host edit tools / `open-code-review-delegate` / `ponytail-review`)**: Delete verified zero-inbound symbols (and `knip`-confirmed unused files/exports/dependencies in JS/TS repos) with host edit tools (re-check inbound callers immediately before deleting), pass diff/rule boundaries to `open-code-review-delegate`, or dispatch `ponytail-review` (via `helper ponytail-review`) to check whether untouched files break from removed exports/fields.

### A6-A12: Extended Engineering, QA, Docs & Security Workflows
- **A6 ([in-session `use-base` interview] -> `ask-matt` (`improve-codebase-architecture` / `codebase-design` / `domain-modeling`) -> `tdd` -> `impact`)**: Run the in-session `use-base` interview first with the `arch` boundary violations and `cycles` as input (performed by this skill, not handed off), then hand off to `ask-matt` subskills to design deep modules and domain models, verify with `tdd`, and finish with `impact`.
- **A7 (`ask-matt` (`diagnosing-bugs`) -> `tdd` -> `open-code-review-delegate`)**: Pass the exact `trace_path` call chain and `pattern` omission site (including strict-schema DTO rejections, nullable-to-`NOT NULL` persistence traps, unhandled boundary exceptions, amplification/retry-storm chains, and resource-leak/idempotency gaps) so debugging starts from verified boundaries.
- **A8 (`gstack-router` (`test-audit` / `qa`) / `tdd` / `rpa-wsl devtools` [+ `dev-quick-test`])**: Pass ranked zero-test hotspots from `test-gap` (excluding dead code) or `impact` `HIGH` callers. When a lifecycle contract doc (e.g., `docs/lifecycle.md`) exists, treat its declared chains as the E2E acceptance baseline (covering transitions, confirmation-policy behavior, and target browser matrices). For UI interaction coverage (`scan_ui_elements.py`) requiring runtime occlusion (`getBoundingClientRect`/`getComputedStyle`) or live HTTP API response verification, pass element selectors and expected endpoints directly to `rpa-wsl devtools` (`take_snapshot` / `get_css_styles` / `list_network_requests` / `evaluate_script` / `lighthouse_audit` via `rpa-wsl-cli`), `gstack-router` (`qa`), or Playwright E2E (no always-on `chrome-devtools` MCP required).
- **A9 (`md-review` + host edit tools [+ `openspec-sync-specs` / `openspec-update-change`] -> `doc-drift`)**: Pass verified doc-drift findings (`file:line` in doc + code evidence, undocumented entries, and lifecycle contract chain/policy drift) to `md-review` for read-only quality inspection, then apply verified documentation updates via `host edit tools` (or hand off `openspec/` specification drift to `openspec-sync-specs` / `openspec-update-change`), and finish by re-running `/codebase-memory-guide doc-drift`.
  - **Per-Document `md-review` Handoff** (`md-review` reviews ONE document per invocation and has its own review-plan gate; this skill only emits the commands, never runs it inside a subagent):

    | Document | Command | Scenario mapping | Input carried |
    |---|---|---|---|
    | `<doc path>` | `/md-review <path> [scenario] --dimensions <n,...> --format summary` | `docs/adr/*` -> `adr`; API docs -> `api`; technical design -> `tdd`; architecture description -> `add`; `README`/other -> omit scenario (generic) | verified stale claims (`file:line` in doc + code evidence) |

  - **Dimension de-duplication**: `md-review` dimension 4 (`References`) overlaps this skill's claim-vs-code checks; suggest `--dimensions` excluding already-verified items (e.g., `1,2,3,5,6`) unless broken-link checking is also wanted.
  - **Read-only contract**: only recommend `--format summary` or `full`; never recommend `--format fix` from this skill. If `md-review` is unavailable, output the table with a note that document-quality review requires `md-review`.
- **A10 (`reverse-skill-router` + `gstack-router` (`careful` / `guard`))**: Pass verified `Entry -> Auth/RateLimit/Validation -> Sink` traces from `security`/`pattern` (covering command/SQL injection, upload/parser caps, privileged/system config boundaries, and endpoint DoS/OOM guards) for adversarial review and wrap edits under `gstack-router` (`careful` / `guard`).
- **A11 (`gstack-router` (`deslop-shared-libs` / `modernize`) / `modern-web-guidance` -> `simplify` / `ponytail` -> `impact`)**: Route by scope—Web frontend DOM, CSS, and legacy Web APIs go to `modern-web-guidance` (`legacy-scan` -> `retrieve`); shared-library `SIMILAR_TO` clones, legacy wrappers, and non-frontend upgrades go to `gstack-router` (`deslop-shared-libs` / `modernize`). Close with `simplify` (or `ponytail`) and `impact`.
- **A12 (`archify` + `project-cairn`)**: Pass verified module topology, `boundaries`/`layers`, and `HTTP_CALLS` edges to `archify` for code-backed interactive HTML architecture diagrams, and hand off enduring architectural rules and cross-session findings to `project-cairn` (does not include `md-review` or `grill-with-docs`).
