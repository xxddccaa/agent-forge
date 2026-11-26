# agent-forge Global Opt-In Rule

1. **Opt-In Silence**: Only apply `agent-forge` governance when the current workspace contains `.forge/config.toml`. For workspaces without `.forge/config.toml`, stay completely silent and operate normally unless the user explicitly invokes `forge-init`.
2. **When `.forge/config.toml` Exists**:
   - Read `.forge/STATE.md` and `.forge/constitution.md` before proposing designs or modifying source files.
   - Use `forge-grill` -> `forge-architect` -> `forge lock-spec` -> `forge-skeleton` -> `forge-slice` for 0-to-1 / L2 work, and `forge-change` (L0/L1/L2 triage) for ongoing 1-to-N evolution.
   - Never weaken `.forge/config.toml` or bypass hooks silently; surface any conflict to the user.
