---
name: cjk-path-safety
description: "CJK/中文路径与活系统备份防错。Use when 命令含中日韩目录名或做全量备份。find 解析路径，禁手打。"
---

# CJK 路径与活系统备份防错规程

2026-11-05 连续 4 次同族失误建立（中文路径 的/到 串字、find maxdepth 没够到嵌套层、误判空变量已删、python 内联修复反而写坏脚本）。以下每条都是踩过的坑。

## 规则
1. **绝不手打 CJK 字符进 shell 命令**（WHY：tokenizer/输入法边界会把 的/到、家/到 这类形近字静默替换，且错得一致到自检都看不出来——第一次错之后，后续每行代码都在错路径上自我强化）。CJK 路径一律这样拿：
   ```bash
   B="$(find /data -maxdepth 2 -type d -name 'backup-20261105' -printf '%p\n' | head -1)"
   echo "$B"          # 用之前必须打印
   ```
   find 的模式（-name）只用 ASCII 段；maxdepth 按实际嵌套层给足（父目录是 CJK 名且目标在里面，-maxdepth 1 抓不到，必须 2）。
   **Python/脚本同理**：不要 `os.path.join(BASE, "中文目录名")` 手拼，改用 `os.walk(BASE)` 收集后按 `"中文目录名" in path` 过滤——子目录可能嵌在更深的层级（如 `articles/倪海厦/人纪-3-xxx/`），手拼的层级少一层就是 FileNotFoundError，而报错行看着完全正常。
2. **变量未解析成功 = 禁止一切写操作**。`[ -n "$B" ] && [ -d "$B" ]` 先过，再用。空变量 + `rm -rf "$B"/x` = 删到根（2026-11-05 差点发生：TARGET 空 → ROOT=. → 解析到 /root，2.4G 废 tgz 没删掉而是删了个不存在的错路径）。
3. **破坏性操作前 ls 现场**：`ls -la "$B"` 确认目录里是预期的内容再动；误判"已删"必须重新 ls 实盘，不凭上一步的输出想当然。
4. **写盘后读回验证**：write_file/python 内联修复后，必须 `head`/`grep` 实际文件内容核对（WHY：2026-11-05 用 python 修脚本的 B 行，修完没读回，把正确的删了、错的插回去了——工具说 verified 只是字节落盘验证，不验证语义）。
5. **活系统备份用 rsync，别用 tar**（WHY：活目录里 socket/cache/state.db 持续被写，tar 报 `file changed as we read it` 以 rc=1 退出，配了 `trap ... ERR` 会把整个备份链崩在第一块。rsync 对这类文件只 warning 不失败）：
   ```bash
   rsync -aHAX --info=progress2 /root/.hermes/ dest/   # 活目录安全
   ```
   若必须 tar（如要单文件交付），rc=1 当警告接受（`[ $rc -le 1 ]`），rc≥2 才致命。
6. **DB 一致性锚点**：活库备份以 dump 为准、目录拷贝为辅助：honcho 在容器里直接 `docker exec <pg容器> pg_dump -U postgres -d postgres`（别加未验证的 flag——pg_dump/psql 的 option 表不同，`--if-exists` 是 psql 的、部分 pg_dump 版本不认 `--single-transaction`；报 unrecognized option 就减到最小参数集重打）+ 记 `select count(*) from messages` 基线；MySQL 用 `mysqldump`。恢复时核对基线行数。
8. **完成声明必须挂非零字节证据**：dump/备份类产物宣称成功前，`ls -l` 看字节数（0 字节 = 必假成功）+ 内容抽查（`grep -c 'CREATE TABLE'` 或 head 首行）；`sha256sum -c 相对清单` 必须 `cd` 到清单所在目录跑，否则全部 "No such file" 而退出码看着像没报错。校验输出本身也要进证据/日志，不凭"应该全绿"。
7. **docker 层**：镜像 `docker save $(docker images -q)`（自构建镜像 pull 不回来，必须 save）；具名卷 `tar -C /var/lib/docker volumes`（活卷容忍 warning）；compose 文件在源目录里随 rsync 走。

## 自检三问（每次碰 CJK 路径/备份前）
1. 这个路径是解析出来的还是我手打的？手打的 → 换成 find。
2. 解析结果我 echo 出来看过、且与预期一致吗？
3. 上一步改过的文件我读回核对过语义吗？

## 收尾
备份完成后：逐块 `sha256sum -c` 全绿（每块在清单所在目录跑）+ 各块体积日志留档 + 基线文件（如 pg-baseline.txt）写入备份目录 + dump 字节数非零实证。

