# Action Handoff Plan Template

Present this plan after a read-only inspection when recommending downstream edits or refactors (`A1`-`A12` in `references/action-handoffs.md`). Never modify files inside `codebase-memory-guide`; hand off only after user approval.

## Action Handoff Plan

### Target & Prerequisites

- **Project**: `<project_name>` | **Source Report**: `<report path or in-session>`
- **Blocking P0s**: `N` | **Coverage Gaps Verified**: `<Yes/No>`

### Proposed Handoff Queue

| Order | Action ID | Findings Covered | Target Scope | Downstream Skill Chain | Post-Edit Verification |
|---|---|---|---|---|---|
| 1 | `A10` | `F-01` | `src/auth/` | `reverse-skill-router` + `gstack-router` (`careful`) | `/codebase-memory-guide impact` |
| 2 | `A5` | `F-02, F-03` | `src/legacy/` | host edit tools (zero-inbound re-check) / `open-code-review-delegate` | `/codebase-memory-guide impact` |

Approve this handoff plan? (reply `y` to proceed with item 1, or specify which Action IDs to execute/skip)
