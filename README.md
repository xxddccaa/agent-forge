# agent-forge

Cross-agent **Spec-Driven Development (SDD)**, **adaptive One-Way Door grilling**, and **deterministic lifecycle guardrails** for **Antigravity (`agy`)**, **Claude Code (`claude`)**, and **OpenAI Codex CLI (`codex`)**.

Built as a **Single Source of Truth (SSOT)** repository with a **zero-dependency Python 3.11+ standard library engine**.

---

## Why `agent-forge`?

| Failure Mode | How `agent-forge` Solves It |
| :--- | :--- |
| AI guesses silently or asks trivial questions you already know | **Constitution Filter + One-Way Door Grill + Assumptions Ledger** (`forge-grill`) skips settled defaults and asks only 3–5 high-rework questions per round. |
| AI downgrades stack silently (e.g., SQLite instead of PostgreSQL) | Stack profiles encode `banned_dependencies`; `PreToolUse` + `pre-commit` hooks deterministically block banned manifests, imports, and install commands. |
| Messy repo layout & fragmented files | `.forge/config.toml` enforces `allowed_roots` and `lock_src_until_spec_approved` until `.forge/specs/architecture.md` is signed off (`forge lock-spec`). |
| Weak tests or "looks done" claims | `forge-slice` TDD workflow + `Stop` hook automatically runs your real test/typecheck/lint suite (`stop_verify_commands`) with safe anti-loop guards. |
| Docs rot during 1→N iteration | Living domain specs (`.forge/specs/domains/`) separated from delta workspaces (`.forge/changes/active|archive/`), paired with **L0 / L1 / L2 Change Triage** and `forge check drift`. |
| Unrelated workspaces get blocked | **Opt-In Sentinel**: repos without `.forge/config.toml` (or `mode = "off"`) pass every hook silently with zero interference. |

---

## Repository Architecture

```text
agent-forge/
├── src/agent_forge/              # Pure Python 3.11+ stdlib core engine (`forge` CLI + guards + state + hook translators)
├── core/
│   ├── constitution.default.md   # Cross-project engineering invariants
│   ├── profiles/                 # Stack presets: generic, python-backend-ai, ts-fullstack, go-service
│   ├── templates/                # Scaffolding templates for `.forge/`, AGENTS.md, CLAUDE.md
│   └── skills/                   # Open Agent Skills (SKILL.md + references/) shared identically across all 3 tools
│       ├── forge-init/
│       ├── forge-grill/          # + 4 domain One-Way Door checklists
│       ├── forge-architect/      # + architecture review rubric
│       ├── forge-skeleton/
│       ├── forge-slice/          # + anti-rationalization Red Flags table
│       ├── forge-change/         # 1→N L0/L1/L2 triage & archive flow
│       └── forge-audit/
├── adapters/
│   ├── antigravity/              # Native Antigravity Plugin (plugin.json + hooks.json + rules + run_workflow scripts)
│   ├── claude/                   # Claude Code hook trampoline + safe idempotent settings.json merger
│   └── codex/                    # Codex global snippet + universal git pre-commit hook
├── scripts/
│   ├── forge                     # Direct CLI launcher
│   └── install.sh                # Symlink-based installer (--dry-run, --target, --uninstall, --home)
└── tests/                        # Unit, hook-contract, E2E CLI, and isolated installer tests
```

---

## Quickstart

### 1. Preview & Install Globally (When Ready)
```bash
# Dry-run first — inspects every planned symlink and hook merge without modifying anything
./scripts/install.sh --dry-run

# Mount into Antigravity, Claude Code, Codex CLI, and ~/.local/bin/forge
./scripts/install.sh

# Or target specific tools only:
./scripts/install.sh --target cli,antigravity
./scripts/install.sh --target claude --no-claude-hooks

# Cleanly remove all symlinks and hook entries:
./scripts/install.sh --uninstall
```

### 2. Opt a Project Into Governance (0→1)
```bash
cd /path/to/new-project
forge init --profile python-backend-ai --mode strict --with-git-hook
```
Or inside Antigravity / Claude Code / Codex, invoke **`/forge-init`** → **`/forge-grill`** → **`/forge-architect`**.

Once you approve `.forge/specs/architecture.md`:
```bash
forge lock-spec
```
Then build Slice 0 with **`/forge-skeleton`** and iterate with **`/forge-slice`**.

### 3. Ongoing Maintenance (1→N)
- **L0 (Micro bugfix / hotfix)**: `forge phase ACTIVE --triage L0 --note "Fix edge case"` → failing repro test → fix → `forge check stop`.
- **L1 (Incremental feature / refactor)**: invoke **`/forge-change`** (`forge change new <slug> --level L1`) → TDD slices → sync `.forge/specs/domains/` → `forge change archive`.
- **L2 (Breaking / architectural evolution)**: `forge change new <slug> --level L2` → **`/forge-grill`** → ADR + spec update → slices → **`/forge-audit`** → archive.

### 4. Per-Project Isolation
Every governed repository owns its own `.forge/config.toml` (`mode = "strict" | "standard" | "light" | "off"`), `constitution.md`, `state.json`, `specs/`, and `changes/`. Unmanaged repositories never inherit parent `.forge/` directories.

---

## Development & Testing

```bash
# Run full test suite (zero runtime or test dependencies!)
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Also compatible with pytest if installed:
# PYTHONPATH=src uv run --with pytest pytest -v

# Check repo governance health
PYTHONPATH=src python3 -m agent_forge doctor
PYTHONPATH=src python3 -m agent_forge check drift
```
