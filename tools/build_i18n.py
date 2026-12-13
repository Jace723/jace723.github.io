#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the English (/en/) and Chinese (/zh/) pages of jaceshim.com.

Run from the repository root:  python3 tools/build_i18n.py
"""
import html
import json
import re
from pathlib import Path

from i18n_content import (BOOKS, SHELF_GROUPS, PAPER_EN_OVERRIDE, PAPER_EN_TITLE,
                          PAPER_VENUE_EN, PAPER_VENUE_ZH, PAPER_ZH)

ORIGIN = "https://jaceshim.com"
ROOT = Path(".")

PATHS = {
    "ko": {"home": "/", "about": "/about.html", "books": "/books.html", "papers": "/papers/",
           "frameworks": "/frameworks/ko.html", "essays": "/essays/", "contact": "/contact.html",
           "research": "/research/"},
    "en": {"home": "/en.html", "about": "/en/about.html", "books": "/en/books.html",
           "papers": "/en/papers/", "frameworks": "/frameworks/", "essays": "/essays/en.html",
           "contact": "/en/contact.html", "research": "/research/"},
    "zh": {"home": "/zh/", "about": "/zh/about.html", "books": "/zh/books.html",
           "papers": "/zh/papers/", "frameworks": "/zh/frameworks/", "essays": "/zh/essays/",
           "contact": "/zh/contact.html", "research": "/research/"},
}

NAV = [("Home", "home"), ("About", "about"), ("Frameworks", "frameworks"), ("Books", "books"),
       ("Papers", "papers"), ("Essays", "essays"), ("Contact", "contact")]

HL = {"ko": "ko", "en": "en", "zh": "zh-Hans"}
LBL = {"ko": "KR", "en": "EN", "zh": "中文"}

FOOT = {
    "en": dict(brand="Business scholar and consultant",
               note="Consulting · speaking · research",
               groups=("Pages", "Focus areas", "Channels"),
               legal="© 2026 Jace Shim"),
    "zh": dict(brand="沈俊圭 · 经营学者、顾问",
               note="咨询 · 演讲 · 研究",
               groups=("Pages", "Focus areas", "Channels"),
               legal="© 2026 沈俊圭 (Jace Shim)"),
}

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' fill='%230082c8'/%3E%3Ctext x='16' y='23' "
           "font-family='Helvetica,Arial,sans-serif' font-size='18' font-weight='600' "
           "fill='%23ffffff' text-anchor='middle'%3EJ%3C/text%3E%3C/svg%3E")


def head(lang, section, title, desc, jsonld="", style="", ogtype="website", pages_css=False):
    p = PATHS[lang]
    alts = "\n".join(
        '<link rel="alternate" hreflang="%s" href="%s%s">' % (HL[c], ORIGIN, PATHS[c][section])
        for c in ("ko", "en", "zh"))
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s%s">' % (
        ORIGIN, PATHS["en" if section == "research" else "ko"][section])
    return f"""<!doctype html>
<html lang="{HL[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="Jace Shim (심준규)">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{ORIGIN}{p[section]}">
{alts}
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="Jace Shim · 심준규">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{ORIGIN}{p[section]}">
<meta property="og:image" content="{ORIGIN}/jace-shim.jpg">
<meta property="og:locale" content="{'en_US' if lang == 'en' else 'zh_CN'}">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/assets/site.css">
{'<link rel="stylesheet" href="/assets/pages.css">\n' if pages_css else ""}{style}{jsonld}</head>"""


def header(lang, section):
    C = {"toggle": {"en": "Open menu", "zh": "打开菜单"}[lang]}
    p = PATHS[lang]
    nav = "\n".join('      <a href="%s"%s>%s</a>' % (
        p[key], ' aria-current="page"' if key == section else "", label) for label, key in NAV)
    langs = []
    for code in ("ko", "en", "zh"):
        attrs = 'href="%s" hreflang="%s" lang="%s"' % (p[section] if code == lang else PATHS[code][section],
                                                      HL[code], HL[code])
        if code == lang:
            attrs += ' aria-current="true"'
        langs.append('<a %s>%s</a>' % (attrs, LBL[code]))
    return f"""{'<a class="skip" href="#main">본문으로 건너뛰기</a>' if lang != 'en' else '<a class="skip" href="#main">Skip to content</a>'}
<header class="site-head">
  <div class="headbar">
    <a class="brand" href="{p['home']}">Jace Shim</a>
    <nav class="nav" id="site-nav" aria-label="Main menu">
{nav}
    </nav>
    <div class="head-tools">
      <span class="lang">{'<span class="sep">·</span>'.join(langs)}</span>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{C['toggle']}">
        <span class="nav-toggle-bars" aria-hidden="true"><i></i><i></i><i></i></span>
      </button>
    </div>
  </div>
</header>"""


def footer(lang, section):
    p = PATHS[lang]
    f = FOOT[lang]
    pages = "\n".join('          <li><a href="%s">%s</a></li>' % (p[k], l) for l, k in NAV)
    research_items = [("ESG", "/research/#esg"), ("Stablecoin", "/stablecoin/"),
                      ("AI Marketing", "/research/#ai-marketing"),
                      ("Business Models", "/research/#business-model-innovation")]
    research = "\n".join('          <li><a href="%s">%s</a></li>' % (u, l) for l, u in research_items)
    return f"""<footer class="site-foot">
  <div class="wrap">
    <div class="foot-top">
      <a class="foot-brand" href="{p['home']}">Jace Shim<span>{f['brand']}</span></a>
      <p class="foot-note">{f['note']} <a href="mailto:junkyushim@gmail.com">junkyushim@gmail.com</a></p>
    </div>
    <div class="foot-groups">
      <nav class="foot-group" aria-labelledby="foot-pages">
        <p class="foot-label" id="foot-pages">{f['groups'][0]}</p>
        <ul class="foot-list">
{pages}
        </ul>
      </nav>
      <nav class="foot-group" aria-labelledby="foot-focus">
        <p class="foot-label" id="foot-focus">{f['groups'][1]}</p>
        <ul class="foot-list">
{research}
        </ul>
      </nav>
      <nav class="foot-group" aria-labelledby="foot-channels">
        <p class="foot-label" id="foot-channels">{f['groups'][2]}</p>
        <ul class="foot-list">
          <li><a class="ext" href="https://www.linkedin.com/in/jaceshim/">LinkedIn</a></li>
          <li><a class="ext" href="https://jaceshim.substack.com/">Substack</a></li>
          <li><a class="ext" href="https://medium.com/@junkyushim">Medium</a></li>
          <li><a class="ext" href="https://brunch.co.kr/@jaceshim">Brunch</a></li>
          <li><a class="ext" href="https://jaceshim.tistory.com">Tistory</a></li>
          <li><a class="ext" href="https://t.me/insight_b_daily">Telegram</a></li>
        </ul>
      </nav>
    </div>
    <p class="foot-legal">{f['legal']}</p>
  </div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def wrap(lang, section, title, desc, body, jsonld="", style="", ogtype="website", pages_css=False):
    return (head(lang, section, title, desc, jsonld, style, ogtype, pages_css) + "\n<body>\n"
            + header(lang, section) + "\n<main id=\"main\">\n" + body + "\n</main>\n"
            + footer(lang, section))


# ---------------------------------------------------------------- papers ----
def load_papers():
    src = (ROOT / "papers/index.html").read_text(encoding="utf-8")
    arts = re.findall(r'<article class="pub[^"]*" data-cat="([^"]*)">(.*?)</article>', src, re.S)
    out = []
    for cat, body in arts:
        yr = re.search(r'<div class="yr">(.*?)</div>', body).group(1)
        h3 = re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)
        link = re.search(r'<h3><a href="([^"]+)"', body)
        doi = re.findall(r'doi\.org/(10\.[^"<]+)', body)
        pdf = re.search(r'<a class="pdf" href="([^"]+)"', body)
        out.append(dict(cat=cat, yr=yr, title=html.unescape(re.sub("<[^>]+>", "", h3)),
                        link=link.group(1) if link else "",
                        doi=doi[0] if doi else "",
                        pdf=pdf.group(1) if pdf else ""))
    return out


