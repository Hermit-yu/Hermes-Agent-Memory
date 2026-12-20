# Hermes-Agent 更新报告：v0.21.5 → v1.0.8

执行时间：2026-12-20 19:11 – 19:49（CST）
执行人：智妍
结果：**成功，所有服务在线，数据零丢失**

---

## 一、版本变化

| 项目 | 升级前 | 升级后 |
|---|---|---|
| 版本 | v0.21.5+8817.gd02f211 (2026.9.24) | **v1.0.8+35.g37ed0a6** |
| commit | `d02f2118` | `37ed0a66` |
| 提交跨度 | — | **42,566 个** |
| Python | 3.14.7 | 3.14.9 |
| SQLite | — | 3.53.1 |
| 配置版本 | v50 | **v60**（自动迁移 10 步） |

**代码量变化**：27,062 个文件，+3,075,546 行 / −877,066 行。

**版本里程碑**：v0.22.7 → v0.23.0 … v0.23.6 → **v1.0.0** → v1.0.8

**提交构成**（按类型）：

- fix 18,940
- chore 5,762
- test 3,624
- feat 3,389
- refactor 1,437
- docs 1,198
- perf 348
- ci 314
- 其他 85

一句话：**大部分是修 bug（44%）和测试（8.5%），新功能只占 8%**。

---

## 二、7 个破坏性变更（全部已核实对我无损伤）

| 变更 | commit | 对我的影响 |
|---|---|---|
| 删除内置 `browser_*` 工具、agent-browser、Camofox | `68500d9ff9` | 我实际用的 `browser_exec` 保留；配置 `browser.backend` 被自动删除 |
| 删除旧 session store | `be3d6affc8` | 会话数据完好：155 个会话 / 36,181 条消息，`integrity_check` = ok |
| 删除 CJK FTS5 分词器 | `0a0dab0686` | 该组件从未真正生效，中文检索走 trigram/LIKE，路线未变 |
| 删除 GitHub Copilot（转 Labs 插件） | `1da2eb42dc` | 未使用 |
| 删除 ByteRover / RetainDB 记忆后端（转 Labs 插件） | `8542222e56` / `7ee8472abf` | 我用的是 honcho，5 个容器全 healthy |
| 删除 in-tree MCP 目录 | `a789234d31` | 未依赖内置目录 |

---

## 三、架构层面的最大变化：Hermes Labs 插件体系

这期间官方把**大量非核心功能移出内核**，改成可选插件（Hermes Labs）：

- 飞书 / Lark（`feat(feishu): Feishu / Lark leaves core for the feishu Hermes Labs plugin`）
- QQ Bot（`refactor: move QQ Bot out of core into the qqbot Hermes Labs plugin`）
- 企业微信（`refactor(wecom): WeCom leaves core for the wecom Hermes Labs plugin`）
- 钉钉（`refactor: move DingTalk out of core into the dingtalk Hermes Labs plugin`）
- GitHub Copilot、ByteRover / RetainDB 记忆后端、内置浏览器工具、MCP 目录

同时建了插件目录：这期间 **1,774 个 `feat(plugin-catalog)` 提交**，就是自动化的插件目录同步。

**对你的意义**：内核变轻、启动更快；但飞书/QQ/企微/钉钉这类平台以后要用得装插件，不再是开箱即用。Telegram 仍在核心里，没受影响。

---

## 四、新增能力（真正用得上的）

### 语音（这期间投入最大的功能线，25 个 feat）

- **ElevenLabs Realtime** 成为第四种实时语音引擎
- **Grok Voice** 支持 SuperGrok / X Premium+ 登录
- **GPT-Live** 可走 ChatGPT 订阅
- 语音里可以直接确认问题、批准操作
- 长回答自动语音摘要（全文仍留在聊天里）
- 干活时播报里程碑，不只是报工具名

### 上下文压缩

- **默认提前准备下一次压缩摘要**（`prepare the next compaction summary ahead by default`）——长对话不容易突然卡住
- CLI / TUI / Desktop 都支持 `/compress` 手动压缩
- 压缩后的摘要能在会话关闭后存活

