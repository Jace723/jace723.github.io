#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The share row: six icon buttons for one page, and the words behind them.

Both the page builder (add_share_channels) and the re-icon pass
(iconize_share_channels) render the row through this module, so a share button
is written the same way wherever it is made.

Each button carries its brand mark, an aria-label and a title for the words; the
copy button also carries the small chip that confirms the copy. share.js reads
the labels by page language.
"""
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_icons import svg  # noqa: E402

LABELS = {
    "ko": {
        "heading": "공유하기",
        "linkedin": "LinkedIn에 공유", "facebook": "Facebook에 공유", "x": "X에 공유",
        "whatsapp": "WhatsApp으로 공유", "wechat": "WeChat으로 공유", "link": "링크 복사",
    },
    "en": {
        "heading": "Share",
        "linkedin": "Share on LinkedIn", "facebook": "Share on Facebook", "x": "Share on X",
        "whatsapp": "Share on WhatsApp", "wechat": "Share on WeChat", "link": "Copy link",
    },
    "zh": {
        "heading": "分享",
        "linkedin": "分享到 LinkedIn", "facebook": "分享到 Facebook", "x": "分享到 X",
        "whatsapp": "分享到 WhatsApp", "wechat": "在微信中分享", "link": "复制链接",
    },
}


def heading(lang):
    return LABELS[lang]["heading"]


def btn_link(icon, url, label):
    return ('<a class="share-btn" href="%s" target="_blank" rel="noopener"'
            ' aria-label="%s" title="%s">%s</a>' % (url, label, label, svg(icon)))


def btn_wechat(url, label):
    return ('<button type="button" class="share-btn" data-wechat data-url="%s"'
            ' aria-label="%s" title="%s">%s</button>'
            % (url, label, label, svg("wechat")))


def btn_copy(url, label):
    return ('<button type="button" class="share-btn share-copy" data-copy data-url="%s"'
            ' aria-label="%s" title="%s">%s<span class="share-tip" role="status"'
            ' aria-live="polite"></span></button>'
            % (url, label, label, svg("link")))


def share_urls(url, title):
    """The three address-based channels a page shares through."""
    return {
        "linkedin": "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe=""),
        "facebook": "https://www.facebook.com/sharer/sharer.php?u=" + quote(url, safe=""),
        "x": "https://x.com/intent/post?url=%s&amp;text=%s" % (quote(url, safe=""), quote(title, safe="")),
        "whatsapp": "https://wa.me/?text=" + quote(title + " " + url, safe=""),
    }


def row(lang, url, title):
    """The whole <div class="share-links"> row for a page that has no share row yet."""
    labels = LABELS[lang]
    urls = share_urls(url, title)
    buttons = [btn_link(k, urls[k], labels[k]) for k in ("linkedin", "facebook", "x", "whatsapp")]
    buttons.append(btn_wechat(url, labels["wechat"]))
    buttons.append(btn_copy(url, labels["link"]))
    return '<div class="share-links">\n%s\n</div>' % "\n".join(buttons)
