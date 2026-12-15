# Cypher Query Templates (`query_graph`)

Always call `get_graph_schema(project=..., diagnostics="full")` first when querying unfamiliar properties or edge types.
- **Scope filtering (`--scope`)**: add `AND f.file_path STARTS WITH '<scope>'` in the `WHERE` clause when `--scope` is set.
- **Pagination**: `LIMIT` bounds query computation, and `max_rows` (default 200) controls visible page size; always check `has_more` / `next_cursor` (or re-run without `cursor` on `stale_cursor`).
- **Methods**: `:Function` excludes class methods (`:Method`). Replace `(f:Function)` with `(f)` plus `WHERE (f:Function OR f:Method)` when auditing class-heavy OOP codebases.

## 1. Dead Code & Isolated Nodes

> Exclude `is_exported = true` (public APIs), `is_test = true`, and `lines = 0` (builtin stubs), and cross-check `IMPORTS`, `OVERRIDE`, `IMPLEMENTS`, `DEFINES_METHOD`, `CONFIGURES`, and `Route` handlers in source before flagging dead code. Note that `NOT EXISTS { ... }` in CBM Cypher only supports single-hop `(var)-[:TYPE]->()` / `(var)<-[:TYPE]-()` without inner `WHERE` clauses.

```cypher
-- 严格入度为 0 的非入口、非导出、非测试函数（死代码候选，需源码核实 FFI/装饰器/动态派发）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.is_entry_point = false
  AND f.is_exported = false
  AND f.is_test = false
  AND f.lines > 0
  -- 可选 scope 过滤：AND f.file_path STARTS WITH '<scope>'
  AND NOT EXISTS { (f)<-[:CALLS]-() }
  AND NOT EXISTS { (f)<-[:USAGE]-() }
  AND NOT EXISTS { (f)<-[:CALL_REFERENCE]-() }
RETURN f.name, f.file_path, f.start_line, f.end_line, f.lines
ORDER BY f.lines DESC
LIMIT 50

-- 完全孤立节点（入度为 0 且出度为 0 的非入口、非导出、非测试函数）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.is_entry_point = false
  AND f.is_exported = false
  AND f.is_test = false
  AND f.lines > 0
  AND NOT EXISTS { (f)<-[:CALLS|USAGE|CALL_REFERENCE]-() }
  AND NOT EXISTS { (f)-[:CALLS|USAGE|CALL_REFERENCE]->() }
RETURN f.name, f.file_path, f.start_line, f.end_line, f.lines
ORDER BY f.lines DESC
LIMIT 50
```

## 2. Fan-In / Fan-Out Hotspots

> `fan_in` below counts direct `[:CALLS]` edges; switch to `[:CALLS|USAGE]` when callback references are equally critical, and lower the `>= 20` threshold on small repositories.

```cypher
-- 高扇入核心函数/方法（改动影响半径大）
MATCH (f)<-[:CALLS]-(c)
WHERE (f:Function OR f:Method) AND f.is_test = false
WITH f, count(c) AS fan_in
WHERE fan_in >= 20
RETURN f.name, f.file_path, f.start_line, f.end_line, fan_in
ORDER BY fan_in DESC
LIMIT 20

-- 高扇出编排函数/方法（潜在职责过多或过长）
MATCH (f)-[:CALLS]->(g)
WHERE (f:Function OR f:Method) AND f.is_test = false
WITH f, count(g) AS fan_out
WHERE fan_out >= 20
RETURN f.name, f.file_path, f.start_line, f.end_line, fan_out
ORDER BY fan_out DESC
LIMIT 20
```

## 3. Complexity, Bloated & Callback-Nesting Hotspots

> Note: The graph does not store callback nesting depth directly. Use high `cognitive` + `fan_out` as candidates, then verify callback nesting depth in source via `get_code_snippet`.

```cypher
-- 单函数/方法臃肿与高圈复杂度、认知复杂度候选（含地狱回调候选）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.is_test = false
  AND (f.complexity >= 20 OR f.cognitive >= 25)
RETURN f.name, f.file_path, f.start_line, f.end_line, f.lines, f.complexity, f.cognitive
ORDER BY f.cognitive DESC, f.complexity DESC
LIMIT 30

-- 过碎小函数候选（行数极少且非空桩，需结合调用频次判断是否过度拆分）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.lines > 0 AND f.lines <= 3
  AND f.is_entry_point = false AND f.is_exported = false AND f.is_test = false
RETURN f.name, f.file_path, f.start_line, f.end_line, f.lines
ORDER BY f.file_path, f.start_line
LIMIT 50
```

## 4. Similar Functions & Cross-Service HTTP Edges

```cypher
-- 相似函数簇（先调用 get_graph_schema 确认 SIMILAR_TO 或 SEMANTICALLY_RELATED 边）
MATCH (a:Function)-[r:SIMILAR_TO]->(b:Function)
RETURN a.name, a.file_path, a.start_line, b.name, b.file_path, b.start_line, r.jaccard
LIMIT 30

-- 语义关联补充候选（若图谱包含 SEMANTICALLY_RELATED 边）
MATCH (a:Function)-[r:SEMANTICALLY_RELATED]->(b:Function)
WHERE r.score >= 0.8
RETURN a.name, a.file_path, a.start_line, b.name, b.file_path, b.start_line, r.score
ORDER BY r.score DESC
LIMIT 30

-- 跨服务 HTTP 调用边
MATCH (a)-[r:HTTP_CALLS]->(b)
RETURN a.name, a.file_path, b.name, b.file_path, r.url_path, r.via
LIMIT 20
```

## 5. Test-Gap & Route Candidates

```cypher
-- 高复杂度非测试函数候选（配对 trace_path(include_tests=true) 与下方测试边查询筛选无测试覆盖目标）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.is_test = false
  AND f.lines > 0
  AND f.complexity >= 10
OPTIONAL MATCH (t)-[:CALLS|USAGE]->(f)
WITH f, count(t) AS total_callers
RETURN f.name, f.file_path, f.start_line, f.end_line, f.complexity, total_callers
ORDER BY f.complexity DESC
LIMIT 30

-- 已被测试节点（is_test = true）直接调用的生产函数清单（用于与高风险候选做差集）
MATCH (t)-[:CALLS|USAGE]->(f)
WHERE t.is_test = true AND (f:Function OR f:Method) AND f.is_test = false
RETURN f.name, f.file_path, count(t) AS test_refs
ORDER BY test_refs DESC
LIMIT 50

-- 路由节点与处理器映射概览
MATCH (r:Route)
RETURN r.name, r.method, r.file_path, r.start_line
ORDER BY r.file_path, r.start_line
LIMIT 50
```

## 6. Security Surface: Route-to-Sink & Boundary Candidates

```cypher
-- 枚举入口路由与其直接下游调用目标（用于配合 trace_path 核对鉴权、限流与参数校验覆盖情况）
MATCH (r:Route)-[:CALLS]->(h)
RETURN r.name, r.method, r.file_path, h.name, h.file_path, h.start_line
ORDER BY r.file_path, r.start_line
LIMIT 100

-- 定位入口路由或公开导出处理器（后续由 search_code + trace_path 做敏感 Sink 差集审计）
MATCH (f)
WHERE (f:Function OR f:Method)
  AND f.is_test = false
  AND (f.is_entry_point = true OR f.is_exported = true)
RETURN f.name, f.file_path, f.start_line, f.end_line
ORDER BY f.file_path, f.start_line
LIMIT 100
```
