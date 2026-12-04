# Personal Website Workspace Rules (https://xiaoxi101.github.io/)

这是 `xiaoxi101` 的「作品集 + 博客」二合一静态网站仓库（Claude 温润纸感与陶土橙编辑风），线上公网地址为 `https://xiaoxi101.github.io/`，托管于 `git@github.com:xiaoxi101/xiaoxi101.github.io.git` 并通过 GitHub Actions 自动部署。

## 核心目录与配置说明

1. **全局名片、GitHub 与公众号配置**：`site.config.json`
   - 修改网站标题、Slogan、中英文简介：`brand.*`
   - 修改公众号名称与微信号：`social.wechatAccountName`、`social.wechatAccountId`、`social.wechatDescZh`
   - 替换真实公众号二维码：将二维码图片复制到 `assets/`（如 `assets/wechat-qr.png`），并将 `social.wechatQrImage` 设为 `"assets/wechat-qr.png"`。

2. **上架或修改作品（Portfolio）**：`content/works/<slug>.md`
   Frontmatter 字段格式：
   ```markdown
   ---
   title: 作品标题
   slug: url-slug
   category: ai-agents | open-source | research-design
   badge: PROJECT BADGE
   order: 1
   summary: 一句话核心简介
   tags: 标签1, 标签2, 标签3
   metrics: 亮点1|亮点2|亮点3
   repo: https://github.com/xiaoxi101/...
   date: 2026-12
   ---
   ```

3. **发布或修改博客文章（Blog）**：`content/posts/<slug>.md`
   Frontmatter 字段格式：
   ```markdown
   ---
   title: 文章标题
   slug: post-slug
   date: 2026-12-04
   readTime: 5 分钟阅读
   tags: AI, 思考
   featured: false
   excerpt: 文章列表摘要（1-2 句话）
   ---
   ```
   （如需将某篇文章设为首页置顶精选长文，将其 `featured` 设为 `true`，其余设为 `false`。）

## “帮我发布” 标准自动上线流程

每当用户发来新文章、新作品、公众号信息或外观调整需求，并表示 **“帮我发布” / “上线” / “更新网站”** 时，请按以下步骤自动完成：

1. 根据用户提供的内容更新对应 `.md` 文件或 `site.config.json`（如有配图则放入 `assets/`）。
2. 在项目根目录执行一键构建与推送脚本：
   ```bash
   ./publish.sh "feat: <简明更新说明>"
   ```
   （该脚本会自动运行 `python3 build.py` 生成静态文件到 `dist/`，并利用本地已配置的仓库专属 SSH 部署密钥 `.local/deploy_key` 推送到 GitHub `main` 分支。）
3. 告知用户推送已完成，GitHub Actions 会在约 20–30 秒内自动更新 `https://xiaoxi101.github.io/`。
