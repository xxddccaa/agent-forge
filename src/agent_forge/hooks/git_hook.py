"""Git pre-commit verification runner (universal guardrail fallback for Codex CLI & manual commits)."""

from __future__ import annotations

from pathlib import Path

from agent_forge.config import load_config
from agent_forge.guards import check_file_write, check_stop_gate, git_changed_files
from agent_forge.models import CheckResult, FileWriteIntent
from agent_forge.state import load_state


def run_pre_commit(start_dir: Path | str | None = None, run_commands: bool = True) -> CheckResult:
    """Validate staged files + configured verification commands."""
    config = load_config(start_dir)
    if config is None or config.mode == "off":
        return CheckResult(ok=True)

    state = load_state(config.root)
    combined = CheckResult(ok=True)

    staged = git_changed_files(config.root, staged_only=True)
    for rel_path in staged:
        abs_path = config.root / rel_path
        if not abs_path.is_file():
            continue
        try:
            content = abs_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            content = ""
        res = check_file_write(
            config,
            state,
            FileWriteIntent(path=str(abs_path), content=content, operation="write"),
        )
        for v in res.violations:
            # Protected path edits explicitly staged by a human are allowed on commit.
            if v.rule == "protected_path":
                continue
            combined.add_violation(v)
        for w in res.warnings:
            combined.add_violation(w)

    stop_res = check_stop_gate(config, state, run_commands=run_commands)
    combined.command_outputs.extend(stop_res.command_outputs)
    for v in stop_res.violations:
        combined.add_violation(v)
    for w in stop_res.warnings:
        combined.add_violation(w)

    return combined
