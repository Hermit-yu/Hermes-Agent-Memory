---
name: hermes-memory-git-sync
description: 把 VPS Hermes（智妍）的运行时记忆与核心人格同步到 Hermes-Agent-Memory 私有仓库，供灾难恢复使用。完整 SOUL 母本由仓库维护，脚本不会覆盖。内置 D3 拦截、幂等提交与冲突中止。
---

# Hermes Memory Git Sync

## 用途

备份落在 `Hermit-yu/Hermes-Agent-Memory` 仓库（**先 `gh repo view --json visibility` 查可见性**：它可能被设成 PUBLIC，人格/记忆/审计报告全网可读，加密包也暴露在公网；发现是 public 要先告知用户再决定是否改私有）。同步口径以仓库 `hermes-vps/SYNC-MANIFEST.md` 为准，十类单向镜像（含加密会话快照）：

| 类别 | 活侧 | 仓库 |
|---|---|---|
| 记忆 | `memories/` | `hermes-vps/memory/` |
| 人格 | `SOUL.md` | `hermes-vps/SOUL.md`、`hermes-vps/SOUL.core.md`、`SOUL.md`（`SOUL.master.md` 母本**不得覆盖**） |
| 技能 | `skills/` | `skills/`（排除 `.hub/`、`.locks/`、`cache/`、`.curator_*`、`.usage.json`） |
| 脚本 | `scripts/*.sh` | `scripts/`（只增改，不删仓库独有工具） |
| cron | `cron/jobs.json` | `hermes-vps/cron/` |
| 账本 | `mistake-ledger/` | `hermes-vps/mistake-ledger/` |
| 治理钩子 | `hooks-gates/` | `hermes-vps/hooks-gates/` |
| 裁判 | `dual-review/` | `hermes-vps/dual-review/`（排除 `evidence-*/`） |
| 配置 | `config.yaml` | `hermes-vps/config.yaml.example`（`scripts/sanitize-config.py` 脱敏） |

绝不镜像：`state.db*`、`sessions/`、`logs/`、`cache/`、`tools/`、`installs/`、`profiles/*/state.db`、`auth.json`、`.env`、`gateway*`、`kanban.db*`、`_archive/`、`state-snapshots/`（会话历史的**加密快照**是唯一例外，见「会话历史快照」节）。

一致性不靠肉眼，靠五路验收；少跑一路就可能把“仓库自洽”当成“能换机”：

```bash
cd /root/Hermes-Agent-Memory
python3 scripts/sync-verify.py                 # 1 双边结构（exit 0 = 全一致）
bash scripts/hermes-memory-sync.sh --check     # 2 内容新鲜度（应“无变化”）
python3 hermes-vps/symmetry/verify.py          # 3 换机可复原性（全对称）
python3 scripts/recovery-check.py              # 4 就绪度（exit 0 = 可以换机）
python3 scripts/agent-text-lint/lint.py        # 5 文本卫生（0 FAIL）
```

被问“现在一致吗/能不能换机”时跑完五路再回答，并逐条报结果，不要只说“都好了”。

## 权威来源

- 人格母本、治理和项目规则：`governance/SOURCE-OF-TRUTH.md`
- 运行时人格：`hermes-vps/SOUL.core.md`
- 完整人格：`hermes-vps/SOUL.master.md`

## 手动执行

```bash
bash /root/.hermes/scripts/hermes-memory-sync.sh "可选自定义 commit 信息"
```

克隆/脚本缺失时（重装、迁移、或仓库目录被清过）：先 `ssh -T git@github.com` 验认证，`git clone` 到 `/root/Hermes-Agent-Memory`，再按本 skill 的映射语义手动执行（rsync 记忆目录带 `--delete` + 排除项、拷核心 SOUL 两份、母本不动、D3 扫描后 commit + pull --rebase + push）；跑完把 `scripts/hermes-memory-sync.sh` 与定时任务重建回来，避免下次再缺。

## 定时

系统 crontab 每天 UTC 20:00（北京 04:00）自动运行一次，日志：
`/root/.hermes/logs/memory-sync.log`

## 护栏

