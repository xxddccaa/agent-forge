---
name: forge-grill
description: >-
  Run an adaptive, dependency-frontier engineering interview before designing or
  coding a 0-to-1 project or major redesign. Asks all currently unblocked
  One-Way Door questions per round (no artificial cap) grouped by topic, defers
  dependent follow-ups to the next round, always puts the recommended option
  first, explains technical jargon in plain language, and records minor defaults
  in an Assumptions Ledger.
---

# Forge Grill — Dependency-Frontier & Human-Friendly Interview

## Core Philosophy
Think like a **Principal Engineer partnering with a human builder**:
- **Zero blind spots, zero filler**: Never drop an important high-rework question just to fit an artificial quota, AND never waste time asking about settled preferences or trivial reversible details.
- **Dependency-driven rounds (not arbitrary batches)**: Split across rounds *strictly* because Round `N+1` depends on the user's choices in Round `N`.
- **Radical clarity (说人话)**: Frame decisions around concrete user scenarios and real-world consequences. Every technical term or acronym MUST carry a plain-language explanation.
- **No stack dogma**: SQLite vs. PostgreSQL, monolith vs. workers, SSR vs. SPA — evaluate objectively against *this project's* actual scenario.

## Step 1: Calibrate Context & Classify Decisions
Inspect the user's prompt plus any existing repo files (`.forge/constitution.md`, `README.md`, manifests, existing code). Classify every decision point into 3 buckets:

1. **Settled** (explicitly stated by user or already fixed by existing repo) → **DO NOT ASK.**
2. **Two-Way Door** (cheap to change later: naming, minor UI details, internal helper style) → **DO NOT ASK; record sensible defaults in the Assumptions Ledger.**
3. **One-Way Door** (high rework cost / scenario-defining: storage & concurrency fit, data ownership, core workflows, auth/tenancy isolation, external contracts, failure/consistency semantics, deployment constraints, explicit Non-Goals) → **Place into the Dependency Frontier tree.**

## Step 2: Scenario Blind-Spot Scan
Load ONLY the relevant checklist(s) in `./references/` to catch hidden One-Way Door traps:
- Backend / API / Data Service → [checklist-backend.md](./references/checklist-backend.md)
- Fullstack Web / SaaS → [checklist-webapp.md](./references/checklist-webapp.md)
- AI / LLM / Agent App → [checklist-ai-agent.md](./references/checklist-ai-agent.md)
- CLI / Desktop / Local System Tool → [checklist-cli-system.md](./references/checklist-cli-system.md)

## Step 3: Build Rounds by Dependency Frontier (No Artificial Per-Round Cap)
- **Current Round (The Frontier)**: Include **ALL** unanswered One-Way Door questions whose prerequisites are ALREADY known right now — whether that is 2 questions for a tiny utility or 10+ questions for a full product.
- **Withhold Dependent Follow-Ups**: NEVER ask a downstream question whose options depend on an unsettled upstream question (e.g., do NOT ask about PostgreSQL multi-tenant isolation or offline sync conflict resolution until Round 1 settles whether this is a local single-user app or a multi-user cloud service).
- **Group When Many**: If a round has 5+ questions, organize them under 2–4 clean topic headings (e.g., `产品与边界` / `数据与存储` / `安全与部署`) using continuous numbering (`1, 2, 3...`).
- **Iterate Only If Needed**: After the user replies, check whether their choices unlocked new downstream One-Way Doors. If yes, run Round `N+1` containing only the newly unlocked frontier questions; if no, converge immediately.

## Step 4: Mandatory Question Formatting & Plain-Language Rules
Every question MUST follow these 4 rules:
1. **Recommended Option ALWAYS First (`A (推荐)`)**: Place the single best-fit option for *this scenario* at position `A` so the user can accept defaults effortlessly.
2. **Explain Why It Matters (1 line)**: State the concrete risk or rework cost if chosen poorly.
3. **Explain Technical Jargon Inline**: Whenever a technical term appears (e.g., `WAL 模式`, `幂等性`, `多租户隔离`, `乐观锁`, `RBAC`, `SSE vs WebSocket`, `软删除`, `Outbox`), immediately add a short plain-language explanation or concrete analogy so the user never has to guess what a term means.
4. **Concrete Trade-Offs Per Option**: Each option briefly states *what it is in plain words + when it fits + main trade-off*.

### Output Template
```markdown
## Round N — 需拍板的关键决策（按依赖分层）

### [主题分类，如：使用形态与数据存储]
**1. [用通俗语言描述决策点]**
- *为什么现在要定*：[一句话说明选错后的返工代价；如含术语，直接括号解释，如：幂等性（同一请求因网络抖动重复发两次时，不会重复扣款或建重复数据）]
- **A（推荐）**：[推荐方案人话描述] — [最适合当前场景的理由；主要局限]
- **B**：[备选方案人话描述] — [适合什么情况；代价]
- **C**：[其他可行方案] — [适合什么情况；代价]

**2. ...**

---

## 默认假设账本（无异议无需回复，直接生效）
- [假设 1：例如首期 Non-Goals、常规工程默认项]
- [假设 2：...]

> **快答提示**：全部采纳推荐请直接回复 `全A`；只需改个别项可回复如 `2B 5改用本地SQLite，其余A`；有疑问随时追问任意项。
```

## Step 5: Convergence & Handoff
Stop grilling as soon as the dependency frontier is empty (all One-Way Doors settled):
1. Summarize the aligned **Scenario Profile**, **Core Scope**, **Explicit Non-Goals**, **Locked Decisions**, and **Accepted Assumptions**.
2. Proceed directly into **`forge-architect`** to produce the concrete architecture blueprint, Directory Ownership Table, and ADRs.
