# Engineering Red Flags — AI Failure Modes to Catch & Reject

When you notice any of these impulses during development, pause and take the senior-engineer action instead:

| Bad Impulse (STOP!) | Senior-Engineer Reality |
| :--- | :--- |
| "I'll silently switch the database/library we agreed on because setup looks quicker." | **Never swap agreed architecture silently.** If the chosen tech genuinely doesn't fit reality, surface the trade-off and update the ADR with the user. |
| "Let me create 6 new helper/util files right away so it looks modular." | **Fight fragmentation.** Keep logic cohesive inside domain modules; don't split single-use 15-line helpers into scattered files. |
| "Let me mock the DB / core logic so this unit test passes quickly." | **Reject mock-slop.** Test real behavior, invariants, edge cases, and real boundary contracts (e.g. temp DB / real HTTP handler / real CLI invocation). |
| "This edge case wasn't explicitly mentioned; I'll swallow the error and return `None`." | **Never hide failures silently.** Follow the contract's error model, or flag high-impact ambiguity instead of guessing. |
| "The tests passed before my last 3-line tweak; no need to re-run." | **Always verify after the final edit.** Report real command output, never assumed success. |
| "I'll just put this scratch script / temp file at the repo root." | **Respect the Directory Ownership Table.** Keep the repository layout clean and intentional. |
| "I'll update `.forge/specs/` later after the next feature." | **Specs rot the moment they fall behind.** Sync domain specs as part of closing out the change. |
