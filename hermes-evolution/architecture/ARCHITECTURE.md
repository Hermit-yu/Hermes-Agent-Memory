# Hermes 七层架构快照 — Seven-Layer Architecture (L1–L7)

（本文件为当前 Hermes 环境 L1-L7 实际机制快照；"云瞳"项目已于 2026-10-23 整体拆除，本标题为生成时的误标，2026-12-03 已更正）

**文件**: `hermes-evolution/architecture/ARCHITECTURE.md`
**生成时间**: 2026-12-03
**来源**: 系统运行日志、gateway.log、agent.log、process-results、sub-store logs

## 七层模型（七层架构）

```
L1 Provider Layer → L2 Security Layer → L3 Runtime Layer → L4 Tool Layer → L5 Context Layer → L6 Agent Layer → L7 Application Layer
```

| 层级 | 名称 | 内容 | 状态 |
|------|------|------|------|
| L1 | Provider | agnesAI / Token.sensenova.cn / Api.agnes-ai.cn (三套) + openrouter fallback | EXISTING |
| L2 | Security | Command allowlist, basic auth (hermes/dashboard), audit logs, codex_login_flow=device_code | EXISTING |
| L3 | Runtime | Cron jobs (3), state.db sessions, gateway pid 1151, sub-store node bundle, /opt/GuanFu backend | EXISTING |
| L4 | Tool | 85 skills dir, 14 superpowers, 69 loaded, terminal/browser/web/MCP/SSH/Docker | EXISTING |
| L5 | Context | User profile SOUL.md, 6 profiles, memories, project knowledge folder, context assembly basic | PARTIAL |
| L6 | Agent | Main agent running, goal manager via config.yaml, self-correction via dual-review/weekly-audit-prompt | PARTIAL |
| L7 | Application | Workspace, AI热点周报, YunSu network opt, knowledge plan, automation cron | UNKNOWN |

## 关键节点

- **Gateway**: kind hermes-gateway pid 1151, telegram connected chat_id 8253910147
- **Dashboard**: systemd enabled 172.18.0.1:9119, basic_auth username=hermes
- **Cron**: ec3f986cb48f (周一08:30 AI热点周报), b6d74b841745 (周一09:00 independent auditor), 9c59439c2411 (vaultwarden version check)
- **Backup**: hermes-backup-2026-11-11-101208-37db0be7.zip (139MB) in /root/.hermes/backups/
