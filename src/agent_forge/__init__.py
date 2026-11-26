"""agent-forge: Cross-agent Spec-Driven Development & deterministic guardrail engine."""

from __future__ import annotations

import os
from pathlib import Path

__version__ = "0.1.0"


def repo_root() -> Path:
    """Return the agent-forge repository root containing core/ and adapters/."""
    env_home = os.environ.get("AGENT_FORGE_HOME")
    if env_home:
        candidate = Path(env_home).expanduser().resolve()
        if (candidate / "core").is_dir():
            return candidate
    # src/agent_forge/__init__.py -> repo root is 2 parents up from src/agent_forge
    return Path(__file__).resolve().parents[2]
