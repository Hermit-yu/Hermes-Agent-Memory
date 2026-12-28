#!/usr/bin/env python3
"""skill-eval — 技能的单元测试（盲评 + 跨模型裁判）。

抄土豆姐的 eval 流程：
  1. rubric（3–6 条）只给裁判看
  2. 每个候选在「脱敏目录」里跑同一道有机任务（目录名不含 eval/test/judge 字样）
  3. 候选并行、互不可见
  4. 裁判来自另一个模型家族，只看到 A/B 标签，看不到模型名
  5. 你读每个输出，和裁判对照，再决定 promote 不 promote

用法：
  python3 scripts/skill-eval.py --config <config.json> [--out <dir>]

config.json:
{
  "name": "crontab-merge-ablation",
  "task": "用户说：……。只输出脚本。",
  "rubric": ["……", "……"],
  "candidates": [
    {"name": "with-skill", "system": "/path/to/SKILL.md"},
    {"name": "without-skill", "system": ""}
  ],
  "candidate_model": {"base": "https://...", "model": "...", "key_env": "..."},
  "judge_model": {"base": "https://...", "model": "...", "key_env": "..."}
}

输出：<out>/<name>-<ts>/{report.md, report.json, proj-alpha/answer.md, ...}
退出码：0 跑完（不论分数）；2 配置/接口错误。
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/122.0 Safari/537.36")
ENV_FILE = "/root/.hermes/.env"


def load_env():
    env = {}
    try:
        for line in open(ENV_FILE, encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                env[k] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return env


def chat(base, model, key, system, user, max_tokens=8000, timeout=180, retries=2):
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": user})
    body = json.dumps({"model": model, "messages": msgs,
                       "max_tokens": max_tokens, "temperature": 0.2}).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + key,
                                          "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read())
    ch = d["choices"][0]
    msg = ch["message"]
    content = msg.get("content") or ""
    if not content and ch.get("finish_reason") == "length" and retries > 0:
        return chat(base, model, key, system, user, max_tokens=max_tokens * 2,
                    timeout=timeout, retries=retries - 1)
    if not content:
        return f"（无 content；finish_reason={ch.get('finish_reason')}，可能 max_tokens 不够）"
    return content


def sanitize_names(n):
    """候选目录名：项目形状，不含 eval/test/judge 字样。"""
    pools = ["proj-alpha", "proj-beta", "proj-gamma", "proj-delta", "proj-epsilon"]
    return pools[n % len(pools)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default=os.path.expanduser("~/reports/skill-evals"))
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    env = load_env()
    name = cfg.get("name", "eval")
    ts = time.strftime("%Y%m%d-%H%M%S")
    out = os.path.join(args.out, f"{name}-{ts}")
    os.makedirs(out, exist_ok=True)

    cm = cfg["candidate_model"]; jm = cfg["judge_model"]
    ckey = env.get(cm["key_env"]); jkey = env.get(jm["key_env"])
    if not ckey or not jkey:
        print("缺 API key：", cm["key_env"], jm["key_env"]); return 2

    # 1) 候选跑（脱敏目录）
    answers = {}
    for i, cand in enumerate(cfg["candidates"]):
        label = sanitize_names(i)
        sys_text = ""
        if cand.get("system"):
            sys_text = open(cand["system"], encoding="utf-8").read()
        try:
            ans = chat(cm["base"], cm["model"], ckey, sys_text, cfg["task"])
        except Exception as e:
            ans = f"（调用失败：{type(e).__name__}: {e}）"
        d = os.path.join(out, label)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "answer.md"), "w", encoding="utf-8").write(ans)
        answers[cand["name"]] = ans

    # 2) 盲评：A/B 标签随机，裁判看不到模型名
    names = [c["name"] for c in cfg["candidates"]]
    random.shuffle(names)
    labels = {n: ("A" if i == 0 else "B") for i, n in enumerate(names)}
    judge_input = "\n\n".join(
        f"### 候选 {labels[n]}\n{answers[n]}" for n in names)
    rubric_txt = "\n".join(f"{i+1}. {r}" for i, r in enumerate(cfg["rubric"]))
    judge_prompt = (
        "你是独立评审。按下面的评分标准给两份产出打分（每项 0-10），"
        "只输出 JSON：{\"scores\":{\"A\":{...},\"B\":{...}},\"winner\":\"A|B|tie\",\"notes\":\"...\"}\n\n"
        f"评分标准：\n{rubric_txt}\n\n"
        f"任务：{cfg['task']}\n\n{judge_input}")
    try:
        raw = chat(jm["base"], jm["model"], jkey, "", judge_prompt, max_tokens=1200)
    except Exception as e:
        print("裁判调用失败：", e); return 2
    # 解析 JSON：去 ``` 围栏 → 取 {…} → 失败再正则兜底
    verdict = None
    try:
        s = raw.strip()
        if s.startswith("```"):
            s = s.strip("`")
            s = s[s.index("{"):]
        s = s[s.index("{"):s.rindex("}") + 1]
        verdict = json.loads(s)
    except Exception:
        pass
    if verdict is None:
        import re as _re
        m = _re.search(r'"winner"\s*:\s*"(A|B|tie)"', raw)
        verdict = {"winner": m.group(1) if m else "?", "notes": "JSON 解析失败，正则兜底",
                   "raw": raw[:2000]}

    # 3) 报告
    rep = {
        "name": name, "time": ts, "task": cfg["task"], "rubric": cfg["rubric"],
        "candidates": names, "labels": labels,
        "verdict": verdict,
        "candidate_outputs": {n: answers[n][:4000] for n in names},
    }
    json.dump(rep, open(os.path.join(out, "report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    lines = [f"# 技能评测：{name}", "", f"- 时间：{ts}", f"- 任务：{cfg['task']}", "",
             "## 评分标准", ""] + [f"- {r}" for r in cfg["rubric"]] + ["",
             "## 候选（盲评标签）", ""]
    for n in names:
        lines.append(f"- {n} → {labels[n]}")
    lines += ["", "## 裁判结论", "", "```json", json.dumps(verdict, ensure_ascii=False, indent=1), "```", "",
              "## 候选产出（节选）", ""]
    for n in names:
        lines += [f"### {n}", "", "```", answers[n][:1500], "```", ""]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(lines))

    print(json.dumps({"out": out, "winner": verdict.get("winner"),
                      "labels": labels}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
