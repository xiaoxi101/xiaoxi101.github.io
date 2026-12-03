---
title: LightFolio 零依赖个人主页生成器
slug: lightfolio-engine
category: open-source
badge: STATIC SITE
order: 5
summary: 清爽编辑风的「作品集 + 博客」二合一静态建站模板，纯 Markdown 驱动、秒级构建。
tags: Static Site, Markdown, Design
metrics: 0 第三方依赖|秒级构建|双语切换
repo: https://github.com/your-github-id
date: 2026-12
---

## 项目定位

正是驱动当前网站的底层静态引擎。摒弃臃肿的前端依赖链，仅用原生 Python 标准库即可把 `content/` 目录下的 Markdown 文档编译为极致轻快、SEO 友好的静态页面。

## 维护有多简单

- 修改个人名片、GitHub 地址与公众号信息：只需编辑根目录 `site.config.json`。
- 发布新文章或新作品：在 `content/posts/` 或 `content/works/` 新建 `.md` 文件即可。
- 免费部署：生成的 `dist/` 纯静态目录可直接托管至 Vercel、Cloudflare Pages 或 GitHub Pages。
