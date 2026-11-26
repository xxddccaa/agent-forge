"""Subprocess contract tests for the Antigravity hook adapter (`adapters/antigravity/run_hook.py`)."""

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

ANTIGRAVITY_RUNNER = repo_root() / "adapters" / "antigravity" / "run_hook.py"


def _run_agy_hook(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(ANTIGRAVITY_RUNNER), event],
        input=json.dumps(payload),
        cwd=ANTIGRAVITY_RUNNER.parent,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


class TestAntigravityHooks(unittest.TestCase):
    def test_antigravity_opt_in_silence_on_unmanaged_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            res_start = _run_agy_hook("SessionStart", {"cwd": str(tmp_path)})
            res_pre = _run_agy_hook(
                "PreToolUse",
                {
                    "cwd": str(tmp_path),
                    "toolCall": {
                        "name": "write_file",
                        "args": {
                            "Path": str(tmp_path / "src" / "main.py"),
                            "Content": "import sqlite3",
                        },
                    },
                },
            )
            res_stop = _run_agy_hook(
                "Stop", {"cwd": str(tmp_path), "terminationReason": "NO_TOOL_CALL"}
            )
            self.assertEqual(res_start, {})
            self.assertEqual(res_pre, {"decision": "allow"})
            self.assertEqual(res_stop, {})

    def test_antigravity_session_start_and_pre_tool_use_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "agy-proj"
            init_project(repo, profile="python-backend-ai", project_name="agy-proj", mode="strict")

            start_out = _run_agy_hook("SessionStart", {"cwd": str(repo)})
            msg = start_out["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("agy-proj", msg)
            self.assertIn("GATE ACTIVE", msg)

            deny_out = _run_agy_hook(
                "PreToolUse",
                {
                    "cwd": str(repo),
                    "toolCall": {
                        "name": "write_file",
                        "args": {"Path": str(repo / "src" / "server.py"), "Content": "app = None"},
                    },
                },
            )
            self.assertEqual(deny_out["decision"], "deny")
            self.assertIn("spec_not_locked", deny_out["reason"])

            ask_out = _run_agy_hook(
                "PreToolUse",
                {
                    "cwd": str(repo),
                    "toolCall": {
                        "name": "edit_file",
                        "args": {
                            "Path": str(repo / ".agent-forge" / "config.toml"),
                            "Replacement": 'mode = "off"',
                        },
                    },
                },
            )
            self.assertEqual(ask_out["decision"], "ask")

            # Project explicitly configures an excluded dependency in its own config.toml
            cfg_path = repo / ".agent-forge" / "config.toml"
            cfg_path.write_text(
                cfg_path.read_text(encoding="utf-8").replace(
                    "banned_dependencies = []",
                    'banned_dependencies = ["aiosqlite"]',
                ),
                encoding="utf-8",
            )

            cmd_deny = _run_agy_hook(
                "PreToolUse",
                {
                    "cwd": str(repo),
                    "toolCall": {
                        "name": "run_command",
                        "args": {"CommandLine": "pip install aiosqlite"},
                    },
                },
            )
            self.assertEqual(cmd_deny["decision"], "deny")
            self.assertIn("aiosqlite", cmd_deny["reason"])

            self.assertEqual(_run_agy_hook("PostToolUse", {"cwd": str(repo)}), {})

    def test_antigravity_stop_hook_and_loop_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "agy-stop"
            init_project(repo, profile="generic", mode="strict")
            lock_spec(repo, force=True)

            cfg_path = repo / ".agent-forge" / "config.toml"
            cfg_path.write_text(
                cfg_path.read_text(encoding="utf-8").replace(
                    "stop_verify_commands = []",
                    'stop_verify_commands = ["python3 -c \'import sys; sys.exit(1)\'"]',
                ),
                encoding="utf-8",
            )

            stop_block = _run_agy_hook(
                "Stop",
                {
                    "cwd": str(repo),
                    "terminationReason": "NO_TOOL_CALL",
                    "continuationActive": False,
                    "executionNum": 0,
                },
            )
            self.assertEqual(stop_block["decision"], "continue")
            self.assertIn("verify_command_failed", stop_block["reason"])

            stop_cancel = _run_agy_hook(
                "Stop",
                {
                    "cwd": str(repo),
                    "terminationReason": "USER_CANCELED",
                    "continuationActive": False,
                    "executionNum": 0,
                },
            )
            self.assertEqual(stop_cancel, {})

            stop_capped = _run_agy_hook(
                "Stop",
                {
                    "cwd": str(repo),
                    "terminationReason": "NO_TOOL_CALL",
                    "continuationActive": True,
                    "executionNum": 2,
                },
            )
            self.assertEqual(stop_capped, {})


if __name__ == "__main__":
    unittest.main()
