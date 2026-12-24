#!/usr/bin/env python3
"""Build this small static tutorial site using only the Python standard library."""
from html import escape
from pathlib import Path
import json
import re
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent
BASE = 'https://wangaping719.github.io/gpt-daichong'
REPO = 'https://github.com/wangaping719/gpt-daichong'
BRAND = 'GPT充值指南'
DATE = '2026-12-24'
ARTICLES = [
    ('chatgpt-chongzhi', '充值与渠道', 'ChatGPT充值怎么选：官方订阅与第三方代充', '分清账号订阅、第三方开通与API计费，按渠道、资格、交付和售后核对购买条件。'),
    ('chatgpt-plus-pro', '套餐选择', 'ChatGPT Plus和Pro怎么选：先看任务，再看用量', '用实际任务判断是否需要升级，区分官方价格、商家报价和已有订阅的管理渠道。'),
    ('chatgpt-payment-declined', '付款排查', 'ChatGPT付款失败或扣款后未开通怎么办？', '按付款被拒、银行记录、订单已付和权益生效逐步检查，避免为同一个问题重复付款。'),
    ('codex-chatgpt-plan', 'Codex入门', 'Codex与ChatGPT会员是什么关系？登录、套餐和API计费说明', '确认ChatGPT账号登录与API Key的区别，再比较Codex入口权限、用量和套餐。'),
]


def inline(value):
    value = escape(value)

    def link(match):
        label, url = match.groups()
        if url.endswith('.md') and not url.startswith('http'):
            url = url[:-3] + '.html'
        if not (url.startswith(('https://', '#')) or re.fullmatch(r'[a-z0-9-]+\.html', url)):
            raise ValueError(f'Unsupported URL: {url}')
        return f'<a href="{url}">{label}</a>'

    value = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, value)
    value = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', value)
    value = re.sub(r'`([^`]+)`', r'<code>\1</code>', value)
    return value


def markdown(source):
    blocks, paragraph, list_items, list_type, headings = [], [], [], None, []
    heading_count = 0

    def flush_paragraph():
        if paragraph:
            blocks.append('<p>' + inline(' '.join(paragraph)) + '</p>')
            paragraph.clear()

    def flush_list():
        nonlocal list_type
        if list_items:
            blocks.append(f'<{list_type}>' + ''.join(f'<li>{inline(x)}</li>' for x in list_items) + f'</{list_type}>')
            list_items.clear()
        list_type = None

    for line in source.splitlines():
        line = line.strip()
        heading = re.match(r'^(#{1,3})\s+(.+)$', line)
        item = re.match(r'^(?:([-*])|\d+\.)\s+(.+)$', line)
        if not line:
            flush_paragraph()
            flush_list()
        elif heading:
            flush_paragraph()
            flush_list()
            level, title = len(heading[1]), heading[2]
            heading_count += 1
            anchor = f'section-{heading_count}'
            if level == 2:
                headings.append((anchor, title))
            blocks.append(f'<h{level} id="{anchor}">{inline(title)}</h{level}>')
        elif item:
            flush_paragraph()
            kind = 'ul' if item[1] else 'ol'
            if list_type and list_type != kind:
                flush_list()
            list_type = kind
            list_items.append(item[2])
        else:
            flush_list()
            paragraph.append(line)
    flush_paragraph()
    flush_list()
    return '\n'.join(blocks), headings


def shell(title, description, path, content, schema=None):
    canonical = BASE + '/' + path
    schema_text = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c') if schema else ''
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}｜{BRAND}</title>
<meta name="description" content="{escape(description, quote=True)}">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#123e43">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{'article' if path else 'website'}">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="zh_CN">
<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{schema_text}</script>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="site-header"><div class="wrap header-inner">
<a class="wordmark" href="./"><span class="logo" aria-hidden="true">G</span>{BRAND}</a>
<nav aria-label="主导航"><a href="./#guides">全部教程</a><a href="{REPO}">GitHub 源码</a><a class="brand-link" href="https://bingoai.egosim.app/">BingoAI ↗</a></nav>
</div></header>
{content}
<footer class="site-footer"><div class="wrap footer-inner"><div><strong>{BRAND}</strong><p>由 <a href="https://bingoai.egosim.app/">BingoAI</a> 维护的原创教程。资料核对：{DATE}。</p><p>独立第三方项目，与 OpenAI、GitHub 无官方合作、授权或隶属关系。本站包含维护方服务链接。</p></div><nav aria-label="页脚导航"><a href="{REPO}">查看源文与反馈</a><a href="https://bingoai.egosim.app/blog">更多使用指南</a><a href="https://bingoai.egosim.app/refund">BingoAI 售后政策</a></nav></div></footer>
</body></html>'''


def main():
    cards = []
    for number, (slug, category, title, description) in enumerate(ARTICLES, 1):
        source = (ROOT / f'{slug}.md').read_text()
        body, headings = markdown(source)
        toc = ''.join(f'<li><a href="#{anchor}">{escape(label)}</a></li>' for anchor, label in headings)
        content = f'''<main id="main" class="wrap article-layout"><article class="prose">
