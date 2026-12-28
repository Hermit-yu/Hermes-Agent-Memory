# 记忆体检（memory audit）：按「写记忆标准」查存量

体检是只读的：用户说「列出需要优化的部分」时就只列清单，不要边查边删。删改要走
「删除错误 / 旧版本记忆」那一节，而且先在报告里把每一条列出来等确认。

## 判定标准（8 条，来自 2025–2026 大厂 agent 负责人一手来源的调研）

1. **四类**：user（角色/偏好）· feedback（纠正与确认过的做法）· project（代码/git 看不出来的决定）· reference（去哪找东西）
2. **不写可推导的**：代码库、git 历史、文件路径能推出来的不要写
3. **不写一眼能看到、会过期的状态**：屏幕/接口当下就能读到的值不写
4. **不写一次性的**：只对本次任务有效的、过程进度、验证流水
5. **一条一事**：替换不叠加
6. **写可验证的**：路径、数字、命令；不写形容词
7. **写规则要带「怎么知道它成立」**：依据（实测/commit/日志）
8. **错的会被每个会话读到**：所以顶层（MEMORY.md/USER.md）要小、要准；错的直接删，别留

调研报告：`reports/context-memory-research-20261228/REPORT.md`（16 篇一手来源）。

## 查哪四层

| 层 | 位置 | 体检重点 |
|---|---|---|
| 常驻 | `~/.hermes/memories/MEMORY.md` · `USER.md` | 自相矛盾、死项目细节、和 wiki 重复、一条多事 |
| 长尾 | Hindsight `memory_units` | 过期断言、近重复、流水账、死项目 |
| 结构 | wiki（`/data/Hermes-Agent-KnowledgeBase/wiki`） | 是否被 MEMORY.md 整段复述（该用指针） |
| 源头 | 文档原文 / ingest-state 哈希 | 改了值但源头没改 → 下轮又灌回来 |

## 五类问题 + 怎么查

### 1. 过期断言（最高危，先查这个）

一个值改过之后，旧值条目往往还在，而且**召回时可能仍排第一**——更正条目存在 ≠ 修好。

```sql
-- 旧值断言（不含新值的才是纯旧值；同时含新旧的是更正语境，可留）
SELECT count(*) FROM memory_units WHERE text LIKE '%<旧值>%' AND text NOT LIKE '%<新值>%';
SELECT fact_type, left(text,120) FROM memory_units
 WHERE text LIKE '%<旧值>%' AND text NOT LIKE '%<新值>%' ORDER BY created_at;
```

**必须用召回复测排序**，不能只看 SQL 计数：

```bash
cd /data/hindsight && python3 /root/.hermes/scripts/hindsight/recall.py "<这个值是什么>" | head -3
```

实测教训：新值条目十几条，旧值 11 条，但 `recall.py` 第一条 0.83 是旧值，新值一条都没进前 5。

### 2. 近重复

按前 26 字分组，同前缀 ≥2 条即一组。实测约占全库 13%（138 组 / 292 行）——同一事实被
写成 world + observation + experience 三份。

```sql
SELECT left(text,26) AS k, count(*) c FROM memory_units GROUP BY 1 HAVING count(*)>1 ORDER BY c DESC LIMIT 20;
```

每组留最完整的一条，其余删。注意 world/observation/experience 三层本身有派生关系，
部分重复是设计使然，按「同一事实被写成多份」算会略高估——删前逐组看一眼。

### 3. 任务流水账

一次性过程记录，按标准第 4 条不该长驻。关键词：`交付自验|验证结果|提交 <sha>|check.sh|go test|已推送`。

```sql
SELECT count(*) FROM memory_units WHERE text ~ '交付自验|验证结果';
SELECT count(*) FROM memory_units WHERE text ~ '提交\s*[0-9a-f]{7}';
```

实测占比：交付自验/验证结果 ~5%，含 commit sha ~5%，check.sh/go test ~4%。
建议：删，或每个项目压成一条「最终状态 + 报告路径」。

### 4. 已下线系统的细节

按 `DEAD_PROJ`（云瞳/橘猫/KPanel/honcho/167）扫；**墓碑和跨项目教训留，纯运维过程删**。

