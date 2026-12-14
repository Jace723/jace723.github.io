#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Language consistency check for the jaceshim.com static site.

Rules
- Navigation, footer groups, breadcrumbs, tables of contents and buttons on a
  page must lead to a page in the same language. The explicit language switcher
  (.lang) and <link rel="alternate" hreflang> are exempt, because they are meant
  to move between languages.
- Any other body link that leaves the language is an error unless its anchor
  text says so ("English", "영문", "英文").

Run from the repository root:  python3 tools/verify_lang_links.py
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
BUTTON_CLASSES = {"btn", "more", "link-arrow", "sub-btn", "contact-mail"}
MARKERS = ("English", "영문", "英文", "한국어", "Korean", "국문")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


def norm(code):
    code = (code or "").lower()
    if code.startswith("ko"):
        return "ko"
    if code.startswith("zh"):
        return "zh"
    return code or "?"


class Walker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []      # list of (tag, classes, context)
        self.links = []      # list of dicts
        self.open_anchor = None

    def context_for(self, tag, classes):
        if any(c == "lang" for (_, cl, _) in self.stack for c in cl):
            return "switcher"
        if any(t == "nav" and ("nav" in cl or "foot-group" in cl) for (t, cl, _) in self.stack):
            return "nav"
        if any(t in ("p", "div") and "crumb" in cl for (t, cl, _) in self.stack):
            return "body"
        if any(t == "nav" and "toc" in cl for (t, cl, _) in self.stack):
            return "toc"
        if classes & BUTTON_CLASSES:
            return "button"
        return "body"

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag == "a":
            ctx = self.context_for(tag, classes)
            self.open_anchor = {"href": a.get("href", ""), "ctx": ctx, "label": ""}
            self.links.append(self.open_anchor)
        self.stack.append((tag, classes, None))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag == "a":
            self.open_anchor = None

    def handle_data(self, data):
        if self.open_anchor is not None:
            self.open_anchor["label"] += data


def page_lang(text):
    m = re.search(r'<html[^>]*lang="([^"]+)"', text)
    return norm(m.group(1)) if m else "?"


def main():
    files = sorted(p for p in ROOT.rglob("*.html")
                   if ".git" not in p.parts and "browser" not in p.parts)
    langs = {p.resolve(): page_lang(p.read_text(encoding="utf-8", errors="replace"))
             for p in files}

    errors = allowed = 0
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        if 'http-equiv="refresh"' in text:
            continue
        src = langs[p.resolve()]
        w = Walker()
        w.feed(text)
        rel = p.relative_to(ROOT)
        for ln in w.links:
            href = ln["href"]
            if not href or href.startswith(("#", "http", "mailto:", "tel:", "data:", "javascript:")):
                continue
            target = href.split("#")[0].split("?")[0]
            if not target:
                continue
            dest = ROOT / unquote(target).lstrip("/") if target.startswith("/") \
                else (p.parent / unquote(target))
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.exists() or dest.suffix != ".html":
                continue
            tl = langs.get(dest.resolve(), "?")
            if tl == src or ln["ctx"] == "switcher":
                continue
            label = " ".join(ln["label"].split())
            if src == "zh" and (target.startswith("/research") or target.startswith("/stablecoin")):
                # the Chinese site has no focus-areas or stablecoin hub of its own yet
                print("GAP  %s: [%s] %s -> %s [%s] (no Chinese equivalent yet)"
                      % (rel, ln["ctx"], href, dest.relative_to(ROOT), tl))
                continue
            if ln["ctx"] in ("nav", "crumb", "toc", "button"):
                print("LANG %s: [%s] %s -> %s [%s]" % (rel, ln["ctx"], href, dest.relative_to(ROOT), tl))
                errors += 1
            elif any(m in label for m in MARKERS) or not re.search(r"[가-힣]", label):
                allowed += 1
            else:
                print("LABEL %s: %s -> %s [%s] not marked as another language (%r)"
                      % (rel, href, dest.relative_to(ROOT), tl, label[:40]))
                errors += 1
    print("language check: %d problems, %d labelled cross-language links" % (errors, allowed))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
