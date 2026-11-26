# agent-forge Project Instructions

This repository develops **`agent-forge`** itself and dogfoods its own `.agent-forge/` governance.

## Mandatory Session Start
Before editing code or proposing architectural changes:
1. Read `.agent-forge/STATE.md` to check the active phase and current work.
2. Read `.agent-forge/constitution.md` to respect core architectural invariants.
3. Read only the relevant spec(s) under `.agent-forge/specs/` for the area you are touching.

## Core Commands
- Run full test suite (zero dependencies): `PYTHONPATH=src python3 -m unittest discover -s tests -v` (also compatible with `pytest`)
- Run CLI locally: `PYTHONPATH=src python3 -m agent_aforge status`
- Run self-verification gate: `PYTHONPATH=src python3 -m agent_aforge check stop`
- Dry-run installer: `./scripts/install.sh --dry-run`

## Non-Negotiable Engineering Rules
- **Zero runtime dependencies**: `src/agent_forge/` MUST use Python 3.11+ standard library only so Hooks stay fast (<50ms) and portable across machines.
- **Opt-in silence**: Hooks MUST return immediate allow/empty output when a workspace has no `.agent-forge/config.toml`.
- **Single Source of Truth**: Keep all guard/state logic in `src/agent_forge/`; platform adapters under `adapters/` MUST stay thin protocol translators.
- **TDD & Verification**: Every guard rule, CLI subcommand, and hook contract must have automated tests under `tests/`.
