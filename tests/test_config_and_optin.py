"""Tests for opt-in project discovery, isolation boundaries, and TOML config parsing."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent_forge.config import ConfigError, find_project_root, load_config
from agent_forge.guards import check_file_write, check_shell_command
from agent_forge.models import FileWriteIntent, ShellCommandIntent
from agent_forge.scaffold import init_project


class TestConfigAndOptIn(unittest.TestCase):
    def test_unmanaged_directory_returns_none(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.assertIsNone(find_project_root(tmp_path))
            self.assertIsNone(load_config(tmp_path))

    def test_nested_unmanaged_git_repo_does_not_inherit_parent_forge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            parent = tmp_path / "workspace"
            init_project(parent, profile="python-backend-ai", project_name="parent-proj")

            child_repo = parent / "unrelated-child-repo"
            (child_repo / ".git").mkdir(parents=True)
            nested_src = child_repo / "src"
            nested_src.mkdir()

            self.assertEqual(find_project_root(parent), parent.resolve())
            self.assertIsNone(find_project_root(child_repo))
            self.assertIsNone(find_project_root(nested_src))

    def test_default_profiles_have_zero_dogmatic_banned_dependencies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for profile in ("generic", "python-backend-ai", "ts-fullstack", "go-service"):
                with self.subTest(profile=profile):
                    repo = Path(tmp) / f"app-{profile}"
                    (repo / ".git").mkdir(parents=True)
                    init_project(repo, profile=profile, project_name=f"app-{profile}")

                    cfg = load_config(repo)
                    self.assertIsNotNone(cfg)
                    assert cfg is not None
                    self.assertEqual(cfg.mode, "assist")
                    self.assertEqual(cfg.gates.banned_dependencies, ())

                    # SQLite is freely allowed by default whenever the scenario fits!
                    res = check_file_write(
                        cfg,
                        None,
                        FileWriteIntent(
                            path=str(repo / "src" / "store.py"), content="import sqlite3\n"
                        ),
                    )
                    self.assertTrue(res.ok)

    def test_subdirectory_inside_governed_repo_discovers_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "my-app"
            (repo / ".git").mkdir(parents=True)
            init_project(repo, profile="ts-fullstack", project_name="my-app")
            deep = repo / "src" / "app" / "api"
            deep.mkdir(parents=True)

            cfg = load_config(deep)
            self.assertIsNotNone(cfg)
            assert cfg is not None
            self.assertEqual(cfg.root, repo.resolve())
            self.assertEqual(cfg.project_name, "my-app")
            self.assertEqual(cfg.profile, "ts-fullstack")

    def test_mode_off_short_circuits_all_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "off-app"
            init_project(repo, profile="python-backend-ai", mode="off")
            cfg = load_config(repo)
            self.assertIsNotNone(cfg)
            assert cfg is not None
            self.assertEqual(cfg.mode, "off")

            write_res = check_file_write(
                cfg,
                None,
                FileWriteIntent(path=str(repo / "src" / "main.py"), content="import sqlite3\n"),
            )
            cmd_res = check_shell_command(cfg, None, ShellCommandIntent(command="rm -rf /"))
            self.assertTrue(write_res.ok)
            self.assertTrue(cmd_res.ok)

    def test_invalid_mode_raises_config_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            forge_dir = tmp_path / ".agent-forge"
            forge_dir.mkdir()
            (forge_dir / "config.toml").write_text('mode = "ultra-chaos"\n', encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_config(tmp_path)


if __name__ == "__main__":
    unittest.main()
