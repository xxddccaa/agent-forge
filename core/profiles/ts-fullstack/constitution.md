## Stack Craftsmanship (TypeScript Fullstack / Web App)

- **Toolchain**: Strict TypeScript (`"strict": true`, avoid casual `any`), `pnpm`, runtime validation (`zod`) at API/form/env boundaries.
- **Storage by Scenario**:
  - Multi-user hosted SaaS / concurrent API writes → **PostgreSQL** (Drizzle/Prisma + explicit migrations + local `docker-compose.yml`).
  - Local-first desktop/Electron/single-user self-hosted tool → **SQLite (WAL mode)** can be ideal and zero-ops.
  - Record the scenario rationale in `.forge/decisions/`.
- **Security & Cohesion**: Enforce authN/authZ strictly on the server for every protected read/mutation; share request/response schemas from a single source of truth; never expose secrets to client bundles.
- **Verification**: Wire `typecheck`, `lint`, and high-value unit/integration tests from Slice 0.
