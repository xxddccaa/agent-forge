---
name: forge-architect
description: >-
  Design a cohesive, scenario-driven software architecture before writing
  production code. Uses explicit trade-off matrices (storage, architecture
  topology, testing strategy) to make sound engineering choices, defines a
  strict Directory Ownership Table to prevent fragmented code, records ADRs,
  and plans verifiable vertical slices.
---

# Forge Architect — Scenario-Driven Design & Anti-Fragmentation Blueprint

## Goal
Make the right architectural calls **for this exact scenario** before code starts sprawling, and capture them in concise, living documents that keep future sessions coherent.

## Step 1: Consult Scenario Decision Matrices (On-Demand)
Read the relevant matrix in `./references/` to pressure-test your instincts and avoid lazy or dogmatic defaults:
- Storage & state trade-offs (SQLite vs PostgreSQL vs Redis vs Files vs Object Storage) → [decision-matrix-storage.md](./references/decision-matrix-storage.md)
- Topology, modularity & anti-fragmentation rules → [decision-matrix-architecture.md](./references/decision-matrix-architecture.md)
- High-value testing strategy → [decision-matrix-testing.md](./references/decision-matrix-testing.md)
- Self-review quality checklist → [architecture-review-rubric.md](./references/architecture-review-rubric.md)

## Step 2: Produce Concise, High-Leverage Architecture Artifacts
Write (or update) only the artifacts that earn their keep for this project under `.forge/` (or the repo's existing `docs/` convention):

1. **Architecture Blueprint (`.forge/specs/architecture.md`)**:
   - **Scenario Summary & Explicit Non-Goals**: Why this architecture fits *this* scale, user model, and deployment target.
   - **Component & Data Flow Diagram**: Simple ASCII/Mermaid view of boundaries and external I/O.
   - **Directory Ownership Table (Anti-Fragmentation Contract)**:
     | Path | Single Responsibility | May Depend On | Forbidden Dependencies |
     | :--- | :--- | :--- | :--- |
     | e.g. `src/domain/` | Pure business rules & models | stdlib / types only | DB drivers, HTTP, UI |
     | e.g. `src/infra/` | Storage & external API adapters | `domain/` | UI / CLI handlers |
     | e.g. `src/app/` | Entrypoints, routes, wiring | `domain/`, `infra/` | — |
   - **Key Contracts & Failure Semantics**: Public API/CLI contracts, error shapes, timeouts, idempotency/retry rules.
   - **Testing Strategy**: Which invariants get unit tests, which boundaries get integration tests, and how local runs stay fast.
   - **Vertical Slice Roadmap**: Ordered end-to-end slices starting with **Slice 0 (Walking Skeleton)**.

2. **Data Model (`.forge/specs/data-model.md`)** *(if stateful)*:
   - Chosen storage engine + **scenario rationale**, entities/tables, uniqueness/foreign-key invariants, indexes, migration plan.

3. **Architecture Decision Records (`.forge/decisions/0001-*.md`)**:
   - Capture every non-obvious trade-off (e.g., *Why SQLite with WAL mode here* OR *Why PostgreSQL here*; *Why Modular Monolith*; *Why specific auth model*) + rejected alternatives + **when to revisit this decision**.

4. **Domain Specs (`.forge/specs/domains/<domain>.md`)** *(for multi-domain projects)*:
   - Short behavioral specs per core domain so later 1→N work only loads the affected domain.

## Step 3: Self-Critique & User Sign-Off
1. Run through [architecture-review-rubric.md](./references/architecture-review-rubric.md) before presenting.
2. Present a crisp executive summary (Architecture choices + why they fit the scenario + Directory Ownership Table + Vertical Slice Plan).
3. Wait for user confirmation. Once approved:
   - If the project uses the optional `forge` CLI with strict spec-lock enabled, run `forge lock-spec`.
   - Transition smoothly into **`forge-build`** starting with **Slice 0 (Walking Skeleton)**.
