## Stack Defaults (Go Backend Service / System Tool)

- **Layout**: Standard Go project layout (`cmd/<app>/` entrypoints, `internal/` private domain/adapters, `pkg/` only for genuinely reusable public packages, `migrations/` for SQL migrations).
- **Persistence**: **PostgreSQL** (`pgx` / `sqlc`) is the default relational store with Docker Compose for local development. **Do NOT silently substitute SQLite**.
- **Reliability**: Propagate `context.Context` everywhere, handle graceful shutdown signals, wrap errors with context (`fmt.Errorf("...: %w", err)`), and use structured logging (`log/slog`).
- **Verification**: Always run `go vet ./...` and `go test -race ./...` before declaring any slice done.
