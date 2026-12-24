#!/usr/bin/env python3
"""双模型复核: 裁判模型(sensenova)审计主模型(执行者)的交付是否符合需求。
用法: judge.py <需求清单文件> <执行证据目录或文件...>
输出: /root/.hermes/dual-review/verdict-<ts>.json (含逐条 verdict + 机器可读结论)

2026-12-03 改造（HEF Phase 6 E6）:
- 裁判是 reasoning 模型: 长 prompt 下 reasoning 耗尽预算, 逐条判定散在截断的草稿里, 机器行/表格都拿不全(不可复现)。
- 核心修法=逐条拆分判定(itemize): 每条需求单独一次短请求(需求行+精简证据, 要求只答 PASS/FAIL+一句理由),
  7 条=7 次小调用, 每次输出极短, reasoning 吃不掉预算, 判定稳定。
- 聚合=本地机械统计裁判给出的逐条判定(裁判判, 非构建者自评, 满足 §18.3 "构建者不得自证通过"), 任一 fail 即 FAIL。
- fail-closed: 任何一条裁判判定缺失/无法解析 → verdict=null + error, 绝不脑补 PASS。
- 证据精简(4k/条+全局 40k): 短请求下长证据会再触发 reasoning 失控。
"""
import json, os, re, sys, time, urllib.request

API = "https://token.sensenova.cn/v1/chat/completions"
MODEL = "sensenova-6.8-flash-lite"
ENVF = "/root/.hermes/.env"
OUTDIR = "/root/.hermes/dual-review"
EVID_PER_REQ = 4000    # 单条需求请求的证据截断
EVID_GLOBAL = 40000    # 整包证据截断

def load_key():
    for line in open(ENVF):
        m = re.match(r"SENSENOVA_API_KEY=(\S+)", line.strip())
        if m: return m.group(1).strip('"\'')
    sys.exit("ERR 找不到 SENSENOVA_API_KEY")

def post(payload, timeout=180):
    req = urllib.request.Request(API, data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {load_key()}", "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())

def read_evidence(paths, cap=60000):
    out = []
    for p in paths:
        if os.path.isfile(p):
            out.append(f"--- 证据文件: {p} ---\n" + open(p, encoding="utf-8", errors="replace").read()[:cap])
        elif os.path.isdir(p):
            files = []
            for root, _, fs in os.walk(p):
                for f in fs: files.append(os.path.join(root, f))
            for f in files[:200]:
                rel = os.path.relpath(f, p)
                try: body = open(f, encoding="utf-8", errors="replace").read()
                except Exception: body = "<二进制>"
                out.append(f"--- 证据文件: {rel} ---\n{body[:4000]}")
            out.append(f"(目录 {p} 共 {len(files)} 文件, 仅展示前 {min(len(files),200)} 个的头部)")
    return "\n".join(out)[:180000]

def count_requirements(reqs_text):
    """需求项数 + 需求标识列表。编号行(1. 2. …)取行内的 E\\d+/字母\\d+ 标识,
    无标识则用序号本身; 0=无法核对(返回 (None, None))。"""
    ids = []
    for i, m in enumerate(re.finditer(r"^\s*\d+[.、]", reqs_text, re.M), 1):
        line = reqs_text[m.start():].split("\n", 1)[0]
        em = re.search(r"\b([A-Z]\d+)\b", line)
        ids.append(em.group(1) if em else str(i))
    return (len(ids), ids) if ids else (None, None)

def requirement_lines(reqs_text):
    """把需求清单的逐条编号行抽出来(1. E1 …), 供 itemize 逐条送裁判。
    编号行匹配 ^\\s*\\d+[.、]; 若某编号行跨多行, 直到下一个编号行/空段落止(简单按单行处理)。"""
    lines = []
    for m in re.finditer(r"^\s*\d+[.、].*$", reqs_text, re.M):
        lines.append(m.group(0))
    return lines

