"""Antigravity `run_workflow` script: Parallel multi-angle Architecture, DB & Security Review.

Run via `run_workflow(ScriptPath="/Users/xd/Developer/agent-forge/adapters/antigravity/workflows/parallel_arch_review.py", Description="Parallel Forge Architecture Review")`.
"""

FINDING_SCHEMA = {
    "type": "object",
    "properties": {
        "reviewer": {"type": "string"},
        "verdict": {"type": "string", "enum": ["APPROVE", "REVISE", "BLOCK"]},
        "p0_blockers": {"type": "array", "items": {"type": "string"}},
        "p1_issues": {"type": "array", "items": {"type": "string"}},
        "spec_drift": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["reviewer", "verdict", "p0_blockers", "p1_issues", "spec_drift"],
}

REVIEW_ANGLES = [
    (
        "Architecture & Layout Reviewer",
        "Inspect `.agent-forge/constitution.md`, `.agent-forge/specs/architecture.md`, and the current "
        "repository layout/diff. Flag module boundary leaks, fragmented files, YAGNI violations, "
        "or unapproved stack deviations.",
    ),
    (
        "Data Model & Reliability Reviewer",
        "Inspect `.agent-forge/specs/data-model.md`, `.agent-forge/decisions/`, migrations, and write paths. "
        "Flag missing constraints/indexes, storage choices that conflict with the recorded scenario "
        "or ADRs, missing idempotency, or unsafe partial failure handling.",
    ),
    (
        "Security & Test Substance Reviewer",
        "Inspect auth boundaries, secret handling, input validation, and test files. Flag "
        "unprotected mutations, secret leaks, shell/SQL injection risks, and superficial or "
        "missing tests.",
    ),
]

phase("Parallel Independent Review")
results = await parallel(
    REVIEW_ANGLES,
    lambda angle: agent(
        f"You are an independent read-only {angle[0]}.\n"
        f"{angle[1]}\n"
        "Cite exact file paths for every finding. Do NOT edit any files.",
        schema=FINDING_SCHEMA,
        role=angle[0],
        type_name="research",
    ),
)

phase("Aggregate Verdict")
blockers = []
for r in results:
    log(f"[{r['reviewer']}] verdict={r['verdict']} blockers={len(r['p0_blockers'])} p1={len(r['p1_issues'])}")
    blockers.extend(f"{r['reviewer']}: {item}" for item in r["p0_blockers"])

print({"verdict": "BLOCK" if blockers else "PASS", "reviews": results})
