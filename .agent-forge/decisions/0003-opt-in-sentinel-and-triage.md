# ADR-0003: Opt-In Sentinel & Three-Tier Change Triage

- **Status**: Accepted
- **Date**: 2026-11-26

## Context
Heavyweight guardrails fail in practice when they block quick throwaway scripts or force full greenfield ceremonies for a one-line bugfix.

## Decision
1. **Opt-In Sentinel**: Hooks activate strictly when the target repo contains `.agent-forge/config.toml` with `mode != "off"`.
2. **Three-Tier Change Triage**:
   - `L0` (Micro/Hotfix): Bypass spec-lock ceremony; require failing reproduction test + verification pass.
   - `L1` (Incremental Change): Lightweight proposal/design/tasks under `.agent-forge/changes/active/`, then archive and merge into `.agent-forge/specs/domains/`.
   - `L2` (0→1 / Breaking Architecture): Full `aforge-grill` → `aforge-architect` → `aforge lock-spec` → `forge-skeleton` → `forge-slice` → `forge-audit`.
