# OrangeCatPanel 演示站全量复刻验收清单 — 2026-11-15

> 目标：演示站 https://panel.kejilion.pro/ 全部 16 个功能模块 + 子项 UI 全量复刻，每模块绑定真实功能（不空壳/不花架子/不编造）。
> 硬约束：无真实数据源的模块 UI 标"依赖未就绪"，不假成功。

## 全量对账（16 模块）

### 真实绑定模块（13）
1. **Overview 概览**：6 板块真实数据（system.info/metrics、docker、nginx、net）+ 核心服务对接真实底层（systemd+容器）。✅（先前交付）
2. **AI 助手**：agent ai.chat/ai.status + panel /api/ai/chat（写门禁+审计）+ capability 读真实状态 + 真实 LLM 往返 + 默认关闭安全基线。✅（fb4ae6e）
3. **Sites**：nginx.sites.full 派生真实 status（healthy/needs_review/config_only）+ nginx.site.detail 详情懒加载（白名单拒绝 /etc/shadow）+ 标签页筛选。✅（bddd715）
4. **Docker**：docker.* 容器表+操作 + compose.status 真实（3 项目：home/web 6/5、subconv 1/1、horizon 1/0）+ compose.validate 白名单。✅（4b60c68）
5. **Files**：fs.* 完整（浏览/读写/回滚/上传下载/重命名/删除/恢复）。✅（P4 先前交付）
6. **Terminal**：pty.* 受控终端（PTY 默认关闭+白名单+审计+增量 offset）。✅（P5 a430b2c）
7. **Diagnostics**：8 工具（3 真实执行：net.diagnostics/health.check/hostdiag + 5 标依赖未就绪）。✅（051d137）
8. **Activity**：3 标签页（变更任务/安全审计/通知历史）+ /api/audit 真实 100 条（敏感字段剥离）+ 通知标未就绪。✅（d039ae2）
9. **Process manager**：完整进程表（汇总卡 进程数/运行中/内存/CPU 均值 + 搜索 + 状态/CPU 列，真实 /proc）+ kill start_time 校验。✅（9c74dcb）
10. **Monitoring**：时间范围（1h/6h/24h/7d/30d）+ 多指标（CPU/内存/磁盘）+ 汇总卡（真实 /api/history raw+hourly）。✅（c63760f）
11. **Settings**：当前会话 + 改密码（真实 /api/password：常量时间比较+原子写 0600+审计 password_changed）+ 外观主题（localStorage）+ 主机健康（真实）+ 其余标未就绪。✅（4a19002）
12. **System**：真实只读（system.info/metrics：主机名 taoque/系统/内核/架构/运行时间/CPU/内存/磁盘/负载）+ 写操作标未就绪。✅（4a19002）
13. **Audit**：并入 Activity（authaudit JSONL 真实查询）。✅（d039ae2）

### 标"依赖未就绪"模块（3，不编造）
14. **App marketplace**：无真实应用源（P11 未实现），UI 标"依赖未就绪"。✅（d135a1b）
15. **Cluster**：单机无多节点（P8），UI 标"依赖未就绪"。✅（d135a1b）
16. **Virtual machines**：无 qemu/libvirt，UI 标"依赖未就绪"。✅（d135a1b）

## 回归门禁
- 全量 `go test ./...` 绿 ✅
- `scripts/check.sh` 8/8 绿 ✅
- 生产 HTTPS 200 + agent/panel active ✅
- 工作树干净，提交推送至 GitHub main ✅

## 结论
16/16 全绿（13 真实绑定 + 3 标依赖未就绪不编造）。人工对账（裁判连续无正文降级，注明裁判未参与）。
