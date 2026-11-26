## Stack Craftsmanship (Python Backend / AI / CLI)

- **Toolchain**: Python 3.11+, managed cleanly with `uv` (`pyproject.toml` + `uv.lock`), formatted/linted with `ruff`, tested with `pytest` (or zero-dep `unittest` for lightweight CLIs/hooks).
- **Storage by Scenario**:
  - Local tools, CLIs, single-node desktop/embedded apps → **SQLite (WAL mode + foreign keys)** or atomic JSON/TOML files are clean and zero-ops.
  - Multi-user concurrent web services, shared state, complex relational/vector workloads → **PostgreSQL** with explicit versioned migrations and local `docker-compose.yml`.
  - Record the scenario rationale in `.forge/decisions/` and avoid silent mid-project swaps.
- **Typing & Boundaries**: Use typed models (`dataclasses` or Pydantic v2) at I/O boundaries; validate configuration at startup; keep pure domain logic separate from transport/DB adapters.
- **AI / LLM Hygiene**: Keep prompt templates, model clients, tool schemas, and structured output validation modular; enforce timeouts, bounded retries, and deterministic offline tests using recorded fixtures.