- D3 命中即中止，绝不 push。
- 无变更不产生空提交。
- 不 force-push。
- `pull --rebase` 冲突时自动 `--abort` 并交人工处理。
- 自动脚本镜像十类（见上表），但**不修改** `SOUL.master.md`。
- **脚本同步自身时必须临时文件 + `mv` 原子替换**：活侧脚本目录同步到仓库时，如果被复制的是**正在执行的那个脚本**，`cp -f` 直接覆写会让 bash 读到半截（bash 按需读文件，不是一次性加载），表现是脚本在某一节突然无声退出、exit code 仍为 0，日志停在中间一行。写成 `cp -f src dst.tmp.$$ && mv -f dst.tmp.$$ dst`。
- 本同步属用户已授权的日常外部同步；若用户撤销，应停止定时任务。
- **重建 crontab 用合并式，禁用整表替换**：`echo "new" | crontab -` 会把整张 crontab 替换成一行（曾把 acme.sh --cron 续证行清掉，证书会静默过期）。重建定时任务必须 `crontab -l 2>/dev/null | { 原有行; 新行; } | crontab -` 或 `crontab -l | grep -v 旧pattern; echo 新行 | crontab -`（先读后合并去重），写完 `crontab -l` 逐行核对 acme 等非同步条目还在。acme.sh 续证属"机器级"条目（漏了证书静默过期），任何重建 crontab 后都要当场核对。
- **MIRROR 镜像前挡出含活凭据的实体**：活侧 skills 若混入 `.env` 实体文件（含真 API key，如 sn-env/.env 被 37 个 sn-* 软链指向），逐字节 MIRROR 会把活凭据送进 git。sync 前先 `find <镜像源> -name '*.env' -type f` 找实体（软链 `-type l` 安全，git 存 mode 120000 路径文本），实体加 `.gitignore` 挡出 + 生成 `env.example` 占位（key 打码、非敏感值保留）+ 本地镜像一份占 `verify` 的 R→L 孤儿。提交后必须 `git ls-tree -r HEAD` 逐 blob 核对 .env 存的是软链文本而非真文件（`git cat-file -p` 跟软链会读到活侧目标、造成"含 key"假阳性，要看 mode 120000 才准）。
- **重建后对称收口**：verify.py 可能报 `runtime.cfg`/`memories` GAP（同步脚本只 rsync memory/SOUL，不碰 runtime/config.yaml）；收口时 `cp -f /root/.hermes/config.yaml hermes-vps/runtime/config.yaml` 补齐，再跑 verify 到全 ✓。
- 访问前必须验证 SSH (`ssh -T git@github.com`); 若 crawl/extract 失败，必须报告失败并切换到 SSH/clone 验证，不能假装成功读取。

## 换机就绪自检（被问"现在能不能换宿主机"时先跑这个）

别拿"仓库全绿"当答案：仓库自洽只证明**已有条目**对得上，不证明凭据齐、脚本没断、快照不旧。判定入口：

```bash
python3 scripts/recovery-check.py     # exit 0 = 可以换机；非 0 = 有阻断项
```

它逐项实测：密钥包能否解开 + MANIFEST 校验、活侧 `.env` 每个键是否都在包内、`restore.sh` 引用的路径是否都还在、工作件（记忆/人格/技能/cron/账本/AGENTS）是否齐、快照与备份年龄。

必知坑：
- **解密必须带 `-iter 200000`**：`openssl enc -d -aes-256-cbc -pbkdf2` 默认迭代次数不同，解出来是垃圾，`tar` 报错，看起来像"密码错/包损坏"。先试 `-iter 200000`，再怀疑密码。
- **密钥包会残**：旧包可能只收了 6 个键，缺当前主模型的 `SENSENOVA`/`AGNES` key，换机后代理直接失联。发现缺键用 `bash scripts/vault-build.sh` 重打（`PBKDF2 200000`，收录 `.env`/`config.yaml`/`auth.json`/SSH/acme/sub-store/install_id），旧的 `.enc` 可留作历史。
- **密码只有一份副本就是单点**：`/root/.hermes/vault-passwords/vault-current.txt` 在本机，本机报废 = 包永远打不开。每次换机/重打后提醒用户离线另存（密码管理器/纸质）。
- **restore.sh 会因仓库重组而断**：`set -e` 下 `cp` 一个被归档的路径就整个退出。仓库搬文件（如把 `hermes-vps/MEMORY.md` 归档）后，重跑 `recovery-check.py` 的"复原脚本"项。
- **复原演练法**：把 `restore.sh` 里的系统路径（`/home/web/certs`、`/opt/sub-store`、`/etc/systemd/system`、`crontab`、`docker`、`systemctl`、`ufw`）用 `sed` 重定向到 `/tmp` 后整跑一遍，再核对产物清单（记忆/SOUL/.env 键数/config/auth.json/ssh/cron/state.db 消息数/skills 项数）。这是唯一能发现"verify 绿但 restore 脚本自己坏"的方法。实测 RTO 25–40 分钟（大头是装 hermes 与首次启动验收）。

