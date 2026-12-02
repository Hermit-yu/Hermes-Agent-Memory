---
name: netopt-canary
version: 0.1.0
stage: draft
---

# netopt-canary

## 用途 (purpose)
防火墙/网络配置变更后的 canary 验证：发包探测确认规则真实生效，未验证=未生效。

## 适用场景 (applies_when)
ufw/iptables/nftables 规则变更、enable/disable、nginx 反代端口改动后。

## 不适用场景 (not_applies_when)
纯查询操作（ufw status / ss -tlnp）；未做任何变更的基线采集。

## 输入要求 (input)
变更描述 + 探测目标（IP:端口 或 域名）+ 期望结果（通/断）。

## 输出要求 (output)
探测命令、实测结果、与期望是否一致、PASS/FAIL 结论（FAIL 时给出回滚指引）。

## 执行流程 (procedure)
1. 记录变更前状态（ufw status / 探测基线）
2. 执行变更
3. 立即 canary 探测（TCP: bash -c 'echo > /dev/tcp/IP/PORT' 或 curl --max-time 3；UDP: nc -zvu）
4. 结果比对期望值；不一致=未生效，立即回滚
5. 回写审计日志（preflight.py）

## 错误处理 (error_handling)
探测超时/被拒但期望为"通" → 判定未生效，走 rollback-manifest 回滚并记录 failure_log。

## 安全边界 (safety_bounds)
canary 探测本身是只读，A0 级；但"立即回滚"动作属高风险，须先 preflight 审批。不得在探测中改动规则。

## 测试案例 (test_cases)
tests/run.sh：模拟一个必然关闭的端口，验证脚本正确输出 FAIL 并 exit 1。

## 版本记录 (changelog)
- 0.1.0 草稿（来源：MEMORY canary 验证纪律 2026-10-13 + EXP-002）
