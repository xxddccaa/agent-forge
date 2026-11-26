---
name: forge-change
description: >-
  Guide ongoing 1-to-N project evolution after initial 0-to-1 launch without
  bureaucracy on tiny fixes or documentation rot on big features. Triages work
  into L0 (quick bugfix), L1 (incremental feature/refactor), or L2 (breaking
  architecture evolution) and keeps living domain specs synchronized.
---

# Forge Change — 1→N Long-Term Evolution

## Goal
Keep a living codebase fast to maintain over months and years: **zero ceremony for small fixes, structured delta specs for real features, and living docs that never rot.**

## Step 1: Triage the Change (Pick the Lightest Safe Track)

| Track | When to Use | Workflow |
| :--- | :--- | :--- |
| **L0 — Quick Fix / Micro Edit** | Obvious single-point bug, typo, small UI tweak, adding missing tests; zero schema/API/architecture changes | **Skip proposal docs completely.** Write a failing regression test reproducing the bug → apply minimal clean fix → run verification suite → done. |
| **L1 — Incremental Feature / Refactor** | New endpoint/command, domain behavior change, backward-compatible migration, module refactor within current architecture | Follow **Steps 2–4** below (at most 1 concise clarification round + lightweight delta notes + `forge-build` + spec sync). |
| **L2 — Architectural / Breaking Evolution** | Changing storage engine (e.g. SQLite → PostgreSQL), breaking API/schema redesign, adding auth/multi-tenancy, splitting major modules | Run **`forge-grill`** (focused on migration & compatibility) → **`forge-architect`** (new ADR + updated specs) → **`forge-build`** → **`forge-review`** → archive. |

## Step 2: Narrow-Context Delta Design (L1 / L2)
1. **Load Narrow Context Only**:
   - Read `.forge/STATE.md`, `.forge/constitution.md`, and **ONLY** the affected domain spec(s) in `.forge/specs/domains/`. Never pull in unrelated domains or archived history.
2. **Clarify Only Real Delta Risks**:
   - If the change has hidden One-Way Door risks (backwards compatibility, data migration, edge cases), ask the unblocked delta questions in a clear round following `forge-grill`'s formatting rules (recommended option `A` first, plain-language jargon explanations, plus an Assumptions Ledger). If everything is clear, skip questioning and proceed!
3. **Create a Lightweight Change Workspace** (`.forge/changes/active/<YYYY-MM-DD>-<slug>/` — via `forge change new <slug> --level <L1|L2>` if CLI is installed, or plain Markdown files):
   - `proposal.md`: Why, affected domains, In-Scope, explicit Non-Goals.
   - `design.md`: `ADDED / MODIFIED / REMOVED` behavior deltas, migration/rollback notes, failure modes.
   - `tasks.md`: Ordered verifiable slices + close-out checklist.
4. Confirm delta design with the user (mandatory for L2; quick check for L1 when trade-offs exist).

## Step 3: Build via `forge-build`
Execute slices cleanly with high-value tests and full verification.

## Step 4: Close-Out & Living Spec Sync (Anti-Drift)
Before wrapping up an L1 or L2 change:
1. Merge durable behavior updates into `.forge/specs/domains/<domain>.md`, `.forge/specs/data-model.md`, and `.forge/specs/architecture.md` (if boundaries changed).
2. Add an ADR under `.forge/decisions/` if an architectural decision changed.
3. Move the completed folder from `.forge/changes/active/` to `.forge/changes/archive/` (or run `forge change archive`) and update `.forge/STATE.md`.
