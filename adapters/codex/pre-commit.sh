#!/usr/bin/env sh
# Managed by agent-forge: deterministic pre-commit gate shared across Codex CLI, Claude Code, Antigravity & manual commits.
set -eu

AGENT_FORGE_ROOT="{{AGENT_FORGE_ROOT}}"
if [ ! -f ".agent-forge/config.toml" ]; then
  exit 0
fi

PYTHONPATH="${AGENT_FORGE_ROOT}/src${PYTHONPATH:+:$PYTHONPATH}" \
  exec python3 -m agent_aforge check pre-commit
