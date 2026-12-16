#!/usr/bin/env python3
"""Static checks for the jaceshim.com static site.

- every html file parses and its tags balance
- every local href/src target exists
- the shared header carries the agreed menu order on every page
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent.parent
ORDER = ["Home", "About", "Focus Areas", "Frameworks", "Books", "Papers", "Essays", "Contact"]
CHANNELS = ["LinkedIn", "Substack", "Medium", "Brunch", "Tistory", "Telegram"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


class Balance(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID or tag == "svg":
            return
        self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID or tag == "svg":
            return
        if not self.stack:
            self.errors.append("stray </%s> at %s" % (tag, self.getpos()))
            return
        while self.stack and self.stack[-1][0] != tag:
            open_tag, pos = self.stack.pop()
            self.errors.append("<%s> at %s never closed (saw </%s> at %s)" % (open_tag, pos, tag, self.getpos()))
        if self.stack:
            self.stack.pop()


def check_balance(path):
    text = path.read_text(encoding="utf-8")
    body = re.sub(r"<script\b.*?</script>", "", text, flags=re.S | re.I)
    body = re.sub(r"<style\b.*?</style>", "", body, flags=re.S | re.I)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    p = Balance()
    p.feed(body)
    p.close()
    errs = list(p.errors)
    for tag, pos in p.stack:
        errs.append("<%s> at %s never closed" % (tag, pos))
    return errs


LINK_RE = re.compile(r'(?:href|src)="([^"]+)"')


def check_links(path, text):
    missing = []
    for raw in LINK_RE.findall(text):
        if raw.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "#")):
            continue
        target = raw.split("#")[0].split("?")[0]
        if not target:
            continue
        if target.startswith("/"):
            dest = ROOT / unquote(target).lstrip("/")
        else:
            dest = (path.parent / unquote(target))
        if dest.is_dir():
            dest = dest / "index.html"
        if not dest.exists():
            missing.append(raw)
    return missing


def check_nav(text):
    m = re.search(r'<nav class="nav" id="site-nav"[^>]*>(.*?)</nav>', text, re.S)
    if not m:
        return ["no shared nav"]
    labels = re.findall(r'<a [^>]*>([^<]+)</a>', m.group(1))
    labels = [l.strip() for l in labels]
    if labels != ORDER:
        return ["nav order is %s" % labels]
    # the footer carries only the outside channels; the page list lives in the nav above
    fm = re.search(r'<nav class="foot-channels"[^>]*>(.*?)</nav>', text, re.S)
    if not fm:
        return ["no footer channels band"]
    flabels = [l.strip() for l in re.findall(r'<li><a [^>]*>([^<]+)</a></li>', fm.group(1))]
    if flabels != CHANNELS:
        return ["footer channels are %s" % flabels]
    return []


def main():
    files = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    problems = 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        for msg in check_balance(path)[:8]:
            print("TAG  %s: %s" % (rel, msg)); problems += 1
        for raw in check_links(path, text):
            print("LINK %s: %s" % (rel, raw)); problems += 1
        if 'http-equiv="refresh"' in text:
            continue
        for msg in check_nav(text):
            print("NAV  %s: %s" % (rel, msg)); problems += 1
    print("checked %d html files, %d problems" % (len(files), problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