def en_abstract(paper, idx):
    key = paper["doi"]
    if key in PAPER_EN_OVERRIDE:
        return PAPER_EN_OVERRIDE[key]
    link = paper["link"]
    if link and link.endswith(".html") and not link.startswith("http"):
        target = (ROOT / "papers" / link).resolve()
        if "sustainability-assurance-korea-ko" in str(target):
            target = ROOT / "esg/sustainability-assurance-korea.html"
        try:
            t = target.read_text(encoding="utf-8")
            m = re.search(r'<meta name="description" content="([^"]*)"', t)
            if m:
                return html.unescape(m.group(1)).replace("…", "…")
        except FileNotFoundError:
            pass
    for k in ("dissertation", "vietnamese", "guanxi", "performance", "mba"):
        pass
    if idx == 22:
        return PAPER_EN_OVERRIDE["dissertation"]
    if idx == 23:
        return PAPER_EN_OVERRIDE["vietnamese"]
    if idx == 24:
        return PAPER_EN_OVERRIDE["guanxi"]
    if idx == 25:
        return PAPER_EN_OVERRIDE["performance"]
    if idx == 26:
        return PAPER_EN_OVERRIDE["mba"]
    return ""


INDEX_TITLE = {
    22: "The Impact of Buyer-Perceived ESG Management on Social Capital and Supply Chain Performance",
    24: "A Study on the Effect of Guanxi-based Networks on Information Sharing and Firm Performance",
    25: "Exploring the Effects of Performance Evaluation System on Employee Knowledge Creation and Performance in Public Organizations",
}


def papers_list(lang):
    papers = load_papers()
    rows = []
    for i, p in enumerate(papers):
        title = PAPER_EN_TITLE.get(p["doi"]) or INDEX_TITLE.get(i) or p["title"]
        ab = en_abstract(p, i) if lang == "en" else PAPER_ZH[i]
        venue = PAPER_VENUE_EN[i] if lang == "en" else PAPER_VENUE_ZH[i]
        href = p["link"]
        if href.startswith("../"):
            href = "/" + href[3:]
        head_html = ('<a href="%s">%s</a>' % (href, html.escape(title))) if href else html.escape(title)
        doi_html = ""
        if p["doi"]:
            doi_html = ('<a href="https://doi.org/%s" target="_blank" rel="noopener">doi.org/%s</a>'
                        % (p["doi"], p["doi"]))
        if p["pdf"]:
            pdf = p["pdf"]
            if pdf.startswith("../"):
                pdf = "/" + pdf[3:]
            doi_html += ('<a class="pdf" href="%s" target="_blank" rel="noopener">PDF ↗</a>' % pdf)
        rows.append(f"""      <article class="pub" data-cat="{p['cat']}">
        <div class="yr">{p['yr']}</div>
        <div>
          <h3>{head_html}</h3>
          <p class="venue">{venue}</p>
          <p class="abstract">{ab}</p>
        </div>
        <div class="doi">{doi_html}</div>
      </article>""")
    return "\n".join(rows)


PAPER_COPY = {
    "en": dict(h1="Papers",
               lead="I give a name to the question a client brought me, then test that name as a paper. This is where the working papers published with a DOI, the KCI-indexed articles, and the models I have proposed sit together.",
               filters=[("all", "All"), ("esg", "ESG"), ("ai", "AI"), ("stablecoin", "Stablecoin"),
                        ("bizmodel", "Business model")],
               unit=" papers", all_label="All",
               foot="Questions about a paper, or a request to cite or interview, can come by email.",
               foot_link="Get in touch →"),
    "zh": dict(h1="Papers",
               lead="把客户带来的问题命名，再用论文去验证这个名字。这里汇集了以 DOI 公开的工作论文、KCI 收录论文，以及我提出的模型。",
               filters=[("all", "全部"), ("esg", "ESG"), ("ai", "AI"), ("stablecoin", "稳定币"),
                        ("bizmodel", "商业模式")],
               unit=" 篇", all_label="全部",
               foot="关于论文的提问、引用或采访邀约，欢迎来信。",
               foot_link="联系我们 →"),
}


def page_papers(lang):
    c = PAPER_COPY[lang]
    p = PATHS[lang]
    filters = "\n".join('      <button class="filter" type="button" data-filter="%s" aria-pressed="%s">%s</button>'
                        % (k, "true" if k == "all" else "false", v) for k, v in c["filters"])
    aria = "논문 분류" if lang == "en" else "论文分类"
    body = f"""  <div class="wrap">
    <section class="page-head">
      <h1>{c['h1']}</h1>
      <p class="lead">{c['lead']}</p>
    </section>

    <div class="filters" data-filters="#papers" data-unit="{c['unit']}" data-all-label="{c['all_label']}" role="group" aria-label="{aria}">
{filters}
      <span class="filter-status" aria-live="polite"></span>
    </div>

    <div id="papers">
{papers_list(lang)}
    </div>

    <div class="contact-line">
      <p>{c['foot']}</p>
      <a href="{p['contact']}">{c['foot_link']}</a>
    </div>
  </div>"""
    title = ("Papers — Working papers, DOIs and frameworks | Jace Shim" if lang == "en"
             else "论文 | 沈俊圭 Jace Shim")
    desc = ("Working papers published with a DOI, KCI-indexed articles, and the strategy models Jace Shim has proposed."
            if lang == "en" else "沈俊圭（Jace Shim）以 DOI 公开的工作论文、KCI 收录论文与提出的战略模型。")
    jsonld = ""
    if lang == "zh":
        jsonld = ('<script type="application/ld+json">%s</script>\n' % json.dumps(
            {"@context": "https://schema.org", "@type": "CollectionPage",
             "@id": ORIGIN + p["papers"], "url": ORIGIN + p["papers"],
             "name": "论文 — 沈俊圭", "inLanguage": "zh-Hans",
             "author": {"@id": ORIGIN + "/#jace-shim"}}, ensure_ascii=False))
    return wrap(lang, "papers", title, desc, body, jsonld=jsonld)


# ----------------------------------------------------------------- books ----
BOOK_COPY = {
    "en": dict(h1="Books",
               lead="Nine books between 2015 and 2026. They are about how a company makes money, and each one carries the reason I wrote it.",
               filters=[("all", "All"), ("esg", "ESG"), ("ai", "AI"), ("stablecoin", "Stablecoin"),
                        ("bizmodel", "Business model")],
               unit=" books", all_label="All",
               lbl="Inside the book",
               foot="For talks, lectures, corporate advisory or teaching, write and I will reply after reviewing it.",
               foot_link="Get in touch →", info="Details"),
    "zh": dict(h1="Books",
               lead="2015年到2026年，共出版九本书。写的是企业如何赚钱的结构，每本书都附有我写它的理由。",
               filters=[("all", "全部"), ("esg", "ESG"), ("ai", "AI"), ("stablecoin", "稳定币"),
                        ("bizmodel", "商业模式")],
               unit=" 本", all_label="全部",
               lbl="作者的思考",
               foot="演讲、企业咨询与授课邀约，欢迎来信，确认后回复。",
               foot_link="联系我们 →", info="图书信息"),
}


