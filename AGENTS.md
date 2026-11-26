# agent-forge — 给 AI Agent 的自动安装与维护指南

> **如果你是 AI Agent（Antigravity / Claude Code / Codex CLI），且用户把本仓库交给你并要求“帮我安装 / 挂载这些 Skill”，请严格按下面 4 步执行，不要自己瞎猜路径：**

## 给 AI 的自动安装步骤
1. **确认本地仓库路径**：
   - 如果用户只发了 GitHub 远程地址，先询问或默认克隆到 `~/Developer/agent-forge`（或用户常用代码目录），再 `cd` 进入仓库根目录。
   - 本仓库**零 Python / Node 依赖**，只使用标准 `bash` 软链挂载纯 Skill（不会改动用户的 `settings.json` 或注入任何 Hook）。
2. **先预演再安装（自动探测本机已装工具）**：
   - 运行 `./install.sh --dry-run`（默认 `--target auto`，会自动检测本机安装了 Antigravity / Claude Code / Codex 中的哪几个）。
   - 如果用户指定了某个工具，传入 `--target antigravity` / `--target claude` / `--target codex` / `--target all`。
   - 向用户简要说明将建立哪些软链，确认无误后执行 `./install.sh`（或带 `--target` 参数）。
3. **安装后必须自检**：
   - 运行 `./install.sh --status`，确认所有已探测工具的 7 个核心技能（及 `custom-skills/` 中的自定义技能）全部显示 `OK`、无断链。
4. **明确告诉用户怎么用**：
   - 告知用户新开会话即可使用：
     - **Antigravity / Claude Code**：直接输入 `/aforge-grill`、`/aforge-architect`、`/aforge-build`、`/aforge-change`、`/aforge-review`、`/aforge-release`、`/aforge-init`。
     - **Codex CLI**：输入 `/skills` 选择，或直接说“按 `aforge-grill` 技能开始”。

## 维护本仓库本身的写作规范
- 所有 `SKILL.md` 和参考手册使用**清晰、克制、有前后因果条理的中文**撰写，禁止堆砌抽象套话和未解释的缩写。
- 用户自己新增或收藏的第三方 Skill 统一放进 `custom-skills/<技能名>/SKILL.md`，并在 `pipeline.toml` 中按需挂载插槽，不要直接改乱核心技能目录。