```sql
SELECT fact_type, left(text,120) FROM memory_units
 WHERE text ~ '云瞳|yuntong|橘猫|KPanel|honcho' ORDER BY created_at DESC LIMIT 20;
```

### 5. 自相矛盾（MEMORY.md 内部 + 与 live state）

同一事实在文件里两处写法不同（例：版本检查 cron 一处写「周一 11:00」、一处写
「10:10 每月1号」），**不要靠读文本判谁对**，拿 live state 对：

```bash
hermes cron list | grep -A2 <job-id>     # 真实 schedule
hermes config get <key>                  # 真实值
ls -d ~/.hermes/profiles/*/ | wc -l      # 真实 profile 数
hermes --version                         # 真实版本
```

## 体检产出要求

- 报告：`/root/Hermes-Agent-Memory/reports/memory-audit-<YYYYMMDD>/REPORT.md`
- 复现脚本：同目录 `check.py` —— 统计 + 断言（旧值条数、重复组数、recall top1 是否旧值），
  退出码 0 = 报告里的数字都成立。`report_gate` 的 cmd_rc 证据直接跑它。
- 报告分档：**高**（会直接答错）/ **中**（占地方、拖慢召回）/ **低**（结构），每档给
  「位置 + 数字 + 违反哪条标准 + 建议动作」。
- 汇报前过 `report_gate`（RELEASE 才可汇报）。
- 不改任何记忆，除非用户点头；改的话按「删除错误 / 旧版本记忆」的 5 步走。

## 扫描脚本

`scripts/memory_audit_scan.py`（本 skill 内）：跑一遍输出 total / 旧值 / 流水账 / 重复组 /
死项目 计数，以及 `recall.py` 的 top1。先跑它定范围，再按上面的 SQL 逐类细查。

## 落实（audit → fix）：顺序与坑

顺序：**P0 过期断言 → P1 存量清理 → P2 常驻瘦身 → 长效（写进 gate）**。每步都要有实测复验（计数 + `recall.py` top1），不能只看脚本输出。

1. **先备份再删，备份放 `/root/backup/memory-cleanup-<date>/`，不进 git 仓库**——一份 700KB 的全量快照会把仓库永久撑大。备份按阶段分文件（`backup-<phase>.jsonl`），回滚按 id 灌回。
2. **清理脚本分四段**（`cleanup.py p0|dedupe|logs|dead [--dry-run]`，每次 apply 前自动追加备份）：
   - **p0 过期断言**：`text LIKE '%旧值%' AND NOT LIKE '%新值%'`，再叠加关键词（上限/配置键）过滤，避开「此前记为…」这类更正语境。
   - **dedupe 不能只按前 26 字分组**——同前缀里很多是不同事实。用「规范化文本（只留字母数字汉字）前 14 字」分组 + `difflib.SequenceMatcher` 相似度 ≥0.7 才删，组内留最长那条。实测阈值 0.8 只删 36 条，0.7 删 182 条（0.7–0.8 区间全是同一事实的改写）。
   - **logs**：`交付自验|验证结果|check.sh|go test|提交 <sha>|HTTPS 200` 命中、且开头无「规则/必须/禁止/一律/不要/坑/教训/根因」才删（那是经验，不是流水账）。
   - **dead**：复用 gate 的 `DEAD_PROJ` / `TOMB_MARK`。
3. **删完必须重跑 ingest 并复验**：Hindsight 是派生库，MEMORY.md 改过之后 ingest 会重新灌（这是对的）；但要再查一遍旧值计数——**审计/汇报文本里提到旧值，会被当成新条目灌进来**（例：「删了 25000 的 11 条」）。这类过程记录按流水账删掉。
4. **MEMORY.md 追加条目的分隔符坑**：条目靠独占一行的 `§` 切分；上一行若没有换行结尾，`§` 会黏在行尾，新条目被并进上一条、ingest 里根本不出现。改完用 `re.split(r'^§\s*$', text, flags=re.M)` 数条目数确认。
5. **上限是字符数不是字节数**：`memory_char_limit` 按 `len(text)` 算，`wc -c` 是字节（中文 3 字节）。算占用率用字符；用字节算会虚报 2–3 倍。
6. **长效**：把这次判定的规则写进 `gate.py`（如 G8），selftest 加夹具跑通，再同步 wiki 页与 skill；下次 ingest 才自动拦。
