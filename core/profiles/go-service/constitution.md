## 工程习惯（Go 服务 / 命令行工具）

- **目录与版本**：按标准布局组织（`cmd/<程序名>/` 入口、`internal/` 私有业务与适配层、`migrations/` 迁移脚本）；落盘前核实本机与最新稳定 Go 版本（截至 2026-11 为 Go 1.26/1.27）。
- **路由分级选型**：标准后端 API 首选原生 **`net/http` `ServeMux`**（零依赖，已原生支持方法匹配与 `{id}` 路径参数）；需要嵌套分组和按组挂中间件选 **`chi`**（100% 兼容 `http.Handler`）；重 JSON 表单校验 CRUD 再选 **`Echo`** 或 **`Gin`**，且核心业务不耦合框架 Context。
- **按场景选存储**：单文件 CLI 或本机工具优先 **SQLite（WAL 模式）**（需要零 CGO 交叉编译可选纯 Go 驱动 `modernc.org/sqlite`）；多用户并发服务端优先 **PostgreSQL**（`pgx` + `sqlc` + `goose` 迁移）。
- **可靠性与交付**：全程透传 `context.Context`，结构化日志用 `log/slog`，包装错误用 `%w`，交付前必跑 `go vet ./...` 与 `go test -race ./...`；CLI 工具配套 GitHub Actions 跨平台编译、一键安装脚本或 Homebrew 分发。
