"""Tests for deterministic write, shell, stop, and drift guardrails."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from agent_forge.config import load_config
from agent_forge.guards import (
    check_drift,
    check_file_write,
    check_shell_command,
    check_stop_gate,
)
from agent_forge.models import FileWriteIntent, ShellCommandIntent
from agent_forge.scaffold import init_project
from agent_forge.state import load_state, lock_spec, set_phase


def _git_init(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Tester"], cwd=repo, check=True)


def _set_project_banned_deps(repo: Path, deps: list[str]) -> None:
    cfg_path = repo / ".agent-forge" / "config.toml"
    deps_toml = ", ".join(f'"{d}"' for d in deps)
    cfg_path.write_text(
        cfg_path.read_text(encoding="utf-8").replace(
            "banned_dependencies = []",
            f"banned_dependencies = [{deps_toml}]",
        ),
        encoding="utf-8",
    )


class TestGuards(unittest.TestCase):
    def test_assist_mode_is_non_blocking_for_normal_coding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "assist-app"
            init_project(repo, profile="python-backend-ai", mode="assist")
            cfg = load_config(repo)
            state = load_state(repo)

            # Assist mode never blocks normal src/ writes even before lock-spec.
            res = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / "src" / "local_db.py"), content="import sqlite3\n"),
            )
            self.assertTrue(res.ok)

            # If a project explicitly configures excluded deps in assist mode, it asks rather than hard-denying.
            _set_project_banned_deps(repo, ["sqlite3"])
            cfg = load_config(repo)
            ask_res = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / "src" / "local_db.py"), content="import sqlite3\n"),
            )
            self.assertFalse(ask_res.ok)
            self.assertTrue(ask_res.requires_ask)

    def test_spec_lock_blocks_src_only_in_strict_or_standard_until_locked_or_l0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "svc"
            init_project(repo, profile="python-backend-ai", mode="strict")
            cfg = load_config(repo)
            state = load_state(repo)

            res = check_file_write(
                cfg, state, FileWriteIntent(path=str(repo / "src" / "api.py"), content="x = 1\n")
            )
            self.assertFalse(res.ok)
            self.assertTrue(any(v.rule == "spec_not_locked" for v in res.violations))

            spec_res = check_file_write(
                cfg,
                state,
                FileWriteIntent(
                    path=str(repo / ".agent-forge" / "specs" / "domains" / "auth.md"), content="# Auth\n"
                ),
            )
            self.assertTrue(spec_res.ok)

            l0_state = set_phase(repo, "ACTIVE", triage_level="L0")
            l0_res = check_file_write(
                cfg, l0_state, FileWriteIntent(path=str(repo / "src" / "api.py"), content="x = 1\n")
            )
            self.assertTrue(l0_res.ok)

            set_phase(repo, "ARCHITECT", triage_level="L2")
            locked_state, _ = lock_spec(repo, force=True)
            locked_res = check_file_write(
                cfg,
                locked_state,
                FileWriteIntent(path=str(repo / "src" / "api.py"), content="x = 1\n"),
            )
            self.assertTrue(locked_res.ok)

    def test_protected_path_requires_user_ask_in_strict_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "svc"
            init_project(repo, profile="python-backend-ai", mode="strict")
            cfg = load_config(repo)
            state = load_state(repo)

            res = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / ".agent-forge" / "config.toml"), content='mode = "off"\n'),
            )
            self.assertFalse(res.ok)
            self.assertTrue(res.requires_ask)
            self.assertEqual(res.violations[0].rule, "protected_path")

    def test_disallowed_root_path_blocked_in_strict_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "svc"
            init_project(repo, profile="python-backend-ai", mode="strict")
            cfg = load_config(repo)
            state, _ = lock_spec(repo, force=True)

            res = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / "random_dump.py"), content="print('messy')\n"),
            )
            self.assertFalse(res.ok)
            self.assertTrue(any(v.rule == "disallowed_root_path" for v in res.violations))

    def test_per_project_excluded_dependencies_work_when_explicitly_configured(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "pg-service"
            init_project(repo, profile="python-backend-ai", mode="strict")
            # Simulate a specific multi-user server project opting into excluding sqlite after its ADR.
            _set_project_banned_deps(repo, ["sqlite3", "aiosqlite"])
            cfg = load_config(repo)
            state, _ = lock_spec(repo, force=True)

            r1 = check_file_write(
                cfg,
                state,
                FileWriteIntent(
                    path=str(repo / "pyproject.toml"), content='dependencies = ["aiosqlite>=0.20"]\n'
                ),
            )
            self.assertFalse(r1.ok)
            self.assertTrue(any(v.rule == "banned_dependency" for v in r1.violations))

            r2 = check_file_write(
                cfg,
                state,
                FileWriteIntent(
                    path=str(repo / "src" / "db.py"),
                    content="import sqlite3\nconn = sqlite3.connect(':memory:')\n",
                ),
            )
            self.assertFalse(r2.ok)
            self.assertTrue(any(v.rule == "banned_dependency" for v in r2.violations))

            # Allowed in tests/ and docs/
            r3 = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / "tests" / "test_db.py"), content="import sqlite3\n"),
            )
            r4 = check_file_write(
                cfg,
                state,
                FileWriteIntent(path=str(repo / "docs" / "notes.md"), content="Do not use sqlite3.\n"),
            )
            self.assertTrue(r3.ok)
            self.assertTrue(r4.ok)

            cmd_bad = check_shell_command(cfg, state, ShellCommandIntent(command="uv add aiosqlite"))
            cmd_ok = check_shell_command(
                cfg, state, ShellCommandIntent(command="uv add psycopg[binary]")
            )
            self.assertFalse(cmd_bad.ok)
            self.assertTrue(any(v.rule == "banned_dependency_install" for v in cmd_bad.violations))
            self.assertTrue(cmd_ok.ok)

    def test_destructive_shell_commands_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "safe"
            init_project(repo, profile="generic", mode="assist")
            cfg = load_config(repo)
            state = load_state(repo)

            for dangerous in (
                "rm -rf /",
                "git push --force origin main",
                "git commit -m 'skip' --no-verify",
                "psql -c 'DROP DATABASE prod;'",
            ):
                res = check_shell_command(cfg, state, ShellCommandIntent(command=dangerous))
                self.assertFalse(res.ok, f"Expected block for: {dangerous}")

    def test_stop_gate_runs_verify_commands_and_enforces_tests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "verify-app"
            _git_init(repo)
            init_project(repo, profile="generic", mode="strict")
            lock_spec(repo, force=True)

            cfg_path = repo / ".agent-forge" / "config.toml"
            text = cfg_path.read_text(encoding="utf-8").replace(
                "stop_verify_commands = []",
                'stop_verify_commands = ["python3 -c \'import sys; sys.exit(1)\'"]',
            )
            cfg_path.write_text(text, encoding="utf-8")

            cfg = load_config(repo)
            state = load_state(repo)
            fail_res = check_stop_gate(cfg, state, run_commands=True)
            self.assertFalse(fail_res.ok)
            self.assertTrue(any(v.rule == "verify_command_failed" for v in fail_res.violations))

            cfg_path.write_text(text.replace("sys.exit(1)", "sys.exit(0)"), encoding="utf-8")
            (repo / "src").mkdir()
            (repo / "src" / "app.py").write_text("def add(a, b): return a + b\n", encoding="utf-8")

            cfg = load_config(repo)
            missing_tests_res = check_stop_gate(cfg, state, run_commands=True)
            self.assertFalse(missing_tests_res.ok)
            self.assertTrue(
                any(v.rule == "missing_tests" for v in missing_tests_res.violations)
            )

            (repo / "tests").mkdir()
            (repo / "tests" / "test_app.py").write_text(
                "def test_add(): assert True\n", encoding="utf-8"
            )
            ok_res = check_stop_gate(cfg, state, run_commands=True)
            self.assertTrue(ok_res.ok)

    def test_drift_check_detects_unexpected_top_level_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "drift-app"
            init_project(repo, profile="generic", mode="strict")
            (repo / "scratch_mess").mkdir()
            cfg = load_config(repo)
            self.assertIsNotNone(cfg)
            assert cfg is not None

            drift = check_drift(cfg)
            self.assertTrue(drift.ok)
            self.assertTrue(any(w.rule == "unexpected_top_level_entry" for w in drift.warnings))


if __name__ == "__main__":
    unittest.main()
