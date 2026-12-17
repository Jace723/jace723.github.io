#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local preview shots of the share bar and the footer band.

Usage: python3 tools/shot_share_footer.py OUTDIR [BASE]
(default BASE serves the repository on 127.0.0.1:8331)
"""
import functools
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "browser/share-footer")
PORT = 8331

PAGES = [("/index.html", "kr-home"), ("/en.html", "en-home"), ("/zh/", "zh-home"),
         ("/about.html", "kr-about"), ("/en/about.html", "en-about"), ("/zh/about.html", "zh-about"),
         ("/essays/", "essays"), ("/research/ko.html", "research-ko"),
         ("/frameworks/ko.html", "framework-ko"), ("/stablecoin/index.html", "stablecoin")]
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
                page.wait_for_timeout(250)
                over = page.evaluate("() => ({sw: document.documentElement.scrollWidth,"
                                     " cw: document.documentElement.clientWidth})")
                bad = over["sw"] > over["cw"] + 1
                tag = f"{name}-{w}"
                share = page.query_selector("section.share")
                if share:
                    share.scroll_into_view_if_needed()
                    page.wait_for_timeout(120)
                    share.screenshot(path=str(OUT / f"share-{tag}.png"))
                foot = page.query_selector(".site-foot")
                if foot:
                    foot.scroll_into_view_if_needed()
                    page.wait_for_timeout(120)
                    foot.screenshot(path=str(OUT / f"footer-{tag}.png"))
                print(tag, "overflow" if bad else "ok", over)
            ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
