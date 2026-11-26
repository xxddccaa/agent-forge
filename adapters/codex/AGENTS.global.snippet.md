# agent-forge Global Opt-In Rule (Codex CLI)

Only apply `agent-forge` rules when the current workspace contains `.forge/config.toml`.
When `.forge/config.toml` exists:
1. Read `.forge/STATE.md` and `.forge/constitution.md` before designing or editing code.
2. Invoke `forge-*` skills (`forge-grill`, `forge-architect`, `forge-skeleton`, `forge-slice`, `forge-change`, `forge-audit`) according to current phase and change triage (`L0` / `L1` / `L2`).
3. Run `forge check stop` before finishing any coding turn.
