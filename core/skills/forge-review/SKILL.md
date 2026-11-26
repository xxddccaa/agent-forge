---
name: forge-review
description: >-
  Conduct an independent, skeptical engineering review of code, architecture,
  code cohesion, test substance, security, and spec drift. Use after finishing
  a milestone, before merging significant changes, or periodically to fight
  fragmentation and documentation drift.
---

# Forge Review — Independent Quality, Cohesion & Drift Audit

## Goal
Counteract single-session confirmation bias ("athlete grading their own exam") by reviewing the codebase like a sharp Staff Engineer who did NOT write the code.

## Step 1: Isolate Perspective (When Available)
- Prefer spawning a **fresh read-only subagent** (or Antigravity `run_workflow` scripts in `adapters/antigravity/workflows/`) so the reviewer evaluates the real `git diff`, files, and specs with fresh eyes.
- If the optional `forge` CLI is available, run `forge doctor` and `forge check drift` first for deterministic baseline signals.

## Step 2: Review Across 5 Concrete Engineering Dimensions
Inspect actual code and tests — never review from memory:

1. **Scenario & Architecture Fit**:
   - Do technology, storage, and module boundaries still fit the actual scenario and `.forge/specs/architecture.md` / ADRs?
   - Are there silent workarounds or leaky abstractions contradicting recorded decisions?
2. **Code Cohesion & Anti-Fragmentation**:
   - Are files cohesive and placed in the right directories (no scattered micro-files, no duplicated types/constants, no bloated god functions, no unused dead code)?
3. **Correctness, Edge Cases & Reliability**:
   - Check null/empty handling, error propagation (no swallowed exceptions), timeouts, retries, idempotency, concurrency races, and resource cleanup.
4. **Security & Secrets**:
   - Check authN/authZ on every protected path, input validation at boundaries, SQL/shell/XSS injection vectors, secret handling, and safe defaults.
5. **Test Substance (Catching Weak Tests)**:
   - Do tests verify real behavior, invariants, and failure paths? Flag mock-heavy tautologies, missing error-path tests, or untested high-risk branches.
6. **Living Spec Sync (Drift Check)**:
   - Compare real directory layout, schema/migrations, and public contracts against `.forge/specs/`. Flag any stale or misleading docs.

## Step 3: Actionable Output Format
Report strictly grouped by impact, citing exact file paths and lines:
- **P0 — Must Fix (Bugs, security flaws, broken contracts, data loss risks)**
- **P1 — Should Fix (Fragmentation/cohesion issues, missing high-value tests, architecture leaks)**
- **P2 — Polish / Tech Debt (Optional cleanups)**
- **Spec Drift** (Concrete doc updates needed to keep `.forge/specs/` truthful)

Always include a brief **"What Looks Solid"** note so reviews stay constructive and calibrated.
