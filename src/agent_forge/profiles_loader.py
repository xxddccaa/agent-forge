"""Discovery and loading of built-in stack profiles and templates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from agent_forge import repo_root


@dataclass(frozen=True)
class ProfileInfo:
    name: str
    profile_toml_path: Path
    constitution_path: Path


def profiles_dir() -> Path:
    return repo_root() / "core" / "profiles"


def templates_dir() -> Path:
    return repo_root() / "core" / "templates"


def default_constitution_path() -> Path:
    return repo_root() / "core" / "constitution.default.md"


def list_profiles() -> list[str]:
    base = profiles_dir()
    if not base.is_dir():
        return []
    names = [
        entry.name
        for entry in sorted(base.iterdir())
        if entry.is_dir() and (entry / "profile.toml").is_file()
    ]
    return names


def get_profile(name: str) -> ProfileInfo:
    base = profiles_dir() / name
    profile_toml = base / "profile.toml"
    constitution = base / "constitution.md"
    if not profile_toml.is_file():
        available = ", ".join(list_profiles()) or "(none)"
        raise ValueError(f"Unknown profile {name!r}. Available profiles: {available}")
    return ProfileInfo(
        name=name,
        profile_toml_path=profile_toml,
        constitution_path=constitution,
    )
