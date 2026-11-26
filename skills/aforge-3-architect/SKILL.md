---
name: aforge-3-architect
description: >-
  当用户说“做技术选型 / 画架构 / 定目录结构 / 写设计方案”，或在 `aforge-2-grill` 访谈收敛后、正式写业务代码前使用。
  结合 10 场景成熟栈与选型矩阵核实最新稳定版本，输出系统架构文档、目录职责表（防代码零散）、数据模型、架构决策记录与开发路线，待用户确认后动工。
---

# aforge-3-architect — 基于场景的架构设计与选型蓝图

## 目标
在写第一行正式代码之前，像一位经验老道的资深工程师那样把**技术选型、模块边界、目录职责、数据存储和测试方式**一次定清，并把原因落盘成简洁文档，避免开发到一半推倒重来或代码越写越散。

## 执行步骤（按先后顺序）

### 第 1 步：参考成熟技术栈与选型矩阵，并核实最新稳定版本
按需要查阅 `./references/` 中的对应手册（不要凭习惯乱选，也不要照搬不合场景的方案）：
1. **成熟技术栈参考**：[proven-stacks.md](./references/proven-stacks.md) — 覆盖前端 SPA、全栈 Web、Go 后端、Python 后端、CLI 工具、AI 应用、桌面端、浏览器插件、移动端、数据与爬虫 10 大场景的公认成熟组合。
2. **存储选型对比**：[decision-matrix-storage.md](./references/decision-matrix-storage.md) — 按并发、部署和运维成本客观选择 SQLite、PostgreSQL、Redis、对象存储或配置文件。
3. **架构形态与防代码碎片化规则**：[decision-matrix-architecture.md](./references/decision-matrix-architecture.md) — 确定模块边界与依赖方向。
4. **高价值测试策略**：[decision-matrix-testing.md](./references/decision-matrix-testing.md) — 明确哪些必须测、哪些是凑数的无效测试。

> **版本核实硬要求**：落盘具体版本号之前，必须先核对本机环境版本（如 `node -v`、`go version`、`python3 --version`）或在联网条件下核查官方文档的最新稳定大版本与目标托管平台支持范围，**禁止凭脑中过时记忆随便填一个旧版本号**。

### 第 2 步：输出清晰、精简的架构落盘文档
只创建当前项目真正需要的文档，写在大白话和具体事实层面，不写空洞套话。**严格只落盘到 `.agent-forge/specs/` 与 `.agent-forge/decisions/`，禁止在 `docs/` 或根目录额外生成镜像设计文档或说明书**；简单单模块项目不建 `specs/domains/`，只保留一份精简的 `architecture.md`：

1. **系统架构文档（`.agent-forge/specs/architecture.md`）**：
   - **场景与边界**：一句话讲清给谁用、并发和部署条件，以及首期明确不做的事项。
   - **组件与数据流图**：用简洁图示标明外部入口、核心模块、存储和外部服务调用关系。
   - **目录职责表（防止目录乱和代码碎片化的核心契约）**：
     | 目录路径 | 唯一职责 | 允许依赖谁 | 禁止依赖谁 |
     | :--- | :--- | :--- | :--- |
     | 例如 `src/domain/` | 纯业务规则与数据结构 | 仅标准库和类型定义 | 数据库驱动、HTTP 框架、界面层 |
     | 例如 `src/infra/` | 数据库与外部接口适配 | `domain/` | 入口路由或界面层 |
     | 例如 `src/app/` | 命令行/接口入口与组装 | `domain/`、`infra/` | — |
   - **核心接口与错误处理约定**：输入输出格式、错误码/报错结构、超时与重试规则。
   - **测试与验收方案**：哪些核心规则写单元测试，哪些边界写集成测试，用哪一条命令完成整体验证。
   - **分步开发路线**：按“先搭最小可运行工程骨架 → 再按功能闭环逐个落地 → 最后发布交付”的顺序排好步骤。

2. **数据模型文档（`.agent-forge/specs/data-model.md`）**（有持久化数据时编写）：
   - 写清选了什么存储引擎、为什么适合当前场景、核心表/实体字段、主键/唯一约束/索引，以及数据结构升级迁移方式。

3. **架构决策记录（`.agent-forge/decisions/0001-xxx.md`）**：
   - 凡是重要且容易引起分歧的选型（例如：为什么选 SQLite WAL 而不是 PostgreSQL，或者反过来；Go 路由为什么选原生 `net/http` 而不是 `gin`），都在 `.agent-forge/decisions/` 下写一份决策文档，必须包含 4 栏：
     1. **当时的场景前提**
     2. **最终选了什么**
     3. **排除了哪些备选方案以及为什么不选**
     4. **将来出现什么变化时需要重新评估**

4. **分模块功能说明（`.agent-forge/specs/domains/<模块名>.md`）**（多模块项目编写）：
   - 每个核心业务模块单独一小份文档，写清核心规则与验收标准，方便后续迭代时只读相关模块。

### 第 3 步：自查、请用户拍板并检查扩展插槽
1. 对照 [architecture-review-rubric.md](./references/architecture-review-rubric.md) 逐项自查有没有逻辑漏洞或过度设计。
2. 向用户展示精简版架构摘要：**核心选型与理由、目录职责表、分步开发路线**，等待用户明确认可。
3. 用户确认后：
   - 在 `.agent-forge/STATE.md` 中把架构状态标为 **【已确认】**，记录确认日期、选定的开发起点和本次确认覆盖的架构摘要（后续若修改 `architecture.md` 或 `data-model.md`，旧确认自动失效，需重新核对确认）。
   - 检查项目 `.agent-forge/pipeline.toml`（或全局 `pipeline.toml`）的 `after_architect` 插槽是否有挂载扩展 Skill。
   - 顺畅进入 **`aforge-4-build`** 开始落地代码。
