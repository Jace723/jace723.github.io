#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Replace the three-column footer (Pages · Focus areas · Channels) with a single
CHANNELS band that carries a one-line editorial lead, on every page.

The sticky top navigation already lists the pages and the focus areas, so the
footer keeps only what the menu does not: the outside channels.

Run from the repository root: python3 tools/slim_footer.py
"""
import re
from pathlib import Path

LEAD = {
    "kr": "다양한 채널에서 변화하는 세상에 대한 생각을 접해 보실 수 있습니다.",
    "en": "Follow ongoing perspectives on a changing world across these channels.",
    "zh": "欢迎通过以下渠道关注关于时代变化的思考与观察。",
}

FREE = re.compile(r'<footer class="site-foot">.*?</footer>', re.S)
TOP = re.compile(r'<div class="foot-top">(.*?)</div>\s*', re.S)
CH = re.compile(r'<p class="foot-label" id="foot-channels">Channels</p>\s*'
                r'<ul class="foot-list">(.*?)</ul>', re.S)
LI = re.compile(r'<li><a class="ext" href="([^"]+)">([^<]+)</a></li>')
LEGAL = re.compile(r'<p class="foot-legal">(.*?)</p>', re.S)


def lang_of(foot: str) -> str:
    if "심준규 · 경영학자" in foot:
        return "kr"
    if "沈俊圭 · 经营学者" in foot:
        return "zh"
    if "Business scholar and consultant" in foot:
        return "en"
    raise SystemExit("unknown footer language: %r" % foot[:200])


def render(foot: str) -> str:
    lang = lang_of(foot)
    top = TOP.search(foot)
    ch = CH.search(foot)
    legal = LEGAL.search(foot)
    if not (top and ch and legal):
        raise SystemExit("footer block not recognised")
    links = LI.findall(ch.group(1))
    if len(links) != 6:
        raise SystemExit("channels list is not the six channels: %r" % (links,))
    lis = "\n".join('        <li><a class="ext" href="%s">%s</a></li>' % (u, n) for u, n in links)
    top_html = top.group(1).strip("\n")
    return (
        '<footer class="site-foot">\n'
        '  <div class="wrap">\n'
        '    <div class="foot-top">\n'
        f'{top_html.rstrip()}\n'
        '    </div>\n'
        '    <nav class="foot-channels" aria-labelledby="foot-channels">\n'
        '      <div class="foot-channels-lead">\n'
        '        <p class="foot-label" id="foot-channels">Channels</p>\n'
        f'        <p class="foot-lead">{LEAD[lang]}</p>\n'
        '      </div>\n'
        '      <ul class="foot-links">\n'
        f'{lis}\n'
        '      </ul>\n'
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
