---
name: forge-build
description: >-
  Execute disciplined 0-to-1 and slice-by-slice software development after
  architecture alignment. Covers Slice 0 (Walking Skeleton) and vertical
  feature slices with anti-fragmentation hygiene, high-value TDD, strict
  no-silent-guessing discipline, and mandatory real verification before
  claiming completion.
---

# Forge Build — Cohesive Vertical-Slice Engineering

## Goal
Turn an approved architecture into clean, cohesive, well-tested, runnable code — one vertical slice at a time — without code sprawl, weak tests, or silent architectural drift.

## Pre-Flight Mindset
Before writing code, internalize [red-flags.md](./references/red-flags.md) and review the testing strategy in `forge-architect/references/decision-matrix-testing.md` (when relevant).

## Part A: Slice 0 — Walking Skeleton (Do This First on 0→1 Projects)
Before building business features, make the project **buildable, runnable, lintable, and testable end-to-end**:
1. Initialize the approved directory layout from `.forge/specs/architecture.md` (only create folders actually needed now — no empty ceremonial folders).
2. Configure dependency manifest/lockfile, strict type-checking, formatter/linter, and `.env.example` (never hardcode secrets).
3. Wire local infrastructure needed by the chosen scenario (e.g., SQLite WAL setup OR Docker Compose PostgreSQL + migration runner).
4. Implement the minimal end-to-end vertical thread (e.g., `/health` route or `--version` CLI) + **one real passing test**.
5. Run the full build + lint + typecheck + test command and verify exit code `0`.

## Part B: Vertical Feature Slices (Slices 1..N)
Build by **end-to-end user value** (never "write all backend layers blindly first, wire and test at the very end"):

### 1. Scope & Cohesion Check (Before Creating Files)
- Read `.forge/STATE.md`, `.forge/specs/architecture.md` (Directory Ownership Table), and the target domain spec.
- Before creating a new file, ask: *"Does this belong inside an existing cohesive module, or is it genuinely a distinct responsibility?"* Prevent scattered micro-files and duplicated types/constants.

### 2. High-Value Test-First Loop (Red → Green → Refactor)
- **RED**: Write concise, high-value tests covering the slice's core invariants, boundary contracts, and failure/error paths (no tautological mock-slop). Run the test suite and verify the new tests fail for the right reason.
- **GREEN**: Implement the cleanest, minimal code that passes the tests while respecting module boundaries and one-way dependencies.
- **REFACTOR**: Review your own `git diff` — remove duplication, simplify convoluted branches, verify naming clarity, ensure zero debug leftovers or stray files.

### 3. No Silent Deviations
- Never silently swap an agreed storage engine, library, or API contract because you hit a minor friction point.
- If real implementation reveals an architectural flaw or new trade-off, **stop, explain the concrete issue with options, and update the ADR/spec with the user first**.

### 4. Real Verification & State Sync (Mandatory Before Finishing)
- Execute the full relevant verification suite (`typecheck`, `lint`, `test` — and `forge check stop` if the project uses optional forge CLI).
- Inspect `git status` and `git diff --stat` to confirm clean layout.
- Update slice checkboxes in `.forge/STATE.md` / `tasks.md` and report concrete verification results (commands run + pass counts).
