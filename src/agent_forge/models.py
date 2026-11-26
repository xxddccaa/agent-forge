"""Core immutable and structured data models for agent-forge."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

VALID_MODES = ("assist", "standard", "strict", "light", "off")
VALID_PHASES = ("INIT", "GRILL", "ARCHITECT", "SPEC_LOCKED", "SKELETON", "ACTIVE")
VALID_TRIAGE_LEVELS = ("L0", "L1", "L2")


@dataclass(frozen=True)
class GateConfig:
    """Deterministic guardrail thresholds loaded from .agent-forge/config.toml [gates]."""

    lock_src_until_spec_approved: bool = True
    require_tests_for_src_changes: bool = True
    check_spec_drift_on_stop: bool = True
    max_stop_continuations: int = 2
    verify_timeout_seconds: int = 120
    src_prefixes: tuple[str, ...] = ("src/",)
    test_prefixes: tuple[str, ...] = ("tests/",)
    allowed_roots: tuple[str, ...] = ()
    banned_dependencies: tuple[str, ...] = ()
    protected_paths: tuple[str, ...] = (
        ".agent-forge/config.toml",
        ".agent-forge/constitution.md",
    )
    stop_verify_commands: tuple[str, ...] = ()
    spec_watch_prefixes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ForgeConfig:
    """Resolved project-local configuration rooted at the repo containing .agent-forge/."""

    root: Path
    config_path: Path
    forge_version: int = 1
    project_name: str = ""
    profile: str = "generic"
    mode: str = "assist"
    gates: GateConfig = field(default_factory=GateConfig)

    @property
    def forge_dir(self) -> Path:
        return self.root / ".agent-forge"


@dataclass
class ForgeState:
    """Mutable project workflow state persisted to .agent-forge/state.json."""

    schema_version: int = 1
    phase: str = "INIT"
    spec_locked: bool = False
    spec_locked_at: str | None = None
    active_change: str | None = None
    triage_level: str = "L2"
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "phase": self.phase,
            "spec_locked": self.spec_locked,
            "spec_locked_at": self.spec_locked_at,
            "active_change": self.active_change,
            "triage_level": self.triage_level,
            "notes": list(self.notes),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ForgeState:
        phase = str(data.get("phase", "INIT")).upper()
        if phase not in VALID_PHASES:
            phase = "INIT"
        triage = str(data.get("triage_level", "L2")).upper()
        if triage not in VALID_TRIAGE_LEVELS:
            triage = "L2"
        raw_notes = data.get("notes", [])
        notes = [str(item) for item in raw_notes] if isinstance(raw_notes, list) else []
        return cls(
            schema_version=int(data.get("schema_version", 1)),
            phase=phase,
            spec_locked=bool(data.get("spec_locked", False)),
            spec_locked_at=data.get("spec_locked_at"),
            active_change=data.get("active_change"),
            triage_level=triage,
            notes=notes,
        )


@dataclass(frozen=True)
class FileWriteIntent:
    """Normalized file write or edit action from any coding agent."""

    path: str
    content: str = ""
    operation: str = "write"


@dataclass(frozen=True)
class ShellCommandIntent:
    """Normalized shell execution action from any coding agent."""

    command: str


@dataclass(frozen=True)
class GateViolation:
    """Single deterministic check finding."""

    rule: str
    message: str
    severity: str = "error"  # error | ask | warning
    suggestion: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "rule": self.rule,
            "severity": self.severity,
            "message": self.message,
            "suggestion": self.suggestion,
        }


@dataclass
class CheckResult:
    """Aggregated result of one or more guardrail checks."""

    ok: bool = True
    violations: list[GateViolation] = field(default_factory=list)
    warnings: list[GateViolation] = field(default_factory=list)
    command_outputs: list[dict[str, Any]] = field(default_factory=list)

    @property
    def requires_ask(self) -> bool:
        return any(v.severity == "ask" for v in self.violations) and not any(
            v.severity == "error" for v in self.violations
        )

    def add_violation(self, violation: GateViolation) -> None:
        if violation.severity == "warning":
            self.warnings.append(violation)
        else:
            self.violations.append(violation)
            self.ok = False

    def format_reason(self) -> str:
        lines: list[str] = []
        for v in self.violations:
            prefix = "[ASK]" if v.severity == "ask" else "[BLOCKED]"
            lines.append(f"{prefix} ({v.rule}) {v.message}")
            if v.suggestion:
                lines.append(f"  -> {v.suggestion}")
        for w in self.warnings:
            lines.append(f"[WARN] ({w.rule}) {w.message}")
            if w.suggestion:
                lines.append(f"  -> {w.suggestion}")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "requires_ask": self.requires_ask,
            "violations": [v.to_dict() for v in self.violations],
            "warnings": [w.to_dict() for w in self.warnings],
            "command_outputs": self.command_outputs,
        }
