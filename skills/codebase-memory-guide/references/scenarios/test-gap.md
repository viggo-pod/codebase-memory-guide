# Scenario: `test-gap` — High-Risk & Zero-Test Coverage Scan

Default Evidence Tier: **Tier 2 (`Verify`)** — upgrade to **Tier 3 (`Auditor`)** for exhaustive release test audits, completing all pagination and direct-reading excluded test paths.

## 1. Intent & Triggers

- Identify high-fan-in, high-complexity, or recently changed core functions that lack direct or upstream test callers.
- Prioritize which modules need unit/integration tests before refactoring or release.

## 2. Tool Boundary & Anti-Patterns

- **CRITICAL (`trace_path` excludes tests by default)**: always pass `include_tests=true` to `trace_path` during `test-gap`; omitting it produces false-positive "no test callers" claims.
- **Dynamic test runners & fixture discovery**: CBM records static call edges from test files; parameterized tests, reflection, or external E2E suites may call targets indirectly. Always cross-check test directories with `search_code` / `grep` before claiming "zero test coverage".
- Exclude confirmed dead code (`audit` zero-inbound non-entry symbols) from test-writing recommendations.

## 3. Execution Steps

1. Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)`.
2. **Risk-target discovery**:
   - Run `get_architecture(project=..., aspects=["hotspots"], path=<scope>)` or `query_graph(project=..., query=...)` fan-in/complexity templates (`references/cypher-templates.md` §2/§3/§5 — lower `>= 20` thresholds on small repos, adding `AND f.file_path STARTS WITH '<scope>'` when `--scope` is set).
   - When scoped to a git diff, run `detect_changes(project=..., scope="impact")` (or `detect_changes(project=..., scope="tests")` for test-impact mapping; note `detect_changes.scope` is distinct from `--scope`).
3. **Test-caller check**:
   - For top risk symbols, run `trace_path(project=..., function_name=..., direction="inbound", depth=3, include_tests=true)` (increase up to `depth=5` as needed) and check whether any caller lives under test paths (`tests/`, `*_test.*`, `*.spec.*`).
   - Cross-check with `search_code(project=..., pattern=..., path_filter=...)` / `grep` in test files for dynamic/string references or fixtures.
   - **Lifecycle-Aware Gate (optional, when a lifecycle/interaction contract doc such as `docs/lifecycle.md` exists)**: verify via `search_code` / `grep` / `read_file` (since E2E assertions sit outside static AST edges) that each declared chain maps to an active E2E spec; when in diff scope (`detect_changes` was run), flag touched entry points whose chain lacks E2E assertions or confirmation-policy coverage.
4. Run `check_index_coverage(project=..., paths=[...], scopes=[...])` passing both source and test directories (tests are often marked `excluded` via `.gitignore` / `.cbmignore`).

## 4. Verification Gate

- Confirm untested core symbols via `get_code_snippet(project=..., qualified_name=...)` and direct test-directory `grep` / `read_file` before listing them as coverage gaps.

## 5. Output & Next Steps

- Fill `example/audit-report.md` ranking untested hotspots by fan-in, complexity, and change risk.
- **Next Steps**: hand off prioritized test targets via **Action A8** (`references/action-handoffs.md` -> `gstack-router` (`test-audit` / `qa`) / `tdd` [+ `dev-quick-test`]).
