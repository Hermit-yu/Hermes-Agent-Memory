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