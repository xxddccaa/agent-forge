# agent-forge Architecture Specification

## 1. Skill-First Layered Design
`agent-forge` prioritizes **standalone, scenario-driven engineering Skills** backed by an **optional, zero-dependency Python 3.11+ engine**:

1. **Global SSOT Repository (`agent-forge`)**:
   - `core/skills/`: 7 standalone Chinese-authored Open Agent Skills (`aforge-init`, `aforge-grill`, `aforge-architect`, `aforge-build`, `aforge-change`, `aforge-review`, `aforge-release`) + 10-scenario proven stacks reference + storage/architecture/testing decision matrices + release patterns.
   - `core/pipeline.toml` & `custom/skills/`: Composable stage slot configuration and user extension directory (`install.sh` syncs both `core/skills/` and `custom/skills/` across Antigravity, Claude Code, and Codex CLI).
   - `core/profiles/`: Scenario-aware stack craftsmanship presets (`generic`, `python-backend-ai`, `ts-fullstack`, `go-service`) with **empty default `banned_dependencies`**.
   - `core/templates/`: Lightweight Markdown scaffolding templates (including `.agent-forge/pipeline.toml`).
   - `src/agent_forge/`: Optional pure stdlib Python 3.11+ CLI & guardrails engine (including `pipeline.py` and `aforge slots`).
   - `adapters/`: Thin runtime wrappers (`antigravity/`, `claude/`, `codex/`).
   - `scripts/install.sh`: Skill-First default installer (symlinks pure Skills + custom Skills + optional `aforge` CLI; lifecycle Hooks strictly opt-in via `--with-hooks`).
2. **Per-Project Workspace (`<target-repo>/.agent-forge/`)**:
   - `config.toml`: Project-local mode (`assist | standard | strict | light | off`) and optional per-project gate rules.
   - `constitution.md`: Project-specific engineering principles.
   - `state.json` + `STATE.md`: Machine-readable and human/AI-readable lifecycle state.
   - `specs/`: Living domain-organized specifications (`architecture.md`, `data-model.md`, `domains/*.md`).
   - `decisions/`: Append-only ADRs recording scenario trade-offs and revisit triggers.
   - `changes/active/` & `changes/archive/`: 1→N delta workspaces.

## 2. Opt-In Boundary & Mode Semantics
- `config.find_project_root(cwd)` walks upward from `cwd` looking for `.agent-forge/config.toml`, stopping at a `.git` boundary if that repo has no `.agent-forge/config.toml`.
- **`assist` (default)**: Injects helpful session context, blocks only catastrophic shell commands, turns explicit per-project dependency exclusions into `ask` prompts, and never blocks normal coding.
- **`standard` / `strict` (per-project opt-in)**: Enforces spec-lock (`L0` exempt), `allowed_roots`, per-project exclusions, and `Stop` verification gates.

## 3. Hook Normalization Pipeline
`Platform JSON (stdin)` → `hooks/{antigravity,claude}.py` → `FileWriteIntent | ShellCommandIntent | StopCheck` → `guards.py` → `Platform JSON (stdout)`.