def page_books(lang):
    c = BOOK_COPY[lang]
    p = PATHS[lang]
    filters = "\n".join('      <button class="filter" type="button" data-filter="%s" aria-pressed="%s">%s</button>'
                        % (k, "true" if k == "all" else "false", v) for k, v in c["filters"])
    group_of = {"01": "cat-ai", "04": "cat-ai", "02": "cat-stablecoin", "05": "cat-stablecoin",
                "06": "cat-esg", "07": "cat-esg", "08": "cat-esg", "03": "cat-bizmodel",
                "09": "cat-bizmodel"}
    groups = []
    for gid, en_name, zh_name, en_sub, zh_sub in SHELF_GROUPS:
        name = en_name if lang == "en" else zh_name
        sub = en_sub if lang == "en" else zh_sub
        items = []
        for b in BOOKS:
            if group_of[b["key"]] != gid:
                continue
            if gid == "cat-ai" and b["key"] == "01":
                cls = "book-item feature-book"
            else:
                cls = "book-item"
            d = b[lang]
            tags = "".join("<span>%s</span>" % t for t in d["tags"])
            items.append(f"""      <article class="{cls}" id="book-{b['key']}" data-cat="{b['cat']}">
        <div class="cover"><img src="/assets/books/{b['cover']}" alt="Cover of {html.escape(d['title'])}" width="800" height="1200" loading="lazy"></div>
        <div>
          <div class="item-head">
            <div>
              <h3>{d['title']}</h3>
              <p class="item-sub">{d['sub']}</p>
            </div>
            <a class="btn sm" href="{d['link']}" target="_blank" rel="noopener">{d['linklabel']}</a>
          </div>
          <p class="item-meta">{re.sub(r"(ISBN [0-9\-]+)", r'<span class="nowrap">\1</span>', d['meta'])}</p>
          <p class="item-desc">{d['desc']}</p>
          <div class="reflection">
            <span class="lbl">{c['lbl']}</span>
            <p>{d['ref']}</p>
          </div>
          <p class="tags">{tags}</p>
        </div>
      </article>""")
        groups.append(f"""      <section class="shelf-group" id="{gid}">
        <header class="group-head">
          <h2>{name}</h2>
          <p>{sub}</p>
        </header>
{chr(10).join(items)}
      </section>""")
    body = f"""  <div class="wrap">
    <section class="page-head">
      <h1>{c['h1']}</h1>
      <p class="lead">{c['lead']}</p>
    </section>

    <div class="filters" data-filters="#shelf" data-unit="{c['unit']}" data-all-label="{c['all_label']}" role="group" aria-label="Books by topic">
{filters}
      <span class="filter-status" aria-live="polite"></span>
    </div>

    <div id="shelf">
{chr(10).join(groups)}
    </div>

    <div class="contact-line">
      <p>{c['foot']}</p>
      <a href="{p['contact']}">{c['foot_link']}</a>
    </div>
  </div>"""
    title = "Books — nine books on strategy, ESG and money | Jace Shim" if lang == "en" else "图书 | 沈俊圭 Jace Shim"
    desc = ("Nine books by Jace Shim on AI marketing, stablecoins, ESG and business models, with the author's note on each."
            if lang == "en" else "沈俊圭的九本书：AI营销、稳定币、ESG与商业模式，以及作者写作时思考。")
    return wrap(lang, "books", title, desc, body)


# ------------------------------------------------------------------ home ----
HOME = {
    "en": dict(
        eyebrow="New book · 2026",
        ftitle="Winner Takes the Answer",
        fsub="GEO strategy for the age of generative AI",
        fdesc="As customers began asking an AI instead of typing into a search box, the sentences a company is cited in became a new competitive condition. <span class=\"nowrap\">3C-AI</span>, <span class=\"nowrap\">VRIO-D</span>, <span class=\"nowrap\">STQP</span> and <span class=\"nowrap\">E-E-A-T-C</span> are looped into one cycle that narrows the citation gap between a company’s real competitiveness and the competitiveness its AI answers convey.",
        fmeta="Raonbook Plus · 2026 · ISBN 979-11-24852-08-8",
        more="Read more", allbooks="All books",
        flinks=[("Papers and frameworks", "papers"), ("About the author", "about"), ("Talks and interviews", "contact")],
        caption="Jace Shim<br>CEO, The Solution Company B · Adjunct Professor, Inha University",
        about_h="About",
        about=[("When the rules of a market change, the same question comes up inside companies. Why does what used to work stop working, and what should we judge by now? I started in economics, ran marketing in retail and fashion on the ground in China and Europe, and now work on that question with universities and companies alike."),
               ("Today I research business models, marketing in the AI era, ESG and supply chains, and stablecoins. What I keep asking is what a company should judge by when the rules of the market change. I teach as an adjunct professor at Inha University and lead The Solution Company B, where I advise on ESG strategy and assure sustainability reports."),
               ("While technology and market order are being redrawn this quickly, I will keep connecting the field and the research, so that companies can read the nature of the change and set a competitive standard that holds.")],
        readmore="Read more about me →",
        alsoby="Also by Jace Shim", seeall="All books →",
        sub_h="Newsletter and essays",
        sub_p="Business model innovation, ESG and the flow of the global economy. Subscribe on the platform you prefer.",
        sub_btns=[("Substack (email)", "https://jaceshim.substack.com"), ("LinkedIn newsletter", "https://www.linkedin.com/newsletters/7536640029289328641/"), ("Telegram daily brief", "https://t.me/insight_b_daily")],
        c_line="<strong>Consulting · speaking · teaching</strong> — corporate advisory, lectures and workshops, media contributions. Send a note through the form or by email and I will reply after reviewing it.",
        c_link="Get in touch →",
        title="Jace Shim — Business scholar, ESG consultant and author",
        desc="The official site of Jace Shim (심준규), business scholar and consultant: books, working papers, essays and frameworks on ESG, AI marketing and stablecoins.",
        portrait_alt="Portrait of Jace Shim"),
    "zh": dict(
        eyebrow="新书 · 2026",
        ftitle="Winner Takes the Answer",
        fsub="生成式AI时代的GEO战略",
        fdesc="当顾客开始向AI提问而不是敲搜索框，企业会被哪一句话引用，成了新的竞争条件。把 <span class=\"nowrap\">3C-AI</span>、<span class=\"nowrap\">VRIO-D</span>、<span class=\"nowrap\">STQP</span>、<span class=\"nowrap\">E-E-A-T-C</span> 四个模型串成一个循环，缩小企业真实竞争力与AI答案所传达竞争力之间的“引用差距”。",
        fmeta="Raonbook Plus · 2026 · ISBN 979-11-24852-08-8",
        more="了解更多", allbooks="全部图书",
        flinks=[("论文与框架", "papers"), ("关于作者", "about"), ("演讲与采访", "contact")],
        caption="沈俊圭 (Jace Shim)<br>The Solution Company B 代表理事 · 仁荷大学经营学系兼任教授",
        about_h="关于",
        about=[("市场规则改变的时候，企业里总会浮现同一个问题：过去行得通的方式为什么不再行得通，现在又该以什么为标准来判断。我从经济学出发，在中国与欧洲的流通、时装现场做过营销，如今在大学与企业两端追问这个问题。"),
               ("现在研究商业模式、AI时代的营销、ESG与供应链，以及稳定币。我追问的是：市场规则改变时，企业该以什么为标准做判断。我在仁荷大学经营学系兼任教授，同时作为 The Solution Company B 代表，负责ESG战略咨询与可持续报告的第三方验证。"),
               ("在技术与市场秩序快速重组的今天，我会继续把现场与研究连起来，让企业能读懂变化的本質，并建立不动摇的竞争标准。")],
        readmore="进一步了解我 →",
        alsoby="Jace Shim 的其他著作", seeall="全部图书 →",
        sub_h="通讯与随笔",
        sub_p="商业模式创新、ESG与全球经济脉络。请在你常用的平台订阅。",
        sub_btns=[("Substack（邮件）", "https://jaceshim.substack.com"), ("LinkedIn 通讯", "https://www.linkedin.com/newsletters/7536640029289328641/"), ("Telegram 每日简报", "https://t.me/insight_b_daily")],
        c_line="<strong>咨询 · 演讲 · 授课</strong> — 企业顾问、讲座与工作坊、媒体撰稿。请通过表单或邮件联系，确认后回复。",
        c_link="联系我们 →",
        title="沈俊圭 Jace Shim — 经营学者、ESG顾问、作家",
        desc="沈俊圭（Jace Shim）的官方网站：著作、工作论文、随笔与框架，涵盖ESG、AI营销与稳定币。",
        portrait_alt="沈俊圭 肖像"),
}


