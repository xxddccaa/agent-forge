# agent-forge 全局静默规则

1. **按需生效，不打扰无关项目**：只有当当前工作区存在 `.forge/` 目录、或用户显式调用 `forge-*` 技能时，才启用以下约定；其他目录保持完全正常行为。
2. **当项目存在 `.forge/` 时**：
   - 修改架构或新增模块前，先读取 `.forge/STATE.md`、`.forge/constitution.md` 与 `.forge/specs/architecture.md`。
   - 新项目或大重构按顺序使用 `forge-grill` → `forge-architect` → `forge-build` → `forge-review` → `forge-release`；上线后迭代使用 `forge-change`。
   - 遵循“按场景选型、说人话解释术语、查看 `.forge/pipeline.toml` 扩展插槽”的原则，不搞教条式一刀切。