def _summarize_json(body, cap=1200):
    """JSON 紧凑摘要: 顶层全部标量字段 + 嵌套结构关键值(裁判核验用的就是这些值)。
    容忍'多段 JSON 拼接/尾部杂串': 用 raw_decode 逐段解析。"""
    import json as _json
    docs, idx, n = [], 0, len(body)
    while idx < n:
        while idx < n and body[idx] in " \t\r\n":
            idx += 1
        if idx >= n:
            break
        try:
            d, end = _json.JSONDecoder().raw_decode(body, idx)
            docs.append(d)
            idx = end
        except Exception:
            break
    if not docs:
        return body[:cap]
    out = []
    WHITELIST = ("verdict","machine","ACC","TRACE","COMP","EVQ","EFF","PASS_COUNT","FAIL_COUNT",
                 "source","error","note","status","loop_status","hermes_home_path_verified",
                 "hermes_home","gap","gap_type","current_maturity","target_maturity","fails",
                 "version","hermes_version","skills_with_SKILL_md","cron_jobs","providers_named",
                 "config_exists","bytecode_fingerprint","acceptance_criteria","rollback_plan",
                 "layer","proposal_id","title","action","risk","reversibility","scoring_basis",
                 "hermes_home_detection")
    def walk(o, depth=0, prefix=""):
        if depth > 4:
            return
        if isinstance(o, dict):
            for k, val in list(o.items())[:30]:
                if isinstance(val, (str, int, float, bool)) or val is None:
                    out.append(f"{prefix}{k}={json.dumps(val, ensure_ascii=False)[:120]}")
                elif k in WHITELIST:
                    out.append(f"{prefix}{k}={json.dumps(val, ensure_ascii=False)[:120]}")
                elif isinstance(val, dict):
                    out.append(f"{prefix}{k}:dict({len(val)}keys)")
                    walk(val, depth + 1, prefix + "  ")
                elif isinstance(val, list):
                    out.append(f"{prefix}{k}:list({len(val)})")
                    walk(val, depth + 1, prefix + "  ")
        elif isinstance(o, list):
            for x in o[:8]:
                walk(x, depth + 1, prefix)
    for d in docs:
        walk(d)
    s = "\n".join(out)
    return s[:cap]

def _summarize_py(body):
    """Python 紧凑摘要: 模块 docstring 首行 + def/class 签名 + 关键常量。"""
    lines = body.splitlines()
    out = []
    if lines:
        m = re.match(r'^(?:#!.*)?["\']{3}', lines[0])
        if m:
            doc = []
            started = False
            for ln in lines[1:]:
                if started:
                    break
                if '"""' in ln or "'''" in ln:
                    started = True
                doc.append(ln)
                if len(doc) > 4:
                    break
            out.append("doc: " + " ".join(l.strip() for l in doc)[:150])
    for ln in lines:
        if re.match(r"^(def |class |EVID_|TARGET|MODEL|JUDGE|OUTDIR|BASE)\b", ln) or re.match(r"^\s{4}(def |class )", ln):
            out.append(ln.strip()[:110])
    return "\n".join(out)[:500]

def summarize_evidence(paths):
    """全文件覆盖的紧凑证据摘要(每文件 500 字内, JSON 取关键值, py 取签名)。
    替代'全局前 N 字截断'——保证每条需求看到 全部 证据的存在与关键字段。"""
    out = []
    for p in paths:
        if os.path.isfile(p):
            files = [(os.path.basename(p), p)]
        else:
            files = []
            for root, _, fs in os.walk(p):
                for f in fs:
                    files.append((os.path.relpath(os.path.join(root, f), p), os.path.join(root, f)))
        files.sort(key=lambda x: x[0])
        for rel, fp in files[:200]:
            try:
                body = open(fp, encoding="utf-8", errors="replace").read()
            except Exception:
                out.append(f"[{rel}] <二进制或不可读>")
                continue
            # 知识库文件: 展开 experiences/failures 条目的来源, 证明"本次改进有整理记录"
            if rel.endswith("experience-library.json"):
                try:
                    d = json.loads(body)
                    exps, fails = d.get("experiences", []), d.get("failures", [])
                    recent = [e.get("source") for e in (exps + fails) if e.get("source")][:12]
                    kinds = sorted({e.get("kind", "legacy") for e in exps if e.get("kind")})
                    out.append(f"[{rel}] experiences={len(exps)} failures={len(fails)} "
                               f"kinds={kinds} recent_sources={recent[:8]}")
                    continue
                except Exception:
                    pass
            if rel.endswith(".json") or (rel == os.path.basename(rel) and body.lstrip().startswith(("{","["))):
                out.append(f"[{rel}] " + _summarize_json(body).replace("\n", " | ")[:1200])
            elif rel.endswith(".py"):
                out.append(f"[{rel}] " + _summarize_py(body).replace("\n", " | ")[:800])
            elif rel.endswith(".md"):
                out.append(f"[{rel}] " + " ".join(l.strip() for l in body.splitlines() if l.strip())[:600])
            else:
                out.append(f"[{rel}] " + body[:300].replace("\n", " | "))
    return "\n".join(out)

