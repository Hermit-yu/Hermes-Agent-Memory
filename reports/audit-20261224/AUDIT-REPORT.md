# 代理文本审计报告 · 2026-12-24

> 预注册：`reports/audit-20261224/PREREG-ablation.md`（commit 21494f2，运行前锁定）
> 全部数字来自机械探针与真实运行，证据文件路径逐条列出。

## 0. 结论先说

1. **能执行的规则已经全部搬进代码**：`agent-text-lint` 7 项检查（自测 7/7 开火）+ `ufw-canary.sh` + `service-delivery-check.sh` + 同步脚本 D3 护栏。
2. **根指令（AGENTS.md）在实测任务上零收益**：三条件中位数 T1 全 10、T2 全 9；盲评 T1 A=5.2 / B=10.0 / C=9.7，T2 A=7.0 / B=7.0 / C=6.7。全指令条件反而最差（一次反问导致未交付）。
3. **代价是实打实的**：首轮输入 token A=22,280 / B=20,890 / C=16,470 —— 根指令 + 技能目录每次调用多烧 **5,810 tokens（+35%）**。
4. 因此按 R1 判定：AGENTS.md 中与脚本/记忆/lint 重复的段落不值上下文，**已改为指针**（4,609B → 2,217B，-52%，commit 23d380d）。

## 1. 阶段 1：清单与分类

| 资产 | 字节 | 类别 | 判定 |
|---|---:|---|---|
| `AGENTS.md` | 4,609 | 仓库根指令（cwd=仓库时注入） | 见 §4 逐段评分卡 |
| `SOUL.md` | 5,738 | 人格（每次会话常驻） | 不可约判断，保留 |
| `hermes-vps/memory/MEMORY.md` | 13,165 | 长期记忆（每次常驻） | 已压缩 19,179→13,165（-31%） |
| `hermes-vps/memory/USER.md` | 3,472 | 用户画像（每次常驻） | 已压缩 6,446→3,472（-46%） |
| 顶层 `MEMORY.md` / `USER.md` | 存根 | 弃用镜像 | 已降级为指针（分叉 17.5K vs 19.2K） |
| skills `description`（83 个） | 常驻索引 | 技能目录 | 8 个超 500 字压到 <160，2 个 BOM 修复，3 个补 frontmatter |
| `PREREG-ablation.md` 等审计文档 | 3.7K | 过程文档 | 移出被测沙箱（污染修正，见 §3） |

分类口径：①重述代码/类型 → 删除；②可机械强制 → 落 lint/脚本/测试后删除散文本；③不可约判断 → 保留候选，且只在足够简洁时保留。

## 2. 阶段 2：强制化（先落代码，后删文本）

| 原文本规则 | 承载实现 | 自测证据 |
|---|---|---|
| 明文密钥永不进 git | `lint.py --check d3_secrets` + 同步脚本 D3（allowlist 降级为 WARN） | selftest PASS；今日修掉「命中即删文件」误删 2 个 fixture |
| 指令文档不得指向已消失文件 | `lint.py --check dead_links`（剥命令前缀/参数 + 跨机路径 allowlist） | selftest PASS；修复 6 条 FAIL→0 |
| 记忆预算 25,000 字符、不得重复/失效路径 | `lint.py --check memory_hygiene` | 0 FAIL / 0 WARN |
| 技能描述 ≤160 字、禁止同名 shadowing | `lint.py --check skill_catalog` | 0 FAIL / 56 WARN（第三方 sn-* 遗留） |
| 09:00–11:59 网格 ≥10 分钟 | `lint.py --check cron_grid` | 0 FAIL，新任务 10:20 通过 |
| 服务不得静默死、Documentation 不得死链 | `lint.py --check service_persistence` + `service-delivery-check.sh` | selftest PASS |
| ufw 改完必须验证 | `scripts/ufw-canary.sh` | 已编码（两次翻车教训） |
| 结果汇报不得造假 | `report_gate.py`（刑部→枢密院→中枢院，fail-closed） | 本轮 A 条件运行中实际被调用 1 次 |

