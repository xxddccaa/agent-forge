"""Tests for initialization across all profiles, state machine transitions, and 1->N change lifecycle."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent_forge.config import load_config
from agent_forge.profiles_loader import list_profiles
from agent_forge.scaffold import archive_change, create_change, init_project, list_changes
from agent_forge.state import load_state, lock_spec, set_phase, unlock_spec


class TestStateAndLifecycle(unittest.TestCase):
    def test_init_all_profiles_produce_valid_configs(self) -> None:
        available = list_profiles()
        for profile in ("generic", "python-backend-ai", "ts-fullstack", "go-service"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as tmp:
                self.assertIn(profile, available)
                repo = Path(tmp) / f"proj-{profile}"
                init_project(repo, profile=profile, project_name=f"demo-{profile}", mode="strict")

                cfg = load_config(repo)
                self.assertIsNotNone(cfg)
                assert cfg is not None
                self.assertEqual(cfg.profile, profile)
                self.assertEqual(cfg.project_name, f"demo-{profile}")
                self.assertTrue((repo / "AGENTS.md").is_file())
                self.assertEqual((repo / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@AGENTS.md")
                self.assertTrue((repo / ".agent-forge" / "STATE.md").is_file())
                self.assertTrue((repo / ".agent-forge" / "constitution.md").is_file())

    def test_lock_and_unlock_spec_state_transitions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "spec-flow"
            init_project(repo, profile="generic")

            (repo / ".agent-forge" / "specs" / "architecture.md").write_text("# stub", encoding="utf-8")
            state, missing = lock_spec(repo)
            self.assertFalse(state.spec_locked)
            self.assertIn(".agent-forge/specs/architecture.md", missing)

            (repo / ".agent-forge" / "specs" / "architecture.md").write_text(
                "# Real Architecture\n\nComplete service boundaries, PostgreSQL data layer, and slices.\n",
                encoding="utf-8",
            )
            state, missing = lock_spec(repo)
            self.assertTrue(state.spec_locked)
            self.assertEqual(missing, [])
            self.assertEqual(state.phase, "SPEC_LOCKED")
            self.assertIn("SPEC_LOCKED", (repo / ".agent-forge" / "STATE.md").read_text(encoding="utf-8"))

            unlocked = unlock_spec(repo, reason="Revising tenancy model")
            self.assertFalse(unlocked.spec_locked)
            self.assertEqual(unlocked.phase, "ARCHITECT")

    def test_change_create_list_and_archive_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "evolving-app"
            init_project(repo, profile="python-backend-ai")
            set_phase(repo, "ACTIVE", triage_level="L1", note="v1 launched")

            with self.assertRaises(ValueError):
                create_change(repo, "INVALID SLUG!", level="L1")

            change_dir = create_change(
                repo, "add-webhooks", level="L1", summary="Support Stripe webhooks"
            )
            self.assertTrue((change_dir / "proposal.md").is_file())
            self.assertTrue((change_dir / "design.md").is_file())
            self.assertTrue((change_dir / "tasks.md").is_file())

            state = load_state(repo)
            self.assertEqual(state.active_change, change_dir.name)
            self.assertEqual(state.triage_level, "L1")
            self.assertEqual(list_changes(repo)["active"], [change_dir.name])

            archived_dir = archive_change(repo)
            self.assertTrue(archived_dir.is_dir())
            self.assertFalse(change_dir.exists())
            self.assertEqual(list_changes(repo)["active"], [])
            self.assertEqual(list_changes(repo)["archive"], [change_dir.name])
            self.assertIsNone(load_state(repo).active_change)


if __name__ == "__main__":
    unittest.main()
