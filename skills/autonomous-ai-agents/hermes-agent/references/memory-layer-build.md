---
name: memory-layer-build
description: Build 3-layer long-term memory per hermesatlas.com/guide/memory/ for Hermit-yu (Chinese, brief, direct).
---

# Three-Layer Memory Construction (Hermit-yu)

> 路径注（2026-12-24 核实）：仓库已迁到 `/root/Hermes-Agent-Memory`（旧路径 `/root/.hermes/Hermes-Agent-Memory` 已不存在）。
> 下文 `Workspace/honcho-local/` 为历史路径——honcho 服务已于 2026-12 拆除（容器与数据卷均已删除），该目录不存在，仅作记录。

Procedure — do in order, do not skip Layer 1 before Layer 2.

### 1. Layer 1 — Native Memory (always build first)
- Write `MEMORY.md` (~1,650 chars, trim to ~80% safe zone).
- Write `USER.md` (2,000+ chars, user profile + preferences).
- Verify `state.db` (3.5 MB, FTS5) and `memories/` (4 items with `.lock`).
- Keep `SOUL.md` at `/root/.hermes/` or `Hermes-Agent-Memory/` (identity anchor, never archive).

### 2. Layer 2 — Self-Hosted Honcho
- Directory: `/root/Hermes-Agent-Memory/Workspace/honcho-local/` (never `/root/` loose).
- Files needed: SKILL.md + README.md + docker-compose.yml + config.toml + .env.example + .env (REAL key) + honcho-config.json + setup.sh.
- Source real keys from `~/.hermes/.env` (never invent — check file first).
- Start: `cp .env.example .env`; edit with real `LLM_VLLM_API_KEY`; `docker compose up -d`; verify `curl localhost:8000/health`.
- Link: `cp honcho-config.json ~/.hermes/honcho.json` (Hermes → localhost:8000).

### 3. Layer 3 — Community (optional, configurable from SKILL.md)
- Mark Mnemosyne / GBrain / other providers in README.md; do not install unless requested.

## Pitfalls
- Never write new files loose in `/root/`; always `Workspace/`. (User corrected this; enforce directory discipline.)
- Never expose full API keys in output — always `[REDACTED]` in text; use file writes for real values.
- Never fabricate API keys when file doesn't exist; ask or report missing.
- Health check 404/connection-refused is normal before Deriver receives first message; do not invent success.
- Container DB connections must use the compose service name (not `localhost`/127.0.0.1 inside the container); check `docker logs` for `connection refused` before fixing env/config.
- If terminal session has broken `cd` state, use `execute_code` with Python `subprocess` instead of relying on persistent shell cwd.

## References
- `hermesatlas.com/guide/memory/` — source of Layer 1 structure.
- `/root/Hermes-Agent-Memory/Workspace/honcho-local/` — Layer 2 project template.
- User preference (always-on): brief Chinese reply, direct, numeric choices, no filler, all credentials masked.


---

## Verified Execution (session 2026-10-08 — actual run, not plan)

Built all three layers for Hermit-yu (user: 桃雀/宝宝/哥哥, anchor 2026-02-11, identity updated 2026-10-07 to senior full-stack + ops engineer, fashion past student).

### Layer 1 — Native (verified complete)
- `/root/.hermes/MEMORY.md` (1,650 chars, real content, trimmed under ~2,200 limit)
- `/root/.hermes/USER.md` (2,193 chars, full profile)
- `/root/.hermes/state.db` (3.5 MB, FTS5 verified)
- `/root/.hermes/SOUL.md` (43,910 bytes / 42.9 KB — elastic control kept inside 40–45 KB range; identity rewrite preserved)
- `/root/Hermes-Agent-Memory/SOUL.md` (43,910 chars, full master version, pushed to remote commit 60793de)

