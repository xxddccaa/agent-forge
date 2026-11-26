"""End-to-end tests for `scripts/aforge` CLI and Skill-First `scripts/install.sh`."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from agent_forge import repo_root

FORGE_BIN = repo_root() / "scripts" / "aforge"
INSTALL_SH = repo_root() / "scripts" / "install.sh"

EXPECTED_SKILLS = (
    "aforge-init",
    "aforge-grill",
    "aforge-architect",
    "aforge-build",
    "aforge-change",
    "aforge-review",
    "aforge-release",
)


def _run_forge(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(FORGE_BIN), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


class TestCliAndInstallE2E(unittest.TestCase):
    def test_cli_full_0_to_1_and_1_to_n_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo-service"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)

            # Default mode is gentle `assist`
            r = _run_forge(
                ["init", "--profile", "go-service", "--with-git-hook"],
                cwd=repo,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((repo / ".git" / "hooks" / "pre-commit").is_file())

            st = _run_forge(["status", "--json"], cwd=repo)
            self.assertEqual(st.returncode, 0)
            payload = json.loads(st.stdout)
            self.assertTrue(payload["managed"])
            self.assertEqual(payload["profile"], "go-service")
            self.assertEqual(payload["mode"], "assist")

            self.assertEqual(
                _run_forge(["phase", "ARCHITECT", "--note", "Grill finished"], cwd=repo).returncode,
                0,
            )
            self.assertEqual(_run_forge(["lock-spec"], cwd=repo).returncode, 0)

            self.assertEqual(
                _run_forge(
                    [
                        "change",
                        "new",
                        "add-healthcheck",
                        "--level",
                        "L1",
                        "--summary",
                        "Add /healthz",
                    ],
                    cwd=repo,
                ).returncode,
                0,
            )
            listed = json.loads(_run_forge(["change", "list", "--json"], cwd=repo).stdout)
            self.assertEqual(len(listed["active"]), 1)

            self.assertEqual(_run_forge(["change", "archive"], cwd=repo).returncode, 0)
            listed_after = json.loads(_run_forge(["change", "list", "--json"], cwd=repo).stdout)
            self.assertEqual(listed_after["active"], [])
            self.assertEqual(len(listed_after["archive"]), 1)

            self.assertEqual(_run_forge(["doctor"], cwd=repo).returncode, 0)
            slots_out = _run_forge(["slots", "--json"], cwd=repo)
            self.assertEqual(slots_out.returncode, 0)
            slots_data = json.loads(slots_out.stdout)
            self.assertIn("aforge-release", slots_data["skills"]["core"])
            self.assertEqual(slots_data["slots"]["before_release"], ["aforge-release"])
            self.assertEqual(
                _run_forge(["check", "pre-commit", "--no-commands"], cwd=repo).returncode, 0
            )

    def test_install_script_skill_first_default_and_opt_in_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "fake-home"
            claude_dir = fake_home / ".claude"
            claude_dir.mkdir(parents=True)

            existing_settings = {
                "permissions": {"allow": ["Bash(git status)"]},
                "hooks": {
                    "PreToolUse": [
                        {
                            "matcher": "Bash",
                            "hooks": [
                                {"type": "command", "command": "/usr/local/bin/my-custom-hook.sh"}
                            ],
                        }
                    ]
                },
            }
            settings_path = claude_dir / "settings.json"
            settings_path.write_text(json.dumps(existing_settings, indent=2), encoding="utf-8")

            # 1. --dry-run must not modify anything
            dry = subprocess.run(
                [str(INSTALL_SH), "--home", str(fake_home), "--dry-run"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("[dry-run]", dry.stdout)
            self.assertFalse((fake_home / ".gemini" / "config" / "skills").exists())

            # 2. Default install is SKILL-FIRST (zero hooks modified!)
            subprocess.run(
                [str(INSTALL_SH), "--home", str(fake_home)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertTrue((fake_home / ".local" / "bin" / "aforge").is_symlink())
            self.assertFalse((fake_home / ".gemini" / "config" / "plugins" / "agent-forge").exists())
            for skill in EXPECTED_SKILLS:
                self.assertTrue(
                    (fake_home / ".gemini" / "config" / "skills" / skill / "SKILL.md").is_file()
                )
                self.assertTrue((fake_home / ".claude" / "skills" / skill / "SKILL.md").is_file())
                self.assertTrue((fake_home / ".agents" / "skills" / skill / "SKILL.md").is_file())
                self.assertTrue((fake_home / ".codex" / "skills" / skill / "SKILL.md").is_file())

            # Claude settings.json must be UNTOUCHED without --with-hooks!
            untouched = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(untouched["hooks"]["PreToolUse"]), 1)

            # 3. Opt-in `--with-hooks` mounts Antigravity plugin (clearing duplicate standalone skill links)
            #    and merges Claude hooks with backup + idempotency.
            subprocess.run(
                [str(INSTALL_SH), "--home", str(fake_home), "--with-hooks"],
                capture_output=True,
                text=True,
                check=True,
            )
            agy_plugin = fake_home / ".gemini" / "config" / "plugins" / "agent-forge"
            self.assertTrue(agy_plugin.is_symlink())
            self.assertTrue((agy_plugin / "hooks.json").is_file())
            self.assertTrue((agy_plugin / "skills" / "aforge-build" / "SKILL.md").is_file())
            self.assertFalse((fake_home / ".gemini" / "config" / "skills" / "aforge-grill").exists())

            backups = list(claude_dir.glob("settings.json.agent-forge-bak-*"))
            self.assertEqual(len(backups), 1)
            merged = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(merged["hooks"]["PreToolUse"]), 2)

            # Re-running with --with-hooks is strictly idempotent
            subprocess.run(
                [str(INSTALL_SH), "--home", str(fake_home), "--with-hooks"],
                capture_output=True,
                text=True,
                check=True,
            )
            merged_twice = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(merged_twice["hooks"]["PreToolUse"]), 2)

            # 4. Uninstall cleanly removes everything belonging to agent-forge while keeping user hooks
            subprocess.run(
                [str(INSTALL_SH), "--home", str(fake_home), "--uninstall"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertFalse((fake_home / ".local" / "bin" / "aforge").exists())
            self.assertFalse(agy_plugin.exists())
            for skill in EXPECTED_SKILLS:
                self.assertFalse((fake_home / ".claude" / "skills" / skill).exists())
                self.assertFalse((fake_home / ".agents" / "skills" / skill).exists())
                self.assertFalse((fake_home / ".codex" / "skills" / skill).exists())

            after_uninstall = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(after_uninstall["hooks"]["PreToolUse"]), 1)
            self.assertIn("my-custom-hook.sh", json.dumps(after_uninstall["hooks"]["PreToolUse"]))
            self.assertNotIn("Stop", after_uninstall["hooks"])


if __name__ == "__main__":
    unittest.main()
