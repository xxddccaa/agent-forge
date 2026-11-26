# One-Way Door Checklist: AI / LLM / Agent Application

Scan for gaps NOT already answered by user prompt or `.forge/constitution.md`:

1. **Model Strategy & Provider Lock-In**
   - Single provider vs. multi-provider abstraction; structured JSON outputs, streaming UX, fallback models, token/cost caps?
2. **State, Memory & Retrieval (RAG)**
   - Session persistence (Postgres/pgvector vs. dedicated vector DB), document ingestion/chunking pipeline, citation/grounding requirements?
3. **Tool Execution & Safety Boundaries**
   - Which tools are read-only vs. side-effecting? Which actions require Human-in-the-Loop (HITL) approval?
   - Sandboxing, prompt-injection boundaries, secret isolation, max step/loop budgets?
4. **Latency, Async & Long-Running Jobs**
   - Synchronous streaming response vs. background job queue with progress updates and cancellation?
5. **Evaluation & Deterministic Testing**
   - How do we test without burning live API tokens in CI (recorded fixtures/mocks, deterministic schema checks, golden eval datasets)?
6. **Observability & Cost Governance**
   - Tracing prompts/tool calls/token usage per request/user; redacting PII from traces.
