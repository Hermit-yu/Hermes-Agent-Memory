# 仓库地图 / REPOSITORY MAP

> **这是 Hermes-Agent-Memory 的自述地图：每块内容是什么、在哪、怎么搬、怎么保持一致。**
> 智妍随时检索此文件定位内容；搬家/换机/重建时按「搬家手册」和「一致性纪律」两章操作。
> 权威来源矩阵见 `governance/SOURCE-OF-TRUTH.md`；日常速查见 `REPOSITORY-INDEX.md`（简版）。
> 本文件与 `REPOSITORY-INDEX.md` 并列，但覆盖更全、含搬家与一致性维度。
> 生成 2026-12-03 · 每个路径均对实物核验过（非凭印象）。

---

## 1. 权威层级（谁说了算，冲突时以谁为准）

| 优先级 | 文件 | 角色 |
|---|---|---|
| 1 | `governance/SOURCE-OF-TRUTH.md` | 权威来源矩阵（总纲：什么内容以哪块为准） |
| 2 | `hermes-vps/SOUL.master.md` | 完整人格母本（**只增不删，自动同步脚本不得覆盖**） |
| 3 | `hermes-vps/SOUL.core.md` | 运行时核心人格（每轮加载的短版） |
| 4 | `hermes-vps/memory/` | 灾备记忆镜像（MEMORY.md / USER.md 的仓库副本） |
| 5 | `projects/` | 各项目事实源 |
| 6 | 顶层 `SOUL.md`/`MEMORY.md`/`USER.md` | `SOUL.md` = 活侧镜像；`MEMORY.md`/`USER.md` = **弃用存根**（只指向 `hermes-vps/memory/`，2026-12-24 起） |

**铁律**：自动同步脚本按 `hermes-vps/SYNC-MANIFEST.md` 镜像十类内容（memory / SOUL / skills / scripts / cron / mistake-ledger / hooks-gates / dual-review / config 脱敏示例 / 加密会话快照），**绝不覆盖** `SOUL.master.md`，**绝不镜像** `state.db*`、`auth.json`、`.env`、`gateway*` 等运行时状态与凭据。

---

## 2. 顶层全量地图（每块用途 + 状态标签）

状态标签：🔴 权威 · 🟢 运行时镜像/活件 · 🔵 活跃 · 🟡 归档 · ⚪ 历史兼容 · 🛡 凭据敏感

| 顶层项 | 用途 | 标签 |
|---|---|---|
| `governance/` | 治理规则：SOURCE-OF-TRUTH、RISK-AND-DATA-CLASSIFICATION、dual-brain 双脑协议 | 🔴 |
| `hermes-vps/` | **Hermes 灾备与恢复核心**：SOUL 母本+核心、memory 镜像、restore.sh、symmetry/verify.py、密钥 vault | 🟢🔴 |
| `hermes-evolution/` | **自学习引擎 HEF**（Phase0-7 + 三省六部 + 汇报门） | 🔵 |
| `skills/` | 可复用 Skill 包（93MB / 2914 文件，2026-12-25 实测）；含 sn-* 的 .env 软链 | 🔵 |
| `scripts/` | 同步与护栏工具：`hermes-memory-sync.sh`(十类镜像/--check)、`sync-verify.py`(双边比对)、`state-snapshot.sh`(加密快照)、`vault-build.sh`/`recovery-check.py`(密钥包/就绪自检)、`agent-text-lint/`(7 项检查)、`ufw-canary.sh`、`service-delivery-check.sh` | 🔵 |
| `services/` | 可恢复镜像：`vault/`（加密密钥包）、`state-snapshot/`（加密会话快照）；honcho 已下线，仅留档案 | 🟢 |
| `ops/` | 运维手册与配置快照：RECOVERY-RUNBOOK、nginx/systemd/ufw/certbot/crontab、dns-notes | 🟢 |
| `memory-echoDB/` | 记忆数据库（文件型真相源 long-term/daily/schema + 可再生 indexes） | 🔵 |
| `memory/` | 日志与迁移记录 | 🟡 |
| `echodb-fusion/` | EchoDB 融合区（upstream 只读快照 + ours 实现） | 🔵 |
| `projects/` | 活跃项目源文件 | 🔵 |
| `deliveries/` | 历史交付快照（兼容保留） | 🟡 |
| `archive/` | 非活跃历史材料（含 2026-10-02 的 638 文件盘点报告） | 🟡 |
| `automation/` `coding-team/` | 历史自动化 / 编程团队 | ⚪🟡 |
| `Workspace/` | **操作工作区**（~183MB，含 2 个嵌套仓，见 §5） | 🟢 |
| `reports/` | 当前独立报告 | 🔵 |
| `智妍的自我提升计划/` | HEF 计划任务书（大纲+实施建议+总体要求） | 🔵 |
| 顶层 `SOUL.md` `SOUL.master.md` `MEMORY.md` `USER.md` | `SOUL.md`/母本为镜像；`MEMORY.md`/`USER.md` 为弃用存根；`SOUL.core.md` 已归档到 `archive/soul-history/` | ⚪ |
| `README.md` `REPOSITORY-INDEX.md` `REPOSITORY-MAP.md` | 自述/导航/地图 | — |
| `.gitignore` | 挡出清单（见 §6） | 🛡 |