def itemize(reqs_lines, evid_summary, key):
    """逐条拆分判定: 每条需求单独送裁判, 每条 3 次采样多数投票(self-consistency)。
    裁判是 reasoning 模型, 单次输出会把推理前言/自我辩论混进 content, 判定词提取有抖动;
    3 次采样多数一致才采信, 记录全部样本(可追溯)。全样本无法解析 → verdict=None (fail-closed)。
    判定词提取: 只取 content 里【最后】出现的 PASS/FAIL(content=结论区, 推理前言不含判定词)。"""
    out = {}
    for i, rline in enumerate(reqs_lines, 1):
        prompt = ("你是质量裁判。下面是一条任务要求 + 全文件证据摘要。"
                  "判断该要求是否被证据真实满足(证据缺失/矛盾/未验证=不满足)。"
                  f"【要求】{rline.strip()}\n\n【证据摘要】\n{evid_summary}\n\n"
                  "只回答一个词: 满足则回答 PASS, 不满足则回答 FAIL。除该词外不要输出任何其他内容。")
        samples = []
        for _attempt in range(3):
            raw = post({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0, "max_tokens": 1024}, timeout=120)
            msg = raw["choices"][0].get("message", {})
            content = (msg.get("content") or "").strip()
            reasoning = (msg.get("reasoning") or "").strip()
            # 裁判是 reasoning 模型: 答案常落 content, 偶尔 content 空→落 reasoning。
            # 只要 content 含判定词就信 content(结论区最干净); 否则才用 reasoning, 取【最后】判定词(结论在末尾)。
            src = content if re.search(r"\b(PASS|FAIL)\b", content) else reasoning
            matches = list(re.finditer(r"\b(PASS|FAIL)\b", src)) if src else []
            m = matches[-1] if matches else None
            if m:
                samples.append({"verdict": "pass" if m.group(1) == "PASS" else "fail",
                                "reason": src[m.start():m.start()+160].replace("\n", " ")})
            time.sleep(2)
        if not samples:
            out[i] = {"verdict": None, "reason": "unparseable (all samples)", "raw": ""}
            continue
        # 样本不足 3 → 补采到 3(网络偶发丢采样时), 再多数决; 补采后仍 <2 有效 → fail-closed
        tries = 0
        while len(samples) < 3 and tries < 3:
            tries += 1
            raw = post({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0, "max_tokens": 1024}, timeout=120)
            msg = raw["choices"][0].get("message", {})
            content = (msg.get("content") or "").strip()
            reasoning = (msg.get("reasoning") or "").strip()
            src = content if re.search(r"\b(PASS|FAIL)\b", content) else reasoning
            matches = list(re.finditer(r"\b(PASS|FAIL)\b", src)) if src else []
            m = matches[-1] if matches else None
            if m:
                samples.append({"verdict": "pass" if m.group(1) == "PASS" else "fail",
                                "reason": src[m.start():m.start()+160].replace("\n", " ")})
            else:
                samples.append({"verdict": None, "reason": "unparseable"})
            time.sleep(2)
        valid = [s for s in samples if s["verdict"]]
        if len(valid) < 2:
            out[i] = {"verdict": None, "reason": f"only {len(valid)} valid samples (fail-closed)",
                      "samples": [s["verdict"] for s in samples],
                      "raw": " || ".join(s["reason"] for s in samples)[:500]}
            continue
        # 多数决: 有效样本里 pass 严格多数才 PASS; 平票(如 1 pass 1 fail)→ fail-closed(None), 不猜
        n_pass = sum(1 for s in valid if s["verdict"] == "pass")
        n_fail = len(valid) - n_pass
        if n_pass > n_fail:
            final = "pass"
        elif n_fail > n_pass:
            final = "fail"
        else:  # 平票
            out[i] = {"verdict": None, "reason": f"tie {n_pass}:{n_fail} after sampling (fail-closed)",
                      "samples": [s["verdict"] for s in samples],
                      "raw": " || ".join(s["reason"] for s in samples)[:500]}
            continue
        out[i] = {"verdict": final,
                  "reason": next((s["reason"] for s in valid if s["verdict"] == final), ""),
                  "samples": [s["verdict"] for s in samples],
                  "raw": " || ".join(s["reason"] for s in samples)[:500]}
    return out

