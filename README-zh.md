<div align="center">

# 🧠 codebase-memory-guide

面向 [codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp)（`v0.11.0+` / `v0.12.1`）的多场景代码图谱审查 Skill（严格只读审查 + `Next Steps` 动作交接）。

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)](skills/codebase-memory-guide/SKILL.md)

**[English](README.md) · [简体中文](README-zh.md)**

</div>

## 核心设计原则

- **严格只读审查**：本 Skill 仅执行图谱与源码核实，不直接修改代码、删除死代码或移动目录；所有修复、重构与目录整理动作统一输出在 `Next Steps`（可生成 `example/handoff-plan.md`），交由宿主原生编辑工具、`simplify` 或 `open-code-review-delegate` 执行。
- **需求质量体检、内置需求打磨与 CI Solo 模式**：Phase 0 先只读探查本地栈/`GLOSSARY.md` 与 `list_projects` / `index_status`（`Facts First`，严禁未过门禁前触发 `index_repository`），再对自然语言请求执行目标明确度、维度与覆盖完整度、场景确定性及范围可定界性 4 维体检（显式合法 `<scenario>` 命令豁免）。未达标则暂停扫描，直接执行内置只读访谈 `use-base/demand-shaping-grill.md`（改写自第三方 MIT 授权 skill，版权声明见 `use-base/LICENSE-mattpocock-skills`）；达标请求经 `validate_scope.py`、`check_preflight.py` 后输出 `example/inspection-plan.md` 暂停等待用户确认走哪些场景（`--solo` 跳过确认），最后以 `score_and_gate.py` 与 `validate_report.py` 输出量化健康分与退出码（`0`/`1`/`2`）。
- **每确认场景 1 子 Agent 并发编排**：支持单场景、逗号分隔多场景或 `full`/`all` 套件（`arch,audit,pattern,coverage,security,test-gap,doc-drift`），由主会话统一检查索引与覆盖率后按“每确认场景 1 个只读子 Agent”并发派发（`references/subagent-handoff.md`），并在主会话聚合去重。
- **按需加载与脚本化架构**：`SKILL.md` 负责路由、Evidence Tiers 与护栏；场景清单（`references/scenarios/*.md`）、外源内置基座（`use-base/*.md`）、模板（`example/*.md`）与确定性脚本（`scripts/*.py`）按需加载执行。
- **明确图谱、文本与运行态边界**：拓扑、调用链、影响面、死代码与复杂度候选走图谱；字面量、CSS/i18n 覆盖率、静态 UI 交互入口与语义反模式以 `scan_literals.py` / `scan_ui_elements.py` / `search_code` / `grep` 为主、图谱去噪为辅；纯业务逻辑 bug 转交 `open-code-review-delegate`，浏览器遮挡与真实 HTTP 响应通过 `Action A8` 交接 QA 实测。

## 10 种审查场景（+ 11 个操作交接场景）

| 场景 (`scenario`) | 审查重点 | 默认证据级别 |
|---|---|---|
| `scout` | 新仓库快速摸底、入口与热点定位 | Tier 1 (`Scout`) |
| `trace` | 上下游调用链、跨服务 `HTTP_CALLS`、端口/配置字面量溯源 | Tier 2 (`Verify`) |
| `impact` | 改前 `detect_changes` 影响面评估、改后 `compare_graphs` 回归对比 | Tier 2 (`Verify`) |
| `arch` | 模块边界、聚类、环依赖、目录层级过深诊断、旧链路迁移核验 | Tier 3 (`Auditor`) |
| `audit` | 死代码、孤立节点、无效引用、单函数臃肿/回调过深候选、碎函数、相似函数 | Tier 3 (`Auditor`) |
| `pattern` | 缺失入参约束、`timeout` 被动等待等契约/反模式混合扫描 | Tier 2 / Tier 3 |
| `coverage` | CSS/i18n 覆盖率、UI 交互与表单输入控件（`scan_ui_elements.py [--include-inputs\|--inputs-only]`、`references/a4-ui-rules.md`）、硬编码常量与 `.env` 参数扫描、高字符串占比（混合扫描） | 混合 (`Hybrid`) |
| `security` | 外部入口到敏感 Sink 调用面、鉴权/校验信任边界审查 | Tier 2 / Tier 3 |
| `test-gap` | 高扇入/高复杂度/变更核心符号的测试覆盖缺口扫描 | Tier 2 / Tier 3 |
| `doc-drift` | `README`/`ADR`/`API` 文档声称与真实图谱结构的一致性漂移审查（文档自身质量审查外包给 `md-review`） | 混合 (`Hybrid`) |

