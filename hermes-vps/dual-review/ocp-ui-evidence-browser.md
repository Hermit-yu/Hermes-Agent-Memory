# 浏览器渲染验证证据（UI 重构后，生产 HTTPS 环境实测）

来源：浏览器真实渲染 https://hermes.taoque.top/orangecat/（登录后），js() 读取 computed style 与 DOM 数据。

## 主题色实测（曜石鎏金）
- body background: linear-gradient(rgb(228,225,221) 0%, rgb(228,225,221) 608px)   # e4e1dd 米灰 ✓
- body color: rgb(40,37,32)  # 282520 深褐文字 ✓
- font-family: Inter, ui-sans-serif, ..., "PingFang SC", "Microsoft YaHei" ✓
- .sidebar background: rgb(233,231,227), width 252px, border-right 1px solid rgb(215,214,211) ✓
- .sidebar__link.router-link-active: background rgb(222,217,206) #ded9ce 浅金, color rgb(81,58,16) 深金, font-weight 600, border-radius 12px ✓
- .topbar: background rgb(237,236,233), height 70px, border-bottom 1px solid rgb(215,214,211) ✓
- .metric-card: background linear-gradient(rgb(240,239,237), rgb(237,236,233)), border 1px solid rgb(215,214,211), border-radius 12px, box-shadow rgba(18,16,14,0.07) 0 1px 2px ✓
- .metric-card__value: font-size 26px, color rgb(40,37,32), font-weight 700 ✓
- .brand__mark: background linear-gradient(145deg, rgb(124,88,24), rgb(162,130,39))  #7c5818→#a28227 金色渐变 ✓
- #btnRefresh: background rgb(240,239,237), border 1px solid rgb(215,214,211), border-radius 8px, 34x34 ✓

## 各视图真实数据（DOM 计数）
- 概览：6 个 .metric-card（CPU/内存/磁盘/容器/站点/Uptime）
- 侧栏：13 个 .sidebar__link，激活项随导航切换
- 容器：#dockerT tbody 12 行
- Nginx：#nginxT tbody 8 行
- 文件管理：/home/web 16 行（首行 ".."），/tmp 浏览 scratch 文件
- 后台任务：主机体检→完成，日志 "start hostdiag / hostname=taoque / uptime=2459221.74 / load1=1.65 / done"
- 资源：镜像 25 行 + 网络 10 行 + 卷 11 行

## 写操作真实落盘（/tmp scratch，P4-2 纪律）
- 预览 /tmp/ocp-ui-refactor.txt（25 B）→ 保存 "ui-refactor-saved-content-v2" → 磁盘真实更新 + 快照 /var/lib/ocp/fs-snapshots/1794721457539705445-ocp-ui-refactor.txt.snap
- 回滚 → 磁盘恢复 "ui-refactor-test-content"（原始内容）
- 审计：fs_write fs_write_sent + fs_rollback_sent 留痕

## 导航切换
- 点"容器"→ 激活项变"容器"、secDocker 显示、secOverview 隐藏、顶栏标题"容器·taoque"
- 点"Nginx"→ secNginx 显示、8 站点行
- 点"文件管理"→ secFs 显示、fsPath=/home/web

## 登录页（file:// 渲染验证）
- 登录卡片精确居中（boxLeft 450, boxRight 830, vw 1280, centered True）
- 米灰背景、白色圆角卡片、金色渐变品牌图标+登录按钮（vision 确认）
