#!/usr/bin/env python3
"""governance/sansheng-liubu/council.py — 三省六部路由引擎(决策层, 不执行)。

按 charter.json 把任务路由到: 风险级(L0-L4) → 执行部(六部/安全官/知识官) → 审批链(尚书局/枢密院/中枢院)。
本引擎只产决策单(JSON), 不拉起 profile、不动生产 —— 与 §8.2.4 "角色=工作职责标签" 纪律一致。

CLI:
  python3 council.py route "<任务描述>" [--risk auto|L0..L4]
  python3 council.py check          # live 一致性校验(profile 真实存在/矩阵完整/无悬空引用)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHARTER = os.path.join(HERE, "charter.json")
PROFILES = os.path.expanduser("~/.hermes/profiles")
OUT_DIR = os.path.join(HERE, "decisions")

def load():
    return json.load(open(CHARTER, encoding="utf-8"))

KEYWORDS = [
    (("plan", "规划", "设计", "架构", "拆解", "方案"), "libu"),
    (("code", "代码", "实现", "重构", "skill", "脚本", "工具", "构建"), "gongbu"),
    (("调研", "research", "搜索", "对比", "选型"), None),  # research 不在六部内, 走主代理直做
    (("test", "测试", "验证", "验收", "审计", "回归"), "xingbu"),
    (("记忆", "沉淀", "总结", "经验", "知识", "复盘", "周报"), "knowledge_officer"),
    (("故障", "回滚", "异常", "停机", "报错", "incident"), "bingbu"),
    (("成本", "配额", "资源", "预算", "token"), "hubu"),
    (("汇报", "交付", "沟通", "回执", "简报"), "libu2"),
    (("权限", "安全", "凭据", "密钥", "防火墙", "加固"), "security_officer"),
]

RISK_KEYWORDS = [
    (("凭据", "密钥", "权限", "allowlist", "删库", "force-push", "生产"), "L4"),
    (("P0", "P1"), "L3"),
    (("故障", "incident", "部署", "生产", "不可逆", "删除", "清除", "停机", "证书"), "L3"),
    (("重启", "服务", "配置", "nginx", "systemd", "ufw"), "L2"),
    (("自产物", "报告", "文档", "分析", "对账", "评估"), "L0"),
]

def auto_risk(text):
    low = text.lower()
    for kws, lvl in RISK_KEYWORDS:
        if any(k in low for k in kws):
            return lvl
    return "L1"

def approvers_for(risk, charter):
    """风险级 → 审批链(返回 决策者 列表, 与 charter.risk_levels 定义一致)。"""
    m = {
        "L0": ["六部直做+留痕"],
        "L1": ["shangshu"],
        "L2": ["shumi", "shangshu"],
        "L3": ["zhongshu", "security_officer"],
        "L4": ["zhongshu", "security_officer", "xingbu"],
    }
    return m.get(risk, m["L1"])

def route(task_text, risk="auto"):
    charter = load()
    rlvl = auto_risk(task_text) if risk == "auto" else risk
    low = task_text.lower()
    matched = [b for kws, b in KEYWORDS if b and any(k in low for k in kws)]
    executor = matched[0] if matched else None
    if executor is None:
        executor = "main_direct"  # 非六部任务: 主代理直做, 尚书局留痕
    approvers = approvers_for(rlvl, charter)
    bu = charter["liu_bu"].get(executor, charter["liu_bu"]["special"].get(executor))
    # 统一 中文 名映射(三省+六部+special+主代理), 决策单里不出现英文 key
    cn_map = {}
    for k, v in charter["san_sheng"].items():
        cn_map[k] = v["cn"]
    for k, v in charter["liu_bu"].items():
        if k != "special":
            cn_map[k] = v["cn"]
    for k, v in charter["liu_bu"]["special"].items():
        cn_map[k] = v["cn"]
    cn_map["main_direct"] = "主代理"
    decision = {
        "task": task_text,
        "risk_level": rlvl,
        "executor": executor,
        "executor_cn": cn_map.get(executor, "主代理"),
        "executor_layer": (bu or {}).get("layer", "-"),
        "profile": (bu or {}).get("profile"),
        "approval_chain": [cn_map.get(a, a) for a in approvers],
        "flow": [
            f"{(bu or {}).get('cn','主代理')} 产出方案(自产物, 不动生产)",
            "枢密院 初筛风险" if rlvl in ("L2", "L3", "L4") else "风险低, 免初筛",
            f"{'中枢院终审' if 'zhongshu' in approvers else '尚书局自批(留痕)'}",
            f"{'安全官复核' if 'security_officer' in approvers else '安全官不涉及'}",
            f"{'刑部验收+审计留痕' if 'xingbu' in approvers else '刑部抽样审计'}",
            "知识官归并经验进 knowledge/",
        ],
        "note": "决策单不自动执行; 高风险动作落地前必须走 builder.py 审批门(approvals/)",
    }
    return decision

def check():
    """live 一致性校验: 引用的 profile 必须真实存在, 矩阵/角色引用无悬空。fail-closed。"""
    charter = load()
    problems = []
    # 1. profile 存在性
    profs = set()
    for s in charter["san_sheng"].values():
        if s.get("profile"):
            profs.add(s["profile"])
    for b in list(charter["liu_bu"].values()) + list(charter["liu_bu"]["special"].values()):
        if b.get("profile"):
            profs.add(b["profile"])
    for p in sorted(profs):
        if not os.path.isdir(os.path.join(PROFILES, p)):
            problems.append(f"profile {p} 不存在于 {PROFILES}")
    # 2. layer_matrix 引用完整性: 每个部/special 的 layer 字段是 L1-L7
    valid_layers = {f"L{i}" for i in range(1, 8)}
    for b in list(charter["liu_bu"].values()) + list(charter["liu_bu"]["special"].values()):
        if b.get("layer") and b["layer"] not in valid_layers:
            problems.append(f"{b.get('cn')} layer={b['layer']} 非法")
        if b.get("escalate_to") and b["escalate_to"] not in charter["san_sheng"]:
            problems.append(f"{b.get('cn')} escalate_to={b['escalate_to']} 悬空")
    # 3. layer_matrix 里引用的 provider 都存在
    for layer, spec in charter["layer_matrix"].items():
        for prov in spec.get("providers", []):
            known = set(charter["san_sheng"]) | set(charter["liu_bu"]) | set(charter["liu_bu"]["special"])
            if prov not in known:
                problems.append(f"{layer} provider '{prov}' 悬空")
    ok = not problems
    result = {"checked_at": __import__("datetime").datetime.now().isoformat(),
              "charter": charter.get("charter"), "profiles_referenced": sorted(profs),
              "problems": problems, "verdict": "PASS" if ok else "FAIL"}
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(result, open(os.path.join(OUT_DIR, "last-check.json"), "w", encoding="utf-8"),
               ensure_ascii=False, indent=1)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0 if ok else 2

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        sys.exit(check())
    task = " ".join(a for a in sys.argv[1:] if not a.startswith("--risk"))
    risk = "auto"
    for i, a in enumerate(sys.argv):
        if a == "--risk":
            risk = sys.argv[i + 1]
    if not task or task == "route":
        print("usage: council.py route '<任务>' [--risk L0..L4|auto] | council.py check")
        sys.exit(1)
    d = route(task, risk)
    print(json.dumps(d, ensure_ascii=False, indent=1))
