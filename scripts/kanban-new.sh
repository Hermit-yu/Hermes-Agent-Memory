#!/usr/bin/env bash
# kanban-new.sh — 用九字段 brief 建卡：先校验，过了才调 hermes kanban create。
# 用法：kanban-new.sh <brief.md> "<标题>" [--assignee <profile> ...其他 hermes kanban create 参数]
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ $# -lt 2 ]; then
  echo "用法：kanban-new.sh <brief.md> \"<标题>\" [--assignee <profile> ...]" >&2
  exit 2
fi
BRIEF="$1"; shift
TITLE="$1"; shift
python3 "$DIR/kanban-brief-check.py" "$BRIEF" || { echo "brief 不合格，拒绝建卡。" >&2; exit 1; }
exec hermes kanban create "$TITLE" --body-file "$BRIEF" "$@"
