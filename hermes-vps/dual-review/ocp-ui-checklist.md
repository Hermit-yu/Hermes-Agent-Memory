# UI 重构验收需求清单（曜石鎏金主题）

任务：橘猫运维面板前端全量重构为曜石鎏金主题（按演示站 panel.kejilion.pro 复刻视觉层），功能逻辑保留。
验收标准：每条必须有真实可验证证据（浏览器渲染/API 响应/磁盘状态），不接受空口。

## 验收条目

1. 生产 HTTPS 入口 https://hermes.taoque.top/orangecat/ 返回 HTTP 200
2. 登录页渲染：曜石鎏金登录卡片居中（米灰背景、白色圆角卡片、金色渐变品牌图标+登录按钮）
3. 登录成功：POST /api/login 返回 {"ok":true}，浏览器 loginBox 隐藏、dash 显示
4. 侧栏结构：13 个导航入口 + 品牌区"橘猫运维" + 底部用户区
5. 侧栏激活项浅金高亮：.sidebar__link.router-link-active 背景 rgb(222,217,206)（#ded9ce）
6. 顶栏标题随导航切换：概览→容器→Nginx→文件管理 时 topbar 标题更新
7. 概览 6 个指标卡片真实渲染（CPU/内存/磁盘/容器/站点/Uptime）
8. 容器视图 12 行真实数据（Docker 容器列表）
9. Nginx 视图 8 站点行（server_name 列表）
10. 文件管理视图：/home/web 浏览真实目录条目，/tmp 浏览 scratch 文件
11. 文件预览：/tmp/ocp-ui-refactor.txt 显示内容 + 保存/回滚按钮可用
12. 文件保存写操作：修改内容点保存 → 磁盘真实落盘 + 快照生成
13. 文件回滚：点回滚 → 磁盘恢复原始内容
14. 后台任务：点"主机体检" → 任务完成，日志显示 start hostdiag/done
15. 资源视图：镜像 25 行 + 网络 10 行 + 卷 11 行
16. 审计留痕：fs_write fs_write_sent + fs_rollback_sent 记录在 /var/log/ocp-panel/auth-audit.jsonl
17. 前端测试 9/9 断言全绿（check.sh [7/8]）
18. CSP nonce 保留、无内联 style=/onclick=（main_test TestHandleIndexUsesNonceCSP 通过）
19. 三服务 active（ocp-agent/ocp-panel/ocp-sampler）
20. 曜石鎏金主题色实测：--brand #7c5818、--theme-accent #a28227、body 米灰 rgb(228,225,221)
