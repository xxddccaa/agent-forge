"""Module entrypoint for `python3 -m agent_forge`."""

from __future__ import annotations

import sys

from agent_forge.cli import main

if __name__ == "__main__":
    sys.exit(main())
