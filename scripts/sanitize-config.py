#!/usr/bin/env python3
"""把活侧 config.yaml 脱敏成仓库里的 config.yaml.example（密钥一律替换为 ${ENV} 占位）。

规则：键名含 key/token/secret/password/passwd 且值不是 ${...} 形式的 → 替换为 ${REDACTED}。
输出保留结构，便于灾难恢复时对照。
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
SECRET_KEY = re.compile(r"(api_key|apikey|token|secret|password|passwd|credential)", re.I)
VAR = re.compile(r"^\$\{?[A-Z0-9_]+\}?$")

out = []
for line in open(src, encoding="utf-8"):
    m = re.match(r"^(\s*)([A-Za-z0-9_.-]+):\s*(.+?)\s*$", line)
    if m and SECRET_KEY.search(m.group(2)):
        val = m.group(3).strip().strip('"').strip("'")
        # 纯数字/布尔是配置量（如 proactive_prune_tokens），不是凭据，不脱敏
        is_scalar = bool(re.match(r"^-?\d+(\.\d+)?$", val)) or val.lower() in ("true", "false")
        if not VAR.match(val) and not is_scalar and val not in ("", "null", "~"):
            out.append(f"{m.group(1)}{m.group(2)}: ${{REDACTED}}\n")
            continue
    out.append(line)

open(dst, "w", encoding="utf-8").write("".join(out))
print(f"sanitized -> {dst}")
