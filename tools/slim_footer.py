#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the site footer as one CHANNELS band that carries the lead line and a
row of marked channel links, on every page.

The sticky top navigation already lists the pages and the focus areas, so the
footer keeps only what the menu does not: the outside channels, each with its
platform mark in front of the name. Google Blogger is part of the band.

Run from the repository root: python3 tools/slim_footer.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_icons import svg  # noqa: E402

LEAD = {
    "kr": "심준규의 칼럼과 에세이 등 다양한 글을 각 채널에서 접하실 수 있습니다.",
    "en": "Read Jace Shim's columns, essays, and notes across each of his writing channels.",
    "zh": "可在以下各平台阅读沈俊圭撰写的专栏、随笔与研究笔记等各类文章。",
}

CHANNELS = [
    ("https://www.linkedin.com/in/jaceshim/", "LinkedIn", "linkedin"),
    ("https://jaceshim.substack.com/", "Substack", "substack"),
    ("https://medium.com/@junkyushim", "Medium", "medium"),
    ("https://brunch.co.kr/@jaceshim", "Brunch", "brunch"),
    ("https://jaceshim.tistory.com", "Tistory", "tistory"),
    ("https://jaceshim-insight.blogspot.com/", "Blogger", "blogger"),
    ("https://t.me/insight_b_daily", "Telegram", "telegram"),
]

FREE = re.compile(r'<footer class="site-foot">.*?</footer>', re.S)
TOP = re.compile(r'<div class="foot-top">(.*?)</div>\s*', re.S)
CH = re.compile(r'<p class="foot-label" id="foot-channels">Channels</p>\s*'
                r'<p class="foot-lead">.*?</p>\s*<ul class="foot-links">(.*?)</ul>', re.S)
LI = re.compile(r'<li><a [^>]*href="([^"]+)"[^>]*>(.*?)</a></li>', re.S)
LEGAL = re.compile(r'<p class="foot-legal">(.*?)</p>', re.S)


def lang_of(foot):
    if "심준규 · 경영학자" in foot:
        return "kr"
    if "沈俊圭 · 经营学者" in foot:
        return "zh"
    if "Business scholar and consultant" in foot:
        return "en"
    raise SystemExit("unknown footer language: %r" % foot[:200])


def link_list():
    lines = ['        <li><a href="%s" target="_blank" rel="noopener">%s<span>%s</span></a></li>'
             % (url, svg(icon, cls="foot-ico"), name) for url, name, icon in CHANNELS]
    return '<ul class="foot-links">\n%s\n      </ul>' % "\n".join(lines)


def render(foot):
    lang = lang_of(foot)
    top = TOP.search(foot)
    ch = CH.search(foot)
    legal = LEGAL.search(foot)
    if not (top and ch and legal):
        raise SystemExit("footer block not recognised")
    seen = [name for _, name in ((u, re.sub(r"<[^>]+>", "", n)) for u, n in LI.findall(ch.group(1)))]
    if not seen:
        raise SystemExit("channels list is empty")
    top_html = top.group(1).strip("\n")
    return (
        '<footer class="site-foot">\n'
        '  <div class="wrap">\n'
        '    <div class="foot-top">\n'
        f'{top_html.rstrip()}\n'
        '    </div>\n'
        '    <nav class="foot-channels" aria-labelledby="foot-channels">\n'
        '      <p class="foot-label" id="foot-channels">Channels</p>\n'
        f'      <p class="foot-lead">{LEAD[lang]}</p>\n'
        f'      {link_list()}\n'
        '    </nav>\n'
        f'    <p class="foot-legal">{legal.group(1)}</p>\n'
        '  </div>\n'
        '</footer>'
    )


def main():
    changed = skipped = 0
    for path in sorted(Path(".").rglob("*.html")):
        if any(p in (".git", "browser", "tools") for p in path.parts):
            continue
        src = path.read_text(encoding="utf-8")
        if '<footer class="site-foot">' not in src:
            skipped += 1
            print("NO FOOTER", path)
            continue
        new, n = FREE.subn(lambda m: render(m.group(0)), src)
        if n != 1:
            raise SystemExit("%s: %d footers" % (path, n))
        if new != src:
            path.write_text(new, encoding="utf-8")
            changed += 1
    print("rewritten", changed, "without footer", skipped)


if __name__ == "__main__":
    main()
