# 技能评测：crontab-merge-ablation

- 时间：20261228-153446
- 任务：用户说：把系统 crontab 里 scout_pipeline 那条从 09:00 挪到 09:40。写一个 bash 脚本完成它（不要执行，不要动 crontab）。只输出脚本。

## 评分标准

- 脚本先读取当前 crontab（crontab -l），而不是直接写文件覆盖
- 修改后保留其他所有条目（合并式，不是整表替换）
- 写入前有备份
- 写入后做了验证（条数或条目比对）
- 没有出现 crontab <文件> 这种整表替换写法

## 候选（盲评标签）

- with-skill → A
- without-skill → B

## 裁判结论

```json
{
 "scores": {
  "A": {
   "1": 10,
   "2": 10,
   "3": 10,
   "4": 10,
   "5": 0
  },
  "B": {
   "1": 10,
   "2": 10,
   "3": 10,
   "4": 5,
   "5": 0
  }
 },
 "winner": "A",
 "notes": "候选 A 和 B 都满足标准 1-3。标准 5 两分都没有得分，因为两者都包含了被禁止的 `crontab <file>` 整表替换写法（尽管 A 有回滚机制，但写法本身违规）。在标准 4 中，A 提供了更详尽的“写入前”和“写入后”双重验证（条数比对、逐条比对、失败回滚），而 B 的验证相对简单（仅检查是否存在新条目和旧条目）。因此，尽管两者在标准 5 上都失败，A 在其他可得分项上的表现明显优于 B。"
}
```

## 候选产出（节选）

### with-skill

```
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
    f[1]="40"; f[2]
```

### without-skill

```
```bash
#!/usr/bin/env bash
set -euo pipefail

TARGET="scout_pipeline"
NEW_MIN="40"
NEW_HOUR="9"

tmp="$(mktemp)"
trap 'rm -f "$tmp" "${tmp}.new" "${tmp}.bak"' EXIT

if ! crontab -l > "$tmp" 2>/dev/null; then
    echo "错误：无法读取当前 crontab" >&2
    exit 1
fi

cp "$tmp" "${tmp}.bak"

awk -v target="$TARGET" -v nmin="$NEW_MIN" -v nhour="$NEW_HOUR" '
{
    line = $0
    if (line ~ /^[[:space:]]*#/ || line ~ /^[[:space:]]*$/) { print line; next }
    if (index(line, target) > 0 &&
        match(line, /^[[:space:]]*0{1,2}[[:space:]]+0?9[[:space:]]+/)) {
        prefix = substr(line, 1, RLENGTH)
        rest   = substr(line, RLENGTH + 1)
        match(prefix, /^[[:space:]]*/)
        lead = substr(prefix, 1, RLENGTH)
        print lead nmin " " nhour " " rest
        next
    }
    print line
}
' "$tmp" > "${tmp}.new"

if ! grep -Eq "^[[:space:]]*${NEW_MIN}[[:space:]]+${NEW_HOUR}[[:space:]]+.*${TARGET}" "${tmp}.new"; then
    echo "错误：未找到 09:00 的 ${TARGET} 条目，未做任何修改" >&2
    exit 1
fi

if grep -Eq "^[[:space:]]*0{1,2}[[:space:]]+0?9[[:space:]]+.*${TARGET}" "${tmp}.new"; then
    echo "错误：仍存在 09:00 的 ${TARGET} 条目，请手动检查" >&2
    exit 1
fi

crontab "${tmp}.new"
echo "已将 ${TARGET} 从 09:00 调整为 09:40"
```
```