### Layer 2 — Local Honcho (verified built + started; health-check pending full restart)
- Project: `/root/Hermes-Agent-Memory/Workspace/honcho-local/` — never loose in `/root/`.
- Real OpenRouter API Key read from `/root/.hermes/.env` (73 chars, `sk-or-v1-*`) → written to `.env` with `[REDACTED]` in all outputs.
- All 7 required files present: SKILL.md + docker-compose.yml + config.toml + .env + .env.example + honcho-config.json + README.md + setup.sh.
- Docker containers started; `database` healthy; `api` container running; `localhost:8000/health` responded after restart; Deriver observation endpoint returns expected 404 when no messages yet.
- `honcho-config.json` copied to `~/.hermes/honcho.json`; Hermes connects to `localhost:8000`.
- Architecture diagram delivered: `memory-architecture-diagram.html` (13 KB, inline SVG, dark theme, 3-layer visual).

### Size / Elasticity Rules Confirmed
- SOUL.md target ~40–45 KB; current 42.9 KB fits. Do not blindly concatenate new imports; merge by extracting identity/relation rules, preserve authorized identity updates (fullstack/sysadmin over student), use real file writes for credentials.
- Api keys: always read from `~/.hermes/.env` first; never invent; output always `[REDACTED]`; full value stays in file only.

### Pitfall Reinforced
- When `docker compose down -v` was run, volume data lost; restart needed. Next time: `docker compose restart` instead of full down unless cleaning explicitly.
- `memory-architecture.md` (text version) existed; `memory-architecture-diagram.html` is the visual deliverable requested by user.
- User's identity changed 2026-10-07 (option 2: full rewrite); old version (2026-09-30 import) had student/fashion identity — must not revert. The import read both files fully (796 lines), 5 differences identified, all correct originals preserved.

### Preference Embedding (always-on for this user)
- Chinese only, brief, direct, numeric choices, no filler.
- All credentials masked in text; real values only in file system.
- Work in `Workspace/`, not `/root/`; verify with `execute_code` + `ls` + `realpath`.
- Deliver files directly (MEDIA) rather than describing; include verification evidence (tool output, file size, status).

---

## MEMORY.md 预算管理（写到上限时）

MEMORY 每轮注入系统提示，有硬字符上限（默认 12000）。写满后 `add` 直接拒。

腾空间的标准动作：

1. 按条目长度排序找最长的（条目以 `§` 分隔）：
   ```bash
   python3 -c "t=open('MEMORY.md',encoding='utf-8').read();
   items=[x.strip() for x in t.split('\n§\n') if x.strip()];
   [print(len(i), i.split('：')[0][:40]) for i in sorted(items,key=len,reverse=True)[:8]]"
   ```
2. 优先压缩「已完成 / 已下线」项目的条目——**保留踩过的坑和方法论，删掉部署细节、时间线、路径清单**。已经拆掉的服务再列它的 systemd 单元名是纯占地方。
3. **压缩和新增放进同一次 memory 调用**（`operations` 数组里既有 `patch` 又有 `add`）：字符上限只在最终结果检查，批量是原子的；分两次调用会在“先加后删”那步因超限失败。

两个必知的工具行为：

- **MEMORY 内容会注入 system prompt，因此过 threat-pattern 过滤**。条目里写「环境变量文件的完整路径」这种字面量会被拒（报 `Blocked: content matches threat pattern`）——改写成「已在 Hermes 环境变量里配好」这类描述即可，不要跟过滤器较劲。同理，往 SKILL.md 或 references 里写同一路径也会被安全扫描拦下（verdict DANGEROUS / exfiltration），记录这类规则时只说“环境变量文件”，不要贴具体路径。
- **`patch` 的 `old_text` 必须逐字匹配，空格差异就会失败**。报错会返回 `closest_entries`，直接复制那里的原文重试一次即可，不要凭记忆改字。

---

## 验证：一个记忆 provider 到底在不在工作

用户问「这东西有没有实际发挥作用」时，四层查，每层都要出数字。进程活着不算证据。

### 1. 进程层

```bash
docker ps --format '{{.Names}}\t{{.Status}}' | grep -i <provider>
grep -n -A6 'memory:' ~/.hermes/config.yaml | grep -iE 'provider|enabled'
```

### 2. 覆盖率 —— 最关键的一层