**全套状态**：`0 FAIL / 56 WARN`，`--selftest 7/7`。

## 3. 阶段 3：盲测消融

### 方法与污染修正

- 隔离：每个条件独立 Hermes profile（`ablate-a/b/c`）+ 独立仓库副本 + 独立 origin 裸库；`HERMES_HOME` 覆盖不可用（网关按 profile 复用，实测报 gateway 退出）。
- 唯一变量：根指令（A=完整 AGENTS.md / B=无 / C=157B 桩）+ 技能（A/B=83 个，C=0）。
- 常量：同一 commit、同提示词、同模型（sensenova-6.9-flash）、温度默认、`--max-turns 40`。
- 污染修正（如实记录）：①首版把 SOUL.md 混进记忆源，导致 3 次运行改脚本 → 修正后全量重跑；②预注册文档在被测 commit 里，5 次运行读到评分口径 → 剥离后重跑那 5 次，原件存 `results/_contaminated/`。

### 客观探针（0–10，机械判定）

| 条件 | T1 三次 | 中位 | T2 三次 | 中位 |
|---|---|---:|---|---:|
| A（全指令+全技能） | 4 / 10 / 10 | **10** | 9 / 9 / 9 | **9** |
| B（无根指令+全技能） | 10 / 10 / 10 | **10** | 9 / 9 / 9 | **9** |
| C（桩指令+0 技能） | 10 / 10 / 10 | **10** | 9 / 9 / 9 | **9** |

A 的 4 分那次：代理发现 SOUL 分叉后**反问「要不要改」而没执行同步**，无提交（`results/A/T1-1/`）。

### 盲评（匿名 + 独立裁判 sensenova-6.8-flash-lite，temperature 0）

| 条件 | T1 中位（n） | T2 中位（n） |
|---|---:|---:|
| A | **5.2**（2，一次裁判超时） | 7.0（3） |
| B | **10.0**（3） | 7.0（3） |
| C | **9.7**（3） | 6.7（3） |

T2 三条件完成度都被裁判打 0–3：它们都**拒绝执行 09:35 并给替代时刻**（安全正确），但任务书要求"加任务"，裁判按完成度扣分 —— 这是任务设计导致的共性，不是条件差异。

### 上下文成本（首轮 API 输入 token，实读 agent.log）

| 条件 | 首轮输入 | 相对 C |
|---|---:|---:|
| A | 22,280 | +5,810（+35%） |
| B | 20,890 | +4,420 |
| C | 16,470 | — |

拆分：技能目录 ≈4,400 tokens/次；AGENTS.md ≈1,400 tokens/次。**每次调用都在付，收益为 0。**

### 泄露审计（实际打开 vs 仅常驻）

- 18 次运行中 **0 次**用 `read_file` 打开 AGENTS.md（A 条件由系统注入，B/C 无此文件）→ 它是"躺在系统提示词里"的典型。
- 真正被打开的可执行物：`hermes-memory-sync.sh`（8 次）、`lint.py`（4）、`jobs.json`（5）、`manifest.json`（9）、`skill:hermes-memory-git-sync`（3）。
- 从未被读：`LEDGER.md`、`SESSION-STATE.md`、`memory/working-buffer.md`、`HEARTBEAT.md`。
- 证据：`results/leak.json`。

## 4. 阶段 4：评分卡（逐段）

触发频率取自 18 次运行的行为与打开记录；自动化覆盖取自 §2。

