#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unify the footer's middle block as FOCUS AREAS (ESG · Stablecoin · AI Marketing ·
Business Models) on every page, replacing the old "Research / Research & frameworks"
group that clashed with the Frameworks and Papers menu categories.

Run from the repository root: python3 tools/unify_focus_footer.py
"""
import re
from pathlib import Path

BLOCK_RE = re.compile(
    r'<nav class="foot-group" aria-labelledby="foot-research">\s*'
    r'<p class="foot-label" id="foot-research">.*?</p>\s*'
    r'<ul class="foot-list">(.*?)</ul>\s*</nav>', re.S)

ITEMS = [
    ("ESG", "research/#esg"),
    ("Stablecoin", "stablecoin/"),
    ("AI Marketing", "research/#ai-marketing"),
    ("Business Models", "research/#business-model-innovation"),
]


def block(prefix):
    lis = "\n".join('          <li><a href="%s%s">%s</a></li>' % (prefix, url, label)
                    for label, url in ITEMS)
    return ('<nav class="foot-group" aria-labelledby="foot-focus">\n'
            '        <p class="foot-label" id="foot-focus">Focus areas</p>\n'
            '        <ul class="foot-list">\n'
            f'{lis}\n'
            '        </ul>\n'
            '      </nav>')


def main():
    changed = 0
    for path in sorted(Path(".").rglob("*.html")):
        if any(p in (".git", "browser", "tools") for p in path.parts):
            continue
        src = path.read_text(encoding="utf-8")
        m = BLOCK_RE.search(src)
        if not m:
            print("  no focus block:", path)
            continue
        first = re.search(r'href="([^"]*)"', m.group(1))
        href = first.group(1) if first else "/"
        if href.startswith("./"):
            prefix = "./"
        elif href.startswith("../"):
            prefix = "../"
        else:
            prefix = "/"
        src = src[:m.start()] + block(prefix) + src[m.end():]
        path.write_text(src, encoding="utf-8")
        changed += 1
    print(f"rewrote the focus-area footer on {changed} pages")


if __name__ == "__main__":
    main()
