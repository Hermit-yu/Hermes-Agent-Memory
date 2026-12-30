---
name: hindsight-memory-ops
description: Hindsight ingest + dedupe + verify after every load.
version: 1.0.0
author: 智妍
license: MIT
metadata:
  hermes:
    tags: [memory, hindsight, verify, dedupe]
    related_skills: [llm-wiki]
---

# Hindsight 记忆系统运维

## 铁律：只收「重要且有实际作用」的内容（入库前必须过质量门）

**每条候选内容必须先过 `/root/.hermes/scripts/hindsight/gate.py` 的质量门（G1–G8），`ACCEPT` 才允许 retain，`REJECT` 连同理由写入 `/root/.hermes/hindsight/rejects.jsonl` 日志，禁止直接入库。**

| 规则 | 要求 |
|---|---|
| G1 | 有出处（source 在白名单 + ref 非空） |
| G2 | 够具体（≥60 字；或含命令/路径 ≥30 字） |
| G3 | 非临时状态（排除「刚刚/今天/进度/稍后」类；**常驻排程不算**——「每日 03:30」「周一 09:10」这类固定计划是长期规则，不能因含时间就判临时） |
| G4 | 非纯数据（数字占比 <35%） |
| G5 | 不含密钥（sk-/ghp_/PRIVATE KEY/password=） |
| G6 | 有实际作用（含命令、路径、规则词、坑/教训/步骤/为什么） |
| G7 | 非已下线项目内容（云瞳/橘猫/KPanel/167 已停：除墓碑和跨项目教训外一律拒） |
| G8 | 非任务流水账（交付自验/验证结果/含 commit sha/check.sh/go test/HTTPS 200 这类一次性过程记录拒收；带「规则/教训/坑/根因」的经验保留） |

**G7 判定**：`DEAD_PROJ`（云瞳|yuntong|橘猫|orangecat|KPanel|PanelLite|167）命中 且 无 `TOMB_MARK`（全拆/已过期/仅遗留/另改 DNS/只蒸馏/坑及解法/教训/复犯…）→ REJECT。墓碑和跨项目教训（如 ufw canary 教训、AGPL 只蒸馏思想、ANSI/OSC 三坑）必须放行。

**G8 判定**（2026-12-28 加）：`LOG_MARK`（交付自验|验证结果|check.sh|go test|提交 <sha>|HTTPS 200|已推送|全绿）命中 且 无 `KEEP_MARK`（规则|必须|禁止|一律|不要|坑|教训|根因|为什么）→ REJECT。理由：调研结论「不写一次性/短期内容」，任务流水账进长期库只会稀释召回。

**关键词规则的英文误命中（踩过）**：中文文本里的技术术语会吃进裸英文子串——`UI` 命中 `QUIC`（曾误伤 139 隧道条目），`167` 靠**文档级**匹配误伤「139 hysteria2 UDP 57689」条目（其所属文档含「167 enable」教训）。写法：①英文 token 带词界或上下文（`\b167\b`、`UI[ \t]*对齐`），别用裸短英文词（UI/IO/IP）；②关键字匹配尽量落在**单元文本**上，别用文档级兜底——文档含关键词不代表每个单元都该判死，宁可漏不可误删（漏了下次 dry-run 还能抓，误删要回滚）。

**存量清理**：已入库的旧死项目细节用 `prune_dead.py` 一次性清（`--dry-run` 先看清单，真删自动备份到 `prune-dead.jsonl`）。**外键是 `ON DELETE CASCADE`（实测）**：`DELETE FROM memory_units WHERE id IN (...)` 会级联删掉 `unit_entities` / `memory_links`，不必先删子表（若哪天级联被改掉再补）。另：脚本里若用「先判断再打印」的双次调用（如 `q(sql) if q(sql)`），DELETE 会被跑两遍、第二次返回 0 行，输出看着像「什么都没删」——判断数量要看库计数，别看 DELETE 行数。**注意**：库是派生存储，源头在 MEMORY.md；若源头仍有死项目条目，gate G7 会在下次 ingest 拦下，不会重进。

## 删除错误 / 旧版本记忆（发现就删，不等确认）

哥哥 2026-12-28 令：Hindsight 里发现**旧版本 / 不正确 / 与实际不符**的条目，直接删并修源头，不等确认。

1. **定位**：`docker exec hindsight-db psql -U hindsight_user -d hindsight_db -t -A -F'|' -c "SELECT id, left(replace(text,E'\\n',' '),150) FROM memory_units WHERE text ILIKE '%关键词%' ORDER BY created_at;"`，再看 `documents.original_text`。
2. **删除**：`DELETE FROM memory_units WHERE id IN ('...','...');` —— 外键 ON DELETE CASCADE，子表自动清。
3. **修源头**（不修，下一轮 ingest 会把错内容再灌回来）：
   - `MEMORY.md` / `USER.md` 原文改成正确表述（`memory` 工具 patch）；
   - `documents.original_text` 同步改成新文本；
   - `ingest-state.json` 的 `ingested` 键是 `sha1(空白归一化后的文本)`：删旧哈希、把新哈希指向同一 ref，否则新文本被当成新条目再入一份（改前备份 state 文件）。