## 12 个操作交接场景（`references/action-handoffs.md`）

| 编号 | 操作场景 | 下游 Skill 串联链 |
| :--- | :--- | :--- |
| `A1` | 目录结构整理与大厂/社区架构对齐 | `prior-art` -> [in-session `use-base` interview] -> 宿主原生编辑工具 / `git mv` -> `impact` |
| `A2` | 代码精简与重构收尾 | `simplify` -> `impact` |
| `A3` | 提取硬编码常量（`const.*`/`config.*`）与 `.env` 参数 | 宿主原生编辑工具 -> `simplify` -> `impact` |
| `A4` | UI / CSS Token / 文案视觉改造 | `design-taste-frontend` / `impeccable` / `oil-ui` / `ui-ux-pro-max`（+ `modern-web-guidance` / `chrome-extensions`）-> `simplify` -> `impact` |
| `A5` | 死代码清理与纯语义 Diff 评审 | 宿主原生编辑工具 / `open-code-review-delegate` / `ponytail-review` |
| `A6` | 深模块重构与领域建模 | [in-session `use-base` interview] -> `ask-matt`（`improve-codebase-architecture` / `domain-modeling`）-> `tdd` -> `impact` |
| `A7` | 复杂 Bug 分诊与根因修复 | `ask-matt`（`diagnosing-bugs`）-> `tdd` -> `open-code-review-delegate` |
| `A8` | 测试缺口补齐与 QA 回归 | `gstack-router`（`test-audit` / `qa`）/ `tdd` / `rpa-wsl devtools`（或按需 `chrome-devtools` / Playwright）（+ `dev-quick-test`） |
| `A9` | 文档与规格同步（勘误、质量评审与规格对齐） | `md-review`（逐文档命令，只读 `--format summary`）+ 宿主原生编辑工具（+ `openspec-sync-specs` / `openspec-update-change`）-> `doc-drift` |
| `A10` | 安全攻防深挖与高危操作防护 | `reverse-skill-router` + `gstack-router`（`careful` / `guard`） |
| `A11` | 公共库去重与现代化升级 | `gstack-router`（`deslop-shared-libs` / `modernize`）/ `modern-web-guidance`（`legacy-scan`）-> `simplify` -> `impact` |
| `A12` | 实证架构图生成与跨会话记忆沉淀 | `archify` + `project-cairn` |

## 运行模式与工作流

- **交互模式（默认，覆盖所有非 `--solo` 调用）**：
  1. **Phase 0 只读事实探针与需求体检门禁**：先轻量探查本地技术栈、`GLOSSARY.md` 与只读 `list_projects` / `index_status`（不写索引、不扫描），随后对自然语言请求进行 4 维质量体检；模糊或覆盖面不足的请求暂停并执行内置只读访谈 `use-base/demand-shaping-grill.md`（显式合法 `<scenario>` 命令豁免）。
  2. **预检与场景预分配门禁（`example/inspection-plan.md`）**：体检通过后映射候选场景、运行 `validate_scope.py`、`check_preflight.py` 与索引检查，输出含推荐场景、证据级别、`1 Subagent/场景` 方案与边界风险的预分配表，**暂停等待用户确认走哪些场景**后再启动扫描。
  3. **每确认场景 1 子 Agent 执行与收口**：确认后由主会话跑一次 `check_index_coverage` 打包共享快照（`example/subagent-packet.md`），按“**1 个已确认场景 = 1 个只读子 Agent**”并发派发（需运行 `scan_*.py` 或调 CBM MCP 时使用带只读约束的 `self`，仅依赖父会话预取上下文做局部源码核查时才用 `research`），聚合去重后按统一 `P0/P1/P2` 与 `--coverage-gaps` 口径（已全量本地核验的排除路径记 `resolved_locally` 且扣分计 `0`）运行 `score_and_gate.py`，输出主报告、`Next Steps`（`Action A1`–`A12`）与 `CBM-REVIEW-SUMMARY`。
- **Solo 模式（`--solo`）**：用于 CI / 无头流水线，跳过 Phase 0 确认暂停，直接完成检查与计分，返回退出码 `0` / `1` / `2`。

## 使用示例

```text
/codebase-memory-guide "扫描所有带交互功能的按钮入口与 API 异常链路" --scope apps/web/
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

## 目录结构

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

## 许可证

MIT
