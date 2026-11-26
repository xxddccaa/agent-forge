#!/usr/bin/env bash
set -euo pipefail

# agent-forge 纯 bash 零依赖安装脚本（不依赖 Python / Node，不修改 settings.json，不注入 Hook）
# 自动将 skills/ 与 custom-skills/ 下的所有 Skill 软链到本机已安装的 Antigravity / Claude Code / Codex CLI。

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

TARGET_HOME="${HOME}"
TARGETS="auto"
DRY_RUN=0
UNINSTALL=0
STATUS_ONLY=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

将 `skills/` 与 `custom-skills/` 下的纯 Markdown Skill 软链到本机 AI 编程工具。
零 Python / Node 依赖，不改动任何 settings.json 或 Hook 配置。

Options:
  --target <list>   auto（默认：自动探测本机已安装的工具）、all、或逗号分隔：antigravity,claude,codex
  --dry-run         仅预览将创建的软链，不修改任何文件
  --status          检查当前挂载状态（验证所有技能软链是否完好、有无断链）
  --uninstall       干净卸载所有指向本仓库的 Skill 软链（绝不动你的其他 Skill）
  --home <dir>      覆盖目标 HOME 目录（仅用于隔离测试）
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
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --status)
      STATUS_ONLY=1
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
      echo "未知参数: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

detect_antigravity() {
  [[ -d "${TARGET_HOME}/.gemini" ]] || command -v agy >/dev/null 2>&1
}

detect_claude() {
  [[ -d "${TARGET_HOME}/.claude" ]] || command -v claude >/dev/null 2>&1
}

detect_codex() {
  [[ -d "${TARGET_HOME}/.codex" || -d "${TARGET_HOME}/.agents" ]] || command -v codex >/dev/null 2>&1
}

resolve_targets() {
  if [[ "$TARGETS" == "all" ]]; then
    echo "antigravity,claude,codex"
    return 0
  fi
  if [[ "$TARGETS" != "auto" ]]; then
    echo "$TARGETS"
    return 0
  fi
  local found=()
  detect_antigravity && found+=("antigravity")
  detect_claude && found+=("claude")
  detect_codex && found+=("codex")
  if [[ "${#found[@]}" -eq 0 ]]; then
    echo ""
    return 0
  fi
  local IFS=","
  echo "${found[*]}"
}

has_resolved_target() {
  local resolved="$1"
  local want="$2"
  [[ ",${resolved}," == *",${want},"* ]]
}

is_our_symlink() {
  local dst="$1"
  [[ -L "$dst" ]] || return 1
  local target
  target="$(readlink "$dst")"
  [[ "$target" == "${REPO_ROOT}/"* ]]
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
    echo "备份已有路径: $dst -> $backup"
    mv "$dst" "$backup"
  fi
  ln -sfn "$src" "$dst"
  echo "已挂载: $dst -> $src"
}

unlink_if_ours() {
  local dst="$1"
  if ! is_our_symlink "$dst"; then
    return 0
  fi
  local target
  target="$(readlink "$dst")"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] rm \"$dst\" (原指向 -> $target)"
  else
    rm -f "$dst"
    echo "已卸载: $dst"
  fi
}

cleanup_stale_links() {
  local dst_base="$1"
  local mode="$2" # uninstall | sync
  [[ -d "$dst_base" ]] || return 0
  for existing in "${dst_base}"/*; do
    is_our_symlink "$existing" || continue
    local name
    name="$(basename "$existing")"
    if [[ "$mode" == "uninstall" ]]; then
      unlink_if_ours "$existing"
    else
      if [[ ! -f "${REPO_ROOT}/skills/${name}/SKILL.md" && ! -f "${REPO_ROOT}/custom-skills/${name}/SKILL.md" ]]; then
        unlink_if_ours "$existing"
      fi
    fi
  done
}

sync_skills_to_dir() {
  local dst_base="$1"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    cleanup_stale_links "$dst_base" "uninstall"
    return 0
  fi
  cleanup_stale_links "$dst_base" "sync"
  for src_base in "${REPO_ROOT}/skills" "${REPO_ROOT}/custom-skills"; do
    [[ -d "$src_base" ]] || continue
    for skill_dir in "${src_base}"/*; do
      [[ -d "$skill_dir" && -f "${skill_dir}/SKILL.md" ]] || continue
      local name
      name="$(basename "$skill_dir")"
      link_item "$skill_dir" "${dst_base}/${name}"
    done
  done
}

check_status_for_dir() {
  local label="$1"
  local dst_base="$2"
  local broken=0
  local installed=0
  local total=0

  for src_base in "${REPO_ROOT}/skills" "${REPO_ROOT}/custom-skills"; do
    [[ -d "$src_base" ]] || continue
    for skill_dir in "${src_base}"/*; do
      [[ -d "$skill_dir" && -f "${skill_dir}/SKILL.md" ]] || continue
      total=$((total + 1))
      local name
      name="$(basename "$skill_dir")"
      local dst="${dst_base}/${name}"
      if [[ -L "$dst" ]]; then
        if [[ -f "${dst}/SKILL.md" ]]; then
          installed=$((installed + 1))
        else
          broken=$((broken + 1))
          echo "  [BROKEN] ${dst} -> $(readlink "$dst")"
        fi
      fi
    done
  done

  if [[ "$broken" -gt 0 ]]; then
    echo "${label} (${dst_base}): ${installed}/${total} 正常, ${broken} 断链"
    return 1
  elif [[ "$installed" -eq "$total" && "$total" -gt 0 ]]; then
    echo "${label} (${dst_base}): OK (${installed}/${total} 全部生效)"
    return 0
  else
    echo "${label} (${dst_base}): 未完整挂载 (${installed}/${total})"
    return 0
  fi
}

if [[ "$STATUS_ONLY" -eq 1 ]]; then
  echo "agent-forge 挂载状态检查 (repo=${REPO_ROOT}, home=${TARGET_HOME})"
  rc=0
  check_status_for_dir "Antigravity" "${TARGET_HOME}/.gemini/config/skills" || rc=1
  check_status_for_dir "Claude Code" "${TARGET_HOME}/.claude/skills" || rc=1
  check_status_for_dir "Codex (.agents)" "${TARGET_HOME}/.agents/skills" || rc=1
  check_status_for_dir "Codex (.codex)" "${TARGET_HOME}/.codex/skills" || rc=1
  exit "$rc"
fi

RESOLVED="$(resolve_targets)"
if [[ -z "$RESOLVED" ]]; then
  if [[ "$UNINSTALL" -eq 1 ]]; then
    RESOLVED="antigravity,claude,codex"
  else
    echo "未自动探测到 Antigravity / Claude Code / Codex 目录。"
    echo "如需强制为全部三端创建软链，请运行: ./install.sh --target all"
    exit 1
  fi
fi

echo "agent-forge 安装器 (repo=${REPO_ROOT}, targets=${RESOLVED}, uninstall=${UNINSTALL}, dry_run=${DRY_RUN})"

if has_resolved_target "$RESOLVED" "antigravity"; then
  sync_skills_to_dir "${TARGET_HOME}/.gemini/config/skills"
fi
if has_resolved_target "$RESOLVED" "claude"; then
  sync_skills_to_dir "${TARGET_HOME}/.claude/skills"
fi
if has_resolved_target "$RESOLVED" "codex"; then
  sync_skills_to_dir "${TARGET_HOME}/.agents/skills"
  sync_skills_to_dir "${TARGET_HOME}/.codex/skills"
fi

echo "完成。"
