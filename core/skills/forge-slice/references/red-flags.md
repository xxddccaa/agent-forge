# Red Flags — Common AI Rationalizations to Reject

If you catch yourself thinking any of the excuses below, STOP immediately and take the disciplined action instead:

| Rationalization (STOP!) | Required Engineering Reality |
| :--- | :--- |
| "This function is trivial; it doesn't need a test." | Trivial functions still regress. Write a concise test proving the contract. |
| "PostgreSQL setup takes a minute; let me use SQLite for now and switch later." | **FORBIDDEN.** Switching databases later breaks migrations, types, and queries. Follow `.forge/constitution.md`. |
| "The tests passed before my last small tweak; I don't need to re-run them." | Always re-run verification AFTER the final edit. |
| "I'll just drop this helper file in the repo root quickly." | Respect `allowed_roots` and module boundaries; prevent fragmented code. |
| "The user didn't specify error handling here, I'll swallow the exception." | Never hide failures silently; follow the spec's error contract or ask if it's a One-Way Door. |
| "I'll update `.forge/specs/` later after the next feature." | Specs rot immediately if deferred. Update domain specs before archiving the change. |
| "The Stop hook failed on an unrelated warning; let me bypass or disable the hook." | Never weaken `.forge/config.toml` silently. Fix the failure or discuss explicitly with the user. |
