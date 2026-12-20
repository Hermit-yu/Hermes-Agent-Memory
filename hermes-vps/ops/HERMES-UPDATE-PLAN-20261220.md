# Hermes-Agent 升级方案（v0.21.5 → v1.0.6）

体检时间：2026-12-20
执行状态：**方案已就绪，待哥哥批准后执行**

---

## 一、现状体检结果（全部只读采集，未改动任何东西）

| 项目 | 实测结果 |
|---|---|
| 当前版本 | `v0.21.5+8817.gd02f211 (2026.9.24)`，upstream `d02f2118` |
| 目标版本 | `1.0.6`，upstream `37ed0a66f9` |
| 安装方式 | **git**（源码目录 `/root/.hermes/hermes-agent`，remote = NousResearch/hermes-agent） |
| 落后提交 | **42,566 个**（跨大版本：0.x → 1.0） |
| 本地改动 | **工作区完全干净，0 个改动，0 个本地提交** ✓ 升级不会冲突 |
| Python | 3.14.7 |
| 配置文件 | `~/.hermes/config.yaml`，`_config_version: 50`（上游已到 52+，有配置迁移） |

### 依赖服务（升级不会碰，但确认了状态）

| 服务 | 状态 |
|---|---|
| hermes-gateway（user systemd） | active，PID 4094896，`Restart=always`，`Linger=yes` |
| hermes-dashboard（system systemd） | active，PID 4094872，绑 172.18.0.1:9119 |
| honcho 记忆栈（5 个容器） | 全部 Up 3 weeks，healthy |
| PostgreSQL 16 | active（宿主机 :5433） |
| Docker 其他 12 个容器 | 全部 Up，含 nginx / php / mysql / redis / vaultwarden / subconv / rsshub |

**关键点：`hermes update` 只操作 Hermes 自身代码与 venv，不触碰 Docker 栈、PostgreSQL、nginx。**

### 数据体量

- `state.db` 192M（会话主库）
- `sessions/` 1.7M，`skills/` 116M，`memories/` 32K，`cron/` 1.2M

### 当前负载

- 看板：**0 个在跑任务**，4 张观复卡已全部 done
- 启用中的 cron：9 个（升级重启期间若撞上执行点会错过一次，下次照常）

---

## 二、兼容性检查（逐项查证结果）

### 1. 破坏性变更：CJK FTS5 分词器移除 — ✅ 对我无影响

上游 commit `0a0dab0686` 标记 `BREAKING`：移除从未真正发货的 `libfts5_cjk.so` 加载器与相关表/触发器。

- 我**没有**配置 `sessions.cjk_fts` / `HERMES_CJK_FTS` / `HERMES_FTS5_CJK_SO`（已 grep 确认）
- 上游说明：该加载器在**每一次安装上都返回 False**，中文查询本来就走 trigram + LIKE 路线
- **中文检索能力不受影响**，1-2 字中文词走 LIKE 扫描（与升级前一致）

### 2. 浏览器工具重构 — ⚠️ 有变化，但功能等价

- 我的配置：`browser.backend: browser-use`、`extension_control.enabled: false`
- 新版：内置 `browser_*` 工具与 agent-browser 一起移出，**`browser_exec` 成为唯一核心浏览器**
- 配置迁移 52 会**自动删除** `browser.backend` 和 `extension_control`（`off` 会有一条一次性提示）
- 新版 `browser.*` 保留：`inactivity_timeout`、`command_timeout`、`headed`、`engine`（auto/chromium/lightpanda）等
- **结论：我实际使用的 `browser_exec` 依然可用**，配置由迁移自动处理，无需手工干预

### 3. 配置版本迁移 — ✅ 自动执行

- 当前 `_config_version: 50` → 目标 52，需跑 2 步迁移
- 迁移机制：`run_migrations()` 表驱动，**失败即停（`stop_at_failure=True`）**，不会写坏配置
- 迁移前 `hermes update` 会自动备份 `config.yaml`
- `hermes update --yes` 会自动接受配置迁移提示

### 4. 其他风险项