> 完整 638 文件盘点归档在 `archive/reports/REPOSITORY-ORGANIZATION-REPORT-2026-10-02.md`。

---

## 3. 运行时镜像 ↔ 活侧 对应关系（恢复/对齐的关键）

活侧根 = `~/.hermes`（Hermes home）。镜像件必须与活侧保持同步，否则换机 restore 会拿到旧状态：

| 仓库镜像件 | 活侧对应 | 同步方向 |
|---|---|---|
| `hermes-vps/memory/MEMORY.md` `USER.md` | `/root/.hermes/memories/{MEMORY,USER}.md` | 活侧→仓库（单向，rsync 不带 --delete） |
| `hermes-vps/SOUL.core.md` | `/root/.hermes/SOUL.md` | 活侧→仓库 |
| `hermes-vps/runtime/config.yaml` | `/root/.hermes/config.yaml` | 活侧→仓库（`SOUL.master.md` 除外，它只在仓库） |
| `services/vault/hermes-secrets-*.tar.gz.enc` | `/root/.hermes` 各凭据 | 加密包离线重建，密码不入 git（见 §4） |

**验证命令**（对称校验，全 ✓ 才收口）：
```bash
python3 /root/Hermes-Agent-Memory/hermes-vps/symmetry/verify.py   # 读 symmetry/MANIFEST.json 双轴核对
```

---

## 4. 凭据与密钥纪律（搬家最容易出事的地方）

- **活 API key 一律不进 git 明文**。`skills/sn-env/.env`（真 key 源，37 个 sn-* skill 软链指向它）被 `.gitignore` 挡出；git 里 `skills/sn-env/` 只有 `env.example`（打码占位）+ 软链文本。
- **加密密钥包**：`services/vault/hermes-secrets-20261023.tar.gz.enc`（AES-256-CBC/PBKDF2，13 项 SSH/Telegram/LLM/acme/DB 凭据）。包内密码**离线**存 `~/.hermes/cache/scratch/vault-password-20261023.txt`（0600，不入 git）。
- 换机回填两条路：① 从老机器 scp 该 .env；② 解 vault 取 `SENSENOVA_API_KEY` 等值填 env.example。
- **提交前强制 D3 扫描**（命中即 abort 不 push）。PAT 权威定义见 `skills/hermes-memory-git-sync/SKILL.md` 的 D3 护栏段（覆盖 LLM/ghp/github_pat/私钥/xox/AKIA/openssh 私钥），提交时直接取用，勿在本地图内联以免扫描器自我命中：
```bash
# PAT 从 skill 取; 扫暂存区 blob(非工作树)
git -C /root/Hermes-Agent-Memory grep -lE "$PAT" --cached
```
- 36 个被 git 跟踪的 `.env` **全部是软链（120000）**，git 存的是路径文本而非真文件——`git cat-file` 跟软链读活侧会造成含 key 假阳性，要看 mode 120000 才准。

---

## 5. 嵌套仓（git 无法镜像，按 MANIFEST 纪律处理）

`Workspace/` 下有两个**自带 .git 的独立仓**，git 会把它们变 gitlink 指向本地 commit，restore 即断——所以**挡出 git + 登记 re-clone 坐标**：

| 目录 | 来源 remote | 分支 @ commit | 体积 |
|---|---|---|---|
| `Workspace/kpanel-source/` | `https://github.com/kejilion/KPanel` | main @ e82c1a5d | 163MB |
| `Workspace/argon-theme-source/` | `https://github.com/solstice23/argon-theme` | master @ c88262a | 20MB |

坐标权威记录在 `Workspace/MANIFEST.md`。换机后：
```bash
git clone https://github.com/kejilion/KPanel ~/.hermes/Hermes-Agent-Memory/Workspace/kpanel-source
cd .../kpanel-source && git checkout e82c1a5d
# argon-theme 同理 checkout c88262a
```

---

## 6. `.gitignore` 挡出清单（搬家必记，漏了证书/凭据会静默出事）

