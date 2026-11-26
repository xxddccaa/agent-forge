# One-Way Door Checklist: Backend Service / API

Scan for gaps NOT already answered by user prompt or `.forge/constitution.md`:

1. **Primary Persistence & Transactions**
   - Relational schema ownership, ACID transaction boundaries, migration tooling, backup/retention expectations.
   - Check: Does anything require async queues, caching (Redis), object storage (S3), or full-text/vector search?
2. **Identity, AuthN & AuthZ**
   - Single-tenant vs. multi-tenant data isolation (row-level tenant_id vs. schema isolation)?
   - Auth mechanism (JWT, session cookies, API keys, OAuth/SSO, RBAC vs. ABAC)?
3. **Concurrency, Idempotency & Failure Modes**
   - Which write endpoints or webhooks MUST be idempotent?
   - Handling partial failures across external APIs (outbox pattern, retries with backoff, DLQ, compensating actions)?
4. **Public Contracts & Versioning**
   - External API protocol (REST / OpenAPI, gRPC, GraphQL, WebSocket) and backwards-compatibility guarantees.
   - Standard error envelope and pagination/filtering contract.
5. **Scale, Latency & Deployment Topology**
   - Target deployment environment (single VPS Docker, Kubernetes, serverless, private intranet).
   - Expected peak QPS, payload sizes, rate limiting, and hard budget/infra constraints.
6. **Observability & Compliance**
   - PII / sensitive data encryption, audit logs, structured logging, health/readiness probes.