| 风险 | 评估 |
|---|---|
| 42,566 提交的累积变更 | 已有 BREAKING 标记的只有 1 个（已评估）。其余为渐进式改动 |
| 依赖重装（pip） | `hermes update` 会重装依赖到 venv；Python 3.14.7 不变 |
| 数据库 schema | 无强制迁移文件需手工跑；state.db 结构由代码自适应 |
| 自定义 skill 116M | 不随升级变动（skills 目录独立于源码） |
| Telegram 网关 | 重启约 5-30 秒不可用，之后自动恢复 |

---

## 三、更新方案（分 6 步，每步可单独回滚）

### Step 0 · 全量备份（不可跳过）

```bash
# 1. 源码版本锚点（记住回滚目标）
cd /root/.hermes/hermes-agent && git rev-parse HEAD > /root/backups/hermes-update-<TS>/OLD_COMMIT

# 2. 配置 + 密钥 + 记忆 + skills + cron（不含 192M state.db，单独处理）
tar czf /root/backups/hermes-update-<TS>/hermes-config.tar.gz \
  ~/.hermes/config.yaml ~/.hermes/.env ~/.hermes/memories \
  ~/.hermes/cron/jobs.json ~/.hermes/skills

# 3. state.db 用 sqlite 在线备份（不锁库、不停服）
sqlite3 ~/.hermes/state.db ".backup /root/backups/hermes-update-<TS>/state.db"

# 4. 校验备份完整性
```

**为什么单独备份 state.db**：192M 直接 tar 会长时间锁读；`.backup` 是 SQLite 官方的在线一致性备份，不停服不锁库。

### Step 1 · 兼容性预检（只读）

```bash
hermes update --check          # 确认有更新
hermes update --plan           # 确认要重启哪些服务
hermes doctor                  # 升级前基线健康度
```

### Step 2 · 执行升级（自带备份 + 自动迁移）

```bash
hermes update --backup --yes
```

- `--backup`：强制全量备份（quick state snapshot + HERMES_HOME zip）
- `--yes`：自动接受配置迁移提示、跳过交互
- **不用 `--no-gateway-restart`**：让官方自己按 plan 处理重启（它会 drain-first SIGUSR1）

### Step 3 · 服务验证（升级后必查）

```bash
hermes --version                          # 应为 1.0.6
hermes doctor                             # 健康检查全绿
systemctl --user is-active hermes-gateway  # active
systemctl is-active hermes-dashboard       # active
curl -sf http://172.18.0.1:9119/ >/dev/null && echo dashboard-ok
```

### Step 4 · 功能冒烟测试

```bash
hermes chat -q "回复：升级验证通过"        # 模型链路
hermes config get model.default            # 配置未被迁移破坏
ls ~/.hermes/skills | wc -l                # skills 未丢
hermes kanban list | head -3               # 看板可读
```

### Step 5 · 会话与记忆验证

- Telegram 里给我发一句话，确认我还能回（网关正常）
- 检查 `~/.hermes/memories/MEMORY.md`、`USER.md` 未被覆盖
- 检查 honcho 记忆容器仍 healthy

### Step 6 · 收尾

- 记录新版本号、commit、备份路径到记忆仓库
- 清理旧备份（保留最近 2 份）

---

## 四、服务影响评估

| 服务 | 影响 | 恢复方式 | 预计中断 |
|---|---|---|---|
| **hermes-gateway**（我本体） | 重启，**本会话会中断** | systemd `Restart=always` 自动拉起 | 5-30 秒 |
| **hermes-dashboard** | 重启（hermes.taoque.top） | systemd `Restart=always` 自动拉起 | 5-15 秒 |
| Telegram 收发 | 网关重启期间不可用 | 自动重连 | 5-30 秒 |
| 9 个 cron 任务 | 若撞上执行点会**跳过一轮** | 下一周期照常 | 可能错过 1 次 |
| Docker 栈（12 个容器） | **无影响** | 不触碰 | 0 |
| PostgreSQL / honcho | **无影响** | 不触碰 | 0 |
| nginx / 各站点 | **无影响** | 不触碰 | 0 |
| state.db / 会话历史 | **无影响**（升级不重置数据） | — | 0 |

**最大影响就是我自己会断几十秒，以及 Telegram 这段时间收不到消息。** 其他服务一个都不碰。

---

## 五、验证方法（每步都有可判定的通过标准）

