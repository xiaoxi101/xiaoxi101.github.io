# 个人作品集 + 博客二合一网站（清爽编辑风）

零第三方依赖、纯 Markdown 驱动的个人品牌主页，集成了 **精选作品集（Portfolio）**、**深度博客专栏（Blog）**、**GitHub 主页入口** 与 **微信公众号弹窗卡片**。

## 1. 如何修改你的个人信息、GitHub 与公众号？

直接编辑根目录的 [`site.config.json`](./site.config.json)：

- `brand.wordmark` / `brand.displayTitle`：导航栏 Logo 与首屏大标题
- `brand.bioZh` / `brand.bioEn`：中英文自我介绍
- `social.githubUrl` / `social.githubHandle`：你的 GitHub 主页链接与用户名
- `social.wechatAccountName` / `social.wechatAccountId`：你的公众号名称与微信号
- `social.wechatQrImage`：将公众号二维码图片放到 `assets/wechat-qr.png`，然后填入 `"assets/wechat-qr.png"` 即可自动显示真实二维码

## 2. 如何新增作品或写博客？

- **新增作品**：在 `content/works/` 下新建 `.md` 文件
- **发布博客**：在 `content/posts/` 下新建 `.md` 文件

修改后运行一行命令即可重新生成全站静态文件（耗时不到 0.2 秒）：

```bash
python3 build.py
```

## 3. 本地预览

```bash
python3 build.py && python3 -m http.server 4321 --directory dist
```

浏览器访问 `http://localhost:4321` 即可查看。

## 4. 免费上线部署（Vercel / Cloudflare Pages）

1. 将本项目推送到你的 GitHub 仓库。
2. 登录 **Vercel** 或 **Cloudflare Pages**，导入该 GitHub 仓库：
   - **Build Command**：`python3 build.py`
   - **Output Directory**：`dist`
3. 点击 Deploy，1 分钟内即可获得全球加速的 HTTPS 网址，后续每次 `git push` 自动更新。
