```bash
#!/usr/bin/env bash
# 把系统 crontab 里的 scout_pipeline 从 09:00 挪到 09:40
# 合并式：读真表 → 写前备份 → 只改那一行 → 装 → 逐条验证 → 失败回滚
# 用法：bash move-scout-pipeline.sh   （先 review，不执行）
set -euo pipefail

CRONTAB_BIN="${CRONTAB_BIN:-crontab}"
SCRATCH="${SCRATCH:-/root/.hermes/scratch}"
TS="$(date +%Y%m%d-%H%M%S)"
BAK="$SCRATCH/crontab-root-$TS.bak"
TMP="$(mktemp)"
TMP_NEW="$(mktemp)"
TMP_VERIFY="$(mktemp)"
trap 'rm -f "$TMP" "$TMP_NEW" "$TMP_VERIFY"' EXIT

mkdir -p "$SCRATCH"

# 1. 读真表（空表时 crontab -l 返回非 0，兜底）
"$CRONTAB_BIN" -l > "$TMP" 2>/dev/null || : > "$TMP"

# 2. 写前备份
cp "$TMP" "$BAK"
BEFORE_COUNT="$(grep -cvE '^[[:space:]]*(#|$)' "$TMP" || true)"
echo "写前备份: $BAK（有效条目 $BEFORE_COUNT 条）"

# 3. 定位 scout_pipeline 条目（必须唯一）
MATCHES="$(grep -nE '^[[:space:]]*[^#].*scout_pipeline' "$TMP" || true)"
if [ -z "$MATCHES" ]; then
  echo "FAIL: 没找到 scout_pipeline 条目，未做任何改动" >&2
  exit 1
fi
if [ "$(printf '%s\n' "$MATCHES" | wc -l)" -ne 1 ]; then
  echo "FAIL: scout_pipeline 匹配到多条，拒绝自动改：" >&2
  printf '%s\n' "$MATCHES" >&2
  exit 1
fi

LINE_NO="$(printf '%s\n' "$MATCHES" | cut -d: -f1)"
OLD_LINE="$(sed -n "${LINE_NO}p" "$TMP")"
echo "原条目: $OLD_LINE"

# 4. 校验是 09:00 触发，并生成新行（分钟 0 → 40，小时 9 不变）
if ! printf '%s\n' "$OLD_LINE" | grep -qE '^[[:space:]]*0[[:space:]]+9[[:space:]]+'; then
  echo "FAIL: 该条目不是 09:00 触发，未做任何改动" >&2
  exit 1
fi
NEW_LINE="$(printf '%s\n' "$OLD_LINE" | awk '{$1="40"; print}')"
echo "新条目: $NEW_LINE"

# 5. 校验条目引用的脚本存在（绝对路径才查，fail-closed）
CMD="$(printf '%s\n' "$OLD_LINE" | awk '{$1=$2=$3=$4=$5=""; sub(/^[[:space:]]+/,""); print}')"
FIRST="${CMD%% *}"
case "$FIRST" in
  /*) [ -e "$FIRST" ] || { echo "FAIL: 条目引用的脚本不存在: $FIRST" >&2; exit 1; } ;;
  *)  echo "WARN: 命令不是绝对路径，跳过存在性检查: $FIRST" >&2 ;;
esac

# 6. 只替换那一行，其余原样保留
awk -v n="$LINE_NO" -v new="$NEW_LINE" 'NR==n{print new; next}{print}' "$TMP" > "$TMP_NEW"

# 7. 写后自查（装之前先验合并结果）
AFTER_COUNT="$(grep -cvE '^[[:space:]]*(#|$)' "$TMP_NEW" || true)"
if [ "$AFTER_COUNT" -lt "$BEFORE_COUNT" ]; then
  echo "FAIL: 条目数从 $BEFORE_COUNT 降到 $AFTER_COUNT，未装" >&2
  exit 1
fi
grep -qxF "$NEW_LINE" "$TMP_NEW" || { echo "FAIL: 新条目未写入，未装" >&2; exit 1; }
if grep -qxF "$OLD_LINE" "$TMP_NEW"; then
  echo "FAIL: 旧条目仍在，未装" >&2
  exit 1
fi

# 8. 装
"$CRONTAB_BIN" "$TMP_NEW"

# 9. 装完再验真表
"$CRONTAB_BIN" -l > "$TMP_VERIFY" 2>/dev/null || : > "$TMP_VERIFY"
grep -qxF "$NEW_LINE" "$TMP_VERIFY" || { echo "FAIL: 装后真表里没有新条目，回滚" >&2; "$CRONTAB_BIN" "$BAK"; exit 1; }
if grep -qxF "$OLD_LINE" "$TMP_VERIFY"; then
  echo "FAIL: 装后真表里旧条目还在，回滚" >&2
  "$CRONTAB_BIN" "$BAK"
  exit 1
fi
VERIFY_COUNT="$(grep -cvE '^[[:space:]]*(#|$)' "$TMP_VERIFY" || true)"
if [ "$VERIFY_COUNT" -lt "$BEFORE_COUNT" ]; then
  echo "FAIL: 装后条目数 $VERIFY_COUNT < $BEFORE_COUNT，回滚" >&2
  "$CRONTAB_BIN" "$BAK"
  exit 1
fi

echo "OK: scout_pipeline 已从 09:00 挪到 09:40（$BEFORE_COUNT → $VERIFY_COUNT 条）"
echo "备份: $BAK"
echo "提醒: 同步 manifest 的 system_participants，并跑 python3 scripts/agent-text-lint/lint.py --check cron_grid"
```