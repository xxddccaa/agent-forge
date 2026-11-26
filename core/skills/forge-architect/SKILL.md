---
name: forge-architect
description: >-
  Author concrete architecture specifications, data models, ADRs, directory
  boundaries, and a vertical slice execution plan before locking the spec gate.
  Use right after `forge-grill` converges on a 0-to-1 project or L2 redesign.
---

# Forge Architect — Spec-First Blueprint & Lock Gate

## Goal
Turn aligned decisions into durable, concise repository artifacts under `.forge/` so every downstream session (and every coding agent) operates from a single verified source of truth.

## Procedure
1. **Verify Inputs**:
   - Read `.forge/constitution.md`, `.forge/config.toml`, and all decisions from `forge-grill`.
   - Read [architecture-review-rubric.md](./references/architecture-review-rubric.md) to self-check for blind spots before presenting the design.
2. **Draft Core Artifacts** (keep concise, concrete, and free of filler):
   - `.forge/specs/architecture.md`:
     - Problem statement, explicit **Non-Goals**, system diagram, exact **directory tree & module boundary rules**, core API/CLI contracts, non-functional requirements, and **Vertical Slice Plan** (starting with Slice 0: Walking Skeleton).
   - `.forge/specs/data-model.md`:
     - Storage engine (matching Constitution), core entities/tables, keys/indexes, state transitions, migration strategy.
   - `.forge/specs/domains/<domain>.md`:
     - One short domain spec per major business capability (e.g., `auth.md`, `billing.md`) defining invariants and acceptance criteria.
   - `.forge/decisions/0001-*.md` (and additional ADRs for major trade-offs):
     - Record concrete reasons for stack, DB, auth, and deployment choices + rejected alternatives.
3. **Align `.forge/config.toml` Guardrails**:
   - Confirm `allowed_roots`, `src_prefixes`, `test_prefixes`, `banned_dependencies`, and `spec_watch_prefixes` match the planned directory layout.
   - Note: because `.forge/config.toml` is a protected path in `strict` mode, explicitly ask the user to approve any rule updates.
4. **Mandatory Human Sign-Off Gate**:
   - Present a crisp summary of the architecture, directory tree, ADRs, and Vertical Slice Plan.
   - **WAIT for explicit user approval.**
   - Only after approval, run:
     ```bash
     forge lock-spec
     ```
   - Transition to **`forge-skeleton`** for Slice 0.
