---
title: Inbox Tidy 智能知识库归档器
slug: inbox-tidy
category: open-source
badge: CLI & AUTOMATION
order: 2
summary: 自动扫描桌面与下载目录，按语义重命名并归档至本地 Obsidian 知识库与冷存储。
tags: Obsidian, macOS, CLI
metrics: 零误删策略|语义重命名|双盘联动
repo: https://github.com/your-github-id
date: 2026-10
---

## 解决什么问题

日常高频下载的研报 PDF、会议纪要与截图很容易塞满 `Downloads` 和 `Desktop`。`Inbox Tidy` 通过一套确定性规则结合轻量分类策略，让文件自动流向正确的长期目录。

## 设计亮点

- **安全第一**：所有移动操作前自动生成变更预览清单，支持一键回滚。
- **统一命名规范**：自动规整为 `YYYYMMDD_主题_来源.ext`，告别乱码文件名。
- **热冷分层**：高频笔记进入本地知识库，超大原始素材自动归档至外部存储卷。

## 使用示例

```bash
# 预览待整理文件清单（Dry Run 模式）
python3 tidy.py --scan ~/Downloads --dry-run
```
