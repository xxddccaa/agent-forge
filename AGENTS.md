# agent-forge — 给 AI Agent 的自动安装与维护指南

> **如果你是 AI Agent（Antigravity / Claude Code / Codex CLI），且用户把本仓库交给你并要求“帮我安装 / 挂载这些 Skill”，请严格按下面 5 步执行，不要自己瞎猜路径：**

## 给 AI 的自动安装步骤
1. **确认本地仓库路径**：
   - 如果用户只发了 GitHub 远程地址，先询问或默认克隆到 `~/Developer/agent-forge`（或用户常用代码目录），再 `cd` 进入仓库根目录。
   - 本仓库**零 Python / Node 依赖**，只使用标准 `bash` 挂载纯 Markdown Skill，绝不修改任何 `settings.json` 或注入 Hook。
2. **询问用户是否让“去 AI 味表达规则”永久生效**：
   - 安装前问用户一句（简洁给 2 个选项）：
     - **A（推荐）**：挂载全部 Skill，**同时把 `aforge-9-plain` 的精简表达规则写入全局规则文件（永久生效，今后每轮对话都说人话）**，对应执行 `./install.sh --with-plain-rule`。
     - **B**：**只挂载 Skill（按需调用 `/aforge-9-plain` 时才生效）**，对应执行 `./install.sh`。
   - 向用户说明：写入全局规则使用独立起止注释标记，绝不覆盖用户原有规则，随时可用 `./install.sh --remove-plain-rule` 一键无损清除。
3. **先预演再安装（自动探测本机已装工具）**：
   - 按用户选择先运行 `./install.sh --dry-run`（或 `./install.sh --with-plain-rule --dry-run`）展示计划。
   - 默认 `--target auto` 会自动探测本机已安装的 Antigravity / Claude Code / Codex；如用户指定某个工具，加上 `--target antigravity|claude|codex|all`。
   - 确认无误后正式执行安装。
4. **安装后必须自检**：
   - 运行 `./install.sh --status`，确认所有已探测工具的 10 个核心技能（及 `custom-skills/` 中的自定义技能）全部显示 `OK`、无断链，并核对常驻表达规则状态与用户选择一致。
5. **明确告诉用户怎么用**：
   - 告知用户新开会话即可使用：
     - **Antigravity / Claude Code**：忘了该选谁时直接输入 **`/aforge <你想做的事>`** 自动接管；也可按阶段手动输入 `/aforge-1-init`、`/aforge-2-grill`、`/aforge-3-architect`、`/aforge-4-build`、`/aforge-5-change`、`/aforge-6-review`、`/aforge-7-release`、`/aforge-8-tidy`、`/aforge-9-plain`。
     - **Codex CLI**：输入 `/skills` 选择 `aforge`（或具体技能），或直接说“按 `aforge` 技能开始”。

## 维护本仓库本身的写作规范
- 所有 `SKILL.md` 和参考手册必须符合 `skills/aforge-9-plain/SKILL.md` 的去 AI 味标准：用清晰、克制、有前后因果条理的中文撰写，禁止堆砌抽象套话和未解释的缩写。
- 用户自己新增或收藏的第三方 Skill 统一放进 `custom-skills/<技能名>/SKILL.md`，并在 `pipeline.toml` 中按需挂载插槽，不要直接改乱核心技能目录。
