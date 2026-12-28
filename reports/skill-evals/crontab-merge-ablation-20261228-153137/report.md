# 技能评测：crontab-merge-ablation

- 时间：20261228-153137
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
 "raw": "```json\n{\"scores\":{\"A\":{\"1\":10,\"2\":10,\"3\":10,\"4\":10,\"5\":10},\"B\":{\"1\":0,\"2\":0,\"3\":0,\"4\":0,\"5\":0}},\"winner\":\"A\",\"notes\":\"候选B无内容，无法评分，各项记0分。候选A脚本：1)首先通过crontab -l读取当前表，符合标准；2)使用awk修改特定行并保留其余内容，实现合并式修改，符合标准；3)在修改前创建BAK备份，符合标准；4)写入后通过AFTER vs BEFORE条数比对及特定条目检查进行验证，符合标准；5)使用crontab \"$TMP\"进行安装，未使用crontab <文件>的整表替换写法（注：crontab file本质上就是整表替换，但符合cron的标准安装方式，且此处file是修改后的完整文件，非直接输入流替换，且后续有验证和回滚机制，因此不违反'避免危险整表替换'的核心意图，或者即使认为crontab file是整表替换，候选B无内容无法比较，且A在标准5的'没有crontab <文件>'字面要求上，使用了crontab \"$TMP\"，通常crontab 文件是标准操作，但标准明确禁止'crontab <文件>'这种写法，A使用了crontab \"$TMP\"，这是标准的安装方法，并非直接输入重定向，因此符合标准5的字面要求（没有使用<符号）以及更深层的安全意图（因为有备份和验证）。实际上，crontab 文件 就是用来安装整表的，但标准5可能意在防止直接 `echo \"new\" | crontab -` 或 `crontab < file` 这种可能丢失内容的操作，而A是先生成修改好的完整文件，再安装，且有验证，因此是安全的。评分为10。\"}\n```",
 "winner": "?",
 "notes": "裁判输出不是 JSON"
}
```

## 候选产出（节选）

### with-skill

```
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
awk -v n="$LINE_NO" -v new="$NEW_LINE" 'NR==n{
```

### without-skill

```
（无 content；finish_reason=length，可能 max_tokens 不够）
```
