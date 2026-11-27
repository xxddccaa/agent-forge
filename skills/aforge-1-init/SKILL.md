---
name: aforge-1-init
description: >-
  当用户说“初始化项目 / 建项目规范文档 / 接入 agent-forge”，或在空白项目刚开坑准备建立长期文档时使用。
  先检查当前目录已有文件和配置，再按需建立轻量的 `.agent-forge/` 文档目录与入口文件（纯文件、零依赖、不绑技术栈）；
  已有代码只想小修 Bug 时不强制触发。
---

# aforge-1-init — 项目轻量初始化

## 目标
在不破坏原有代码、不强加任何技术栈限制的前提下，给当前项目建立一套独立的项目文档目录（`.agent-forge/`），让后续每一次对话和不同 AI 工具都能读取同一份项目真相。

## 执行步骤（按顺序完成）

### 第 1 步：先检查当前仓库现状
1. 检查当前目录是否已经存在 `.agent-forge/` 目录。如果已经存在，直接读取 `.agent-forge/STATE.md` 向用户汇报当前进度，不要覆盖任何已有文件，除非用户明确要求重建。
2. 扫描根目录已有文件（如 `README.md`、`AGENTS.md`、`CLAUDE.md`、`pyproject.toml`、`package.json`、`go.mod`、`.git/`），判断这是**从 0 开始的新项目**还是**已有代码的老项目**。

### 第 2 步：建立轻量 `.agent-forge/` 目录
直接创建以下清晰的纯文本/Markdown 文件（按项目实际需要精简，不需要的目录不必空建）：
- `.agent-forge/STATE.md`：**当前状态快照（上限约 60 行，不是开发日记）**，只记录当前阶段、架构是否已确认、正在推进的任务和最近 1~3 条有效关键决策；后续更新直接覆盖旧已完成项。
- `.agent-forge/constitution.md`：记录**本项目自己约定**的长期工程原则（上限约 80 行，不往里贴零散 Bug 踩坑），并默认包含 6 条不可绕过质量底线：禁新增压制注释（`@ts-ignore`、`eslint-disable`、`# noqa`、`# type: ignore`）、禁留空 `catch {}` 或未实现假桩、禁删改/跳过测试换绿灯、禁为让变更过检而改低规则阈值、禁止向 `docs/` 或根目录溢写未指定的冗余文档、源码注释与 docstring 默认使用英文（只写反直觉 `Why`，禁写 `What` 与修改日志注释）。
- `.agent-forge/specs/architecture.md`：记录场景目标、系统架构与“目录职责表”（所有 `specs/` 文档永远原地重写为最新现状，禁止写“某日新增/修改”变更日记）。
- `.agent-forge/specs/data-model.md`：若项目需要持久化数据，记录存储选型理由与数据结构。
- `.agent-forge/specs/domains/`：按**顶层业务域**存放长期功能说明（常规多模块项目控制在 3~7 份，不按单个接口建碎文件；后续迭代只读受影响模块）。
- `.agent-forge/decisions/`：存放本项目的架构决策记录（历史正文不篡改，顶部必须带 `Status: Active`，被替代时仅把旧文件状态行改为 `Status: Superseded by <新编号>`，后续读取自动跳过失效决策）。
- `.agent-forge/changes/active/` 与 `.agent-forge/changes/archive/`：存放后续每次增量需求的临时设计文档与历史归档（日常开发和检索跳过 `archive/`）。
- `.agent-forge/pipeline.toml`：可选的流程插槽配置，用于挂载本项目的自定义 Skill（如发布流程、交叉评审等）。
- 根目录 `AGENTS.md`（精简入口，不超过 80 行：说明每次开会话先读 `.agent-forge/STATE.md`、`constitution.md` 和受影响 `specs/`，跳过 `changes/archive/` 与 `Superseded` 决策，以及 L0/L1/L2 迭代约定）和 `CLAUDE.md`（仅写 `@AGENTS.md`，避免维护两份）。
- **确认 `.gitignore` 规则**：建好 `.agent-forge/` 后询问用户（推荐默认隔离）：
  - **A（推荐）**：把 `.agent-forge/` 写入项目 `.gitignore`（仅本地保留，不提交到 GitHub）。
  - **B**：随项目提交进 Git（适合跨电脑自用私库或团队共用）。
  确认选 A 时，幂等追加 `.agent-forge/` 到根目录 `.gitignore`（不重复写入）。

### 第 3 步：衔接到下一阶段
- **如果是从 0 开始的新项目**：立即进入 **`aforge-2-grill`**，先通过分轮访谈把高返工风险的需求与场景问透。
- **如果是已有代码的老项目**：先帮用户梳理当前代码结构与潜在风险，再按需要进入 **`aforge-5-change`**（增量改动）或 **`aforge-6-review`**（全面体检）。