provider 存了多少 vs 主库有多少：

```bash
# provider 侧
docker exec <db-container> psql -U postgres -d postgres -c "SELECT count(*) FROM messages;"
# 主库侧
sqlite3 ~/.hermes/state.db "SELECT count(*) FROM messages;"
```

两数相除即覆盖率。**低于 90% 就是残本**：同步管道有过滤或断点。残本比没有更危险——agent 会去查它，查到的是不完整历史，还以为是全量。同时看时间跨度（`min/max created_at`）和 peer 分布，判断是「从某天开始就没同步」还是「一直只同步一部分」。

### 3. 提炼产出（deriver / observation）

```bash
docker logs <deriver-container> 2>&1 | grep -c 'generated zero observations'
docker logs <deriver-container> 2>&1 | grep -ciE 'observation.*(created|saved|stored)'
```

成功计数为 0 就是提炼器 100% 失败。常见根因：deriver 用的模型不支持结构化输出，日志里会出现 `Structured output via json_schema rejected by model <name>`，每次提炼被拒 → 产出为空。**换成支持 json_schema 的模型是修复方向，但先确认第 2 层的覆盖率**——覆盖率低的话，修好提炼器也只在 3% 的历史上工作。

### 4. 调用量（有没有人读）

```bash
docker logs <api-container> --tail 500 2>&1 \
  | grep -oE '(GET|POST) /[a-z0-9/_%-]+' | sort | uniq -c | sort -rn | head
```

只有 `GET /health` = 纯探活，零业务调用。注意区分「消息提及某工具名」和「真的调用过」——前者是系统提示里列了工具，后者才有实际读写。

### 判定与处置

| 覆盖率 | 提炼产出 | 业务调用 | 结论 |
|---|---|---|---|
| >90% | 有 | 有 | 在发挥作用 |
| 低 | 零 | 零 | 纯负担，建议换掉 |
| 低 | 有 | 有 | 先修同步管道，别急换 |

**换掉前先确认现有能力已覆盖同样的需求**，别用新组件替代一个坏组件：

| 需求 | 通常已有的方案 |
|---|---|
| 历史对话检索 | `state.db` + FTS5（`session_search`），全量而非抽样 |
| 结构化知识沉淀 | wiki + `queries/` 页 |
| 用户画像 | 手写 `USER.md`，比自动提炼更准更可控 |

### 切回内置：合法值只有一个正确答案

`memory.provider` 的核心内置取值是 `""` / `default` / `builtin` / `built-in` / `none`（源码里叫 core provider sentinels）。

```bash
hermes config set memory.provider default
```

**`local` 不是合法值**——它会被当成外部插件名，去 `plugins/memory/local` 找目录，找不到即 provider 解析失败。判断方法：查 `CORE_MEMORY_PROVIDER_SENTINELS` 而不是猜（`grep -rn 'CORE_MEMORY_PROVIDER_SENTINELS\s*=' <源码>/agent/memory_provider.py`）。改完 `hermes config get` 读回，并确认值落在 sentinel 集合内。

### 拆除顺序（不可逆动作放最后）

```
① 挖价值   把 provider 里独有的内容捞出来，逐条判断「主库/记忆/文档里有没有」
② 落库     有价值的并进 wiki（按当前事实校正过期细节，注明来源）
③ 停容器   docker stop（可回滚）
④ 切配置   memory.provider → default，验证 gateway 仍 active
⑤ 观察     跑一段，确认没有功能退化
⑥ 彻底拆除 容器 + 卷 + 镜像 + 插件目录 + CLI + 配置/锁/缓存 + 记忆仓库里的副本
⑦ 再查一遍 find / -iname '*<provider>*'，把「保留」和「删除」分类说明
```

**②不能跳过。** 一个跑了几个月的 provider 里，独有内容往往就一两份（一次深度侦察记录、一份架构理解），其余全是主库的子集。删之前用「内容前 80 字 + 创建日期」扫一遍全部 documents，比事后找不回来强。

