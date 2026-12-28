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