## 会话历史快照（state.db → 仓库，必须加密）

换机后要保留对话连续性，就得把 `state.db` 进仓；但它是**全部聊天记录**，而仓库可能 PUBLIC。规则：

```bash
sqlite3 /root/.hermes/state.db "VACUUM INTO '/tmp/state.db'"   # 一致性副本，不受 WAL 影响
gzip -9 -c /tmp/state.db | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt \
  -pass file:/root/.hermes/vault-passwords/vault-current.txt \
  > services/state-snapshot/state-$(date +%Y%m%d).db.gz.enc
```

- 用**与密钥包同一把密码**，restore 侧不用多记一个秘密；`restore.sh` 解密后 `gunzip` 回 `$TGT/.hermes/state.db`。
- `sessions/`、`shared-state.db`、`kanban.db` 同法加密；**只留最新一份**（旧快照删掉，否则仓体积滚雪球）。
- sync 脚本检测快照超过 30 天自动刷新；`recovery-check.py` 验证快照能解密，解不开 = FAIL。
- 体积参考：4 万条消息 ≈ 78MB 加密件，GitHub 会告警 GH001 大文件（未超 100MB 单文件限制），属正常。
- **历史里的明文快照是隐患**：曾经未加密提交过的 `state-*.db.gz` 就算现在删了，仍在 git 历史里（公开仓库 = 已泄露）。清除必须重写历史 + force push，**先问用户**，不要自己动手。

## 恢复方式

```bash
cd /root/Hermes-Agent-Memory && git pull
cp hermes-vps/memory/MEMORY.md /root/.hermes/memories/MEMORY.md
cp hermes-vps/memory/USER.md /root/.hermes/memories/USER.md
cp hermes-vps/SOUL.core.md /root/.hermes/SOUL.md
systemctl restart hermes-gateway
```

新装 Hermes 的人格/记忆文件（`/root/.hermes/SOUL.md`、`memories/MEMORY.md`、`memories/USER.md`、`config.yaml`）一般为空或不存在，无需备份新机旧文件，直接 cp 覆盖为同款（哥哥 2026-12-03 立规）。注意：`SOUL.master.md` 为完整母本，只读参考，不要直接替换为每轮运行文件，除非用户明确要求回退到完整加载模式。

### Windows 桌面端一侧（新机器是 Windows 桌面安装）

