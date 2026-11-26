# agent-forge Global Opt-In Rule

1. **Opt-In Silence**: Only apply `.forge/` project guidance when the current workspace contains `.forge/` (or when the user explicitly invokes a `forge-*` skill).
2. **When `.forge/` Exists**:
   - Read `.forge/STATE.md`, `.forge/constitution.md`, and `.forge/specs/architecture.md` before changing architecture or adding new modules.
   - Use scenario-driven judgment (`forge-grill` -> `forge-architect` -> `forge-build` -> `forge-review` for 0-to-1 / L2 work, and `forge-change` for 1-to-N iteration).
   - Never apply blanket stack dogmas (e.g., choose SQLite vs. PostgreSQL based on the actual scenario and document trade-offs in ADRs).
