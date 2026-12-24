# KPanel 主题配色参考（UI 重写蓝本）

从 kpanel.kejilion.sh 官网实机提取（2026-11-15）。用于按 KPanel UI 样式/主题配色重写运维面板前端。KPanel 为 AGPL-3.0-only——**只取配色/设计语言概念，不复制其代码/字段/文案/图标素材**。

## 四个主题（官网 swatch 渐变，实机截图 vision 提取）

| 主题 | 模式 | 渐变 swatch | 主色 | 特点 |
| --- | --- | --- | --- | --- |
| 暮色映窗 | 经典模式 | `#2C1945 → #874687 → #E38BB8` | 洋红 `#E91E63` | 侧栏导航/结构化表单，最贴近常规面板形态 |
| 霓虹都市 | 3D 桌面 | `#4D284F → #CC7BA4 → #EDB17D` | 霓虹粉+青 | 赛博朋克，桌面模式 |
| 星港轨道 | 3D 桌面 | `#111C3F → #376EAA → #6AC9D4` | 星海蓝 | 冷静科技，桌面模式 |
| 山峦入境 | 登录页 | `#0D2639 → #517F94 → #B7D9E2` | 钢蓝 `#4A6B8A` | 沉稳专业，登录页 |

## 暮色映窗（经典模式）核心设计语言 —— 推荐蓝本

深色半透明 + 洋红点缀，模糊城市夜景背景。

- **主色**（按钮/链接/激活项/标签）：洋红 `#E91E63`（近似 `#D81B60`/`#EC407A`）
- **侧栏背景**：深紫半透明 `#1E1B2E` / `#2A2438`；文字浅灰白 `#E0E0E0`；激活项洋红底白图标
- **主内容背景**：深色半透明 `#2A2438`/`#1E1B2E`（覆盖模糊城市景观）
- **卡片**：深色半透明 `#2D2B3A`；边框细线 `#4A4458`
- **主按钮**：洋红底 `#E91E63` 白字；次要按钮：深底 + 洋红边框洋红字
- **链接/标签**：洋红文字
- **字体**：无衬线系统 UI（PingFang SC / Microsoft YaHei / system-ui）

## 提取方法（以后要重取）

1. 浏览器打开 `https://kpanel.kejilion.sh/`，等渲染。
2. 主题 swatch：`document.querySelectorAll('.theme-option')` 每个取 `.theme-swatch` 的 `getComputedStyle().backgroundImage`（linear-gradient 三个色点）。
3. 实机截图：官网 CDN 图片 `https://kpanel.kejilion.sh/kpanel-theme-{neon,orbit,market,login}.webp`，下载后用 vision_analyze 让视觉模型读侧栏/卡片/按钮色值。
4. 截图文件暂存 `/tmp/kpanel-themes/`（用完即弃，不入 git）。

## 应用建议

- 运维面板是 **Monitor/Operate 表面**（监控状态 + 操作动作），不是营销页——不要 centered hero + 三卡片。保留现有全部功能（登录/概览/容器/nginx/文件管理/后台任务），只换视觉层。
- 深色主题为主；洋红 `#E91E63` 单一主色，不用彩虹调色板；背景用深紫半透明 + 可选模糊壁纸。
- 前端 skill 组合：`frontend-design`（审美方向）+ `creative/popular-web-designs`（真实设计系统参考）+ `creative/claude-design`（设计流程/防 slop）。
