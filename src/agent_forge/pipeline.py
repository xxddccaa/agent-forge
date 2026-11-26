"""Composable pipeline stage slots and multi-tier skill discovery (core / custom / project)."""

from __future__ import annotations

import tomllib
from pathlib import Path

from agent_forge import repo_root

STANDARD_SLOTS = (
    "before_grill",
    "after_grill",
    "after_architect",
    "after_build",
    "after_bugfix",
    "before_release",
    "after_release",
)


def _read_slots_file(path: Path) -> dict[str, list[str]]:
    if not path.is_file():
        return {}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    raw_slots = data.get("slots", {})
    if not isinstance(raw_slots, dict):
        return {}
    parsed: dict[str, list[str]] = {}
    for key, val in raw_slots.items():
        if isinstance(val, list):
            parsed[str(key)] = [str(item).strip() for item in val if str(item).strip()]
    return parsed


def load_pipeline_slots(project_root: Path | None = None) -> dict[str, list[str]]:
    """Merge global `core/pipeline.toml` with optional project `.agent-forge/pipeline.toml`."""
    merged: dict[str, list[str]] = {slot: [] for slot in STANDARD_SLOTS}
    global_slots = _read_slots_file(repo_root() / "core" / "pipeline.toml")
    merged.update(global_slots)

    if project_root is not None:
        project_slots = _read_slots_file(project_root / ".agent-forge" / "pipeline.toml")
        merged.update(project_slots)
    return merged


def _scan_skills_dir(base: Path) -> list[str]:
    if not base.is_dir():
        return []
    return sorted(
        entry.name
        for entry in base.iterdir()
        if entry.is_dir() and (entry / "SKILL.md").is_file()
    )


def discover_skills(project_root: Path | None = None) -> dict[str, list[str]]:
    """List skills discovered across core, global custom, and project-local directories."""
    root = repo_root()
    result = {
        "core": _scan_skills_dir(root / "core" / "skills"),
        "custom": _scan_skills_dir(root / "custom" / "skills"),
        "project": _scan_skills_dir(project_root / ".agent-forge" / "skills")
        if project_root is not None
        else [],
    }
    return result
