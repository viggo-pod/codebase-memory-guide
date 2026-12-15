# Scenario: `arch` — Boundaries, Directory Depth & Migration Checks

Default Evidence Tier: **Tier 3 (`Auditor`)**

## 1. Intent & Triggers

- Architecture boundary, coupling, cluster, and circular dependency audit.
- Cross-module structural & contract consistency checks:
  - Shared boundary & state duplication across sibling entry points (e.g., duplicated auth/locale/bootstrap logic, monolithic route or handler modules, or fragmented UI shells when auditing frontend workspaces).
  - Client/service gateway convergence & write-DTO isolation (scattered direct transport calls vs. unified domain gateways; mutation endpoints/schemas rejecting read-only or persistence-managed fields via strict schema validation).
  - Entry-to-target navigation anchoring (when auditing multi-level UI routes: entry label vs. target title parity and consistent `N1 -> N2 -> N3` parent-child back/breadcrumb anchoring across user/admin roles, where `N1`/`N2`/`N3` denote root/list/detail levels).
- Directory nesting depth & cross-layer dependency diagnosis (preparing for directory reorganization).
- Legacy migration verification (confirming deprecated adapters, retired feature flags, legacy wrappers, or removed modules are completely deleted and listing remaining cleanup).

## 2. Tool Boundary & Anti-Patterns

- **Read-only boundary**: `arch` diagnoses directory nesting, misplaced files, and legacy remnants, and outputs a migration/reorganization mapping in `Next Steps` — **never move files (`git mv`) or edit code inside this skill**.
- Remember `get_architecture(aspects=["cycles"])` scans the whole graph regardless of `path` (v0.11.x); always verify whether a reported cycle falls inside `--scope` via source reads.
- When updating ADRs via `manage_adr(project=...)`, read first with `mode="outline"` or `mode="get"`, then prefer `mode="set_sections"` (`section_updates={...}`) over `mode="update"` (which overwrites the full document).

## 3. Execution Steps

1. Run `list_projects` (get `project`) + `index_status(project=...)`.
2. Run `get_architecture(project=..., aspects=["overview", "boundaries", "layers", "routes", "clusters", "cycles"], path=...)` (pass `path` when `--scope` is set, noting `cycles` is repo-wide).
3. **Directory nesting, shared boundaries & API isolation**:
   - Inspect directory nesting depth, tech-stack layout conventions, and cross-layer imports from `boundaries` / `layers` / `clusters` (supplement with local directory listing for non-code assets) and record competing reorganization trade-offs.
   - Check monolithic handler/route modules, scattered direct transport calls bypassing a shared domain gateway, and mutation payloads forwarding persistence-managed fields into strict write schemas.
   - When UI routing is in scope: check duplicated sibling shells/layouts, navigation-entry vs. target-page title parity, and multi-tier `N1 -> N2 -> N3` parent anchoring across shared routes (`routes` aspect + source verification).
4. **Legacy migration / remnant check** (when verifying a target migration):
   - Search old symbols/entry points via `search_graph(project=..., query=...)` / `name_pattern` + `search_code(project=..., pattern=...)` / `grep` for deprecated imports/configs/routes.
   - Trace remaining inbound callers with `trace_path(project=..., function_name=..., direction="inbound", include_tests=true)`.
5. Run `check_index_coverage(project=..., paths=[...], scopes=[...])`.

## 4. Verification Gate

- Confirm every reported boundary violation, cycle, or legacy remnant against actual source files (`get_code_snippet` / `read_file`).
- Inspect any `excluded` / `skipped` / `partial` files directly.

## 5. Output & Next Steps

- Fill `example/audit-report.md` (focusing on boundaries, cycles, directory depth findings, and legacy remnants).
- **Next Steps**:
  - For directory reorganization: provide an explicit `Source Path -> Target Path` mapping table + affected import list, and hand off via **Action A1** (`references/action-handoffs.md`) — benchmarking layouts (`prior-art`) and settling architectural choices with the user (in-session `use-base` interview) before applying edits with host edit tools / `git mv` + `impact`.
  - For duplicated shared boundaries, monolithic modules, scattered transport calls, or strict write-DTO boundary violations: hand off target boundaries via **Action A1** / **A6** / **A7** (`references/action-handoffs.md`) before downstream UI work (**Action A4** when UI files are affected).
  - For legacy removal (deprecated adapters, retired feature flags, removed modules): list exact files/callers to retire and suggest recording the decision via `manage_adr`.
  - For live architecture diagramming or persistent cross-session architecture memory: hand off verified module topology, boundaries, and `HTTP_CALLS` via **Action A12** (`archify` + `project-cairn`).
