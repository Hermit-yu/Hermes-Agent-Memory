#!/usr/bin/env python3
"""
knowledge_retrieval.py — HEF Phase 3 L5 Context 检索与上下文组装

能力（大纲 §7.2.4 检索 / §7.2.5 上下文工程 / §7.2.6 维护）：
  profile            输出用户长期档案（可纠正字段）
  projects [--id X]  项目知识
  search <关键词>    跨 决策/经验/项目 的关键词检索，带来源追踪与相关性排序
  assemble --task X [--project X]
                     按当前任务组装上下文：用户偏好 + 项目背景 + 相关经验 + 相关决策
                     （避免无差别加载全部记忆，输出 token 概览）
  maintain           维护扫描：过期信息识别 / 相互矛盾检测 / 重复条目检测（只报告，不自动删）

所有结果标注来源文件与条目 ID，可追溯。
"""
import argparse, json, os, re, sys, difflib
from datetime import datetime, timezone
from collections import Counter

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
KN = os.path.join(BASE, "knowledge")

def load(path):
    p = os.path.join(KN, path)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))

def today():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")

def is_stale(date_str, max_age_days=180):
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        age = (datetime.now(timezone.utc) - d).days
        return age > max_age_days, age
    except Exception:
        return False, None

def search_all(kw, limit=8):
    """关键词检索，返回 [(score, kind, id, summary, source)]"""
    results = []
    kw_norm = kw.lower()
    kw_tokens = [t for t in re.split(r"[\s、，,/]+", kw_norm) if t]

    def score_text(text):
        s = 0
        t = text.lower()
        if kw_norm in t:
            s += 3
        for tok in kw_tokens:
            if tok and tok in t:
                s += 1
        return s

    prof = load("user-profile/user-profile.json")
    if prof:
        blob = json.dumps(prof, ensure_ascii=False)
        s = score_text(blob)
        if s:
            results.append((s + 1, "user-profile", "user-profile.json", kw in blob and "档案命中" or f"相关分={s}", "knowledge/user-profile"))

    prj = load("projects/projects.json")
    if prj:
        for p in prj.get("projects", []):
            blob = json.dumps(p, ensure_ascii=False)
            s = score_text(blob)
            if s:
                results.append((s, "project", p["id"], f"{p['name']} [{p['status']}]", f"knowledge/projects/{p['id']}"))

    exp = load("experiences/experience-library.json")
    if exp:
        for e in exp.get("experiences", []):
            blob = json.dumps(e, ensure_ascii=False)
            s = score_text(blob)
            if s:
                results.append((s + 1, "experience", e["id"], e["lesson"][:80], f"knowledge/experiences/{e['id']} (source: {e.get('source','?')})"))

    dr = os.path.join(KN, "decisions", "decision-records.md")
    if os.path.exists(dr):
        text = open(dr, encoding="utf-8").read()
        for m in re.finditer(r"(## D-\d+[^\n]*)", text):
            head = m.group(1)
            s = score_text(head)
            if s:
                results.append((s, "decision", head.strip()[:40], head.strip(), "knowledge/decisions/decision-records.md"))

    results.sort(key=lambda x: -x[0])
    return results[:limit]

def cmd_profile(a):
    prof = load("user-profile/user-profile.json")
    if not prof:
        sys.exit("user-profile.json 不存在")
    print(json.dumps(prof, ensure_ascii=False, indent=2))

def cmd_projects(a):
    prj = load("projects/projects.json")
    items = prj["projects"]
    if a.id:
        items = [p for p in items if p["id"].lower() == a.id.lower()]
        if not items:
            sys.exit(f"project {a.id} not found")
    for p in items:
        print(f"## {p['id']} — {p['name']} [{p['status']}]")
        print(f"目标: {p.get('goal','')}")
        if p.get("outcome"):
            print(f"结果: {p['outcome']}")
        if p.get("artifacts_dir"):
            print(f"产物: {p['artifacts_dir']}")
        print()

def cmd_search(a):
    r = search_all(a.keyword, a.limit)
    if not r:
        print("(无命中)")
        return
    for score, kind, rid, summary, source in r:
        print(f"[{kind:10}] {rid:20} score={score:<3} {summary}\n    来源: {source}")