| 检查项 | 命令 | 通过标准 |
|---|---|---|
| 版本 | `hermes --version` | 显示 `1.0.6` |
| 健康 | `hermes doctor` | 无 ERROR |
| 网关 | `systemctl --user is-active hermes-gateway` | `active` |
| 面板 | `systemctl is-active hermes-dashboard` + curl | `active` + HTTP 200 |
| 模型 | `hermes chat -q "..."` | 正常返回中文 |
| 配置 | `hermes config get model.default` | 与升级前一致（sensenova-6.8-flash） |
| 技能 | `ls ~/.hermes/skills \| wc -l` | ≥ 升级前数量 |
| 记忆 | `cat ~/.hermes/memories/MEMORY.md \| wc -c` | 与备份一致 |
| 看板 | `hermes kanban list` | 能正常列出 74 条 |
| 依赖服务 | `docker ps` | 12 个容器仍 Up |

---

## 六、回滚方案

### 回滚触发条件（任一出现即回滚）

- `hermes doctor` 报 ERROR 且无法快速修复
- 网关启动失败，systemd 反复重启（`Restart` 循环）
- 模型调用不通（配置被迁移破坏）
- 面板 502 / 无法访问
- 技能或记忆丢失

### 回滚步骤（约 3 分钟）

```bash
TS=<升级时间戳>
# 1. 停服务
systemctl --user stop hermes-gateway
systemctl stop hermes-dashboard

# 2. 源码回到旧 commit
cd /root/.hermes/hermes-agent
git reset --hard $(cat /root/backups/hermes-update-$TS/OLD_COMMIT)

# 3. 重装旧依赖
hermes update --no-gateway-restart --force 2>/dev/null || pip install -e .

# 4. 恢复配置与数据
tar xzf /root/backups/hermes-update-$TS/hermes-config.tar.gz -C /
sqlite3 ~/.hermes/state.db ".restore /root/backups/hermes-update-$TS/state.db"

# 5. 重启
systemctl --user start hermes-gateway
systemctl start hermes-dashboard

# 6. 验证
hermes --version   # 应回到 v0.21.5
```

**回滚可行性依据**：源码是 git 仓库，旧 commit 完好；配置/记忆/skills 有 tar 备份；state.db 有在线一致性备份。三条独立回滚路径。

---

## 七、执行前需要哥哥确认的 3 件事

1. **现在执行还是约定时间？**
   跨大版本升级（0.x → 1.0），42,566 个提交，虽已评估但仍有未知面。建议选你在线、能随时响应的时间执行。

2. **接受"我会断几十秒"吗？**
   网关重启会中断当前会话，之后自动恢复。若你此刻有紧急事情要我做，先做完再升级。

3. **cron 可能跳过一轮，接受吗？**
   9 个定时任务里，若升级正好撞上某个执行点，那一次会跳过（下次照常）。若在意，我可以先看下一个 cron 执行时间，避开它。

---

## 八、我的判断

**可以执行，风险可控。** 依据：

- 工作区完全干净，无自定义改动 → 不会有合并冲突
- 唯一的 BREAKING 变更（CJK FTS）对我零影响
- 浏览器配置变化由官方迁移自动处理，`browser_exec` 仍可用
- 网关有 `Restart=always` + linger，挂了会自己起来
- Docker 栈、数据库、nginx 完全不碰
- 三条独立回滚路径

**唯一真实风险**：42,566 个提交里可能有未被 `BREAKING` 标记的行为变化（比如某个配置键默认值改了、某个工具参数变了）。这类问题只有跑起来才知道，所以 Step 4 的冒烟测试不能省。

---

## 附：本次体检用到的只读命令

```bash
hermes --version
cd ~/.hermes/hermes-agent && git status --short && git log --oneline -1
git fetch origin && git rev-list --left-right --count HEAD...origin/main
git show origin/main:pyproject.toml | grep version
git log --oneline HEAD..origin/main --grep='BREAKING'
hermes update --plan
systemctl --user is-active hermes-gateway
systemctl is-active hermes-dashboard
docker ps --format '{{.Names}}\t{{.Status}}'
du -sh ~/.hermes/state.db
grep -n 'cjk_fts\|HERMES_CJK_FTS' ~/.hermes/config.yaml ~/.hermes/.env
hermes kanban list
```
