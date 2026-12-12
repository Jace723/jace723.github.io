#!/usr/bin/env python3
"""Rewrite the site header (sticky single bar, unified menu order, KR/EN in the
top bar on mobile too) and reorder the footer "Pages" group, on every page.

Run from the repository root:  python3 tools/rebuild_nav.py
"""
import re
import sys
from pathlib import Path

ORDER = ["Home", "About", "Frameworks", "Books", "Papers", "Essays", "Contact"]

HEADER_RE = re.compile(r'<header class="site-head">.*?</header>', re.S)
NAV_RE = re.compile(r'<nav class="nav" id="site-nav"[^>]*>(.*?)</nav>', re.S)
ANCHOR_RE = re.compile(r'<a\s+([^>]*?)>([^<]*)</a>')
ATTR_RE = re.compile(r'([a-zA-Z-]+)="([^"]*)"')


def anchors(block):
    out = []
    for attrs, text in ANCHOR_RE.findall(block):
        d = dict(ATTR_RE.findall(attrs))
        out.append((text.strip(), d))
    return out


def build_header(header):
    brand = re.search(r'<a class="brand" href="([^"]*)">Jace Shim</a>', header)
    nav = NAV_RE.search(header)
    lang_span = re.search(r'<span class="lang">(.*?)</span>\s*$', nav.group(1), re.S)
    if not (brand and nav and lang_span):
        raise ValueError("unparsed header")

    nav_items = {}
    for text, d in anchors(nav.group(1)):
        if text in ORDER:
            nav_items[text] = d
    missing = [k for k in ORDER if k not in nav_items]
    if missing:
        raise ValueError("missing nav items: %s" % missing)

    lang = lang_span.group(1).strip()

    lines = ['<header class="site-head">', '  <div class="headbar">']
    lines.append('    <a class="brand" href="%s">Jace Shim</a>' % brand.group(1))
    lines.append('    <nav class="nav" id="site-nav" aria-label="주 메뉴">')
    for name in ORDER:
        d = nav_items[name]
        attrs = 'href="%s"' % d["href"]
        if d.get("aria-current"):
            attrs += ' aria-current="%s"' % d["aria-current"]
        lines.append('      <a %s>%s</a>' % (attrs, name))
    lines.append('    </nav>')
    lines.append('    <div class="head-tools">')
    lines.append('      <span class="lang">%s</span>' % lang)
    lines.append('      <button class="nav-toggle" type="button" aria-expanded="false" '
                 'aria-controls="site-nav" aria-label="메뉴 열기">')
    lines.append('        <span class="nav-toggle-bars" aria-hidden="true"><i></i><i></i><i></i></span>')
    lines.append('      </button>')
    lines.append('    </div>')
    lines.append('  </div>')
    lines.append('</header>')
    return "\n".join(lines)


FOOT_RE = re.compile(r'(<p class="foot-label" id="foot-pages">Pages</p>\s*<ul class="foot-list">\n)(.*?)(\s*</ul>)', re.S)
LI_RE = re.compile(r'\s*<li><a href="([^"]*)">([^<]*)</a></li>')


def build_footer(footer):
    items = {label: href for href, label in LI_RE.findall(footer)}
    missing = [k for k in ORDER if k not in items]
    if missing:
        raise ValueError("missing footer pages: %s" % missing)
    body = "\n".join('          <li><a href="%s">%s</a></li>' % (items[k], k) for k in ORDER)
    return body


def process(path):
    src = path.read_text(encoding="utf-8")
    orig = src

    m = HEADER_RE.search(src)
    if not m:
        return None
    src = src[:m.start()] + build_header(m.group(0)) + src[m.end():]

    fm = FOOT_RE.search(src)
    if not fm:
        raise ValueError("footer pages not found")
    src = src[:fm.start()] + fm.group(1) + build_footer(fm.group(2)) + fm.group(3) + src[fm.end():]

    return orig, src


def main():
    root = Path(".")
    files = sorted(p for p in root.rglob("*.html") if ".git" not in p.parts)
    changed = []
    for path in files:
        try:
            res = process(path)
        except ValueError as exc:
            print("SKIP %s: %s" % (path, exc))
            continue
        if res is None:
            print("SKIP %s: no shared header" % path)
            continue
        orig, new = res
        if new != orig:
            path.write_text(new, encoding="utf-8")
            changed.append(str(path))
    print("rewrote %d files" % len(changed))
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
