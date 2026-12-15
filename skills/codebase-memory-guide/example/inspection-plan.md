# Inspection Plan Template

Fill in this template during Phase 0 **only after the prompt passes the 4-dimension quality gate** and preflight probes, and **present it for user confirmation before running heavy scans or spawning subagents (all interactive modes; `--solo` skips printing and approval)**. If a natural-language prompt fails clarity/coverage triage, do **not** use this template — run the built-in interview in `use-base/demand-shaping-grill.md` instead.

## Inspection Plan

### 1. Project, Intent & Index Overview

- **Project**: `<project_name>` | **Root**: `<root_path>` | **Default Scope**: `<--scope or full repo>`
- **Prompt Intent Summary**: `<1-line summary of the request & runtime/semantic boundary exclusions>`
- **MCP Status**: `<Online (list_projects OK) | Offline>` | **MCP Configured**: `<Yes/No>`
- **Index Status**: `<status>` | **Indexed At**: `<indexed_at>` | **Repo Latest**: `<repo_latest_at>`
- **Index Freshness**: `<fresh | possibly_stale_watch_active | stale | unknown>` | **Watcher**: `<watch>`
- **Dispatch Policy**: `<1 strictly read-only Subagent per confirmed scenario (N recommended)>`

### 2. Recommended Scenarios Pre-Allocation

| Selection | Scenario | Prompt Intent / Focus | Evidence Tier | Scope | Worker | Priority |
|---|---|---|---|---|---|---|
| `Recommended` | `<scenario_1>` | `<matched requirement & checklist focus>` | `Scout \| Verify \| Auditor \| Hybrid` | `<scope>` | `1 Subagent (read-only)` | `P0 \| P1 \| P2` |
| `Optional` | `<scenario_2>` | `<optional follow-on domain if helpful>` | `Scout \| Verify \| Auditor \| Hybrid` | `<scope>` | `1 Subagent (read-only)` | `P1 \| P2` |

### 3. Risk Warnings

- This inspection is **strictly read-only**; no source files, symbols, or directories will be modified.
- Any `partial`, `skipped`, `excluded`, or `stale` paths from `check_index_coverage` will be verified via direct local reads/greps before negative claims.
- Static AST and lexical scans cannot measure browser-computed CSS occlusion (`z-index`/`boundingBox`), runtime conditional visibility, or live HTTP API responsiveness; any such UI metrics will be labeled `Static Heuristic (Needs Browser Verification)` for downstream browser QA (`Action A8`).
- Pure semantic business-logic bugs outside AST/call-graph reach are flagged for handoff to `open-code-review-delegate`.

Confirm which scenarios to run? (reply `y` to run all `Recommended` scenarios with 1 read-only subagent per scenario, or specify which scenarios/scopes/tiers to run or skip)
