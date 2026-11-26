## Universal Engineering Invariants (Baseline Constitution)

1. **Spec Before Code (L2 / 0→1)**: Never write production source code before clarifying One-Way Door decisions, locking `.forge/specs/architecture.md`, and recording key choices as ADRs.
2. **No Silent Stack Downgrades**: Never swap an approved production dependency for a toy/shortcut alternative (e.g., do NOT replace PostgreSQL with SQLite unless the user explicitly approves and records an ADR).
3. **No Silent Guessing**: When encountering high-impact ambiguity (data ownership, auth boundaries, consistency, external contracts, deployment), present concise options with trade-offs and a recommendation rather than guessing silently.
4. **Skip Known Defaults**: Do NOT interrogate the user on decisions already settled by this Constitution or low-cost Two-Way Door details; list minor defaults in an Assumptions Ledger and proceed unless objected.
5. **Clean Modular Layout**: Keep files strictly inside approved root directories (`allowed_roots` in `.forge/config.toml`). Avoid root-level clutter, copy-pasted logic, and god files.
6. **Test & Verify Before Claiming Done**: Every behavioral change requires automated tests and actual execution of verification commands (`typecheck`, `lint`, `test`). Never claim completion without fresh verification evidence.
7. **Keep Specs Alive (1→N)**: After finishing an L1/L2 change under `.forge/changes/active/`, merge behavioral deltas back into `.forge/specs/domains/` and run `forge change archive`.
