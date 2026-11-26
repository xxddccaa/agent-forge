# Architecture Self-Review Rubric

Before presenting `.forge/specs/architecture.md` to the user, verify every item:

1. **Scenario Fit (Zero Dogma)**: Every major choice (storage, framework, topology) is explicitly justified by *this project's* actual concurrency, deployment, and maintenance scenario — with clear revisit triggers recorded in ADRs.
2. **Anti-Fragmentation Clarity**: The Directory Ownership Table clearly states each folder's single responsibility and one-way dependency rules; no ceremonial over-layering and no dumping ground.
3. **Contract & Failure Semantics**: Public APIs/CLIs, error shapes, timeouts, idempotency, and partial-failure behavior are concrete.
4. **Data Integrity**: Schema invariants (PK/FK/unique constraints, indexes, migrations) are designed up front instead of deferred.
5. **Explicit Non-Goals**: Scope boundaries are named clearly so MVP stays sharp and avoids premature abstractions.
6. **High-Value Verification Plan**: Every vertical slice ends with concrete, high-ROI automated tests and runnable verification steps.
