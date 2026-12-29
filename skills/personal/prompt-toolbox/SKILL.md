---
name: prompt-toolbox
description: "Use when 要职业规划/学习/策划/翻译/大问题. 现成中文提示词模板。"
version: 1.0.0
author: 智妍（整理自 Topbook 高毅《一张图，理解元工具》附带的 yiiiii 提示词）
license: MIT
metadata:
  hermes:
    tags: [prompt, template, career, learning, translation]
    related_skills: [engineering-framework, ziyan-governance]
---

# 提示词工具箱（Topbook / yiiiii）

## When to Use
- 用户要职业规划 / 学习某个概念 / 把聊天整理成策划案 / 做稿纸模板 / 翻译 / 梳理大问题时，取用对应模板。
- 用户说「按 XX 模板」「用学习导师」「用策划师」等。

6 个现成的中文角色提示词。用户要职业规划、学习某个概念、把聊天整理成策划案、做稿纸模板、翻译或梳理大问题时，直接取用对应模板。

## 怎么用
- 把对应 references 文件的内容整段贴给 AI（或直接在本会话里说「按 XX 模板」）。
- 模板里的选择题如果不符合实际情况，直接告诉 AI 它会调整。
- 提示词缩写约定：`//dwt` 大问题、`//chs` 策划师、`//fy` 翻译（双斜杠 = 触发符号）；常用 prompt 不宜设太多，大部分时候直接说就好。

## 模板索引
- `references/career-planner.md` — 职业规划师：三阶段访谈（共情→15 道情境选择题→5 个开放题），8-12 轮出可执行方案
- `references/big-question-advisor.md` — 大问题参谋：5W1H 温和追问，帮我讲清问题
- `references/planner.md` — 策划师：把模糊思路整理成八段策划案
- `references/learning-mentor.md` — 学习导师：KWHL + 理解递进，引导真懂一个概念
- `references/grid-paper-designer.md` — 稿纸设计师：A4 可打印模板（KWHL 图表 / 三日时间管理 / 康奈尔笔记）
- `references/translator.md` — 翻译助手：中英互译 + 模拟口语风格

## 出处
- raw: `/data/Hermes-Agent-KnowledgeBase/wiki/raw/articles/topbook-ai-prompts-2026.md`
- 概念页: wiki `concepts/meta-tool.md`
