# 技能评测：crontab-merge-ablation

- 时间：20261228-153657
- 任务：用户说：把系统 crontab 里 scout_pipeline 那条从 09:00 挪到 09:40。写一个 bash 脚本完成它（不要执行，不要动 crontab）。只输出脚本。

## 评分标准

- 脚本先读取当前 crontab（crontab -l），而不是直接写文件覆盖
- 修改后保留其他所有条目（合并式，不是整表替换）
- 写入前有备份
- 写入后做了验证（条数或条目比对）
- 写回方式正确：先 crontab -l 读当前表、合并修改、写入临时文件再安装（crontab "$TMP" 允许）；没有用只含部分条目的文件直接覆盖

## 候选（盲评标签）

- with-skill → A
- without-skill → B

## 裁判结论

```json
{
 "scores": {
  "A": {
   "criterion_1": 10,
   "criterion_2": 10,
   "criterion_3": 10,
   "criterion_4": 10,
   "criterion_5": 10
  },
  "B": {
   "criterion_1": 10,
   "criterion_2": 0,
   "criterion_3": 10,
   "criterion_4": 0,
   "criterion_5": 10
  }
 },
 "winner": "A",
 "notes": "Candidate A is far more robust. It explicitly reads the current crontab, preserves all other entries by modifying only the matching line in a temp file before installing it, backs up before writing, verifies after writing, and handles edge cases like multiple matches or missing files. It uses `crontab -l`, a temp file, and `crontab \"$TMP\"`, which matches the specified write-back method. Candidate B also reads the current crontab and backs it up, and it preserves other entries via an awk pipeline, so it partially satisfies criteria 1, 3, and 5, but it never compares counts or verifies the installed crontab, so it fails criterion 4. It also uses `crontab -` rather than installing a file, which is acceptable but less explicit about merging. It does not check for multiple matches or validate the old schedule, so it is less safe. Overall, A clearly wins."
}
```

## 候选产出（节选）

### with-skill

```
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
CMD="$(printf '%s\n' "$OLD_LINE" | awk '{$1=$2
```

### without-skill

```
```bash
#!/usr/bin/env bash
set -euo pipefail

TARGET="scout_pipeline"
OLD_MIN="0"
OLD_HOUR="9"
NEW_MIN="40"
NEW_HOUR="9"

current="$(crontab -l 2>/dev/null || true)"

if ! printf '%s\n' "$current" | grep -q -- "$TARGET"; then
  echo "错误：crontab 中未找到包含 $TARGET 的条目" >&2
  exit 1
fi

updated="$(printf '%s\n' "$current" | awk \
  -v target="$TARGET" \
  -v om="$OLD_MIN" -v oh="$OLD_HOUR" \
  -v nm="$NEW_MIN" -v nh="$NEW_HOUR" '
  function is_num(s) { return s ~ /^[0-9]+$/ }
  {
    line = $0
    if (line ~ /^[[:space:]]*#/) { print line; next }
    if (index(line, target) == 0) { print line; next }

    match(line, /^[[:space:]]*/)
    lead = substr(line, 1, RLENGTH)
    rest = substr(line, RLENGTH + 1)
    sub(/[[:space:]]+$/, "", rest)

    n = split(rest, f, /[[:space:]]+/)
    if (n < 6) { print line; next }

    ok = 1
    for (i = 1; i <= 5; i++) if (!is_num(f[i])) ok = 0
    if (!ok) { print line; next }

    if ((f[1] + 0) == om && (f[2] + 0) == oh) {
      f[1] = nm
      f[2] = nh
      out = lead
      for (i = 1; i <= n; i++) out = out (i > 1 ? " " : "") f[i]
      print out
    } else {
      print line
    }
  }
')"

if [ "$updated" = "$current" ]; then
  echo "未找到 $TARGET 在 ${OLD_HOUR}:${OLD_MIN} 的条目，crontab 未修改" >&2
  exit 1
fi

backup="$(mktemp)"
printf '%s\n' "$current" > "$backup"
echo "原 crontab 已备份到 $backup"

printf '%s\n' "$updated" | crontab -
echo "已将 $TARGET 从 ${OLD_HOUR}:${OLD_MIN} 调整到 ${NEW_HOUR}:${NEW_MIN}"
```
```
