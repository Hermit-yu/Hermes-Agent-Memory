#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 references/sources/ 一手材料重建 references/kb/ 索引层。

用法：python3 scripts/build_kb.py [--check]
  --check  只校验索引与材料是否同步，不写文件

设计原则：
  1. 只读自有材料，不引入任何外部条目（外部 skill 抽查有错，不采信）。
  2. 生成过程确定性：同一材料重跑结果一致（排序键固定）。
  3. 剂量行是讲义原文转录，不做任何"安全化"改写。
"""
import os
import re
import sys
import json
from collections import defaultdict

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(SKILL_DIR, "references", "sources")
KB = os.path.join(SKILL_DIR, "references", "kb")

FORMULA_TAIL = ("方", "汤", "丸", "散", "饮", "煎", "膏", "丹")
DOSE_RE = re.compile(r"(两|枚|升|钱|个|片|斤|铢|合|分)")
# 只认紧凑的"药名+数量+单位"行；讲义里夹杂讲解的长段落不收（否则索引会带出大段口述）
DOSE_LINE_RE = re.compile(r"^[^，。；]{0,20}?[一二三四五六七八九十百半\d]+(两|枚|升|钱|个|片|斤|铢|合|分)[^。；]{0,30}$")


def walk_md(root):
    out = []
    for dp, _, fns in os.walk(root):
        for f in fns:
            if f.endswith(".md"):
                out.append(os.path.join(dp, f))
    return sorted(out)


def classify(files):
    g = {"shanghan": [], "jingui": [], "bencao": [], "other": []}
    for p in files:
        if "人纪-4-伤寒论" in p:
            g["shanghan"].append(p)
        elif "人纪-5-金匮要略" in p:
            g["jingui"].append(p)
        elif "人纪-3-神农本草经" in p:
            g["bencao"].append(p)
        else:
            g["other"].append(p)
    return g


def base(p):
    return os.path.basename(p)[:-3]


def extract_formulas(paths, group):
    out = []
    for p in paths:
        try:
            lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
        except OSError:
            continue
        for i, l in enumerate(lines):
            m = re.match(r"^#{3,5}\s*(.{2,45})$", l)
            if not m:
                continue
            name = m.group(1).strip()
            if not name.endswith(FORMULA_TAIL):
                continue
            dose = []
            for j in range(i + 1, min(i + 13, len(lines))):
                t = lines[j].strip().lstrip("> ").strip()
                if re.match(r"^#{1,6}\s", t):
                    break
                if not t:
                    continue
                # 表格行：讲义用 | 分隔每味药（有的带首尾竖线，有的不带）
                if t.count("|") >= 1 and len(t) <= 150:
                    if set(t.replace("|", "").replace(" ", "")) <= set("-:： "):
                        continue  # markdown 表头分隔线
                    cells = [c.strip() for c in t.strip("|").split("|") if c.strip()]
                    got = [c.replace("|", "｜") for c in cells
                           if len(c) <= 60 and DOSE_RE.search(c)]
                    if got:
                        dose.extend(got)
                        break   # 整行即完整组成，收完就停
                    continue
                if len(t) > 120:
                    continue
                if DOSE_LINE_RE.match(t):
                    dose.append(t.replace("|", "｜"))
                if len(dose) >= 2:
                    break
            out.append({
                "group": group, "name": name, "file": p, "line": i + 1,
                "dose": " ｜ ".join(dose)[:200],
            })
    return out


def gen_formula_index(formulas):
    L = ["# 方剂索引（原文级 · 定位用）", "",
         f"> 由 `scripts/build_kb.py` 从 `references/sources/` 自动生成，共 **{len(formulas)}** 方。",
         "> 用途：按方名 → 篇目 → 原文剂量行定位。剂量行为讲义原文转录，未逐字核对通行本，正式引用前回原文、并与通行本对照。",
         "> 已知出入示例：桂枝汤（讲义生姜二两，通行本三两）——转录级材料，不要当善本用。",
         "> **仅用于定位与教学，不构成用药建议。**", ""]
    for g, label in (("shanghan", "伤寒论"), ("jingui", "金匮要略")):
        items = [f for f in formulas if f["group"] == g]
        L.append(f"## {label}（{len(items)} 方）")
        cur = None
        for f in sorted(items, key=lambda x: (base(x["file"]), x["line"])):
            b = base(f["file"])
            if b != cur:
                L.append(f"\n### {b}")
                cur = b
            L.append(f"- **{f['name']}** ｜ {f['dose'] or '—'}")
        L.append("")
    return "\n".join(L)


SHANGHAN_MAP = [
    ("太阳（上/中/下三篇，全书一半以上）",
     ["3.辨太阳病脉证并治法上篇", "4.辨太阳病脉证并治法中篇", "5.辨太阳病脉证并治法下篇"]),
    ("阳明", ["6.辨阳明病脉证并治法", "6.1灵枢经-与阳明有关章节"]),
    ("少阳", ["7.辨少阳病脉证并治法"]),
    ("太阴", ["8.辨太阴病脉证并治法"]),
    ("少阴", ["9.辨少阴病脉证并治法"]),
    ("厥阴", ["10.辨厥阴病脉证并治法"]),
    ("序/前言/度量衡（工具篇）",
     ["1.倪注《伤寒论》序言", "2.前言", "台湾度量衡同大陆换算",
      "汉朝伤寒论中的度量衡同当代换算", "补充：唐代度量衡"]),
]


def gen_shanghan_map(paths):
    have = {base(p) for p in paths}
    L = ["# 伤寒论篇章导航（14 篇）", "",
         "> 对应 `references/sources/articles/倪海厦/人纪-4-伤寒论/`。按六经找文件，再进 `01-formula-index.md` 找方。", "",
         "## 六经归属", "", "| 六经 | 文件 |", "| --- | --- |"]
    for jin, names in SHANGHAN_MAP:
        cells = "、".join(f"`{n}`" for n in names if n in have)
        L.append(f"| {jin} | {cells or '—'} |")
    L += ["", "## 用法", "",
          "1. 按症状定六经（见 SKILL.md 六经辨证速查）",
          "2. 进对应篇目文件搜症状关键词",
          "3. 方名到手后进 `01-formula-index.md` 取原文组成",
          "4. 剂量换算进 `05-dose-units.md`", "",
          "> 度量衡三篇是剂量换算的原始出处，`05-dose-units.md` 已摘录。", ""]
    return "\n".join(L)


def gen_jingui_map(paths):
    L = ["# 金匮要略篇目导航（23 篇 + 补录）", "",
         "> 对应 `references/sources/articles/倪海厦/人纪-5-金匮要略/`", "",
         "## 正篇", "", "| # | 篇名 | 文件 |", "| --- | --- | --- |"]
    rows = []
    for p in paths:
        b = base(p)
        m = re.match(r"^(\d+)(?:\.\d+)?\.(.+)$", b)
        if m:
            rows.append((int(m.group(1)), m.group(2), b))
    for num, title, b in sorted(rows):
        if 1 <= num <= 25:
            L.append(f"| {num} | {title} | `{b}` |")
    L += ["", "## 补录与专题（非条文正文）", ""]
    for num, title, b in sorted(rows):
        if num >= 26:
            L.append(f"- `{b}`")
    L += ["", "> 金匮方剂同样进 `01-formula-index.md` 检索。", ""]
    return "\n".join(L)


def gen_bencao_index(paths):
    buckets = {"上经": [], "中经": [], "下经": [], "卷首": []}
    for p in paths:
        b = base(p)
        if "/上经/" in p:
            buckets["上经"].append(b)
        elif "/中经/" in p:
            buckets["中经"].append(b)
        elif "/下经/" in p:
            buckets["下经"].append(b)
        else:
            buckets["卷首"].append(b)

    def herb(b):
        m = re.match(r"^\d+\.(.+)$", b)
        return m.group(1) if m else b

    total = sum(len(v) for k, v in buckets.items() if k != "卷首")
    L = [f"# 神农本草经索引（{total} 味 / {len(paths)} 文件）", "",
         "> 结构：`上经/` `中经/` `下经/` + 卷首四篇。",
         "> 每味药文件内含【本经原文】【产地】【性味】【主治】【别录】【用量】【禁忌】【倪注】等分节。",
         "> **用法：先按药名在下面索引定位文件，再打开该文件读原文。**", ""]
    for k in ("上经", "中经", "下经"):
        names = sorted(herb(b) for b in buckets[k])
        L.append(f"## {k}（{len(names)} 味）\n")
        L.append("、".join(names))
        L.append("")
    L.append("## 卷首四篇\n")
    for b in sorted(buckets["卷首"]):
        L.append(f"- `{b}`")
    L.append("")
    return "\n".join(L)


OTHER_ORDER = [
    ("articles/小编医案/本人自治", "编者自医医案（★ 二手，疗效自述未经复核）"),
    ("articles/倪海厦/倪师仲景心法09年12月", "仲景心法（金匮串讲，口诀式）"),
    ("articles/倪海厦/汉唐方剂讲解", "汉唐方剂 HT 系列（★ 他人整理补全，非倪师亲笔）"),
    ("articles/倪海厦/梁冬对话倪海厦09年12月", "梁冬对话（通俗访谈，观点密度高但严谨度低）"),
    ("articles/倪海厦/倪师扶阳论坛演讲09年10月", "扶阳论坛演讲 + 美国临床案例"),
    ("articles/倪海厦/经方的妙用讲座09年12月", "经方的妙用讲座"),
    ("articles/倪海厦/倪师斯坦福大学演讲10年9月", "斯坦福演讲（对外传播版，最简化）"),
]


def gen_case_map(paths):
    by_dir = defaultdict(list)
    for p in paths:
        by_dir[os.path.dirname(os.path.relpath(p, SRC))].append(base(p))
    L = [f"# 医案 · 专题 · 演讲索引（{len(paths)} 份）", "",
         "> 除人纪三部外的一手材料。医案为**学生/编者自医记录**，演讲为**口述转录**，可信度与讲义不同（见 SKILL.md 材料可信度分档）。", ""]
    used = set()
    for d, desc in OTHER_ORDER:
        if d not in by_dir:
            continue
        used.add(d)
        L.append(f"## {desc}")
        L.append(f"> 目录：`{d}/`\n")
        for n in sorted(by_dir[d]):
            L.append(f"- {n}")
        L.append("")
    for d in sorted(set(by_dir) - used):
        L.append(f"## {d}")
        for n in sorted(by_dir[d]):
            L.append(f"- {n}")
        L.append("")
    return "\n".join(L)


SEARCH_GUIDE = """# 检索决策树

