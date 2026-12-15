# Subagent Handoff Protocol

Do not assume subagents inherit MCP access or the parent conversation context.

## Parent Responsibilities Before Delegating
1. Query the graph and coverage in the parent session (`list_projects`, `index_status`, relevant `trace_path` / `search_graph`, and `check_index_coverage(project=..., paths=[...], scopes=[...])`).
2. Pass a structured context block (following `example/subagent-packet.md`) in the subagent prompt containing:
   - **Evidence Tier**: `scout` (`Scout`), `verify` (`Verify`), or `auditor` (`Auditor`)
   - **Project & Freshness**: exact `project` name, `root_path`, and `indexed_at` / `metadata.generation` (from `index_status` / `check_index_coverage`; use `unknown` if unavailable)
   - **Bounded Scope**: target directories / files / qualified symbol names
   - **Graph Findings**: key callers, callees, or Cypher results already retrieved (with `file:start_line..end_line`)
   - **Coverage Gaps**: any `partial` / `skipped` / `excluded` paths & line ranges requiring direct local reads
   - **Open Questions**: exact questions the subagent must verify against source

## Subagent Behavior & Return Contract
- If the subagent lacks MCP tools, it must never fabricate or claim MCP calls; rely on the supplied graph context and inspect exact local files (`read_file` / `grep`), prioritizing missed-coverage ranges.
- Return verified findings with exact `file:line`, changed/checked scope, unresolved coverage questions, and tests/checks run (aligned with `example/subagent-packet.md` §4).

## Per-Scenario Subagent Dispatch & Aggregation (Parent Session)
When dispatching confirmed scenarios (default for all confirmed interactive plans — whether 1 or N scenarios — and when `--parallel` is used):
1. The parent session executes `list_projects`, `index_status`, and `check_index_coverage` once before spawning workers.
2. Spawn **1 strictly read-only `invoke_subagent` per confirmed scenario** (or bounded `--scope` shard), passing the shared index/coverage snapshot (`example/subagent-packet.md`) and the scenario's checklist path (`references/scenarios/<scenario>.md`).
   - Use `TypeName: "self"` with an explicit read-only constraint (never edit files) whenever the worker must execute `scripts/scan_*.py` or direct `codebase-memory-mcp` graph queries; reserve `TypeName: "research"` strictly for pure local file inspection where the parent session already passed full graph/script context.
3. Subagents remain strictly read-only and return findings using `example/subagent-packet.md` (omitting `CBM-REVIEW-SUMMARY`).
4. The parent session deduplicates overlapping findings by `(file, line, symbol)`, runs `scripts/score_and_gate.py`, and emits the unified `example/report-full.md` + `CBM-REVIEW-SUMMARY`.
