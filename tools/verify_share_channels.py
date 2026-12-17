#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that every page carries the icon share row and the marked channel band.

Run from the repository root: python3 tools/verify_share_channels.py
"""
import re
import sys
from pathlib import Path

PAGES = [p for p in sorted(Path(".").rglob("*.html"))
         if not any(x in (".git", "browser", "tools") for x in p.parts)]

SHARE = re.compile(r'<section class="share.*?</section>', re.S)
FOOT = re.compile(r'<nav class="foot-channels".*?</nav>', re.S)
CHANNELS = ["LinkedIn", "Substack", "Medium", "Brunch", "Tistory", "Blogger", "Telegram"]
SHARE_KEYS = ["linkedin", "facebook", "x", "whatsapp", "wechat", "link"]


def main():
    problems = []
    share_pages = foot_pages = 0
    for path in PAGES:
        text = path.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in text:
            continue
        for block in SHARE.findall(text):
            share_pages += 1
            if block.count('class="share-btn') != 6:
                problems.append("%s: %d share buttons" % (path, block.count('class="share-btn')))
            for key in SHARE_KEYS:
                if key == "link":
                    if 'data-copy' not in block:
                        problems.append("%s: no copy button" % path)
                elif 'aria-label' not in block:
                    problems.append("%s: share buttons without labels" % path)
                if 'onclick=' in block:
                    problems.append("%s: inline onclick left in share row" % path)
            row = re.search(r'<div class="share-links">.*?</div>', block, re.S)
            row_html = row.group(0) if row else ""
            if row_html.count("<svg") != 6:
                problems.append("%s: %d share icons" % (path, row_html.count("<svg")))
            if 'aria-label="' not in block or 'title="' not in block:
                problems.append("%s: share buttons without aria-label/title" % path)
            if 'class="share-qr"' not in block:
                problems.append("%s: share QR card lost" % path)
        for nav in FOOT.findall(text):
            foot_pages += 1
            items = re.findall(r"<li>.*?</li>", nav, re.S)
            names = [re.sub(r"<[^>]+>", "", re.sub(r"<svg.*?</svg>", "", i, flags=re.S)).strip()
                     for i in items]
            if names != CHANNELS:
                problems.append("%s: channels %r" % (path, names))
            if nav.count('class="foot-ico') != len(CHANNELS):
                problems.append("%s: %d channel marks" % (path, nav.count('class="foot-ico')))
            if 'target="_blank" rel="noopener"' not in nav:
                problems.append("%s: channel links without target/rel" % path)
        if 'class="share' in text and "assets/share.js" not in text:
            problems.append("%s: share row without share.js" % path)
        if "site.css" in text and "?v=" not in text:
            problems.append("%s: css without a cache version" % path)

    print("pages with a share row: %d, with the channel band: %d" % (share_pages, foot_pages))
    if problems:
        print("PROBLEMS (%d):" % len(problems))
        for p in problems:
            print(" -", p)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