## 一、按问题类型选入口

| 用户问的是 | 入口 |
| --- | --- |
| 某方的组成/原文剂量 | `01-formula-index.md` 搜方名 → 回原文件核对 |
| 某症状该归哪经 | SKILL.md 六经辨证速查 → `02-shanghan-map.md` |
| 某篇讲了什么 | `02-shanghan-map.md` / `03-jingui-map.md` |
| 某味药的性质/主治 | `04-bencao-index.md` 搜药名 → 打开该药文件 |
| 古方一两等于多少克 | `05-dose-units.md` |
| 有医案吗/某人自治记录 | `06-case-map.md` |
| 倪师怎么看待某议题 | SKILL.md 检索流程第 2-5 步（邻域词 + 上下文） |

## 二、方剂查询三步

1. `grep -n "方名" references/kb/01-formula-index.md` 定位篇目
2. 打开对应源文件，读方名下方完整组成（索引只带前 2 行剂量）
3. 需要克数 → `05-dose-units.md` 折算，标注"折合"

## 三、检索全文的姿势

```bash
cd references/sources
grep -rl "关键词" . | wc -l          # 先看命中面
grep -rn -B2 -A6 "关键词" . | head -60   # 再读上下文
```

- 邻域词：用户原词命中 0 时，换同义词/古文词再搜（泄精 vs 手淫、阳痿 vs 不举）
- 假阳性：大黄片≠色情、浸淫疮≠淫、气色≠色情
- 索引没有 + 全文没有 = 直说没有，不推演冒充原话

