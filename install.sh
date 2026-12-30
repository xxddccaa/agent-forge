#!/usr/bin/env bash
set -euo pipefail

# agent-forge 纯 bash 零依赖安装脚本（不依赖 Python / Node，不修改 settings.json，不注入 Hook）
# 1. 自动将 skills/ 与 custom-skills/ 下的所有 Skill 软链到本机已安装的 Antigravity / Claude Code / Codex CLI。
# 2. 支持用户按需选择是否将 aforge-9-plain（去 AI 味表达规则）无损写入各 Agent 全局规则文件使其永久生效。

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLAIN_RULE_FILE="${REPO_ROOT}/skills/aforge-9-plain/references/always-on-rule.md"
RULE_START="<!-- agent-forge:aforge-plain:start -->"
RULE_END="<!-- agent-forge:aforge-plain:end -->"

TARGET_HOME="${HOME}"
TARGETS="auto"
DRY_RUN=0
UNINSTALL=0
STATUS_ONLY=0
LINT_DIR=""
WITH_PLAIN_RULE=0
REMOVE_PLAIN_RULE=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

将 `skills/` 与 `custom-skills/` 下的纯 Markdown Skill 软链到本机 AI 编程工具。
零 Python / Node 依赖，不改动任何 settings.json 或 Hook 配置。

Options:
  --target <list>      auto（默认：自动探测本机工具）、all、或逗号分隔：antigravity,claude,codex
  --with-plain-rule    同时将去 AI 味表达规则（aforge-9-plain）无损写入全局规则文件，使其永久生效
  --remove-plain-rule  仅移除全局规则文件中的去 AI 味区块（保留已挂载的 Skills 与你的原有规则）
  --dry-run            仅预览将执行的操作，不修改任何文件
  --status             检查当前挂载状态（验证技能软链指向本仓且完好 + 常驻表达规则是否已开启）
  --lint [dir]         只读检查目标项目 `.agent-forge/` 的时效性、状态头与断链（默认当前目录，不限制行数与大小）
  --uninstall          干净卸载所有指向本仓库的 Skill 软链并移除本仓库写入的常驻表达区块
  --home <dir>         覆盖目标 HOME 目录（仅用于隔离测试）
  -h, --help           显示帮助信息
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
    --with-plain-rule)
      WITH_PLAIN_RULE=1
      shift
      ;;
    --remove-plain-rule)
      REMOVE_PLAIN_RULE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --status)
      STATUS_ONLY=1
      shift
      ;;
    --lint)
      if [[ $# -ge 2 && "$2" != -* ]]; then
        LINT_DIR="$2"
        shift 2
      else
        LINT_DIR="."
        shift
      fi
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

# 无损移除目标全局规则文件中的 aforge-9-plain 标记区块（保留用户原有内容，同时清掉注入时补的那 1 行分隔空行）
strip_plain_rule_block() {
  local src_file="$1"
  local dst_file="$2"
  awk -v s="$RULE_START" -v e="$RULE_END" '
    $0 == s {
      if (n > 0 && lines[n] ~ /^[[:space:]]*$/) {
        n--
      }
      skip = 1
      next
    }
    $0 == e { skip = 0; next }
    !skip { lines[++n] = $0 }
    END {
      for (i = 1; i <= n; i++) print lines[i]
    }
  ' "$src_file" > "$dst_file"
}

remove_plain_rule_from_file() {
  local rule_file="$1"
  [[ -f "$rule_file" ]] || return 0
  if ! grep -Fq "$RULE_START" "$rule_file"; then
    return 0
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] 将从 \"$rule_file\" 移除 aforge-9-plain 常驻表达规则区块"
    return 0
  fi
  local tmp_file
  tmp_file="$(mktemp)"
  strip_plain_rule_block "$rule_file" "$tmp_file"

  if [[ -z "$(tr -d '[:space:]' < "$tmp_file")" ]]; then
    rm -f "$tmp_file" "$rule_file"
    echo "已移除常驻表达规则（文件为空已清理）: $rule_file"
  else
    mv "$tmp_file" "$rule_file"
    echo "已移除常驻表达规则（保留了你的原有规则）: $rule_file"
  fi
}

# 幂等写入 aforge-9-plain 标记区块到目标全局规则文件（首次改动前保留备份）
install_plain_rule_to_file() {
  local rule_file="$1"
  if [[ ! -f "$PLAIN_RULE_FILE" ]]; then
    echo "缺少常驻规则模板: $PLAIN_RULE_FILE" >&2
    return 1
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] 将向 \"$rule_file\" 写入 aforge-9-plain 永久表达规则区块（不影响已有内容）"
    return 0
  fi
  mkdir -p "$(dirname "$rule_file")"
  local tmp_file
  tmp_file="$(mktemp)"
  if [[ -f "$rule_file" ]]; then
    # 首次注入前备份一次用户原有规则文件
    if ! grep -Fq "$RULE_START" "$rule_file"; then
      cp -p "$rule_file" "${rule_file}.agent-forge-bak-$(date +%Y%m%d-%H%M%S)"
    fi
    strip_plain_rule_block "$rule_file" "$tmp_file"
    # 如果原有内容非空，补一个空行分隔
    if [[ -n "$(tr -d '[:space:]' < "$tmp_file")" ]]; then
      printf '\n' >> "$tmp_file"
    else
      : > "$tmp_file"
    fi
  fi
  {
    printf '%s\n' "$RULE_START"
    cat "$PLAIN_RULE_FILE"
    printf '%s\n' "$RULE_END"
  } >> "$tmp_file"
  mv "$tmp_file" "$rule_file"
  echo "已开启常驻去 AI 味表达规则: $rule_file"
}

