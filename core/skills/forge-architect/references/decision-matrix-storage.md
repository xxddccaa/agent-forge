# Scenario Decision Matrix: Storage & Persistence

**Core Rule**: Never pick storage by habit or dogma. Match storage to the **actual concurrency, deployment, operational budget, and query profile** of the project.

| Storage Option | Choose When (Positive Signals) | Avoid When (Red Flags) | Engineering Notes & Evolution Path |
| :--- | :--- | :--- | :--- |
| **SQLite (with WAL mode)** | Local-first apps, CLI tools, desktop apps, developer tools, embedded single-node services, zero-ops deployments, read-heavy/single-writer workloads, local caches/indexes. | Multi-instance horizontal scaling, high concurrent multi-writer traffic, multiple independent services sharing one DB, heavy analytical joins or native `JSONB`/full-text/pgvector needs. | Enable `PRAGMA journal_mode=WAL`, `PRAGMA foreign_keys=ON`, `busy_timeout`. Keep SQL/repository layer cleanly behind an interface if future migration to PostgreSQL is plausible. |
| **PostgreSQL** | Multi-user web SaaS, backend APIs, concurrent writes, strict relational/ACID integrity, complex queries/indexes, row-level multi-tenancy, vector (`pgvector`) or `JSONB` + relational hybrid, long-lived team services. | Pure offline desktop/CLI tool where requiring users to run a DB server ruins UX; tiny throwaway scripts. | Provide `docker-compose.yml` for one-command local dev + explicit versioned migrations from Slice 0. |
| **Redis / Valkey** | Ephemeral cache, distributed rate limiting, short-lived sessions, lightweight pub/sub or job queues alongside a primary durable DB. | Primary system of record where data loss or lack of relational joins hurts. | Never treat cache as source of truth; define TTLs and cache-miss/outage fallback behavior. |
| **Object Storage (S3 / R2 / Local FS)** | User uploads, media, large blobs, artifacts, backups. | Small structured relational records requiring transactional updates. | Store metadata + object keys in DB, binary payload in object storage; prefer signed URLs for large uploads. |
| **Plain Files (TOML / JSON / Markdown)** | Git-versioned configs, human-editable specs/rules, small deterministic state files (< a few MB), single-process tools. | Concurrent writers without locking, high-frequency updates, relational queries. | Use atomic write-then-rename for crash safety; validate schema strictly on load. |

## Mandatory Sanity Check Before Choosing
Ask yourself:
1. **Who deploys and operates this?** (End-user laptop → SQLite/Files often wins; managed server/VPS/cloud → PostgreSQL shines.)
2. **What is the write concurrency?** (Single local process → SQLite is fast and simple; concurrent multi-user API / multiple workers → PostgreSQL avoids write-lock pain.)
3. **What happens in 6 months if this succeeds?** Record the exact trigger condition in an ADR (e.g., *"Start with SQLite WAL for single-node local use; migrate to PostgreSQL if we add multi-user cloud sync"*).
