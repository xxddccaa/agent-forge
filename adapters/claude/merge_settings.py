#!/usr/bin/env python3
"""Safely merge or remove agent-forge hooks in Claude Code's settings.json with backup."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

MARKER = "adapters/claude/run_hook.py"


def _build_entries(repo_root: Path) -> dict[str, list[dict[str, Any]]]:
    runner = str((repo_root / "adapters" / "claude" / "run_hook.py").resolve())
    return {
        "SessionStart": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": f'python3 "{runner}" SessionStart',
                    }
                ]
            }
        ],
        "PreToolUse": [
            {
                "matcher": "Write|Edit|MultiEdit|Bash",
                "hooks": [
                    {
                        "type": "command",
                        "command": f'python3 "{runner}" PreToolUse',
                    }
                ],
            }
        ],
        "Stop": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": f'python3 "{runner}" Stop',
                    }
                ]
            }
        ],
    }


def _is_forge_group(group: Any) -> bool:
    if not isinstance(group, dict):
        return False
    hooks = group.get("hooks")
    if not isinstance(hooks, list):
        return False
    return any(isinstance(h, dict) and MARKER in str(h.get("command", "")) for h in hooks)


def update_settings(
    settings_path: Path,
    repo_root: Path,
    uninstall: bool = False,
    dry_run: bool = False,
) -> str:
    if settings_path.is_file():
        data = json.loads(settings_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{settings_path} must contain a JSON object")
    else:
        data = {}

    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        hooks = {}

    # Strip existing agent-forge entries first so merge is strictly idempotent.
    for event in ("SessionStart", "PreToolUse", "PostToolUse", "Stop"):
        existing = hooks.get(event)
        if isinstance(existing, list):
            cleaned = [g for g in existing if not _is_forge_group(g)]
            if cleaned:
                hooks[event] = cleaned
            else:
                hooks.pop(event, None)

    if not uninstall:
        for event, groups in _build_entries(repo_root).items():
            current = hooks.get(event)
            if not isinstance(current, list):
                current = []
            current.extend(groups)
            hooks[event] = current

    if hooks:
        data["hooks"] = hooks
    else:
        data.pop("hooks", None)

    action = "uninstall" if uninstall else "install"
    if dry_run:
        return f"[dry-run] Would {action} agent-forge hooks in {settings_path}"

    settings_path.parent.mkdir(parents=True, exist_ok=True)
    if settings_path.is_file():
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = settings_path.with_name(f"{settings_path.name}.agent-forge-bak-{ts}")
        shutil.copy2(settings_path, backup)

    settings_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return f"Updated {settings_path} ({action})"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--settings", required=True)
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    msg = update_settings(
        Path(args.settings),
        Path(args.repo_root),
        uninstall=args.uninstall,
        dry_run=args.dry_run,
    )
    print(msg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
