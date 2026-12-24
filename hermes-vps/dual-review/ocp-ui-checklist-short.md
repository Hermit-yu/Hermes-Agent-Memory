# UI 重构验收（精简版，裁判快速判定）

任务：橘猫运维面板前端重构为曜石鎏金主题（演示站 panel.kejilion.pro 复刻视觉层），功能保留。
证据：/root/.hermes/dual-review/ocp-ui-evidence-*.md|txt

1. HTTPS 入口 200
2. 登录卡片居中（米灰背景白卡片金渐变）
3. 登录 {"ok":true}，dash 显示
4. 侧栏 13 入口 + 激活项浅金 #ded9ce
5. 概览 6 卡片 / 容器 12 行 / Nginx 8 行 / 资源 25+10+11
6. 文件管理浏览 + 预览 + 保存落盘 + 回滚恢复
7. 后台任务 hostdiag 完成日志 done
8. 审计 fs_write_sent + fs_rollback_sent
9. 前端测试 9/9，CSP nonce，无内联 style/onclick
10. 三服务 active，git 3e02f3c 干净
