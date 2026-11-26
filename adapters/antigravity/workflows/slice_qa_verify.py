"""Antigravity `run_workflow` script: Isolated QA Verification against `.agent-forge/specs/`.

Run after completing a vertical slice so an independent agent verifies tests and git diff
against the specification without sharing the implementer's confirmation bias.
"""

QA_SCHEMA = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "commands_run": {"type": "array", "items": {"type": "string"}},
        "missing_edge_cases": {"type": "array", "items": {"type": "string"}},
        "spec_mismatches": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["passed", "commands_run", "missing_edge_cases", "spec_mismatches", "summary"],
}

phase("Independent Slice QA")
report = await agent(
    "You are an independent QA verification engineer. Read `.agent-forge/STATE.md`, "
    "`.agent-forge/constitution.md`, active `.agent-forge/changes/active/` specs (if any), and inspect "
    "`git diff`. Run the repository verification commands (e.g. `aforge check stop` and "
    "`aforge check drift`). Report honestly whether every acceptance criterion and edge case "
    "is genuinely verified. Do NOT modify production code.",
    schema=QA_SCHEMA,
    role="Independent Slice QA",
)

log(f"QA passed={report['passed']} | {report['summary']}")
print(report)
