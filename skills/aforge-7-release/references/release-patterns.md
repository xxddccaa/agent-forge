# 各类型项目标准发布与分发方案参考

## 一、Go 命令行工具（推荐：GitHub Actions + GoReleaser + 一键安装 / Homebrew）

### 1. 版本号注入约定
在 `cmd/<tool>/main.go`（或 `internal/version/`）定义构建变量：
- `version = "dev"`、`commit = "none"`、`date = "unknown"`
- 编译时通过 `-ldflags "-s -w -X ...version=v1.0.0 -X ...commit=... -X ...date=..."` 注入，让 `<tool> --version` 与自升级逻辑有准确版本依据。

### 2. 跨平台编译要点
- 纯 Go 项目优先设置 `CGO_ENABLED=0`，在 Linux runner 上即可同时交叉编译出 `darwin/arm64`（macOS Apple Silicon）、`darwin/amd64`、`linux/amd64`、`linux/arm64`、`windows/amd64` 零依赖单文件。
- 如果依赖 SQLite 且希望保留零 CGO 交叉编译能力，优先选用纯 Go 实现的 `modernc.org/sqlite`；如果强依赖 CGO，则在 GitHub Actions 矩阵里分别用 `macos-latest` 和 `ubuntu-latest` 原生编译。

### 3. 一键安装脚本（`curl -fsSL ... | sh`）必须具备的安全性与体验
- 自动检测 `uname -s`（OS）与 `uname -m`（`arm64/aarch64` vs `x86_64/amd64`）。
- 支持指定版本环境变量（默认拉取 `latest`），下载后**必须比对 `checksums.txt` 的 SHA256**，校验失败立刻中止。
- 下载并解压到临时目录，校验通过后再原子移动到 `~/.local/bin/<tool>`（或 `/usr/local/bin`），并用 `trap` 清理临时目录。
- 完成后打印当前版本，若安装目录不在 `$PATH` 中，给出清晰的一行配置提示。

### 4. 内置自升级（`<tool> upgrade`）设计要点
- 调用 GitHub Releases API 获取最新正式版 tag，用语义化版本（SemVer）比对当前版本。
- 若已是最新版，明确提示并退出码 0；若支持 `--check`，仅输出有无新版本不执行替换。
- 下载新包到同目录临时文件 → 校验 SHA256 → 用临时文件原子替换当前可执行文件路径（`os.Rename`），防止升级中途中断把原程序弄坏；如果程序是通过 Homebrew 安装的，检测路径并友好提示用户改用 `brew upgrade <tool>`。

### 5. Homebrew 分发
- 在 `.goreleaser.yaml` 中直接配置 `brews` 推送到独立仓库 `homebrew-tap`，发版时自动更新 Formula，用户侧只需 `brew install <owner>/tap/<tool>` 与 `brew upgrade <tool>`。

---

## 二、Python 工具与服务
- 命令行工具：规范配置 `pyproject.toml` 的 `[project.scripts]`，提供 `uv tool install <pkg>` 或 `uv tool install git+https://github.com/<owner>/<repo>.git` 一键安装与 `uv tool upgrade <pkg>` 升级。
- 服务部署：多阶段 Docker 镜像（`uv sync --frozen --no-dev`），确保锁文件与生产依赖 100% 一致。

---

## 三、Web 前端与后端服务
- **CI 门禁**：PR 阶段必跑 `typecheck`、`lint`、`test` 和 `build`；主分支或打 tag 后构建发布产物。
- **数据库迁移安全**：生产上线前必须确认迁移脚本是向前兼容的（先加列/双写 → 切流量 → 再删旧列），绝不把破坏性删表/删列和代码发布混在无回滚预案的单次重启里。
- **启动自检**：服务启动时立即校验所有必填环境变量，缺项时直接清晰报错退出，而不是等跑到某个接口才空指针崩溃。

---

## 四、团队在线服务与多仓灰度发布（内部 CI / DevOps / K8s）
- **环境与分支推进**：按团队既定分支隔离策略逐环境验证推进（如单主干 `main` 打 tag 晋级测试→生产；若采用测试/生产双隔离分支，则在测试验证通过后基于最新生产分支仅用 `git cherry-pick -x` 精准合入本次提交并保留源提交 SHA，避免把整条未验证的测试分支带入生产）。
- **跨服务发布顺序**：存在强依赖时固定顺序——先确认向前兼容的 DDL 已执行校验 → 再发底层存储/核心服务 → 最后发上层 API 与异步 Worker。
- **发前快照与回滚基线**：每次修改在线配置或发生产前，先留存当前运行版本与脱敏配置快照；一旦出现异常日志、崩溃重启或核心指标下跌，优先按基线回滚再排查。
- **灰度与防呆**：重要新功能默认关闭（或仅对测试账号/白名单生效），测试环境实跑真实业务请求闭环（而非只看 `/health`）后再评估生产放量；发版完成后立即把最新线上版本与回滚基线原地回写到 `.agent-forge/ENVIRONMENTS.md`。