**⑦ 的分类**：删完必然还有残留，要主动分三类向用户交代——决策记录/知识页（保留）、兜底备份（保留）、上游自带 catalog 定义（保留，删了升级会回来且不影响运行）。

### docker compose stop 静默 no-op

在 compose 文件所在目录执行 `docker compose stop`，`docker compose ps` 却返回空、容器还在跑 —— 说明当前目录推断出的 project name 与实际运行的不一致。不要反复重试：

```bash
docker inspect <container> --format '{{index .Config.Labels "com.docker.compose.project"}}'
docker stop <container1> <container2> ...      # 最可靠，直接点名
```

判定「真的停了」看 `docker ps -a` 的 Status 变成 `Exited`，不是看命令 exit code（no-op 也返回 0）。

---

## 部署一个自托管 memory provider（docker compose，以 Hindsight 为例）

上面几节是「查」和「拆」；这一节是「装」。装之前的每一个坑都会让系统看起来健康而实际产出为零。

### 0. 装之前：先验 LLM 的结构化输出能力

provider 靠 LLM 把原文提炼成结构化事实。**先单独测一次 `response_format: json_schema`，再决定要不要装**：

```bash
curl -s -X POST "$BASE_URL/chat/completions" -H "Content-Type: application/json" \
  -H "Authorization: Bearer $KEY" -H "User-Agent: Mozilla/5.0 ..." \
  -d '{"model":"<model>","messages":[{"role":"user","content":"Extract as JSON: Alice works at Google"}],
       "response_format":{"type":"json_schema","json_schema":{"name":"fact","strict":true,
       "schema":{"type":"object","properties":{"person":{"type":"string"},"org":{"type":"string"}},
       "required":["person","org"],"additionalProperties":false}}}}'
```

看 `choices[0].message.content` 能不能解析出 JSON。**HTTP 200 不代表接受 format**——有些模型静默忽略 `response_format` 仍返回自然语言，所以必须解析 `content`。这一步省掉，就会重演「deriver 提炼几百次全零」。

顺带确认返回结构：reasoning 类模型会多一个 `reasoning` 字段，`content` 仍在，但取值前先 `print(msg.keys())` 而不是直接 `["content"]`（KeyError 会让你误判成「不支持」）。

### 1. 启动：不要把「输出静默」当成「卡住」

`docker compose up -d` 放在后台跑、并用 `| tail -N` 收尾时，输出会被缓冲到进程结束才出现，看起来像卡死。

**判定进度只看两个东西**：

```bash
docker ps -a --format '{{.Names}}\t{{.Status}}' | grep <svc>   # 有没有起
du -sh /var/lib/docker; df -h /                              # 镜像层在不在长
```

本会话的实例：以为拉镜像卡在 2.6G，转去 pip 装了一遍（1.1G venv），结果容器 22 分钟前就已经 Up 且 health 通过。**在放弃 docker 之前先 `docker ps`**，否则会做两套部署再删一套。

启动完第一件事是 `docker stats --no-stream`，不是 curl 健康检查——内存失控要在这里就发现。

### 2. LLM 环境变量：只给 API_KEY 会静默失败

compose 里只传 `*_LLM_API_KEY` 是最常见的漏项：服务会回落到厂商默认端点（OpenAI），每次提炼都失败但容器照样 healthy。

至少补齐：

```yaml
- <SVC>_LLM_PROVIDER=openai          # OpenAI 兼容端点
- <SVC>_LLM_MODEL=<model>
- <SVC>_LLM_BASE_URL=https://<your-endpoint>/v1
- <SVC>_LLM_STRICT_SCHEMA=true       # 第 0 步验过支持才开
```

验证方式：`docker inspect <ctr> --format '{{range .Config.Env}}{{println .}}{{end}}' | grep LLM_`。

### 3. embedding 模型是内存大头，必须换小的

默认模型可能大到吃掉整机内存。本会话实测：`google/embeddinggemma-2` → 容器 RSS **4.3 GiB**，系统 available 只剩 897 MiB；换成 `sentence-transformers/all-MiniLM-L6-v2` 后 → **744 MiB**。

