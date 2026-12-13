#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point the navigation and footer of the existing English pages at the English
pages (/en.html, /en/about.html, /frameworks/, /en/books.html, /en/papers/,
/essays/en.html, /en/contact.html) instead of the Korean ones.

Run from the repository root:  python3 tools/rebuild_nav_en.py
"""
import re
from pathlib import Path

EN = {"home": "/en.html", "about": "/en/about.html", "frameworks": "/frameworks/",
       "books": "/en/books.html", "papers": "/en/papers/", "essays": "/essays/en.html",
       "contact": "/en/contact.html"}
NAV = [("Home", "home"), ("About", "about"), ("Frameworks", "frameworks"), ("Books", "books"),
       ("Papers", "papers"), ("Essays", "essays"), ("Contact", "contact")]


def section_of(rel: str) -> str:
    s = rel.replace("\\", "/")
    if s in ("en.html",):
        return "home"
    if s.startswith("en/"):
        if s.endswith("about.html"):
            return "about"
        if s.endswith("books.html"):
            return "books"
        if s.endswith("contact.html"):
            return "contact"
        if s.startswith("en/papers"):
            return "papers"
        return "home"
    if s.startswith("frameworks/"):
        return "frameworks"
    if s.startswith("essays/"):
        return "essays"
    if s.startswith(("research/", "stablecoin/", "esg/")):
        return "papers" if s.startswith("esg/") else "papers"
    return "papers"


NAV_RE = re.compile(r'<nav class="nav" id="site-nav"[^>]*>.*?</nav>', re.S)
FOOT_RE = re.compile(r'(<p class="foot-label" id="foot-pages">Pages</p>\s*<ul class="foot-list">\n)(.*?)(\s*</ul>)', re.S)
RES_RE = re.compile(r'(<p class="foot-label" id="foot-focus">Focus areas</p>\s*<ul class="foot-list">\n)(.*?)(\s*</ul>)', re.S)


def main():
    changed = []
    for path in sorted(Path(".").rglob("*.html")):
        if any(p in (".git", "browser", "tools") for p in path.parts):
            continue
        src = path.read_text(encoding="utf-8")
        if not re.search(r'<html[^>]*lang="en"', src):
            continue
        rel = str(path).replace("\\", "/")
        sec = section_of(rel)
        orig = src

        nav = "\n".join('      <a href="%s"%s>%s</a>' % (
            EN[k], ' aria-current="page"' if k == sec else "", label) for label, k in NAV)
        src = NAV_RE.sub('<nav class="nav" id="site-nav" aria-label="Main menu">\n%s\n    </nav>' % nav,
                         src, count=1)

        pages = "\n".join('          <li><a href="%s">%s</a></li>' % (EN[k], label)
                          for label, k in NAV)
        src = FOOT_RE.sub(lambda m: m.group(1) + pages + m.group(3), src, count=1)

        research = ("          <li><a href=\"/research/#esg\">ESG</a></li>\n"
                    "          <li><a href=\"/stablecoin/\">Stablecoin</a></li>\n"
                    "          <li><a href=\"/research/#ai-marketing\">AI Marketing</a></li>\n"
                    "          <li><a href=\"/research/#business-model-innovation\">Business Models</a></li>")
        src = RES_RE.sub(lambda m: m.group(1) + research + m.group(3), src, count=1)

        src = src.replace('<a class="brand" href="../en.html">', '<a class="brand" href="/en.html">')
        src = src.replace('<a class="brand" href="en.html">', '<a class="brand" href="/en.html">')
        src = src.replace('aria-label="주 메뉴"', 'aria-label="Main menu"')
        src = src.replace('aria-label="메뉴 열기"', 'aria-label="Open menu"')
        src = src.replace('>본문으로 건너뛰기<', '>Skip to content<')
        src = src.replace('<span>심준규 · 경영학자, 컨설턴트</span>',
                          '<span>Business scholar and consultant</span>')
        src = src.replace('컨설팅 · 강연 · 연구 문의 <a href="mailto:junkyushim@gmail.com">',
                          'Consulting · speaking · research <a href="mailto:junkyushim@gmail.com">')

        if src != orig:
            path.write_text(src, encoding="utf-8")
            changed.append(rel)
    print("rewrote nav on %d English pages" % len(changed))
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
