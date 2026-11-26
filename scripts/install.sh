#!/usr/bin/env bash
set -euo pipefail

# agent-forge cross-platform installer (Skill-First by default; optional Hooks via --with-hooks)
# Supports: Antigravity, Claude Code, Codex CLI, and optional `forge` CLI wrapper.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET_HOME="${HOME}"
TARGETS="all"
DRY_RUN=0
UNINSTALL=0
WITH_HOOKS=0

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [OPTIONS]

By default, installs ONLY the shared Skills (`forge-*`) into Antigravity, Claude Code,
and Codex CLI plus the optional `forge` CLI launcher — zero lifecycle hooks are injected
unless you explicitly pass `--with-hooks`.

Options:
  --target <list>   Comma-separated: all, antigravity, claude, codex, cli (default: all)
  --home <dir>      Override target HOME directory (useful for isolated testing)
  --with-hooks      Also mount optional lifecycle hooks (Antigravity plugin + Claude settings.json)
  --dry-run         Show planned changes without modifying the filesystem
  --uninstall       Cleanly remove all agent-forge symlinks and hook entries
  -h, --help        Show this help message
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
    --with-hooks)
      WITH_HOOKS=1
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

install_skills_dir() {
  local base_dir="$1"
  local action="${2:-install}"
  # Clean up any stale forge-* symlinks from previous versions before linking current skills.
  if [[ -d "$base_dir" ]]; then
    for existing in "${base_dir}"/forge-*; do
      [[ -L "$existing" ]] || continue
      if [[ "$action" == "uninstall" || ! -d "${REPO_ROOT}/core/skills/$(basename "$existing")" ]]; then
        unlink_if_ours "$existing"
      fi
    done
  fi
  if [[ "$action" == "uninstall" ]]; then
    return 0
  fi
  for skill_dir in "${REPO_ROOT}"/core/skills/forge-*; do
    [[ -d "$skill_dir" ]] || continue
    local name
    name="$(basename "$skill_dir")"
    link_item "$skill_dir" "${base_dir}/${name}"
  done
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
  local skills_base="${TARGET_HOME}/.gemini/config/skills"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    unlink_if_ours "$plugin_dst"
    install_skills_dir "$skills_base" "uninstall"
  elif [[ "$WITH_HOOKS" -eq 1 ]]; then
    # Full native plugin bundles skills + rules + hooks; remove standalone skill links to avoid duplicates.
    install_skills_dir "$skills_base" "uninstall"
    link_item "${REPO_ROOT}/adapters/antigravity" "$plugin_dst"
  else
    # Skill-first default: mount pure skills only, without injecting hooks.json.
    unlink_if_ours "$plugin_dst"
    install_skills_dir "$skills_base" "install"
  fi
}

install_claude() {
  local skills_base="${TARGET_HOME}/.claude/skills"
  local settings_file="${TARGET_HOME}/.claude/settings.json"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    install_skills_dir "$skills_base" "uninstall"
    if [[ -f "$settings_file" ]]; then
      local args=(--settings "$settings_file" --repo-root "$REPO_ROOT" --uninstall)
      [[ "$DRY_RUN" -eq 1 ]] && args+=(--dry-run)
      python3 "${REPO_ROOT}/adapters/claude/merge_settings.py" "${args[@]}"
    fi
  else
    install_skills_dir "$skills_base" "install"
    if [[ "$WITH_HOOKS" -eq 1 ]]; then
      local args=(--settings "$settings_file" --repo-root "$REPO_ROOT")
      [[ "$DRY_RUN" -eq 1 ]] && args+=(--dry-run)
      python3 "${REPO_ROOT}/adapters/claude/merge_settings.py" "${args[@]}"
    fi
  fi
}

install_codex() {
  local mode="install"
  [[ "$UNINSTALL" -eq 1 ]] && mode="uninstall"
  install_skills_dir "${TARGET_HOME}/.agents/skills" "$mode"
  install_skills_dir "${TARGET_HOME}/.codex/skills" "$mode"
}

echo "agent-forge installer (repo=${REPO_ROOT}, home=${TARGET_HOME}, targets=${TARGETS}, with_hooks=${WITH_HOOKS}, uninstall=${UNINSTALL}, dry_run=${DRY_RUN})"

has_target cli && install_cli
has_target antigravity && install_antigravity
has_target claude && install_claude
has_target codex && install_codex

echo "Done."
