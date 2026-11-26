# 架构决策记录 0005：采用零冲突命名空间（`.agent-forge/` + `aforge` + `aforge-*`）

- **状态**：已生效
- **日期**：2026-11-26

## 1. 当时的场景前提
最初版本使用 `.forge/` 作为项目内治理目录、`forge` 作为命令行入口名，但现实开发生态中存在直接命名冲突：
- **Atlassian Forge** 在项目根目录生成 `.forge/` 目录并占用全局 `forge` 命令；
- **Foundry**（以太坊开发框架）核心 CLI 二进制命令也叫 `forge`（连 `forge init`、`forge build`、`forge test` 子命令都撞车）；
- **Electron Forge** 也频繁出现 `forge` 相关配置与心智混淆。

## 2. 最终选了什么
统一采用与仓库名一致、无生态冲突的命名空间：
- 项目内目录：`.agent-forge/`
- 可选命令行入口：`aforge`
- 技能前缀：`aforge-*`（`aforge-init`、`aforge-grill`、`aforge-architect`、`aforge-build`、`aforge-change`、`aforge-review`、`aforge-release`）

## 3. 排除了哪些备选方案以及原因
- 保留 `.forge/` + `forge`：跨项目或多工具链开发时极易与 Foundry / Atlassian 冲突。
- 改为 `.agents/forge/`：虽无冲突，但 `.agent-forge/` 与仓库名一一对应、在仓库根目录自解释性最强。

## 4. 带来的代价与将来重新评估的触发条件
- 几乎无额外代价；因在正式全局挂载和外部项目铺开前完成切换，历史包袱为零。