<nav class="breadcrumb" aria-label="面包屑"><a href="./">首页</a><span aria-hidden="true">/</span><span>{category}</span></nav>
<div class="eyebrow">{category} · 原创教程</div>
{body}
<section class="article-next" aria-label="阅读后续"><strong>先核对条件，再做决定</strong><p>需要第三方会员服务时，请先确认账号资格、实时报价和售后规则。</p><a href="https://bingoai.egosim.app/blog/account-eligibility">查看 BingoAI 账号资格 →</a></section>
<a class="back" href="./#guides">← 返回全部教程</a></article>
<aside class="toc"><div class="toc-inner"><p class="eyebrow">这篇会讲什么</p><ol>{toc}</ol><a class="source" href="{REPO}/blob/main/{slug}.md">查看 Markdown 原文 ↗</a></div></aside></main>'''
        schema = {'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'description': description,
                  'inLanguage': 'zh-CN', 'datePublished': DATE, 'dateModified': DATE,
                  'author': {'@type': 'Organization', 'name': 'BingoAI', 'url': 'https://bingoai.egosim.app/'},
                  'mainEntityOfPage': BASE + '/' + slug + '.html'}
        (ROOT / f'{slug}.html').write_text(shell(title, description, slug + '.html', content, schema))
        cards.append(f'''<a class="guide-card" href="{slug}.html"><div class="card-top"><span>{category}</span><span class="card-number">0{number}</span></div><h3>{escape(title)}</h3><p>{escape(description)}</p><span class="read">阅读教程 <span aria-hidden="true">↗</span></span></a>''')

    home = f'''<main id="main">
<section class="hero wrap"><div class="hero-copy"><p class="eyebrow"><span class="dot" aria-hidden="true"></span> CHATGPT · 订阅与使用指南</p><h1>GPT充值，<br>先把问题弄清楚。</h1><p class="hero-description">从渠道和套餐，到付款与到账。<br>用四篇教程，理清 ChatGPT 充值与 Codex 订阅的关键问题。</p><a class="button" href="#guides">从教程开始 <span aria-hidden="true">↓</span></a><p class="byline">BingoAI 维护 · 资料核对 {DATE}</p></div><aside class="start-card" aria-label="购买前的三个问题"><span class="small-label">先问自己</span><h2>你需要买的，<br>到底是什么？</h2><ol><li><span>01</span><div><strong>用自己的 ChatGPT 账号</strong><p>确认个人订阅、账号归属与购买资格。</p></div></li><li><span>02</span><div><strong>给程序调用 API</strong><p>检查 API 组织与独立计费，分清账单。</p></div></li><li><span>03</span><div><strong>已经付款，正在等到账</strong><p>查询原订单，核对实际套餐状态。</p></div></li></ol></aside></section>
<section class="guides-section" id="guides"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">按问题阅读</p><h2>从你遇到的那一步开始</h2></div><span class="count">04 篇原创指南</span></div><div class="guide-grid">{''.join(cards)}</div></div></section>
<section class="wrap useful"><div><p class="eyebrow">需要进一步了解？</p><h2>教程之外，回到实际页面确认。</h2><p>官方权益、账号条件与商家报价可能调整。下单前请核对当前页面，已有订单优先沿原单处理。</p></div><div class="resource-links"><a href="https://chatgpt.com/pricing/">ChatGPT 官方套餐 <span>↗</span></a><a href="https://bingoai.egosim.app/blog/account-eligibility">BingoAI 账号资格 <span>↗</span></a><a href="https://bingoai.egosim.app/#catalog">BingoAI 当前套餐与报价 <span>↗</span></a><a href="https://bingoai.egosim.app/orders">BingoAI 原订单查询 <span>↗</span></a></div></section>
</main>'''
    schema = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': BRAND, 'url': BASE + '/',
              'description': 'GPT充值、ChatGPT代充、Plus/Pro套餐选择、付款排查与Codex订阅教程。', 'inLanguage': 'zh-CN'}
    (ROOT / 'index.html').write_text(shell('GPT充值、ChatGPT代充与Plus / Pro订阅教程', schema['description'], '', home, schema))
    paths = [''] + [slug + '.html' for slug, *_ in ARTICLES]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += '\n'.join(f'<url><loc>{xml_escape(BASE + "/" + path)}</loc><lastmod>{DATE}</lastmod></url>' for path in paths)
    (ROOT / 'sitemap.xml').write_text(sitemap + '\n</urlset>\n')
    (ROOT / '.nojekyll').touch()
    print(f'Built homepage, {len(ARTICLES)} tutorials and sitemap.')


if __name__ == '__main__':
    main()