### 模型

新增可选模型：`google/gemini-helium`、`openai/gpt-6.3-astra`、`deepseek-v4.1-flash-1214`、`nemotron`（NVIDIA NIM）、MiniMax 的 `DeepSeek-Flash`。

### CLI 体验

- `hermes webapp` 直接打开网关的 Webapp
- **Esc Esc 回退**：跳到之前某一轮改问题重发，或从那里分叉
- `/model reset`
- 终端内联显示图片（iTerm2 / WezTerm / Konsole / VS Code）
- `hermes clipboard image --json`

### 新增顶层命令（这批之前没有）

`moa`（Mixture of Agents）、`fallback`（备用模型链）、`worktree`、`browser`、`secrets`（Bitwarden / 1Password）、`egress`（出口凭证注入防火墙）、`proxy`（本地 OpenAI 兼容代理）、`lsp`、`whatsapp` / `whatsapp-cloud` / `slack`、**`pause` / `resume`（紧急停止）**、`webhook`、`peer`（跨机器 bot 对话）、`portal`、`project`、`verify`、**`security`（OSV 供应链审计）**、`approvals`、`checkpoints`、`cloud`、`skin`、`migrate`、`codex-runtime`、`send`。

其中 **`hermes pause`** 很实用：一键停掉 cron、kanban 派发和新会话，比逐个停服务干净。

### 调度与网关

- cron 支持**按任务抖动**（`opt-in per-job jitter`），避免整点一起撞限流
- 网关每轮有延迟打点（从收到消息到第一个字）
- 平台传输走类型化注册表

### 技能

- 运行中的会话能发现网关托管的手册
- **支持软链接的 skill 目录**（`discover and safely edit symlinked skill directories`）——你有符号链接的 skill 现在能被正确识别

---

## 五、配置自动迁移（v50 → v60，10 步）

| 步骤 | 内容 |
|---|---|
| 51→52 | 删除 `browser.backend`、`browser.extension_control`；`AGENT_BROWSER_*` 环境变量迁到 `browser.*` |
| 52→53 | `clarify_timeout` 3600 → **90 秒**（原来一小时等待会占住整轮对话） |
| 53→54 | `prompt_caching.cache_ttl` 默认 `auto` |
| 54→55 | 记录 Labs 平台迁移情况 |
| 55→56 | MoA Codex advisor 从 gpt-5.5 → gpt-6.1-sol |
| 56→57 | `delegation.max_iterations` 250 → **不限制**（250 会截断长任务） |
| 57→58 | `voice.voice_chat_mode` 默认 `auto`；老配置保持 `chained` |
| 58→59 | GPT-Live 默认模型 → gpt-live-1.1 |
| 59→60 | 最新一步，已完成 |

6 个子 profile（含恩静/朴素妍/朴孝敏/李居丽/全宝蓝/智妍）**全部迁移成功**，无报错。

---

## 六、验收结果（全部实测，非推断）

| 检查项 | 结果 |
|---|---|
| 版本号 | `v1.0.8+35.g37ed0a6` ✓ |
| `model.default` | `sensenova-6.9-flash` ✓（provider / base_url / api_key 三项未改动） |
| 模型链路 | 直连 API 实回「升级验证通过」，模型名确认 `sensenova-6.9-flash` ✓ |
| 网关 | `hermes-gateway` active ✓ |
| 面板 | `hermes-dashboard` active，HTTP 302 / 47ms ✓ |
| state.db | `integrity_check` = ok，155 会话 / 36,181 消息 ✓ |
| 技能 | 81 个（升级前 81）✓ |
| 记忆 | MEMORY.md 17,863 字节 / USER.md 6,484 字节（与基线一致）✓ |
| 看板 | 74 条（与基线一致）✓ |
| cron | 9 个 active ✓ |
| Docker | 14 个容器全部 Up；honcho 5 个 healthy ✓ |
| 配置版本 | v60，无废弃键告警 ✓ |

---

## 七、过程中发现并处理的 3 个问题

