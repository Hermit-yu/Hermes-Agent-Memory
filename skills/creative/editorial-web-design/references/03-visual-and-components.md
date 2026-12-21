# 03 视觉风格与组件规范

## 语义 token 体系

先定义语义，再映射具体色值。六级基础色 + 高亮块专用色：

| token | 语义 | 浅色示例 | 深色示例 |
|---|---|---|---|
| `--bg` | 页面底色（暖白而非纯白） | `#faf9f6` | `#161513` |
| `--side` | 侧栏底 | `#f7f5ef` | `#1a1917` |
| `--card` | 卡片 / 浮层 | `#fffdf9` | `#201e1a` |
| `--soft` | 悬停 / 次级底 | `#f3efe6` | `#26231d` |
| `--ink` / `--ink-2` / `--mute` | 正文 / 次级 / 弱化 | 深 → 浅 | 浅 → 灰 |
| `--line` / `--line-2` | 细边框 / 强边框 | 暖灰 | 冷灰 |
| `--accent` / `--accent-ink` / `--accent-soft` | 强调 / 文字级强调 / 强调底 | 古铜金系 | 香槟金系 |
| `--danger` | 错误 / 危险 | 暗红 | 亮红 |
| `--pine*` | 深色高亮块（浅色模式下也是深色） | 深色 | 比底色略亮，1px 描边分层 |

补充 token：

- 字体：`--sans`（系统无衬线栈）、`--ask`（衬线，用于问题 / 大标题）、`--mono`（编号 / 数字）。
- 字号：`--fs-h1: clamp(26px, 2.4vw, 32px)`、`--fs-h2: 19px`、`--fs-title: 17px`、`--fs-body: 14px`。
- 宽度：`--wrap: 1120px`（内容）、`--read: 720px`（正文阅读）。
- 动效：`--ease: cubic-bezier(.32,.72,0,1)`、`--quick: .14s`、`--shadow: 0 1px 2px rgb(.../.05)`。

## 配色纪律

- 强调色只用于：链接 hover、选中态图标、徽标、细左边条、当前项；**禁止大面积铺色**。
- 深色模式不是把浅色值反转，而是重新映射整套 token；深色高亮块用 1px 描边分层，别靠纯色差。
- 一套主色 + 一种浅底 + 必要警示色，单页内不扩张色板。
- 状态色语义一致：成功 / 中性 / 弱 / 错误四档，避免同一状态在不同组件用不同颜色。

## 字体与排版

- 只用系统字体栈：无衬线做 UI 与正文，衬线做问题标题与大标题，等宽做编号与数字。
- 不引入外部字体 / CDN / 图片资源；离线可用、首屏无闪烁。
- 中文标题：`line-clamp: 2`，`overflow-wrap: anywhere`，`text-wrap: pretty`。
- 数字用 `font-variant-numeric: tabular-nums`，避免刷新时宽度跳动。
- 元信息行用 `::before` 插入分隔点，避免在数据里拼字符串。

## 核心组件规范

### 1. 路线图块（深色高亮块）

- 结构：标题 + 领域选择器 + 全部入口；下方主线步骤栅格 `--n` 列；横切步骤另起一行。
- 步骤头用斜纹虚线 + 箭头；问题条目右侧放「新 N」徽标，只有 `> 0` 才渲染。
- 悬浮摘要：进入 / 聚焦时按需拉取，用 `Set` 去重；取该问题下第一篇的理由截 90 字；无内容不渲染。
- 浮层宽度用 `min(330px, 78cqw)`（容器查询单位），靠近右侧的列自动翻到左边。
- 窄屏：单列、隐藏箭头、隐藏浮层（触控无 hover）。

### 2. 列表行

```
[图标/首字] [标题(2行) · 理由(2行) · 元信息行] [封面]
```

- 整行可点击：标题链接用 `::after { position:absolute; inset:0 }` 覆盖整行；行内其它链接用 `position:relative; z-index:2` 保持独立可点。
- hover 浅底；当前项左侧 3px 强调色竖条（`transform: scaleY()` 过渡）。
- 首字色块：标题首个非标点字符，色相由字符码哈希 `% 360` 生成，深浅两套色阶。
- 封面固定 80×56 / 160×90，`object-fit: cover`，`flex-shrink: 0`；窄屏可隐藏。
- 锁定行：只显示标题 + 锁标记 + 序号；不显示理由、标签、封面。

### 3. 图标 / 头像容器（高频错位点）

**错误写法**：把 `span` 当图片容器，只给宽高和 `object-fit`，内部文字与 `<img>` 走行内流 → 图片换行掉到方框外。

**正确写法**：

```css
.thumb {
  position: relative; overflow: hidden;
  display: grid; place-items: center;   /* 首字居中 */
  width: 48px; height: 48px; border-radius: 8px; flex-shrink: 0;
}
.thumb img {
  position: absolute; inset: 0;         /* 完全贴合容器 */
  width: 100%; height: 100%;
  object-fit: cover; border-radius: 8px;
  background: #f2f0ea;                  /* 加载态neutral底 */
}
```

- 图片 `onError` 时移除自身，露出居中首字；不要留下破图图标。
- `object-fit` 对非替换元素（span/div）无效，只对 `<img>` / `<video>` 生效。

### 4. 封面回退链

- 候选顺序：数据层已确定的封面 → 按资源 ID 现拼的封面 → 站内生成的默认封面。
- `onError` 逐级切换；全部失败时保留一个**同尺寸空位**（`display:block` 的 span），不删节点、不改版式。
- 外链封面统一走同源代理，代理只放行库中真实存在的地址，避免变成公开图片代理。
- 默认封面由服务端按「领域色 + 标题 + 域名」现画，不落磁盘。

### 5. 其它基础组件

| 组件 | 规范 |
|---|---|
| 空态 | 一句明确中文文案；无数据时不渲染整个区块而非留空壳 |
| 计数说明 | 「共 N 篇，你能读 M 篇」；`visible < total` 才显示后半句 |
| 分页 | 上一页 / 第 N / M 页 / 下一页；≤1 页不渲染 |
| 徽章 | 细边框小尺寸；状态色只分浓淡，不用涨跌色 |
| 锁定清单 | 列表末尾独立区块；标题 + 🔒 第 N 篇 + 开通会员入口 |
| 来源卡片 | favicon + 一行元数据 + 查看原文；外链 `noreferrer nofollow` |
| 媒体嵌入 | 按平台分发；不可达时退「封面 + 点击到原站」卡片，不挂灰色错误页 |

## 可访问性

- `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }`。
- 交互元素带 `aria-label` / `aria-haspopup` / `aria-expanded` / `role="tooltip"` / `role="listbox"`。
- 装饰性图标 `aria-hidden="true"`；纯装饰图片 `alt=""`。
- `@media (prefers-reduced-motion: reduce)` 关闭全部过渡与动画。
- 触屏设备不依赖 hover 承载唯一信息。
