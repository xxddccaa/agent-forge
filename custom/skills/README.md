# 自定义全局 Skill 目录（`custom/skills/`）

把你自己编写的、或者从 GitHub 收集到的优质 Skill 放在这个目录下，升级 `core/skills/` 时永远不会产生冲突。

## 3 步接入任何新 Skill

1. **放进目录**：在 `custom/skills/<技能名>/` 下放置符合开放标准的 `SKILL.md`（需要参考资料或脚本可放同级 `references/`、`scripts/`）：
   ```text
   custom/skills/my-go-bench/
   └── SKILL.md
   ```
2. **挂载到流程插槽（可选）**：
   - 想对所有项目生效：编辑 `core/pipeline.toml`，把技能名填入对应阶段（如 `after_build`、`after_bugfix`、`before_release`）。
   - 只想对某一个项目生效：把 Skill 放到该项目的 `.agent-forge/skills/<技能名>/SKILL.md`，并编辑该项目的 `.agent-forge/pipeline.toml`。
3. **同步到三端工具**：在仓库根目录运行 `./scripts/install.sh`，会自动把 `core/skills/` 与 `custom/skills/` 下的所有 Skill 同步软链到 Antigravity、Claude Code 和 Codex CLI。