4. **验证**：错误短语计数为 0；`recall.py` 复测前几条是正确版本。更正语境里提到旧值的行（「此前记为…」「不是…」）可以留。
5. **坑**：`hindsight_retain` 的更正有时会被**追加到原错条文本后面**（变成「错内容 + 更正」），所以更正后仍要删掉那条错条，保留独立的更正条。只删明确错误的；正确的同义重复（同事实不同表述）不算错误，不删。

来源白名单：`memory / user / ledger / skill / wiki-query / doc-verified`。自测必须 `gate.py --selftest` 19/19 通过（每条规则都能在坏样本上开火；新增规则要同时加夹具）。

## 编辑常驻记忆（MEMORY.md / USER.md）的坑

- **条目靠独占一行的 `§` 切分**：上一行若没有换行结尾，`§` 会黏在行尾，新条目被并进上一条、ingest 里根本不出现。追加后必须 `re.split(r"^§\s*$", text, flags=re.M)` 数条目数确认。
- **上限是字符数不是字节数**：`memory_char_limit` 按 `len(text)` 算，`wc -c` 是字节（中文 3 字节）。算占用率用字符，用字节会虚报 2–3 倍。
- **改完要重跑 ingest 并复验**（`ingest.py` → `recall.py` 看 top1），Hindsight 是派生库；同时注意报告/审计文本里提到旧值会被当成新条目灌进来，按流水账删掉。
- 体检 → 落实的完整顺序与清理脚本见 `references/memory-audit.md`。

**LLM-Wiki 侧同一条铁律由它自己的每周 Lint 强制**（`wiki-每周Lint审计` cron）：缺 frontmatter、无来源、单源却标高置信度的页会被审计出来。

## 自动链路（每日 03:30，绿静默红播报）

```bash
bash /root/.hermes/scripts/hindsight-daily.sh   # = ingest.py 全量增量 + health.py
```

- `ingest.py`：读 MEMORY/USER 条目、LEDGER 行、wiki queries → 过 gate → **逐条** retain（>250 字先拆块、429 退避 25s、其他 5s、3 次失败落 `pending.jsonl` 绝不静默丢）→ dedupe --near → verify。按整条哈希记账，超长才在入库时拆。
- 状态文件只在**跑完那一刻**落盘：中途 kill 会丢掉本轮内存里的进度，重跑会重灌一遍已入库条目，靠 dedupe --near 清重影（可接受，别为此频繁中断）。
- `health.py`：API 可达 + 节点数 ≥300 + verify 100% + 增量 ≤48h + `pending.jsonl` 为空；非 0 退出码 = 异常，cron 才播报。pending 非空必须算异常，否则失败留存会被「绿」掩盖。
- **服务可用性**：`hindsight-app` 容器在 compose 里必须有 `restart: unless-stopped`（db 有 `restart: always`，app 默认没有 → 容器一停就永远躺着）；`hindsight-daily.sh` 跑之前先探活 `curl -sf .../banks/zhiyan-mem/stats`，不通就 `docker compose up -d` 等最多 60s 再跑 ingest。改 compose 前先备份 `.bak-<日期>`。

**汇报口径（12-25 哥哥立）**：报入库结果时不能只给单元数/文档数这类聚合数字，**必须同时给出可指认的实物**——过质量门的源条目（带 `source`/`ref`）和库里实际存下的 fact 文本。只有数字等于没有交付。
- cron `517993b8f0ab`（每日 03:30，no_agent）：stdout 空 = 静默，异常才发消息。

## When to Use

- 向 Hindsight 灌入或补灌任何记忆内容（先 `ingest.py --dry-run` 看会进什么/拒什么）
- 排查 Hindsight 召回不准、返回 0 条、retain 报错
- 检查记忆库与事实源是否对齐（`health.py`）
- 回答「以前怎么配的/为什么这么定」之前 → **召回入口**（见下）

部署在 `/data/hindsight`（docker compose：`hindsight-app` + `hindsight-db`），bank = `zhiyan-mem`，API `http://localhost:8888/v1/default`。

## 铁律：入库后必做两件事

每次 retain 内容之后，**必须**依次跑：

```bash
cd /data/hindsight
python3 dedupe_hindsight.py --apply --near   # 去重（完全重复 + 近似重复）
python3 verify_hindsight.py                  # 对齐验证，必须 100% 命中
```

任一不达标就不算入库完成。这与 LLM-Wiki 的 lint/verify 同级纪律。

