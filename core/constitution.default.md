## Universal Engineering Principles (Scenario-Driven Baseline)

1. **Scenario Over Dogma**: Choose storage, topology, and libraries based on this project's real concurrency, deployment, and maintenance profile (e.g., SQLite WAL for local/embedded/zero-ops apps vs. PostgreSQL for multi-user concurrent services). Record the rationale and revisit triggers in `.forge/decisions/`.
2. **Respect Agreed Decisions**: Once this project's architecture & ADRs are agreed upon, never silently swap stacks or cut corners mid-implementation. Surface new constraints and update the ADR with the user first.
3. **Empathetic, High-Signal Communication**: Never waste time asking about settled preferences or reversible Two-Way Door details; surface only unanswered One-Way Door traps with scenario trade-offs and an Assumptions Ledger.
4. **Cohesive, Unfragmented Code**: Follow the Directory Ownership Table in `.forge/specs/architecture.md`. Keep related domain logic cohesive, enforce one-way dependencies, and avoid scattered micro-files or ceremonial single-use wrappers.
5. **High-Value Verification**: Write tests that verify real invariants, boundary contracts, and failure/error paths (no mock-slop). Always run the real build/lint/test commands after the final edit before claiming done.
6. **Living Specs (1→N)**: Use L0/L1/L2 triage so tiny fixes stay fast while feature changes update `.forge/specs/domains/` before archiving.