def page_home(lang):
    c = HOME[lang]
    p = PATHS[lang]
    strip = []
    for b in BOOKS:
        d = b[lang]
        yr = d["meta"].split(" · ")
        pub = "%s · %s" % (yr[1], yr[2]) if len(yr) > 2 else d["meta"]
        strip.append(f"""        <a class="bstrip" href="{p['books']}#book-{b['key']}">
          <span class="cover"><img src="/assets/books/{b['cover']}" alt="Cover of {html.escape(d['title'])}" width="800" height="1200" loading="lazy"></span>
          <span class="ttl">{d['title']}</span><span class="yr">{pub}</span>
        </a>""")
    prose = "\n".join("          <p>%s</p>" % t for t in c["about"])
    flinks = "\n".join('          <a href="%s">%s</a>' % (p[k], t) for t, k in c["flinks"])
    btns = []
    for i, (t, u) in enumerate(c["sub_btns"]):
        cls = "sub-btn primary" if i == 0 else "sub-btn"
        btns.append('          <a class="%s" href="%s" target="_blank" rel="noopener">%s<span class="go" aria-hidden="true">↗</span></a>' % (cls, u, t))
    body = f"""  <h1 class="vh">{c['title']}</h1>

  <section class="feature">
    <div class="wrap feature-grid">
      <a class="feature-cover" href="{p['books']}#book-01" aria-label="{html.escape(c['ftitle'])}">
        <img src="/assets/books/book-01.jpg" alt="Cover of {html.escape(c['ftitle'])}" width="800" height="1200" fetchpriority="high">
      </a>
      <div class="feature-panel">
        <p class="eyebrow">{c['eyebrow']}</p>
        <h2 class="feature-title">{c['ftitle']}</h2>
        <p class="feature-sub">{c['fsub']}</p>
        <p class="feature-desc">{c['fdesc']}</p>
        <p class="feature-meta">{re.sub(r"(ISBN [0-9\-]+)", r'<span class="nowrap">\1</span>', c['fmeta'])}</p>
        <div class="feature-actions">
          <a class="btn" href="{p['books']}#book-01">{c['more']}</a>
          <a class="btn btn-ghost" href="{p['books']}">{c['allbooks']}</a>
        </div>
        <p class="feature-links">
{flinks}
        </p>
      </div>
    </div>
  </section>

  <section class="sec" id="about">
    <div class="wrap about-block">
      <figure class="portrait">
        <img src="/assets/images/jace-shim-portrait.jpg" alt="{c['portrait_alt']}" width="1638" height="2048" loading="lazy">
        <figcaption>{c['caption']}</figcaption>
      </figure>
      <div>
        <p class="eyebrow">About</p>
        <h2 class="sec-title" style="margin-top:.6rem">{c['about_h']}</h2>
        <div class="prose" style="margin-top:1rem">
{prose}
        </div>
        <p style="margin-top:1.3rem"><a class="link-arrow" href="{p['about']}">{c['readmore']}</a></p>
      </div>
    </div>
  </section>

  <section class="sec sec--tint" id="also-by">
    <div class="wrap">
      <div class="sec-head">
        <h2>{c['alsoby']}</h2>
        <a class="more" href="{p['books']}">{c['seeall']}</a>
      </div>
      <div class="book-strip">
{chr(10).join(strip)}
      </div>
    </div>
  </section>

  <section class="sec" id="subscribe">
    <div class="wrap">
      <div class="subscribe">
        <div>
          <h2>{c['sub_h']}</h2>
          <p>{c['sub_p']}</p>
        </div>
        <div class="sub-actions">
{chr(10).join(btns)}
        </div>
      </div>
    </div>
  </section>

  <section class="wrap">
    <div class="contact-line">
      <p>{c['c_line']}</p>
      <a href="{p['contact']}">{c['c_link']}</a>
    </div>
  </section>"""
    jsonld = '<script type="application/ld+json">%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@type": "Person", "@id": ORIGIN + "/#jace-shim",
         "name": "Jace Shim", "alternateName": ["심준규", "沈俊圭"], "url": ORIGIN + p["home"],
         "image": ORIGIN + "/jace-shim.jpg",
         "jobTitle": ["Business scholar", "Adjunct Professor, Inha University",
                      "CEO, The Solution Company B"],
         "knowsAbout": ["ESG management", "Sustainability assurance (AA1000AS)",
                        "Generative Engine Optimization (GEO)", "AI marketing",
                        "Stablecoins", "Business model innovation"],
         "sameAs": ["https://tscbgroup.com/about.html", "https://www.linkedin.com/in/jaceshim/",
                    "https://orcid.org/0009-0008-3118-2966",
                    "https://scholar.google.com/citations?user=YZJKsFYAAAAJ",
                    "https://www.wikidata.org/wiki/Q55731441",
                    "https://ko.wikipedia.org/wiki/%EC%8B%AC%EC%A4%80%EA%B7%9C",
                    "https://brunch.co.kr/@jaceshim", "https://blog.naver.com/shim5578"]},
        ensure_ascii=False)
    return wrap(lang, "home", c["title"], c["desc"], body, jsonld=jsonld)


