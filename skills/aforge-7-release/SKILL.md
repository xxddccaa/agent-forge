---
name: aforge-7-release
description: >-
  当用户说“准备发版 / 配 CI 自动发布 / 写安装脚本 / 打 Docker 镜像 / 上 Homebrew”，或在功能完工准备对外交付与多机长期使用时使用。
  按 CLI、Python/Node 包、Web/后端、桌面/插件形态配置自动化编译、校验和、一键安装、自升级或容器检查并本地实测 dry-run。
---

# aforge-7-release — 自动化构建、发布、一键安装与升级

## 目标
把“本机能跑的代码”真正变成**随时可一键编译发布、一键安装、平滑升级、出问题能快速回滚**的成品软件，不再停留在“写完代码就结束了”。

详细模板与平台配置要点见 [release-patterns.md](./references/release-patterns.md)。

## 执行步骤（按先后顺序）

### 第 1 步：确认交付形态与目标平台
先读取 `.agent-forge/specs/architecture.md` 和 `.agent-forge/decisions/` 中 `Status: Active` 的有效决策（跳过 `Superseded` / `Deprecated`）；如果访谈阶段尚未定死发布方式，用 1 轮清晰选择题确认（推荐项放 `A`）：
- 目标运行环境（如仅 macOS Apple Silicon，还是 macOS arm64/amd64 + Linux + Windows）？
- 分发渠道（GitHub Releases 二进制 + 一键安装脚本、Homebrew Tap、PyPI / npm、Docker 镜像、还是云平台自动部署）？
- 升级体验（是否需要内置 `upgrade` / 自动检测新版本命令，还是交给 Homebrew / 包管理器升级）？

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

### 第 3 步：发布前实测核验（绝不把没验证过的流程推上线）
1. 本地实跑一次全套测试与构建/打包 dry-run（例如 `goreleaser check` / `goreleaser release --snapshot --clean`、`docker build`、或在临时目录测试 `install.sh` 的下载解析与安装逻辑）。
2. 检查工作流 YAML 语法、权限最小化（`permissions: contents: write` 仅限发版任务）以及没有硬编码密钥。
3. 在 `README.md` 中补全清晰的**安装、升级、卸载**命令说明。
4. 检查项目 `.agent-forge/pipeline.toml`（或全局 `pipeline.toml`）的 `after_release` 插槽，确认是否还有收尾扩展步骤。