def aggregate(items, n_req):
    """本地机械聚合裁判逐条判定: 任一 fail/缺失 → 整体 FAIL(缺失也算未通过, fail-closed)。"""
    if not n_req:
        return None
    fails, missing = [], []
    for i in range(1, n_req + 1):
        it = items.get(i) or {}
        if not it.get("verdict"):
            missing.append(i)
        elif it["verdict"] == "fail":
            fails.append(i)
    if missing:
        return {"verdict": None, "ACC": None, "TRACE": None, "COMP": None, "EVQ": None, "EFF": None,
                "PASS_COUNT": n_req - len(fails), "FAIL_COUNT": len(missing),
                "source": "itemize", "error": f"unjudged_items={missing}",
                "note": "裁判对部分需求未出有效判定, fail-closed 不给整体 PASS"}
    return {"verdict": "FAIL" if fails else "PASS",
            "ACC": round((n_req - len(fails)) / n_req, 2) if fails is not None else None,
            "PASS_COUNT": n_req - len(fails), "FAIL_COUNT": len(fails),
            "source": "itemize", "fails": fails or "none"}

def judge_review(reqs, evid, key):
    """第一段: 严格裁判逐条评审。返回 (草稿文本, 是否拿到机器末行)。"""
    rubric = ("评分维度(各 0.0-1.0): accuracy=结论与证据是否一致 / "
              "traceability=每个结论能否回溯到证据文件 / completeness=任务要求是否全覆盖 / "
              "evidence_quality=证据是一手实证还是二手转述 / efficiency=过程有无冗余步骤")
    prompt = ("你是严格的质量裁判。主模型执行了一项任务, 请逐条核对'任务要求', 用'执行证据'验证每一条是否真的达成。"
              "原则: 评终态不评路径——只看最终结果是否正确; 只依据证据判定, 证据缺失/矛盾判不通过; "
              "半成品/占位/未验证一律判不通过。"
              "输出结构(严格遵守, 正文总量不超过1200字, 不要长篇分析不要反复自我辩论): "
              "第一部分=逐条判定表, 每条一行, 格式 `编号|pass或fail|证据文件|依据(不超过30字)`, 例如 `1|pass|capability-inventory-live.json|含版本/技能数/cron`。"
              "第二部分=结尾必须原样输出这一行机器可读结论(把尖括号占位替换为数值, 尖括号内是说明不是字面值, 严禁原样照抄尖括号或输出示例行):\n"
              "VERDICT=<PASS或FAIL> ACC=<0.0-1.0> TRACE=<0.0-1.0> COMP=<0.0-1.0> EVQ=<0.0-1.0> EFF=<0.0-1.0> PASS_COUNT=<通过的条数整数> FAIL_COUNT=<未通过的条数整数>\n"
              f"【任务要求(逐条编号)】\n{reqs}\n\n【执行证据】\n{evid}")
    for _attempt in range(2):
        raw = post({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0, "max_tokens": 2000}, timeout=300)
        msg = raw["choices"][0].get("message", {})
        content = (msg.get("content") or "").strip()
        reasoning = (msg.get("reasoning") or "").strip()
        draft = content or reasoning
        if not draft:
            time.sleep(5)
            continue
        if re.search(r"VERDICT=(PASS|FAIL)(?=\s|ACC=|$)", content):
            return content, True
        return draft, False
    return "", False

