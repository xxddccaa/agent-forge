# 分场景公认成熟技术栈与工程习惯参考（截至 2026-11 核查）

## 使用前提（两条铁律）
1. **参考而非教条**：用户明确指定技术栈时无条件尊重用户；用户未指定时，优先从本手册对应场景中选择**生态成熟、长期好维护、AI 写代码准确率最高**的稳定组合，并向用户说明选型理由。
2. **版本必须现查，禁止凭旧记忆写死**：下面标注的是截至 **2026-11** 核查的主流稳定版本基线。正式落盘 `package.json` / `go.mod` / `pyproject.toml` / `Dockerfile` 前，必须先核对本机工具版本（`node -v`、`go version`、`python3 --version`）或查证目标运行平台（如云托管 RDS、GitHub Actions runner）支持的最新稳定大版本。

---

## 场景 1：前端管理后台 / 交互型工具 SPA（无需搜索引擎收录）
- **公认成熟组合**：
  - 核心框架：**React 19**（当前稳定 `19.3.x`）+ **TypeScript**（必须开启 `strict: true`）
  - 构建与样式：**Vite 8**（`8.3.x`，集成 Rolldown 编译极快）+ **Tailwind CSS 4**（`4.3.x`，CSS 优先配置）+ **shadcn/ui**（组件源码归自己仓库可控，不被黑盒组件库绑死）
  - 数据请求与校验：**TanStack Query**（管理服务端状态、缓存与重试）+ **Zod**（表单与接口入参出参校验）
  - 包管理与运行环境：**pnpm** + **Node.js LTS**（当前 Active LTS `26.x`；如云平台暂未切到 26，选维护中的 `24.x` LTS）
  - 测试：**Vitest**（逻辑与组件单测）+ **Playwright**（关键业务路径端到端验证）
- **为什么这么选**：React + Vite + Tailwind + shadcn/ui 是当前前端生态兼容性最好、组件质量最稳定、AI 产出一次跑通率最高的标准组合；客户端状态简单时优先用 React 状态或轻量 **Zustand**，不轻易引入笨重状态管理框架。

## 场景 2：全栈 Web 应用 / 需 SEO 收录的对外产品与 SaaS
- **公认成熟组合**：
  - 全栈框架：**Next.js 16**（Active LTS `16.4.x`，App Router）+ **React 19** + **TypeScript（strict）** + **Tailwind CSS 4** + **shadcn/ui**
  - 数据库与 ORM：**PostgreSQL**（最新稳定 **19**；云托管如 RDS / Neon / Supabase 生产最稳常选 **17 / 18**，落盘前先核对云平台支持版本）+ **Drizzle ORM**（轻量、贴近原生 SQL、类型推导极准；团队更习惯 schema 声明式工作流也可选 **Prisma**）
  - 校验与鉴权：**Zod**（全接口边界校验）+ 成熟的会话/认证方案（如 Better Auth / Auth.js，所有写操作和受保护查询必须在服务端鉴权）
- **工程习惯**：本地标配 `docker-compose.yml` 一键拉起 PostgreSQL；每次改表都走显式 SQL 迁移文件，绝不在生产用自动同步推表。

## 场景 3：Go 后端 API / 高并发网络与基础设施服务
- **公认成熟组合**：
  - 语言版本：**Go 1.26 / 1.27**（当前最新稳定 `1.27.x`）
  - **HTTP 路由选型（专业 Go 工程师的明确分级，不再无脑上重框架）**：
    1. **首选默认：标准库 `net/http`（`ServeMux`）** — Go 1.22 之后原生已支持请求方法匹配与 `{id}` 路径参数（`GET /api/v1/users/{id}` + `r.PathValue("id")`）。零外部依赖、长期最稳，**绝大多数标准微服务和轻量 API 直接用标准库即可**。
    2. **需要嵌套路由分组和按组挂中间件：选 `chi`** — 100% 兼容标准 `http.Handler` 接口，不发明私有 Context，保持与标准生态零割裂，是资深 Go 团队公认的“轻量路由标杆”。
    3. **大量重 JSON 表单校验的 CRUD 业务 API：选 `Echo` 或 `Gin`** — 当手动写参数绑定和校验成为开发瓶颈时再引入：`Echo` 的处理器直接返回 `error`，统一错误处理更干净；`Gin` 生态和中文资料最多，结构体 tag 校验省代码。但无论选谁，**业务逻辑必须与路由层解耦**，不要把 `gin.Context` 透传进核心领域层。
  - 数据库与日志：**`pgx`**（PostgreSQL 驱动首选）+ **`sqlc`**（从纯 SQL 生成零反射强类型 Go 代码，性能与可维护性公认一流；若偏快速 CRUD 可选 `GORM`）+ **`goose`** 或 `golang-migrate`（SQL 迁移）+ 标准库 **`log/slog`**（结构化日志）
  - 工程与目录：标准布局 `cmd/<服务名>/`（入口）+ `internal/`（私有业务与适配层）+ `migrations/`；每次交付必跑 `go vet ./...` 与 `go test -race ./...`，服务支持信号优雅停机并全程传递 `context.Context`。

