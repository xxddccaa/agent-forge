"""Antigravity lifecycle hook adapter (camelCase JSON stdin -> JSON stdout).

Contract reference: agy-customizations/docs/hooks.md
- SessionStart -> {"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}
- PreToolUse   -> {"decision": "allow" | "deny" | "ask", "reason": "..."}
- PostToolUse  -> {}
- Stop         -> {"decision": "continue", "reason": "..."} or {}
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


def _extract_cwd(payload: dict[str, Any]) -> Path | None:
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        return Path(cwd)
    workspaces = payload.get("workspacePaths")
    if isinstance(workspaces, list) and workspaces:
        first = workspaces[0]
        if isinstance(first, str) and first.strip():
            return Path(first)
    return None


def _extract_tool_intent(tool_call: dict[str, Any]) -> FileWriteIntent | ShellCommandIntent | None:
    name = str(tool_call.get("name", "")).strip().lower()
    args = tool_call.get("args")
    if not isinstance(args, dict):
        args = {}

    if name in ("write_file", "create_file", "write_to_file"):
        path = str(args.get("Path") or args.get("path") or args.get("TargetFile") or "")
        content = str(args.get("Content") or args.get("content") or args.get("CodeContent") or "")
        return FileWriteIntent(path=path, content=content, operation="write")

    if name in ("edit_file", "replace_file_content", "multi_replace_file_content"):
        path = str(args.get("Path") or args.get("path") or args.get("TargetFile") or "")
        replacement = str(args.get("Replacement") or args.get("ReplacementContent") or "")
        if not replacement and isinstance(args.get("ReplacementChunks"), list):
            replacement = "\n".join(
                str(chunk.get("ReplacementContent", ""))
                for chunk in args["ReplacementChunks"]
                if isinstance(chunk, dict)
            )
        return FileWriteIntent(path=path, content=replacement, operation="edit")

    if name in ("run_command", "bash", "execute_command"):
        cmd = str(args.get("CommandLine") or args.get("command") or "")
        return ShellCommandIntent(command=cmd)

    return None


def handle_event(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Process one Antigravity hook event and return the response dict."""
    cwd = _extract_cwd(payload)
    if cwd is None:
        return {"decision": "allow"} if event == "PreToolUse" else {}

    try:
        config = load_config(cwd)
    except ConfigError as exc:
        if event == "PreToolUse":
            return {"decision": "ask", "reason": f"[agent-forge] Config error: {exc}"}
        return {}

    # Opt-in silence: unmanaged projects or mode="off" pass immediately.
    if config is None or config.mode == "off":
        return {"decision": "allow"} if event == "PreToolUse" else {}

    state = load_state(config.root)

    if event == "SessionStart":
        context = build_session_context(config, state)
        return {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": context,
                    }
                }
            ]
        }

    if event == "PreToolUse":
        tool_call = payload.get("toolCall")
        if not isinstance(tool_call, dict):
            return {"decision": "allow"}
        intent = _extract_tool_intent(tool_call)
        if intent is None:
            return {"decision": "allow"}
        if isinstance(intent, FileWriteIntent):
            res = check_file_write(config, state, intent)
        else:
            res = check_shell_command(config, state, intent)

        if res.ok:
            return {"decision": "allow"}
        if res.requires_ask:
            return {"decision": "ask", "reason": res.format_reason()}
        return {"decision": "deny", "reason": res.format_reason()}

    if event == "PostToolUse":
        return {}

    if event == "Stop":
        term_reason = str(payload.get("terminationReason") or "NO_TOOL_CALL")
        if term_reason != "NO_TOOL_CALL":
            return {}
        continuation_active = bool(payload.get("continuationActive", False))
        execution_num = int(payload.get("executionNum", 0) or 0)
        if continuation_active and execution_num >= config.gates.max_stop_continuations:
            return {}
        if config.gates.max_stop_continuations == 0:
            return {}

        res = check_stop_gate(config, state, run_commands=True)
        if not res.ok:
            return {
                "decision": "continue",
                "reason": (
                    "[agent-forge Stop Gate] Verification did not pass. Fix the issues below "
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
