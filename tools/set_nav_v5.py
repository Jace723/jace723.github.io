#!/usr/bin/env python3
"""Give every page one navigation: Home · About · Focus Areas · Frameworks ·
Books · Papers · Essays · Contact, with the right hrefs per language (KR uses
relative paths, EN and 中文 use absolute ones) and the same list in the footer.

Run from the repository root:  python3 tools/set_nav_v5.py
"""
import re
from pathlib import Path

NAV = {
    "ko": [
        ("Home", "index.html"),
        ("About", "about.html"),
        ("Focus Areas", "research/ko.html"),
        ("Frameworks", "frameworks/ko.html"),
        ("Books", "books.html"),
        ("Papers", "papers/"),
        ("Essays", "essays/"),
        ("Contact", "contact.html"),
    ],
    "en": [
        ("Home", "/en.html"),
        ("About", "/en/about.html"),
        ("Focus Areas", "/research/"),
        ("Frameworks", "/frameworks/"),
        ("Books", "/en/books.html"),
        ("Papers", "/en/papers/"),
        ("Essays", "/essays/en.html"),
        ("Contact", "/en/contact.html"),
    ],
    "zh": [
        ("Home", "/zh/"),
        ("About", "/zh/about.html"),
        ("Focus Areas", "/zh/research/"),
        ("Frameworks", "/zh/frameworks/"),
        ("Books", "/zh/books.html"),
        ("Papers", "/zh/papers/"),
        ("Essays", "/zh/essays/"),
        ("Contact", "/zh/contact.html"),
    ],
}

HEADER_RE = re.compile(r'(<nav class="nav" id="site-nav"[^>]*>)(.*?)(</nav>)', re.S)
FOOT_RE = re.compile(
    r'(<p class="foot-label" id="foot-pages">Pages</p>\s*<ul class="foot-list">\n)(.*?)(\s*</ul>)', re.S)
CURRENT_RE = re.compile(r'aria-current="page"')


def lang_of(src):
    m = re.search(r'<html lang="([^"]+)"', src)
    if not m:
        return None
    lang = m.group(1).lower()
    if lang.startswith("ko"):
        return "ko"
    if lang.startswith("zh"):
        return "zh"
    if lang.startswith("en"):
        return "en"
    return None


def page_path(rel):
    parts = rel.parts
    path = "/" + "/".join(parts)
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    return path


def target_path(lang, href):
    if lang == "ko":
        path = "/" + href
        if path.endswith("/index.html"):
            path = path[: -len("index.html")]
        return path
    return href


def prefix_for(rel):
    return "../" * (len(rel.parts) - 1)


def href_for(lang, href, prefix):
    if lang == "ko":
        return prefix + href
    return href


def build_nav(lang, prefix, current):
    lines = ['<nav class="nav" id="site-nav" aria-label="%s">' % {
        "ko": "주 메뉴", "en": "Main menu", "zh": "主菜单"}[lang]]
    for name, href in NAV[lang]:
        attrs = 'href="%s"' % href_for(lang, href, prefix)
        if target_path(lang, href) == current:
            attrs += ' aria-current="page"'
        lines.append("      <a %s>%s</a>" % (attrs, name))
    lines.append("    </nav>")
    return "\n".join(lines)


def build_foot(lang, prefix, current):
    out = []
    for name, href in NAV[lang]:
        out.append('          <li><a href="%s">%s</a></li>' % (href_for(lang, href, prefix), name))
    return "\n".join(out)


def process(path):
    src = path.read_text(encoding="utf-8")
    rel = path.relative_to(Path("."))
    lang = lang_of(src)
    if not lang:
        return None
    m = HEADER_RE.search(src)
    if not m:
        return None
    prefix = prefix_for(rel)
    current = page_path(rel)

    new_src = src[: m.start()] + build_nav(lang, prefix, current) + src[m.end():]

    fm = FOOT_RE.search(new_src)
    if fm:
        new_src = new_src[: fm.start()] + fm.group(1) + build_foot(lang, prefix, current) + fm.group(3) + new_src[fm.end():]

    if new_src == src:
        return None
    return src, new_src


def main():
    files = sorted(p for p in Path(".").rglob("*.html") if ".git" not in p.parts)
    changed, skipped = [], []
    for path in files:
        res = process(path)
        if res is None:
            skipped.append(str(path))
            continue
        path.write_text(res[1], encoding="utf-8")
        changed.append(str(path))
    print("rewrote %d files" % len(changed))
    for c in changed:
        print("  ", c)
    print("unchanged %d" % len(skipped))


if __name__ == "__main__":
    main()