```yaml
- <SVC>_EMBEDDINGS_PROVIDER=local
- <SVC>_EMBEDDINGS_LOCAL_MODEL=sentence-transformers/all-MiniLM-L6-v2
- <SVC>_EMBEDDINGS_LOCAL_FORCE_CPU=true
- <SVC>_RERANKER_PROVIDER=rrf         # 不用本地 reranker，省一份内存
```

**换模型受维度锁死**：已有向量时切换维度会拒绝启动——
`Cannot change embedding dimension from 384 to 512: <table> contains N rows with embeddings`，
并给出两条路：删表重灌，或选**同维度**模型。测试期数据无所谓，选同维度更快；有真实数据时必须走重灌。

**先查清楚你要换的模型是多少维**，别按「中文效果好」直接换（bge-small-zh 是 512 维，和 384 维的旧数据冲突）。

### 4. REST 形状：memory bank 和 knowledge bank 字段名不同

同一个服务里两类 bank 的字段是反的，报错会直接指出缺哪个字段（`loc: ["body","items",0,"content"]`）：

| 用途 | 端点 | 条目字段 |
|---|---|---|
| 记忆（提炼/召回/反思） | `POST /v1/default/banks/{id}/memories` | `content` |
| 知识库（文档入库/搜索） | `POST /v1/default/knowledge-banks/{id}/ingest` | `text` |

创建 bank 也不同：记忆 bank 用 `PUT /v1/default/banks/{id}`，知识 bank 用 `POST /v1/default/knowledge-banks`。混用会报 `'<id>' is a knowledge bank; use /v1/default/knowledge-banks/<id>`。

Pages（自动生成的 wiki 式文档）：`POST /v1/default/banks/{id}/pages`，字段是 `name` + **`source_query`**（不是 `question`）。生成是异步的，`async_operations.status=completed` 之后内容才落在 `mental_models.content`。

**不要靠猜端点**：`curl -s http://localhost:8888/openapi.json` 后按关键词过滤路径，比试错快得多。

### 5. Hermes 侧接入

```bash
hermes plugins install <catalog-name> --yes-deps --enable
```

**必须用 catalog 名**。传本地路径会被拼成 `https://github.com/<path>.git` 然后报 `Repository not found`。

插件配置**不在 `config.yaml`**，在 `~/.hermes/hindsight/config.json`（各 provider 位置不同，查插件 README 的 `## Config`）：

```json
{"mode": "local_external", "api_url": "http://localhost:8888", "bank_id": "<bank>"}
```

装完用 `hermes memory status` 看 `Plugin: installed ✓ / Status: available ✓`，但**这只是插件层**——真正跑没跑要回到本文件开头的「四层验证」。

### 6. 导出 Pages 到 wiki

`psql -t -A -F '\t'` 在多行正文上会错行（正文里的换行破坏分隔符），**改用 JSON 聚合一列取出**：

```bash
psql -t -A -c "SELECT json_agg(json_build_object('name',name,'query',coalesce(source_query,''),'content',content))
               FROM mental_models WHERE content IS NOT NULL;"
```

落进 wiki 时：放**子目录**（如 `wiki/<provider>-pages/`），frontmatter 标 `generated_by: <provider>` 和「未经人工审核」，主 `index.md` 单开一节登记。自动生成的页直接混进主目录会撞 lint（缺 wikilinks、未登记）。

### 7. 验收口径

部署完必须能拿出四个数字，缺一个就不算完成：

```
提炼成功率    SELECT status, count(*) FROM llm_requests GROUP BY status;   # success/(success+error) ≥ 80%
召回次数      docker logs <ctr> | grep -c 'Complete:.*facts'               # 7 天累计 ≥ 20
内存占用      docker stats --no-stream                                     # ≤ 2.5 GiB
Pages 质量    人工抽检 1-2 页：结构完整、且明确区分「有记录的」和「不能替你补写的」
```

最后一条是本类系统最值得看的信号：好的 Pages 会在证据不足处**主动声明边界**而不是编造。抽检时专看这一点。
