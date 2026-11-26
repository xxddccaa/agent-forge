#!/usr/bin/env python3
"""Zero-dependency Antigravity hook trampoline resolving agent-forge repo root."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_forge.hooks.antigravity import main  # noqa: E402

if __name__ == "__main__":
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(main(event))