file_mtime_epoch() {
  local path="$1"
  stat -c %Y "$path" 2>/dev/null || stat -f %m "$path" 2>/dev/null || echo 0
}

epoch_to_date() {
  local ts="$1"
  date -d "@${ts}" +%Y-%m-%d 2>/dev/null || date -r "$ts" +%Y-%m-%d 2>/dev/null || echo "unknown"
}

# 只读体检目标项目的 .agent-forge/（仅查时效性、状态头与引用一致性，绝不限制行数或字节大小）
lint_project_memory() {
  local raw_dir="$1"
  if [[ ! -d "$raw_dir" ]]; then
    echo "目标目录不存在: $raw_dir" >&2
    return 1
  fi
  local project_dir
  project_dir="$(cd "$raw_dir" && pwd)"
  local af_dir="${project_dir}/.agent-forge"
  if [[ ! -d "$af_dir" ]]; then
    echo "未发现 .agent-forge/ 目录: ${project_dir}"
    return 0
  fi

  local now_ts warns=0 infos=0
  now_ts="$(date +%s)"
  echo "agent-forge 记忆体检 (project=${project_dir})"
  echo "检查口径：仅核查时效性、状态头与断链，不限制文档行数与大小"

  # 1. decisions/*.md 状态头检查
  if [[ -d "${af_dir}/decisions" ]]; then
    local dfile
    for dfile in "${af_dir}/decisions"/*.md; do
      [[ -f "$dfile" ]] || continue
      if ! head -n 12 "$dfile" | grep -qiE '^[[:space:]]*([-*][[:space:]]+)?(\*\*)?Status(\*\*)?[[:space:]]*[:：][[:space:]]*(Active|Accepted|Superseded|Proposed|Deprecated)'; then
        echo "  [WARN] 缺少有效 Status 头 (Active/Accepted/Superseded/Proposed/Deprecated): .agent-forge/decisions/$(basename "$dfile")"
        warns=$((warns + 1))
      fi
    done
  fi

  # 2. changes/active/ 僵尸目录检查（目录内最新文件超过 7 天未更新）
  if [[ -d "${af_dir}/changes/active" ]]; then
    local cdir latest_ts f f_ts age_days
    for cdir in "${af_dir}/changes/active"/*; do
      [[ -d "$cdir" ]] || continue
      latest_ts="$(file_mtime_epoch "$cdir")"
      while IFS= read -r f; do
        f_ts="$(file_mtime_epoch "$f")"
        if [[ "$f_ts" -gt "$latest_ts" ]]; then
          latest_ts="$f_ts"
        fi
      done < <(find "$cdir" -type f 2>/dev/null)
      age_days=$(( (now_ts - latest_ts) / 86400 ))
      if [[ "$age_days" -ge 7 ]]; then
        echo "  [WARN] 进行中改动目录已 ${age_days} 天未更新（最后更新 $(epoch_to_date "$latest_ts")），请核对是否已完工待归档: .agent-forge/changes/active/$(basename "$cdir")"
        warns=$((warns + 1))
      else
        echo "  [INFO] 在途改动目录（${age_days} 天前更新）: .agent-forge/changes/active/$(basename "$cdir")"
        infos=$((infos + 1))
      fi
    done
  fi

  # 3. 核心文档更新时间总览 & 过期草稿提醒（例如 TODO.md 含未勾选旧项）
  local state_ts=0
  if [[ -f "${af_dir}/STATE.md" ]]; then
    state_ts="$(file_mtime_epoch "${af_dir}/STATE.md")"
  fi

  echo "  [INFO] 核心记忆文件最近更新时间："
  local core_rel core_abs core_ts
  for core_rel in "AGENTS.md" ".agent-forge/STATE.md" ".agent-forge/ENVIRONMENTS.md" ".agent-forge/constitution.md" ".agent-forge/specs/architecture.md" ".agent-forge/specs/data-model.md" ".agent-forge/TODO.md"; do
    core_abs="${project_dir}/${core_rel}"
    if [[ -f "$core_abs" ]]; then
      core_ts="$(file_mtime_epoch "$core_abs")"
      echo "         - ${core_rel}: $(epoch_to_date "$core_ts")"
    fi
  done

  if [[ -f "${af_dir}/TODO.md" ]]; then
    local todo_ts todo_open todo_age
    todo_ts="$(file_mtime_epoch "${af_dir}/TODO.md")"
    todo_open="$(grep -cE '^[[:space:]]*-[[:space:]]*\[[[:space:]]\]' "${af_dir}/TODO.md" || true)"
    todo_age=$(( (now_ts - todo_ts) / 86400 ))
    if [[ "$todo_open" -gt 0 && ( "$todo_age" -ge 7 || ( "$state_ts" -gt 0 && $(( (state_ts - todo_ts) / 86400 )) -ge 3 ) ) ]]; then
      echo "  [WARN] .agent-forge/TODO.md 仍有 ${todo_open} 条未勾选 [ ] 且最后更新于 $(epoch_to_date "$todo_ts")，请核对是否已过时或已完成未销项"
      warns=$((warns + 1))
    fi
  fi

  if [[ "$state_ts" -gt 0 && -d "${af_dir}/specs" ]]; then
    local sfile s_ts lag_days s_rel
    while IFS= read -r sfile; do
      s_ts="$(file_mtime_epoch "$sfile")"
      lag_days=$(( (state_ts - s_ts) / 86400 ))
      if [[ "$lag_days" -ge 7 ]]; then
        s_rel="${sfile#${project_dir}/}"
        echo "  [INFO] ${s_rel} 最后更新于 $(epoch_to_date "$s_ts")（落后 STATE.md ${lag_days} 天），请按需核对是否仍与现状一致"
        infos=$((infos + 1))
      fi
    done < <(find "${af_dir}/specs" -type f -name '*.md' 2>/dev/null | sort)
  fi

  # 4. 内部文档路径断链检查（扫描 AGENTS.md / STATE.md / ENVIRONMENTS.md 中显式引用的 .agent-forge/ 或 docs/ 文件）
  local scan_rel scan_abs ref_path clean_ref
  for scan_rel in "AGENTS.md" ".agent-forge/STATE.md" ".agent-forge/ENVIRONMENTS.md"; do
    scan_abs="${project_dir}/${scan_rel}"
    [[ -f "$scan_abs" ]] || continue
    while IFS= read -r ref_path; do
      [[ -n "$ref_path" ]] || continue
      clean_ref="${ref_path#./}"
      # Skip template placeholders or wildcard globs
      if [[ "$clean_ref" == *"<"* || "$clean_ref" == *"*"* || "$clean_ref" == *"{"* ]]; then
        continue
      fi
      if [[ ! -e "${project_dir}/${clean_ref}" ]]; then
        echo "  [WARN] ${scan_rel} 引用了不存在的路径: ${clean_ref}"
        warns=$((warns + 1))
      fi
    done < <(grep -oE '(\.agent-forge|docs)/[^[:space:]`"'\''<>()\[\]{}，。；：、|]+(\.md|\.html|\.toml)' "$scan_abs" 2>/dev/null | sort -u)
  done

  if [[ "$warns" -gt 0 ]]; then
    echo "体检结果：发现 ${warns} 项需核对的时效/一致性告警（另有 ${infos} 条提示）。"
    return 1
  fi
  echo "体检结果：OK（0 项告警，${infos} 条提示）。"
  return 0
}

check_status_for_dir() {
  local label="$1"
  local dst_base="$2"
  local rule_file="$3"
  local broken=0
  local other=0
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
        if [[ ! -f "${dst}/SKILL.md" ]]; then
          broken=$((broken + 1))
          echo "  [BROKEN] ${dst} -> $(readlink "$dst")"
        elif ! is_our_symlink "$dst"; then
          other=$((other + 1))
          echo "  [OTHER]  ${dst} -> $(readlink "$dst") (非当前仓库: ${REPO_ROOT})"
        else
          installed=$((installed + 1))
        fi
      fi
    done
  done

  local rule_state="未开启"
  if [[ -n "$rule_file" && -f "$rule_file" ]] && grep -Fq "$RULE_START" "$rule_file"; then
    rule_state="永久生效 ($rule_file)"
  fi

  local rule_suffix=""
  if [[ -n "$rule_file" ]]; then
    rule_suffix=" | 常驻去AI味: ${rule_state}"
  fi

  if [[ "$broken" -gt 0 || "$other" -gt 0 ]]; then
    echo "${label} (${dst_base}): ${installed}/${total} 指向本仓, ${broken} 断链, ${other} 指向其他路径${rule_suffix}"
    return 1
  elif [[ "$installed" -eq "$total" && "$total" -gt 0 ]]; then
    echo "${label} (${dst_base}): OK (${installed}/${total} 全部生效)${rule_suffix}"
    return 0
  else
    echo "${label} (${dst_base}): 未完整挂载 (${installed}/${total})${rule_suffix}"
    return 0
  fi
}

if [[ -n "$LINT_DIR" ]]; then
  lint_project_memory "$LINT_DIR"
  exit $?
fi

if [[ "$STATUS_ONLY" -eq 1 ]]; then
  echo "agent-forge 挂载状态检查 (repo=${REPO_ROOT}, home=${TARGET_HOME})"
  rc=0
  check_status_for_dir "Antigravity" "${TARGET_HOME}/.gemini/config/skills" "${TARGET_HOME}/.gemini/config/AGENTS.md" || rc=1
  check_status_for_dir "Claude Code" "${TARGET_HOME}/.claude/skills" "${TARGET_HOME}/.claude/CLAUDE.md" || rc=1
  check_status_for_dir "Codex (.agents)" "${TARGET_HOME}/.agents/skills" "" || rc=1
  check_status_for_dir "Codex (.codex)" "${TARGET_HOME}/.codex/skills" "${TARGET_HOME}/.codex/AGENTS.md" || rc=1
  exit "$rc"
fi

RESOLVED="$(resolve_targets)"
if [[ -z "$RESOLVED" ]]; then
  if [[ "$UNINSTALL" -eq 1 || "$REMOVE_PLAIN_RULE" -eq 1 ]]; then
    RESOLVED="antigravity,claude,codex"
  else
    echo "未自动探测到 Antigravity / Claude Code / Codex 目录。"
    echo "如需强制为全部三端创建软链，请运行: ./install.sh --target all"
    exit 1
  fi
fi

# 仅移除常驻去 AI 味规则的模式
if [[ "$REMOVE_PLAIN_RULE" -eq 1 && "$UNINSTALL" -eq 0 ]]; then
  echo "agent-forge 移除常驻表达规则 (targets=${RESOLVED}, dry_run=${DRY_RUN})"
  has_resolved_target "$RESOLVED" "antigravity" && remove_plain_rule_from_file "${TARGET_HOME}/.gemini/config/AGENTS.md"
  has_resolved_target "$RESOLVED" "claude" && remove_plain_rule_from_file "${TARGET_HOME}/.claude/CLAUDE.md"
  has_resolved_target "$RESOLVED" "codex" && remove_plain_rule_from_file "${TARGET_HOME}/.codex/AGENTS.md"
  echo "完成。"
  exit 0
fi

echo "agent-forge 安装器 (repo=${REPO_ROOT}, targets=${RESOLVED}, with_plain_rule=${WITH_PLAIN_RULE}, uninstall=${UNINSTALL}, dry_run=${DRY_RUN})"

if has_resolved_target "$RESOLVED" "antigravity"; then
  sync_skills_to_dir "${TARGET_HOME}/.gemini/config/skills"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    remove_plain_rule_from_file "${TARGET_HOME}/.gemini/config/AGENTS.md"
  elif [[ "$WITH_PLAIN_RULE" -eq 1 ]]; then
    install_plain_rule_to_file "${TARGET_HOME}/.gemini/config/AGENTS.md"
  fi
fi

if has_resolved_target "$RESOLVED" "claude"; then
  sync_skills_to_dir "${TARGET_HOME}/.claude/skills"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    remove_plain_rule_from_file "${TARGET_HOME}/.claude/CLAUDE.md"
  elif [[ "$WITH_PLAIN_RULE" -eq 1 ]]; then
    install_plain_rule_to_file "${TARGET_HOME}/.claude/CLAUDE.md"
  fi
fi

if has_resolved_target "$RESOLVED" "codex"; then
  sync_skills_to_dir "${TARGET_HOME}/.agents/skills"
  sync_skills_to_dir "${TARGET_HOME}/.codex/skills"
  if [[ "$UNINSTALL" -eq 1 ]]; then
    remove_plain_rule_from_file "${TARGET_HOME}/.codex/AGENTS.md"
  elif [[ "$WITH_PLAIN_RULE" -eq 1 ]]; then
    install_plain_rule_to_file "${TARGET_HOME}/.codex/AGENTS.md"
  fi
fi

echo "完成。"
