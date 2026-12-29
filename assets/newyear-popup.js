/* jaceshim.com — 2027 New Year greeting popup, warm ivory · champagne gold (home pages: KR / EN / 中文)
   Shows 2026-12-30 ~ 2027-01-10 (KST). "오늘 하루 보지 않기" stores today's KST date. */
(function () {
  "use strict";

  var START = "2026-12-30";
  var END = "2027-01-10";
  var KEY = "jaceshim-ny2027-hidden";
  var IMG = "/assets/new-year-2027-gold.png";

  var lang = (document.documentElement.getAttribute("lang") || "ko").slice(0, 2);
  var TXT = {
    ko: {
      title: "2027 정미년 새해 인사",
      alt: "따뜻한 정미년 새해 맞이하시길 바랍니다 — 심준규 (Jace Shim)",
      close: "닫기",
      closeX: "새해 인사 닫기",
      imgClose: "새해 인사 카드 닫기",
      today: "오늘 하루 보지 않기"
    },
    en: {
      title: "Happy New Year 2027",
      alt: "Wishing you a warm 2027, the Year of the Goat — Jace Shim",
      close: "Close",
      closeX: "Close the New Year greeting",
      imgClose: "Close the New Year greeting card",
      today: "Don't show today"
    },
    zh: {
      title: "2027 丁未年新年问候",
      alt: "祝您 2027 丁未年温暖安康 — 沈俊圭 (Jace Shim)",
      close: "关闭",
      closeX: "关闭新年问候",
      imgClose: "关闭新年问候卡片",
      today: "今天不再显示"
    }
  };
  var t = TXT[lang] || TXT.ko;

  /* today's date in Korea Standard Time (UTC+9), regardless of the visitor's timezone */
  function isoDate(d) {
    function p(n) { return (n < 10 ? "0" : "") + n; }
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
  }
  function kstToday() {
    var now = new Date();
    return isoDate(new Date(now.getTime() + (now.getTimezoneOffset() + 540) * 60000));
  }

  var today = kstToday();
  if (today < START || today > END) return;
  try {
    if (window.localStorage.getItem(KEY) === today) return;
  } catch (e) {}

  function init() {
    var overlay = document.createElement("div");
    overlay.className = "ny-overlay";
    overlay.innerHTML =
      '<div class="ny-dialog" role="dialog" aria-modal="true" aria-labelledby="ny-title" tabindex="-1">' +
        '<h2 id="ny-title" class="vh"></h2>' +
        '<button type="button" class="ny-x" aria-label="">' +
          '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false">' +
            '<path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>' +
          '</svg>' +
        '</button>' +
        '<button type="button" class="ny-card"><img src="' + IMG + '" width="1080" height="1350" alt=""></button>' +
        '<div class="ny-actions">' +
          '<button type="button" class="ny-today"></button>' +
          '<button type="button" class="ny-close btn sm"></button>' +
        '</div>' +
      '</div>';

    overlay.querySelector("#ny-title").textContent = t.title;
    overlay.querySelector(".ny-x").setAttribute("aria-label", t.closeX);
    overlay.querySelector(".ny-card").setAttribute("aria-label", t.imgClose);
    overlay.querySelector(".ny-card img").setAttribute("alt", t.alt);
    overlay.querySelector(".ny-today").textContent = t.today;
    overlay.querySelector(".ny-close").textContent = t.close;

    var lastFocus = document.activeElement;

    function onKey(e) {
      if (e.key === "Escape" || e.key === "Esc") close();
    }

    function close(rememberToday) {
      if (rememberToday) {
        try { window.localStorage.setItem(KEY, today); } catch (e) {}
      }
      document.documentElement.classList.remove("ny-open");
      document.body.classList.remove("ny-open");
      document.removeEventListener("keydown", onKey);
      if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    overlay.querySelector(".ny-x").addEventListener("click", function () { close(); });
    overlay.querySelector(".ny-close").addEventListener("click", function () { close(); });
    overlay.querySelector(".ny-today").addEventListener("click", function () { close(true); });
    overlay.querySelector(".ny-card").addEventListener("click", function () { close(); });
    overlay.addEventListener("click", function (e) { if (e.target === overlay) close(); });
    document.addEventListener("keydown", onKey);

    document.body.appendChild(overlay);
    document.documentElement.classList.add("ny-open");
    document.body.classList.add("ny-open");
    overlay.querySelector(".ny-dialog").focus();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
