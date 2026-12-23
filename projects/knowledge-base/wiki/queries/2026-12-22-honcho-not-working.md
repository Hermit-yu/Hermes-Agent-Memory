---
title: honcho 记忆系统为什么没发挥作用（停用决策记录）
created: 2026-12-22
updated: 2026-12-22
type: query
tags: [memory-provider, pitfall, decision]
sources: ["实测：honcho pg 数据量 + deriver 日志 + api 访问日志", "state.db messages 对比"]
confidence: high
---

# honcho 记忆系统为什么没发挥作用

## 结论

**honcho 是负资产：只同步了 3.4% 的历史消息，deriver 提炼 580 次全部失败（成功 0 次），API 除健康检查外零调用。** 停用它不损失任何现有能力。

## 问题

哥哥问："honcho 到底有没有实际发挥作用？如果没有，我就换别的东西代替它。"

## 证据

**① 同步率 3.4%**

```
Hermes state.db messages    38,185
honcho messages              1,297
覆盖率                          3.4%
```

**② 提炼器 580 次全失败**

```
Deriver generated zero observations                   580 次
Structured output via json_schema rejected by model   176 次
成功产出 observation                                    0 次
```

日志原文：

```
WARNING - Structured output via json_schema rejected by model deepseek-v4-flash
WARNING - Deriver generated zero observations for messages 1299:1300
WARNING - token-breakdown invariant violated: response.input_tokens (0) < messages
```

**③ 零业务调用**

honcho api 近 500 行日志：

```
192  GET /health        ← 全是探活
  0  search / chat / conclusion 调用
```

## 根因链

```
2026-11-06  embedding endpoint 坏掉
    ↓
哥哥选 option 2：用 honcho 内置 mock_provider 临时顶替
    ↓
mock_provider 不实现 json_schema 结构化输出
    ↓
deriver 每次提炼都被拒 → 产出 0 条 observation
    ↓
3 周空转，从未产生任何"理解"产物
```

根因记录在 honcho 自己的 documents 表里（2026-11-06 那条：`opting to use Honcho's built-in mock_provider as a temporary solution to the broken embedding endpoint`）。

## 挖到的唯一有价值内容

honcho 的 12 个 documents 里只有 1 份有独特价值：`Overall System Understanding (GuanFu Site)`（2026-12-03 接管侦察记录），
其中记录了观复的**三道硬门**（来源门/引文门/长度门）和 editorial 流水线结构——已同步进 [[guanfu]]。

其余 11 份：
- 3 份是规则复述（结果汇报铁律等，USER.md 已有）
- 8 份是 2026-11-06 的运维过程记录（进程退出码、跟踪进度），无长期价值

1297 条 messages 全部是 state.db 的子集，无独有信息。

## 处置决策

**停用，不修复。** 理由：

1. 修好也只有"自动提炼用户画像"这一个增量价值，而 `USER.md` 是手写的，比它准
2. 同步率 3.4% 是结构性问题，不是配置问题
3. 占 5 个容器常驻，是纯资源负担
4. **留着比没有更危险**——以后可能误以为它存了东西去查，查到的是残缺历史

**替代方案（全部已存在）**：

| 需求 | 方案 | 状态 |
|---|---|---|
| 历史对话检索 | `state.db` 38,185 条 + FTS5（`session_search`） | 已在用 |
| 结构化知识沉淀 | wiki 20 页 + `queries/` | 已建 |
| 用户画像 | `USER.md`（手写、可控） | 已在用 |

## 通用教训

**"部署了"不等于"在跑通"。** honcho 容器 3 周 healthy、deriver 一直 Up、API 返回 200——从任何监控看都是"正常"。但实际产出是 0。
验证外部记忆系统是否有效，要看三件事：**同步覆盖率、提炼成功率、实际调用次数**，不能只看容器状态。

## 关联

- [[guanfu]] — 三道硬门来源
- [[hermes-runtime]] — 记忆 provider 配置
- [[wiki-maintenance-loop]] — 本 wiki 的维护闭环
