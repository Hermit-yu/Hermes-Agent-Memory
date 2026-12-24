#!/bin/bash
# hermes-memory-sync.sh — 把 Hermes 运行时记忆与核心 SOUL 同步到 Hermes-Agent-Memory
# 完整人格母本 hermes-vps/SOUL.master.md 由权威仓库维护，本脚本绝不覆盖。
# 护栏：D3 命中即中止；无变更不提交；不 force-push；rebase 冲突中止。
set -euo pipefail

SRC_MEM="/root/.hermes/memories/"
SRC_SOUL_CORE="/root/.hermes/SOUL.md"
REPO="/root/Hermes-Agent-Memory"
DEST="$REPO/hermes-vps"
LOG="/root/.hermes/logs/memory-sync.log"
MSG="${1:-chore(ziyan): hermes memory backup $(date +'%Y-%m-%d %H:%M %Z')}"

log(){ echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"; }

mkdir -p "$(dirname "$LOG")" "$DEST/memory"

# 1. 同步运行时记忆（排除备份、锁和数据库）。
rsync -a --delete \
  --exclude='*.bak*' --exclude='*.lock' --exclude='*.db' --exclude='*.db-wal' --exclude='*.db-shm' \
  "$SRC_MEM" "$DEST/memory/"

# 2. 同步核心运行人格与旧流程兼容镜像；母本不在写入列表中。
[ -f "$SRC_SOUL_CORE" ] && cp -f "$SRC_SOUL_CORE" "$DEST/SOUL.core.md"
[ -f "$SRC_SOUL_CORE" ] && cp -f "$SRC_SOUL_CORE" "$DEST/SOUL.md"
log "COPY_OK -> $DEST (memory + core SOUL; master preserved)"

# 3. D3 敏感串拦截（命中即中止；allowlist=已知误报，来源 scripts/agent-text-lint/manifest.json）。
# 2026-12-24 修正：命中文件不再 rm（旧行为会删掉合法测试 fixture），改为保留+中止+人工审查。
cd "$REPO"
PAT='sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BEGIN [A-Z ]*PRIVATE KEY|xox[baprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN OPENSSH PRIVATE KEY-----'
ALLOWLIST=$(python3 -c "
import json
try:
    m = json.load(open('/root/Hermes-Agent-Memory/scripts/agent-text-lint/manifest.json'))
    for p in m.get('d3', {}).get('allowlist', []):
        print(p)
except Exception:
    pass" 2>/dev/null || true)
HITS=$(grep -rlE "$PAT" hermes-vps/ 2>/dev/null || true)
FAILHITS=""
if [ -n "$HITS" ]; then
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    if printf '%s\n' "$ALLOWLIST" | grep -qxF "$f"; then
      log "D3 allowlist hit (已知误报，跳过): $f"
    else
      FAILHITS="$FAILHITS $f"
    fi
  done <<< "$HITS"
fi
if [ -n "$FAILHITS" ]; then
  log "ABORT: 检测到疑似 D3 敏感串（非 allowlist 文件），已中止 push，文件保留待人工审查：$FAILHITS"
  exit 2
fi
log "SCAN_OK 无敏感串（或仅 allowlist 误报）"

# 4. 幂等提交。
git add -A hermes-vps/
if git diff --cached --quiet; then
  log "NO_CHANGE 无需提交"
  exit 0
fi

# 5. pull --rebase 后 push。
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
