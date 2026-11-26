# agent-forge 全局静默规则（Codex CLI）

仅在当前仓库存在 `.agent-forge/` 目录、或用户显式调用 `aforge-*` 技能时启用：
1. 设计或改代码前先读取 `.agent-forge/STATE.md`、`.agent-forge/constitution.md` 与 `.agent-forge/specs/architecture.md`。
2. 按阶段使用 `aforge-grill`、`aforge-architect`、`aforge-build`、`aforge-change`、`aforge-review`、`aforge-release`，并核对 `.agent-forge/pipeline.toml` 中的扩展插槽。
3. 交付前必须实跑项目的构建与测试命令。
