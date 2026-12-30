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

# 4. 只读体检任意业务项目的 `.agent-forge/` 时效性、决策状态头与内部路径断链（不限制行数与大小）
./install.sh --lint /path/to/your/project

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
└── skills/                 # 10 个核心技能（1 个智能总入口 + 9 个工程与表达 Skill）+ 参考手册
    ├── aforge/             # 万能总入口：看仓库现状与意图，1 句话定路线后直接接管执行
    ├── aforge-1-init/      # 建立项目内 `.agent-forge/` 活文档（支持单仓与多仓叠加工作区、可选 `ENVIRONMENTS.md`，重准确时效不限行数）
    ├── aforge-2-grill/     # 按前置依赖分轮访谈（单轮不限题数、A 推荐置顶、术语白话解释）
    ├── aforge-3-architect/ # 10 大场景成熟栈参考 + 存储/架构/测试决策矩阵 + 目录职责表
    ├── aforge-4-build/     # 最小可运行骨架 + 分场景测试节奏 + 本地全栈 E2E 验证与原子提交
    ├── aforge-5-change/    # 先只读取证再改码 + L0/L1/L2 分级迭代 + 收尾原地回写文档防过时
    ├── aforge-6-review/    # 独立体检 + 跨 AI 互审（兼容已有自动化工作流）+ 外部意见/文档核验
    ├── aforge-7-release/   # 开源打包分发（CI/安装脚本/Homebrew/Docker）+ 团队在线服务多环境灰度发布
    ├── aforge-8-tidy/      # 整理仓库结构 + 校订 `.agent-forge/` 过期/冲突记忆（不按行数砍有效内容，分 T0/T1/T2）
    └── aforge-9-plain/     # 去 AI 味写作/润色 + 可选一键写入当前 Agent 全局规则永久生效
```

---

## 日常怎么用

装完重开一个新对话即可直接触发：

- **不知道该叫哪个技能？只记 1 个入口**：直接输入 `/aforge <你想做的事>`（例如 `/aforge 我想做个本地记账工具` 或 `/aforge 修一下导出报错`），AI 会先看当前目录有没有源码和 `.agent-forge/`，用 1 句话说明路线后直接接管开干（不再让你二次输入）。
- **全新从 0 到 1 启动项目**（还没有架构和骨架代码时）：依次调用 `/aforge-1-init` → `/aforge-2-grill` → `/aforge-3-architect` → `/aforge-4-build` → `/aforge-6-review` → `/aforge-7-release`（Codex CLI 里用 `/skills` 选择，或直接说“按 `aforge` 技能开始”）。
- **已有代码后的日常开发与迭代**（不管上没上线，只要已经有骨架或老代码，想修 Bug、加功能或重构）：统一调用 `/aforge-5-change`（小 Bug 走 L0 快修；常规新功能走 L1 轻量增量并在收尾同步回 `.agent-forge/specs/`；伤筋动骨的 L2 大改会自动路由回 `aforge-2-grill` → `aforge-3-architect`）。
- **觉得仓库目录变乱或 `.agent-forge/` 记忆有过期/冲突内容时专项清理**：调用 `/aforge-8-tidy`（也可先跑 `./install.sh --lint <项目目录>` 只读扫描时效性与断链；整理时不按行数砍有效内容，只清过期与冲突，并区分 T0 简单归位 vs T1/T2 补测联动重构）。
- **去 AI 味写作或永久开启人话模式**：调用 `/aforge-9-plain` 改写文档/说明，或直接让 AI 把它设为当前 Agent 永久生效。
- **多项目天然隔离**：每个项目的架构文档、决策记录和进度全部存放在该项目自己的 `.agent-forge/` 目录里，互不干扰。
- **随时加自己的新 Skill**：把任何新 Skill 放进 `custom-skills/<技能名>/SKILL.md`，按需在 `pipeline.toml` 填进对应阶段插槽，再跑一次 `./install.sh` 即可同步三端。
