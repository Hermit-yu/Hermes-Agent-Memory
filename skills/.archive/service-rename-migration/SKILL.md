---
name: service-rename-migration
description: "In-place rename of a deployed service (module/systemd/nginx)"
version: "1.0.0"
author: 朴智妍 / Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [rename, migration, rebrand, systemd, nginx, refactor, vps]
    related_skills: [vps-web-deploy, vps-security-audit, engineering-framework]
---

# 服务原地改名/迁移（已部署生产服务的重命名与换装）

## When to Use

- 给已上线运行的服务改名/改品牌（代码 module、二进制、systemd 单元、系统用户、环境变量、运行时路径、对外访问路径全套换新名）。
- 迁移服务的安装布局（目录、用户、数据目录、配置路径）。
- 目标名被一个待退役的同名前代服务占用，需要先撤旧的再腾出名字。

Class task: 把一个正在生产运行的已部署服务，按新名字全套换装并保持对外可用，全程可回滚。

## Always-on 规则

- **改前先盘清单，再动手**：用 grep 全仓扫出所有要改的标识符及其大小写变体，分清「代码标识 / 部署标识 / 用户可见文案」三类再改。改名是高风险重构，不盘点就 sed 会漏改或误改。
- **未提交改动先提交为基线**：动手前 `git status` 有脏改动，先单独提交（真实修复单独一个 commit），再开始改名。这样改名 diff 纯净可审，回滚锚点也清晰。
- **全量备份后再动**：备份范围 = 源码树 + systemd 单元 + nginx conf + env 文件 + 数据目录，全打 tar 到 `/root/backup/<name>-<date>/`。注意已有备份可能不含数据目录——单独核验备份清单，缺什么补什么。
- **改完必须构建 + 测试 + 真实端到端验证**：编译过 ≠ 改对了。`make build` 后跑 `go test ./...`，再从对外入口真实登录 + 调真实数据 API，确认不是空壳。见 `references/rename-checklist.md`。
- **敏感物不入 git**：运行时数据目录（含凭据哈希/会话）必须在 `.gitignore`；推送前 grep 扫明文密钥/密码，命中先处理再推。

## 步骤

1. **摸现状**：定位新旧两套服务各在什么目录、哪些 systemd 单元、哪些端口、nginx 怎么反代。`systemctl list-units | grep <名>` + `ss -tlnp` + grep nginx conf。确认目标名是否被占用（占用则需先退役前代）。
2. **和用户对齐改名范围**（关键决策点，见 `references/rename-checklist.md` 的决策表）：改名到哪一层（仅界面文案 / 全量含代码 module / 折中）、对外路径用哪个（可能与前代撞车）、前代程序与数据目录各自怎么处理、是否要 git 远程推送。这些不问清会返工。
3. **退役占用目标名的前代服务**（如需要）：停服务 + disable → 摘 nginx 反代（先备份 conf）→ 删程序内容 → 清 systemd 单元 + `daemon-reload` → 清运行残留（run/日志/socket/用户组）。数据目录按用户意愿保留或删，保留则先单独补备。
4. **备份现有服务**：全量打 tar（源码 + 单元 + conf + env + 数据），核验备份里真含数据目录。
5. **停服务**：`systemctl stop` 全套单元，确认端口释放（`ss -tlnp`）。改名期间服务不能在跑，避免状态混乱。
6. **基线构建验证**：改名前先 `make build` 确认当前能编译，再开始改。改坏时分不清是原本就坏还是改名引入的。
7. **全量替换标识符**：用脚本按「长标识符优先」顺序批量替换（避免 substring 误替换，如 `panellite-panel` 必须先于裸 `panellite`）。大小写变体分别处理。改完全仓 grep 复核旧名残留归零。见 pitfall 1-4。
8. **重命名目录与 cmd 包**：`git mv cmd/<旧> cmd/<新>`；确认 Makefile 构建目标路径与产物名同步更新。
9. **重新编译 + 跑测试**：`make build` + `go test ./...`。module 名变了，测试包路径也跟着变，全绿才继续。
10. **切部署层**：改系统用户名（`usermod -l` + `groupmod -n`，保留 uid/gid）→ 改目录名 → 修正属主 → 迁移 env 文件（变量名同步改，文件权限 600）→ 装新 systemd 单元（按新模板）→ 删旧单元 + `daemon-reload` → `enable --now`。见 pitfall 5-8。
11. **切对外访问路径**（nginx）：先 `nginx -t` 校验，通过才 `nginx -s reload`。路径前缀改名时确认前端如何推导 base path（运行时自动推导则前端零改动；build 时烘焙则要重新构建）。见 pitfall 9-10。
12. **端到端验证**：`healthz`（注意服务可能只绑特定地址，别用 127.0.0.1 想当然）→ 真实登录 → 真实数据 API → 页面 title/品牌名核验 → 旧路径应回落主页或 404。
13. **提交 + 收尾**：git 提交改名（临时改名脚本别误入库，入库了 `git rm --cached`）。按需创建 GitHub 远程并推送（推前扫敏感物）。更新记忆与相关 skill。