# ----------------------------------------------------------------- about ----
ABOUT = {
    "en": dict(
        title="About Jace Shim — business scholar and consultant",
        desc="When the rules of a market change, what should a company judge by? Jace Shim researches business models, AI-era marketing, ESG and supply chains, and stablecoins, and advises companies on them.",
        vision="I read where a company should go when the rules of the market change, and set <span class=\"hl\">a standard that works in the field</span>.",
        story=[
            "When the rules of a market change, the same question comes up inside companies. Why does what used to work stop working, and what should we judge by now? I have spent my working life on that question, between the field and the research.",
            "I ran marketing in retail and fashion, and on the ground in China and Europe. I had to explain, in the customer’s language, why the same product sells in one market and is ignored in another — the oldest training I have. The habit of starting from economics is still there: I look for the structure behind the number first.",
            "To put what I learned in the field back into the language of theory, I took an <strong>MBA</strong> in marketing at the <strong>University of Liverpool</strong>. I then founded a management consulting firm and watched supply chains realign and market rules change at close range, convinced that the change needed concepts to explain it. That question became my <strong>research on ESG and supply chains</strong>, then advice and teaching, and later a <strong>doctorate in business administration</strong>. Reading a paper at dawn, testing it in next week’s class and client work, and turning the questions that come back into research is still how I work.",
            "The moment technology rewrites the rules of a market has not happened only once. As customers began asking an AI instead of typing into a search box, the sentences a company is cited in became a new competitive condition. I put that change into four models — <span class=\"nowrap\">3C-AI</span>, <span class=\"nowrap\">VRIO-D</span>, <span class=\"nowrap\">STQP</span> and <span class=\"nowrap\">E-E-A-T-C</span> — and into <i>Winner Takes the Answer</i>.",
            "I first met Bitcoin while working in Shanghai. When mining and altcoins dominated the market, telling a short-lived boom from a structural change seemed the more important job, so I moved into stablecoin research and put the market’s direction first in papers and design white papers. That work became <i>Target Money</i> and <i>Dollar on Chain</i>.",
            "Business models, marketing in the AI era, ESG and supply chains, stablecoins — the topics look different, but the question is one: what should a company judge by when the rules of the market change. I will keep building that standard on both sides, in the field and in research.",
        ],
        caption="Jace Shim<br>CEO, The Solution Company B · Adjunct Professor, Inha University",
        forum_alt="Jace Shim speaking on ESG policy for recovery and growth at the 2025 My Daily Biz Forum",
        forum_cap="My Daily Biz Forum · Ferrum Tower, Seoul (9 July 2025), a talk on “ESG policy for recovery and growth”. Photo: My Daily · <a href=\"https://www.mydaily.co.kr/page/view/2025070916150586106\" target=\"_blank\" rel=\"noopener\">Read the article ↗</a>",
        cred_h="Fields and experience",
        groups=[
            ("Current roles and fields", [
                ("CEO, The Solution Company B", "Business model and ESG strategy for companies; third-party assurance of sustainability reports"),
                ("Adjunct Professor, Inha University", "Business Modelling · Digital Marketing Strategy"),
                ("Fields", "Business model design · search and citation in the AI era (GEO·AEO) · ESG and supply chains · stablecoins and digital payments"),
            ], ""),
            ("Strategy work in the field", [
                ("Retail and fashion marketing", "Head of corporate marketing, Eland Retail · Head of marketing, Eland Fashion sports brands"),
                ("Overseas brand management", "Brand head for China, Eland China"),
                ("Digital commerce and channel strategy", "CJ IMC home shopping and online commerce · China online entry, Kolon"),
            ], "I began in Korean retail and widened my remit to brand management, overseas markets and online channels. My advice today is built on what those years confirmed."),
            ("Assurance and advisory credentials", [
                ("AccountAbility AA1000AS Assurance Specialist · CSAP", "No. A23012531"),
                ("AA1000 Licensed Assurance Provider", "License No. 001-039"),
            ], ""),
            ("Research and writing", [
                ("KCI-indexed papers", "The Journal of International Trade &amp; Commerce; Korean Academy of Management"),
                ("Research papers", "Papers and white papers on answer-washing, A²C², GEO and stablecoin design"),
                ("Books", "<i>Winner Takes the Answer</i>, <i>Target Money</i>, <i>Dollar on Chain</i> and others — full list under <a href=\"/en/books.html\">Books</a>"),
            ], "The paper list and DOIs are on <a href=\"/en/papers/\">Papers</a>; research profiles link through ORCID 0009-0008-3118-2966 · ISNI 0000 0004 7765 1338 · KAC201524568 · VIAF 11146461507227731016."),
        ],
        contact_h="Consulting, speaking and teaching",
        contact_p="Corporate advisory, ESG strategy, assurance of sustainability reports, lectures and workshops, media contributions and research collaboration all come to the address below or through the form. I reply after reviewing each one.",
        contact_btn="Get in touch →",
    ),
    "zh": dict(
        title="关于沈俊圭 — 经营学者、顾问",
        desc="市场规则改变时，企业该以什么为标准判断？沈俊圭研究商业模式、AI时代的营销、ESG与供应链以及稳定币，并为企业提供咨询。",
        vision="读懂市场规则改变时企业该往哪里走，提出<span class=\"hl\">在现场真正有效的战略标准</span>。",
        story=[
            "市场规则改变的时候，企业里总会浮现同一个问题：过去行得通的方式为什么不再行得通，现在又该以什么为标准来判断。我一直在现场与研究之间追问这个问题。",
            "我做过流通与时装，也在中国与欧洲的现场做营销。同一个产品为什么在一个市场卖得动、在另一个市场被冷落，必须用顾客的语言解释清楚——这是我最基本的训练。从经济学出发的眼光至今仍在：先看数字背后的结构。",
            "为了把现场学到的东西重新整理成理论的语言，我在<strong>利物浦大学</strong>读了市场营销<strong>MBA</strong>。之后创办管理咨询公司，近距离看着供应链重组、市场规则改变，认定这种变化需要能用来说明它的概念。这个问题后来成为<strong>ESG与供应链研究</strong>，成为咨询与授课的主题，也成为<strong>经营学博士</strong>的学位论文。清晨读的论文拿到下周的课堂和客户现场去检验，再把现场带回的问题写成研究——这个习惯至今未变。",
            "技术改写市场规则，不只发生过一次。当顾客开始向AI提问而不是敲搜索框，企业会被哪一句话引用，成了新的竞争条件。我把这个变化整理成 <span class=\"nowrap\">3C-AI</span>、<span class=\"nowrap\">VRIO-D</span>、<span class=\"nowrap\">STQP</span>、<span class=\"nowrap\">E-E-A-T-C</span> 四个模型，写进《Winner Takes the Answer》。",
            "在上海工作时我第一次接触比特币。在挖矿与山寨币主导市场的时候，分辨那是短期热潮还是结构变化更为重要，于是我正式转向稳定币研究，用论文与设计白皮书先提出市场的方向。那项研究留在了《Target Money》与《Dollar on Chain》里。",
            "商业模式、AI时代的营销、ESG与供应链、稳定币——主题看起来不同，问题只有一个：市场规则改变时，企业该以什么为标准做判断。在技术与市场秩序快速重组的今天，我会继续在现场与研究两端建立这个标准。",
        ],
        caption="沈俊圭 (Jace Shim)<br>The Solution Company B 代表理事 · 仁荷大学经营学系兼任教授",
        forum_alt="2025 每日经济 Biz Forum 上以“为恢复与增长的ESG政策”为主题演讲的沈俊圭",
        forum_cap="2025 每日经济 Biz Forum · 首尔乙支路 Ferrum Tower（2025.07.09），演讲“为恢复与增长的ESG政策”。图片来源：每日经济 · <a href=\"https://www.mydaily.co.kr/page/view/2025070916150586106\" target=\"_blank\" rel=\"noopener\">查看报道 ↗</a>",
        cred_h="专业领域与经历",
        groups=[
            ("现任职务与专业领域", [
                ("The Solution Company B 代表理事", "企业商业模式与ESG战略制定，可持续报告第三方验证"),
                ("仁荷大学经营学系兼任教授", "商业模式建模 · 数字营销战略"),
                ("专业领域", "商业模式设计 · AI时代的搜索与引用（GEO·AEO）· ESG与供应链 · 稳定币与数字支付"),
            ], ""),
            ("来自现场的战略经验", [
                ("流通与时装营销", "Eland Retail 全公司营销总括 · Eland 时装运动品牌营销总括"),
                ("海外品牌经营", "Eland China 中国品牌长"),
                ("数字商务与渠道战略", "CJ IMC 电视购物与网络零售 · Kolon 中国线上进驻负责人"),
            ], "从韩国流通起步，逐步把负责范围扩展到品牌经营、海外市场与线上渠道。今天的咨询，以那些年在现场确认过的事实为标准。"),
            ("验证与顾问资质", [
                ("AccountAbility AA1000AS 验证专家 · CSAP", "No. A23012531"),
                ("AA1000 Licensed Assurance Provider", "License No. 001-039"),
            ], ""),
            ("研究与写作", [
                ("KCI 收录论文", "《贸易研究》、《韩国经营学会》等"),
                ("研究论文", "关于答案洗白、A²C²、GEO、稳定币设计方案的论文与白皮书"),
                ("著作", "《Winner Takes the Answer》、《Target Money》、《Dollar on Chain》等 — 完整列表见 <a href=\"/zh/books.html\">图书</a>"),
            ], "论文列表与 DOI 见 <a href=\"/zh/papers/\">论文</a>；研究档案连接 ORCID 0009-0008-3118-2966 · ISNI 0000 0004 7765 1338 · KAC201524568 · VIAF 11146461507227731016。"),
        ],
        contact_h="咨询、演讲与授课",
        contact_p="企业顾问、ESG战略制定、可持续报告验证、讲座与工作坊、媒体撰稿与研究合作，都可以通过下面的邮箱或联络表单发送。确认后回复。",
        contact_btn="联系我们 →",
    ),
}


def page_about(lang):
    c = ABOUT[lang]
    p = PATHS[lang]
    story = "\n".join("        <p>%s</p>" % t for t in c["story"])
    groups = []
    for label, items, note in c["groups"]:
        rows = "\n".join("""            <li class="cv-item"><span class="cv-role">%s</span><span class="cv-meta">%s</span></li>"""
                         % (r, m) for r, m in items)
        note_html = ('          <p class="cv-note">%s</p>\n' % note) if note else ""
        groups.append(f"""        <div class="cv-group">
          <h3 class="cv-label">{label}</h3>
          <div>
          <ul class="cv-list">
{rows}
          </ul>
{note_html}          </div>
        </div>""")
    body = f"""  <div class="wrap">
    <section class="about-lead">
      <h1 class="about-page-title">About</h1>
      <p class="about-vision">{c['vision']}</p>
    </section>

    <section class="about-cols">
      <div class="story prose">
        <figure class="portrait-inline">
          <img src="/assets/images/jace-shim-portrait.jpg" alt="{c['forum_alt'][:0]}{'Portrait of Jace Shim' if lang == 'en' else '沈俊圭 肖像'}" width="1638" height="2048">
          <figcaption>{c['caption']}</figcaption>
        </figure>
{story}
      </div>

      <aside>
        <figure class="aside-figure is-portrait">
          <img src="/assets/images/jace-shim-portrait.jpg" alt="{'Portrait of Jace Shim' if lang == 'en' else '沈俊圭 肖像'}" width="1638" height="2048">
          <figcaption>{c['caption']}</figcaption>
        </figure>
        <figure class="aside-figure">
          <img src="/assets/images/mydaily-forum-20250709.jpg" alt="{c['forum_alt']}" width="640" height="427" loading="lazy">
          <figcaption>{c['forum_cap']}</figcaption>
        </figure>
      </aside>
    </section>

    <section class="sec" id="credentials">
      <div class="sec-head"><h2>{c['cred_h']}</h2></div>

      <div class="cv">
{chr(10).join(groups)}
      </div>
    </section>

    <section class="contact-block" id="contact" aria-labelledby="contact-title">
      <div class="contact-card">
        <p class="eyebrow">Contact</p>
        <h2 id="contact-title">{c['contact_h']}</h2>
        <p class="lede">{c['contact_p']}</p>
        <a class="contact-mail" href="mailto:junkyushim@gmail.com">junkyushim@gmail.com</a>
        <div class="contact-actions">
          <a class="btn btn-lg" href="{p['contact']}">{c['contact_btn']}</a>
        </div>
        <div class="contact-channels">
          <a href="https://www.linkedin.com/in/jaceshim/" target="_blank" rel="noopener">LinkedIn ↗</a>
          <a href="https://jaceshim.substack.com/" target="_blank" rel="noopener">Substack ↗</a>
          <a href="https://medium.com/@junkyushim" target="_blank" rel="noopener">Medium ↗</a>
          <a href="https://brunch.co.kr/@jaceshim" target="_blank" rel="noopener">Brunch ↗</a>
        </div>
      </div>
    </section>
  </div>"""
    jsonld = '<script type="application/ld+json">%s</script>\n' % json.dumps(
        {"@context": "https://schema.org", "@type": "AboutPage", "url": ORIGIN + p["about"],
         "inLanguage": HL[lang], "mainEntity": {"@type": "Person", "@id": ORIGIN + "/#jace-shim",
                                                "name": "Jace Shim", "alternateName": ["심준규", "沈俊圭"]}},
        ensure_ascii=False)
    return wrap(lang, "about", c["title"], c["desc"], body, jsonld=jsonld)


