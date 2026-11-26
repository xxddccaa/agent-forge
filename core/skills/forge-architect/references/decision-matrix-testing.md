# Scenario Decision Matrix: High-Value Testing Strategy

**Core Rule**: Good tests catch real bugs and enable fearless refactoring. Bad tests pad coverage by mirroring implementation details and mocking away everything meaningful.

## 1. Where to Spend Test Effort (High ROI vs. Waste)

| Test Layer | High-ROI Targets (MUST Test) | Low-ROI Waste (DO NOT Write) |
| :--- | :--- | :--- |
| **Unit Tests (Pure, Fast, Zero I/O)** | Domain invariants, state machines, parsers, pricing/billing math, permission checks, edge cases (empty/null/boundary/malformed inputs), error handling branches. | Testing trivial getters/setters, language built-ins, or asserting that a mock returned the exact value you just hardcoded into the mock. |
| **Contract & Integration Tests (Real Boundaries)** | Real DB queries & migrations (SQLite temp DB or test Postgres container), HTTP API route validation + status codes + auth rejection, CLI subprocess stdin/stdout/exit codes, serialization round-trips. | Mocking the entire database layer when testing a SQL query or ORM mapping (that tests nothing!). |
| **Regression Tests (Bugfixes / L0)** | **Every bugfix MUST start with a failing test reproducing the exact bug**, then prove the fix turns it green. | Fixing a bug "by inspection" without locking down a reproduction test. |
| **AI / LLM & External API Tests** | Deterministic tests using recorded fixtures/fake transport for prompt assembly, structured JSON output parsing, retry/timeout/fallback paths, tool-call validation. | Making live flaky paid LLM API calls in normal unit test runs. |

## 2. Anti-Mock-Slop Checklist
Before finishing any test file, ask:
1. *If I intentionally break a critical branch in production code, will at least one test actually fail?*
2. *Are we testing observable **behavior & contracts** rather than private helper call counts?*
3. *Did we test **failure/rejection paths** (unauthorized access, invalid input, missing resource, duplicate idempotency key, timeout), not just the happy path?*
4. *Do all tests run deterministically offline in seconds with a single command?*
