"""Subprocess contract tests for the Claude Code hook adapter (`adapters/claude/run_hook.py`)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from agent_forge import repo_root
from agent_forge.scaffold import init_project
from agent_forge.state import lock_spec

CLAUDE_RUNNER = repo_root() / "adapters" / "claude" / "run_hook.py"


def _run_claude_hook(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(CLAUDE_RUNNER), event],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


class TestClaudeHooks(unittest.TestCase):
    def test_claude_opt_in_silence_on_unmanaged_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.assertEqual(_run_claude_hook("SessionStart", {"cwd": str(tmp_path)}), {})
            self.assertEqual(
                _run_claude_hook(
                    "PreToolUse",
                    {
                        "cwd": str(tmp_path),
                        "tool_name": "Write",
                        "tool_input": {
                            "file_path": str(tmp_path / "src" / "x.py"),
                            "content": "import sqlite3",
                        },
                    },
                ),
                {},
            )
            self.assertEqual(
                _run_claude_hook("Stop", {"cwd": str(tmp_path), "stop_hook_active": False}),
                {},
            )

    def test_claude_session_start_pre_tool_use_and_stop_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "claude-proj"
            init_project(repo, profile="ts-fullstack", project_name="claude-proj", mode="strict")

            start = _run_claude_hook("SessionStart", {"cwd": str(repo)})
            self.assertIn("claude-proj", start["hookSpecificOutput"]["additionalContext"])

            deny = _run_claude_hook(
                "PreToolUse",
                {
                    "cwd": str(repo),
                    "tool_name": "Write",
                    "tool_input": {
                        "file_path": str(repo / "src" / "index.ts"),
                        "content": "export const a = 1;",
                    },
                },
            )
            self.assertEqual(deny["hookSpecificOutput"]["permissionDecision"], "deny")

            lock_spec(repo, force=True)
            cfg_path = repo / ".agent-forge" / "config.toml"
            cfg_path.write_text(
                cfg_path.read_text(encoding="utf-8").replace(
                    "banned_dependencies = []",
                    'banned_dependencies = ["better-sqlite3"]',
                ),
                encoding="utf-8",
            )
            bash_deny = _run_claude_hook(
                "PreToolUse",
                {
                    "cwd": str(repo),
                    "tool_name": "Bash",
                    "tool_input": {"command": "npm install better-sqlite3"},
                },
            )
            self.assertEqual(bash_deny["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn(
                "better-sqlite3", bash_deny["hookSpecificOutput"]["permissionDecisionReason"]
            )

            cfg_path.write_text(
                cfg_path.read_text(encoding="utf-8").replace(
                    "stop_verify_commands = []",
                    'stop_verify_commands = ["python3 -c \'import sys; sys.exit(1)\'"]',
                ),
                encoding="utf-8",
            )
            stop_block = _run_claude_hook("Stop", {"cwd": str(repo), "stop_hook_active": False})
            self.assertEqual(stop_block["decision"], "block")

            stop_guard = _run_claude_hook("Stop", {"cwd": str(repo), "stop_hook_active": True})
            self.assertEqual(stop_guard, {})


if __name__ == "__main__":
    unittest.main()
