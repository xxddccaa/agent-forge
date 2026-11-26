#!/usr/bin/env bash
set -euo pipefail

# agent-forge 跨端安装脚本（默认 Skill 优先，零 Hook 侵入；支持自动挂载 core/skills 与 custom/skills）
# 支持：Antigravity、Claude Code、Codex CLI 及可选的 `aforge` 命令行工具。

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

默认只挂载 `core/skills/` 与 `custom/skills/` 下的纯 Skill 到 Antigravity、Claude Code、
Codex CLI 以及可选的 `aforge` 命令，不会注入任何生命周期 Hook（除非显式传入 `--with-hooks`）。

Options:
  --target <list>   逗号分隔：all, antigravity, claude, codex, cli（默认: all）
  --home <dir>      覆盖目标 HOME 目录（便于隔离测试）
  --with-hooks      同时挂载可选的生命周期 Hook（Antigravity 插件 + Claude settings.json 自动备份合并）
  --dry-run         仅预览将执行的软链与配置改动，不实际写入文件
  --uninstall       干净卸载所有由 agent-forge 创建的软链与 Hook 配置
  -h, --help        显示帮助信息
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

is_our_symlink() {
  local dst="$1"
  [[ -L "$dst" ]] || return 1
  local target
  target="$(readlink "$dst")"
  [[ "$target" == "${REPO_ROOT}/"* || "$target" == *"agent-forge"* ]]
}

unlink_if_ours() {
  local dst="$1"
  if ! is_our_symlink "$dst"; then
    return 0
  fi
  local target
  target="$(readlink "$dst")"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] rm \"$dst\" (was -> $target)"
  else
    rm -f "$dst"
    echo "Removed symlink: $dst"
  fi
}

# Sync a source skills folder (`core/skills` or `custom/skills`) into target `base_dir`.
link_skills_from_source() {
  local src_base="$1"
  local dst_base="$2"
  [[ -d "$src_base" ]] || return 0
  for skill_dir in "${src_base}"/*; do
    [[ -d "$skill_dir" && -f "${skill_dir}/SKILL.md" ]] || continue
    local name
    name="$(basename "$skill_dir")"
    link_item "$skill_dir" "${dst_base}/${name}"
  done
}

# Clean up any symlink under `dst_base` owned by this repo whose source skill no longer exists (or on uninstall).
cleanup_skills_dir() {
  local dst_base="$1"
  local mode="$2" # uninstall | sync_all | sync_custom_only
  [[ -d "$dst_base" ]] || return 0
  for existing in "${dst_base}"/*; do
    is_our_symlink "$existing" || continue
    local name
    name="$(basename "$existing")"
    if [[ "$mode" == "uninstall" ]]; then
      unlink_if_ours "$existing"
    elif [[ "$mode" == "sync_custom_only" ]]; then
      if [[ ! -f "${REPO_ROOT}/custom/skills/${name}/SKILL.md" ]]; then
        unlink_if_ours "$existing"
      fi
    else
      if [[ ! -f "${REPO_ROOT}/core/skills/${name}/SKILL.md" && ! -f "${REPO_ROOT}/custom/skills/${name}/SKILL.md" ]]; then
        unlink_if_ours "$existing"
      fi
    fi
  done
}

install_skills_dir() {
  local base_dir="$1"
  local action="${2:-install}"
  if [[ "$action" == "uninstall" ]]; then
    cleanup_skills_dir "$base_dir" "uninstall"
    return 0
  fi
  cleanup_skills_dir "$base_dir" "sync_all"
  link_skills_from_source "${REPO_ROOT}/core/skills" "$base_dir"
  link_skills_from_source "${REPO_ROOT}/custom/skills" "$base_dir"
}

install_cli() {
  local dst="${TARGET_HOME}/.local/bin/aforge"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    unlink_if_ours "$dst"
  else
    link_item "${REPO_ROOT}/scripts/aforge" "$dst"
  fi
}

install_antigravity() {
  local plugin_dst="${TARGET_HOME}/.gemini/config/plugins/agent-forge"
  local skills_base="${TARGET_HOME}/.gemini/config/skills"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    unlink_if_ours "$plugin_dst"
    cleanup_skills_dir "$skills_base" "uninstall"
  elif [[ "$WITH_HOOKS" -eq 1 ]]; then
    # 插件本身已软链 core/skills；这里移除独立 core 软链避免重复，同时保留 custom/skills 挂载。
    cleanup_skills_dir "$skills_base" "sync_custom_only"
    link_skills_from_source "${REPO_ROOT}/custom/skills" "$skills_base"
    link_item "${REPO_ROOT}/adapters/antigravity" "$plugin_dst"
  else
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