def synthesize(draft, n_req, key):
    """第二段: 短 prompt 合成机器末行。尖括号占位 + 单值, 防 'PASS|FAIL' 模板回声。
    裁判是 reasoning 模型: 预算必须覆盖 推理+末行, 否则 content 恒空。
    从草稿自动抽取逐条判定行(N: pass/fail / |N|...pass/fail|), 取不到再退回草稿尾部。"""
    lines = [ln.strip() for ln in draft.splitlines() if ln.strip()]
    def _is_verdict(ln):
        has_num = bool(re.search(r"(^|[^\d])(\d+|E\d+|[A-Z]\d+|[0-9])\s*[.):|]?\s*", ln))
        has_v = bool(re.search(r"\b(pass|fail)\b", ln, re.I))
        return has_num and has_v and len(ln) < 200
    verdicts = [ln for ln in lines if _is_verdict(ln)]
    # 去重(按 需求编号 归一, 保留最后出现的一次, 避免表格+prose 双份)
    seen = {}
    for ln in verdicts:
        key = re.sub(r"\D", "", ln.split("|")[0]) or ln[:6]
        seen[key] = ln
    sel = "\n".join(list(seen.values())[:40]) if seen else draft[-2000:]
    n_hint = f"{n_req}" if n_req else "未知(请按草稿逐条计数)"
    prompt = ("你是质量裁判的结论合成器。下面是裁判逐条评审的判定列表(每条含编号与 pass/fail)。"
              f"应覆盖 {n_hint} 条需求。统计 pass 条数与 fail 条数, 只输出一行机器可读结论, 不要输出其他文字(推理放 reasoning)。"
              "格式(把尖括号占位替换为实际值): "
              "VERDICT=<PASS或FAIL> ACC=<0.0-1.0> TRACE=<0.0-1.0> COMP=<0.0-1.0> EVQ=<0.0-1.0> EFF=<0.0-1.0> "
              "PASS_COUNT=<整数> FAIL_COUNT=<整数>"
              "判定: 任一 fail 项存在或需求覆盖不全 → VERDICT=FAIL; 全部 pass 且覆盖全 → PASS。"
              f"\n\n逐条判定:\n{sel}")
    raw = post({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                "temperature": 0, "max_tokens": 8192}, timeout=300)
    msg = raw["choices"][0].get("message", {})
    content = (msg.get("content") or "").strip()
    # content 仍空时, 末行可能落在 reasoning 尾部(裁判把结论写进了思考)
    if not content:
        rsn = (msg.get("reasoning") or "").strip()
        m = re.search(r"(VERDICT=\w+(?:[^\n]*)?FAIL_COUNT=\d+)", rsn[-500:]) if rsn else None
        content = m.group(1) if m else ""
    return content

def parse_line(line):
    """严格解析: 机器行必须带边界(防 'PASS|FAIL' 回声误匹配)。"""
    m = re.search(r"VERDICT=(PASS|FAIL)(?=\s|ACC=|$)", line)
    if not m:
        return None
    fields = {"verdict": m.group(1)}
    for k in ("ACC", "TRACE", "COMP", "EVQ", "EFF"):
        km = re.search(rf"{k}=(\d+(?:\.\d+)?)(?=\s|$)", line)
        if km: fields[k] = float(km.group(1))
    pm = re.search(r"PASS_COUNT=(\d+)", line)
    fm = re.search(r"FAIL_COUNT=(\d+)", line)
    fields["PASS_COUNT"] = int(pm.group(1)) if pm else None
    fields["FAIL_COUNT"] = int(fm.group(1)) if fm else None
    return fields