def cmd_assemble(a):
    """按任务组装上下文，避免无差别加载"""
    out = {"task": a.task, "assembled_at": datetime.now(timezone.utc).isoformat(),
           "sections": {}, "token_estimate": 0}
    prof = load("user-profile/user-profile.json")
    if prof:
        # 只取与工作风格/边界相关的最小集，不整包塞
        minimal = {"user": prof["user"], "work_style": prof["work_style"],
                   "boundaries": prof["boundaries"],
                   "technical_preferences": prof.get("technical_preferences", {})}
        out["sections"]["user_profile_minimal"] = minimal
        out["token_estimate"] += len(json.dumps(minimal, ensure_ascii=False)) // 4

    if a.project:
        prj = load("projects/projects.json")
        if prj:
            hits = [p for p in prj["projects"] if p["id"].lower() == a.project.lower()]
            out["sections"]["project"] = hits
            out["token_estimate"] += len(json.dumps(hits, ensure_ascii=False)) // 4

    # 与任务词相关的经验与决策
    r = search_all(a.task, limit=6)
    rel = [x for x in r if x[1] in ("experience", "decision", "project")]
    out["sections"]["related_knowledge"] = [
        {"kind": k, "id": i, "summary": s, "source": src} for _, k, i, s, src in rel]
    out["token_estimate"] += len(json.dumps(out["sections"]["related_knowledge"], ensure_ascii=False)) // 4

    print(json.dumps(out, ensure_ascii=False, indent=2))

def cmd_maintain(a):
    """维护扫描：过期 / 矛盾 / 重复。只报告，不自动删（铁律）"""
    report = {"scanned_at": datetime.now(timezone.utc).isoformat(),
              "stale": [], "conflicts": [], "duplicates": []}
    exp = load("experiences/experience-library.json") or {"experiences": []}
    # 1) 过期：updated_at 字段 + 内容里的日期
    up, age = is_stale(exp.get("updated_at", "2000-01-01"))
    if up:
        report["stale"].append({"what": "experiences/experience-library.updated_at",
                                 "age_days": age, "action": "review_and_refresh（不自动删）"})
    prj = load("projects/projects.json") or {"projects": []}
    up2, age2 = is_stale(prj.get("updated_at", "2000-01-01"))
    if up2:
        report["stale"].append({"what": "projects/projects.updated_at", "age_days": age2,
                                 "action": "review_and_refresh"})
    # 2) 矛盾：同 topic 下 type=success 与 type=failure 并存 且 applicable_when 相同
    topics = {}
    for e in exp["experiences"]:
        topics.setdefault(e.get("topic"), []).append(e)
    for topic, es in topics.items():
        types = set(e.get("type") for e in es)
        if len(es) > 1 and len(types) > 1:
            same_cond = len(set(json.dumps(e.get("applicable_when")) for e in es)) == 1
            if same_cond:
                report["conflicts"].append({"topic": topic,
                                            "detail": "同一适用条件下既有 success 又有 failure 经验，需人工判断",
                                            "action": "manual_review"})
    # 3) 重复：lesson 文本相似度 > 0.85
    les = [(e["id"], e["lesson"]) for e in exp["experiences"]]
    for i in range(len(les)):
        for j in range(i + 1, len(les)):
            r = difflib.SequenceMatcher(None, les[i][1], les[j][1]).ratio()
            if r > 0.85:
                report["duplicates"].append({"a": les[i][0], "b": les[j][0], "similarity": round(r, 3)})
    print(json.dumps(report, ensure_ascii=False, indent=2))

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    c1 = sub.add_parser("profile")
    c2 = sub.add_parser("projects"); c2.add_argument("--id")
    c3 = sub.add_parser("search"); c3.add_argument("keyword"); c3.add_argument("--limit", type=int, default=8)
    c4 = sub.add_parser("assemble"); c4.add_argument("--task", required=True); c4.add_argument("--project", default=None)
    c5 = sub.add_parser("maintain")
    a = p.parse_args()
    {"profile": cmd_profile, "projects": cmd_projects, "search": cmd_search,
     "assemble": cmd_assemble, "maintain": cmd_maintain}[a.cmd](a)

if __name__ == "__main__":
    main()