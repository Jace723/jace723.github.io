#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate sitemap.xml with the KR / EN / 中文 pages and their hreflang twins.

Run from the repository root:  python3 tools/build_sitemap.py
"""
from pathlib import Path

ORIGIN = "https://jaceshim.com"
LASTMOD = "2026-12-15"
HL = {"ko": "ko", "en": "en", "zh": "zh-Hans"}

SECTIONS = [
    ("home", {"ko": "/", "en": "/en.html", "zh": "/zh/"}),
    ("about", {"ko": "/about.html", "en": "/en/about.html", "zh": "/zh/about.html"}),
    ("books", {"ko": "/books.html", "en": "/en/books.html", "zh": "/zh/books.html"}),
    ("papers", {"ko": "/papers/", "en": "/en/papers/", "zh": "/zh/papers/"}),
    ("frameworks", {"ko": "/frameworks/ko.html", "en": "/frameworks/", "zh": "/zh/frameworks/"}),
    ("essays", {"ko": "/essays/", "en": "/essays/en.html", "zh": "/zh/essays/"}),
    ("contact", {"ko": "/contact.html", "en": "/en/contact.html", "zh": "/zh/contact.html"}),
]

DETAIL = [
    "/research/", "/research/ko.html", "/frameworks/wta.html", "/frameworks/3c-ai.html", "/frameworks/vrio-d.html",
    "/frameworks/stqp.html", "/frameworks/e-e-a-t-c.html", "/frameworks/wta-ko.html",
    "/frameworks/3c-ai-ko.html", "/frameworks/vrio-d-ko.html", "/frameworks/stqp-ko.html",
    "/frameworks/e-e-a-t-c-ko.html",
    "/esg/answer-washing.html", "/esg/a2c2-model.html",
    "/esg/sustainability-assurance-korea.html", "/esg/sustainability-assurance-korea-ko.html",
    "/stablecoin/", "/stablecoin/reserve-distribution-feedback-model.html",
    "/stablecoin/payment-network-control.html", "/stablecoin/programmable-vouchers.html",
    "/stablecoin/programmable-money-three-layers.html", "/stablecoin/agent-purpose-binding.html",
    "/stablecoin/freelance-milestone-settlement.html", "/stablecoin/tax-of-distrust.html",
    "/stablecoin/verified-carbon-settlement.html", "/stablecoin/portable-reputation-supplier-finance.html",
    "/stablecoin/deposit-free-merchant-entry.html", "/stablecoin/agentic-api-payments.html",
    "/stablecoin/metered-machine-settlement.html", "/stablecoin/oracle-payment-pauses.html",
    "/stablecoin/biodiversity-outcome-payments.html", "/stablecoin/two-tokens-risk-separation.html",
    "/stablecoin/care-cash-krwc.html", "/stablecoin/care-governance-token-govc.html",
    "/stablecoin/four-vectors-of-trust.html", "/stablecoin/exogenous-value-monetization.html",
    "/stablecoin/side-value-catcher.html",
    "/essays/seoul-digital-gatekeepers-ai-assistant.html",
    "/essays/ai-token-economy-analogy.html",
    "/essays/ai-agent-organization-2026.html",
    "/essays/stablecoin-corporate-treasury-2026.html",
    "/essays/seo-to-aeo-geo-marketing-2026.html",
    "/essays/esg-assurance-stamp-or-evidence-2026.html",
]


def main():
    rows = []
    for _, paths in SECTIONS:
        alts = "".join(
            '    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>\n' % (HL[c], ORIGIN, paths[c])
            for c in ("ko", "en", "zh"))
        alts += '    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>\n' % (ORIGIN, paths["ko"])
        for code in ("ko", "en", "zh"):
            rows.append(
                "  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n%s  </url>"
                % (ORIGIN, paths[code], LASTMOD, alts))
    for path in DETAIL:
        rows.append("  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>"
                    % (ORIGIN, path, LASTMOD))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
           '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "\n".join(rows) + "\n</urlset>\n")
    Path("sitemap.xml").write_text(xml, encoding="utf-8")
    print("sitemap.xml: %d urls" % (len(rows)))


if __name__ == "__main__":
    main()