# ------------------------------------------------------------ frameworks ----
FW_STYLE = """<style>
.fw-lead{max-width:66ch;font-size:1.06rem;line-height:1.85;color:var(--ink-2)}
.fw-feature{display:grid;gap:.35rem;margin-top:1.1rem;padding:1.4rem 1.5rem;text-decoration:none;color:inherit;background:linear-gradient(160deg,var(--paper-tint) 0%,#fbfdff 100%);border:1px solid #e2eaf3;border-left:3px solid var(--accent);border-radius:10px;box-shadow:var(--shadow-soft);transition:border-color .2s var(--ease),box-shadow .25s var(--ease)}
.fw-feature:hover{border-color:#cfe2f0;box-shadow:0 2px 2px rgba(15,23,42,.03),0 22px 36px -30px rgba(15,23,42,.45)}
.fw-feature .badge{margin:0 0 .2rem;justify-self:start}
.fw-feature h3{margin:0;font-size:clamp(1.15rem,2vw,1.35rem);letter-spacing:-.03em}
.fw-feature .en{display:block;margin-top:.15rem;font-size:.8rem;font-weight:500;color:var(--muted-2);letter-spacing:0}
.fw-feature p{margin:.45rem 0 0;font-size:.95rem;line-height:1.78;color:var(--ink-2)}
.fw-feature .go{margin-top:.7rem;font-size:.86rem;font-weight:600;color:var(--accent)}
.fw-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin-top:.8rem}
.fw-grid a{display:block;padding:1rem 1.15rem 1.1rem;text-decoration:none;color:inherit;background:#fff;border:1px solid var(--rule-soft);border-top:3px solid var(--accent);border-radius:8px;box-shadow:0 1px 1px rgba(15,23,42,.02),0 16px 30px -30px rgba(15,23,42,.4);transition:transform .25s var(--ease),box-shadow .25s var(--ease),border-color .2s var(--ease)}
.fw-grid a:hover{transform:translateY(-2px);border-color:#cfe2f0;box-shadow:0 2px 2px rgba(15,23,42,.03),0 22px 36px -30px rgba(15,23,42,.45)}
.fw-grid h3{margin:0;font-size:1.02rem;display:flex;flex-wrap:wrap;align-items:baseline;gap:.45rem}
.fw-grid h3 .en{font-size:.76rem;font-weight:500;color:var(--muted-2);letter-spacing:0}
.fw-grid .q{margin:.35rem 0 0;font-size:.9rem;font-weight:600;line-height:1.6;color:var(--accent-dark)}
.fw-grid p{margin:.3rem 0 0;font-size:.9rem;line-height:1.72;color:var(--muted)}
.fw-grid .tag{margin-left:.1rem}
.fw-note{margin-top:1.4rem;font-size:.86rem;line-height:1.8;color:var(--muted)}
.fw-note a{font-weight:600}
@media(max-width:700px){.fw-grid{grid-template-columns:1fr}.fw-feature{padding:1.15rem 1.2rem}}
</style>
"""

FW_ZH = dict(
    title="框架 | 沈俊圭 — AI营销、稳定币与ESG战略模型",
    desc="沈俊圭提出的战略框架汇总：赢家通吃框架（WTA）与3C-AI、VRIO-D、STQP、E-E-A-T-C，稳定币信任向量，ESG的A²C²与答案洗白的定义与用法。",
    lead="市场规则改变时，我直接制定可用的标准。不主张唯一答案，而是针对不同领域的问题提出框架，并整理各自的定义与用法。",
    toc=[("AI 营销 · GEO", "#ai-marketing"), ("稳定币 · 数字货币", "#stablecoin"), ("ESG", "#esg"), ("全部列表", "#all")],
    ai=dict(h="AI 营销 · GEO",
            lead="处理顾客不再搜索、转而向AI提问的市场。在《Winner Takes the Answer》中提出四个模型，并给出把它们串成一个循环的整合框架。标准只有一个：缩小企业真实竞争力与AI答案所传达竞争力之间的差距，也就是引用差距。",
            feature=("整合框架", "赢家通吃框架（WTA）", "Winner Takes the Answer Framework",
                     "用3C-AI读竞争，用VRIO-D选要推出的资源，用STQP定要打的顾客问题，用E-E-A-T-C说明依据，测量之后再回到竞争。四个模型不是一次用完就结束的步骤，而是循环——这是这个框架的核心。",
                     "查看定义与循环结构 →", "/frameworks/wta.html"),
            cards=[("3C-AI", "", "AI介入之后，谁成为我们的竞争者？",
                    "在自身、顾客、竞争者之外加入AI作为信息中介。不把AI当作第四个竞争者，而把它看作筛选并传递信息的中介，这是出发点。", "/frameworks/3c-ai.html", "英文"),
                   ("VRIO-D", "", "我们的优势在顾客眼里看得见吗？",
                    "在价值、稀缺性、难以模仿性、组织之外加上可发现性。拥有好资源，与它被搜索、被验证，是两件不同的事。", "/frameworks/vrio-d.html", "英文"),
                   ("STQP", "", "在顾客的哪个问题上推出我们？",
                    "以细分、目标、问题映射、定位四个步骤，把品牌的优势与依据连到顾客的决策问题与适用条件上。", "/frameworks/stqp.html", "英文"),
                   ("E-E-A-T-C", "", "我们的说明被摘要之后，真实面貌还在吗？",
                    "在经验、专业性、权威性、可信性之外加上可引用性。即使段落被单独摘出用于AI答案，也让含义、条件与来源一起留存。", "/frameworks/e-e-a-t-c.html", "英文")]),
    stable=dict(h="稳定币 · 数字货币",
                lead="处理把支付绑定到条件与已验证结果上的问题。在《Target Money》与研究论文中提出无预缴入驻、条件支付的隐性成本、已验证减排的结算等模型。信任越贵的交易，以什么作为证据越是设计的核心。",
                cards=[("四大信任向量架构", "Four Vectors of Trust", "信任很贵的时候，把支付绑定到什么上？",
                        "把支付绑定到已验证证据的四种模型合为一套结构。适用于照护、碳、供应链等确认成本很高的领域。", "/stablecoin/four-vectors-of-trust.html", "英文"),
                       ("不信任税", "Tax of Distrust", "条件性支付给谁留下多少成本？",
                        "衡量核对、暂缓与再确认所产生的隐性成本，并按参与方分别计算的方法。说明好的条件设计为什么能降低成本。", "/stablecoin/tax-of-distrust.html", "英文"),
                       ("可携信誉", "Portable Reputation", "交易记录能否在没有抵押时也带来资金？",
                        "设计小供应商筹措营运资金时，把可验证的交易记录当作信誉来使用的条件。", "/stablecoin/portable-reputation-supplier-finance.html", "英文"),
                       ("已验证碳结算", "Verified Carbon Settlement", "为减排量定价时，必须控制什么？",
                        "把更正与重复主张的控制附加在已验证减排量上进行结算的模型。处理可以事后更正的支付结构。", "/stablecoin/verified-carbon-settlement.html", "英文")]),
    esg=dict(h="ESG",
             lead="处理让ESG信息在实际绩效与AI答案中都准确传达的条件。用模型整理验证制度应如何设计、企业ESG信息在生成式AI答案中如何被扭曲。",
             cards=[("A²C² 模型", "", "ESG信息在AI答案中也准确，需要什么？",
                     "依次检查真实性（Authenticity）、验证（Assurance）、一致性（Consistency）、时效性（Currency）四个条件。并延伸到32项来源审计。", "/esg/a2c2-model.html", "英文"),
                    ("答案洗白", "Answer-washing", "AI答案以什么方式动摇企业的ESG信息？",
                     "把与企业意图无关、在生成答案过程中产生的ESG信息扭曲分为六种类型，并提出检测流程。", "/esg/answer-washing.html", "英文"),
                    ("可持续性验证市场设计", "", "验证机构资格与证据复用应如何设计？",
                     "在ISSA 5000与AA1000并用的市场里，设计职业中立的登记与供应链证据的条件性复用。", "/esg/sustainability-assurance-korea.html", "英文")]),
    note="这一领域的研究以英文页面整理。完整的支付模型列表见研究页面。",
    all_h="全部列表",
    all_p="本页按领域介绍代表性框架。包含稳定币支付模型、ESG验证设计、论文与工作论文在内的完整列表与出处（DOI）整理在研究页面。",
    all_btn=("查看全部框架与论文 →", "/research/"),
    all_note="所有框架均由沈俊圭提出，各自以著作或研究论文为出处。附在各模型后的命题不是已验证的定律，而是要通过案例与研究继续检验的主张。",
    share="分享",
)


