#!/usr/bin/env python3
"""Headless render checks: horizontal overflow, sticky header, visible language
switch, drawer behaviour — at 390 / 768 / 1280 px.

Usage: python3 tools/render_check.py [page ...]
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE") or "http://127.0.0.1:8765/"
DEFAULT_PAGES = ["index.html", "en.html", "about.html", "books.html", "papers/",
                 "essays/", "frameworks/ko.html", "frameworks/", "contact.html"]
WIDTHS = [390, 768, 1280]
SHOTS = Path("browser/site")


def check(page, url, width):
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(url, wait_until="load")
    page.wait_for_timeout(250)
    m = page.evaluate("""() => {
      const de = document.documentElement;
      const head = document.querySelector('.site-head');
      const nav = document.querySelector('.nav');
      const lang = document.querySelector('.lang');
      const brand = document.querySelector('.brand');
      const cs = getComputedStyle(head);
      const r = head.getBoundingClientRect();
      return {
        scrollWidth: de.scrollWidth, clientWidth: de.clientWidth,
        headPos: cs.position, headTop: Math.round(r.top), headH: Math.round(r.height),
        navDisplay: getComputedStyle(nav).display,
        langVisible: !!(lang && lang.offsetParent !== null && lang.getBoundingClientRect().width > 0),
        langRight: lang ? Math.round(lang.getBoundingClientRect().right) : null,
        brandLeft: brand ? Math.round(brand.getBoundingClientRect().left) : null,
        labels: [...document.querySelectorAll('.nav a')].map(a => a.textContent.trim()),
      };
    }""")
    page.evaluate("window.scrollTo(0, 1600)")
    page.wait_for_timeout(250)
    m["headTopAfterScroll"] = page.evaluate(
        "Math.round(document.querySelector('.site-head').getBoundingClientRect().top)")
    m["overflow"] = page.evaluate("""() => {
        const clipped = (el) => {
          for (let p = el.parentElement; p; p = p.parentElement) {
            const cs = getComputedStyle(p);
            if (/(auto|scroll|hidden|clip)/.test(cs.overflowX)) return true;
          }
          return false;
        };
        const bad = [];
        document.querySelectorAll('body *').forEach(el => {
          const r = el.getBoundingClientRect();
          if (r.width > 0 && (r.right > document.documentElement.clientWidth + 1 || r.left < -1)) {
            const cs = getComputedStyle(el);
            if (cs.position === 'fixed' || cs.position === 'absolute') return;
            if (clipped(el)) return;
            bad.push((el.tagName + '.' + (el.className || '')).slice(0, 60) + ' right=' + Math.round(r.right));
          }
        });
        return bad.slice(0, 6);
    }""")
    page.evaluate("window.scrollTo(0, 0)")
    return m


def main():
    pages = sys.argv[1:] or DEFAULT_PAGES
    SHOTS.mkdir(parents=True, exist_ok=True)
    problems = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        ctx = browser.new_context()
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        for rel in pages:
            for width in WIDTHS:
                url = BASE + rel
                m = check(page, url, width)
                tag = "%-22s %4dpx" % (rel, width)
                flags = []
                if m["scrollWidth"] > m["clientWidth"] + 1:
                    flags.append("H-OVERFLOW %d>%d" % (m["scrollWidth"], m["clientWidth"]))
                if m["headPos"] != "sticky":
                    flags.append("header not sticky (%s)" % m["headPos"])
                if m["headTopAfterScroll"] != 0:
                    flags.append("header moved on scroll (top=%s)" % m["headTopAfterScroll"])
                if not m["langVisible"]:
                    flags.append("lang switch hidden")
                if width <= 700 and m["navDisplay"] != "none":
                    flags.append("drawer open by default")
                if width > 700 and m["navDisplay"] == "none":
                    flags.append("desktop nav hidden")
                if m["overflow"]:
                    flags.append("overflow: %s" % m["overflow"])
                if m["labels"][:7] != ["Home", "About", "Frameworks", "Books", "Papers", "Essays", "Contact"]:
                    flags.append("nav order %s" % m["labels"])
                problems += len(flags)
                print("%s  head=%dpx lang=%s%s %s" % (
                    tag, m["headH"], "on" if m["langVisible"] else "OFF",
                    "" if not flags else "  <-- " + "; ".join(flags),
                    ""))
                if width in (390, 1280):
                    page.screenshot(path=str(SHOTS / ("%s-%d-top.png" % (rel.replace('/', '_').strip('_'), width))))
                    page.evaluate("window.scrollTo(0, 1200)")
                    page.wait_for_timeout(200)
                    page.screenshot(path=str(SHOTS / ("%s-%d-scrolled.png" % (rel.replace('/', '_').strip('_'), width))))
                    page.evaluate("window.scrollTo(0, 0)")
        if errors:
            print("CONSOLE ERRORS:", errors[:10])
            problems += 1
        browser.close()
    print("problems:", problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
