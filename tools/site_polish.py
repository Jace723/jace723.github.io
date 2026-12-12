#!/usr/bin/env python3
"""Site-wide polish pass for jaceshim.com.

- rewrites the header language switch to KR · EN · 中文 on every page
- rewrites the <head> hreflang alternates to the same three languages
- simplifies the footer copyright to the name only (per language)
- removes the GLG advisory line from About
- makes the page title (h1) of the Korean section pages English

Run from the repository root:  python3 tools/site_polish.py
"""
import re
from pathlib import Path

ORIGIN = "https://jaceshim.com"

NAMES = {
    "ko": "심준규 (Jace Shim)",
    "en": "Jace Shim",
    "zh": "沈俊圭 (Jace Shim)",
}

# section -> {lang: root-absolute url}
SECTIONS = {
    "home": {"ko": "/", "en": "/en.html", "zh": "/zh/"},
    "about": {"ko": "/about.html", "en": "/en/about.html", "zh": "/zh/about.html"},
    "books": {"ko": "/books.html", "en": "/en/books.html", "zh": "/zh/books.html"},
    "papers": {"ko": "/papers/", "en": "/en/papers/", "zh": "/zh/papers/"},
    "frameworks": {"ko": "/frameworks/ko.html", "en": "/frameworks/", "zh": "/zh/frameworks/"},
    "essays": {"ko": "/essays/", "en": "/essays/en.html", "zh": "/zh/essays/"},
    "contact": {"ko": "/contact.html", "en": "/en/contact.html", "zh": "/zh/contact.html"},
    "research": {"ko": "/papers/", "en": "/research/", "zh": "/zh/papers/"},
}

LANG_LABEL = {"ko": "KR", "en": "EN", "zh": "中文"}
LANG_TAG = {"ko": "ko", "en": "en", "zh": "zh-Hans"}


def page_url(rel: Path) -> str:
    s = str(rel).replace("\\", "/")
    if s.endswith("index.html"):
        s = s[: -len("index.html")]
    return "/" + s


def section_of(rel: Path, lang: str):
    s = str(rel).replace("\\", "/")
    if s in ("en.html",):
        return "home"
    if s.startswith("en/"):
        return {"index.html": "home"}.get(s[3:], {
            "about.html": "about", "books.html": "books", "contact.html": "contact",
        }.get(s[3:], "papers" if s[3:].startswith("papers") else "home"))
    if s.startswith("zh/"):
        rest = s[3:]
        if rest.startswith("index.html"):
            return "home"
        for name, sec in (("about", "about"), ("books", "books"), ("papers", "papers"),
                          ("frameworks", "frameworks"), ("essays", "essays"),
                          ("contact", "contact")):
            if rest.startswith(name):
                return sec
        return "home"
    if s.startswith("frameworks/"):
        return "frameworks"
    if s.startswith("essays/"):
        return "essays"
    if s.startswith(("research/", "stablecoin/", "esg/")):
        return "research"
    if s.startswith("papers/"):
        return "papers"
    if s in ("index.html",):
        return "home"
    if s.startswith("about"):
        return "about"
    if s.startswith("books"):
        return "books"
    if s.startswith("contact"):
        return "contact"
    return "home"


LANG_RE = re.compile(r'<span class="lang">.*?</span>\s*(?=<button class="nav-toggle")', re.S)


def build_lang(lang, urls, current):
    parts = []
    for code in ("ko", "en", "zh"):
        attrs = 'href="%s" hreflang="%s" lang="%s"' % (urls[code], LANG_TAG[code], LANG_TAG[code])
        if code == current:
            attrs += ' aria-current="true"'
        parts.append('<a %s>%s</a>' % (attrs, LANG_LABEL[code]))
    return '<span class="lang">' + '<span class="sep">·</span>'.join(parts) + "</span>\n      "


ALT_RE = re.compile(r'[ \t]*<link rel="alternate" hreflang="[^"]*"[^>]*>\s*\n?')


def process(rel: Path):
    path = rel
    src = path.read_text(encoding="utf-8")
    orig = src

    m = re.search(r'<html[^>]*lang="([^"]+)"', src)
    lang = (m.group(1) if m else "ko")[:2]
    if lang not in ("ko", "en", "zh"):
        lang = "en" if src.count('lang="en"') else "ko"

    sec = section_of(rel, lang)
    urls = dict(SECTIONS[sec])
    urls[lang] = page_url(rel)

    # 1. header switch
    new = LANG_RE.sub(lambda _: build_lang(lang, urls, lang), src, count=1)
    if new == src and 'class="lang"' in src:
        print("WARN lang switch not replaced:", rel)
    src = new

    # 2. head alternates
    src = ALT_RE.sub("", src)
    lines = []
    for code in ("ko", "en", "zh"):
        lines.append('<link rel="alternate" hreflang="%s" href="%s%s">' % (
            LANG_TAG[code], ORIGIN, urls[code]))
    xdef = urls["en"] if sec == "research" else urls["ko"]
    lines.append('<link rel="alternate" hreflang="x-default" href="%s%s">' % (ORIGIN, xdef))
    block = "\n".join(lines) + "\n"
    if re.search(r'<link rel="canonical" href="[^"]*">\s*\n', src):
        src = re.sub(r'(<link rel="canonical" href="[^"]*">\s*\n)', lambda m: m.group(1) + block,
                     src, count=1)
    else:
        src = src.replace("</head>", block + "</head>", 1)

    # 3. footer copyright
    src = re.sub(r'<p class="foot-legal">.*?</p>',
                 '<p class="foot-legal">© 2026 %s</p>' % NAMES[lang], src, count=1)

    # 4. GLG advisory line
    src = re.sub(r'\s*<li class="cv-item"><span class="cv-role">GLG 자문위원</span>'
                 r'<span class="cv-meta">[^<]*</span></li>', "", src)

    if str(rel) == "frameworks/ko.html":
        src = src.replace("<h1>프레임워크</h1>", "<h1>Frameworks</h1>", 1)

    if src != orig:
        path.write_text(src, encoding="utf-8")
        return True
    return False


def main():
    root = Path(".")
    changed = []
    for p in sorted(root.rglob("*.html")):
        if any(part in (".git", "browser", "tools") for part in p.parts):
            continue
        if process(p):
            changed.append(str(p))
    print("polished %d pages" % len(changed))
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
