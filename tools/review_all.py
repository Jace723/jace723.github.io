#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Screenshot + layout/anchor review for every category page at 390 and 1280 px.

Serves the site on 127.0.0.1:8799 in-process, then for each page and width:
 - horizontal overflow check
 - broken local links / missing anchors check
 - console errors
 - full-page screenshot into browser/site/review/
Usage: LD_LIBRARY_PATH=... python3 tools/review_all.py
"""
import http.server
import socketserver
import threading
from pathlib import Path
from urllib.parse import urlparse, unquote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8799
SHOTS = ROOT / "browser" / "site" / "review"
PAGES = [
    ("index.html", "home-kr"),
    ("about.html", "about-kr"),
    ("books.html", "books-kr"),
    ("papers/", "papers-kr"),
    ("essays/", "essays-kr"),
    ("frameworks/ko.html", "frameworks-kr"),
    ("contact.html", "contact-kr"),
    ("research/", "focus-en"),
    ("stablecoin/", "stablecoin-en"),
    ("en.html", "home-en"),
    ("en/about.html", "about-en"),
    ("en/books.html", "books-en"),
    ("en/papers/", "papers-en"),
    ("en/contact.html", "contact-en"),
    ("zh/index.html", "home-zh"),
    ("zh/about.html", "about-zh"),
    ("zh/books.html", "books-zh"),
    ("zh/papers/index.html", "papers-zh"),
    ("zh/frameworks/index.html", "frameworks-zh"),
    ("zh/contact.html", "contact-zh"),
]
WIDTHS = [390, 1280]


def serve():
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(ROOT), **k)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    httpd = serve()
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path, name in PAGES:
            for width in WIDTHS:
                page = browser.new_page(viewport={"width": width, "height": 900})
                errs = []
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.goto(f"http://127.0.0.1:{PORT}/{path}", wait_until="load")
                page.wait_for_timeout(350)
                info = page.evaluate(
                    """() => {
                    const de = document.documentElement;
                    const over = de.scrollWidth - de.clientWidth;
                    const bad = [];
                    document.querySelectorAll('a[href]').forEach(a => {
                      const h = a.getAttribute('href');
                      if (!h || h.startsWith('http') || h.startsWith('mailto') || h.startsWith('#') || h.startsWith('javascript')) return;
                      const u = new URL(h, location.href);
                      if (u.origin !== location.origin) return;
                      bad.push(u.pathname);
                    });
                    const wide = [...document.querySelectorAll('body *')].filter(el => {
                      const r = el.getBoundingClientRect();
                      return r.width > de.clientWidth + 1 && getComputedStyle(el).position !== 'fixed';
                    }).slice(0,4).map(el => el.tagName + '.' + (el.className||'').toString().split(' ')[0]);
                    return {over, wide, links: [...new Set(bad)]};
                  }"""
                )
                if info["over"] > 1:
                    problems.append(f"{path} @{width}: horizontal overflow {info['over']}px {info['wide']}")
                # local link targets exist on disk
                for lp in info["links"]:
                    rel = unquote(lp.lstrip("/"))
                    target = ROOT / (rel if rel else "index.html")
                    if rel.endswith("/") or target.is_dir():
                        target = target / "index.html"
                    if not target.exists():
                        problems.append(f"{path} @{width}: broken link {lp}")
                # in-page anchors resolve
                missing = page.evaluate(
                    """() => [...document.querySelectorAll('a[href^="#"]')]
                      .map(a => a.getAttribute('href').slice(1))
                      .filter(id => id && !document.getElementById(id))"""
                )
                if missing:
                    problems.append(f"{path} @{width}: missing anchor {missing}")
                if errs:
                    problems.append(f"{path} @{width}: console {errs[:3]}")
                if width == 390:
                    page.screenshot(path=str(SHOTS / f"{name}-390.png"), full_page=True)
                else:
                    page.screenshot(path=str(SHOTS / f"{name}-1280.png"))
                if path == "index.html" and width == 1280:
                    page.screenshot(path=str(SHOTS / "home-fold-1280.png"))
                if path == "index.html" and width == 390:
                    page.screenshot(path=str(SHOTS / "home-fold-390.png"))
                page.close()
        browser.close()
    httpd.shutdown()
    print("problems:", len(problems))
    for x in problems:
        print(" -", x)


if __name__ == "__main__":
    main()
