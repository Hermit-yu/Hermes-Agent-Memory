```bash
#!/usr/bin/env bash
# 把系统 crontab 里 scout_pipeline 从 09:00 挪到 09:40
# 合并式写入：写前备份 → 只改一行 → 装 → 自查（条数不降 / 新行在列 / 旧行消失）→ 失败回滚
set -euo pipefail

OLD_SCHED='0 9 * * *'
NEW_SCHED='40 9 * * *'
KEY='scout_pipeline'
REPO="${REPO:-/root/Hermes-Agent-Memory}"
STAMP=$(date +%Y%m%d-%H%M%S)
SCRATCH="${SCRATCH:-/root/.cache/crontab-ops}"
mkdir -p "$SCRATCH"
BAK="$SCRATCH/root-crontab-$STAMP.bak"
TMP=$(mktemp)
trap 'rm -f "$TMP" "$TMP.new"' EXIT

# 1) 读当前表（空表时 crontab -l 返回非 0，兜底）
crontab -l > "$TMP" 2>/dev/null || : > "$TMP"
cp "$TMP" "$BAK"
BEFORE=$(grep -cvE '^\s*(#|$)' "$TMP" || true)
echo "[1/6] 已备份 -> $BAK（当前有效条目 $BEFORE 条）"

# 2) 定位 scout_pipeline（必须恰好一条）
mapfile -t HITS < <(grep -nE "^[^#].*${KEY}" "$TMP" || true)
if [ "${#HITS[@]}" -ne 1 ]; then
  echo "FAIL: 匹配到 ${#HITS[@]} 条 ${KEY}，需人工确认：" >&2
  printf '  %s\n' "${HITS[@]:-}" >&2
  exit 1
fi
LINE_NO=${HITS[0]%%:*}
OLD_LINE=$(sed -n "${LINE_NO}p" "$TMP")
echo "[2/6] 命中第 ${LINE_NO} 行: $OLD_LINE"

# 3) 校验原行是 09:00，且引用的脚本存在（fail-closed）
case "$OLD_LINE" in
  "$OLD_SCHED"*) : ;;
  *) echo "FAIL: 该行不是 '$OLD_SCHED' 开头，实际: $OLD_LINE" >&2; exit 1 ;;
esac
SCRIPT=$(printf '%s\n' "$OLD_LINE" | awk '{print $6}')
case "$SCRIPT" in
  /*) [ -e "$SCRIPT" ] || { echo "FAIL: 引用的脚本不存在: $SCRIPT" >&2; exit 1; } ;;
  *)  echo "WARN: 命令非绝对路径，跳过存在性校验: $SCRIPT" ;;
esac

# 4) 只改这一行的时间字段
NEW_LINE="${OLD_LINE/#"$OLD_SCHED"/$NEW_SCHED}"
[ "$NEW_LINE" != "$OLD_LINE" ] || { echo "FAIL: 替换未生效" >&2; exit 1; }
awk -v n="$LINE_NO" -v new="$NEW_LINE" 'NR==n{print new; next}{print}' "$TMP" > "$TMP.new"
mv "$TMP.new" "$TMP"
echo "[3/6] 新行: $NEW_LINE"

# 5) 10 分钟网格冲突检查（只报告，不擅自改）
CONFLICT=$(awk -v s="$NEW_SCHED" '{ if ($1" "$2" "$3" "$4" "$5 == s) print NR": "$0 }' "$TMP")
if [ -n "$CONFLICT" ]; then
  echo "WARN: 09:40 已有其它任务，请人工确认是否撞车：" >&2
  printf '  %s\n' "$CONFLICT" >&2
fi

# 6) 安装 + 自查
crontab "$TMP"
AFTER=$(crontab -l 2>/dev/null | grep -cvE '^\s*(#|$)' || true)
echo "[4/6] 安装后有效条目 $AFTER 条（之前 $BEFORE 条）"
if [ "$AFTER" -lt "$BEFORE" ]; then
  echo "FAIL: 条目数变少，回滚" >&2; crontab "$BAK"; exit 1
fi
if ! crontab -l 2>/dev/null | grep -qxF "$NEW_LINE"; then
  echo "FAIL: 新行未出现在 crontab -l，回滚" >&2; crontab "$BAK"; exit 1
fi
if crontab -l 2>/dev/null | awk -v s="$OLD_SCHED" -v k="$KEY" '{ if ($1" "$2" "$3" "$4" "$5 == s && index($0,k)) print }' | grep -q .; then
  echo "FAIL: 旧 09:00 条目仍在，回滚" >&2; crontab "$BAK"; exit 1
fi
echo "[5/6] 自查通过：新行在列 / 旧行已消失 / 条数未降"

# 7) 同步 manifest 的 system_participants（若存在），否则提醒
MANIFEST=$(grep -rl --include='*.json' --include='*.yaml' --include='*.yml' --include='*.md' "$KEY" "$REPO" 2>/dev/null | head -1 || true)
if [ -n "$MANIFEST" ]; then
  cp "$MANIFEST" "$MANIFEST.bak-$STAMP"
  awk -v k="$KEY" '{ if (index($0,k)) gsub(/09:00/,"09:40"); print }' "$MANIFEST" > "$MANIFEST.new"
  mv "$MANIFEST.new" "$MANIFEST"
  echo "[6/6] 已同步 manifest: $MANIFEST（备份 $MANIFEST.bak-$STAMP）"
else
  echo "[6/6] WARN: 未找到含 $KEY 的 manifest，请手动把 system_participants 改成 09:40" >&2
fi

# 8) 网格检查（仓库检查器存在才跑）
if [ -f "$REPO/scripts/agent-text-lint/lint.py" ]; then
  python3 "$REPO/scripts/agent-text-lint/lint.py" --check cron_grid \
    || echo "WARN: cron_grid 检查未通过，请人工看" >&2
fi

echo "DONE: $KEY 已从 09:00 挪到 09:40"
```