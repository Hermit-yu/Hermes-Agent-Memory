#!/usr/bin/env python3
"""记忆体检落实：按阶段删除 Hindsight 里的过期/重复/流水账条目。

用法：
  python3 cleanup.py p0      [--dry-run]
  python3 cleanup.py dedupe  [--dry-run]
  python3 cleanup.py logs    [--dry-run]
  python3 cleanup.py dead    [--dry-run]

每次 apply 前把要删的整行追加到 backup-<phase>.jsonl（可回滚）。
"""
import difflib
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

ENV = {}
for line in open('/data/hindsight/.env'):
    if '=' in line and not line.startswith('#'):
        k, v = line.strip().split('=', 1)
        ENV[k] = v.strip().strip('"').strip("'")

OUT_DIR = '/root/Hermes-Agent-Memory/reports/memory-cleanup-20261228'
PSQL = ['docker', 'exec', '-e', f"PGPASSWORD={ENV.get('HINDSIGHT_DB_PASSWORD','')}",
        'hindsight-db', 'psql', '-U', ENV.get('HINDSIGHT_DB_USER', 'hindsight_user'),
        '-d', ENV.get('HINDSIGHT_DB_NAME', 'hindsight_db'), '-t', '-A', '-F', '\x1f']


def q(sql):
    p = subprocess.run(PSQL + ['-c', sql], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(p.stderr[:500])
    return p.stdout


def load():
    out = q("select id, fact_type, coalesce(document_id,''), coalesce(created_at::text,''), "
            "replace(replace(coalesce(text,''),E'\\n',' '),E'\\t',' ') from memory_units order by created_at")
    rows = []
    for line in out.splitlines():
        if '\x1f' in line:
            p = line.split('\x1f')
            rows.append(dict(id=p[0], type=p[1], doc=p[2], ts=p[3], text=p[4]))
    return rows


# ---------- 各阶段的选择器 ----------

def pick_p0(rows):
    """过期断言：25000 旧上限、11:00 cron、6 个 profile 的过程描述、prompt_suggestions 默认 true。"""
    pats = [
        (r'25000', lambda t: '25000' in t and '65535' not in t and ('上限' in t or 'memory_char_limit' in t or '均适用' in t)),
        (r'11:00.*1722e4088637|1722e4088637.*11:00', lambda t: '11:00' in t and '1722e4088637' in t and '只运行' in t),
        (r'6 个 profile 过程描述', lambda t: '6 个 profile' in t and ('SOUL.md' in t or '路由 description' in t or 'hermes profile create' in t)),
        (r'prompt_suggestions 默认 true', lambda t: 'prompt_suggestions' in t and '默认 true' in t and 'false' not in t),
    ]
    ids, why = [], {}
    for r in rows:
        for name, fn in pats:
            if fn(r['text']):
                ids.append(r['id'])
                why[r['id']] = name
                break
    return ids, why


def _norm(s):
    return ''.join(ch for ch in s if ch.isalnum() or '\u4e00' <= ch <= '\u9fff')


def pick_dedupe(rows):
    """同一事实被写成多份：按规范化前缀分组，组内相似度 >=0.7 的留最长一条。"""
    groups = defaultdict(list)
    for r in rows:
        groups[_norm(r['text'])[:14]].append(r)
    ids, why = [], {}
    for k, v in groups.items():
        if len(v) < 2:
            continue
        v = sorted(v, key=lambda r: len(r['text']), reverse=True)
        keep = v[0]
        for r in v[1:]:
            ratio = difflib.SequenceMatcher(None, _norm(keep['text']), _norm(r['text'])).ratio()
            if ratio >= 0.7:
                ids.append(r['id'])
                why[r['id']] = f'dupe of {keep["id"][:8]} r={ratio:.2f}'
    return ids, why


LOG_PAT = re.compile(r'(交付自验|验证结果|check\.sh|go test|提交\s*[0-9a-f]{7}|HTTPS\s*200|全量 go test)')


def pick_logs(rows):
    """任务流水账：过程记录、一次性状态。"""
    ids, why = [], {}
    for r in rows:
        t = r['text']
        if LOG_PAT.search(t) and not re.search(r'(规则|必须|禁止|一律|不要|坑|教训|根因)', t[:40]):
            ids.append(r['id'])
            why[r['id']] = 'log'
    return ids, why


def pick_dead(rows):
    """已下线项目的运维细节（复用 gate 的 DEAD_PROJ / TOMB_MARK 判定）。"""
    sys.path.insert(0, '/root/.hermes/scripts/hindsight')
    from gate import DEAD_PROJ, TOMB_MARK
    ids, why = [], {}
    for r in rows:
        t = r['text']
        if DEAD_PROJ.search(t) and not TOMB_MARK.search(t):
            ids.append(r['id'])
            why[r['id']] = 'dead'
    return ids, why


PICKERS = {'p0': pick_p0, 'dedupe': pick_dedupe, 'logs': pick_logs, 'dead': pick_dead}


def main():
    phase = sys.argv[1]
    dry = '--dry-run' in sys.argv
    rows = load()
    ids, why = PICKERS[phase](rows)
    print(f'[{phase}] 待删 {len(ids)} 条 / 库总 {len(rows)}')
    by = defaultdict(int)
    for i in ids:
        by[why[i].split(' ')[0]] += 1
    print('  分布:', dict(by))
    for i in ids[:12]:
        r = next(x for x in rows if x['id'] == i)
        print(f'  - {why[i]:<24} {r["type"]:<11} {r["text"][:110]}')
    if dry or not ids:
        print('DRY-RUN，未删')
        return 0
    os.makedirs(OUT_DIR, exist_ok=True)
    bak = os.path.join(OUT_DIR, f'backup-{phase}.jsonl')
    with open(bak, 'a') as f:
        for i in ids:
            r = next(x for x in rows if x['id'] == i)
            f.write(json.dumps({**r, 'phase': phase, 'why': why[i]}, ensure_ascii=False) + '\n')
    print('备份 →', bak)
    for chunk in range(0, len(ids), 200):
        part = ids[chunk:chunk + 200]
        in_ids = ','.join("'" + i + "'" for i in part)
        q(f'DELETE FROM unit_entities WHERE unit_id IN ({in_ids});')
        q(f'DELETE FROM memory_links WHERE from_unit_id IN ({in_ids}) OR to_unit_id IN ({in_ids});')
        q(f'DELETE FROM memory_units WHERE id IN ({in_ids});')
    print('删除完成')
    return 0


if __name__ == '__main__':
    sys.exit(main())
