---
name: forge-change
description: >-
  Manage ongoing 1-to-N project evolution after 0-to-1 launch. Triages changes
  into L0 (micro hotfix), L1 (incremental feature/refactor), or L2 (breaking
  architecture change), creates delta workspaces, and enforces spec sync upon
  archiving.
---

# Forge Change — 1→N Lifecycle Evolution

## Goal
Keep a live project evolving smoothly without bureaucratic overhead on small fixes OR documentation rot on major changes.

## Step 1: Change Triage (Choose the Lightest Safe Path)

| Level | Criteria | Workflow |
| :--- | :--- | :--- |
| **L0 — Micro / Hotfix** | Single-point bugfix, typo, minor UI tweak, adding missing tests; zero schema/API/architecture changes | Run `forge phase ACTIVE --triage L0 --note "L0: <short reason>"` → write failing repro test → fix → run `forge check stop` → restore triage to `L1`. No proposal doc needed. |
| **L1 — Incremental Feature / Refactor** | New endpoint, domain logic change, backward-compatible migration, module refactor within existing architecture | Follow **Step 2–4** below (1 short clarification round max + delta workspace + archive). |
| **L2 — Architectural / Breaking Change** | New storage/infra component, breaking API/schema redesign, cross-cutting auth/tenancy change | Run `forge change new <slug> --level L2` → run **`forge-grill`** → update specs & add new ADR in `.forge/decisions/` → implement slices → archive. |

## Step 2: Propose & Design Delta (L1 / L2)
1. Read `.forge/STATE.md`, `.forge/constitution.md`, and **ONLY** the affected `.forge/specs/domains/<domain>.md` (never load unrelated domains or archived changes).
2. If any One-Way Door ambiguity exists for this delta, ask **at most 1 concise round (1–3 questions)** + an Assumptions Ledger.
3. Create the active workspace:
   ```bash
   forge change new <kebab-slug> --level <L1|L2> --summary "<why>"
   ```
4. Fill in `proposal.md`, `design.md` (explicit `ADDED / MODIFIED / REMOVED` deltas + compatibility/migration plan), and `tasks.md`.
5. Get user sign-off on the delta design before coding (mandatory for L2, quick confirmation for L1).

## Step 3: Execute via `forge-slice`
Implement each task in `tasks.md` using **`forge-slice`** (Red-Green-Refactor + `forge check stop`).

## Step 4: Close-Out & Living Spec Sync (Anti-Drift)
Never leave a finished change dangling in `changes/active/`:
1. Merge durable behavior changes into `.forge/specs/domains/<domain>.md`, `.forge/specs/data-model.md`, and `.forge/specs/architecture.md` (if boundaries changed).
2. Add an ADR under `.forge/decisions/` if an architectural choice was made.
3. Archive the change workspace:
   ```bash
   forge change archive
   ```
4. Run `forge check stop` and `forge check drift` to confirm green status.