上述恢复面向 Linux/VPS；新机是 Windows 桌面端时差异如下：
- `git clone` 只落地仓库，**不会**把 skills 装进 Hermes 数据目录——必须把 `skills/` 整树拷进新机 Hermes home（`%USERPROFILE%\.hermes\skills\` 或对应 profile 目录）再重启应用重扫，否则新机只有自带 skill。
- 仓里 sn-* 的 `.env` 是指向 `/root/.hermes/skills/sn-env/.env` 的**绝对路径软链**：Windows clone 可能把软链降级成"内容是目标路径"的纯文本文件。判定：读某 sn-*/.env 第一行，是路径=坏了；修复=放好 `sn-env/.env` 实体后把其余 sn-*/.env 全部替换为它的拷贝。
- `sn-env/.env`（真 key）按纪律**不在 git**（仓里只有 `sn-env/env.example` 占位模板）。新机回填两条路：从老机器 scp，或解 `services/vault` 加密密钥包取 `SENSENOVA_API_KEY` 类值填模板。
- 仓内 `hermes-vps/runtime/config.yaml`（含 model_aliases）镜像的是 VPS 活 config；Windows 桌面端的模型/provider 配置在其自身 profile，要在新机用同一套别名时按 hermes-agent skill 的 provider 规程在那侧对齐，不是拷一份就通。

## 灾备镜像扩展位（用户要求把 Honcho 等本地服务数据一并入库时）

同步范围不止 `hermes-vps/`；本地服务的可恢复镜像落到仓库 `services/<服务名>/`，约定：
- **脱敏配置**：真实 `.env` 不进仓；生成 `env.example`（键名+非敏感值保留，仅 API_KEY/TOKEN/SECRET/PASSWORD 类打码 `***REDACTED***`——别过度打码端口/模型名）；harness 侧配置（如 `honcho.json`）复制后把 `api_key` 打码。
- **数据快照**：关系库用 `pg_dump -Fc` 压缩格式（几十 MB 数据→几百 KB），存 `snapshots/<名>-<YYYYMMDD>.dump`，先 `pg_restore --list` 校验可读再入库。
- **README 写恢复步骤**：重建顺序 + 回填密钥 + 验证查询（如 `SELECT count(*)`），引用相关技能名。
- 入库前对改动目录跑 D3 敏感串扫描（pat 同护栏），命中即 abort 不推。

## 对称校验（verify 双轴，换机可复原的证明）

灾备是否"双边对称"不靠口头，靠 `hermes-vps/symmetry/verify.py` 实跑；全 ✓ 才提交，证据落 `symmetry/MANIFEST.json`（随仓库提交）。轴不是逐字节相等：
- **L→R 可复原**：本地每个持久文件（排除运行态噪声/可重建项）在仓库有同路径同内容副本。
- **R→L 无孤儿**：仓库里每个文件都能映射回本地一个真实路径（restore 时知道落哪）。

条目按"恢复语义"分模式，别全当逐字节镜像：
- `MIRROR` 持久目录（memory/cron/state/skills…）；`FILE` 单文件；`MANIFEST` 大体积可重装件（agent 本体/tools，登记精确版本即对称，不入 git）；`SNAPSHOT` 点时转储（pg_dump，只要求"仓库有转储+本地有源"）；`ENCRYPTED` 密钥包（只断言 `.enc` 在仓 + 能解密回读，值不回显；**别**再跨查一份可能过期的内部 manifest，重建密钥包后旧 manifest 会让这条假报 mismatch）。重排密钥包顺序应为 manifest→tar→encrypt。
- **`DERIVED`（关键）**：可再生派生缓存，如 curator 内容寻址缓存 `/root/.hermes/.curator_backups`（由 skills 派生、换机可重建、非恢复源）。**必须 DERIVED 而非 MIRROR**：只要求"本地有、新机可重建"，绝不逐字节拷进 git。WHY：这类缓存会把已拆除项目的配方连同其中烤进去的**活凭据**一起前向复制，MIRROR 就把明文密钥送进 git；restore 侧只 `mkdir -p .../blobs` 占位即可。

D3 命中甄别（提交前逐条定性再决定清/留，别一刀切）：
- **真凭据**（高熵/base64 口令、`BEGIN ... PRIVATE KEY` 实体）→ 清除或降 DERIVED/.gitignore 挡出，绝不提交。
- **扫描器自身正则**（sync 脚本里 `PAT='...ghp_...BEGIN PRIVATE KEY...'` 那行）与**占位符**（文档里 `ghp_xx...xxxx`、`sk-***`）→ 假阳性，可提交。
- 拿不准一条 base64 是不是活口令：拿它探真实服务（如 `docker exec <mysql容器> mysql -uroot -p'<它>' -e 'SELECT 1'`），能连上=活凭据，必须挡出 git 并建议用户轮换。
- 挡出后确认它从没进历史：`git log -S '<片段>' --all` 应返回空；非空需重写历史。

## 迁移完备性审计（"全对称"绿了 ≠ 换机能把我完整复原）

verify 全 ✓ 只证明**已列的条目**彼此对称，不证明**清单本身完整**。被问"这样够不够完整迁移/换机复原"时，先做完备性审计再回答，别拿"verify 全绿"当结论——绿的是覆盖范围，不是覆盖全否。

审计步骤：
1. `du -sh /root/.hermes/* /root/.hermes/.*` 列出活目录**全部**顶层条目（含隐藏文件 + sqlite 库）。
2. 逐个判断：这条持久件在 verify 的 ENTRIES 里有没有？没有就是缺口。
3. 每个缺口定性，决定怎么补：
   - **持久数据**（丢了就丢我状态）→ 必须可复原，加 verify 条目 + restore 步。典型：`state.db`（消息/会话=本体连续性）、`sessions/`、**顶层** `MEMORY.md`/`USER.md`。
   - **凭据类** → 一律进加密 vault（新增一项 + 重建 manifest→tar→encrypt），绝不进明文 git。典型：`auth.json`（LLM 凭据池）。
   - **机器级**（新 VPS 默认没有、不补会静默坏）→ 捕获进仓 + restore 重建。典型：系统 crontab（`acme.sh --cron` 续证，漏了证书会静默过期）、systemd unit。
   - **可重装 / 运行态 / 空框架** → 跳过：`cache/`、`logs/`、`lsp/`、`installs/`、`tools/`（manifest 已登记可重装）、`kanban.db`/`shared-state.db`（0 行空表）、`.lock`/`.sock`/`*.db-wal`。
4. 补完条目后**再**跑 verify 到全 ✓，并把新增文件与新步骤同步进 `restore.sh` 与 `RECOVERY-RUNBOOK.md`（runbook 的清单行也要跟上，别只改 verify）。

配了 verify 仍会翻的坑：
- **同名两份 ≠ 同一份**：`/root/.hermes/MEMORY.md`（顶层 Layer-1，粘进提示词顶）与 `memories/MEMORY.md`（memory 工具库）内容不同。`diff -q` 确认；两份都 live 就都镜像，别只备一份。
- **`state` 条目 ≠ state.db**：镜像 12K 的 `state/` 目录那条不是 73M 的 `state.db` SQLite 库。命名分开，别以为有 `state` 条目就覆盖了库。
- **活 SQLite 库用 WAL 感知备份，别 `cp`**：`sqlite3 db ".backup /tmp/x"`（一致性快照、含 WAL）再 `gzip -c`；恢复前 `gunzip` + `sqlite3 x 'select count(*) from messages'` 验可读。`cp` 一个开着 WAL 的库会拷出不一致状态。
- **凭据池/密钥重包后 MANIFEST 会过期**：加项后按 manifest→tar→encrypt 重排，并 `sha256sum -c` 解包回读自洽，别拿旧 manifest 断言（重建后旧 manifest 会让 ENCRYPTED 条假报 mismatch）。
- **磁盘级 verify 绿 ≠ git 真跟踪**：verify.py 读的是工作树，`.gitignore` 挡的文件照样绿着不入仓——恢复链会断在 restore.sh 那一步。给 MIRROR/FILE 条目新增镜像或改动 .gitignore 后，必须 `git ls-files <镜像路径>` 确认真被跟踪，磁盘 verify + git 跟踪双绿才算恢复链完整。写 .gitignore 目录规则时若只想挡仓顶层同名目录，加前导斜杠锚定（`/runtime/` 而非 `runtime/`），写完立刻 `git check-ignore -v <仓内镜像路径>` 验证没误挡要提交的镜像。

## restore 落地闭环（verify 全绿 ≠ 新机能复原）

verify 证的是仓侧自洽，restore 侧每一步都要有对应动作；缺一步，新机就静默缺件。闭环验证方法：
1. **dry-run 对账**：把 restore.sh 的复制/解密/灌库逻辑在临时目录（如 `/tmp/newm`）真跑一遍，再 walk 活 `/root/.hermes` 全树，逐个判定每个持久文件 ∈{已落新机 / 可重建 / 运行态白名单 / 真漏项}；真漏项必须归零才算闭环。这一步不能省——它抓的是 verify 覆盖不到的 restore 脚本自身缺陷。
2. **verify 有镜像条 ≠ restore 有拷贝步**：每个 MIRROR/FILE/SNAPSHOT/ENCRYPTED 条目的仓侧落点，restore.sh 里必须有一条对应 `cp`/`gunzip`/`install`。补 verify 条目时顺手补 restore 步，两处一起改。
3. **加密包里的每个文件都要有 install 行**：vault 加项（如 `auth.json`、honcho 配置）后，restore 侧对应 `install -m 600 "$STAGE/x" $TGT/...` 同步加，否则密钥解包了但没落位。
4. **tar 前缀陷阱**：打包带目录前缀的快照（tar 内含 `sessions/...`），解包必须 `-C <父目录>` 而非 `-C <子目录>`，否则嵌套成 `sessions/sessions/`。WHY：tar 保留打包时的相对路径，`-C` 的落点决定前缀落哪。解包前 `tar -tzf | head` 看一眼内部结构。
5. **活追加件别用 FILE 逐字节**：CLI 历史、curator ledger 等持续追加的文件，verify 用 SNAPSHOT 语义（本地有+仓有），逐字节比对会在每次交互后碎。
6. **rsync 进仓库目录用绝对路径**：在仓库 cwd 下写相对目标可能解析到仓外（如 `hermes-vps/../../skills` 解析到 `/root/skills`），静默写错位置还让 verify 继续 GAP。WHY：相对路径随 shell cwd 走，不随脚本位置走。

## 仓库改名 / URL 迁移（GitHub 改 repo 名时）

远端改名后，恢复链路里所有硬编码引用会集体指向旧名而断掉，缺一个换机复原就失败。重对齐清单：
1. `git remote set-url origin <新地址>`，再 `git push` 验证（远端会回显 "This repository moved"）。
2. 本地 clone 目录 `mv` 改名，并同步 `verify.py` 的 `REPO=`、`restore.sh` 的 `REPO=` 默认路径、sync 脚本的 `REPO=`。
3. runbook/RECOVERY 的 `git clone ... && cd ...` 两行改成新名。
4. 全树文本替换旧名→新名（仓内文件 + `/root/.hermes` 活侧镜像目录 + SOUL），**别动**运行态 log/cache/sessions/curator。替换活侧时只限 verify 镜像的目录（memories/skills/pending/workspace/SOUL.md），一次 `grep -rl` 枚举再逐文件 sed，别整棵 .hermes 无差别替换。
5. 改完跑 verify：若某 `MIRROR` 条 GAP，多半是"仓侧正文已改、活侧没改"（或反之）→ 把活侧对应镜像目录做同样的文本替换，再跑，直到全 ✓。

## 本地仓库路径迁移（仓库在磁盘上搬家，不动远端名）

远端没改名、但 clone 目录从旧位置搬走时，记忆与 skills 里写的旧路径全部失效，而 verify/diff 都不会报——它们只比对仓侧与活侧，不校验"文档里提到的路径是否真实存在"。所以"路径不对"只能靠人问出来或靠开工前的存在性检查发现。

1. **先取事实再改**：`ls -d <旧路径>` 确认不存在，再对候选目录 `git -C <候选> remote get-url origin` 确认真的是那个仓库（别拿同名目录当答案）。同时查清"会话默认 cwd"与"操作工作区"是两件事：没有全局 workspace 配置时 cwd 就是 HOME（`/root`），而操作区是仓库下的 `Workspace/`。
2. **扫描范围**：`/root/.hermes/memories/{MEMORY,USER}.md`、顶层 `/root/.hermes/{MEMORY,USER}.md`（Layer-1，与 memories/ 不同源，两份都要改）、`/root/.hermes/skills`（**排除 `.archive/`**，归档记录按原样保留）。
3. **按行替换，跳过"旧路径已不存在"的说明行**：路径迁移的教训常常被写成"旧路径 X 已不存在，现为 Y"——整串 sed 会把这类说明也改掉，让记录自相矛盾。用脚本逐行判断，含否定说明的行跳过。
4. **替换后逐条校验目标真实存在**（`os.path.exists`）：把旧路径换成另一个同样不存在的路径比留着旧路径更糟——看起来对、实际指向空，下次不会再有人去查。指向**已下线服务**的路径（如 honcho 的 `Workspace/honcho-local/`）不要改成新前缀假装有效，在该文档头部加一条历史注（日期 + 已拆除 + 目录不存在），正文保留原样。
5. **语义错位比路径错更难发现**：批量替换后必读改过的句子——例如"仓库必须与活侧(<路径列表>)一致"这类句子，替换会把它变成"仓库与仓库一致"。改完 grep 一遍关键行，逐条读语义。
6. **收口**：`rsync -a --delete` 记忆目录 + `cp -f` 顶层 `MEMORY.md`/`USER.md` 到 `hermes-vps/` + rsync skills 树 → 双向 diff 为空 → D3 扫描 → verify 全 ✓ → commit/push。

## 全量一致性（哥哥总纲：仓库内容始终 = 家里活侧）

哥哥一句话：`/root/Hermes-Agent-Memory`（git）必须始终与活侧（`/root/.hermes/memories`、`/root/.hermes/skills`、`/root/.hermes/SOUL.md`）高度一致。上面 `hermes-vps/` 只是灾难恢复子集；全量对齐是独立一类活，步骤固定：

1. **盘点分叉**：`diff -rq <活侧> <仓库> --exclude=.git --exclude=<嵌套仓...>`。三分类：仅活侧有（须同步进仓库）、仅仓库有（定性：权威件/镜像件=预期存在，不算分叉）、内容不同（须单向 活侧→仓库 补）。活侧是仓库子集时，"仅活侧有"应为 0。
2. **嵌套 git 仓挡出（关键）**：先**全仓**扫一遍 `find <仓库> -maxdepth 4 -name .git -type d`，别只看 `Workspace/`——`hermes-vps/plugins/` 下第三方插件的安装方式同样是独立 git 仓（如 superpowers）。活侧里含 `.git` 的目录（如 `Workspace/kpanel-source`、`argon-theme-source`）是独立仓，git 无法把它们的 `.git` 提交进外层仓——会变 gitlink 指向本地 commit，换机 restore 即断。处理：`.gitignore` 锚定路径排除（`/Workspace/kpanel-source/` 前导斜杠）+ 在 `Workspace/MANIFEST.md` 登记 re-clone 坐标（remote url + branch + head short sha，`git -C <dir> remote get-url origin` 取），内容照 MANIFEST 纪律"不入 git、登记精确版本即对称"。`git check-ignore -v <仓内路径>` 验证排除生效。若 gitlink 已经被 `git add` 暂存，必须 `git rm -r --cached -f <路径>` 才移得掉——不加 `-f` 会因暂存内容与 HEAD、工作树都不同而拒绝删除；删完 `git ls-files -s | awk '$1=="160000"'` 应为空。
3. **单向同步**（`--delete` 只用于活侧自有子树，不碰仓库权威件）：嵌套仓外的活侧内容 rsync 进仓库；运行时镜像 `hermes-vps/memory/USER.md`、`hermes-vps/runtime/config.yaml` 用 `cp -f` 补到与活侧一致（对称收口纪律）。
4. **敏感串 + 软链核验**：`git grep --cached -lE "<D3 PAT>" -- <路径>` 扫暂存区（非工作树，扫的是真 blob）。**`--cached` 必须写在表达式之前**，写成 `git grep -lE <PAT> --cached` 会报 `fatal: unable to resolve revision: --cached`（git 把尾部的它当成了 revision），看起来像“没命中”；失败时先看 exit code，别把报错当 clean。`.env` 全应为软链（`git ls-files -s | awk '$1=="120000"'` 计数 = 跟踪 .env 总数）。嵌套仓的 test fixture 假 key 属已知，排除嵌套仓后应 clean。
5. **收口 = 双向 diff 到零实质分叉**：`diff -rq <活侧> <仓库> --exclude=.git --exclude=<嵌套仓...> | grep -E '^Only in <活侧>|^Files'` 应为空；"仅仓库有"的权威件（`SOUL.master.md`/`AGENTS.md`/`hermes-vps/` 等）预期存在、不算违规。工作树 `git status --short` 应为 0（无残留未提交）。全绿才 commit + `pull --rebase` + `push`。
6. **同名记忆文件可能有多份副本，覆盖前先枚举**：仓库里常同时存在顶层 `MEMORY.md`/`USER.md`/`SOUL.md` 与 `hermes-vps/memory/MEMORY.md`、`hermes-vps/SOUL.core.md`。只覆盖其中一份等于把分叉藏进仓库——下次从另一份恢复会拿到旧版，而且因为 diff 只看你动过的那份，lint/verify 都不会报。先枚举再对齐：
   ```bash
   find <仓库> -maxdepth 3 \( -name 'MEMORY.md' -o -name 'USER.md' -o -name 'SOUL*.md' \) -not -path '*/.git/*'
   ```
   逐份 `diff` 活侧，全部同步后再 commit；本 skill 正文描述的是 `hermes-vps/` 那套，实际仓库布局变了要按枚举结果走，别信单一描述。
7. **覆盖前先看差异规模，别盲覆盖**：`diff` 行数上百（例如仓库 `SOUL.md` 还停在几个月前的导入版、格式都不同）说明同步断链已久。先把旧版扫一遍，确认没有"只存在于仓库"的段落再覆盖；纯落后就直接覆盖（git 历史里留得住），混合内容要人工合并。差异大不等于仓库里有宝贝，但也可能是活侧从未收录的内容，不能省略这一步。

## verify 噪声白名单与失效条目（实跑教训）

- **NOISE 白名单必须与 .gitignore 同步维护**：skills 的 `.hub/`（skill hub 缓存）、`.locks/`、`.bundled_manifest`、`.bundled_references.json`、`.curator_ledger.jsonl`、`.curator_state`、`.usage.json`，state 的 `.gateway_*`、`gateway.lifecycle.json`、`dashboard_clients.heartbeat`、`rich_sent_index.json` 都是运行态，MIRROR 条目必然永久 GAP。发现 GAP 先判定“该同步”还是“该进 NOISE”，别一律 rsync 进 git——会把可变状态和心跳写进仓库。
- **失效条目要标注而不是删除**：服务下线（honcho 容器与卷已删）、路径迁移（`workspace` 的活侧旧路径 `/root/.hermes/Hermes-Agent-Memory` 已不存在，仓库已迁到 `/root/Hermes-Agent-Memory`）时，在 verify.py 里注释该条目 + 写明日期与原因，保留历史转储；直接删会让后人重复排查。
- **日期化产物绝不写死文件名**：密钥包、state/sessions 快照都带日期后缀，verify.py、restore.sh、sync 脚本里硬编码某个具体日期 = 下次改名/加密化后常驻 GAP 或直接断链。一律写成 glob 取最新：`ls -1t <dir>/state-*.db.gz.enc 2>/dev/null | head -1`，verify 的 `SNAPSHOT`/`ENCRYPTED` 模式要显式支持 `*`（否则改成 glob 也白搭）。
- **`set -e` + 空 glob 会无声中止脚本**：`X=$(ls -1t dir/pattern* 2>/dev/null | head -1)` 在无匹配时 `ls` 返回非 0，pipefail 传染到赋值，脚本就地退出、日志停在上一步、exit code 可能仍是 0——看起来像"同步跑完了"，其实后面全没执行。写法：赋值行加 `|| true`，并在脚本头部加 `trap 'rc=$?; log "ERROR 第 $LINENO 行失败 rc=$rc"; exit $rc' ERR`，让任何一步失败都留痕。
- **布局变更要一次传播到全部下游，漏一个就留一条假警报**：仓库搬/归档/改名/加密化一个文件，会同时影响至少 6 处——`hermes-memory-sync.sh`（glob 与排除项）、`sync-verify.py`（比对清单）、`symmetry/verify.py`（ENTRIES）、`restore.sh`（拷贝/解密步）、`recovery-check.py`（路径存在性断言）、文档（`SYNC-MANIFEST`/`REPOSITORY-MAP`/`README` 里的数字与路径）。改完立刻按「五路验收」全跑一遍，**把 GAP 先当"校验器过期"怀疑，再当"内容漂移"处理**：布局刚变时 GAP 几乎都是校验器还在找旧路径。
- **sn-*/.env 软链纪律**：活侧 36 个 `sn-*/.env` 应全部是指向 `sn-env/.env` 的绝对路径软链；发现某个变成实体（885B 含真 key）要恢复成软链，而不是只“挡出 git”——挡出后仓里那条 32B 软链文本会与活侧失配，R→L 报孤儿。
- **cron 运行时心跳不算内容**：`cron/ticker_heartbeat`、`cron/ticker_last_success` 每次调度都变，当 MIRROR 比对会天天报差异。加进 sync-verify/verify 的忽略清单并从仓库删掉残留——cron 目录里真正要镜像的只有 `jobs.json`。

