"""Tests for composable pipeline.toml stage slots and multi-tier skill discovery."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent_forge.pipeline import discover_skills, load_pipeline_slots
from agent_forge.scaffold import init_project


class TestPipelineAndExtensions(unittest.TestCase):
    def test_global_slots_and_core_skills_discovery(self) -> None:
        slots = load_pipeline_slots(None)
        self.assertEqual(slots["after_bugfix"], ["aforge-review"])
        self.assertEqual(slots["before_release"], ["aforge-release"])

        skills = discover_skills(None)
        for expected in (
            "aforge-init",
            "aforge-grill",
            "aforge-architect",
            "aforge-build",
            "aforge-change",
            "aforge-review",
            "aforge-release",
        ):
            self.assertIn(expected, skills["core"])

    def test_project_pipeline_overrides_single_slot_while_inheriting_others(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "custom-flow-app"
            init_project(repo, profile="go-service")

            # Add a project-local skill and override only `after_bugfix`
            local_skill = repo / ".agent-forge" / "skills" / "my-cross-review"
            local_skill.mkdir(parents=True)
            (local_skill / "SKILL.md").write_text(
                "---\nname: my-cross-review\ndescription: Custom review step\n---\n# Review\n",
                encoding="utf-8",
            )
            (repo / ".agent-forge" / "pipeline.toml").write_text(
                '[slots]\nafter_bugfix = ["aforge-review", "my-cross-review"]\n',
                encoding="utf-8",
            )

            slots = load_pipeline_slots(repo)
            self.assertEqual(slots["after_bugfix"], ["aforge-review", "my-cross-review"])
            # Unspecified slots continue inheriting global defaults
            self.assertEqual(slots["before_release"], ["aforge-release"])

            skills = discover_skills(repo)
            self.assertEqual(skills["project"], ["my-cross-review"])


if __name__ == "__main__":
    unittest.main()
