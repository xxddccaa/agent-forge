"""Deterministic guardrail checks shared by CLI, Antigravity, Claude Code, and Git hooks."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import Any

from agent_forge.models import (
    CheckResult,
    FileWriteIntent,
    ForgeConfig,
    ForgeState,
    GateViolation,
    ShellCommandIntent,
)

MANIFEST_FILENAMES = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "package.json",
    "go.mod",
    "cargo.toml",
    "dockerfile",
}

INSTALL_CMD_RE = re.compile(
    r"(?:^|[;&|]\s*)(?:uv\s+pip\s+install|uv\s+add|pip3?\s+install|"
    r"npm\s+(?:install|i)|pnpm\s+add|yarn\s+add|go\s+get|cargo\s+add|brew\s+install)\b([^;&|\n]*)",
    re.IGNORECASE,
)

DESTRUCTIVE_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "destructive_rm",
        re.compile(r"\brm\s+-(?:[a-zA-Z]*r[a-zA-Z]*f|[a-zA-Z]*f[a-zA-Z]*r)\s+(?:/|~|\$HOME)(?:\s|$)"),
        "Refusing recursive force-delete targeting root or home directory.",
    ),
    (
        "force_push_protected_branch",
        re.compile(r"\bgit\s+push\b[^\n]*(?:--force(?:-with-lease)?|-f)\b[^\n]*\b(?:main|master)\b"),
        "Refusing force-push to main/master branch.",
    ),
    (
        "bypass_git_hooks",
        re.compile(r"\bgit\s+(?:commit|push)\b[^\n]*--no-verify\b"),
        "Refusing `--no-verify` bypass of repository verification hooks.",
    ),
    (
        "drop_database",
        re.compile(r"\bdrop\s+database\b", re.IGNORECASE),
        "Refusing `DROP DATABASE` statement in automated shell command.",
    ),
)


def resolve_rel_path(root: Path, raw_path: str) -> str | None:
    """Resolve `raw_path` relative to `root`, returning POSIX path or None if outside root."""
    if not raw_path or not raw_path.strip():
        return None
    root_resolved = root.resolve()
    candidate = Path(raw_path).expanduser()
    if not candidate.is_absolute():
        candidate = (root_resolved / candidate).resolve()
    else:
        candidate = candidate.resolve()
    try:
        rel = candidate.relative_to(root_resolved)
    except ValueError:
        return None
    return rel.as_posix()


def matches_prefix(rel_path: str, prefixes: tuple[str, ...]) -> bool:
    rel_norm = rel_path
    while rel_norm.startswith("./"):
        rel_norm = rel_norm[2:]
    for prefix in prefixes:
        norm = prefix
        while norm.startswith("./"):
            norm = norm[2:]
        if not norm:
            continue
        if norm.endswith("/"):
            if rel_norm.startswith(norm) or rel_norm == norm.rstrip("/"):
                return True
        else:
            if rel_norm == norm or rel_norm.startswith(norm + "/"):
                return True
    return False


def _is_manifest_file(rel_path: str) -> bool:
    name = Path(rel_path).name.lower()
    if name in MANIFEST_FILENAMES:
        return True
    if name.startswith("requirements") and name.endswith(".txt"):
        return True
    if (name.startswith("docker-compose") or name.startswith("compose")) and name.endswith(
        (".yml", ".yaml")
    ):
        return True
    return False


def _non_comment_lines(content: str) -> list[str]:
    result: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("//"):
            continue
        result.append(stripped)
    return result


def find_banned_dependencies_in_content(
    config: ForgeConfig, rel_path: str, content: str
) -> list[str]:
    """Scan manifests and non-test source files for banned dependencies."""
    banned = config.gates.banned_dependencies
    if not banned or not content:
        return []
    # Never flag documentation, .agent-forge metadata, or tests testing the guard itself.
    if rel_path.endswith(".md") or rel_path.startswith(".agent-forge/"):
        return []
    if matches_prefix(rel_path, config.gates.test_prefixes):
        return []

    is_manifest = _is_manifest_file(rel_path)
    is_src = matches_prefix(rel_path, config.gates.src_prefixes)
    if not is_manifest and not is_src:
        return []

    lines = _non_comment_lines(content)
    found: list[str] = []
    for dep in banned:
        escaped = re.escape(dep)
        if is_manifest:
            pattern = re.compile(rf"(?<![A-Za-z0-9_.-]){escaped}(?![A-Za-z0-9_.-])", re.IGNORECASE)
            if any(pattern.search(line) for line in lines):
                found.append(dep)
        elif is_src:
            # In source code, match import/require/connection-string usage.
            src_pattern = re.compile(
                rf"(?:\b(?:import|from|require)\b[^\n]*\b{escaped}\b|{escaped}://)",
                re.IGNORECASE,
            )
            if any(src_pattern.search(line) for line in lines):
                found.append(dep)
    return found


def check_file_write(
    config: ForgeConfig | None,
    state: ForgeState | None,
    intent: FileWriteIntent,
) -> CheckResult:
    """Validate a file write or edit against project constitution and phase gates."""
    result = CheckResult()
    if config is None or config.mode == "off":
        return result

    rel_path = resolve_rel_path(config.root, intent.path)
    if rel_path is None:
        # Target is outside this governed project.
        return result

    active_state = state or ForgeState()

    # 1. Protected governance files require explicit user confirmation in strict mode.
    if config.mode == "strict" and matches_prefix(rel_path, config.gates.protected_paths):
        result.add_violation(
            GateViolation(
                rule="protected_path",
                severity="ask",
                message=f"Modifying protected governance file `{rel_path}` requires explicit user confirmation.",
                suggestion="Confirm with the user before weakening or changing `.agent-forge/` rules.",
            )
        )

    # 2. Spec-lock gate: block writing production source before architecture spec is locked.
    if (
        config.gates.lock_src_until_spec_approved
        and config.mode in ("strict", "standard")
        and not active_state.spec_locked
        and active_state.triage_level != "L0"
        and matches_prefix(rel_path, config.gates.src_prefixes)
    ):
        result.add_violation(
            GateViolation(
                rule="spec_not_locked",
                severity="error",
                message=(
                    f"Writing source file `{rel_path}` is blocked while specification is unlocked "
                    f"(phase={active_state.phase}, triage={active_state.triage_level})."
                ),
                suggestion=(
                    "Complete `aforge-grill` & `aforge-architect`, get user sign-off on "
                    "`.agent-forge/specs/architecture.md`, and run `aforge lock-spec` "
                    "(or set `--triage L0` for micro hotfixes)."
                ),
            )
        )

    # 3. Directory root boundary gate to prevent fragmented/messy repo layout.
    if (
        config.gates.allowed_roots
        and config.mode in ("strict", "standard")
        and not matches_prefix(rel_path, config.gates.allowed_roots)
    ):
        result.add_violation(
            GateViolation(
                rule="disallowed_root_path",
                severity="error",
                message=(
                    f"Path `{rel_path}` is outside allowed repository roots: "
                    f"{', '.join(config.gates.allowed_roots)}."
                ),
                suggestion=(
                    "Place code under an approved root directory, or update `allowed_roots` in "
                    "`.agent-forge/config.toml` after architecture review."
                ),
            )
        )

    # 4. Project-specific excluded dependency check (empty by default; only active when this project opts in).
    banned_hits = find_banned_dependencies_in_content(config, rel_path, intent.content)
    if banned_hits:
        severity = "ask" if config.mode == "assist" else "error"
        result.add_violation(
            GateViolation(
                rule="banned_dependency",
                severity=severity,
                message=(
                    f"File `{rel_path}` introduces a dependency excluded by this project's "
                    f"`.agent-forge/config.toml`: {', '.join(banned_hits)}."
                ),
                suggestion=(
                    "Confirm against `.agent-forge/decisions/` whether this fits the scenario, "
                    "or update `.agent-forge/config.toml` with the user."
                ),
            )
        )

    return result


def check_shell_command(
    config: ForgeConfig | None,
    state: ForgeState | None,
    intent: ShellCommandIntent,
) -> CheckResult:
    """Validate a shell command against destructive patterns and banned dependency installs."""
    del state  # Reserved for future phase-aware shell gates.
    result = CheckResult()
    if config is None or config.mode == "off":
        return result

    cmd = intent.command.strip()
    if not cmd:
        return result

    # 1. Destructive command guard.
    for rule_name, pattern, message in DESTRUCTIVE_PATTERNS:
        if pattern.search(cmd):
            result.add_violation(
                GateViolation(
                    rule=rule_name,
                    severity="error",
                    message=message,
                    suggestion="Use a safe, scoped command or ask the user to run it manually.",
                )
            )

    # 2. Project-specific excluded dependency installation guard.
    if config.gates.banned_dependencies:
        severity = "ask" if config.mode == "assist" else "error"
        for match in INSTALL_CMD_RE.finditer(cmd):
            args_segment = match.group(1)
            for dep in config.gates.banned_dependencies:
                dep_pat = re.compile(
                    rf"(?<![A-Za-z0-9_.-]){re.escape(dep)}(?![A-Za-z0-9_.-])",
                    re.IGNORECASE,
                )
                if dep_pat.search(args_segment):
                    result.add_violation(
                        GateViolation(
                            rule="banned_dependency_install",
                            severity=severity,
                            message=(
                                f"Command installs dependency `{dep}` excluded by this project's "
                                "`.agent-forge/config.toml`."
                            ),
                            suggestion="Check `.agent-forge/decisions/` or update `.agent-forge/config.toml` with the user.",
                        )
                    )

    return result


def git_changed_files(root: Path, staged_only: bool = False) -> list[str]:
    """Return changed repository-relative POSIX paths via git, or [] if not a git repo."""
    if not (root / ".git").exists():
        return []
    try:
        if staged_only:
            proc = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if proc.returncode != 0:
                return []
            return [line.strip() for line in proc.stdout.splitlines() if line.strip()]

        proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode != 0:
            return []
        paths: list[str] = []
        for raw_line in proc.stdout.splitlines():
            if len(raw_line) < 4:
                continue
            path_part = raw_line[3:].strip()
            if " -> " in path_part:
                path_part = path_part.split(" -> ", 1)[1].strip()
            path_part = path_part.strip('"')
            if path_part:
                paths.append(path_part)
        return paths
    except (OSError, subprocess.SubprocessError):
        return []


def _repo_has_test_files(root: Path, test_prefixes: tuple[str, ...]) -> bool:
    for prefix in test_prefixes:
        target = root / prefix.rstrip("/")
        if not target.exists():
            continue
        if target.is_file():
            return True
        for path in target.rglob("*"):
            if path.is_file() and not path.name.startswith("."):
                return True
    return False


def check_stop_gate(
    config: ForgeConfig | None,
    state: ForgeState | None,
    run_commands: bool = True,
) -> CheckResult:
    """Run completion verification checks before allowing an agent to finish a turn."""
    del state
    result = CheckResult()
    if config is None or config.mode == "off":
        return result

    # 1. Execute configured verification commands (tests, typecheck, lint).
    if run_commands and config.gates.stop_verify_commands:
        env = os.environ.copy()
        for cmd in config.gates.stop_verify_commands:
            try:
                proc = subprocess.run(
                    cmd,
                    shell=True,
                    cwd=config.root,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=config.gates.verify_timeout_seconds,
                    check=False,
                )
                combined_tail = "\n".join(
                    part for part in (proc.stdout.strip(), proc.stderr.strip()) if part
                )[-1500:]
                output_record: dict[str, Any] = {
                    "command": cmd,
                    "returncode": proc.returncode,
                    "output_tail": combined_tail,
                }
                result.command_outputs.append(output_record)
                if proc.returncode != 0:
                    result.add_violation(
                        GateViolation(
                            rule="verify_command_failed",
                            severity="error",
                            message=(
                                f"Verification command `{cmd}` failed (exit {proc.returncode}).\n"
                                f"{combined_tail}"
                            ).strip(),
                            suggestion="Fix all failures and re-run verification before finishing.",
                        )
                    )
            except subprocess.TimeoutExpired:
                result.add_violation(
                    GateViolation(
                        rule="verify_command_timeout",
                        severity="error",
                        message=(
                            f"Verification command `{cmd}` timed out after "
                            f"{config.gates.verify_timeout_seconds}s."
                        ),
                        suggestion="Investigate hanging tests/build or optimize test selection.",
                    )
                )

    # 2. Check test presence and spec drift against git status.
    changed = git_changed_files(config.root, staged_only=False)
    src_changed = [p for p in changed if matches_prefix(p, config.gates.src_prefixes)]
    test_changed = [p for p in changed if matches_prefix(p, config.gates.test_prefixes)]

    if src_changed and config.gates.require_tests_for_src_changes and config.mode == "strict":
        if not _repo_has_test_files(config.root, config.gates.test_prefixes):
            result.add_violation(
                GateViolation(
                    rule="missing_tests",
                    severity="error",
                    message=(
                        "Source files were modified, but no test files exist under "
                        f"{', '.join(config.gates.test_prefixes)}."
                    ),
                    suggestion="Add automated tests covering the changed behavior before stopping.",
                )
            )
        elif not test_changed:
            result.add_violation(
                GateViolation(
                    rule="src_changed_without_test_delta",
                    severity="warning",
                    message=(
                        f"{len(src_changed)} source file(s) changed without test file updates."
                    ),
                    suggestion="Confirm existing tests cover all new edge cases or add targeted tests.",
                )
            )

    if config.gates.check_spec_drift_on_stop and config.gates.spec_watch_prefixes and changed:
        watched_changed = [
            p for p in changed if matches_prefix(p, config.gates.spec_watch_prefixes)
        ]
        spec_updated = any(
            p.startswith(".agent-forge/specs/") or p.startswith(".agent-forge/changes/") for p in changed
        )
        if watched_changed and not spec_updated:
            result.add_violation(
                GateViolation(
                    rule="possible_spec_drift",
                    severity="warning",
                    message=(
                        "Spec-watched files changed without updating `.agent-forge/specs/` or "
                        f"`.agent-forge/changes/`: {', '.join(watched_changed[:5])}."
                    ),
                    suggestion="Sync `.agent-forge/specs/` or archive your active change before merging.",
                )
            )

    return result


def check_drift(config: ForgeConfig) -> CheckResult:
    """Inspect repository structure and dirty changes for drift against `.agent-forge/` rules."""
    result = CheckResult()
    if config.mode == "off":
        return result

    # 1. Check top-level entries against allowed_roots.
    if config.gates.allowed_roots:
        for entry in sorted(config.root.iterdir()):
            if entry.name in (".git", ".DS_Store", ".venv", ".pytest_cache", ".ruff_cache", "__pycache__", "node_modules"):
                continue
            rel = entry.name + ("/" if entry.is_dir() else "")
            if not matches_prefix(entry.name, config.gates.allowed_roots) and not matches_prefix(
                rel, config.gates.allowed_roots
            ):
                result.add_violation(
                    GateViolation(
                        rule="unexpected_top_level_entry",
                        severity="warning",
                        message=f"Top-level entry `{rel}` is not listed in `allowed_roots`.",
                        suggestion="Move it into an approved directory or update `.agent-forge/config.toml`.",
                    )
                )

    # 2. Check required specs exist.
    for req in (".agent-forge/constitution.md", ".agent-forge/specs/architecture.md", ".agent-forge/STATE.md"):
        if not (config.root / req).is_file():
            result.add_violation(
                GateViolation(
                    rule="missing_governance_artifact",
                    severity="error",
                    message=f"Required governance file `{req}` is missing.",
                    suggestion="Restore or scaffold it via `aforge init` / `aforge-architect`.",
                )
            )

    # 3. Check spec-watched git changes.
    changed = git_changed_files(config.root, staged_only=False)
    if config.gates.spec_watch_prefixes and changed:
        watched_changed = [
            p for p in changed if matches_prefix(p, config.gates.spec_watch_prefixes)
        ]
        spec_updated = any(
            p.startswith(".agent-forge/specs/") or p.startswith(".agent-forge/changes/") for p in changed
        )
        if watched_changed and not spec_updated:
            result.add_violation(
                GateViolation(
                    rule="possible_spec_drift",
                    severity="warning",
                    message=(
                        "Watched architectural files changed without spec updates: "
                        + ", ".join(watched_changed)
                    ),
                    suggestion="Review `.agent-forge/specs/` and update affected domain specifications.",
                )
            )

    return result