## 入库要点

- **批量上限 4 条**：一次 retain 超过 4 条约 40% 概率 500。`ingest_batch.py`（自适应降级 4→2→1）/ `retry_missing.py`（单条重试）是**遗留脚本**；现行 `ingest.py` 已改为逐条 + 退避 + 拆分，别再改回批量。
- **单条内容 ≤ 250 字**：超长先按句号/分号拆分，否则 400 `inference request is invalid`。
- **retain 是提炼改写**：`memory_units.text` 不等于原文，所以「原文精确匹配」判断是否入库会误报全缺失。核对只能用语义召回。

### 手工入库：外部文章/资料的事实（不走 ingest.py）

文章、外部资料的事实不在 MEMORY/USER/LEDGER/wiki-query 四个自动来源里，要走同一条门手工灌：

1. **过门**：`from gate import judge; judge({"text": ..., "source": "doc-verified", "ref": "wiki/concepts/<page>.md"})`。source 白名单里有 `doc-verified`，ref 指到 wiki 概念页。
2. **每条必须带「规则词」**：纯概念描述（没有 规则/必须/坑/步骤/路径/为什么）会被 G6 拒。把内容写成「结论 + 一句可执行规则」再送门。
3. **入库**：`POST http://localhost:8888/v1/default/banks/zhiyan-mem/memories`，body `{"items":[{"content": "<text>"}]}`。逐条发——单条 10–30s（服务端 LLM 提炼），十几条就会超过 terminal 默认 180s 超时，要显式设 `timeout` 600。
4. **断点续跑**：超时后先查已进去的，再补剩下的——`docker exec hindsight-db psql -U hindsight_user -d hindsight_db -t -A -c "SELECT left(replace(original_text,E'\\n',' '),20) FROM documents WHERE created_at > now() - interval '60 minutes';"`，对比待入库文本前 20 字，只发没进去的。
5. **记账**：把 `sha1(空白归一化后的文本)` → ref 写进 `ingest-state.json` 的 `ingested`（改前备份），否则以后同样文本进了 wiki queries 会被 ingest.py 再灌一遍。
6. **收尾**：`cd /data/hindsight && python3 dedupe_hindsight.py --apply --near && python3 verify_hindsight.py`。注意 `verify_hindsight.py` 只校验静态 `facts.json` 里的老条目，不含新条目——新条目用 psql 计数或 `recall.py` 确认。

## 召回入口（代理要查历史记忆就用这个）

```bash
python3 /root/.hermes/scripts/hindsight/recall.py "关键词" --limit 5
python3 /root/.hermes/scripts/hindsight/recall.py --self-test   # 链路自检
```

**什么时候调用**：用户问「以前怎么配的 / 为什么这么定 / 上次怎么解决的」，或要改一个以前动过的系统（防火墙、隧道、证书、cron 网格）之前，先召回一次再动手。

- 服务端**不认 `limit`**（静默忽略），用 `max_tokens: 1500` 控返回量；`limit` 只做客户端截断。
- **相关度看 `scores.semantic`，不是 `scores.final`**：`final` 被关键词加成后全部 ≥1.0，没有区分度；实测相关 0.52–0.71、无关 0.385，所以脚本用 `semantic ≥ 0.45` 过滤、按 semantic 排序。低于阈值的直接返回「库里没有相关条目」。
- `rerank: true` 在当前 rrf 配置下会导致返回 0 条，别开。
- 召回失败时兜底：`session_search` + 记忆文件 + wiki `queries/`。

## recall 原始接口参数

正确用法：

```bash
curl -s -X POST "$API/banks/zhiyan-mem/memories/recall" \
  -H 'Content-Type: application/json' \
  -d '{"query":"...","max_tokens":1500}'
```

- `max_tokens` 控制返回量（300 太小会返回 0 条）。
- `rerank: true` 当前配置（rrf）下会导致返回 0 条，别开。
- 分数范围约 0.1–1.1，相关结果通常 ≥1.0。

## embedding 模型

**必须用中文模型** `BAAI/bge-small-zh-v1.5`（512 维）。默认 `all-MiniLM-L6-v2` 是英文模型，中文向量区分度为零（所有分数挤在 0.98–1.10），语义检索等于失效。

换模型必须清空 `memory_units`（维度不兼容），且要重新灌入全部内容。

## 环境变量（docker-compose.yaml）

- `HINDSIGHT_API_EMBEDDINGS_LOCAL_MODEL=BAAI/bge-small-zh-v1.5`
- `HINDSIGHT_API_RERANKER_PROVIDER=rrf`
- LLM 走 sensenova（custom provider），需浏览器 UA 绕过 WAF。

## 常用脚本