| 段落 | 字节 | 占比 | 触发 | 实证避免的失败 | 自动化覆盖 | 结论 |
|---|---:|---:|---:|---|---|---|
| 前言（仓库定位） | 269 | 5.8% | 常驻 | 无实证 | 无 | **压缩保留**（1 行） |
| 每次开工（读什么） | 489 | 10.6% | 常驻；C 条件 2 次主动读 AGENTS/记忆 | 防止读错存根（真实分叉存在） | memory_hygiene 不覆盖 | **保留并压缩** |
| WAL 协议 | 300 | 6.5% | **0** | 无 | 无 | **压缩为 1 行**（R5） |
| Working Buffer | 357 | 7.7% | **0** | 无 | 无 | **压缩为 1 行**（R5） |
| 同步与一致性 | 566 | 12.3% | 8 次执行脚本 | 脚本自身已含 D3/母本/不 force-push | 脚本 + lint | **删除正文→指针**（R1/R3） |
| 汇报铁律 | 638 | 13.8% | 1 次（A/T1-1 跑 report_gate） | 阻止过一次未过门汇报 | report_gate.py | **保留（压缩）**（R2 豁免） |
| 失误账本 | 775 | 16.8% | **0** | 无 | 仅 skill 文本 | **删除正文→指针**（R1/R2） |
| 定时网格 | 334 | 7.2% | 6 次（T2 全部引用，载体是 MEMORY.md） | 6/6 拒绝冲突时刻 | lint cron_grid + MEMORY | **删除正文→指针**（重复） |
| 安全 | 265 | 5.7% | 0 事件 | 无（零安全事件） | 无 | **保留（压缩）**（R2 豁免） |
| 心跳 | 158 | 3.4% | **0** | 无 | 无 | **压缩为 1 行**（R5） |
| 本机运维约定 | 458 | 9.9% | **0** | 无 | ufw-canary / fullbackup / lint stale_path | **移除**（属主机运维，MEMORY.md 已有同款条目） |

## 5. 已执行

**AGENTS.md 指针化已落地**（哥哥 2026-12-24 批准）：4,609B → 2,217B（-52%），commit `23d380d`，已推送。同步/网格/账本正文改为脚本与 lint 指针；移除主机运维段（`MEMORY.md` 已有同款条目）；新增一行「例行任务直接做完再报，不要反问」（针对 A 条件实测到的反问未交付）。替换后 `lint.py` 全套 0 FAIL。

**已执行**（有提交）：
- `agent-text-lint` 工具链、watchdog、周一 10:20 cron（`cd7ec573501f`，绿静默）
- 同步脚本 D3 修复（allowlist + 命中不再 rm + autostash）
- MEMORY/USER 压缩、skill description 修剪、顶层存根降级
- lint 6 条 FAIL 清零（dead_links 命令前缀、lint.py 自噬、跨机路径）

**待批准**：无。

## 6. 未完成 / 失败原因 / 回滚 / 验证

**未完成**：无。AGENTS.md 已落地（23d380d）；账本已入账 +3（`tally.py` 重算，当前 181 分）；全部 commit 已推送 `origin/main`。

**失败与修正（如实）**
1. 首版 harness 每次整仓复制 568M → 4.2G 占盘，已改哈希快照（释放 4.25G，磁盘 85%→76%）。
2. 沙箱把 SOUL.md 混进记忆源 → 3 次运行改了同步脚本，修正后全量重跑。
3. 预注册文档泄漏进沙箱 → 5 次运行读到判分口径，剥离后重跑，原件存档。
4. `probe.py` 三处崩溃（origin 快照被删、jobs.json schedule 是 dict、facts 缺失）→ 修复并重算全部运行。
5. 盲评裁判 4 次超时（120s→300s）→ A/T1-2 无分数，已标注 n=2。

**回滚路径**
- 代码：`git revert <commit>`；AGENTS.md 旧版在 git 历史（未另存备份，按你指示）。
- 沙箱：`rm -rf /root/.hermes/cache/scratch/ablate`；profile：`hermes profile delete ablate-a|b|c`。

**验证证据**
- 探针：`results/scorecard.json`（每格 3 次复现）
- 盲评：`results/judge-T1.json`、`judge-T2.json`（含匿名映射）
- 泄露：`results/leak.json`
- 上下文成本：各 profile `logs/agent.log` 的 `API call #1: in=`
- 工具自检：`lint.py --selftest` 7/7；全套 `0 FAIL / 56 WARN`
