## Stack Defaults (TypeScript Fullstack / Web SaaS)

- **Toolchain**: Strict TypeScript (`"strict": true`, ban casual `any`), `pnpm` package manager, runtime schema validation (`zod`) at every API/form boundary.
- **Persistence**: **PostgreSQL** is the default database (Prisma or Drizzle with explicit SQL migrations + local `docker-compose.yml`). **Never silently fall back to `sqlite3` / `better-sqlite3`**.
- **Security & Auth**: Enforce authentication and authorization checks on the server for every mutation and protected read; validate all external inputs; never expose secrets to client bundles.
- **Verification**: Configure `pnpm typecheck`, `pnpm lint`, and automated unit/integration tests (Vitest / Playwright for critical flows) in the Walking Skeleton and wire them into `.forge/config.toml`.
