# Architecture Self-Review Rubric

Before presenting `.forge/specs/architecture.md` to the user, verify every item:

1. **Constitution Compliance**: Zero contradictions with `.forge/constitution.md` (especially database engine, language toolchain, and security invariants). Any intentional exception has a dedicated ADR.
2. **Bounded Modules**: Every top-level folder has a single clear responsibility; no cyclic dependencies between domain and infrastructure layers.
3. **Contract Clarity**: Inputs, outputs, error shapes, and idempotency/retry semantics are defined explicitly.
4. **Data Integrity**: Primary keys, foreign keys, uniqueness constraints, and migration strategy are concrete (not "we'll add a DB later").
5. **YAGNI / KISS**: No speculative microservices, message brokers, or abstractions unmotivated by actual MVP requirements.
6. **Verifiable Slices**: Every slice in the plan ends with a concrete automated test or command proving it works end-to-end.
