---
name: forge-slice
description: >-
  Implement a single vertical slice using strict Red-Green-Refactor TDD,
  boundary discipline, and deterministic verification before claiming completion.
  Use for every feature slice during 0-to-1 builds and 1-to-N changes.
---

# Forge Slice — Vertical Slice TDD Execution

## Goal
Deliver one cohesive, user-verifiable vertical slice cleanly — with real tests, clean git diff, and zero shortcuts.

## Anti-Rationalization Discipline
Before starting, internalize [red-flags.md](./references/red-flags.md). Never skip tests, never guess APIs, never silence errors, and never declare success without running fresh verification commands.

## Procedure
1. **Load Narrow Context**:
   - Read `.forge/STATE.md`, `.forge/constitution.md`, the relevant `.forge/specs/domains/*.md`, and active change `tasks.md` (if any).
2. **RED — Write Failing Tests First**:
   - Author unit and/or integration tests covering the slice's happy path AND critical edge/error cases.
   - Run the test suite and **observe the new tests fail for the expected reason**.
3. **GREEN — Minimal Clean Implementation**:
   - Implement the cleanest code that satisfies the tests and respects `.forge/specs/architecture.md` module boundaries.
   - Do not add unrequested features, speculative abstractions, or banned dependencies.
   - Run tests and observe them pass.
4. **REFACTOR — Keep Code Unfragmented**:
   - Eliminate duplication, verify naming and cohesion, check file placement against `allowed_roots`.
   - Re-run all tests + typecheck + lint after refactoring.
5. **VERIFY — Deterministic Gate**:
   - Run `forge check stop` and `forge check drift` (or the project's full test/typecheck/lint commands).
   - Inspect `git status` and `git diff --stat` for stray files or unintended edits.
   - Check off the completed slice in `tasks.md` or `.forge/specs/architecture.md` and report concrete verification output.