## 场景 4：Python 后端业务服务
- **公认成熟组合**：
  - 语言与包管理：**Python 3.12 ~ 3.14**（当前最新稳定为 `3.15.x`，因部分 C 扩展依赖包发布略滞后，生产与含原生扩展的服务通常选 `3.12 ~ 3.14` 最稳）+ **`uv`**（极速包管理与锁文件 `pyproject.toml` + `uv.lock`，取代传统 `pip` / `poetry` 组合）
  - Web 与校验：**FastAPI** + **Pydantic v2**（请求/响应类型与 `pydantic-settings` 环境变量启动校验）
  - 数据库：多用户并发服务端首选 **PostgreSQL** + **SQLAlchemy 2（异步/同步按需）+ Alembic 迁移**（或原生 `psycopg 3`）；单机自用服务可直接用 **SQLite（开启 WAL 模式）**
  - 质量与测试：**`ruff`**（格式化 + 静态检查二合一）+ **`pytest`**（配合临时数据库或测试容器测真实边界）

## 场景 5：跨平台命令行工具（CLI）/ 本机效率与运维工具
- **首选方案 A（最推荐给跨平台分发）：Go 单文件二进制**
  - 命令行解析：复杂多子命令用 **`cobra`**，简单单命令直接用标准库 `flag`。
  - 本地持久化：简单配置用 TOML/JSON 文件放 `~/.config/<tool>/`；需要检索查询用 **SQLite（WAL 模式）**，纯 Go 零 CGO 需求可选 `modernc.org/sqlite` 以简化交叉编译。
  - **标准交付与升级习惯（不可漏掉）**：配置 **`GitHub Actions` + `GoReleaser`** 自动编译 macOS（arm64/amd64）、Linux、Windows 产物并生成 `checksums.txt` → 提供 **一键安装脚本（`curl -fsSL ... | sh`）** 或 **Homebrew Tap** → 内置 `upgrade` / 版本检查命令。
- **首选方案 B（偏重脚本生态或配合 Python 工具链）：Python CLI**
  - **Python 3.11+ + `uv`** + **`typer`**（或零依赖场景直接用标准库 **`argparse`**）+ 规范 `pyproject.toml` 入口，支持 `uv tool install` / `pipx` 一键安装与升级。

## 场景 6：AI / 大模型 / Agent 应用
- **首选组合**：
  - Python 主栈：**Python 3.12 ~ 3.14** + **`uv`** + **Pydantic v2**（强约束结构化 JSON 输出与工具入参）+ 官方 SDK 或统一模型网关适配层（便于切换 OpenAI / Anthropic / Gemini / Ollama）
  - TypeScript 主栈（偏向 Web 实时流式交互）：**TypeScript + Next.js / Hono + Vercel AI SDK + Zod**
- **必备工程习惯**：
  - 提示词模板、模型调用客户端、工具执行权限、业务逻辑四者严格拆开，绝不把大段 Prompt 硬编码在接口处理函数里；
  - 每次调用记录模型名、耗时、Token 消耗与超时/限次重试；
  - 单元测试使用**本地录制响应样本（fixture）**离线验证解析和异常分支，不把付费真接口塞进常规单测。

## 场景 7：跨平台桌面应用（macOS / Windows / Linux）
- **轻量首选：Tauri 2**（Rust 原生壳 + React 19 / Vite 8 / Tailwind 4 前端）
  - 适合本地工具、开发辅助软件、轻量客户端：安装包仅约 1~15MB、常驻内存低、权限边界清晰。
- **生态完整备选：Electron**（Chromium + Node.js）
  - 适合强依赖成熟 Node 原生插件、或必须保证各操作系统浏览器渲染 100% 完全一致的复杂桌面软件。
- **配套习惯**：本地持久化首选 **SQLite WAL** 放在系统规范应用数据目录；从初版就接入 **GitHub Releases 自动更新检查** 与签名流程规划。

## 场景 8：浏览器扩展插件（Chrome / Edge / Firefox / Safari）
- **公认成熟组合**：**WXT**（基于 Vite 的现代浏览器插件框架，取代旧式手写 manifest 脚手架）+ **Manifest V3** + **React + TypeScript + Tailwind CSS**
- **避坑要点**：
  - Manifest V3 后台是**随时会休眠回收的 Service Worker**，绝不能把业务状态只放在内存全局变量里，必须持久化到 `chrome.storage` 或 `IndexedDB`；
  - 重计算或需要常驻 DOM 的任务放进 **Offscreen Document** 或独立视图页面，禁止加载远程脚本。

## 场景 9：跨平台移动端 App（iOS / Android）
- **偏好与 Web 共享代码 / React 团队**：**Expo（React Native）+ TypeScript**，把数据校验、状态与业务规则抽到共享纯 TS 包，本地轻量数据用 `expo-sqlite`。
- **强定制高帧率 UI / 非 JS 团队**：**Flutter + Dart**，跨端渲染一致性高、组件完备。

## 场景 10：数据处理、本地分析与网页自动化 / 爬虫
- **本地高性能数据分析**：**DuckDB + Polars + Apache Arrow**（单机秒级查询百万/千万级 CSV、Parquet、JSON 文件，比传统 Pandas 快一个数量级且内存友好）。
- **网页自动化与抓取**：
  - 需要渲染 JS / 模拟真实登录交互：**Playwright**（稳定度与跨语言支持公认优于旧 Selenium）；
  - 静态 HTML / 接口抓取：**Python `httpx` + `selectolax`（或 BeautifulSoup）**；
- **必备习惯**：从第一天起内置请求速率限制、指数退避重试、断点续跑（记录已抓进度到本地 SQLite 或检查点文件）和结构化失败日志。
