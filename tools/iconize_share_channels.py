#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn the share row and the footer CHANNELS band into icon links, on every page.

The share row keeps each page's own share URLs and its WeChat QR card; only the
button faces change (a brand mark instead of a word), with aria-label/title for
the words and a small tooltip for the copy confirmation. The footer gains the
Google Blogger channel and a mark in front of each channel name.

Run from the repository root: python3 tools/iconize_share_channels.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_icons import svg  # noqa: E402
from share_row import LABELS as SHARE, btn_copy, btn_link, btn_wechat  # noqa: E402

BLOGGER = ("https://jaceshim-insight.blogspot.com/", "Blogger")

CHANNEL_ICON = {
    "LinkedIn": "linkedin", "Substack": "substack", "Medium": "medium", "Brunch": "brunch",
    "Tistory": "tistory", "Blogger": "blogger", "Telegram": "telegram",
}

SECTION = re.compile(r'<section class="share[^"]*"[^>]*>.*?</section>', re.S)
FOOT_LIST = re.compile(r'<ul class="foot-links">.*?</ul>', re.S)
FOOT_ITEM = re.compile(r'<li><a [^>]*href="([^"]+)"[^>]*>(.*?)</a></li>', re.S)


def lang_of(text):
    m = re.search(r'<html[^>]*\blang="([^"]+)"', text)
    code = (m.group(1) if m else "ko").lower()
    if code.startswith("zh"):
        return "zh"
    if code.startswith("ko"):
        return "ko"
    return "en"


def href(inner, needle):
    m = re.search(r'<a href="([^"]*%s[^"]*)"' % needle, inner)
    return m.group(1) if m else None


def build_share(block, lang):
    if 'class="share-btn"' in block:
        return block
    open_tag = re.match(r'<section[^>]*>', block).group(0)
    inner = block[len(open_tag):-len("</section>")]
    h2 = re.search(r"<h2>(.*?)</h2>", inner, re.S)
    qr = re.search(r'<div class="share-qr".*?</div>', inner, re.S)
    wechat = re.search(r'<button[^>]*data-wechat[^>]*data-url="([^"]+)"', inner)
    copy = re.search(r'<button[^>]*data-url="([^"]+)"', inner)
    url = (wechat or copy).group(1) if (wechat or copy) else ""
    strings = SHARE[lang]

    items = []
    for key, needle in (("linkedin", "linkedin.com/sharing"),
                        ("facebook", "facebook.com/sharer"),
                        ("x", "x.com/intent/post")):
        link = href(inner, needle)
        if link:
            items.append(btn_link(key, link, strings[key]))
    wa = href(inner, "wa.me/")
    if wa:
        items.append(btn_link("whatsapp", wa, strings["whatsapp"]))
    if wechat:
        items.append(btn_wechat(url, strings["wechat"]))
    if copy:
        items.append(btn_copy(url, strings["link"]))

    row = "\n".join(items)
    head = "<h2>%s</h2>" % h2.group(1) if h2 else ""
    qr_html = "\n" + qr.group(0) if qr else ""
    return "%s%s\n<div class=\"share-links\">\n%s\n</div>%s</section>" % (
        open_tag, head, row, qr_html)


def build_footer(ul):
    if 'class="foot-ico"' in ul or "blogspot" in ul:
        return ul
    items = []
    for url, name in FOOT_ITEM.findall(ul):
        label = re.sub(r"<[^>]+>", "", name)
        label = re.sub(r"\s*↗\s*$", "", label).strip()
        items.append((url, label))
    if not items:
        return ul
    if not any(label == "Blogger" for _, label in items):
        at = next((i for i, (_, label) in enumerate(items) if label == "Tistory"), len(items) - 1)
        items.insert(at + 1, BLOGGER)

    lines = []
    for url, label in items:
        mark = svg(CHANNEL_ICON.get(label, "link"), cls="foot-ico")
        lines.append('        <li><a href="%s" target="_blank" rel="noopener">%s<span>%s</span></a></li>'
                     % (url, mark, label))
    return '<ul class="foot-links">\n%s\n      </ul>' % "\n".join(lines)


def main():
    root = Path(".")
    pages = shares = foots = 0
    for path in sorted(root.rglob("*.html")):
        if any(p in (".git", "browser", "tools") for p in path.parts):
            continue
        src = path.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in src:
            continue
        lang = lang_of(src)
        new, n_share = SECTION.subn(lambda m: build_share(m.group(0), lang), src)
        new, n_foot = FOOT_LIST.subn(lambda m: build_footer(m.group(0)), new)
        if new != src:
            path.write_text(new, encoding="utf-8")
            pages += 1
            shares += n_share
            foots += n_foot
    print("pages rewritten:", pages, "share rows:", shares, "footers:", foots)


if __name__ == "__main__":
    main()