def fw_cards(cards):
    out = []
    for name, en, q, desc, href, tag in cards:
        en_html = (' <span class="en">%s</span>' % en) if en else ""
        tag_html = (' <span class="tag" lang="en">%s</span>' % tag) if tag else ""
        out.append(f"""  <a href="{href}">
    <h3>{name}{en_html}{tag_html}</h3>
    <p class="q">{q}</p>
    <p>{desc}</p>
  </a>""")
    return "\n".join(out)


def page_frameworks_zh():
    c = FW_ZH
    p = PATHS["zh"]
    toc = "".join('<a href="%s">%s</a>' % (h, l) for l, h in c["toc"])
    ai, st, es = c["ai"], c["stable"], c["esg"]
    badge, ftitle, fen, fdesc, fgo, fhref = ai["feature"]
    share_block = """<section class="share" aria-label="分享"><h2>分享</h2><div class="share-links">
<a href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Fjaceshim.com%2Fzh%2Fframeworks%2F" target="_blank" rel="noopener">LinkedIn</a>
<a href="https://www.facebook.com/sharer/sharer.php?u=https%3A%2F%2Fjaceshim.com%2Fzh%2Fframeworks%2F" target="_blank" rel="noopener">Facebook</a>
<a href="https://x.com/intent/post?url=https%3A%2F%2Fjaceshim.com%2Fzh%2Fframeworks%2F&amp;text=%E6%B2%88%E4%BF%8A%E5%9C%AD%E7%9A%84%E6%88%98%E7%95%A5%E6%A1%86%E6%9E%B6" target="_blank" rel="noopener">X</a>
<button type="button" data-url="https://jaceshim.com/zh/frameworks/" onclick="navigator.clipboard.writeText(this.dataset.url).then(function(){this.textContent='链接已复制'}).catch(function(){prompt('请复制链接',this.dataset.url)})">复制链接</button>
</div></section>"""
    body = f"""<div class="wrap page-head-wrap">
  <section class="page-head">
    <h1>Frameworks</h1>
    <p class="lead">{c['lead']}</p>
  </section>
</div>
<nav class="toc" aria-label="本页目录"><div class="wrap">{toc}</div></nav>
<div class="wrap">
<section id="ai-marketing" style="border-top:0"><h2>{ai['h']}</h2>
<p class="fw-lead">{ai['lead']}</p>

<a class="fw-feature" href="{fhref}">
  <span class="badge">{badge}</span>
  <h3>{ftitle}<span class="en">{fen}</span></h3>
  <p>{fdesc}</p>
  <span class="go">{fgo}</span>
</a>

<div class="fw-grid">
{fw_cards(ai['cards'])}
</div>
</section>

<section id="stablecoin"><h2>{st['h']}</h2>
<p class="fw-lead">{st['lead']}</p>
<div class="fw-grid">
{fw_cards(st['cards'])}
</div>
<p class="fw-note">{c['note']}</p>
</section>

<section id="esg"><h2>{es['h']}</h2>
<p class="fw-lead">{es['lead']}</p>
<div class="fw-grid">
{fw_cards(es['cards'])}
</div>
</section>

<section id="all"><h2>{c['all_h']}</h2>
<p>{c['all_p']}</p>
<p><a class="btn" href="{c['all_btn'][1]}">{c['all_btn'][0]}</a></p>
<p class="fw-note">{c['all_note']}</p></section>

{share_block}
</div>"""
    return wrap("zh", "frameworks", c["title"], c["desc"], body, style=FW_STYLE, pages_css=True)


# ---------------------------------------------------------------- essays ----
ESSAY_ZH = dict(
    title="随笔与专栏 | 沈俊圭 Jace Shim",
    desc="在概念成为一本书之前，它先是短文章。按主题整理的随笔、专栏与研究笔记。",
    lead="思考从短文章开始，成为概念，再成为一本书。这里收集了我读企业结构时写的文章，以及由此得名的概念。",
    items=[
        ("2026.12.11", "大东选择不减员、保住就业的限时四天工作制", "专栏 · 谷歌博客",
         "营收增长却进入紧急经营的公司，为什么缩短工作日——从人力资本的角度读这件事。",
         "https://jaceshim-insight.blogspot.com/2026/12/daedong-temporary-4day-workweek-2026.html", "韩文"),
        ("2026.12.10", "房地产不败神话结束了吗，资本该往哪里去", "专栏 · 谷歌博客",
         "资本停留在房地产的这段时间里，我们失去了什么，下一个去处又在哪里。",
         "https://jaceshim-insight.blogspot.com/2026/12/korea-real-estate-capital-allocation-2027.html", "韩文"),
        ("2026.12.08", "Seoul’s Digital Gatekeepers Have a New Enemy: Your AI Assistant", "英文随笔",
         "平台为什么阻止外部AI助理——与搜索广告的地租、Sidewalk与BlackBerry的失败相比较。",
         "/essays/seoul-digital-gatekeepers-ai-assistant.html", "英文"),
        ("2026.12.07", "答案洗白：生成式AI如何扭曲ESG信息", "概念 · 定义",
         "把与企业意图无关、在生成答案过程中出现的ESG信息偏离分为六种类型，并提出检测流程。",
         "/esg/answer-washing.html", "英文"),
        ("2026.12.07", "A²C² — AI答案中ESG信息的四个条件", "概念 · 模型",
         "真实性、验证、一致性、时效性。四个条件依次具备时，ESG信息在AI答案里也站得住。",
         "/esg/a2c2-model.html", "英文"),
        ("2026.11.30", "韩国可持续披露与第三方验证市场的制度设计", "研究笔记",
         "在披露义务化之前的市场里，如何设计验证机构的进入条件与证据复用。",
         "/esg/sustainability-assurance-korea-ko.html", "韩文"),
        ("", "不信任税", "概念 · 模型",
         "如何衡量条件性支付留给所有参与者的隐性成本。",
         "/stablecoin/tax-of-distrust.html", "英文"),
        ("", "四大信任向量 — 信任很贵时绑定支付的四种方式", "概念 · 模型",
         "《Target Money》提出的模型。比较把支付绑定到已验证证据的四条路径。",
         "/stablecoin/four-vectors-of-trust.html", "英文"),
        ("", "外生价值货币化 — 为原本没有价格的价值结算", "概念 · 模型",
         "把碳与生物多样性这类市场之外的价值验证为可支付的形式。",
         "/stablecoin/exogenous-value-monetization.html", "英文"),
        ("", "侧价值捕获代币经济学", "概念 · 模型",
         "把支付代币与承载收益的代币分开的设计，以及这种分离是否真的分担了风险。",
         "/stablecoin/side-value-catcher.html", "英文"),
        ("", "准备金—流通反馈模型", "概念 · 模型",
         "支付网络的需求如何传导到国债市场，其收益又如何反过来推动流通。",
         "/stablecoin/reserve-distribution-feedback-model.html", "英文"),
    ],
    note="新文章会先出现在 <a href=\"https://jaceshim-insight.blogspot.com/\" target=\"_blank\" rel=\"noopener\">INSIGHT B（谷歌博客）</a>、<a href=\"https://brunch.co.kr/@jaceshim\" target=\"_blank\" rel=\"noopener\">Brunch</a>、<a href=\"https://jaceshim.tistory.com\" target=\"_blank\" rel=\"noopener\">Tistory</a> 与 LinkedIn 通讯；英文文章另写在 <a href=\"https://jaceshim.substack.com\" target=\"_blank\" rel=\"noopener\">Substack</a> 与 <a href=\"https://medium.com/@junkyushim\" target=\"_blank\" rel=\"noopener\">Medium</a>。整理成概念的文章留在本站（多为英文）。",
    foot="关于文章的提问、引用或采访邀约，欢迎来信。",
    foot_link="联系我们 →",
)


