#!/usr/bin/env python3
"""agent-text-lint 周检 watchdog（cron 10:20 周一）：绿色静默，FAIL 才播报。

- 跑全套 lint（manifest/d3/dead_links/memory/skill_catalog/cron_grid/service_persistence）
- 顺带 --selftest 确认工具自身没坏
- 任一 FAIL 或 selftest 不通过 → 输出大白话告警（cron 投递）；全绿 → 无输出（静默）
"""
import json
import subprocess
import sys

LINT = '/root/Hermes-Agent-Memory/scripts/agent-text-lint/lint.py'


def main():
    problems = []

    r = subprocess.run([sys.executable, LINT, '--json'], capture_output=True, text=True, timeout=600)
    try:
        rep = json.loads(r.stdout)
        # lint --json 是扁平 dict：{check_name: [findings...]}
        recognized = False
        if isinstance(rep, dict):
            for cname, findings in rep.items():
                if not isinstance(findings, list):
                    continue
                recognized = True
                for f in findings:
                    if isinstance(f, dict) and f.get('severity') == 'FAIL':
                        problems.append(f"{cname}: {f.get('ref') or ''} {f.get('detail') or f.get('hint') or f.get('message') or ''}".strip())
        if not problems and not recognized:
            problems.append('lint.py --json 输出形状未识别，请人工检查：' + r.stdout[:200])
    except Exception as e:
        problems.append(f'lint.py 没跑通或 JSON 解析失败：{e}; 输出前 300 字：{r.stdout[:300]}')

    st = subprocess.run([sys.executable, LINT, '--selftest'], capture_output=True, text=True, timeout=300)
    if st.returncode != 0:
        problems.append('selftest 未通过（工具自检坏了，检查 fixtures/ 是否被误删）')

    if not problems:
        return  # 全绿 → 静默
    print('⚠️ 代理文本周检发现 FAIL（每周一 10:20 自动跑，平时静默）：')
    for p in problems[:20]:
        print(' -', p)
    print('明细：python3 ' + LINT + ' （exit 1=有 FAIL，2=仅 WARN）')


if __name__ == '__main__':
    main()
