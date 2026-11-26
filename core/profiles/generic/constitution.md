## Stack Defaults (Generic)

- **Architecture**: Prefer modular boundaries with explicit domain vs. infrastructure separation; keep external I/O behind thin adapters.
- **Configuration**: All environment-specific values come from environment variables documented in `.env.example`; never commit secrets.
- **Verification**: Establish a single reproducible test/check entrypoint (`Makefile` or package scripts) in the Walking Skeleton phase and register it in `.forge/config.toml` under `stop_verify_commands`.
