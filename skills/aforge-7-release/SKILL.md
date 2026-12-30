---
name: aforge-7-release
description: >-
  当用户说“准备发版 / 配 CI 自动发布 / 写安装脚本 / 打 Docker 镜像 / 上 Homebrew / 测试与生产灰度发布”，或在功能完工准备对外交付、多机长期使用或线上滚动发版时使用。
  支持两类交付形态：开源/独立软件打包分发（CLI、Python/Node 包、Docker、桌面/插件）与团队在线服务多环境发布（测试验证、分支隔离策略、配置快照与灰度回滚）。
---

# aforge-7-release — 自动化构建、发布、一键安装与升级

## 目标
把“本机能跑的代码”真正变成**随时可一键编译发布、一键安装、平滑升级、出问题能快速回滚**的成品软件，不再停留在“写完代码就结束了”。

详细模板与平台配置要点见 [release-patterns.md](./references/release-patterns.md)。

## 执行步骤（按先后顺序）

### 第 1 步：确认交付形态与目标平台
先读取 `.agent-forge/specs/architecture.md` 和 `.agent-forge/decisions/` 中 `Status: Active` 的有效决策（跳过 `Superseded` / `Deprecated`）；如果访谈阶段尚未定死发布方式，用 1 轮清晰选择题确认（推荐项放 `A`）：
- 目标运行环境（如仅 macOS Apple Silicon，还是跨平台 / Linux 服务器 / 团队 K8s 测试与生产双环境）？
- 分发或发布渠道（GitHub Releases + 一键安装脚本、Homebrew Tap、PyPI / npm、Docker 镜像，还是公司内部 CI/DevOps 平台的测试→生产滚动发布）？
- 升级与回滚方式（内置 `upgrade` / 包管理器升级，还是服务级灰度白名单 + 发前配置快照与上一版本回滚基线）？

### 第 2 步：按项目类型配置标准化发布工程
1. **Go / Rust 等单文件命令行工具**：
   - 在代码中注入版本号、Commit 哈希和构建时间（如 Go `-ldflags`），提供 `--version` 命令。
   - 配置 **GitHub Actions 发布工作流**（推送 `v*` tag 自动触发测试 → 跨平台编译 → 生成 `SHA256SUMS` 校验和 → 创建 GitHub Release 并上传压缩包；Go 项目推荐配 `.goreleaser.yaml` 一步到位）。
   - 提供 **一键安装脚本**（`scripts/install.sh`，自动识别 OS 和 CPU 架构、下载对应 Release、校验 SHA256、安装到 `~/.local/bin` 并提示 PATH），或按需配置 **Homebrew Formula / Tap**。
   - 若需要自升级，实现 `<tool> upgrade`（查询 GitHub Latest Release → 比对当前版本 → 下载并校验 SHA256 → 原子替换当前二进制文件，支持 `--check` 仅检查不替换）。
2. **Python / Node 工具或类库**：
   - 补全 `pyproject.toml` / `package.json` 的入口脚本、版本号、许可协议与排除杂项配置。
   - 配置 GitHub Actions 在打 tag 时先跑全套测试，再自动构建发布包（支持 `uv tool install` / `pipx` / `npx` 或 GitHub Releases 产物）。
3. **Web 前端 / 后端服务**：
   - 编写多阶段精简 `Dockerfile`（非 root 用户运行、`.dockerignore` 排除无关文件、配置健康检查）。
   - 补齐 CI 工作流（PR 自动跑类型检查、代码规范和测试；主分支/tag 构建镜像并附带发布与数据库迁移回滚说明）。
4. **桌面应用 / 浏览器插件**：
   - 配置对应打包产物（如 Tauri 2 updater 清单 + GitHub Releases，或 WXT 多浏览器 zip 打包与商店提审检查）。
5. **团队在线服务 / 多仓灰度发布（如 GitLab/GitHub CI + 内部 DevOps / K8s）**：
   - **环境与分支隔离**：严格遵守团队既定的环境推进与分支策略（例如单主干打 release tag 逐环境晋级；或采用测试/生产双隔离分支时，先在测试环境实测通过，再基于最新生产分支仅精准 `cherry-pick -x` 本次提交合入生产、不整条合入测试分支）；未经明确授权绝不直接变更生产环境。
   - **固定发布顺序与 DDL 前置**：多仓或有依赖服务严格按既定顺序发布（如先库表迁移、再存储/基础服务、最后上层 API 与 Worker）。
   - **发前快照与灰度开关**：改环境变量或发生产前，先脱敏备份当前在线配置与运行版本号作为回滚基线；高风险新功能默认关闭（fail-closed）或先走白名单灰度。
   - **发后核验与立即回滚**：发版收敛后核对 Pod/实例状态、健康检查与实时业务日志，确认无新增报错后再放量，异常按基线立即回滚，并同步更新 `.agent-forge/ENVIRONMENTS.md` 与 `STATE.md`。

### 第 3 步：发布前实测核验（绝不把没验证过的流程推上线）
1. 本地实跑一次全套测试与构建/打包 dry-run（例如 `goreleaser check` / `goreleaser release --snapshot --clean`、`docker build`、或在临时目录测试 `install.sh`）；在线服务发版须先在测试环境完成真实链路验证并确认 CI 门禁全绿。
2. 检查工作流 YAML / 部署模板语法、权限最小化（`permissions: contents: write` 仅限发版任务）以及没有硬编码密钥或明文 Secret 泄漏。
3. 对外分发的项目在 `README.md` 中补全清晰的**安装、升级、卸载**命令说明；团队在线服务同步更新 `.agent-forge/ENVIRONMENTS.md`（记录各环境在线版本、回滚快照路径与关键开关状态）。
4. 检查项目 `.agent-forge/pipeline.toml`（或全局 `pipeline.toml`）的 `after_release` 插槽，确认是否还有收尾扩展步骤。
