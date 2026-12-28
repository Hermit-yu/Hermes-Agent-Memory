#!/usr/bin/env python3
"""kanban-brief-check — 校验九字段 brief（土豆姐 worker brief 九字段）。

九个字段：GOAL / SCOPE / CONTEXT / ACCEPTANCE / VERIFY / TIMEBOX / FORBIDDEN / REPORT / STANDING
每个都要有非空内容。缺字段 = 拒绝派活（worker 看不到聊天，猜不出来）。

用法：
  python3 scripts/kanban-brief-check.py <brief.md>
  python3 scripts/kanban-brief-check.py <brief.md> --json
退出码：0 全过；1 有缺/空字段。
"""
import json
import re
import sys

FIELDS = ["GOAL", "SCOPE", "CONTEXT", "ACCEPTANCE", "VERIFY", "TIMEBOX", "FORBIDDEN", "REPORT", "STANDING"]
MIN_CHARS = 4


def check(path):
    txt = open(path, encoding="utf-8").read()
    missing, empty = [], []
    for f in FIELDS:
        # 匹配 ## GOAL / ## GOAL（目标） / GOAL: 等写法
        m = re.search(rf"^#{{0,3}}\s*{f}\b.*$", txt, re.M | re.I)
        if not m:
            missing.append(f)
            continue
        body = txt[m.end():]
        nxt = re.search(r"^#{{1,3}}\s", body, re.M)
        if nxt:
            body = body[:nxt.start()]
        if len(re.sub(r"\s+", "", body)) < MIN_CHARS:
            empty.append(f)
    return missing, empty


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    path = args[0]
    missing, empty = check(path)
    ok = not missing and not empty
    if "--json" in sys.argv:
        print(json.dumps({"ok": ok, "missing": missing, "empty": empty}, ensure_ascii=False))
    else:
        if ok:
            print(f"✓ 九字段齐全：{path}")
        else:
            if missing:
                print("✗ 缺字段：" + "、".join(missing))
            if empty:
                print("✗ 内容为空：" + "、".join(empty))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
