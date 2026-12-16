#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local preview: serve the repo and shoot footers (desktop/mobile) plus the
research/ko.html 프레임워크와 논문 section.  Usage: python3 tools/shot_footer.py OUTDIR [BASE]
"""
import functools
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "browser/footer")
PORT = 8321

PAGES = [("/index.html", "kr-home"), ("/en.html", "en-home"), ("/zh/", "zh-home"),
         ("/books.html", "books"), ("/essays/", "essays"),
         ("/research/ko.html", "research-ko"), ("/frameworks/3c-ai.html", "framework-en"),
         ("/zh/about.html", "zh-about")]
WIDTHS = [(1440, 900), (390, 844)]


def serve():
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    serve()
    base = f"http://127.0.0.1:{PORT}"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in WIDTHS:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
            page = ctx.new_page()
            for rel, name in PAGES:
                page.goto(base + rel, wait_until="load")
                page.wait_for_timeout(300)
                over = page.evaluate("() => ({sw: document.documentElement.scrollWidth,"
                                     " cw: document.documentElement.clientWidth})")
                bad = over["sw"] > over["cw"] + 1
                foot = page.query_selector(".site-foot")
                tag = f"{name}-{w}"
                if foot:
                    foot.screenshot(path=str(OUT / f"footer-{tag}.png"))
                page.screenshot(path=str(OUT / f"full-{tag}.png"), full_page=True)
                if rel == "/research/ko.html":
                    sec = page.query_selector("#how")
                    if sec:
                        sec.screenshot(path=str(OUT / f"how-{tag}.png"))
                print(tag, "overflow" if bad else "ok", over)
            ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
