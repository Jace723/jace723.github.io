#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Browser verification for jaceshim.com.

- renders every page at 390px and 1280px: horizontal overflow, JS errors
- clicks every filter tab on the Papers / Books / Essays pages and checks that
  the visible item count actually changes
- requests every internal link found on the site and reports non-200 answers

Usage (local server on 8765):  python3 tools/verify_browser.py
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
ROOT = Path(__file__).resolve().parent.parent
WIDTHS = (390, 1280)

MAIN = ["/", "/about.html", "/books.html", "/papers/", "/frameworks/ko.html", "/essays/",
        "/contact.html", "/en.html", "/en/about.html", "/en/books.html", "/en/papers/",
        "/en/contact.html", "/zh/", "/zh/about.html", "/zh/books.html", "/zh/papers/",
        "/zh/frameworks/", "/zh/essays/", "/zh/contact.html", "/research/", "/frameworks/",
        "/essays/en.html", "/stablecoin/", "/esg/answer-washing.html",
        "/frameworks/3c-ai.html", "/frameworks/3c-ai-ko.html"]

FILTER_PAGES = ["/papers/", "/books.html", "/essays/", "/en/papers/", "/en/books.html",
                "/zh/papers/", "/zh/books.html"]


def pages_on_disk():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        if any(x in (".git", "browser", "tools") for x in p.parts):
            continue
        if "http-equiv=\"refresh\"" in p.read_text(encoding="utf-8"):
            continue
        rel = "/" + str(p.relative_to(ROOT)).replace("\\", "/")
        rel = rel.replace("/index.html", "/")
        out.append(rel)
    return out


def main():
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        page.on("console", lambda m: errs.append("console: %s" % m.text) if m.type == "error" else None)

        # --- render every page at both widths
        for rel in pages_on_disk():
            for w in WIDTHS:
                page.set_viewport_size({"width": w, "height": 900})
                errs.clear()
                resp = page.goto(BASE + rel.lstrip("/"), wait_until="load")
                page.wait_for_timeout(120)
                if resp is None or resp.status != 200:
                    problems.append("%s %dpx -> HTTP %s" % (rel, w, resp.status if resp else "none"))
                    continue
                m = page.evaluate("""() => {
                  const de = document.documentElement;
                  const bad = [];
                  document.querySelectorAll('body *').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && (r.right > de.clientWidth + 1 || r.left < -1)) {
                      const cs = getComputedStyle(el);
                      if (cs.position === 'fixed' || cs.position === 'absolute') return;
                      for (let q = el.parentElement; q; q = q.parentElement) {
                        if (/(auto|scroll|hidden|clip)/.test(getComputedStyle(q).overflowX)) return;
                      }
                      bad.push((el.tagName + '.' + (el.className || '')).slice(0, 40));
                    }
                  });
                  const lang = document.querySelector('.lang');
                  const links = lang ? [...lang.querySelectorAll('a')].map(a => a.getAttribute('href')) : [];
                  return {sw: de.scrollWidth, cw: de.clientWidth, bad: bad.slice(0, 4), links};
                }""")
                if m["sw"] > m["cw"] + 1:
                    problems.append("%s %dpx overflow %d>%d %s" % (rel, w, m["sw"], m["cw"], m["bad"]))
                if len(m["links"]) != 3:
                    problems.append("%s %dpx language switch has %d links" % (rel, w, len(m["links"])))
                if errs:
                    problems.append("%s %dpx JS %s" % (rel, w, errs[:3]))

        # --- filters
        for rel in FILTER_PAGES:
            for w in (390, 1280):
                page.set_viewport_size({"width": w, "height": 900})
                page.goto(BASE + rel.lstrip("/"), wait_until="load")
                page.wait_for_timeout(200)
                scope = page.evaluate("""() => {
                  const bar = document.querySelector('[data-filters]');
                  return bar ? bar.getAttribute('data-filters') : null;
                }""")
                if not scope:
                    problems.append("%s: no filter bar" % rel)
                    continue
                total = page.evaluate("(s) => document.querySelectorAll(s + ' [data-cat]').length", scope)
                seen = {}
                keys = page.evaluate("""() => [...document.querySelectorAll('.filter')].map(b => b.getAttribute('data-filter'))""")
                for key in keys:
                    page.click('.filter[data-filter="%s"]' % key)
                    page.wait_for_timeout(120)
                    vis = page.evaluate(
                        "(s) => [...document.querySelectorAll(s + ' [data-cat]')].filter(e => e.offsetParent !== null).length",
                        scope)
                    seen[key] = vis
                    if key != "all" and vis == total:
                        problems.append("%s %dpx filter %s did not change the list (%d/%d)"
                                        % (rel, w, key, vis, total))
                if seen.get("all") != total:
                    problems.append("%s %dpx 'all' shows %s of %d" % (rel, w, seen.get("all"), total))
                if not any(v < total for k, v in seen.items() if k != "all"):
                    problems.append("%s %dpx no filter narrows the list" % rel)

        # --- internal links
        seen = set()
        for rel in pages_on_disk():
            page.goto(BASE + rel.lstrip("/"), wait_until="load")
            hrefs = page.evaluate("""() => [...document.querySelectorAll('a[href]')].map(a => a.href)""")
            for h in hrefs:
                u = urlparse(h)
                if u.netloc not in ("127.0.0.1:8765",):
                    continue
                target = u.path + (("?" + u.query) if u.query else "")
                if target in seen:
                    continue
                seen.add(target)
                r = page.request.get(BASE.rstrip("/") + target)
                if r.status >= 400:
                    problems.append("link %s (from %s) -> %d" % (target, rel, r.status))
        print("internal links checked:", len(seen))
        browser.close()

    for p_ in problems:
        print("PROBLEM", p_)
    print("problems:", len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
