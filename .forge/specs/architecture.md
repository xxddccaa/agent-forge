# agent-forge Architecture Specification

## 1. Layered Design
`agent-forge` separates **reusable governance methodology** from **project-local state**:

1. **Global SSOT Repository (`agent-forge`)**:
   - `src/agent_forge/`: Zero-dependency Python 3.11+ engine (config discovery, state machine, guards, scaffold, CLI, thin hook translators).
   - `core/skills/`: Open Agent Skills (`SKILL.md` + `references/`) shared identically across Antigravity, Claude Code, and Codex CLI.
   - `core/profiles/`: Stack-specific default constitutions and gate presets.
   - `core/templates/`: Project scaffolding templates.
   - `adapters/`: Minimal per-runtime wrappers (`antigravity/`, `claude/`, `codex/`).
   - `scripts/`: `install.sh` (symlink + safe backup installer) and `forge` launcher.
2. **Per-Project Workspace (`<target-repo>/.forge/`)**:
   - `config.toml`: Project-specific mode (`strict|standard|light|off`) and gate rules.
   - `constitution.md`: Project architectural invariants.
   - `state.json` + `STATE.md`: Machine-readable and human/AI-readable lifecycle state.
   - `specs/`: Living domain-organized specifications (`architecture.md`, `data-model.md`, `domains/*.md`).
   - `decisions/`: Append-only ADRs.
   - `changes/active/` & `changes/archive/`: Delta workspaces for 1→N evolution.

## 2. Opt-In Boundary & Isolation
- `config.find_project_root(cwd)` walks upward from `cwd` looking for `.forge/config.toml`, stopping at a `.git` boundary if that repo has no `.forge/config.toml`.
- Unmanaged repositories NEVER inherit parent `.forge/` configs and all hooks return immediate no-op/allow.

## 3. Hook Normalization Pipeline
`Platform JSON (stdin)` → `hooks/{antigravity,claude}.py` → `FileWriteIntent | ShellCommandIntent | StopCheck` → `guards.py` → `Platform JSON (stdout)`.