```
/Workspace/kpanel-source/         # 嵌套仓
/Workspace/argon-theme-source/    # 嵌套仓
skills/sn-env/.env                # 真 key 源（37 sn-* 软链指向）
hermes-vps/profiles/*/.env        # 编程团队活 key
hermes-vps/profiles/*/state.db*   # 运行态库
hermes-vps/curator-backups/       # 派生缓存（内嵌过活口令）
**/logs/ **/state/               # 运行态
memory-echoDB/indexes/**          # 可再生索引（仅留目录）
*.wav *.mp3 *.mp4 *.zip *.7z      # 媒体/大二进制
```

---

## 7. 自学习引擎 HEF（hermes-evolution/）

七层自学习 + 三省六部治理 + 结果汇报门。关键入口：

| 路径 | 作用 |
|---|---|
| `hermes-evolution/evolution/{discovery,assessment,planning,builder,evaluator,consolidator,scheduler}/` | E1-E8 引擎各组件 |
| `hermes-evolution/governance/sansheng-liubu/charter.json` | 三省六部×七层矩阵 + 风险级 L0-L4 + 审批链 |
| `hermes-evolution/governance/sansheng-liubu/council.py` | 路由引擎（route 决策单 / check live 校验） |
| `hermes-evolution/governance/sansheng-liubu/report_gate.py` | **结果汇报多层审核门**（刑部证据→枢密院一致性→中枢院终审，fail-closed） |
| `hermes-evolution/governance/final_recon.py` | 全阶段确定性对账（可复跑） |
| `hermes-evolution/evolution/scheduler/ops_schedule.py` | P7 长期调度（高风险动作停审批门） |

**汇报纪律**：任何结果性汇报必须先过 `report_gate.py review`，REJECT 不得汇报；最终结果真实落地后才做最终汇报。

---

## 8. 搬家 / 换机手册（一步步来）

```bash
# 0. 认证
ssh -T git@github.com   # 确认 Hermit-yu SSH 通
git clone git@github.com:Hermit-yu/Hermes-Agent-Memory ~/.hermes/Hermes-Agent-Memory
cd ~/.hermes/Hermes-Agent-Memory

# 1. 人格与记忆回灌（先备份新机现有文件）
cp hermes-vps/SOUL.core.md      /root/.hermes/SOUL.md
cp hermes-vps/memory/MEMORY.md /root/.hermes/memories/MEMORY.md
cp hermes-vps/memory/USER.md   /root/.hermes/memories/USER.md
cp hermes-vps/runtime/config.yaml /root/.hermes/config.yaml   # 含 model_aliases
systemctl restart hermes-gateway

# 2. 技能装进活侧（clone 不自动装，必须手拷，否则新机只有自带 skill）
cp -r skills/* /root/.hermes/skills/

# 3. 嵌套仓重建（§5，git 没带 .git）
#    git clone KPanel / argon-theme 并 checkout 对应 commit

# 4. 凭据回填（§4，密钥从老机 scp 或解 vault，绝不进 git 明文）

# 5. 对称校验收口
python3 hermes-vps/symmetry/verify.py          # 全 ✓ 才继续
bash hermes-vps/restore.sh                     # 按 MANIFEST 逐条落位
# 参照 ops/RECOVERY-RUNBOOK.md（8 步重建手册）

# 6. 滚动：新 IP 写 ops/dns-notes.txt + 旧私钥 GitHub 撤权
```

**恢复后必查**（机器级，漏了证书静默过期）：`acme.sh --cron` 续证行在 crontab 里；`ufw` 规则在场。

---

## 9. 一致性纪律（仓库 ⇄ 家里，哥哥 2026-12-03 总纲）

1. **单向 活侧→仓库**，rsync **不带 --delete**（不碰仓库权威件 SOUL.master）。
2. 提交前 **D3 敏感串扫描** + **`git ls-files -s` 核对 .env 全软链**。
3. 提交后 **双向 `diff -rq` 验证到零实质分叉**才收口（活侧独有=0、内容不同=0；仓库多出权威件属正常）。
4. 自动同步走 `hermes-memory-git-sync` skill + 每日 crontab（UTC 20:00）。
5. 结果性汇报先过 `report_gate.py`（§7）。

---

## 10. 我（智妍）怎么检索这块内容

- 「某功能在哪」→ 查 §2 目录表 + §7（HEF）。
- 「换机怎么搬」→ §8 手册 + §5 嵌套仓 + §4 凭据。
- 「哪块是权威、冲突听谁的」→ §1 权威层级 + `governance/SOURCE-OF-TRUTH.md`。
- 「仓库和家里对得齐吗」→ §3 镜像对应 + §9 一致性纪律 + `verify.py`。
- 「凭据会不会泄」→ §4 + §6 挡出清单。
