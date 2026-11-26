## Stack Defaults (Python Backend / AI Application)

- **Toolchain**: Python 3.11+, managed by `uv` (`pyproject.toml` + `uv.lock`). Format/lint with `ruff`, test with `pytest`.
- **Persistence**: **PostgreSQL** is the default relational database (with Docker Compose for local dev and Alembic / SQL migrations). **Do NOT silently fall back to SQLite**; only use SQLite if the user explicitly requests an embedded/local-only tool and records an ADR.
- **API & Validation**: FastAPI + Pydantic v2 for typed request/response contracts and explicit error schemas; validate environment config at startup via `pydantic-settings`.
- **AI / LLM Hygiene**: Separate prompt templates, model clients, tool schemas, and structured output validation from business logic; enforce timeouts, retries with backoff, token/cost logging, and deterministic eval/mock tests.
- **Directory Structure**: Keep domain logic under `src/<pkg>/domain/` (or `services/`), HTTP/CLI entrypoints under `api/` or `cli/`, persistence under `infra/` or `db/`, and mirrors under `tests/`.
