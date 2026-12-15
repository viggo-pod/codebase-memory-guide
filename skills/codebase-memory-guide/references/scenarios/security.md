# Scenario: `security` — Attack Surface & Trust-Boundary Trace

Default Evidence Tier: **Tier 2 (`Verify`)** — upgrade to **Tier 3 (`Auditor`)** for full attack-surface audits, completing all `has_more` pagination and direct-reading every `partial` / `skipped` / `excluded` path.

## 1. Intent & Triggers

- Map external entry points (HTTP/RPC routes, CLI handlers, file parsers, webhooks) to sensitive sinks:
  - **Command & argument injection**: subprocess/shell execution and media/CLI wrappers.
  - **SQL & query-builder injection**: raw queries, dynamic column/sort interpolation, unescaped wildcards.
  - **SSRF & outbound request abuse**: user-supplied URLs or hosts reaching outbound HTTP/RPC clients without protocol and private/metadata-IP allowlists.
  - **Path traversal & arbitrary filesystem access**: unvalidated user path segments joined into file read/write targets without canonical root confinement.
  - **File upload & parser abuse**: arbitrary file/script upload, extension/MIME spoofing, decompression bombs, unsafe deserialization, and XXE.
  - **Privilege & system-config boundary leaks**: host/OS paths, runtime caps, or privileged settings exposed to lower-privilege or public endpoints.
  - **Endpoint DoS / OOM / QPS amplification**: public, batch, upload, or compute-heavy routes lacking rate limits, size limits, or pagination caps.
- Verify whether authentication, authorization, origin/CSRF checks, rate limiting, and schema validation sit on every path between untrusted inputs and sensitive sinks.

## 2. Tool Boundary & Anti-Patterns

- **Graph topology is not taint analysis**: CBM traces call edges (`CALLS`, `HTTP_CALLS`) and entry/sink candidates, not data-flow sanitization inside expressions. Always read source via `get_code_snippet` to verify actual sanitization/auth checks.
- **Boundary checks may live in middleware**: never flag an endpoint as unauthenticated or unthrottled without tracing `trace_path(project=..., function_name=..., direction="inbound")` to routers/middleware/decorators.

## 3. Execution Steps

1. Run `list_projects` (match `root_path` to get `project`) + `index_status(project=...)`.
2. **Entry & sink discovery**:
   - Use `search_graph(project=..., file_pattern=<scope>)` / `get_architecture(project=..., aspects=["entry_points", "routes", "boundaries"], path=<scope>)` and `query_graph` `(r:Route)` (see `references/cypher-templates.md` §6) to enumerate external handlers and public routes within `--scope`.
   - In parallel, run `search_code(project=..., pattern=..., path_filter=<scope>, regex=true)` / `grep` across sensitive domains:
     - Exec/Eval: `spawn|execFile|execSync|exec\(|subprocess|os\.system|exec\.Command|ProcessBuilder|Runtime\.getRuntime|eval\(|shell:\s*true`
     - SQL/Deser: `SELECT\s+.*(%s|\$\{|\+)|sql\.raw|executeRaw|queryRaw|pickle\.loads|yaml\.(unsafe_)?load\(|DOMParser|xml\.etree`
     - SSRF/Outbound: `fetch\(|axios|requests\.(get|post|request)|http\.Get|urllib`
     - Upload/FS/Traversal: `multipart|writeFile|path\.join|path\.resolve|realpath|extname|mimetype|unzip|tarfile|chmod`
     - Config/Secrets: `process\.env|getenv|API_KEY|SECRET|TOKEN|PRIVATE_KEY|PASSWORD`
     - Bounds/Rate: `rateLimit|throttle|maxBytes|pageSize|limit`
3. **Trust-boundary tracing** (`depth` is an integer 1–15):
   - From sensitive sinks: run `trace_path(project=..., function_name=..., direction="inbound", depth=4)` (increase up to `depth=6` if needed) to verify auth, origin, rate-limit, and input-validation guards exist on all callers.
   - From public/mutating handlers: run `trace_path(project=..., function_name=..., direction="outbound", depth=3)` (up to `5`) to see reached sinks, config writes, and compute-heavy calls.
   - Cross-service boundaries: run `trace_path(project=..., function_name=..., mode="cross_service")` separately to trace downstream service hops.
4. Run `check_index_coverage(project=..., paths=[...], scopes=[...])` on all inspected entry, middleware, and sink paths.

## 4. Verification Gate

- Inspect middleware, decorators, and handler bodies via `get_code_snippet(project=..., qualified_name=..., source_mode="full")` or `read_file` to verify domain-specific defenses:
  - **Commands**: shell disabled, leading `-`/null-byte argument checks, protocol allowlists, hard timeouts + kill signals.
  - **SQL**: parameterized bindings, static enum allowlists for dynamic sort/column names.
  - **SSRF**: scheme allowlists (`https`/`http`), DNS resolution checks blocking loopback/private/link-local/metadata IPs, and redirect re-validation.
  - **Path traversal**: canonicalize resolved paths (`realpath`) and assert containment inside intended base directories.
  - **Uploads/parsers**: magic-byte + full decoder validation (never trust client filename/MIME), non-executable storage isolation, size/pixel/count ceilings, and external entity/safe-loader settings.
  - **Config/permissions**: role separation between system-level caps/infra settings and web-admin settings; field allowlists preventing privilege escalation or secret leakage.
  - **Availability**: rate limits and payload/batch/pagination bounds on public and high-cost endpoints.
- Inspect any `partial`, `skipped`, or `excluded` security-sensitive files directly.

## 5. Output & Next Steps

- Fill `example/audit-report.md` with confirmed Entry -> Guard -> Sink paths, missing trust-boundary checks, and shared middleware fixes.
- **Next Steps**: hand off deep vulnerability/protocol exploitation checks via **Action A10** (`references/action-handoffs.md` -> `reverse-skill-router` + `gstack-router` (`careful` / `guard`)), or diff-level security review via **Action A5** (`open-code-review-delegate`).
