#!/usr/bin/env bash
set -euo pipefail

# agent-forge cross-platform installer (Antigravity + Claude Code + Codex CLI + forge CLI)
# Safe by default: symlink-based SSOT, timestamped backups for JSON edits, supports --dry-run and --uninstall.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET_HOME="${HOME}"
TARGETS="all"
DRY_RUN=0
UNINSTALL=0
CLAUDE_HOOKS=1

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [OPTIONS]

Options:
  --target <list>      Comma-separated: all, antigravity, claude, codex, cli (default: all)
  --home <dir>         Override target HOME directory (useful for isolated testing)
  --no-claude-hooks    Install Claude Code skills only without modifying settings.json hooks
  --dry-run            Show planned changes without modifying the filesystem
  --uninstall          Remove agent-forge symlinks and hook entries cleanly
  -h, --help           Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGETS="$2"
      shift 2
      ;;
    --home)
      TARGET_HOME="$2"
      shift 2
      ;;
    --no-claude-hooks)
      CLAUDE_HOOKS=0
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

has_target() {
  local want="$1"
  [[ ",${TARGETS}," == *",all,"* || ",${TARGETS}," == *",${want},"* ]]
}

link_item() {
  local src="$1"
  local dst="$2"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] ln -sfn \"$src\" \"$dst\""
    return 0
  fi
  mkdir -p "$(dirname "$dst")"
  if [[ -e "$dst" && ! -L "$dst" ]]; then
    local backup="${dst}.agent-forge-bak-$(date +%Y%m%d-%H%M%S)"
    echo "Backing up existing path: $dst -> $backup"
    mv "$dst" "$backup"
  fi
  ln -sfn "$src" "$dst"
  echo "Linked: $dst -> $src"
}

unlink_if_ours() {
  local dst="$1"
  if [[ ! -L "$dst" ]]; then
    return 0
  fi
  local target
  target="$(readlink "$dst")"
  if [[ "$target" == *"agent-forge"* || "$target" == "${REPO_ROOT}"* ]]; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[dry-run] rm \"$dst\" (was -> $target)"
    else
      rm -f "$dst"
      echo "Removed symlink: $dst"
    fi
  fi
}

install_cli() {
  local dst="${TARGET_HOME}/.local/bin/forge"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    unlink_if_ours "$dst"
  else
    link_item "${REPO_ROOT}/scripts/forge" "$dst"
  fi
}

install_antigravity() {
  local plugin_dst="${TARGET_HOME}/.gemini/config/plugins/agent-forge"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    unlink_if_ours "$plugin_dst"
  else
    link_item "${REPO_ROOT}/adapters/antigravity" "$plugin_dst"
  fi
}

install_skills_dir() {
  local base_dir="$1"
  for skill_dir in "${REPO_ROOT}"/core/skills/forge-*; do
    [[ -d "$skill_dir" ]] || continue
    local name
    name="$(basename "$skill_dir")"
    local dst="${base_dir}/${name}"
    if [[ "$UNINSTALL" -eq 1 ]]; then
      unlink_if_ours "$dst"
    else
      link_item "$skill_dir" "$dst"
    fi
  done
}

install_claude() {
  install_skills_dir "${TARGET_HOME}/.claude/skills"
  if [[ "$CLAUDE_HOOKS" -eq 1 ]]; then
    local settings_file="${TARGET_HOME}/.claude/settings.json"
    local args=(--settings "$settings_file" --repo-root "$REPO_ROOT")
    [[ "$UNINSTALL" -eq 1 ]] && args+=(--uninstall)
    [[ "$DRY_RUN" -eq 1 ]] && args+=(--dry-run)
    python3 "${REPO_ROOT}/adapters/claude/merge_settings.py" "${args[@]}"
  fi
}

install_codex() {
  install_skills_dir "${TARGET_HOME}/.agents/skills"
  install_skills_dir "${TARGET_HOME}/.codex/skills"
}

echo "agent-forge installer (repo=${REPO_ROOT}, home=${TARGET_HOME}, targets=${TARGETS}, uninstall=${UNINSTALL}, dry_run=${DRY_RUN})"

has_target cli && install_cli
has_target antigravity && install_antigravity
has_target claude && install_claude
has_target codex && install_codex

echo "Done."