| 脚本 | 用途 |
|---|---|
| `~/.hermes/scripts/hindsight/gate.py` | 质量门（G1–G8，`--selftest` 19/19） |
| `~/.hermes/scripts/hindsight/ingest.py` | 增量入库（`--dry-run` 预演） |
| `~/.hermes/scripts/hindsight/health.py` | 健康门（API+节点+verify+增量时效） |
| `~/.hermes/scripts/hindsight/recall.py` | 召回入口（semantic ≥0.45） |
| `~/.hermes/scripts/hindsight/prune_dead.py` | 已下线项目存量清理（G7，--dry-run 先看） |
| `reports/memory-cleanup-20261228/cleanup.py p0|dedupe|logs|dead [--dry-run]` | 存量清理：过期断言 / 近重复 / 流水账 / 死项目（每次 apply 先备份 JSONL） |
| `ingest_batch.py [start] [end]` | 批量入库，自适应降级 |
| `retry_missing.py` | 补灌缺失，单条重试 |
| `dedupe_hindsight.py [--apply] [--near]` | 去重 |
| `verify_hindsight.py [阈值]` | 对齐验证 |
| `check_missing.py` | 粗查（仅参考，勿作准） |

## 备份与恢复

记忆库只有一份 PostgreSQL 卷，卷丢了全丢。备份链（已固化，crontab `30 4 * * *`）：

```bash
/data/hindsight/backup_hindsight.sh   # 也可跑 skill 内 scripts/backup_hindsight.sh
```

它做三件事：

1. `pg_dump -Fc` → `/data/hindsight/backups/hindsight-YYYYMMDD.dump`（保留 7 天）
2. 可读文本导出 → `memory_units-YYYYMMDD.json`（保留 7 天）
3. 最新文本覆盖到 `/root/Hermes-Agent-Memory/hermes-vps/hindsight/memory_units.json`，由仓库的 git 历史提供长期版本

**提交前必须先扫真实凭据模式**，再 add/commit/push：

```bash
grep -oE 'sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}' \
  hermes-vps/hindsight/memory_units.json
```

记忆文本里正常会出现“密钥/凭据/token”这类**词**（它们是规则描述），不算命中；只有上面这些真实值形态才算。

恢复：

```bash
docker exec -i hindsight-db pg_restore -U hindsight_user -d hindsight_db --clean --if-exists \
  < /data/hindsight/backups/hindsight-YYYYMMDD.dump
```

恢复后必须重跑 dedupe + verify 才算完成。

**边界要如实告知用户**：Hindsight 是主动灌入型，不自动记录聊天；所有备份终点是同一个 GitHub 仓库，账号层面仍是单点。

## 常见故障

- **批量降级会丢条目**：外层 `for i in range(0, n, 4)` 切片 + 内层 `for bs in (4,2,1)` 降级时，4 条失败降到 1 条只入库 1 条，**剩下 3 条被外层下一轮直接跳过**（实测 115 条只进了 51）。必须用指针 `while i < len(accepted)` + `i += len(part)`，失败跳过也要 `i += 1` 防死循环。
- **retain 400 `inference request is invalid`**：单条 >250 字。按句号类标点贪心拆成 ≤250 字的块再 retain（ingest.py 的 `split_long`），不要靠「缩短内容」硬凑。
- **retain 429 `rpm exhausted`**：sensenova 的 RPM 配额耗尽。退避 25s 再试（12-25 从 60s 降），只退 5s 等于白等一轮仍会撞。
- **retain 500**：多为瞬态，单条重试 3 次仍失败才落 pending 等下轮；不要用「批量太大」当解释——批量已改为逐条。
- **失败条目绝不静默丢**：批量降级（4→2→1）时外层切片会让尾部条目被下一轮跳过；失败条目要落 `pending.jsonl` 并由 health.py 计入异常，否则「绿」是假的绿。
- **`pkill -f` 匹配不到 ingest**：命令行是 `python3 /root/.../ingest.py`，`-f "python3 ingest.py"` 中间隔了路径会漏杀，要用 pid 显式 kill。
- **recall 返回 0 条**：`max_tokens` 太小，或开了 `rerank: true`。
- **recall 排序乱/什么都相关**：相关度看 `scores.semantic`（`final` 被关键词加成后全 ≥1.0，没区分度）；embedding 必须是 bge-small-zh。
- **recall 一次返回上百条**：服务端不认 `limit`，只能客户端截断。
- **容器 OOM**：模型加载占约 700MB，机器需 ≥2GB 空闲。
- **API 不可达 URLError / Connection refused**：先 `curl -sf http://localhost:8888/v1/default/banks/zhiyan-mem/stats` 确认是不是容器没起来（返回 200 才算活）；再查 compose 的 `restart:` 策略——app 默认没有，停了不会自己起来。修复：补 `restart: unless-stopped` + `docker compose up -d`；pending 里的条目下一轮 ingest 会自动补，不用手工重灌。
