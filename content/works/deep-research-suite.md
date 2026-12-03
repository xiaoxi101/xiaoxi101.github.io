---
title: Deep Research Agent 工作流套件
slug: deep-research-suite
category: ai-agents
badge: AGENT SKILL
order: 1
summary: 把复杂的商业尽调、行业研究与交叉验证封装成可追溯的 AI 研究流水线。
tags: Agent, Deep Research, Python
metrics: 4 阶段验证|可追溯引用|HTML+PDF 双交付
repo: https://github.com/your-github-id
date: 2026-11
---

## 项目背景

在面对陌生行业调研或公司尽调时，单次大模型对话往往容易出现「幻觉引用」或「结论先行」。本项目将系统化研究拆解为**问题树拆解、多源证据采集、反证核查与结构化报告生成**四个标准阶段。

> 核心理念：让 AI 先交出可核查的证据底稿，再生成面向决策者的阅读级报告。

## 核心特性

- **证据链可追溯**：每一条核心数据均保留原始出处链接与摘录快照。
- **三角交叉验证**：对关键市场规模与财务口径自动比对至少两个独立信源。
- **一键排版交付**：同时输出交互式网页版与适合打印归档的 PDF 版本。

## 快速上手

将技能目录放入本地工作区后，即可通过命令行初始化一个标准研究包：

```bash
python3 scripts/init_research.py --topic "全球 AI 编码助手市场格局" --output ./reports
```

## 架构一览

| 模块 | 职责 | 产物 |
| :--- | :--- | :--- |
| Planner | 拆解核心假设与关键问题树 | `research_plan.md` |
| Collector | 多源网页检索与原始资料归档 | `sources/*.json` |
| Synthesizer | 冲突消解、图表生成与终稿撰写 | `report.html` |
