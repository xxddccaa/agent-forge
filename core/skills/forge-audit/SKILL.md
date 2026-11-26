---
name: forge-audit
description: >-
  Run an independent architecture, security, test-quality, and spec-drift audit
  on a governed repository. Use after completing a milestone, before merging an
  L2 change, or periodically to detect drift between code and `.forge/specs/`.
---

# Forge Audit — Independent Verification & Drift Calibration

## Goal
Counteract single-session confirmation bias ("athlete grading their own exam") by auditing code, tests, and specs from a skeptical reviewer's perspective.

## Procedure
1. **Run Deterministic Checks First**:
   ```bash
   forge doctor
   forge check drift
   forge check stop
   ```
2. **Audit Across 4 Dimensions** (prefer launching a fresh read-only subagent or Antigravity `run_workflow` script from `adapters/antigravity/workflows/` when available):
   - **Architecture & Layout**: Does actual code match `.forge/constitution.md` and `.forge/specs/architecture.md`? Are there cyclic imports, bloated files, or leaked infrastructure details?
   - **Data & Contracts**: Do migrations/schemas/API handlers match `.forge/specs/data-model.md` and `.forge/specs/domains/*.md`? Check error handling, timeouts, and idempotency.
   - **Security & Secrets**: Check auth enforcement on every mutation/read, input validation, injection vectors, hardcoded secrets, and unsafe shell/file handling.
   - **Test Substance**: Do tests actually assert real behavior and failure paths (not tautological mocks or coverage padding)?
3. **Report Structured Findings**:
   - Group findings strictly by severity: **P0 (Blocker)**, **P1 (Should Fix)**, **P2 (Nit / Tech Debt)**, and **Spec Drift Items**.
   - Every finding MUST cite exact file paths, concrete impact, and a minimal fix recommendation.
4. **Calibrate Specs**:
   - Propose concrete updates to `.forge/specs/` for any intentional code evolution so the repository's living specs stay accurate.
