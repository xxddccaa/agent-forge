# agent-forge Global Opt-In Rule (Codex CLI)

Only apply `.forge/` project guidance when the current workspace contains `.forge/` (or when a `forge-*` skill is invoked explicitly).
When `.forge/` exists:
1. Read `.forge/STATE.md` and `.forge/constitution.md` before designing or editing code.
2. Use `forge-grill`, `forge-architect`, `forge-build`, `forge-change`, and `forge-review` according to project stage and change triage (`L0` / `L1` / `L2`).
3. Verify builds and high-value tests after your final edit before concluding.