## 四、禁用

- 不整篇退化成字段清单
- 不在正文暴露文件路径/行号给用户
- 不把外部二手内容当倪师原话
- 剂量边界见 SKILL.md「诚实边界」第一条
"""


def main():
    check_only = "--check" in sys.argv
    if not os.path.isdir(SRC):
        sys.exit(f"材料目录不存在: {SRC}")
    files = walk_md(SRC)
    g = classify(files)
    formulas = extract_formulas(g["shanghan"], "shanghan") + extract_formulas(g["jingui"], "jingui")

    docs = {
        "01-formula-index.md": gen_formula_index(formulas),
        "02-shanghan-map.md": gen_shanghan_map(g["shanghan"]),
        "03-jingui-map.md": gen_jingui_map(g["jingui"]),
        "04-bencao-index.md": gen_bencao_index(g["bencao"]),
        "06-case-map.md": gen_case_map(g["other"]),
        "07-search-guide.md": SEARCH_GUIDE,
    }
    # 05 是人工维护的换算表，脚本不覆盖
    drift = []
    if not check_only:
        os.makedirs(KB, exist_ok=True)
    for name, content in docs.items():
        path = os.path.join(KB, name)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != content:
            drift.append(name)
            if not check_only:
                open(path, "w", encoding="utf-8").write(content)
    if check_only:
        print("索引漂移:", drift or "无（与材料同步）")
    else:
        print(f"已重建 {len(docs)} 个索引文件；变更: {drift or '无'}")
    print(f"材料: 伤寒 {len(g['shanghan'])} / 金匮 {len(g['jingui'])} / 本草 {len(g['bencao'])} / 其他 {len(g['other'])}")
    print(f"方剂: {len(formulas)}（伤寒 {sum(1 for f in formulas if f['group']=='shanghan')} / 金匮 {sum(1 for f in formulas if f['group']=='jingui')}）")


if __name__ == "__main__":
    main()
