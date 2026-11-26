# agent-forge

**A Skill-First engineering system that makes AI coding agents (Antigravity, Claude Code, Codex CLI) think and build like a Principal Engineer** — from 0→1 greenfield architecture through 1→N long-term evolution.

- **Scenario over dogma**: Uses explicit architectural trade-off matrices (e.g., SQLite WAL for local/embedded/zero-ops tools vs. PostgreSQL for multi-user concurrent services) rather than rigid global bans.
- **100% standalone Skills**: Works out-of-the-box as pure Markdown Skills across Antigravity, Claude Code, and Codex CLI — **no CLI or Hooks required**.
- **Optional safety-net engine**: Includes an optional zero-dependency Python 3.11+ CLI & gentle lifecycle Hooks (`--with-hooks`) if you ever want deterministic verification or per-project guardrails.

---

## The 6 Core Skills (`core/skills/`)

| Skill | Stage | What It Makes the AI Better At |
| :--- | :--- | :--- |
| **`forge-init`** | Onboarding | Lightweight `.forge/` living workspace setup without disrupting existing code or imposing stack dogmas. |
| **`forge-grill`** | 0→1 / L2 Clarity | **Dependency-Frontier Interview**: skips settled trivia, asks *all* currently unblocked One-Way Door questions per round (no artificial cap), defers dependent follow-ups to the next round, puts `A (Recommended)` first, explains technical jargon in plain language, and includes an **Assumptions Ledger**. |
| **`forge-architect`** | Blueprint | **Scenario Decision Matrices** (`storage`, `architecture & anti-fragmentation`, `high-value testing`), explicit **Directory Ownership Table**, ADRs with revisit triggers, and vertical slice planning. |
| **`forge-build`** | Slice 0 → N | Walking Skeleton + cohesive vertical slices, **anti-fragmentation discipline**, high-value tests (rejecting mock-slop), no silent architecture swaps, mandatory real verification. |
| **`forge-change`** | 1→N Evolution | **L0 / L1 / L2 Change Triage** (tiny fixes stay fast; features use delta workspaces under `.forge/changes/` and merge back into `.forge/specs/domains/` to prevent doc rot). |
| **`forge-review`** | Quality Audit | Independent skeptical review across architecture fit, code cohesion, correctness/edge cases, security, test substance, and spec drift. |

---

## Quickstart

### 1. Preview & Install Skills Across All 3 Tools (Skill-First Default)
```bash
# Preview symlinks without touching anything
./scripts/install.sh --dry-run

# Mount pure Skills into Antigravity, Claude Code, Codex CLI + optional `forge` CLI
# (Zero hooks injected by default!)
./scripts/install.sh

# Optional: also enable lifecycle hooks for Antigravity & Claude Code (backs up existing settings)
./scripts/install.sh --with-hooks

# Cleanly remove all symlinks & hook entries
./scripts/install.sh --uninstall
```

### 2. Use Immediately in Any Project
- **0→1 New Project**: invoke `/forge-grill` → `/forge-architect` → `/forge-build` → `/forge-review` (in Codex CLI: `/skills` or ask to follow `forge-grill`).
- **1→N Ongoing Iteration**: invoke `/forge-change` — automatically routes **L0** quick bugfixes, **L1** incremental features, and **L2** architectural migrations.
- **Per-Project Isolation**: Every project keeps its own `.forge/` specs, ADRs, and optional `config.toml` in its own Git repository. Unmanaged projects stay completely untouched.

---

## Optional CLI & Guardrail Modes (`forge`)

If you also want deterministic CLI helpers or per-project guardrails (`forge init --mode assist|standard|strict|light|off`):
- **`assist` (default)**: Injects concise project state at session start, protects against catastrophic shell commands (`rm -rf /`, `DROP DATABASE`), and never blocks normal coding.
- **`standard` / `strict` (opt-in per project)**: Optionally enforces `lock_src_until_spec_approved`, `allowed_roots`, any project-specific `banned_dependencies` you explicitly add after an ADR, and `Stop` test verification.

```bash
# Run full zero-dependency test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Check repo governance health
./scripts/forge doctor
```
