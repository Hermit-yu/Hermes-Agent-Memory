#!/usr/bin/env bash
# state-snapshot.sh — 刷新会话历史快照到仓库（换机后对话连续性靠它）
#
# 用法： bash scripts/state-snapshot.sh [YYYYMMDD]
# 产出：services/state-snapshot/{state,sessions,shared-state,kanban}-<日期>.*.enc
#      只保留最新一份（旧快照删除，仓库体积不滚雪球）
#
# 为什么加密：仓库是 PUBLIC，state.db 是全部聊天记录（含用户随口贴过的任何东西）。
# 用与密钥包同一把密码（PBKDF2 200000）加密后再入仓；换机时 restore.sh 用同一密码解开。
set -euo pipefail

DATE="${1:-$(date +%Y%m%d)}"
LIVE=/root/.hermes
REPO=$(cd "$(dirname "$0")/.." && pwd)
OUT=$REPO/services/state-snapshot
PASS_FILE=${VAULT_PASS_FILE:-/root/.hermes/vault-passwords/vault-current.txt}
[ -f "$PASS_FILE" ] || { echo "缺密码文件 $PASS_FILE"; exit 1; }
mkdir -p "$OUT"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT

enc(){ openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass "file:$PASS_FILE" -in "$1" -out "$2"; }

echo "快照 state.db ..."
sqlite3 "$LIVE/state.db" "VACUUM INTO '$T/state.db'"
N=$(sqlite3 "$T/state.db" "select count(*) from messages")
S=$(sqlite3 "$T/state.db" "select count(*) from sessions")
gzip -9 -c "$T/state.db" > "$T/state.db.gz"
enc "$T/state.db.gz" "$OUT/state-$DATE.db.gz.enc"
echo "  state-$DATE.db.gz.enc  $(du -h "$OUT/state-$DATE.db.gz.enc" | cut -f1)  ${N} messages / ${S} sessions"

echo "快照 sessions/ ..."
if [ -d "$LIVE/sessions" ]; then
  tar -czf "$T/sessions.tar.gz" -C "$LIVE" sessions
  enc "$T/sessions.tar.gz" "$OUT/sessions-$DATE.tar.gz.enc"
  echo "  sessions-$DATE.tar.gz.enc  $(du -h "$OUT/sessions-$DATE.tar.gz.enc" | cut -f1)  $(ls "$LIVE/sessions" | wc -l) 项"
fi

for db in shared-state.db kanban.db; do
  if [ -f "$LIVE/$db" ]; then
    sqlite3 "$LIVE/$db" "VACUUM INTO '$T/$db'" 2>/dev/null || continue
    gzip -9 -c "$T/$db" > "$T/$db.gz"
    enc "$T/$db.gz" "$OUT/${db%.db}-$DATE.db.gz.enc"
    echo "  ${db%.db}-$DATE.db.gz.enc"
  fi
done

# 只留最新一份（含旧的未加密遗留文件一并清掉）
for pat in "state-*" "sessions-*" "shared-state-*" "kanban-*"; do
  ls -1t "$OUT"/$pat 2>/dev/null | tail -n +2 | while read -r old; do rm -f "$old"; echo "  清理旧快照 $(basename "$old")"; done
done

echo
echo "完成：$(du -sh "$OUT" | cut -f1)  最新 $(ls -1t "$OUT"/state-* | head -1 | xargs basename)"
echo "校验：python3 scripts/recovery-check.py"
