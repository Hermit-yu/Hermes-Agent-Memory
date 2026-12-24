# 切片 A（AI 助手）交付复核清单 — 2026-11-15

## 需求清单（逐条验收标准）

1. agent 注册 ai.chat 动作：探针输出 `{"action":"ai.chat","ok":true}`（启用态）或 disabled 非失败。
2. agent 注册 ai.status 动作：43 动作注册（42+ai.status），registry.go 含 `ai.status`。
3. panel 路由 /api/ai/chat 存在：登录后 POST 返回 `ok:true` 且 result.reply 非空。
4. panel 路由 /api/ai/capability 返回真实 agent 状态：`{"ok":true,"enabled":<agent真实态>,"model":"agnes-3.0-flash"}`。
5. AI 默认关闭安全基线：agent unit 文件含 `Environment=OCP_AGENT_AI_ENABLED=0`；无 drop-in 时 `ai=false`。
6. key 不落 unit/日志：/etc/ocp/agent-ai.env 0600；unit 用 `EnvironmentFile=-` 注入；journal 无 key 明文。
7. 审计留痕：auth-audit.jsonl 含 `"type":"ai_chat"` 且不含 message/history/password 字段。
8. 参数白名单：ai.chat 拒绝未知参数（测试 TestAIChatRejectsUnknownParam 过）。
9. 全量 Go 测试绿：`go test ./... -count=1` 无 FAIL。
10. check.sh 8/8 绿（前端断言 + 无内联 style + CSP nonce + JS 语法）。
11. 生产 HTTPS 入口 200：`curl -s -o /dev/null -w "%{http_code}" https://hermes.taoque.top/orangecat/` = 200。
12. 真实 LLM 往返已验证：能力查询 enabled:true 时 ai.chat 返回真实运维知识回答（非空、非模拟）。
13. 前端 AI 助手 section 渲染：secAI 可见、连接状态真实、composer/发送按钮存在。
14. 前端 ai=false 兜底：发送被阻止并提示"AI 能力未启用"。
15. git 推送完成：HEAD = fb4ae6e，工作树干净。

## 验收标准
- 全部 15 条 PASS → 交付，LEDGER +2
- 任一 FAIL → 修复后重跑裁判
