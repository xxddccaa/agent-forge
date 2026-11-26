# ADR-0004: Skill-First Center of Gravity & Scenario-Driven Decisions (Zero Global Stack Dogma)

- **Status**: Accepted
- **Date**: 2026-11-26

## Context
v0.1 leaned too heavily into dogmatic global restrictions (e.g., banning `sqlite3` across default backend profiles) and hook-first enforcement. In real engineering, SQLite (with WAL mode) is often strictly superior to PostgreSQL for local tools, CLIs, desktop apps, and single-node zero-ops workloads. Moreover, the primary goal is making AI agents genuinely better software engineers via high-leverage Skills — not locking developers behind bureaucratic gates.

## Decision
1. **Skills as Primary Product**: Refactor to 6 standalone, scenario-aware skills (`aforge-init`, `aforge-grill`, `aforge-architect`, `aforge-build`, `aforge-change`, `aforge-review`) backed by explicit Principal-Engineer decision matrices (`storage`, `architecture/anti-fragmentation`, `high-value testing`). All skills work 100% standalone with zero CLI or Hook installation required.
2. **Zero Global Stack Bans**: Set `banned_dependencies = []` across all default profiles. Exclusions are strictly per-project opt-in AFTER that project records its own ADR.
3. **Gentle Default (`assist` mode) & Skill-First Install**:
   - `aforge init` defaults to `mode = "assist"` (helpful context injection + catastrophic command safety, no intrusive blocking).
   - `scripts/install.sh` installs pure Skills + optional `aforge` CLI by default; lifecycle Hooks require explicit `--with-hooks`.
