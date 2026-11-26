"""Command-line interface for agent-forge (`aforge`)."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

from agent_forge import __version__, repo_root
from agent_forge.config import ConfigError, load_config
from agent_forge.guards import (
    check_drift,
    check_file_write,
    check_shell_command,
    check_stop_gate,
)
from agent_forge.hooks import antigravity as agy_hook
from agent_forge.hooks import claude as claude_hook
from agent_forge.hooks.git_hook import run_pre_commit
from agent_forge.models import (
    VALID_MODES,
    VALID_PHASES,
    VALID_TRIAGE_LEVELS,
    FileWriteIntent,
    ShellCommandIntent,
)
from agent_forge.pipeline import discover_skills, load_pipeline_slots
from agent_forge.profiles_loader import list_profiles
from agent_forge.scaffold import archive_change, create_change, init_project, list_changes
from agent_forge.state import load_state, lock_spec, set_phase, unlock_spec


def _require_config(cwd: str | None = None):
    cfg = load_config(cwd)
    if cfg is None:
        raise SystemExit(
            "No `.agent-forge/config.toml` found in this repository. Run `aforge init` first."
        )
    return cfg


def _cmd_init(args: argparse.Namespace) -> int:
    created = init_project(
        target_dir=args.dir,
        profile=args.profile,
        project_name=args.name,
        mode=args.mode,
        with_git_hook=args.with_git_hook,
        force=args.force,
    )
    print(f"Initialized agent-forge in {Path(args.dir).resolve()} (profile={args.profile}, mode={args.mode})")
    for path in created:
        print(f"  + {path}")
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config(args.dir)
    if cfg is None:
        if args.json:
            print(json.dumps({"managed": False}))
        else:
            print("Unmanaged workspace (no `.agent-forge/config.toml`). All hooks are silent.")
        return 0
    state = load_state(cfg.root)
    changes = list_changes(cfg.root)
    payload = {
        "managed": True,
        "root": str(cfg.root),
        "project_name": cfg.project_name,
        "profile": cfg.profile,
        "mode": cfg.mode,
        "state": state.to_dict(),
        "changes": changes,
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"Project:       {cfg.project_name} ({cfg.root})")
        print(f"Profile/Mode:  {cfg.profile} / {cfg.mode}")
        print(f"Phase:         {state.phase} (spec_locked={state.spec_locked})")
        print(f"Triage:        {state.triage_level}")
        print(f"Active Change: {state.active_change or 'None'}")
        print(f"Changes:       {len(changes['active'])} active, {len(changes['archive'])} archived")
    return 0


def _cmd_phase(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    state = set_phase(cfg.root, args.phase, triage_level=args.triage, note=args.note)
    print(f"Updated phase -> {state.phase} (triage={state.triage_level}, spec_locked={state.spec_locked})")
    return 0


def _cmd_lock_spec(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    state, missing = lock_spec(cfg.root, force=args.force)
    if missing and not args.force:
        print("Cannot lock specification; required artifacts are missing or stubbed (<40 chars):")
        for item in missing:
            print(f"  - {item}")
        print("Complete them via `aforge-architect`, or re-run with `--force`.")
        return 2
    print(f"Specification LOCKED at {state.spec_locked_at} (phase={state.phase}). `src` writes enabled.")
    return 0


def _cmd_unlock_spec(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    state = unlock_spec(cfg.root, reason=args.reason)
    print(f"Specification UNLOCKED (phase={state.phase}).")
    return 0


def _cmd_change_new(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    change_dir = create_change(cfg.root, slug=args.slug, level=args.level, summary=args.summary)
    print(f"Created {args.level} change workspace: {change_dir}")
    return 0


def _cmd_change_list(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    changes = list_changes(cfg.root)
    if args.json:
        print(json.dumps(changes, indent=2))
        return 0
    print("Active changes:")
    for item in changes["active"] or ["(none)"]:
        print(f"  - {item}")
    print("Archived changes:")
    for item in changes["archive"] or ["(none)"]:
        print(f"  - {item}")
    return 0


def _cmd_change_archive(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    dst = archive_change(cfg.root, change_id=args.change_id)
    print(f"Archived change -> {dst}")
    print("Reminder: verify `.agent-forge/specs/domains/` and `.agent-forge/specs/data-model.md` reflect this change.")
    return 0


def _emit_check_result(res, as_json: bool) -> int:
    if as_json:
        print(json.dumps(res.to_dict(), indent=2, ensure_ascii=False))
    else:
        if res.ok and not res.warnings:
            print("OK: all forge checks passed.")
        else:
            print(res.format_reason())
    return 0 if res.ok else 1


def _cmd_check_write(args: argparse.Namespace) -> int:
    cfg = load_config(args.dir)
    state = load_state(cfg.root) if cfg else None
    content = args.content
    if content is None and args.file and Path(args.file).is_file():
        content = Path(args.file).read_text(encoding="utf-8", errors="ignore")
    res = check_file_write(
        cfg,
        state,
        FileWriteIntent(path=args.path, content=content or "", operation="write"),
    )
    return _emit_check_result(res, args.json)


def _cmd_check_command(args: argparse.Namespace) -> int:
    cfg = load_config(args.dir)
    state = load_state(cfg.root) if cfg else None
    res = check_shell_command(cfg, state, ShellCommandIntent(command=args.cmd))
    return _emit_check_result(res, args.json)


def _cmd_check_stop(args: argparse.Namespace) -> int:
    cfg = load_config(args.dir)
    state = load_state(cfg.root) if cfg else None
    res = check_stop_gate(cfg, state, run_commands=not args.no_commands)
    return _emit_check_result(res, args.json)


def _cmd_check_drift(args: argparse.Namespace) -> int:
    cfg = _require_config(args.dir)
    res = check_drift(cfg)
    return _emit_check_result(res, args.json)


def _cmd_check_pre_commit(args: argparse.Namespace) -> int:
    res = run_pre_commit(args.dir, run_commands=not args.no_commands)
    return _emit_check_result(res, args.json)


def _cmd_hook(args: argparse.Namespace) -> int:
    if args.platform == "antigravity":
        return agy_hook.main(args.event)
    if args.platform == "claude":
        return claude_hook.main(args.event)
    raise SystemExit(f"Unsupported hook platform: {args.platform}")


def _cmd_profile_list(_args: argparse.Namespace) -> int:
    for name in list_profiles():
        print(name)
    return 0


def _cmd_slots(args: argparse.Namespace) -> int:
    cfg = load_config(args.dir)
    root = cfg.root if cfg else None
    slots = load_pipeline_slots(root)
    skills = discover_skills(root)
    if args.json:
        print(json.dumps({"slots": slots, "skills": skills}, indent=2, ensure_ascii=False))
        return 0
    print("Pipeline Slots:")
    for slot, items in slots.items():
        val = ", ".join(items) if items else "(none)"
        print(f"  {slot:16s} -> {val}")
    print("Discovered Skills:")
    for tier in ("core", "custom", "project"):
        val = ", ".join(skills[tier]) if skills[tier] else "(none)"
        print(f"  {tier:16s}: {val}")
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    print(f"agent-forge version: {__version__}")
    print(f"Python version:      {platform.python_version()}")
    print(f"Engine repo root:    {repo_root()}")
    print(f"Available profiles:  {', '.join(list_profiles())}")
    try:
        cfg = load_config(args.dir)
    except ConfigError as exc:
        print(f"Workspace config:    INVALID ({exc})")
        return 1
    if cfg is None:
        print("Workspace config:    Unmanaged (no `.agent-forge/config.toml`)")
        return 0
    state = load_state(cfg.root)
    print(f"Workspace root:      {cfg.root}")
    print(f"Project / Mode:      {cfg.project_name} / {cfg.mode}")
    print(f"Phase / Locked:      {state.phase} / {state.spec_locked}")
    drift = check_drift(cfg)
    if drift.ok and not drift.warnings:
        print("Governance health:   OK")
    else:
        print("Governance health:   Issues detected:")
        print(drift.format_reason())
    return 0 if drift.ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aforge",
        description="agent-forge: Cross-agent SDD, adaptive grilling, and deterministic guardrails.",
    )
    parser.add_argument("--version", action="version", version=f"agent-forge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = sub.add_parser("init", help="Initialize `.agent-forge/` governance in a project directory.")
    p_init.add_argument("--dir", default=".", help="Target project directory (default: .)")
    p_init.add_argument("--profile", default="generic", help="Stack profile name")
    p_init.add_argument("--name", default=None, help="Project display name")
    p_init.add_argument("--mode", default="assist", choices=VALID_MODES, help="Gate strictness (default: assist)")
    p_init.add_argument(
        "--with-git-hook", action="store_true", help="Install `.git/hooks/pre-commit` bridge"
    )
    p_init.add_argument("--force", action="store_true", help="Overwrite existing files")
    p_init.set_defaults(func=_cmd_init)

    # status
    p_status = sub.add_parser("status", help="Show current project governance status.")
    p_status.add_argument("--dir", default=".")
    p_status.add_argument("--json", action="store_true")
    p_status.set_defaults(func=_cmd_status)

    # phase
    p_phase = sub.add_parser("phase", help="Transition project workflow phase / triage level.")
    p_phase.add_argument("phase", choices=VALID_PHASES)
    p_phase.add_argument("--dir", default=".")
    p_phase.add_argument("--triage", choices=VALID_TRIAGE_LEVELS, default=None)
    p_phase.add_argument("--note", default=None)
    p_phase.set_defaults(func=_cmd_phase)

    # lock-spec / unlock-spec
    p_lock = sub.add_parser("lock-spec", help="Verify specs exist and unlock `src/` writes.")
    p_lock.add_argument("--dir", default=".")
    p_lock.add_argument("--force", action="store_true")
    p_lock.set_defaults(func=_cmd_lock_spec)

    p_unlock = sub.add_parser("unlock-spec", help="Re-open architecture spec for L2 redesign.")
    p_unlock.add_argument("--dir", default=".")
    p_unlock.add_argument("--reason", default=None)
    p_unlock.set_defaults(func=_cmd_unlock_spec)

    # change
    p_change = sub.add_parser("change", help="Manage 1->N delta change workspaces.")
    change_sub = p_change.add_subparsers(dest="change_cmd", required=True)

    p_ch_new = change_sub.add_parser("new", help="Create a new active change workspace.")
    p_ch_new.add_argument("slug", help="Kebab-case slug (e.g. add-webhooks)")
    p_ch_new.add_argument("--dir", default=".")
    p_ch_new.add_argument("--level", default="L1", choices=VALID_TRIAGE_LEVELS)
    p_ch_new.add_argument("--summary", default="")
    p_ch_new.set_defaults(func=_cmd_change_new)

    p_ch_list = change_sub.add_parser("list", help="List active and archived changes.")
    p_ch_list.add_argument("--dir", default=".")
    p_ch_list.add_argument("--json", action="store_true")
    p_ch_list.set_defaults(func=_cmd_change_list)

    p_ch_arc = change_sub.add_parser("archive", help="Archive a completed active change.")
    p_ch_arc.add_argument("change_id", nargs="?", default=None)
    p_ch_arc.add_argument("--dir", default=".")
    p_ch_arc.set_defaults(func=_cmd_change_archive)

    # check
    p_check = sub.add_parser("check", help="Run deterministic governance checks.")
    check_sub = p_check.add_subparsers(dest="check_cmd", required=True)

    p_cw = check_sub.add_parser("write", help="Validate a file write intent.")
    p_cw.add_argument("--dir", default=".")
    p_cw.add_argument("--path", required=True)
    p_cw.add_argument("--content", default=None)
    p_cw.add_argument("--file", default=None, help="Read candidate content from a file")
    p_cw.add_argument("--json", action="store_true")
    p_cw.set_defaults(func=_cmd_check_write)

    p_cc = check_sub.add_parser("command", help="Validate a shell command intent.")
    p_cc.add_argument("--dir", default=".")
    p_cc.add_argument("--cmd", required=True)
    p_cc.add_argument("--json", action="store_true")
    p_cc.set_defaults(func=_cmd_check_command)

    p_cs = check_sub.add_parser("stop", help="Run stop verification gate.")
    p_cs.add_argument("--dir", default=".")
    p_cs.add_argument("--no-commands", action="store_true")
    p_cs.add_argument("--json", action="store_true")
    p_cs.set_defaults(func=_cmd_check_stop)

    p_cd = check_sub.add_parser("drift", help="Check repository drift against `.agent-forge/` specs.")
    p_cd.add_argument("--dir", default=".")
    p_cd.add_argument("--json", action="store_true")
    p_cd.set_defaults(func=_cmd_check_drift)

    p_cp = check_sub.add_parser("pre-commit", help="Run git pre-commit governance gate.")
    p_cp.add_argument("--dir", default=".")
    p_cp.add_argument("--no-commands", action="store_true")
    p_cp.add_argument("--json", action="store_true")
    p_cp.set_defaults(func=_cmd_check_pre_commit)

    # hook
    p_hook = sub.add_parser("hook", help="Internal stdin/stdout adapter for AI runtime hooks.")
    p_hook.add_argument("platform", choices=("antigravity", "claude"))
    p_hook.add_argument("event", choices=("SessionStart", "PreToolUse", "PostToolUse", "Stop"))
    p_hook.set_defaults(func=_cmd_hook)

    # profile
    p_prof = sub.add_parser("profile", help="Inspect built-in stack profiles.")
    prof_sub = p_prof.add_subparsers(dest="prof_cmd", required=True)
    p_prof_list = prof_sub.add_parser("list", help="List built-in profiles.")
    p_prof_list.set_defaults(func=_cmd_profile_list)

    # slots
    p_slots = sub.add_parser("slots", help="Inspect effective pipeline extension slots and skills.")
    p_slots.add_argument("--dir", default=".")
    p_slots.add_argument("--json", action="store_true")
    p_slots.set_defaults(func=_cmd_slots)

    # doctor
    p_doc = sub.add_parser("doctor", help="Diagnose engine & workspace governance health.")
    p_doc.add_argument("--dir", default=".")
    p_doc.set_defaults(func=_cmd_doctor)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, FileExistsError, FileNotFoundError, ConfigError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
