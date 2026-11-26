# ADR-0001: Python 3.11+ Standard Library Only & TOML Configuration

- **Status**: Accepted
- **Date**: 2026-11-26

## Context
Lifecycle hooks execute synchronously on `PreToolUse`, `PostToolUse`, `SessionStart`, and `Stop`. Any dependency on virtual environments, compiled binaries, or heavy third-party packages increases cold-start latency and breaks portability across projects and agent runtimes.

## Decision
1. Implement `src/agent_forge` using **Python 3.11+ standard library only** (`tomllib`, `json`, `pathlib`, `re`, `subprocess`, `argparse`, `dataclasses`).
2. Use `.agent-forge/config.toml` for human-edited configuration (comment-friendly, natively parsed by `tomllib`) and `.agent-forge/state.json` for machine-written state (paired with auto-rendered `.agent-forge/STATE.md`).

## Consequences
- Sub-40ms hook startup with zero runtime install friction.
- Development tests still use `uv` + `pytest` cleanly without polluting runtime requirements.
