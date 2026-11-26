## Stack Craftsmanship (Go Service / System Tool)

- **Layout**: Standard cohesive Go layout (`cmd/<app>/` entrypoints, `internal/` private domain/adapters, `pkg/` only for genuinely reusable public packages, `migrations/` when stateful).
- **Storage by Scenario**:
  - Single-binary CLI, local daemon, or embedded agent tool → **SQLite (WAL mode)** or embedded KV store is often optimal.
  - Concurrent networked backend service → **PostgreSQL** (`pgx` / `sqlc`) with explicit SQL migrations.
  - Document the rationale in `.forge/decisions/`.
- **Reliability**: Propagate `context.Context`, handle graceful shutdown, wrap errors with context (`%w`), use `log/slog`, and verify with `go vet ./...` + `go test -race ./...`.
