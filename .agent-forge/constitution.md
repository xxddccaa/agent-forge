# agent-forge Constitution

## 1. Mission
Provide a Skill-First, scenario-driven engineering system that helps AI coding agents (Antigravity, Claude Code, Codex CLI) design, build, test, and evolve software like a Principal Engineer from 0→1 through 1→N, paired with an optional zero-dependency CLI & gentle hook safety net.

## 2. Architectural Invariants
1. **Pure Standard Library Runtime**: `src/agent_forge/` has zero third-party runtime dependencies (Python >= 3.11 stdlib only, using `tomllib` and `json`).
2. **Engine / State Decoupling**:
   - The global `agent-forge` repo stores reusable methodology (`core/skills`, `core/profiles`, `core/templates`) and deterministic enforcement code (`src/agent_forge`).
   - Individual target projects store ALL project-specific state, specs, decisions, and gate thresholds inside their own `<repo>/.agent-forge/`.
3. **Opt-In Silence**: Any workspace without `.agent-forge/config.toml` MUST bypass all hooks with zero side effects and near-zero latency.
4. **Thin Platform Adapters**: Antigravity, Claude Code, and Codex adapters only normalize tool payloads and invoke the shared `agent_forge` engine.
5. **Dual-Format State**: Machine checks read `.agent-forge/state.json` and `.agent-forge/config.toml`; humans and agents read `.agent-forge/STATE.md` (rendered deterministically from `state.json`).
6. **Safe Loop Guards**: `Stop` hooks MUST never trap users in infinite loops (`continuationActive` / `stop_hook_active` / `USER_CANCELED` / error termination respected).

## 3. Non-Goals (v0.1)
- Do not build a web dashboard or cloud sync service.
- Do not bundle LLM API calls inside deterministic hooks (hooks must remain fast, offline, and deterministic).
- Do not mutate user home configs automatically during development or tests.
