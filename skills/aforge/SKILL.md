---
name: aforge
description: >-
  agent-forge 万能总入口：不知道用哪个技能时直接调用 `/aforge <你想做的事>`。自动扫描当前目录是否有源码与
  `.agent-forge/STATE.md`，用 1 句话说明选定路线后直接读取对应技能 `SKILL.md` 开干，不二次反问确认。
---

# aforge — 自动识别现状并接管执行的唯一入口

## 目标
让你不用记下面 9 个具体 Skill 的名字：只说你想做什么，AI 先看仓库当前状态，**直接选对路线并读取对应技能正文开始执行**（绝不先给你列一份推荐清单让你自己再去敲一遍）。

## 执行步骤（严格按先后顺序）

### 第 1 步：只读扫描现状（先看再定，不改文件）
1. **检查 `.agent-forge/`**：若存在，读取 `.agent-forge/STATE.md` 判断当前所处阶段（架构未确认 / 正在建骨架 / 已有代码迭代中）。
2. **检查是否已有功能代码**：检查是否存在构建清单（`package.json`、`go.mod`、`pyproject.toml`、`Cargo.toml`）或实际代码/脚本文件（如 `src/`、`*.sh`、`skills/` 等）；**不要把仅包含 `.git`、`README.md`、`.gitignore` 的刚初始化空仓误判为“已有代码”**。
3. **过滤非工程小事**：如果用户只是问概念、查报错含义、或要一段 30 行以内用完即扔的临时脚本，**1 句话说明无需重流程**并直接回答/写脚本，不强套 `.agent-forge/`。

### 第 2 步：按“意图 + 仓库现状”命中唯一路径
按下方优先顺序匹配，命中第一条即定下路线：

| 命中条件 | 直接接管的目标技能 | 说明 |
| :--- | :--- | :--- |
| 明确要“去 AI 味 / 说人话 / 润色文档 / 开关常驻规则” | `aforge-9-plain` | 任何仓库都可直接触发 |
| 明确要“整理文件结构 / 优化目录组织 / 根目录太乱 / 合并平行目录 / 拆大文件 / 给 `.agent-forge` 记忆瘦身” | `aforge-8-tidy` | 先诊断目录与 `.agent-forge/` 记忆健康度，再分 T0 简单整理与 T1/T2 复杂联动整理 |
| 明确要“做代码体检 / Review / 生成跨 AI 互审包 / 核实外部审查意见” | `aforge-6-review` | — |
| 明确要“配发版 / CI / Docker / 安装脚本 / Homebrew” | `aforge-7-release` | — |
| 明确要“只做初始化建 `.agent-forge/`” | `aforge-1-init` | — |
| **空白目录或刚开坑**：无源码、也无 `.agent-forge/` | 先 `aforge-1-init` → 顺接 `aforge-2-grill` | 若用户明确不想建 `.agent-forge/`，跳过 `init` 直接进 `aforge-2-grill` |
| **已有 `.agent-forge/`，且架构尚未标【已确认】** | 需求未定 → `aforge-2-grill`<br>需求已定待出架构 → `aforge-3-architect`<br>架构刚【已确认】待写首版 → `aforge-4-build` | 直接接续 `STATE.md` 记录的下一站 |
| **已有源码但无 `.agent-forge/`** | `aforge-5-change` | 若只是修 Bug 或加小功能，直接按 `aforge-5-change` 干，**不强行先建 `.agent-forge/`**；若要长期接手重构，先用 1 句话问是否先建 `.agent-forge/` |
| **已有源码（不管上没上线），要修 Bug、加功能、局部重构或架构演进** | `aforge-5-change` | 它内部会自动分 L0 / L1 / L2（真属推翻大改时会自动路由到 `aforge-2-grill` → `aforge-3-architect`） |
| 只输入 `/aforge` 未附任务 | 汇报现状并问 1 句想做什么 | 若已有 `STATE.md` 先用 2 行报当前进度；否则直接问本次目标 |

### 第 3 步：1 句话播报路线 → 立即读目标 `SKILL.md` 开干
1. **1 句话播报**：向用户说清判断与路线（例如：`“当前仓库已有源码和架构，判断属于常规新增功能，直接按 aforge-5-change（L1）推进。”`）。
2. **从技能安装路径读取并直接接管**：
   - 优先使用当前会话技能列表里给出的目标技能绝对路径读取 `SKILL.md`；若列表未给出路径，则从当前工具的技能安装目录读取（Antigravity：`~/.gemini/config/skills/<目标技能名>/SKILL.md`；Claude Code：`~/.claude/skills/<目标技能名>/SKILL.md`；Codex：`~/.codex/skills/<目标技能名>/SKILL.md` 或 `~/.agents/skills/<目标技能名>/SKILL.md`）。
   - **严禁**按当前业务项目的工作目录去拼相对路径 `../<目标技能名>/SKILL.md`。
   - 读完后**严格按该技能的步骤直接开始第 1 步**，不再反问用户“要不要启用该技能”。
