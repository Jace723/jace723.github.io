#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Screenshots + overflow check for the About rewrite and the FOCUS AREAS footer.

Usage: python3 tools/shot_review.py   (expects a local server on 8321)
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8321/"
ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "browser" / "site"
PAGES = [("/about.html", "about"), ("/en/about.html", "en-about"), ("/zh/about.html", "zh-about"),
         ("/index.html", "index"), ("/en.html", "en-home"), ("/zh/", "zh-home"),
         ("/research/", "focus-areas"), ("/papers/", "papers"), ("/frameworks/ko.html", "frameworks")]
WIDTHS = [(390, 844), (1280, 900), (1600, 1000)]


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    problems = []
    errs = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(device_scale_factor=2)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)))
        for rel, name in PAGES:
            for w, h in WIDTHS:
                page.set_viewport_size({"width": w, "height": h})
                page.goto(BASE + rel.lstrip("/"), wait_until="load")
                page.wait_for_timeout(350)
                over = page.evaluate("""() => {
                  const de = document.documentElement;
                  const bad = [];
                  document.querySelectorAll('main *, footer *').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && (r.right > de.clientWidth + 1 || r.left < -1))
                      bad.push((el.className || el.tagName) + ':' + Math.round(r.left) + '..' + Math.round(r.right));
                  });
                  return {sw: de.scrollWidth, cw: de.clientWidth, bad: bad.slice(0, 6)};
                }""")
                if over["sw"] > over["cw"] + 1 or over["bad"]:
                    problems.append((name, w, over))
                if w != 1600:
                    page.screenshot(path=str(SHOTS / f"rv-{name}-{w}-top.png"))
                    page.screenshot(path=str(SHOTS / f"rv-{name}-{w}-full.png"), full_page=True)
                    foot = page.query_selector(".site-foot")
                    if foot:
                        foot.screenshot(path=str(SHOTS / f"rv-{name}-{w}-footer.png"))
                print(f"{name} {w}px scrollW={over['sw']} clientW={over['cw']} bad={len(over['bad'])}")
        browser.close()
    print("PROBLEMS:", problems if problems else "none")
    print("JS ERRORS:", errs if errs else "none")


if __name__ == "__main__":
    main()
