---
name: editorial-web-design
description: Reusable design and implementation methodology for content-curation, editorial, knowledge-library and best-practice websites. This skill should be used when planning, designing, refactoring or reviewing a site whose core job is moving a reader from a question to a trustworthy, traceable practice. Covers information architecture, page structure, visual tokens, component specs, interaction patterns, content standards, responsive behavior, maintainability, decision principles, parameterization and a reuse checklist. Abstracted from the GuanFu site and expressed as transferable method; apply to other projects by substituting the parameters in references/07.
agent_created: true
---

# 内容策展型网站设计经验

## 用途

把「内容策展 / 知识库 / 最佳实践库」类网站的设计经验从具体业务中抽离出来，形成可直接套用的方法论。目标不是复刻某个站点，而是让另一个项目在**信息架构、视觉规范、组件行为、交互、响应式、可维护性**上少走同样的弯路。

适用场景信号：内容来自外部或 AI 辅助生产、读者需要判断「能不能信 / 能不能照做」、按主题或问题组织、有免费与受限内容边界、需要 SEO 与多端阅读。

## 何时使用

- 新建内容型网站 / 知识库 / 最佳实践库。
- 重构已有站点：列表信息密度低、卡片错位、移动端塌陷、付费边界混乱。
- 评审设计方案：判断哪些元素缺数据支撑、哪些状态没有回退路径。
- 制定组件规范：需要一套可迁移的 token、卡片、路线图、列表行、空态约定。

## 快速决策路径

开工前先回答四个问题，答案决定裁剪档位（详见 `references/07-parameterization-and-tailoring.md`）：

1. 内容按**时间**还是按**问题**组织？→ 后者走「主题域 → 阶段 → 问题 → 条目」四层模型。
2. 是否需要**付费 / 权限边界**？→ 是则设置单一判定真源和「免费额度之外」区块。
3. 内容是否**来自外部**？→ 是则必须保留原文链接、入选理由、版权声明、媒体嵌入与图片回退链。
4. 是否有**AI 生成摘要**？→ 是则必须有「由 AI 编辑撰写，请以原文为准」声明与可核对锚点。

## 五步工作法

1. **先定数据边界，再定页面**。盘点真实字段；没有聚合数据就不要画统计卡、徽标、排行榜。缺数据的设计元素一律不渲染，留白优于造假。
2. **按四层模型搭信息架构**。主题域 → 旅程阶段（主线 + 横切）→ 具体问题 → 内容条目；横切阶段不占主线栅格列数。
3. **用语义 token 建视觉体系**。先定义背景/表面/文字/边框/强调/危险六级语义色，再映射深浅两套值；强调色只用于链接、选中、徽标，禁止大面积铺色。
4. **组件按「真实内容 + 可回退」设计**。任何外部资源（图标、封面、嵌入播放器）都要有同尺寸、同布局位置的回退路径；加载失败不能改变版式。
5. **以证据收口**。编译、接口冒烟、截图坐标、HTTP 状态、日志任取其一作为验证；没有验证不算完成。

## 知识文档索引

按任务阶段选择性读取，不必一次全读：

| 阶段 | 读取文件 |
|---|---|
| 立项 / 目标 / 边界 | `references/01-background-and-goals.md` |
| 信息架构 / 页面结构 / URL | `references/02-information-architecture.md` |
| 视觉 token / 组件规范 / 可访问性 | `references/03-visual-and-components.md` |
| 交互模式 / 内容表达 / 信任 | `references/04-interaction-and-content.md` |
| 响应式 / 易维护设计 | `references/05-responsive-and-maintainability.md` |
| 复用决策原则 | `references/06-decision-principles.md` |
| 参数化配置 / 裁剪建议 | `references/07-parameterization-and-tailoring.md` |
| 交付前自检 | `references/08-reuse-checklist.md` |

## 使用方式

- 规划阶段：读 01、02、07，先产出「数据字段清单 + 页面清单 + 裁剪档位」。
- 设计阶段：读 03、04，产出 token 表与组件状态表（含加载态、失败态、空态）。
- 实现阶段：读 03、04、05，按组件规范落地，优先复用同一套回退与定位写法。
- 评审阶段：读 05、06、08，逐项核对单一真源、数据边界、回退链与回归清单。
- 交付阶段：执行 08 的检查清单，补齐验证证据后再收口。

## 硬约束

- **不造假数据**：无聚合就不显示统计、徽标、推荐位。
- **单一真源**：权限判定、错误码、ID↔URL 映射、设计 token 各只允许一处定义。
- **同尺寸回退**：图片/图标/媒体失败时保持占位尺寸，不塌版式、不出现破图。
- **复刻只学结构**：借鉴布局与交互范式，不复制文案、品牌、Logo、内容。
- **外部内容不转载全文**：只保留标题、摘要、来源链接、媒体嵌入与版权声明。
- **最小改动**：优先 CSS/数据层修复，避免连带改动无关组件。
- **先验证后交付**：编译、接口、截图、日志至少留一项可复核证据。
