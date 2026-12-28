#!/usr/bin/env python3
"""Hindsight 记忆体检扫描（只读）。

用法：python3 memory_audit_scan.py [--old 25000] [--new 65535]
输出：total / 旧值断言 / 流水账 / 重复组 / 死项目 计数，以及 recall top1。
"""
import argparse
import collections
import re
import subprocess
import sys

ENV = '/data/hindsight/.env'


def env():
    d = {}
    for line in open(ENV):
        if '=' in line and not line.startswith('#'):
            k, v = line.strip().split('=', 1)
            d[k] = v.strip().strip('"').strip("'")
    return d


def q(sql):
    e = env()
    p = subprocess.run(
        ['docker', 'exec', '-e', f"PGPASSWORD={e.get('HINDSIGHT_DB_PASSWORD','')}", 'hindsight-db',
         'psql', '-U', e.get('HINDSIGHT_DB_USER', 'hindsight_user'),
         '-d', e.get('HINDSIGHT_DB_NAME', 'hindsight_db'), '-t', '-A', '-F', '\x1f', '-c', sql],
        capture_output=True, text=True)
    if p.returncode:
        print('ERR', p.stderr[:200], file=sys.stderr)
    return p.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--old', default='25000')
    ap.add_argument('--new', default='65535')
    a = ap.parse_args()

    rows = [l.split('\x1f', 1) for l in q('select fact_type, text from memory_units').splitlines() if '\x1f' in l]
    total = len(rows)
    stale = sum(1 for _, x in rows if a.old in x and a.new not in x)
    proc = sum(1 for _, x in rows if re.search(r'交付自验|验证结果', x))
    sha = sum(1 for _, x in rows if re.search(r'提交\s*[0-9a-f]{7}', x))
    dead = sum(1 for _, x in rows if re.search(r'云瞳|yuntong|橘猫|KPanel|honcho', x))
    pref = collections.defaultdict(list)
    for _, x in rows:
        pref[x[:26]].append(x)
    dupg = sum(1 for v in pref.values() if len(v) > 1)
    dupr = sum(len(v) for v in pref.values() if len(v) > 1)

    print(f'total={total} stale({a.old})={stale} proc={proc} sha={sha} dead_proj={dead} '
          f'dupe_groups={dupg} dupe_rows={dupr}')

    top = subprocess.run(['python3', '/root/.hermes/scripts/hindsight/recall.py', '记忆字符上限是多少'],
                         capture_output=True, text=True, cwd='/data/hindsight', timeout=180).stdout.splitlines()
    print('recall_top1=', (top[0] if top else 'NONE')[:120])
    if top and a.old in top[0]:
        print('⚠ 旧值仍排召回第一 → 必须删旧条，不能只靠更正条目')


if __name__ == '__main__':
    main()
