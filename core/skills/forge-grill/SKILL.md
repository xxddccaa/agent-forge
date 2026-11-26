---
name: forge-grill
description: >-
  Run adaptive, low-friction architectural requirements grilling before writing
  specs or code. Use at the start of any 0-to-1 greenfield project or L2 breaking
  redesign to clarify One-Way Door decisions via constitution filtering, domain
  checklist gap scanning, frontier rounds, and an Assumptions Ledger.
---

# Forge Grill — Adaptive One-Way Door Interview

## Core Principles
1. **DO NOT write production code or full implementation plans yet.**
2. **Never annoy the user with what is already known**:
   - First read `.forge/constitution.md` and `.forge/config.toml`.
   - Any stack default or invariant already settled there is **SKIPPED** unless the user's request appears to conflict with it (in which case flag the conflict explicitly).
3. **Only interrogate One-Way Doors (high rework cost)**:
   - **Ask**: data storage & ownership, consistency/idempotency, auth/multi-tenancy, external contracts, deployment/budget boundaries, irreversible API/schema commitments, explicit Non-Goals.
   - **Never ask** (Two-Way Doors): minor naming, styling tweaks, routine CRUD boilerplate, trivial internal helper structure. Put reasonable defaults into the **Assumptions Ledger**.

## Procedure

### Step 1: Gap Analysis Against Domain Checklist
Select and read ONLY the relevant checklist(s) in `./references/`:
- Backend API / Data Service → [checklist-backend.md](./references/checklist-backend.md)
- Fullstack Web / SaaS → [checklist-webapp.md](./references/checklist-webapp.md)
- AI / LLM / Agent App → [checklist-ai-agent.md](./references/checklist-ai-agent.md)
- CLI / Developer / System Tool → [checklist-cli-system.md](./references/checklist-cli-system.md)

Compute the gap set:
`Questions = (High-Risk Checklist Items) - (User Input) - (Constitution Defaults)`

### Step 2: Frontier Round Output Format
Ask in rounds (typically 1–3 rounds). Each round asks **only questions whose prerequisites are already settled** (max **3–5** blocking questions per round).

Always structure your reply in exactly two blocks:

1. **Blocking One-Way Door Decisions (Need Your Call)**
   - Numbered `1..N` (max 5).
   - For each question:
     - **Why it matters** (1 sentence on the failure mode or rework risk).
     - **Options**: `A (Recommended)` / `B` / `C` with crisp trade-offs so the user can reply with `1A 2B 3...`.
2. **Assumptions Ledger (Adopted by Default — Reply Only to Override)**
   - Bullet list of 4–8 sensible defaults derived from the Constitution and best practices.
   - Explicitly state: *"If you have no objections to these defaults, you do not need to comment on them."*

### Step 3: Convergence & Handoff
Stop grilling as soon as no high-risk One-Way Door ambiguity remains:
1. Run `forge phase ARCHITECT --note "Grill converged; ready for architecture spec"`.
2. Summarize the agreed **Scope**, **Non-Goals**, **Locked Decisions**, and **Accepted Assumptions**.
3. Hand off directly to **`forge-architect`**.
