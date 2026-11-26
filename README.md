# agent-forge

一套**以高含金量 SKILL 为核心**、跨 **Antigravity / Claude Code / Codex CLI** 三端通用的 AI 工程开发体系，目标是让 AI 像一位经验老道的资深工程师那样帮你完成**从 0 到 1 搭建、长期 1 到 N 维护、多 AI 交叉评审到跨平台编译发布与升级**的全链路开发。

---

## 设计理念

1. **Skill 优先，零脚本也能完整使用**：全部核心能力沉淀在清晰的中文 `SKILL.md` 与场景参考手册中，不装 CLI、不装 Hook 也能在三端直接独立运行；可选的 Python 零依赖校验工具和温和 Hook（`--with-hooks`）仅作为锦上添花的安全网。
2. **用真实场景和成熟共识选型，不搞教条一刀切**：内置 **10 大开发场景的公认成熟技术栈参考手册**（截至 2026-11 实查稳定版本，并要求落盘前核对最新稳定版）与存储/架构/测试决策矩阵——本机工具该用 SQLite WAL 就用 SQLite，多人并发服务该用 PostgreSQL 就用 PostgreSQL。
3. **说人话、有条理、不漏坑也不烦人**：需求访谈按“前置依赖”分轮（单轮不限制题数），每题推荐项永远放 `A`，专业术语随文用大白话解释，提供 `全A` 一键快答与《默认假设账本》。
4. **开放可扩展**：自带 `custom/skills/` 自定义技能目录和 `pipeline.toml` 阶段插槽，任何自写或从 GitHub 收集到的好 Skill 都能零冲突接入现有开发流程。
5. **项目天然隔离**：每个项目的架构文档、决策记录、增量变更和可选规则全部存在该项目自己的 `.agent-forge/` 目录里随 Git 管理；未纳管目录零干扰。

---

## 7 个核心技能（`core/skills/`）

| 技能 | 适用阶段 | 解决什么核心问题 |
| :--- | :--- | :--- |
| **`aforge-init`** | 项目接入 | 无侵入建立 `.agent-forge/` 活文档与 `AGENTS.md`/`CLAUDE.md` 入口。 |
| **`aforge-grill`** | 0→1 / 大重构前 | 按依赖分轮（单轮不限题数）扫清高返工盲区，每题首项给 `A（推荐）`，术语随文白话解释，配《默认假设账本》。 |
| **`aforge-architect`** | 编码前设计 | 对照 **10 大场景成熟技术栈参考** + **存储/架构/测试三大选型矩阵**，输出目录职责表（防代码碎片化）、架构决策记录和分步路线。 |
| **`aforge-build`** | 编码落地 | 先搭最小可运行工程骨架，再按功能闭环先写高价值测试、再写内聚代码、最后实跑验证交付。 |
| **`aforge-change`** | 1→N 长期迭代 | 按改动大小自动分流（L0 速修 / L1 增量 / L2 架构演进），收尾把长期规则回写 `specs/domains/` 防文档过时。 |
| **`aforge-review`** | 评审与体检 | 支持 3 种模式：① 独立深度体检；② 一键生成**跨 AI 交叉评审包**发给其他 AI 互审；③ 收到外部意见先核实代码再修改。 |
| **`aforge-release`** | 编译、发布与升级 | 覆盖 Go/Rust CLI（GitHub Actions 跨平台编译 + GoReleaser + Homebrew / 一键安装脚本 + `upgrade` 自升级）、Python/Node 打包、Docker/CI 发布检查。 |

---

## 仓库目录结构

```text
agent-forge/
├── core/
│   ├── constitution.default.md     # 通用工程原则
│   ├── pipeline.toml               # 全局默认流程插槽（after_grill / after_bugfix / before_release 等）
│   ├── skills/                     # 【核心资产】7 个三端通用技能 + 10 场景成熟栈参考 + 选型矩阵
│   ├── profiles/                   # 4 套轻量项目配置模板（默认空黑名单、assist 温和模式）
│   └── templates/                  # 项目初始化 Markdown 模板
├── custom/
│   └── skills/                     # 【你的个人扩展区】放任何自写或第三方 Skill，升级不冲突
├── adapters/                       # Antigravity / Claude Code / Codex 薄适配层 + 并行审阅 workflow
├── src/agent_forge/                # 可选零依赖 Python 3.11+ CLI 与温和校验引擎
├── scripts/
│   ├── forge                       # 可选 CLI 启动入口
│   └── install.sh                  # 一键同步 core/skills + custom/skills 到三端
└── tests/                          # 零外部依赖自动化测试
```

---

## 快速上手

### 1. 预览并挂载 Skill 到三端（默认纯 Skill，零 Hook 侵入）
```bash
cd /Users/xd/Developer/agent-forge

# 预览将要创建的软链，不修改任何文件
./scripts/install.sh --dry-run

# 正式挂载 core/skills + custom/skills 到 Antigravity、Claude Code、Codex CLI 及可选 `aforge` 命令
./scripts/install.sh

# 如以后希望额外开启 Antigravity / Claude Code 可选生命周期 Hook（自动备份原配置）：
# ./scripts/install.sh --with-hooks

# 干净卸载所有软链与 Hook 配置：
# ./scripts/install.sh --uninstall
```

### 2. 挂载你自己收集或新写的好 Skill
1. 把新 Skill 放到 `custom/skills/<技能名>/SKILL.md`（或仅针对某个项目放到 `<项目>/.agent-forge/skills/<技能名>/SKILL.md`）。
2. 在 `core/pipeline.toml`（或项目 `.agent-forge/pipeline.toml`）的对应插槽里填上技能名（如 `after_bugfix`、`before_release`）。
3. 运行 `./scripts/install.sh`，三端立刻同步生效；也可运行 `./scripts/aforge slots` 查看当前生效的插槽与已发现技能。

### 3. 本地开发与测试
```bash
# 零依赖运行全套测试
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 检查自身状态与有效插槽
./scripts/aforge doctor
./scripts/aforge slots
```
