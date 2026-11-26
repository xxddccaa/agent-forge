---
name: forge-init
description: >-
  Onboard a new or existing project into lightweight `.forge/` living specs and
  engineering conventions. Use when starting a 0-to-1 project or introducing
  structured long-term documentation into an existing repository. Works
  standalone with pure files (no CLI or hooks required).
---

# Forge Init — Lightweight Project Onboarding

## Goal
Set up a clean, project-isolated workspace knowledge base (`.forge/`) without imposing rigid stack dogmas or disrupting existing code.

## Standalone Procedure (Zero External Tool Required)
1. **Inspect First, Never Assume**:
   - Check if `.forge/` or existing architecture docs (`docs/`, `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`, `package.json`, `go.mod`) already exist.
   - If `.forge/` already exists, summarize `.forge/STATE.md` and ask what the user wants to do next instead of overwriting anything.
2. **Understand Project Nature**:
   - Identify whether this is a **0→1 greenfield** repo or an **existing (brownfield)** repo.
   - Note the user's stated stack preferences (or leave stack undecided until `forge-grill` & `forge-architect` evaluate the real scenario).
3. **Create Minimal Living Workspace Structure**:
   - If the optional `forge` CLI is installed and the user wants config/checks, you may run `forge init --profile <generic|python-backend-ai|ts-fullstack|go-service> --mode assist`.
   - Otherwise, create the clean Markdown files directly:
     - `.forge/STATE.md`: current phase, active goal, key decisions.
     - `.forge/constitution.md`: this project's own agreed engineering principles (only what genuinely fits this project).
     - `.forge/specs/architecture.md`: system design, directory ownership table, module boundaries.
     - `.forge/specs/data-model.md`: storage choice + schema/invariants (when stateful).
     - `.forge/specs/domains/`: domain-level living behavior specs.
     - `.forge/decisions/`: append-only ADRs explaining *why* choices were made for this scenario.
     - `.forge/changes/active/` and `.forge/changes/archive/`: 1→N delta workspaces.
     - `AGENTS.md` (and `CLAUDE.md` pointing `@AGENTS.md`): concise repo entry guide (<80 lines).
4. **Next Step**:
   - **0→1 project**: immediately transition into **`forge-grill`** to clarify scenario constraints and One-Way Door decisions.
   - **Existing project**: summarize observed architecture & blind spots, then transition to **`forge-change`** or **`forge-review`**.