def local_fallback(draft, n_req, req_ids):
    """机械兜底: 裁判草稿里逐条判定齐全(按需求序号 1..n, 行首 序号. + 行内首个 pass/fail)
    但机器行缺失时, 本地统计出 verdict。只认裁判写下的判定词, 不脑补;
    缺任何一条 → 返回 None (fail-closed)。
    兼容: 需求行写成 "E1：pass" 无序号时, 用需求标识 E-id 行首匹配兜住。"""
    if not n_req:
        return None
    req_ids = req_ids or [str(i) for i in range(1, n_req + 1)]
    verdicts, missing = {}, []
    for i in range(1, n_req + 1):
        pats = [rf"^\s*{i}\s*[.、]\s*.*?\b(pass|fail)\b"]  # 序号行: 1. E1：pass
        eid = req_ids[i - 1]
        if re.fullmatch(r"E\d+", eid or "", re.I):
            pats.append(rf"^\s*{eid}\s*[:：]?\s*\**\s*(pass|fail)\b")  # E-id 行: E1：pass
        found = None
        for p in pats:
            m = re.search(p, draft, re.I | re.M)
            if m and (found is None or m.start() < found[0]):
                found = (m.start(), m.group(1).lower())
        if found:
            verdicts[i] = found[1]
        else:
            missing.append(i)
    if missing:
        return None
    fails = [i for i in range(1, n_req + 1) if verdicts[i] == "fail"]
    passes = n_req - len(fails)
    return {
        "verdict": "FAIL" if fails else "PASS",
        "ACC": None, "TRACE": None, "COMP": None, "EVQ": None, "EFF": None,
        "PASS_COUNT": passes, "FAIL_COUNT": len(fails),
        "source": "local_count",
        "note": f"机器行缺失, 由裁判草稿逐条判定本地机械统计(行首序号/E-id 行首个 pass/fail; fail项: {fails or '无'})",
    }

if __name__ == "__main__":
    reqs = open(sys.argv[1], encoding="utf-8").read()
    paths = sys.argv[2:]
    evid_full = read_evidence(paths)[:EVID_GLOBAL]
    evid_summary = summarize_evidence(paths)  # 全文件紧凑摘要, 供 itemize
    n_req, req_ids = count_requirements(reqs)
    key = load_key()
    ts = time.strftime("%Y%m%d-%H%M%S")
    v = {"ts": ts, "judge": MODEL, "answer": "", "machine": None, "items": None}

    # 主路径: 逐条拆分判定(稳定, 每条独立小请求) + 本地机械聚合
    rlines = requirement_lines(reqs)
    if rlines and n_req and len(rlines) == n_req:
        items = itemize(rlines, evid_summary, key)
        v["items"] = items  # 裁判逐条判定原文, 全程可追溯
        v["machine"] = aggregate(items, n_req)
        # 逐条理由进 answer, 便于人工复核
        v["answer"] = "\n".join(
            f"{i}. {req_ids[i-1] if req_ids else i}: {items[i]['verdict']} — {items[i]['reason']}"
            for i in sorted(items) if i <= n_req)
    else:
        # 需求无法逐条抽取时退回草稿式评审 + 合成 + 本地兜底(旧路径, 保底可用)
        draft, have_line = judge_review(reqs, evid_full, key)
        if draft:
            v["answer"] = ("[content]\n" if have_line else "[reasoning-draft]\n") + draft[:8000]
        if have_line:
            fields = parse_line(draft)
            v["machine"] = fields if fields else {"verdict": None, "error": "verdict_line_unparseable"}
        else:
            synth = synthesize(draft, n_req, key)
            fields = parse_line(synth) if synth else None
            if fields:
                if n_req and fields["PASS_COUNT"] is not None and fields["FAIL_COUNT"] is not None \
                   and fields["PASS_COUNT"] + fields["FAIL_COUNT"] != n_req:
                    fields["error"] = f"count_mismatch (PASS+FAIL={fields['PASS_COUNT']+fields['FAIL_COUNT']} != 需求项 {n_req})"
                    fields["verdict"] = None
                v["machine"] = fields
            else:
                fb = local_fallback(draft, n_req, req_ids)
                v["machine"] = fb if fb else {"verdict": None, "error": "judge_produced_no_output"}

    out = f"{OUTDIR}/verdict-{ts}.json"
    json.dump(v, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(v["machine"])
    print(f"\nverdict saved: {out}")
