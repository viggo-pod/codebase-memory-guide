# Scenario: `pattern` — Contract Gaps & Anti-Pattern Hybrid Scan

Default Evidence Tier: **Tier 2 (`Verify`)** — upgrade to **Tier 3 (`Auditor`)** for exhaustive cross-module audits, when pagination (`has_more`) continues across pages, or when `check_index_coverage` reports gaps requiring direct reads.

## 1. Intent & Triggers

- Scan for structural/contract omissions and runtime stability anti-patterns:
  - Public/executor/handler functions missing input validation, parameter bounds, or schema guards (unhandled boundary exceptions / runtime traps).
  - Client-to-server DTO / persistence contract mismatches: strict write schemas rejecting read-only persistence fields, and nullable or empty inputs written into `NOT NULL` / non-empty DB columns or typed models without normalization.
  - Amplification, retry-storm & resource-leak loops: unstable reactive/effect dependencies causing UI request bursts, unthrottled polling/retry loops without backoff, N+1 query/cache stampedes, or unclosed DB transactions, locks, and file/network handles.
  - Async/reliability gaps: missing idempotency keys on async consumers/webhooks, passive `timeout`/`sleep` blocking waits, or unbounded batch reads/buffers risking request hangs or OOM.
  - Missing error propagation or silent fallback chains across call boundaries.

## 2. Tool Boundary & Anti-Patterns

- **Graph cannot read semantic intent**: CBM does not know whether a function *should* validate a parameter or whether a `timeout` is passive/blocking. Use the graph to find **public entry points, executors, and high-fan-in boundaries**, then inspect actual code via `search_code` / `grep` / `get_code_snippet`.
- **Pure business-logic bugs** (off-by-one, wrong formula, inverted condition, race condition): CBM only narrows down the call surface; delegate deep semantic bug review to `open-code-review-delegate` in `Next Steps`.

## 3. Execution Steps

1. Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)`.
2. **Candidate discovery**:
   - Use `search_graph(project=..., file_pattern=<scope>)` / `get_architecture(project=..., aspects=["entry_points", "hotspots"], path=<scope>)` to list entry points, API/CLI handlers, and executor functions within `--scope`.
   - In parallel, run `search_code(project=..., pattern=..., path_filter=<scope>, regex=true)` / `grep` for cross-stack pattern markers (e.g., `timeout|sleep|poll|setInterval|useEffect|except Exception|err == nil|NOT NULL|additionalProperties|\.strict\(|nullable|JSON\.parse|transaction|idempotenc`).
3. **Boundary tracing**: for each matching handler, strict/nullable schema, transaction/async consumer, reactive loop, or wait site, run `trace_path(project=..., function_name=..., direction="inbound", depth=3)` (increase up to `5` as needed) to inspect upstream callers and verify whether validation, null normalization, idempotency, or concurrency/rate control already exists at a shared boundary.
4. Read exact bodies via `get_code_snippet(project=..., qualified_name=..., source_mode="auto")` (pass `source_mode="full"` for >200-line bodies).
5. Run `check_index_coverage(project=..., paths=[...], scopes=[...])` on all inspected scopes; if upgrading to Tier 3 (`Auditor`), finish all `has_more` pagination and direct-read every `partial` / `skipped` / `excluded` path.

## 4. Verification Gate

- Never flag "missing validation" without checking upstream callers (`trace_path(direction="inbound")`) — validation may live at the caller or schema middleware layer.

## 5. Output & Next Steps

- Fill `example/audit-report.md` with exact symbol, missing contract / anti-pattern, upstream check result, and shared-boundary fix suggestion.
- **Next Steps**: recommend adding schema/boundary validation or resource cleanup at the shared caller, replacing passive waits with event/condition-driven wakes, and routing fixes via **Action A5** / **A7** / **A10** (`references/action-handoffs.md` -> `open-code-review-delegate`, `diagnosing-bugs` + `tdd`, or `reverse-skill-router`).
