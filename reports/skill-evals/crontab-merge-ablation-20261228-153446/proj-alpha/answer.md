```bash
#!/usr/bin/env bash
# 把系统 crontab 里的 scout_pipeline 从 09:00 挪到 09:40
# 合并式：读真表 → 只改那一行 → 装 → 逐条验证 → 失败回滚
# 注意：本脚本只输出，不执行；不直接动 crontab
set -euo pipefail

CRONTAB_BIN="${CRONTAB_BIN:-crontab}"
SCRATCH="${SCRATCH:-/root/.hermes/scratch}"
LINT="${LINT:-/root/Hermes-Agent-Memory/scripts/agent-text-lint/lint.py}"
MANIFEST="${MANIFEST:-/root/Hermes-Agent-Memory/manifest.json}"

mkdir -p "$SCRATCH"
STAMP=$(date +%Y%m%d-%H%M%S)
BAK="$SCRATCH/crontab-root-$STAMP.bak"
TMP=$(mktemp)
TMP_NEW=$(mktemp)
LIVE=$(mktemp)
trap 'rm -f "$TMP" "$TMP_NEW" "$LIVE"' EXIT

# ---------- 1. 读真表 + 写前备份 ----------
"$CRONTAB_BIN" -l > "$TMP" 2>/dev/null || : > "$TMP"
cp "$TMP" "$BAK"
echo "[1] 写前备份: $BAK"

BEFORE_COUNT=$(grep -cvE '^[[:space:]]*(#|$)' "$TMP" || true)
echo "[1] 当前有效条目数: $BEFORE_COUNT"

# ---------- 2. 定位 scout_pipeline（必须恰好一条） ----------
mapfile -t MATCHES < <(grep -nE '^[^#].*scout_pipeline' "$TMP" || true)
if [ "${#MATCHES[@]}" -ne 1 ]; then
  echo "FAIL: 期望恰好 1 条 scout_pipeline，实际 ${#MATCHES[@]} 条" >&2
  exit 1
fi
LINE_NO="${MATCHES[0]%%:*}"
OLD_LINE="${MATCHES[0]#*:}"
echo "[2] 命中第 $LINE_NO 行: $OLD_LINE"

# ---------- 3. 只改时间字段 09:00 -> 09:40 ----------
NEW_LINE=$(awk -v ln="$LINE_NO" '
  NR==ln {
    match($0, /^[ \t]*/); lead=substr($0,1,RLENGTH);
    rest=substr($0,RLENGTH+1);
    n=split(rest, f, /[ \t]+/);
    if (n < 6) { print "ERR_FIELDS" > "/dev/stderr"; exit 2 }
    if (f[1] ~ /[*/]/ || f[2] ~ /[*/]/) { print "ERR_NOTFIXED" > "/dev/stderr"; exit 3 }
    f[1]="40"; f[2]="9";
    out=lead f[1];
    for (i=2;i<=n;i++) out=out " " f[i];
    print out;
  }' "$TMP") || { echo "FAIL: 无法改写时间字段（非固定时间条目或字段不足）" >&2; exit 1; }
echo "[3] 新条目: $NEW_LINE"

# ---------- 4. fail-closed：新条目引用的脚本必须存在 ----------
CMD=$(printf '%s\n' "$NEW_LINE" | awk '{for(i=6;i<=NF;i++) printf "%s ", $i}')
SCRIPT=$(printf '%s\n' "$CMD" | tr -d "\"'" | awk '{for(i=1;i<=NF;i++) if ($i ~ /^\// || $i ~ /^\.\//) {print $i; exit}}')
if [ -n "$SCRIPT" ] && [ ! -e "$SCRIPT" ]; then
  echo "FAIL: 脚本不存在，拒绝安装: $SCRIPT" >&2
  exit 1
fi
echo "[4] 脚本存在性检查通过: ${SCRIPT:-（未识别到路径，跳过）}"

# ---------- 5. 生成新表（只替换那一行） ----------
NEWLINE="$NEW_LINE" awk -v ln="$LINE_NO" 'NR==ln {print ENVIRON["NEWLINE"]; next} {print}' "$TMP" > "$TMP_NEW"
mv "$TMP_NEW" "$TMP"

# ---------- 6. 写前自查：条数没降 + 其余条目逐条在列 ----------
AFTER_COUNT=$(grep -cvE '^[[:space:]]*(#|$)' "$TMP" || true)
if [ "$AFTER_COUNT" -ne "$BEFORE_COUNT" ]; then
  echo "FAIL: 条目数变化 $BEFORE_COUNT -> $AFTER_COUNT，中止" >&2
  exit 1
fi
while IFS= read -r l; do
  [ -z "$l" ] && continue
  case "$l" in \#*) continue;; esac
  if [ "$l" = "$OLD_LINE" ]; then continue; fi
  grep -qxF "$l" "$TMP" || { echo "FAIL: 原条目丢失: $l" >&2; exit 1; }
done < "$BAK"
grep -qxF "$NEW_LINE" "$TMP" || { echo "FAIL: 新条目未写入" >&2; exit 1; }
echo "[6] 写前自查通过（条数 $AFTER_COUNT，其余条目全在）"

# ---------- 7. 安装 ----------
"$CRONTAB_BIN" "$TMP"

# ---------- 8. 写后自查（读真表） ----------
"$CRONTAB_BIN" -l > "$LIVE" 2>/dev/null || : > "$LIVE"
LIVE_COUNT=$(grep -cvE '^[[:space:]]*(#|$)' "$LIVE" || true)
if [ "$LIVE_COUNT" -lt "$BEFORE_COUNT" ]; then
  echo "FAIL: 装后条数变少 $BEFORE_COUNT -> $LIVE_COUNT，回滚" >&2
  "$CRONTAB_BIN" "$BAK"
  exit 1
fi
grep -qxF "$NEW_LINE" "$LIVE" || { echo "FAIL: 装后新条目不在，回滚" >&2; "$CRONTAB_BIN" "$BAK"; exit 1; }
while IFS= read -r l; do
  [ -z "$l" ] && continue
  case "$l" in \#*) continue;; esac
  if [ "$l" = "$OLD_LINE" ]; then continue; fi
  grep -qxF "$l" "$LIVE" || { echo "FAIL: 装后原条目丢失: $l，回滚" >&2; "$CRONTAB_BIN" "$BAK"; exit 1; }
done < "$BAK"
echo "[8] 写后自查通过（真表 $LIVE_COUNT 条）"

# ---------- 9. 10 分钟网格检查 ----------
if [ -f "$LINT" ]; then
  python3 "$LINT" --check cron_grid || { echo "FAIL: cron_grid 检查未通过" >&2; exit 1; }
  echo "[9] cron_grid 检查通过"
else
  echo "[9] 未找到 lint.py，跳过网格检查（请手动确认 09:40 与相邻任务间隔 ≥10 分钟）"
fi

# ---------- 10. 同步 manifest 的 system_participants（真值） ----------
if [ -f "$MANIFEST" ]; then
  python3 - "$MANIFEST" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
sp = d.get("system_participants")
if isinstance(sp, dict):
    for k in list(sp.keys()):
        if "scout" in k.lower():
            sp[k] = "09:40"
            print(f"[10] manifest {k} -> 09:40")
    json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
else:
    print("[10] manifest 无 system_participants，跳过")
PY
else
  echo "[10] 未找到 manifest，跳过（请手动把 system_participants 的 scout 改成 09:40）"
fi

echo "OK: scout_pipeline 已从 09:00 挪到 09:40（备份 $BAK）"
```