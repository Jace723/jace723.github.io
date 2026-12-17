#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add WhatsApp and WeChat sharing to every page that offers sharing.

Pages that already carry a <section class="share"> get two more channels and an
inline QR code for their own URL. Pages named in MAIN_PAGES that have no share
bar get a compact one just above the footer.
"""
import re
from pathlib import Path

import qrcode
import qrcode.image.svg

from share_row import heading, row

ROOT = Path(__file__).resolve().parent.parent

EXTRA_SHARE = [
    "index.html", "en.html", "zh/index.html",
    "about.html", "en/about.html", "zh/about.html",
    "books.html", "en/books.html", "zh/books.html",
    "papers/index.html", "en/papers/index.html", "zh/papers/index.html",
    "essays/index.html", "essays/en.html",
]


def lang_of(text):
    m = re.search(r'<html[^>]*lang="([^"]+)"', text)
    code = (m.group(1) if m else "ko").lower()
    if code.startswith("zh"):
        return "zh"
    if code.startswith("ko"):
        return "ko"
    return "en"


def canonical_of(text):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', text)
    return m.group(1) if m else None


def title_of(text):
    m = re.search(r'<meta property="og:title" content="([^"]+)"', text)
    if m:
        return m.group(1)
    m = re.search(r"<title>([^<]+)</title>", text)
    return m.group(1).strip() if m else "Jace Shim"


def qr_svg(url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    svg = img.to_string().decode("utf-8")
    svg = re.sub(r'(<svg[^>]*?)\swidth="[^"]*"\sheight="[^"]*"', r"\1", svg, count=1)
    svg = re.sub(r"(<svg[^>]*?)>", r'\1 role="img" focusable="false">', svg, count=1)
    return svg


def channels(url, title, lang):
    """The six icon buttons of one page's share row (marks from brand_icons)."""
    return row(lang, url, title)


def add_script_tag(text):
    if "assets/share.js" in text:
        return text
    m = re.search(r'<script src="([^"]*/)?assets/site\.js"[^>]*></script>', text)
    prefix = m.group(1) if m else None
    if prefix is None:
        m2 = re.search(r'<script src="([^"]*?)assets/site\.js"', text)
        prefix = (m2.group(1) if m2 else "/")
    tag = '<script src="%sassets/share.js" defer></script>' % prefix
    return text.replace("</body>", tag + "\n</body>", 1)


def main():
    changed = []
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts or "browser" in p.parts:
            continue
        text = p.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in text:
            continue
        url = canonical_of(text)
        if not url:
            continue
        lang = lang_of(text)
        title = title_of(text)
        rel = p.relative_to(ROOT).as_posix()

        if 'class="share"' in text:
            if "data-wechat" in text:
                continue
            m = re.search(r'<section class="share".*?</section>', text, re.S)
            if not m:
                print("NO-SECTION", rel)
                continue
            block = m.group(0)
            head = re.search(r"<h2>(.*?)</h2>", block, re.S)
            new_block = (
                '<section class="share share-bar" aria-label="%s"><h2>%s</h2>\n%s\n'
                '<div class="share-qr" hidden aria-hidden="true">%s</div></section>'
            ) % (heading(lang), head.group(1) if head else heading(lang),
                 channels(url, title, lang), qr_svg(url))
            text = text.replace(block, new_block, 1)
            text = add_script_tag(text)
            p.write_text(text, encoding="utf-8")
            changed.append(rel)
            continue

        if rel in EXTRA_SHARE:
            block = (
                '<div class="wrap">\n<section class="share share-bar" aria-label="%s"><h2>%s</h2>\n'
                '%s\n<div class="share-qr" hidden aria-hidden="true">%s</div></section>\n</div>\n'
            ) % (heading(lang), heading(lang), channels(url, title, lang), qr_svg(url))
            idx = text.find('<footer class="site-foot">')
            if idx == -1:
                print("NO-FOOTER", rel)
                continue
            text = text[:idx] + block + text[idx:]
            text = add_script_tag(text)
            p.write_text(text, encoding="utf-8")
            changed.append(rel)

    print("pages updated:", len(changed))


if __name__ == "__main__":
    main()