## Pitfalls

1. **批量替换必须长标识符优先，否则 substring 误替换**：`xxx-panel`（单元名）若晚于裸 `xxx` 被改，会拼接出错误标识。替换规则按标识符长度降序排列，长名先改。
2. **大小写变体分别处理，别只改一种**：品牌名常有三变体（小写用于 module/用户/路径、`XxxYyy` 用于显示、全大写用于 env 前缀）。只 grep 小写会漏掉显示文案和 env。改完对每个变体单独复核归零。
3. **对外可见的标识符（session cookie 名、context key）也是改名牌的一部分**：这类名存在浏览器/客户端，虽不影响编译但属于品牌一致性与会话隔离。grep 残留时别只看编译单元，`.html`/`.js`/localStorage key 一并扫。
4. **临时改名脚本别误提交**：用 Python 脚本做批量替换时，脚本自身可能被 `git add -A` 带进库。提交后 `git ls-files | grep <临时脚本名>` 检查，误入就 `git rm --cached` + 删除。
5. **改系统用户名用 `usermod -l` + `groupmod -n` 保留 uid/gid**：这样原数据目录/文件的属主关系不乱（只换名字不换 id）。改完 `chown -R` 修正属主用新组名。`userdel` 会顺带删主组，别在还想保留用户时用 `userdel`。
6. **迁移 env 文件同步改变量名，别只搬文件**：旧 env 用旧前缀，新服务读新前缀。只 `mv` 文件不改变量名 → 服务起来但读不到配置（回落默认值或启动失败）。迁移时 `sed` 改前缀，迁完核对变量名与代码里 `os.Getenv` 引用一致。
7. **服务健康检查别想当然用 127.0.0.1**：生产服务常只绑特定网关地址（如 docker 网桥网关）供 nginx 反代，绑 `127.0.0.1` 的 curl 会得 000 而误判服务没起。先 `ss -tlnp` 看真实监听地址，再打对应地址的 healthz。
8. **`systemctl list-unit-files | grep <名>` 有假阳性**：grep 子串会匹配无关单元（如 grep `ocp` 命中 `procps`）。清单元后用精确模式复核，别被假阳性误导以为没清干净。
9. **前端 base path 是运行时推导还是 build 时烘焙，决定路径改名要不要重新构建前端**：运行时从 `window.location.pathname` 推导的，nginx 换前缀后前端零改动；build 时烘焙的（Vite `import.meta.env` / Next.js rewrites），换路径必须重新 build。动手前先确认属于哪种，别盲目重构建或漏构建。
10. **子路径反代依赖 nginx 尾斜杠剥前缀**：`location ^~ /<新>/ { proxy_pass http://<upstream>/; }`（proxy_pass 带尾斜杠）把前缀剥掉再转发。后端按根路径伺服、前端用运行时 BASE_PATH 生成绝对 `/api/...` 路径时，靠这个尾斜杠对齐。改路径时别动这个尾斜杠语义。
11. **已有备份清单要核验是否含数据目录**：按日期命名的旧备份常只含源码/skill/conf，不含运行数据目录。退役前逐项核验备份清单，缺数据目录就单独补一份，别假设"有备份了"就够。

## 退役前代服务的边界

退役 ≠ 破坏性删除。用户明确要求"不留后路"才彻底删数据目录；否则程序删、数据目录保留备份。任何删除动作前确认备份完整，删后用 `ss -tlnp` + `find` 逐项 canary 确认目标端口已放、无关服务未受影响。详细决策点见 `references/rename-checklist.md`。