# ADR-0002: Single Source of Truth (SSOT) with Thin Platform Adapters

- **Status**: Accepted
- **Date**: 2026-11-26

## Context
Users switch across Antigravity (`agy`), Claude Code (`claude`), and OpenAI Codex CLI (`codex`). Duplicating prompts, checklists, or gate rules per tool causes immediate drift.

## Decision
1. Author all workflow skills once in `core/skills/aforge-*/SKILL.md` following the open Agent Skills standard.
2. Centralize all deterministic checks in `src/agent_forge/guards.py` exposed via `aforge check ...`.
3. Keep `adapters/{antigravity,claude,codex}/` strictly as thin protocol bridges and install via symlinks (`scripts/install.sh`).
4. Provide a universal Git `pre-commit` bridge so Codex CLI and manual commits share the exact same verification gates.
