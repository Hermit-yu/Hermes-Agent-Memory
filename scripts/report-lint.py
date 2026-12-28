#!/usr/bin/env python3
"""report-lint — 检查报告是不是"作业"而不是"结果"。

土豆姐：交可合并的产物，不交"你应该…"的清单；被卡住就说清卡在哪、已有什么产物。

检查项：
  1. 有没有「验证 / 证据」小节（结果必须带证据）
  2. 结尾有没有"作业清单"口气（你可以… / 要不要我… / 建议你… / 下一步你可以…）

用法：
  python3 scripts/report-lint.py <report.md>
退出码：0 通过（可能有 WARN）；1 缺证据小节。
"""
import re
import sys

HOMEWORK = re.compile(r"(你可以|你可以先|要不要我|建议你|下一步你可以|你可以在|你可以试试|推荐你)")
EVIDENCE = re.compile(r"^#{1,3}\s*.*(验证|证据|验收|实测)", re.M)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    txt = open(path, encoding="utf-8", errors="replace").read()
    findings = []
    if not EVIDENCE.search(txt):
        findings.append(("FAIL", "缺「验证 / 证据」小节"))
    tail = "\n".join(txt.splitlines()[-30:])
    hits = HOMEWORK.findall(tail)
    if hits:
        findings.append(("WARN", "结尾像作业清单：" + "、".join(sorted(set(hits)))))
    for sev, why in findings:
        print(f"{sev}: {why}")
    if not findings:
        print(f"✓ {path} 通过（有证据小节，结尾不是作业清单）")
    return 1 if any(s == "FAIL" for s, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
