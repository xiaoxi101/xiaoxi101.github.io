#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency static site builder for Portfolio + Blog 2-in-1."""

import hashlib
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def parse_frontmatter(raw: str):
    meta = {}
    body = raw
    if raw.startswith("---\n"):
        parts = raw.split("\n---\n", 1)
        if len(parts) == 2:
            for line in parts[0][4:].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[1]
    return meta, body.strip()


def slugify(text: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff\- ]+", "", text.strip().lower())
    return re.sub(r"\s+", "-", s) or "section"


def inline_md(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    return text


def render_markdown(md: str):
    lines = md.splitlines()
    out, toc = [], []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append(f"<pre><code>{chr(10).join(code_lines)}</code></pre>")
            continue
        m_h = re.match(r"^(#{2,3})\s+(.+)$", line)
        if m_h:
            lvl = len(m_h.group(1))
            title = m_h.group(2).strip()
            hid = slugify(title)
            toc.append((lvl, title, hid))
            out.append(f'<h{lvl} id="{hid}">{inline_md(title)}</h{lvl}>')
            i += 1
            continue
        if line.startswith(">"):
            q = []
            while i < len(lines) and lines[i].startswith(">"):
                q.append(inline_md(lines[i].lstrip("> ").strip()))
                i += 1
            out.append(f"<blockquote><p>{'<br>'.join(q)}</p></blockquote>")
            continue
        if "|" in line and i + 1 < len(lines) and re.match(r"^\|?[\s:\-\|]+\|?$", lines[i + 1]):
            headers = [inline_md(c.strip()) for c in line.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append([inline_md(c.strip()) for c in lines[i].strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{h}</th>" for h in headers)
            tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>")
            continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                cleaned = re.sub(r"^[-*]\s+", "", lines[i])
                items.append(f"<li>{inline_md(cleaned)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                cleaned = re.sub(r"^\d+\.\s+", "", lines[i])
                items.append(f"<li>{inline_md(cleaned)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue
        p = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3}\s|```|>|[-*]\s|\d+\.\s|\|)", lines[i]):
            p.append(inline_md(lines[i].strip()))
            i += 1
        out.append(f"<p>{' '.join(p)}</p>")
    return "\n".join(out), toc


GITHUB_SVG = '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.09 3.29 9.4 7.86 10.93.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.39-3.88-1.39-.52-1.33-1.28-1.68-1.28-1.68-1.05-.71.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.07 11.07 0 0 1 5.78 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.24 2.76.12 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.7 5.39-5.27 5.68.42.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>'
WECHAT_SVG = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M8 12h.01"/><path d="M12 12h.01"/><path d="M16 12h.01"/></svg>'


def qr_placeholder_svg(name: str) -> str:
    safe = html.escape(name)
    return f'''<svg viewBox="0 0 160 160" xmlns="http://www.w3.org/2000/svg">
      <rect width="160" height="160" rx="14" fill="#faf9f5"/>
      <rect x="16" y="16" width="38" height="38" rx="6" fill="none" stroke="#141413" stroke-width="5"/>
      <rect x="27" y="27" width="16" height="16" rx="3" fill="#c96442"/>
      <rect x="106" y="16" width="38" height="38" rx="6" fill="none" stroke="#141413" stroke-width="5"/>
      <rect x="117" y="27" width="16" height="16" rx="3" fill="#c96442"/>
      <rect x="16" y="106" width="38" height="38" rx="6" fill="none" stroke="#141413" stroke-width="5"/>
      <rect x="27" y="117" width="16" height="16" rx="3" fill="#c96442"/>
      <g fill="#141413" opacity="0.85">
        <rect x="66" y="22" width="10" height="10" rx="2"/><rect x="82" y="22" width="10" height="10" rx="2"/>
        <rect x="66" y="38" width="26" height="10" rx="2"/><rect x="22" y="66" width="26" height="10" rx="2"/>
        <rect x="64" y="64" width="32" height="32" rx="8" fill="#f7ebe5" stroke="#c96442" stroke-width="2"/>
        <circle cx="80" cy="80" r="6" fill="#c96442"/>
        <rect x="108" y="68" width="28" height="10" rx="2"/><rect x="108" y="86" width="12" height="12" rx="2"/>
        <rect x="68" y="108" width="12" height="28" rx="2"/><rect x="88" y="112" width="22" height="10" rx="2"/>
        <rect x="118" y="112" width="22" height="24" rx="4" fill="#c96442"/>
      </g>
      <title>{safe}</title>
    </svg>'''


def page_shell(cfg, title, body_html, prefix="", active="", progress=False, works=None, asset_ver="1"):
    b = cfg["brand"]
    s = cfg["social"]
    works = works or []
    qr_media = (
        f'<img src="{prefix}{s["wechatQrImage"]}" alt="公众号二维码">'
        if s.get("wechatQrImage")
        else qr_placeholder_svg(s["wechatAccountName"])
    )
    all_works_rows = "".join(
        f'''<a href="{prefix}work/{w["slug"]}.html" style="display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--line-subtle);">
          <div>
            <div style="font-weight:700;color:var(--ink-primary);">{html.escape(w["title"])}</div>
            <div style="font-size:0.86rem;color:var(--ink-muted);">{html.escape(w["summary"])}</div>
          </div>
          <span class="work-arrow" style="flex-shrink:0;margin-left:16px;">查看 →</span>
        </a>'''
        for w in works
    )

    qr_hint = "" if s.get("wechatQrImage") else "（放入真实二维码图片后自动替换）"
    if s.get("wechatAccountId"):
        wechat_id_line = (
            f'<p style="font-size:0.8rem;color:var(--ink-muted);margin-bottom:16px;">'
            f'微信号 / ID：<code>{html.escape(s["wechatAccountId"])}</code>{qr_hint}</p>'
        )
        copy_id_btn = (
            f'<button type="button" class="btn-pill btn-secondary" '
            f'data-copy-text="{html.escape(s["wechatAccountId"])}" '
            f'data-zh="复制微信号 ID" data-en="Copy WeChat ID">复制微信号 ID</button>'
        )
    else:
        wechat_id_line = (
            f'<p style="font-size:0.8rem;color:var(--ink-muted);margin-bottom:16px;">'
            f'微信搜一搜：<code>{html.escape(s["wechatAccountName"])}</code>{qr_hint}</p>'
        )
        copy_id_btn = ""

    prog_html = '<div id="readingProgress" class="reading-progress"></div>' if progress else ""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Noto+Serif+SC:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}assets/styles.css?v={asset_ver}">
</head>
<body>
  {prog_html}
  <header class="site-header">
    <div class="container nav-inner">
      <a href="{prefix}index.html" class="brand-mark">
        <span class="brand-dot"></span>
        <span>{html.escape(b["wordmark"])}</span>
      </a>
      <nav class="nav-links">
        <a href="{prefix}index.html#works" class="nav-link {'active' if active=='works' else ''}" data-zh="作品集" data-en="Works">作品集</a>
        <a href="{prefix}blog.html" class="nav-link {'active' if active=='blog' else ''}" data-zh="博客专栏" data-en="Blog">博客专栏</a>
        <a href="{prefix}index.html#connect" class="nav-link" data-zh="关于与联系" data-en="Connect">关于与联系</a>
        <a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener" class="nav-link">{GITHUB_SVG}<span>GitHub</span></a>
      </nav>
      <div class="nav-actions">
        <button id="langToggleBtn" type="button" class="keycap-btn" title="切换中英文 / Switch Language">
          <span class="keycap-led"></span>
          <span id="langKeyLabel">中 / EN</span>
        </button>
        <button type="button" class="btn-pill btn-primary" data-open-modal="wechatModal">
          {WECHAT_SVG}
          <span data-zh="公众号" data-en="WeChat">公众号</span>
        </button>
      </div>
    </div>
  </header>

  <main>{body_html}</main>

  <footer class="site-footer">
    <canvas id="footerCanvas"></canvas>
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="brand-mark" style="margin-bottom:10px;">
            <span class="brand-dot"></span><span>{html.escape(b["wordmark"])}</span>
          </div>
          <p style="font-family:var(--font-serif-italic);font-style:italic;font-size:1.15rem;color:var(--accent-sky);margin-bottom:8px;">{html.escape(b["motto"])}</p>
          <p style="font-size:0.88rem;color:var(--ink-muted);max-width:360px;" data-zh="{html.escape(b['bioZh'])}" data-en="{html.escape(b['bioEn'])}">{html.escape(b["bioZh"])}</p>
        </div>
        <div>
          <div class="footer-col-title" data-zh="站点导航" data-en="Navigation">站点导航</div>
          <ul class="footer-links">
            <li><a href="{prefix}index.html#works" data-zh="精选作品集" data-en="Selected Works">精选作品集</a></li>
            <li><a href="{prefix}blog.html" data-zh="全部博客文章" data-en="All Blog Essays">全部博客文章</a></li>
            <li><a href="#" data-open-modal="allWorksModal" data-zh="作品总目录" data-en="Works Directory">作品总目录</a></li>
          </ul>
        </div>
        <div>
          <div class="footer-col-title" data-zh="关注与交流" data-en="Channels">关注与交流</div>
          <ul class="footer-links">
            <li><a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener">GitHub · {html.escape(s["githubHandle"])}</a></li>
            <li><a href="#" data-open-modal="wechatModal">公众号 · {html.escape(s["wechatAccountName"])}</a></li>
            <li><a href="mailto:{html.escape(s['email'])}">{html.escape(s["email"])}</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© {html.escape(b["copyrightYear"])} {html.escape(b["displayTitle"])} All rights reserved.</span>
        <span data-zh="{html.escape(b['locationZh'])}" data-en="{html.escape(b['locationEn'])}">{html.escape(b["locationZh"])}</span>
      </div>
    </div>
  </footer>

  <!-- WeChat Official Account Modal -->
  <div id="wechatModal" class="modal-backdrop" role="dialog" aria-modal="true">
    <div class="modal-dialog" style="text-align:center;">
      <button type="button" class="modal-close" data-close-modal aria-label="Close">×</button>
      <span class="section-kicker">WECHAT OFFICIAL ACCOUNT</span>
      <h3 style="font-size:1.45rem;margin-bottom:8px;">{html.escape(s["wechatAccountName"])}</h3>
      <p style="font-size:0.92rem;color:var(--ink-secondary);" data-zh="{html.escape(s['wechatDescZh'])}" data-en="{html.escape(s['wechatDescEn'])}">{html.escape(s["wechatDescZh"])}</p>
      <div class="qr-frame">{qr_media}</div>
      {wechat_id_line}
      <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
        <button type="button" class="btn-pill btn-primary" data-copy-text="{html.escape(s['wechatAccountName'])}" data-zh="复制公众号名称" data-en="Copy Account Name">复制公众号名称</button>
        {copy_id_btn}
      </div>
    </div>
  </div>

  <!-- All Works Directory Modal -->
  <div id="allWorksModal" class="modal-backdrop" role="dialog" aria-modal="true">
    <div class="modal-dialog wide">
      <button type="button" class="modal-close" data-close-modal aria-label="Close">×</button>
      <span class="section-kicker">ALL WORKS · 全部作品目录</span>
      <h3 style="font-size:1.5rem;margin-bottom:16px;">共 {len(works)} 件代表作品</h3>
      <div>{all_works_rows}</div>
    </div>
  </div>

  <script src="{prefix}assets/main.js?v={asset_ver}"></script>
</body>
</html>"""


def build():
    cfg = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    b, s = cfg["brand"], cfg["social"]

    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "work").mkdir(parents=True)
    (DIST / "blog").mkdir(parents=True)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    asset_ver = hashlib.md5(
        (ROOT / "assets" / "styles.css").read_bytes() + (ROOT / "assets" / "main.js").read_bytes()
    ).hexdigest()[:8]

    # Load Works
    works = []
    for p in sorted((ROOT / "content" / "works").glob("*.md")):
        meta, md = parse_frontmatter(p.read_text(encoding="utf-8"))
        html_body, toc = render_markdown(md)
        meta.update({"html": html_body, "toc": toc, "order_num": int(meta.get("order", 99))})
        works.append(meta)
    works.sort(key=lambda x: x["order_num"])

    # Load Posts
    posts = []
    for p in sorted((ROOT / "content" / "posts").glob("*.md")):
        meta, md = parse_frontmatter(p.read_text(encoding="utf-8"))
        html_body, toc = render_markdown(md)
        meta.update({"html": html_body, "toc": toc})
        posts.append(meta)
    posts.sort(key=lambda x: x.get("date", ""), reverse=True)

    # 1. Build Home Page
    cat_tabs = '<button class="filter-tab active" data-filter="all" data-zh="全部作品" data-en="All Works">全部作品</button>' + "".join(
        f'<button class="filter-tab" data-filter="{c["id"]}" data-zh="{html.escape(c["nameZh"])}" data-en="{html.escape(c["nameEn"])}">{html.escape(c["nameZh"])}</button>'
        for c in cfg["categories"]
    )

    work_cards = "".join(
        f'''<a href="work/{w["slug"]}.html" class="work-card" data-work-card data-category="{html.escape(w.get("category",""))}">
          <div>
            <div class="work-card-top">
              <span class="work-num">{idx:02d}</span>
              <span class="work-badge">{html.escape(w.get("badge","PROJECT"))}</span>
            </div>
            <h3 class="work-title">{html.escape(w["title"])}</h3>
            <p class="work-summary">{html.escape(w["summary"])}</p>
          </div>
          <div class="work-meta-footer">
            <div class="work-tags">{"".join(f'<span class="tag-pill">{html.escape(t.strip())}</span>' for t in w.get("tags","").split(",") if t.strip())}</div>
            <span class="work-arrow" data-zh="详情 →" data-en="View →">详情 →</span>
          </div>
        </a>'''
        for idx, w in enumerate(works, 1)
    )
    work_cards += f'''<button type="button" class="work-card all-works-card" data-open-modal="allWorksModal">
      <div>
        <div class="work-card-top">
          <span class="work-num">ALL · {len(works)}</span>
          <span class="work-badge">DIRECTORY</span>
        </div>
        <h3 class="work-title" data-zh="浏览全部作品目录" data-en="Browse Full Works Archive">浏览全部作品目录</h3>
        <p class="work-summary" data-zh="在一个清爽弹窗中快速检索所有开源项目、Agent 技能与研究交付物。" data-en="Quickly browse every open-source tool, agent workflow, and report in one modal.">在一个清爽弹窗中快速检索所有开源项目、Agent 技能与研究交付物。</p>
      </div>
      <div class="work-meta-footer">
        <span class="tag-pill">{len(cfg["categories"])} 大核心方向</span>
        <span class="work-arrow" data-zh="展开目录 →" data-en="Open →">展开目录 →</span>
      </div>
    </button>'''

    featured = next((p for p in posts if p.get("featured") == "true"), posts[0])
    rest_posts = [p for p in posts if p["slug"] != featured["slug"]]

    featured_html = f'''<a href="blog/{featured["slug"]}.html" class="blog-featured">
      <div>
        <div class="post-meta-row">
          <span class="featured-badge" data-zh="精选长文" data-en="FEATURED">精选长文</span>
          <span>{html.escape(featured.get("date",""))}</span>
          <span>·</span>
          <span>{html.escape(featured.get("readTime",""))}</span>
        </div>
        <h3 style="font-family:var(--font-display);font-size:1.58rem;font-weight:600;color:var(--ink-primary);margin-bottom:12px;line-height:1.35;">{html.escape(featured["title"])}</h3>
        <p style="color:var(--ink-secondary);margin-bottom:20px;">{html.escape(featured.get("excerpt",""))}</p>
        <span class="work-arrow" data-zh="阅读全文 →" data-en="Read Essay →">阅读全文 →</span>
      </div>
      <div class="blog-featured-visual">
        <span style="font-family:var(--font-mono);font-size:0.75rem;color:var(--accent-sky);letter-spacing:0.12em;">ESSAY HIGHLIGHT</span>
        <div style="font-family:var(--font-serif-italic);font-style:italic;font-size:1.45rem;color:var(--ink-primary);line-height:1.35;">“From scattered prompts to verifiable workflows.”</div>
        <div class="work-tags">{"".join(f'<span class="tag-pill" style="background:#fff;">{html.escape(t.strip())}</span>' for t in featured.get("tags","").split(",") if t.strip())}</div>
      </div>
    </a>'''

    post_cards = "".join(
        f'''<a href="blog/{p["slug"]}.html" class="post-card">
          <div>
            <div class="post-meta-row">
              <span>{html.escape(p.get("date",""))}</span>
              <span>·</span>
              <span>{html.escape(p.get("readTime",""))}</span>
            </div>
            <h3 class="post-title">{html.escape(p["title"])}</h3>
            <p class="post-excerpt">{html.escape(p.get("excerpt",""))}</p>
          </div>
          <div class="work-meta-footer">
            <div class="work-tags">{"".join(f'<span class="tag-pill">{html.escape(t.strip())}</span>' for t in p.get("tags","").split(",") if t.strip())}</div>
            <span class="work-arrow" data-zh="阅读 →" data-en="Read →">阅读 →</span>
          </div>
        </a>'''
        for p in rest_posts
    )

    home_body = f"""
    <section class="hero">
      <canvas id="heroCanvas"></canvas>
      <div class="container hero-inner">
        <div class="hero-seal-wrap">
          <svg class="hero-seal-svg" viewBox="0 0 120 120">
            <defs><path id="circlePath" d="M 60, 60 m -44, 0 a 44,44 0 1,1 88,0 a 44,44 0 1,1 -88,0"/></defs>
            <text><textPath href="#circlePath">PORTFOLIO · ESSAYS · OPEN SOURCE · CRAFT ·</textPath></text>
          </svg>
          <div class="hero-seal-core">✳</div>
        </div>
        <div class="eyebrow-badge">
          <span class="eyebrow-diamond">◆</span>
          <span data-zh="{html.escape(b['eyebrowZh'])}" data-en="{html.escape(b['eyebrowEn'])}">{html.escape(b["eyebrowZh"])}</span>
          <span class="eyebrow-diamond">◆</span>
        </div>
        <h1 class="hero-title">{html.escape(b["displayTitle"])}</h1>
        <p class="hero-motto">{html.escape(b["motto"])}</p>
        <p class="hero-bio" data-zh="{html.escape(b['bioZh'])}" data-en="{html.escape(b['bioEn'])}">{html.escape(b["bioZh"])}</p>
        <div class="hero-cta-row">
          <button type="button" class="btn-pill btn-primary" data-open-modal="wechatModal">
            {WECHAT_SVG}
            <span data-zh="关注公众号" data-en="Follow WeChat">关注公众号</span>
          </button>
          <a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener" class="btn-pill btn-secondary">
            {GITHUB_SVG}
            <span data-zh="GitHub 主页" data-en="GitHub Profile">GitHub 主页</span>
          </a>
          <a href="#works" class="btn-pill btn-ghost" data-zh="浏览作品集 ↓" data-en="Explore Works ↓">浏览作品集 ↓</a>
          <a href="#blog" class="btn-pill btn-ghost" data-zh="阅读博客 ↓" data-en="Read Blog ↓">阅读博客 ↓</a>
        </div>
        <div class="hero-stats">
          <div class="stat-chip"><span class="stat-num">{len(works)}</span><span class="stat-label" data-zh="精选作品" data-en="Selected Works">精选作品</span></div>
          <div class="stat-chip"><span class="stat-num">{len(posts)}</span><span class="stat-label" data-zh="深度文章" data-en="Long-form Essays">深度文章</span></div>
          <div class="stat-chip"><span class="stat-num">100%</span><span class="stat-label" data-zh="开源与原创沉淀" data-en="Original Craft">开源与原创沉淀</span></div>
        </div>
      </div>
    </section>

    <section id="works" class="section section-alt">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="section-kicker">SELECTED WORKS · 作品集</span>
            <h2 class="section-title" data-zh="{len(cfg['categories'])} 大方向，{len(works)} 件精选作品" data-en="{len(works)} Curated Works Across {len(cfg['categories'])} Pillars">{len(cfg["categories"])} 大方向，{len(works)} 件精选作品</h2>
            <p class="section-subtitle" data-zh="涵盖 AI 智能体工作流、开源效率工具与研究可视化交付物。" data-en="Spanning AI agent workflows, developer tools, and visual research deliverables.">涵盖 AI 智能体工作流、开源效率工具与研究可视化交付物。</p>
          </div>
        </div>
        <div class="filter-bar" data-filter-group="[data-work-card]">{cat_tabs}</div>
        <div class="works-grid">{work_cards}</div>
      </div>
    </section>

    <section id="blog" class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="section-kicker">WRITING & ESSAYS · 博客专栏</span>
            <h2 class="section-title" data-zh="最新思考与实践笔记" data-en="Latest Essays & Field Notes">最新思考与实践笔记</h2>
            <p class="section-subtitle" data-zh="记录工程实践、AI 方法论与长期主义复盘，与公众号同步更新。" data-en="Long-form writing on engineering craft, AI workflows, and structured thinking.">记录工程实践、AI 方法论与长期主义复盘，与公众号同步更新。</p>
          </div>
          <a href="blog.html" class="btn-pill btn-secondary" data-zh="查看全部文章 →" data-en="All Articles →">查看全部文章 →</a>
        </div>
        {featured_html}
        <div class="blog-grid">{post_cards}</div>
      </div>
    </section>

    <section id="connect" class="section section-alt">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="section-kicker">CONNECT · 订阅与开源</span>
            <h2 class="section-title" data-zh="在这里找到我" data-en="Find Me Online">在这里找到我</h2>
          </div>
        </div>
        <div class="connect-grid">
          <div class="connect-card">
            <div>
              <span class="section-kicker">OPEN SOURCE</span>
              <h3 style="font-size:1.35rem;margin-bottom:8px;">GitHub · {html.escape(s["githubHandle"])}</h3>
              <p style="color:var(--ink-secondary);font-size:0.94rem;margin-bottom:18px;" data-zh="查看我的开源仓库、工具源码与持续更新的实验项目，欢迎 Star 与交流。" data-en="Explore my open-source repositories, workflow scripts, and experiments on GitHub.">查看我的开源仓库、工具源码与持续更新的实验项目，欢迎 Star 与交流。</p>
              <a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener" class="btn-pill btn-secondary">{GITHUB_SVG} <span>访问 GitHub 主页 →</span></a>
            </div>
            <div class="connect-icon github">{GITHUB_SVG}</div>
          </div>
          <div class="connect-card">
            <div>
              <span class="section-kicker">WECHAT NEWSLETTER</span>
              <h3 style="font-size:1.35rem;margin-bottom:8px;">公众号 · {html.escape(s["wechatAccountName"])}</h3>
              <p style="color:var(--ink-secondary);font-size:0.94rem;margin-bottom:18px;">{html.escape(s["wechatDescZh"])}</p>
              <button type="button" class="btn-pill btn-primary" data-open-modal="wechatModal">{WECHAT_SVG} <span>扫码关注 / 复制名称</span></button>
            </div>
            <div class="connect-icon wechat">{WECHAT_SVG}</div>
          </div>
        </div>
      </div>
    </section>
    """
    (DIST / "index.html").write_text(
        page_shell(cfg, f'{b["displayTitle"]} — 作品集与博客', home_body, prefix="", works=works, asset_ver=asset_ver),
        encoding="utf-8",
    )

    # 2. Build Blog Archive (/blog.html)
    all_tags = sorted({t.strip() for p in posts for t in p.get("tags", "").split(",") if t.strip()})
    tag_tabs = '<button class="filter-tab active" data-filter="all">全部</button>' + "".join(
        f'<button class="filter-tab" data-filter="{html.escape(t)}">{html.escape(t)}</button>' for t in all_tags
    )
    archive_cards = "".join(
        f'''<a href="blog/{p["slug"]}.html" class="post-card" data-post-card data-category="{html.escape(p.get("tags",""))}">
          <div>
            <div class="post-meta-row"><span>{html.escape(p.get("date",""))}</span><span>·</span><span>{html.escape(p.get("readTime",""))}</span></div>
            <h3 class="post-title">{html.escape(p["title"])}</h3>
            <p class="post-excerpt">{html.escape(p.get("excerpt",""))}</p>
          </div>
          <div class="work-meta-footer">
            <div class="work-tags">{"".join(f'<span class="tag-pill">{html.escape(t.strip())}</span>' for t in p.get("tags","").split(",") if t.strip())}</div>
            <span class="work-arrow">阅读全文 →</span>
          </div>
        </a>'''
        for p in posts
    )
    blog_archive_body = f"""
    <section class="detail-hero">
      <div class="container">
        <div class="breadcrumb"><a href="index.html">首页</a><span>/</span><span>博客专栏</span></div>
        <h1 class="detail-title">博客与深度长文</h1>
        <p class="detail-lead">所有文章均由本地 Markdown 直接编译生成，按主题沉淀思考与方法论。</p>
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:16px;margin-top:24px;">
          <div class="filter-bar" style="margin-bottom:0;" data-filter-group="[data-post-card]">{tag_tabs}</div>
          <input id="blogSearchInput" type="search" class="search-input" placeholder="搜索文章标题或关键词...">
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container"><div class="blog-grid">{archive_cards}</div></div>
    </section>
    """
    (DIST / "blog.html").write_text(
        page_shell(cfg, f'博客专栏 — {b["displayTitle"]}', blog_archive_body, prefix="", active="blog", works=works, asset_ver=asset_ver),
        encoding="utf-8",
    )

    # 3. Build Individual Work Pages (/work/<slug>.html)
    for w in works:
        metrics_html = "".join(
            f'<div class="metric-box"><div class="metric-val">✦</div><div class="metric-lbl">{html.escape(m.strip())}</div></div>'
            for m in w.get("metrics", "").split("|") if m.strip()
        )
        toc_html = "".join(f'<li><a href="#{hid}">{html.escape(t)}</a></li>' for _, t, hid in w["toc"])
        w_body = f"""
        <section class="detail-hero">
          <div class="container">
            <div class="breadcrumb"><a href="../index.html">首页</a><span>/</span><a href="../index.html#works">作品集</a><span>/</span><span>{html.escape(w["title"])}</span></div>
            <div class="post-meta-row"><span class="work-num">{html.escape(w.get("badge","PROJECT"))}</span><span>{html.escape(w.get("date",""))}</span></div>
            <h1 class="detail-title">{html.escape(w["title"])}</h1>
            <p class="detail-lead">{html.escape(w["summary"])}</p>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
              <a href="{html.escape(w.get('repo', s['githubUrl']))}" target="_blank" rel="noopener" class="btn-pill btn-primary">{GITHUB_SVG} <span>查看源码仓库</span></a>
              <button type="button" class="btn-pill btn-secondary" data-open-modal="wechatModal">{WECHAT_SVG} <span>关注公众号获取更新</span></button>
            </div>
            <div class="metrics-strip">{metrics_html}</div>
          </div>
        </section>
        <div class="container detail-layout">
          <article class="prose">
            {w["html"]}
            <div class="author-cta-box">
              <div>
                <h4 style="color:var(--ink-primary);font-size:1.1rem;margin-bottom:4px;">觉得这个项目有启发？</h4>
                <p style="font-size:0.9rem;color:var(--ink-secondary);margin:0;">欢迎前往 GitHub 点亮 Star，或关注公众号「{html.escape(s["wechatAccountName"])}」交流实战细节。</p>
              </div>
              <div style="display:flex;gap:10px;">
                <a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener" class="btn-pill btn-secondary">{GITHUB_SVG} <span>GitHub</span></a>
                <button type="button" class="btn-pill btn-primary" data-open-modal="wechatModal">{WECHAT_SVG} <span>公众号</span></button>
              </div>
            </div>
          </article>
          <aside class="toc-card">
            <div class="toc-title">ON THIS PAGE · 目录</div>
            <ul class="toc-list">{toc_html}</ul>
          </aside>
        </div>
        """
        (DIST / "work" / f'{w["slug"]}.html').write_text(
            page_shell(cfg, f'{w["title"]} — {b["displayTitle"]}', w_body, prefix="../", active="works", progress=True, works=works, asset_ver=asset_ver),
            encoding="utf-8",
        )

    # 4. Build Individual Blog Pages (/blog/<slug>.html)
    for p in posts:
        toc_html = "".join(f'<li><a href="#{hid}">{html.escape(t)}</a></li>' for _, t, hid in p["toc"])
        p_body = f"""
        <section class="detail-hero">
          <div class="container">
            <div class="breadcrumb"><a href="../index.html">首页</a><span>/</span><a href="../blog.html">博客专栏</a><span>/</span><span>正文</span></div>
            <div class="post-meta-row"><span>{html.escape(p.get("date",""))}</span><span>·</span><span>{html.escape(p.get("readTime",""))}</span></div>
            <h1 class="detail-title">{html.escape(p["title"])}</h1>
            <p class="detail-lead">{html.escape(p.get("excerpt",""))}</p>
            <div class="work-tags">{"".join(f'<span class="tag-pill">{html.escape(t.strip())}</span>' for t in p.get("tags","").split(",") if t.strip())}</div>
          </div>
        </section>
        <div class="container detail-layout">
          <article class="prose">
            {p["html"]}
            <div class="author-cta-box">
              <div>
                <h4 style="color:var(--ink-primary);font-size:1.1rem;margin-bottom:4px;">订阅后续深度更新</h4>
                <p style="font-size:0.9rem;color:var(--ink-secondary);margin:0;">本文首发/同步于公众号「{html.escape(s["wechatAccountName"])}」，开源代码托管于 GitHub。</p>
              </div>
              <div style="display:flex;gap:10px;">
                <button type="button" class="btn-pill btn-primary" data-open-modal="wechatModal">{WECHAT_SVG} <span>关注公众号</span></button>
                <a href="{html.escape(s['githubUrl'])}" target="_blank" rel="noopener" class="btn-pill btn-secondary">{GITHUB_SVG} <span>GitHub</span></a>
              </div>
            </div>
          </article>
          <aside class="toc-card">
            <div class="toc-title">CONTENTS · 文章目录</div>
            <ul class="toc-list">{toc_html}</ul>
          </aside>
        </div>
        """
        (DIST / "blog" / f'{p["slug"]}.html').write_text(
            page_shell(cfg, f'{p["title"]} — {b["displayTitle"]}', p_body, prefix="../", active="blog", progress=True, works=works, asset_ver=asset_ver),
            encoding="utf-8",
        )

    print(f"Built {len(works)} works and {len(posts)} blog posts into {DIST}")


if __name__ == "__main__":
    build()
