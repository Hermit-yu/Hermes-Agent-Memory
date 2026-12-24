#!/bin/bash
# hermes-memory-sync.sh — 活侧 /root/.hermes 全量镜像到记忆仓库
#
# 用法： hermes-memory-sync.sh [--check] [commit message]
#   --check  只预演（rsync --dry-run / cmp 对比），不写文件、不提交、不推送
#
# 镜像类别（活侧 → 仓库）：
#   memories/        → hermes-vps/memory/
#   SOUL.md          → hermes-vps/SOUL.md、hermes-vps/SOUL.core.md、SOUL.md
#   skills/          → skills/            （排除 .hub/.locks/.curator/.usage 等运行时状态）
#   scripts/*.sh     → scripts/           （只增改，不删仓库独有工具）
#   cron/jobs.json   → hermes-vps/cron/
#   mistake-ledger/  → hermes-vps/mistake-ledger/
#   hooks-gates/     → hermes-vps/hooks-gates/
#   dual-review/     → hermes-vps/dual-review/
#   config.yaml      → hermes-vps/config.yaml.example（脱敏）
# 绝不镜像：state.db*、sessions/、logs/、cache/、tools/、installs/、profiles/*/state.db、
#           auth.json、.env、gateway*、kanban.db*、_archive/、state-snapshots/
#
# 护栏：D3 命中即中止；无变更不提交；不 force-push；rebase 冲突中止。
# 2026-12-25：从「只同步 memories+SOUL」扩到九类；脚本自身改用临时文件+mv 原子替换
#             （旧写法 cp 覆盖正在执行的脚本会让 bash 读到半截，01:29 实测崩过一次）。
set -euo pipefail

MODE=apply
if [ "${1:-}" = "--check" ]; then MODE=check; shift; fi
MSG="${1:-chore(ziyan): hermes mirror sync $(date +'%Y-%m-%d %H:%M %Z')}"

LIVE=/root/.hermes
REPO=/root/Hermes-Agent-Memory
DEST=$REPO/hermes-vps
LOG=$LIVE/logs/memory-sync.log
DRY=""; [ "$MODE" = check ] && DRY="--dry-run"
CHANGES=""

log(){ echo "[$(date +'%F %T')] $*" | tee -a "$LOG"; }
# 任何一步失败都留痕（旧版静默中断，日志只写到一半就没了）
trap 'rc=$?; log "ERROR 第 $LINENO 行失败 rc=$rc（已中止，未提交）"; exit $rc' ERR
mkdir -p "$(dirname "$LOG")"

# sync_dir <label> <src> <dst> [excludes...]
sync_dir(){
  local label=$1 src=$2 dst=$3; shift 3
  if [ ! -d "$src" ]; then log "SKIP $label（活侧缺 $src）"; return 0; fi
  mkdir -p "$dst"
  local args=(-a --delete --itemize-changes $DRY)
  local e
  for e in "$@"; do args+=(--exclude="$e"); done
  local out; out=$(rsync "${args[@]}" "$src/" "$dst/" || true)
  local n; n=$(printf '%s\n' "$out" | grep -cE '^[<>ch*]' || true)
  if [ "$n" -gt 0 ]; then
    CHANGES="$CHANGES
  $label: $n 项"
    log "SYNC $label: $n 项变化"
  else
    log "OK   $label 无变化"
  fi
}

# ---- 1. 记忆 ----
sync_dir "memories" "$LIVE/memories/" "$DEST/memory/" \
  '*.lock' '*.db' '*.db-wal' '*.db-shm' '*.bak*'

