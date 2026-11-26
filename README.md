# agent-forge

一套**零代码依赖、纯 Markdown**、跨 **Antigravity / Claude Code / Codex CLI** 三端通用的 AI 工程开发 Skill 仓库。

目标只有一个：**让 AI 像经验丰富的资深工程师那样，帮你完成从 0 到 1 搭建、长期 1 到 N 维护、多 AI 交叉评审、跨平台编译发布与升级，以及全程说人话（去 AI 味）。**

---

## 一句话交给任意 AI 自动安装

直接把本仓库地址（或本地克隆路径）发给 **Antigravity / Claude Code / Codex**，说一句：

> **“帮我安装 `https://github.com/xxddccaa/agent-forge` 里的 Skills，并检查是否生效。”**

AI 会自动读取 [AGENTS.md](AGENTS.md)，先询问你是否让**“去 AI 味表达规则”永久在当前 Agent 生效**，再完成自动探测、预览、挂载和体检——**零 Python / Node 依赖，不改你的 `settings.json`，不注入任何 Hook**。

---

## 手动安装 / 开关常驻表达规则 / 体检 / 卸载（纯 Bash）

```bash
git clone https://github.com/xxddccaa/agent-forge.git ~/Developer/agent-forge
cd ~/Developer/agent-forge

# 1. 预览将要执行的操作（自动探测本机已装的 Antigravity / Claude Code / Codex）
./install.sh --dry-run

# 2A. 仅挂载纯 Skills（按需调用 /aforge-* 时生效）
./install.sh

# 2B. 挂载 Skills + 同时开启“永久去 AI 味表达规则”（无损写入全局规则文件，带起止标记随时可撤销）
./install.sh --with-plain-rule

# 3. 体检确认全部技能软链完好 + 查看常驻去 AI 味规则状态
./install.sh --status

# 仅关闭常驻去 AI 味规则（保留所有 Skills 和你原有的全局规则）：
# ./install.sh --remove-plain-rule

# 干净卸载所有指向本仓库的软链与常驻规则区块：
# ./install.sh --uninstall
```

> 本仓库采用开放 Agent Skills 标准根目录（`skills/<技能名>/SKILL.md`），兼容社区 `npx skills add xxddccaa/agent-forge` 直接安装。

---

## 仓库目录（一眼看全，无多余文件）

```text
agent-forge/
├── README.md               # 使用说明
├── AGENTS.md               # 给 AI 的自动安装指南（Antigravity / Codex 自动读取）
├── CLAUDE.md               # 指向 @AGENTS.md（Claude Code 自动读取）
├── install.sh              # 纯 Bash 零依赖安装 / 常驻规则开关 / 体检 / 卸载脚本
├── pipeline.toml           # 全局流程扩展插槽（如修完 Bug 后接交叉评审、发版前接发布检查）
├── custom-skills/          # 留给你放自写或从 GitHub 收集的新 Skill（升级不冲突）
└── skills/                 # 8 个核心技能 + 10 场景成熟技术栈参考 + 选型/测试/发布/去AI味手册
    ├── aforge-init/        # 轻量建立项目内 `.agent-forge/` 活文档
    ├── aforge-grill/       # 按前置依赖分轮访谈（单轮不限题数、A 推荐置顶、术语白话解释）
    ├── aforge-architect/   # 10 大场景成熟栈参考 + 存储/架构/测试决策矩阵 + 目录职责表
    ├── aforge-build/       # 先搭最小可运行骨架，再按功能闭环先测后写、防代码碎片化
    ├── aforge-change/      # 上线后 L0/L1/L2 分级迭代 + 收尾回写文档防过时
    ├── aforge-review/      # 独立体检 + 一键生成跨 AI 交叉评审包 + 核验消化外部意见
    ├── aforge-release/     # GitHub Actions 跨平台编译、一键安装脚本、Homebrew、自升级与 Docker
    └── aforge-plain/       # 去 AI 味写作/润色 + 可选一键写入当前 Agent 全局规则永久生效
```

---

## 日常怎么用

装完重开一个新对话即可直接触发：

- **从 0 到 1 启动新项目**：依次调用 `/aforge-grill` → `/aforge-architect` → `/aforge-build` → `/aforge-review` → `/aforge-release`（Codex CLI 里用 `/skills` 选择，或直接说“按 `aforge-grill` 技能开始”）。
- **项目上线后的长期迭代**：调用 `/aforge-change`（小 Bug 自动走快速回归修复，新功能写轻量增量并在收尾同步回 `.agent-forge/specs/domains/`）。
- **去 AI 味写作或永久开启人话模式**：调用 `/aforge-plain` 改写文档/说明，或直接让 AI 把它设为当前 Agent 永久生效。
- **多项目天然隔离**：每个项目的架构文档、决策记录和进度全部存放在该项目自己的 `.agent-forge/` 目录里，互不干扰。
- **随时加自己的新 Skill**：把任何新 Skill 放进 `custom-skills/<技能名>/SKILL.md`，按需在 `pipeline.toml` 填进对应阶段插槽，再跑一次 `./install.sh` 即可同步三端。