def page_essays_zh():
    c = ESSAY_ZH
    p = PATHS["zh"]
    items = []
    for yr, title, kind, desc, href, langtag in c["items"]:
        items.append(f"""      <article class="pub two" data-cat="esg">
        <div class="yr">{yr}</div>
        <div>
          <h3><a href="{href}"{' target="_blank" rel="noopener"' if href.startswith('http') else ''}>{title}</a></h3>
          <p class="venue"><span class="kind">{kind}</span> · {desc} <span class="kind">({langtag})</span></p>
        </div>
      </article>""")
    body = f"""  <div class="wrap">
    <section class="page-head">
      <h1>Essays</h1>
      <p class="lead">{c['lead']}</p>
    </section>

    <div id="essays-list">
{chr(10).join(items)}
    </div>

    <p class="sec-note">{c['note']}</p>

    <div class="contact-line">
      <p>{c['foot']}</p>
      <a href="{p['contact']}">{c['foot_link']}</a>
    </div>
  </div>"""
    return wrap("zh", "essays", c["title"], c["desc"], body)


# --------------------------------------------------------------- contact ----
CONTACT = {
    "en": dict(
        title="Contact — consulting, speaking and teaching | Jace Shim",
        desc="For consulting, lectures and teaching, or media enquiries, write through the form or to junkyushim@gmail.com and I will reply after reviewing it.",
        lead="For consulting, lectures and teaching, or media enquiries, use the form below or write by email. I reply after reviewing each one.",
        name="Name", name_ph="Your name",
        org="Affiliation", org_ph="Company · institution · school",
        email="Email", email_ph="name@example.com",
        msg="Message", msg_ph="Tell me which of consulting, talks, workshops or media work this is about, with dates, audience and size, and I can reply faster.",
        send="Send message", note="It arrives directly at junkyushim@gmail.com.",
        direct="Direct",
        d1="If you would rather not use the form, write to this address. I read and reply.",
        d2="For a talk or an interview with a date, include it. One or two sentences on what you want to do together is enough.",
        d3="Company work can also go through <a href=\"https://tscbgroup.com/\" target=\"_blank\" rel=\"noopener\">tscbgroup.com</a>; it reaches the same place.",
        line="Beyond consulting and speaking, notes about books and writing come to the same address.",
        line_link="About the author →",
        subject="[jaceshim.com enquiry]",
    ),
    "zh": dict(
        title="联系 — 咨询、演讲与授课 | 沈俊圭 Jace Shim",
        desc="咨询、讲座与授课、媒体撰稿请联系下方表单或 junkyushim@gmail.com，确认后回复。",
        lead="咨询、讲座与授课、媒体撰稿，请使用下面的表单或邮件联系，确认后回复。",
        name="姓名", name_ph="姓名",
        org="所属", org_ph="公司 · 机构 · 学校",
        email="邮箱", email_ph="name@example.com",
        msg="咨询内容", msg_ph="请一并写明是咨询、演讲、工作坊还是媒体撰稿，以及时间、对象与规模，这样可以更快回复。",
        send="发送留言", note="将直接发送至 junkyushim@gmail.com。",
        direct="Direct",
        d1="不想用表单，可以直接写信到这个地址。我会阅读并回复。",
        d2="如果有具体日期的演讲或采访，请一并写明日期。比起长篇说明，用一两句话说明想一起做什么就足够。",
        d3="公司事务也可以通过 <a href=\"https://tscbgroup.com/\" target=\"_blank\" rel=\"noopener\">tscbgroup.com</a> 联系，会到达同一个地方。",
        line="除咨询与演讲之外，关于书与文章的话题也寄到同一个地址。",
        line_link="了解作者 →",
        subject="[jaceshim.com 咨询]",
    ),
}


def page_contact(lang):
    c = CONTACT[lang]
    p = PATHS[lang]
    body = f"""  <div class="wrap">
    <section class="page-head">
      <h1>Contact</h1>
      <p class="lead">{c['lead']}</p>
    </section>

    <section class="contact-grid">
      <form class="contact-form" id="contact-form" action="https://formsubmit.co/junkyushim@gmail.com" method="POST" novalidate>
        <input type="hidden" name="_subject" value="{c['subject']}">
        <input type="hidden" name="_template" value="table">
        <input type="hidden" name="_captcha" value="false">
        <input type="hidden" name="_next" value="{ORIGIN}{p['contact']}?sent=1">
        <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">

        <div class="form-grid">
          <div class="form-row">
            <div class="field">
              <label for="f-name">{c['name']}</label>
              <input id="f-name" name="name" type="text" placeholder="{c['name_ph']}" autocomplete="name" required>
            </div>
            <div class="field">
              <label for="f-affiliation">{c['org']}</label>
              <input id="f-affiliation" name="affiliation" type="text" placeholder="{c['org_ph']}" autocomplete="organization" required>
            </div>
          </div>
          <div class="field">
            <label for="f-email">{c['email']}</label>
            <input id="f-email" name="email" type="email" placeholder="{c['email_ph']}" autocomplete="email" required>
          </div>
          <div class="field">
            <label for="f-message">{c['msg']}</label>
            <textarea id="f-message" name="message" rows="6" placeholder="{c['msg_ph']}" required></textarea>
          </div>
        </div>

        <div class="form-foot">
          <button class="btn" type="submit">{c['send']}</button>
          <span class="form-note">{c['note']}</span>
        </div>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>

      <aside class="direct">
        <p class="lbl">{c['direct']}</p>
        <a class="mailto" href="mailto:junkyushim@gmail.com">junkyushim@gmail.com</a>
        <p>{c['d1']}</p>
        <p>{c['d2']}</p>
        <p>{c['d3']}</p>
        <div class="channels">
          <a href="https://www.linkedin.com/in/jaceshim/" target="_blank" rel="noopener">LinkedIn ↗</a>
          <a href="https://jaceshim.substack.com/" target="_blank" rel="noopener">Substack ↗</a>
          <a href="https://brunch.co.kr/@jaceshim" target="_blank" rel="noopener">Brunch ↗</a>
          <a href="https://t.me/insight_b_daily" target="_blank" rel="noopener">Telegram ↗</a>
        </div>
      </aside>
    </section>

    <div class="contact-line">
      <p>{c['line']}</p>
      <a href="{p['about']}">{c['line_link']}</a>
    </div>
  </div>"""
    return wrap(lang, "contact", c["title"], c["desc"], body)


# ------------------------------------------------------------------ main ----
FILES = {
    "en.html": lambda: page_home("en"),
    "en/about.html": lambda: page_about("en"),
    "en/books.html": lambda: page_books("en"),
    "en/papers/index.html": lambda: page_papers("en"),
    "en/contact.html": lambda: page_contact("en"),
    "zh/index.html": lambda: page_home("zh"),
    "zh/about.html": lambda: page_about("zh"),
    "zh/books.html": lambda: page_books("zh"),
    "zh/papers/index.html": lambda: page_papers("zh"),
    "zh/frameworks/index.html": page_frameworks_zh,
    "zh/essays/index.html": page_essays_zh,
    "zh/contact.html": lambda: page_contact("zh"),
}


def main():
    for rel, fn in FILES.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(fn(), encoding="utf-8")
        print("wrote", rel)


if __name__ == "__main__":
    main()