### ① 严重：每次调 CLI 都后台 fetch，把机器拖慢

**现象**：升级后 `hermes --help` 120 秒超时，`hermes kanban list` 从 5 秒变 10–21 秒，`docker ps` 也超时，swap 1023M 打满。

**根因**：`updates.check: true` 会让每次调用 `hermes` 时在后台执行 `git fetch origin`。这个仓库有 42,566 个提交、还是 `blob:none` 部分克隆，一次 fetch 就能占满 IO 和 CPU。

**处理**：
- `hermes config set updates.check false`（显式 `hermes update --check` 仍可用）
- `hermes config set updates.pre_update_backup quick`（以后升级自动快照）

**修复后实测**：`hermes --help` **2.25 秒**，`kanban list` **1.74 秒**（比升级前的 5 秒还快），`docker ps` **0.32 秒**，无 fetch 进程。

### ② 面板 systemd 缺 `RestartPreventExitStatus=78`

升级日志主动警告：遇到永久拒绝（exit 78）会 crash-loop 而不是停住。

**处理**：在 `/etc/systemd/system/hermes-dashboard.service.d/override.conf` 追加一行，不动原 unit。备份 `override.conf.bak-20261220-194805`。已 `daemon-reload` 验证生效。

### ③ Doctor 报 `Dashboard web surface (import probe timed out)`

**实测**：面板本身正常（HTTP 302 / 47ms）。这是探测导入慢，不是功能故障。Doctor 整体跑不完（180 秒超时退出 124），也属于探测慢，不影响运行。

---

## 八、遗留告警（不影响使用，暂不处理）

- 3 个旧 `custom_providers` 条目（agnesAI / Token.sensenova.cn / Api.agnes-ai.cn）缺 `providers:` 孪生记录——仍从退役列表读取，能用，只是编辑器不会改它们
- Nous Portal / xAI / MiniMax 未登录（本来就没用这些）
- `discord.py` 可选包未装（不用 Discord）
- 面板旧 backend 迁移提示（`hermes gateway migrate --backends` 可预览，非必须）

---

## 九、备份与回滚

**备份位置**：

- 自建：`/root/backups/hermes-update-20261220-191140/`
  - `hermes-config.tar.gz` 49M（config / .env / memories / cron / skills）
  - `state.db` 192M（SQLite 在线一致性备份，`integrity_check` = ok）
  - `hermes-extra.tar.gz` 750K（sessions / kanban.db / auth.json）
  - `OLD_COMMIT` = `d02f211858ab202d6d4d34ea59774591a5f14cbd`
- 官方：`~/.hermes/backups/pre-update-2026-12-20-191306.zip`（227.5 MB，`hermes import` 可恢复）

**回滚步骤**（约 3 分钟）：

```bash
systemctl --user stop hermes-gateway && systemctl stop hermes-dashboard
cd /root/.hermes/hermes-agent && git reset --hard d02f211858ab202d6d4d34ea59774591a5f14cbd
pip install -e .   # 重装旧依赖
tar xzf /root/backups/hermes-update-20261220-191140/hermes-config.tar.gz -C /root/.hermes
sqlite3 /root/.hermes/state.db ".restore /root/backups/hermes-update-20261220-191140/state.db"
systemctl --user start hermes-gateway && systemctl start hermes-dashboard
```

---

## 十、结论与建议

**这次升级是安全的，数据和服务都完好。** 主要收获是稳定性（18,940 个 bug 修复）和语音/压缩两条功能线的成熟，以及内核瘦身。

**需要你留意的 2 件事**：

1. **`updates.check` 现在是关的**。以后不会自动提示新版本，需要手动 `hermes update --check`。要不要我加一个每周一次的自动检查 cron？
2. **飞书/QQ/企微/钉钉已不在内核**。以后要用得装 Hermes Labs 插件。

**建议观察 1–2 天**：重点看 cron 定时任务是否正常触发、长对话压缩是否正常、`browser_exec` 在真实网页任务里是否稳定。有任何异常我随时回滚。
