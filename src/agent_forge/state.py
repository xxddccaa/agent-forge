"""Machine-readable (.agent-forge/state.json) and human-readable (.agent-forge/STATE.md) state management."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from agent_forge.models import VALID_PHASES, VALID_TRIAGE_LEVELS, ForgeConfig, ForgeState


def state_json_path(root: Path) -> Path:
    return root / ".agent-forge" / "state.json"


def state_md_path(root: Path) -> Path:
    return root / ".agent-forge" / "STATE.md"


def iso_now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def load_state(root: Path) -> ForgeState:
    path = state_json_path(root)
    if not path.is_file():
        return ForgeState()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return ForgeState()
    return ForgeState.from_dict(data if isinstance(data, dict) else {})


def render_state_markdown(state: ForgeState) -> str:
    locked_str = f"`true` (`{state.spec_locked_at}`)" if state.spec_locked else "`false`"
    active_str = f"`{state.active_change}`" if state.active_change else "`None`"
    notes_lines = (
        "\n".join(f"- {note}" for note in state.notes[-10:])
        if state.notes
        else "- (no notes yet)"
    )
    return (
        "# Forge Project State\n\n"
        f"- **Phase**: `{state.phase}`\n"
        f"- **Spec Locked**: {locked_str}\n"
        f"- **Active Change**: {active_str}\n"
        f"- **Triage Level**: `{state.triage_level}`\n\n"
        "## Notes\n"
        f"{notes_lines}\n\n"
        "## Phase Flow\n"
        "`INIT` → `GRILL` → `ARCHITECT` → `SPEC_LOCKED` → `SKELETON` → `ACTIVE`\n"
    )


def save_state(root: Path, state: ForgeState) -> None:
    forge_dir = root / ".agent-forge"
    forge_dir.mkdir(parents=True, exist_ok=True)
    state_json_path(root).write_text(
        json.dumps(state.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    state_md_path(root).write_text(render_state_markdown(state), encoding="utf-8")


def set_phase(
    root: Path,
    phase: str,
    triage_level: str | None = None,
    note: str | None = None,
) -> ForgeState:
    normalized_phase = phase.strip().upper()
    if normalized_phase not in VALID_PHASES:
        raise ValueError(f"Invalid phase {phase!r}; expected one of {VALID_PHASES}")

    state = load_state(root)
    state.phase = normalized_phase
    if triage_level is not None:
        normalized_triage = triage_level.strip().upper()
        if normalized_triage not in VALID_TRIAGE_LEVELS:
            raise ValueError(
                f"Invalid triage level {triage_level!r}; expected one of {VALID_TRIAGE_LEVELS}"
            )
        state.triage_level = normalized_triage
    if note:
        state.notes.append(f"[{iso_now()}] {note}")
    save_state(root, state)
    return state


def lock_spec(root: Path, force: bool = False) -> tuple[ForgeState, list[str]]:
    """Verify key architecture specs exist and lock them so src/ writes are permitted."""
    required_files = [
        root / ".agent-forge" / "constitution.md",
        root / ".agent-forge" / "specs" / "architecture.md",
    ]
    missing: list[str] = []
    for path in required_files:
        if not path.is_file() or len(path.read_text(encoding="utf-8").strip()) < 40:
            missing.append(str(path.relative_to(root)))

    if missing and not force:
        return load_state(root), missing

    state = load_state(root)
    state.spec_locked = True
    state.spec_locked_at = iso_now()
    if state.phase in ("INIT", "GRILL", "ARCHITECT"):
        state.phase = "SPEC_LOCKED"
    state.notes.append(
        f"[{state.spec_locked_at}] Specification locked" + (" (forced)" if force else ".")
    )
    save_state(root, state)
    return state, missing


def unlock_spec(root: Path, reason: str | None = None) -> ForgeState:
    state = load_state(root)
    state.spec_locked = False
    state.spec_locked_at = None
    if state.phase == "SPEC_LOCKED":
        state.phase = "ARCHITECT"
    msg = f"[{iso_now()}] Specification unlocked"
    if reason:
        msg += f": {reason}"
    state.notes.append(msg)
    save_state(root, state)
    return state


def build_session_context(config: ForgeConfig, state: ForgeState) -> str:
    """Compact system context injected at SessionStart for governed repos."""
    lines = [
        f"[agent-forge] Active governance for project '{config.project_name}' "
        f"(profile={config.profile}, mode={config.mode}).",
        f"Current state: phase={state.phase}, spec_locked={state.spec_locked}, "
        f"triage={state.triage_level}, active_change={state.active_change or 'None'}.",
        "Mandatory reads before coding: `.agent-forge/constitution.md` and `.agent-forge/STATE.md`.",
    ]
    if (
        config.mode in ("strict", "standard")
        and config.gates.lock_src_until_spec_approved
        and not state.spec_locked
        and state.triage_level != "L0"
    ):
        lines.append(
            "GATE ACTIVE: `src` writes are paused until `.agent-forge/specs/architecture.md` is approved "
            "and `aforge lock-spec` is run (use `aforge-grill` -> `aforge-architect`)."
        )
    if config.gates.banned_dependencies:
        lines.append(
            "Project-specific excluded dependencies: "
            + ", ".join(config.gates.banned_dependencies)
            + "."
        )
    if config.gates.stop_verify_commands:
        lines.append(
            "Required verification before completion: "
            + " ; ".join(config.gates.stop_verify_commands)
        )
    return "\n".join(lines)
