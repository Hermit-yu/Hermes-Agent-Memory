# Hermes Agent 升级报告：v1.0.8+35 → v1.1.2

- 日期：2026-12-28
- 起点：v1.0.8+35.g37ed0a6（commit 37ed0a66f956）
- 终点：v1.1.2（commit d8778557d325，stable channel，detached HEAD）
- 方式：`hermes update --yes`（git 安装）
- 耗时：17:03:21 → 17:46:20，**43 分钟**（预估 10–20 分钟，实际偏长：git 拉取 ~3600 个提交占 38 分钟）

## 一、版本

| 项 | 值 |
|---|---|
| 版本号 | v1.1.2 (2026.9.24) · stable |
| commit | d8778557d325 |
| 安装方式 | git（/root/.hermes/hermes-agent） |
| 分支状态 | HEAD detached at tag v1.1.2（stable 通道） |
| 本地改动 | hermes_cli/config_defaults.py（25000 字符上限）升级后保留 |

## 二、验证结果

- `hermes --version` → v1.1.2 (2026.9.24) · stable · local d8778557d325 ✓
- 更新回执 update_20261228_090321_602071：plan / snapshot / apply / deps / build 全部 success ✓
- 网关 17:46:44 重启，已加载新代码（gateway.log）✓
- `control-vps all` 全绿（lint 0 FAIL / cron 0 FAIL / verify 对齐 / 备份正常）✓
- hermes cron 14 个任务全部保留 ✓
- 3 个自定义 profile 保留，config 格式自动迁移 v60 → v61 ✓
- 升级标记 .hermes-update-in-progress 已清理 ✓
- `hermes update --check` → Up to date (stable v1.1.2) ✓
- `hermes doctor` 8 条提示，均为既有问题（custom_providers 旧列表格式 ×3、npm 漏洞 ×2、superpowers 两个子插件 schema 无效被关 ×2、setup 提示 ×1），非本次升级引入
- 升级最后一步（drain 等待 + post-update notices）因网关重启被中断；cua-driver 0.82.1 已就位，无功能缺失
- 残留：.git/hermes-update.lock（flock 内核锁，进程退出即释放，无影响）、.git/hermes-update-recovery/（回滚用恢复代码）

## 三、破坏性变更 / 需要留意的默认值变化

**v1.1.0 改默认值（本机实测生效）：**
- `cron.proactive` 默认 true → Hermes 会主动建议定时任务（实测 true）
- `display.prompt_suggestions` 默认 true → 每条建议多一次模型请求（实测 true）
- `lsp.enabled` 默认 false → 语言服务器不再自启（实测 false）
- 语音转写默认不再因为存在 key 就走付费 API，需设 `stt.provider`
- 终端命令不再能看到 Hermes / 插件 / MCP 的密钥；需 `terminal.env_passthrough` 放行
- `hermes dashboard` 改为一次性链接；反代后需 `dashboard.public_url`（本机已配 https://hermes.taoque.top）
- 插件自动更新；被吊销的技能停止加载；`goals` 最多 250 轮
- `browser_exec` 从 messaging / API 调用会先询问确认
- Linux 上 agent 命令以更低 CPU 优先级运行
- 移除：skills.sh 与 ClawHub 技能源（本机无来自这两个源的技能）；`hermes gateway migrate --address/--keep-webapp-address`；`display.file_mutation_verifier`
- Docker 不再挂载 home 目录；xAI 退役模型需 `hermes migrate xai --apply`（本机不用）

**v1.1.2 自身：** 343 PR / ~1128 非合并提交；新功能「任务完成后提供定期重复卡片」（试用，仅新装用户）；已知问题：浏览器版跨机器聊天回连。

**对本机的影响评估：无破坏性影响。** 唯一需要决定的是两个新默认 true 的开关是否关掉（见建议）。

## 四、建议

1. `display.prompt_suggestions` **不用关**：它只在有输入框的界面（cli / tui / desktop）生效——回复后在输入框里用淡字猜你下一句，按 Tab 接受。源码 `agent/prompt_suggestion.py` 的 `_COMPOSER_PLATFORMS = {"cli","tui","desktop"}`，Telegram 会话直接被跳过，不产生任何额外请求。（初版报告里「关掉省请求」的建议有误，已更正。）
2. `cron.proactive` 可视需要保留（会主动建议定时任务）。
3. 下次升级预计耗时按 45 分钟留窗口；更新时网关会等当前会话空闲才重启，本次 drain 被中断不影响功能。

## 五、回滚路径

- 升级前快照：`/root/.hermes/logs/update_receipts/update_20261228_090321_602071_*.json`（含 plan/snapshot 记录）
- 恢复代码：`.git/hermes-update-recovery/37ed0a66f956...`
- 手工回滚：`cd /root/.hermes/hermes-agent && git checkout 37ed0a66f956`（v1.0.8+35），再 `hermes update --check` 验证
