---
title: Storyline Deck 金字塔故事线引擎
slug: storyline-deck
category: ai-agents
badge: WORKFLOW
order: 3
summary: 将零散访谈纪要、数据表与网页摘录重构为 SCQA 主线与逐页演示文稿大纲。
tags: SCQA, Storytelling, Consulting
metrics: 信息零丢失|覆盖率审计|逐页讲稿
repo: https://github.com/your-github-id
date: 2026-09
---

## 为什么做这个工具

写汇报方案最耗时的一步不是画 PPT，而是把十几份杂乱材料提炼成一条有说服力的主线。本项目引入**信息卡片提取 + 价值分级 + 覆盖率审计**机制，确保关键事实不被大模型静默丢弃。

## 工作流步骤

1. **原子化拆卡**：从原始文档中抽取独立事实、核心观点与数据指标。
2. **SCQA 搭骨架**：构建背景、冲突、关键问题与顶层回答。
3. **逐页分镜输出**：生成包含行动标题（Action Title）、版式建议与讲者备注的完整大纲。
