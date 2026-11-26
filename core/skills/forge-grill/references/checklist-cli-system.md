# One-Way Door Checklist: CLI / Developer / System Tool

Scan for gaps NOT already answered by user prompt or `.forge/constitution.md`:

1. **Distribution & Runtime Footprint**
   - Target OSes (macOS, Linux, Windows), packaging (pip/uv, npm, single Go binary, Homebrew), startup latency target?
2. **Command Surface & Machine Readability**
   - Subcommand grammar, exit codes, `--json` output mode, stdin/stdout piping, interactive TTY vs. non-interactive CI mode?
3. **Config & State Persistence**
   - Config hierarchy (CLI flags > env vars > project config > `~/.config/`), file locking, atomic writes, opt-in boundaries?
4. **Safety, Dry-Run & Idempotency**
   - Destructive operations require `--dry-run`, backups, or explicit `--force`; repeated runs must be idempotent.
5. **Extensibility & Integration**
   - Plugin/hook points, shell completion, error diagnostics (`doctor` subcommand).