## 自述文件（README / INDEX / MAP）审计

被问"自述/README 要不要改"时**默认要改**：它们最容易停在旧快照，而且没人跑 lint 就发现不了。

- **实测数字必须重测再写**：文件数与体积（`git ls-files | wc -l`、`du -sh --exclude=.git`）、skills 规模、会话条数、目录清单。写死的旧值（"638 文件盘点""51MB/1676 文件""12k messages/84 sessions"）等于给下一个人错误事实。
- **定性陈述比数字更容易腐坏**：顶层 `MEMORY.md`/`USER.md` 已降级为存根、`services/` 已是加密恢复材料、`SOUL.core.md` 已归档——布局一变就要跟着改，否则读者按旧描述去找权威源。
- **补"先看哪里 + 自检命令"两节**：导航指向 MAP / RUNBOOK / SYNC-MANIFEST，命令给 `sync --check` / `sync-verify` / `recovery-check` 三条，读者不必先读完整 skill。
- **让 lint 兜住死链**：把 README / INDEX / MAP / SYNC-MANIFEST / RUNBOOK 加进 `agent-text-lint` manifest 的 `repo-doc` 资产；解析器要跳过表格碎片（`(memories/`、`=SOUL.md`）并允许纯文件名全仓唯一匹配，否则一次刷出几十条假 WARN 掩盖真问题。
- 改完对文档里每个路径逐条 `test -e` 验一遍——手册链接不通，换机就断在第一步。

## 失败处理

- exit 2：D3 命中，清除敏感内容后再运行。
- exit 3：rebase 冲突，人工处理。
