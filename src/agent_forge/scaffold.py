"""Project initialization, delta change workspaces, and archiving for 0->1->N lifecycle."""

from __future__ import annotations

import re
import shutil
import stat
from datetime import date
from pathlib import Path

from agent_forge import repo_root
from agent_forge.models import VALID_MODES, VALID_TRIAGE_LEVELS, ForgeState
from agent_forge.profiles_loader import default_constitution_path, get_profile, templates_dir
from agent_forge.state import iso_now, load_state, save_state

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")


def _render_template(template_name: str, mapping: dict[str, str]) -> str:
    path = templates_dir() / template_name
    text = path.read_text(encoding="utf-8")
    for key, value in mapping.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def install_git_pre_commit_hook(target_root: Path, force: bool = False) -> Path | None:
    """Install a thin git pre-commit hook that invokes `aforge check pre-commit`."""
    git_hooks_dir = target_root / ".git" / "hooks"
    if not git_hooks_dir.is_dir():
        return None
    hook_path = git_hooks_dir / "pre-commit"
    if hook_path.exists() and not force:
        existing = hook_path.read_text(encoding="utf-8", errors="ignore")
        if "agent-forge" not in existing:
            return None
    template_src = repo_root() / "adapters" / "codex" / "pre-commit.sh"
    script_body = template_src.read_text(encoding="utf-8").replace(
        "{{AGENT_FORGE_ROOT}}", str(repo_root())
    )
    hook_path.write_text(script_body, encoding="utf-8")
    hook_path.chmod(hook_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return hook_path


def init_project(
    target_dir: Path | str,
    profile: str = "generic",
    project_name: str | None = None,
    mode: str = "assist",
    with_git_hook: bool = False,
    force: bool = False,
) -> list[Path]:
    """Scaffold `.agent-forge/`, `AGENTS.md`, and `CLAUDE.md` inside `target_dir`."""
    mode_norm = mode.strip().lower()
    if mode_norm not in VALID_MODES:
        raise ValueError(f"Invalid mode {mode!r}; expected one of {VALID_MODES}")

    root = Path(target_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    name = (project_name or root.name).strip()
    prof = get_profile(profile)

    forge_dir = root / ".agent-forge"
    if (forge_dir / "config.toml").exists() and not force:
        raise FileExistsError(
            f"{forge_dir / 'config.toml'} already exists. Pass --force to re-initialize."
        )

    created: list[Path] = []
    for sub in (
        forge_dir / "specs" / "domains",
        forge_dir / "decisions",
        forge_dir / "changes" / "active",
        forge_dir / "changes" / "archive",
        forge_dir / "skills",
    ):
        sub.mkdir(parents=True, exist_ok=True)
        gitkeep = sub / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")

    # 1. config.toml from profile
    raw_toml = prof.profile_toml_path.read_text(encoding="utf-8")
    rendered_toml = (
        raw_toml.replace("{{project_name}}", name)
        .replace("{{mode}}", mode_norm)
        .replace("{{profile}}", prof.name)
    )
    cfg_path = forge_dir / "config.toml"
    cfg_path.write_text(rendered_toml, encoding="utf-8")
    created.append(cfg_path)

    # 2. constitution.md (global defaults + profile specifics)
    base_const = default_constitution_path().read_text(encoding="utf-8").strip()
    prof_const = (
        prof.constitution_path.read_text(encoding="utf-8").strip()
        if prof.constitution_path.is_file()
        else ""
    )
    const_text = f"# {name} — Engineering Constitution\n\n{base_const}\n\n{prof_const}\n"
    const_path = forge_dir / "constitution.md"
    const_path.write_text(const_text, encoding="utf-8")
    created.append(const_path)

    # 3. Initial specs & ADR stubs
    mapping = {
        "project_name": name,
        "profile": prof.name,
        "date": date.today().isoformat(),
    }
    for rel_target, tmpl in (
        (forge_dir / "specs" / "architecture.md", "architecture.md.tmpl"),
        (forge_dir / "specs" / "data-model.md", "data-model.md.tmpl"),
        (forge_dir / "decisions" / "0001-initial-architecture.md", "adr.md.tmpl"),
        (forge_dir / "pipeline.toml", "pipeline.toml.tmpl"),
    ):
        if not rel_target.exists() or force:
            rel_target.write_text(_render_template(tmpl, mapping), encoding="utf-8")
            created.append(rel_target)

    # 4. Machine & human state
    state = ForgeState(
        phase="INIT",
        spec_locked=False,
        triage_level="L2",
        notes=[f"[{iso_now()}] Initialized agent-forge (profile={prof.name}, mode={mode_norm})."],
    )
    save_state(root, state)
    created.extend([forge_dir / "state.json", forge_dir / "STATE.md"])

    # 5. AGENTS.md and CLAUDE.md
    agents_path = root / "AGENTS.md"
    if not agents_path.exists() or force:
        agents_path.write_text(_render_template("AGENTS.md.tmpl", mapping), encoding="utf-8")
        created.append(agents_path)

    claude_path = root / "CLAUDE.md"
    if not claude_path.exists() or force:
        claude_path.write_text(_render_template("CLAUDE.md.tmpl", mapping), encoding="utf-8")
        created.append(claude_path)

    if with_git_hook:
        installed = install_git_pre_commit_hook(root, force=force)
        if installed:
            created.append(installed)

    return created


def create_change(
    root: Path,
    slug: str,
    level: str = "L1",
    summary: str = "",
) -> Path:
    """Create a dated active delta workspace under `.agent-forge/changes/active/`."""
    clean_slug = slug.strip().lower()
    if not SLUG_RE.match(clean_slug):
        raise ValueError(
            f"Invalid change slug {slug!r}. Use lowercase letters, digits, and hyphens (e.g. `add-webhooks`)."
        )
    level_norm = level.strip().upper()
    if level_norm not in VALID_TRIAGE_LEVELS:
        raise ValueError(f"Invalid triage level {level!r}; expected one of {VALID_TRIAGE_LEVELS}")

    change_id = f"{date.today().isoformat()}-{clean_slug}"
    change_dir = root / ".agent-forge" / "changes" / "active" / change_id
    if change_dir.exists():
        raise FileExistsError(f"Active change already exists: {change_dir}")
    change_dir.mkdir(parents=True, exist_ok=False)

    mapping = {
        "change_id": change_id,
        "slug": clean_slug,
        "level": level_norm,
        "date": date.today().isoformat(),
        "summary": summary or "(describe why this change is needed)",
    }
    for filename, tmpl in (
        ("proposal.md", "change-proposal.md.tmpl"),
        ("design.md", "change-design.md.tmpl"),
        ("tasks.md", "change-tasks.md.tmpl"),
    ):
        (change_dir / filename).write_text(_render_template(tmpl, mapping), encoding="utf-8")

    state = load_state(root)
    state.active_change = change_id
    state.triage_level = level_norm
    if state.phase == "INIT" and level_norm == "L2":
        state.phase = "GRILL"
    state.notes.append(f"[{iso_now()}] Started {level_norm} change `{change_id}`.")
    save_state(root, state)
    return change_dir


def list_changes(root: Path) -> dict[str, list[str]]:
    active_dir = root / ".agent-forge" / "changes" / "active"
    archive_dir = root / ".agent-forge" / "changes" / "archive"
    active = (
        sorted(p.name for p in active_dir.iterdir() if p.is_dir())
        if active_dir.is_dir()
        else []
    )
    archived = (
        sorted(p.name for p in archive_dir.iterdir() if p.is_dir())
        if archive_dir.is_dir()
        else []
    )
    return {"active": active, "archive": archived}


def archive_change(root: Path, change_id: str | None = None) -> Path:
    """Move a completed active change into `.agent-forge/changes/archive/` and clear state pointer."""
    state = load_state(root)
    target_id = change_id or state.active_change
    if not target_id:
        active = list_changes(root)["active"]
        if len(active) == 1:
            target_id = active[0]
        else:
            raise ValueError(
                "No active change specified or found. Pass the change_id explicitly."
            )

    src = root / ".agent-forge" / "changes" / "active" / target_id
    if not src.is_dir():
        raise FileNotFoundError(f"Active change not found: {src}")

    archive_root = root / ".agent-forge" / "changes" / "archive"
    archive_root.mkdir(parents=True, exist_ok=True)
    dst = archive_root / target_id
    if dst.exists():
        raise FileExistsError(f"Archive target already exists: {dst}")

    shutil.move(str(src), str(dst))
    if state.active_change == target_id:
        state.active_change = None
    state.notes.append(f"[{iso_now()}] Archived change `{target_id}`.")
    save_state(root, state)
    return dst
