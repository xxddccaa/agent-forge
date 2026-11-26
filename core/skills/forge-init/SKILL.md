---
name: forge-init
description: >-
  Initialize agent-forge governance in a project repository. Use when starting a
  new 0-to-1 project or opting an existing repository into `.forge/` spec-driven
  governance, choosing a stack profile (`python-backend-ai`, `ts-fullstack`,
  `go-service`, `generic`), and setting strictness mode.
---

# Forge Init — Opt-In Project Bootstrap

## Goal
Bring a repository under `.forge/` governance cleanly without polluting unrelated workspaces.

## Procedure
1. **Detect Repository State**:
   - Check whether `.forge/config.toml` already exists (`forge status`).
   - If it exists, summarize the current phase and stop unless the user explicitly wants re-initialization.
   - Inspect existing files (e.g. `pyproject.toml`, `package.json`, `go.mod`, `.git/`) to infer the best matching stack profile.
2. **Confirm Profile & Strictness** (only if ambiguous):
   - Profiles: `python-backend-ai`, `ts-fullstack`, `go-service`, `generic`.
   - Modes: `strict` (default for production apps), `standard`, `light` (quick prototypes).
   - Recommend enabling `--with-git-hook` when `.git` exists so Codex CLI and manual commits share the exact same pre-commit gates.
3. **Scaffold `.forge/`**:
   - Run:
     ```bash
     forge init --profile <profile> --mode <mode> --with-git-hook
     ```
   - Verify `.forge/config.toml`, `.forge/constitution.md`, `.forge/STATE.md`, `AGENTS.md`, and `CLAUDE.md` were created.
4. **Handoff**:
   - For a **0→1 greenfield project**: immediately advance to `forge phase GRILL` and invoke **`forge-grill`**.
   - For an **existing (brownfield) repository**: run `forge check drift` and invite the user to document baseline specs via **`forge-architect`** (or jump straight to **`forge-change`** after locking baseline specs).
