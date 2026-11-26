# Scenario Decision Matrix: Architecture Topology & Anti-Fragmentation

## 1. Choosing the Right Topology (Match Scale, Fight Over-Engineering)

| Topology | Best Scenario | Anti-Patterns to Avoid |
| :--- | :--- | :--- |
| **Cohesive Flat Package** (3–8 files) | Focused CLI tools, small utilities, narrow libraries. | Creating 6 empty layers (`controllers/`, `services/`, `repositories/`, `factories/`, `dtos/`, `interfaces/`) for 300 lines of logic. |
| **Modular Monolith (Domain-First)** | **Default winner for 90% of Web SaaS, Backend APIs, and AI Apps.** Clear internal domain modules (`billing/`, `auth/`, `orders/`), single deployable unit. | Splitting into microservices on day 1; letting domains import each other's internal DB tables directly instead of module APIs. |
| **Monolith + Background Worker** | Apps with slow async work (LLM pipelines, webhooks, emails, media processing, scheduled syncs). | Blocking HTTP requests for 30s LLM calls; skipping idempotency keys on retried background jobs. |
| **Multi-Service / Monorepo** | Truly independent deployment lifecycles, distinct runtimes (e.g., TS frontend + Python AI worker), or multiple teams. | Sharing hidden mutable DB state across services without clear ownership or typed contracts. |

## 2. Anti-Fragmentation Engineering Rules (Preventing AI Code Sprawl)

AI coding agents naturally drift toward two opposite extremes: **fragmented micro-file sprawl** OR **unmaintainable god files**. Enforce these concrete boundaries:

1. **Vertical Cohesion Over Horizontal Explosion**
   - Group code by **feature / domain** (`domains/billing/`) rather than scattering one feature across 7 thin technical folders unless the codebase is tiny.
   - Do **not** create a new file for a single 15-line helper used in one place. Keep private helpers next to their sole caller until genuinely reused.
2. **One-Way Dependency Direction**
   - `Entrypoints (API/CLI/UI) → Application/Use-Cases → Domain (pure logic & models) ← Infrastructure Adapters (DB/HTTP/LLM)`.
   - Domain logic MUST stay decoupled from transport frameworks and raw DB drivers so it remains cleanly readable and fast to test.
3. **Single Source of Truth for Types, Schemas & Constants**
   - Never duplicate the same enum, validation rule, or payload shape across 3 files. Define once at the contract boundary and import/derive everywhere else.
4. **Right-Sized Files & Functions**
   - Split a file when it accumulates **multiple distinct responsibilities** (not arbitrarily at 50 lines, and not waiting until 1,500 lines).
   - Every abstraction/interface must earn its existence from a real boundary (e.g. external I/O, storage swap, testability) — **ban single-implementation ceremonial wrappers**.
5. **No Root-Level Clutter**
   - Keep repository root reserved strictly for standard manifests, docs, and approved top-level folders defined in the Directory Ownership Table.
