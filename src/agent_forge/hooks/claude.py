"""Claude Code lifecycle hook adapter (JSON stdin -> JSON stdout).

Follows Claude Code hook JSON contract:
- SessionStart -> {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "..."}}
- PreToolUse   -> {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow|deny|ask", "permissionDecisionReason": "..."}}
- PostToolUse  -> {}
- Stop         -> {"decision": "block", "reason": "..."} or {}
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from agent_forge.config import ConfigError, load_config
from agent_forge.guards import check_file_write, check_shell_command, check_stop_gate
from agent_forge.models import FileWriteIntent, ShellCommandIntent
from agent_forge.state import build_session_context, load_state


def _extract_tool_intent(payload: dict[str, Any]) -> FileWriteIntent | ShellCommandIntent | None:
    tool_name = str(payload.get("tool_name", "")).strip()
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        tool_input = {}

    if tool_name == "Write":
        return FileWriteIntent(
            path=str(tool_input.get("file_path") or ""),
            content=str(tool_input.get("content") or ""),
            operation="write",
        )

    if tool_name in ("Edit", "MultiEdit"):
        path = str(tool_input.get("file_path") or "")
        content = str(tool_input.get("new_string") or "")
        if not content and isinstance(tool_input.get("edits"), list):
            content = "\n".join(
                str(e.get("new_string", ""))
                for e in tool_input["edits"]
                if isinstance(e, dict)
            )
        return FileWriteIntent(path=path, content=content, operation="edit")

    if tool_name == "Bash":
        return ShellCommandIntent(command=str(tool_input.get("command") or ""))

    return None


def handle_event(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Process one Claude Code hook event and return the JSON response dict."""
    cwd_raw = payload.get("cwd")
    if not isinstance(cwd_raw, str) or not cwd_raw.strip():
        return {}
    cwd = Path(cwd_raw)

    try:
        config = load_config(cwd)
    except ConfigError as exc:
        if event == "PreToolUse":
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": f"[agent-forge] Config error: {exc}",
                }
            }
        return {}

    # Opt-in silence for unmanaged projects.
    if config is None or config.mode == "off":
        return {}

    state = load_state(config.root)

    if event == "SessionStart":
        return {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": build_session_context(config, state),
            }
        }

    if event == "PreToolUse":
        intent = _extract_tool_intent(payload)
        if intent is None:
            return {}
        res = (
            check_file_write(config, state, intent)
            if isinstance(intent, FileWriteIntent)
            else check_shell_command(config, state, intent)
        )
        if res.ok:
            return {}
        decision = "ask" if res.requires_ask else "deny"
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": res.format_reason(),
            }
        }

    if event == "PostToolUse":
        return {}

    if event == "Stop":
        # Respect Claude Code's stop_hook_active flag to prevent infinite continuation loops.
        if bool(payload.get("stop_hook_active", False)):
            return {}
        if config.gates.max_stop_continuations == 0:
            return {}
        res = check_stop_gate(config, state, run_commands=True)
        if not res.ok:
            return {
                "decision": "block",
                "reason": (
                    "[agent-forge Stop Gate] Verification failed. Fix the issues below "
                    "before finishing:\n" + res.format_reason()
                ),
            }
        return {}

    return {}


def main(event: str) -> int:
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
        if not isinstance(payload, dict):
            payload = {}
    except json.JSONDecodeError:
        payload = {}
    response = handle_event(event, payload)
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    return 0