# ---- 2. 人格（母本 SOUL.master.md 不在写入列表）----
if [ -f "$LIVE/SOUL.md" ]; then
  for t in "$DEST/SOUL.md" "$DEST/SOUL.core.md" "$REPO/SOUL.md"; do
    if [ "$MODE" = check ]; then
      cmp -s "$LIVE/SOUL.md" "$t" || { CHANGES="$CHANGES
  SOUL: $(basename "$t")"; log "DIFF SOUL -> $t"; }
    else
      cp -f "$LIVE/SOUL.md" "$t.tmp.$$" && mv -f "$t.tmp.$$" "$t"
    fi
  done
  [ "$MODE" = apply ] && log "COPY_OK SOUL（master 保留）"
fi

# ---- 3. 技能（排除运行时状态）----
sync_dir "skills" "$LIVE/skills/" "$REPO/skills/" \
  '.hub/' '.locks/' 'cache/' '__pycache__/' '.curator_ledger.jsonl' '.curator_state' '.usage.json' '*.lock'

# ---- 4. 脚本（只增改，不删仓库独有工具；原子替换避免覆盖正在执行的自身）----
if [ -d "$LIVE/scripts" ]; then
  mkdir -p "$REPO/scripts"
  for f in "$LIVE/scripts"/*.sh; do
    [ -e "$f" ] || continue
    b=$(basename "$f")
    if [ "$MODE" = check ]; then
      cmp -s "$f" "$REPO/scripts/$b" || { CHANGES="$CHANGES
  scripts/$b"; log "DIFF scripts/$b"; }
    else
      cp -f "$f" "$REPO/scripts/$b.tmp.$$" && mv -f "$REPO/scripts/$b.tmp.$$" "$REPO/scripts/$b"
    fi
  done
  # hindsight 四件套（gate/ingest/health/recall）在子目录里，必须单独镜像，否则仓库漏掉
  if [ -d "$LIVE/scripts/hindsight" ]; then
    mkdir -p "$REPO/scripts/hindsight"
    for f in "$LIVE/scripts/hindsight"/*.py; do
      [ -e "$f" ] || continue
      b=$(basename "$f")
      if [ "$MODE" = check ]; then
        cmp -s "$f" "$REPO/scripts/hindsight/$b" || { CHANGES="$CHANGES
  scripts/hindsight/$b"; log "DIFF scripts/hindsight/$b"; }
      else
        cp -f "$f" "$REPO/scripts/hindsight/$b.tmp.$$" && mv -f "$REPO/scripts/hindsight/$b.tmp.$$" "$REPO/scripts/hindsight/$b"
      fi
    done
  fi
  log "SYNC scripts 完成"
fi

# ---- 5. cron 定义 ----
if [ -f "$LIVE/cron/jobs.json" ]; then
  mkdir -p "$DEST/cron"
  if [ "$MODE" = check ]; then
    cmp -s "$LIVE/cron/jobs.json" "$DEST/cron/jobs.json" || { CHANGES="$CHANGES
  cron/jobs.json"; log "DIFF cron/jobs.json"; }
  else
    cp -f "$LIVE/cron/jobs.json" "$DEST/cron/jobs.json.tmp.$$" && mv -f "$DEST/cron/jobs.json.tmp.$$" "$DEST/cron/jobs.json"
    log "COPY_OK cron/jobs.json"
  fi
fi

# ---- 6/7/8. 账本、治理钩子、双模型裁判 ----
sync_dir "mistake-ledger" "$LIVE/mistake-ledger/" "$DEST/mistake-ledger/" '__pycache__/'
sync_dir "hooks-gates"    "$LIVE/hooks-gates/"    "$DEST/hooks-gates/"    '__pycache__/'
sync_dir "dual-review"    "$LIVE/dual-review/"    "$DEST/dual-review/"    '__pycache__/' 'evidence-*/' '*.log'

# ---- 9. 配置脱敏示例 ----
if [ -f "$LIVE/config.yaml" ]; then
  if [ "$MODE" = apply ]; then
    python3 "$REPO/scripts/sanitize-config.py" "$LIVE/config.yaml" "$DEST/config.yaml.example" >/dev/null
    log "COPY_OK config.yaml.example（已脱敏）"
  else
    log "CHECK config.yaml → config.yaml.example（预演不写）"
  fi
fi

# ---- 9.5 会话历史快照（超过 30 天自动刷新，VACUUM+gzip，只留最新一份）----
SNAPF=$(ls -1t "$REPO"/services/state-snapshot/state-*.db.gz.enc 2>/dev/null | head -1 || true)
if [ -z "$SNAPF" ] || [ $(( ( $(date +%s) - $(stat -c %Y "$SNAPF") ) / 86400 )) -ge 30 ]; then
  if [ "$MODE" = apply ]; then
    bash "$REPO/scripts/state-snapshot.sh" 2>&1 | tail -3 | sed 's/^/  /' | tee -a "$LOG"
    CHANGES="$CHANGES
  会话快照: 已刷新"
  else
    log "CHECK 会话快照超 30 天，apply 时会刷新"
  fi
else
  log "OK   会话快照 $(( ( $(date +%s) - $(stat -c %Y "$SNAPF") ) / 86400 )) 天内"
fi

if [ "$MODE" = check ]; then
  printf '%b\n' "${CHANGES:-  无变化}"
  log "CHECK_DONE 预演结束（未写文件）"
  exit 0
fi

# ---- 10. D3 敏感串拦截（扫 git 跟踪文件）----
cd "$REPO"
PAT='sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BEGIN [A-Z ]*PRIVATE KEY|xox[baprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN OPENSSH PRIVATE KEY-----'
ALLOWLIST=$(python3 -c "
import json
try:
    m = json.load(open('$REPO/scripts/agent-text-lint/manifest.json'))
    for p in m.get('d3', {}).get('allowlist', []):
        print(p)
except Exception:
    pass" 2>/dev/null || true)
git add -A >/dev/null 2>&1 || true
HITS=$(git grep -lE "$PAT" -- . 2>/dev/null || true)
FAILHITS=""
if [ -n "$HITS" ]; then
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    if printf '%s\n' "$ALLOWLIST" | grep -qxF "$f"; then
      log "D3 allowlist hit（已知误报，跳过）: $f"
    else
      FAILHITS="$FAILHITS $f"
    fi
  done <<< "$HITS"
fi
if [ -n "$FAILHITS" ]; then
  log "ABORT: 检测到疑似 D3 敏感串（非 allowlist），已中止，文件保留待人工审查：$FAILHITS"
  exit 2
fi
log "SCAN_OK 无敏感串（或仅 allowlist 误报）"

# ---- 11. 幂等提交 + push ----
if git diff --cached --quiet; then
  log "NO_CHANGE 无需提交"
  exit 0
fi
BR=$(git rev-parse --abbrev-ref HEAD)
git -c user.name="ziyan-vps" -c user.email="hermit-yu@users.noreply.github.com" \
    commit -m "$MSG" >> "$LOG" 2>&1
if ! git pull --rebase --autostash origin "$BR" >> "$LOG" 2>&1; then
  log "REBASE_CONFLICT 需人工处理，已停止（未 push）"
  git rebase --abort 2>/dev/null || true
  exit 3
fi
git push origin "$BR" >> "$LOG" 2>&1
log "PUSH_OK $(git rev-parse --short HEAD)"
