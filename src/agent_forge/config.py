"""Opt-in project discovery and TOML config parsing (stdlib tomllib)."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from agent_forge.models import VALID_MODES, ForgeConfig, GateConfig

CONFIG_REL_PATH = Path(".agent-forge") / "config.toml"


class ConfigError(ValueError):
    """Raised when an existing .agent-forge/config.toml is malformed."""


def find_project_root(start_dir: Path | str | None = None) -> Path | None:
    """Locate the governing project root containing .agent-forge/config.toml.

    Walks upward from `start_dir`. Stops at a `.git` boundary if that repository
    does NOT contain `.agent-forge/config.toml`, ensuring unmanaged repositories never
    accidentally inherit a parent directory's `.agent-forge/` governance.
    """
    current = Path(start_dir).expanduser().resolve() if start_dir else Path.cwd().resolve()
    if current.is_file():
        current = current.parent

    while True:
        if (current / CONFIG_REL_PATH).is_file():
            return current
        # Stop at repository boundary to enforce strict project isolation.
        if (current / ".git").exists():
            return None
        parent = current.parent
        if parent == current:
            return None
        current = parent


def _to_str_tuple(raw: Any, default: tuple[str, ...] = ()) -> tuple[str, ...]:
    if raw is None:
        return default
    if not isinstance(raw, list):
        raise ConfigError(f"Expected list of strings in config.toml, got {type(raw).__name__}")
    return tuple(str(item).strip() for item in raw if str(item).strip())


def load_config(start_dir: Path | str | None = None) -> ForgeConfig | None:
    """Load `.agent-forge/config.toml` for the project containing `start_dir`.

    Returns `None` when the workspace is NOT opted into agent-forge.
    """
    root = find_project_root(start_dir)
    if root is None:
        return None
    config_path = root / CONFIG_REL_PATH
    try:
        raw_text = config_path.read_text(encoding="utf-8")
        data = tomllib.loads(raw_text)
    except Exception as exc:
        raise ConfigError(f"Failed to parse {config_path}: {exc}") from exc

    mode = str(data.get("mode", "assist")).strip().lower()
    if mode not in VALID_MODES:
        raise ConfigError(f"Invalid mode {mode!r} in {config_path}; expected one of {VALID_MODES}")

    gates_raw = data.get("gates", {})
    if not isinstance(gates_raw, dict):
        raise ConfigError(f"[gates] must be a table in {config_path}")

    default_gates = GateConfig()
    gates = GateConfig(
        lock_src_until_spec_approved=bool(
            gates_raw.get(
                "lock_src_until_spec_approved",
                default_gates.lock_src_until_spec_approved,
            )
        ),
        require_tests_for_src_changes=bool(
            gates_raw.get(
                "require_tests_for_src_changes",
                default_gates.require_tests_for_src_changes,
            )
        ),
        check_spec_drift_on_stop=bool(
            gates_raw.get("check_spec_drift_on_stop", default_gates.check_spec_drift_on_stop)
        ),
        max_stop_continuations=max(
            0, int(gates_raw.get("max_stop_continuations", default_gates.max_stop_continuations))
        ),
        verify_timeout_seconds=max(
            5, int(gates_raw.get("verify_timeout_seconds", default_gates.verify_timeout_seconds))
        ),
        src_prefixes=_to_str_tuple(gates_raw.get("src_prefixes"), default_gates.src_prefixes),
        test_prefixes=_to_str_tuple(gates_raw.get("test_prefixes"), default_gates.test_prefixes),
        allowed_roots=_to_str_tuple(gates_raw.get("allowed_roots"), default_gates.allowed_roots),
        banned_dependencies=_to_str_tuple(
            gates_raw.get("banned_dependencies"), default_gates.banned_dependencies
        ),
        protected_paths=_to_str_tuple(
            gates_raw.get("protected_paths"), default_gates.protected_paths
        ),
        stop_verify_commands=_to_str_tuple(
            gates_raw.get("stop_verify_commands"), default_gates.stop_verify_commands
        ),
        spec_watch_prefixes=_to_str_tuple(
            gates_raw.get("spec_watch_prefixes"), default_gates.spec_watch_prefixes
        ),
    )

    return ForgeConfig(
        root=root,
        config_path=config_path,
        forge_version=int(data.get("forge_version", 1)),
        project_name=str(data.get("project_name", root.name)),
        profile=str(data.get("profile", "generic")),
        mode=mode,
        gates=gates,
    )
