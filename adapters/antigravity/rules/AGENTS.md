# agent-forge 全局静默规则

1. **按需生效，不打扰无关项目**：只有当当前工作区存在 `.agent-forge/` 目录、或用户显式调用 `aforge-*` 技能时，才启用以下约定；其他目录保持完全正常行为。
2. **当项目存在 `.agent-forge/` 时**：
   - 修改架构或新增模块前，先读取 `.agent-forge/STATE.md`、`.agent-forge/constitution.md` 与 `.agent-forge/specs/architecture.md`。
   - 新项目或大重构按顺序使用 `aforge-grill` → `aforge-architect` → `aforge-build` → `aforge-review` → `aforge-release`；上线后迭代使用 `aforge-change`。
   - 遵循“按场景选型、说人话解释术语、查看 `.agent-forge/pipeline.toml` 扩展插槽”的原则，不搞教条式一刀切。
