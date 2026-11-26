# agent-forge 全局静默规则（Codex CLI）

仅在当前仓库存在 `.forge/` 目录、或用户显式调用 `forge-*` 技能时启用：
1. 设计或改代码前先读取 `.forge/STATE.md`、`.forge/constitution.md` 与 `.forge/specs/architecture.md`。
2. 按阶段使用 `forge-grill`、`forge-architect`、`forge-build`、`forge-change`、`forge-review`、`forge-release`，并核对 `.forge/pipeline.toml` 中的扩展插槽。
3. 交付前必须实跑项目的构建与测试命令。
