/* jaceshim.com — small enhancements: mobile menu, category filters, deep links, contact form */
(function () {
  "use strict";

  /* interface strings for KR / EN / 中文 */
  var LANG = (document.documentElement.getAttribute("lang") || "ko").slice(0, 2);
  var STRINGS = {
    ko: {
      open: "메뉴 열기", close: "메뉴 닫기", all: "전체",
      sent: "문의가 전송되었습니다. 확인한 뒤 회신드리겠습니다.",
      invalid: "이름, 이메일, 문의 내용을 적어 주세요. 소속은 비워 두셔도 됩니다.",
      sending: "보내는 중입니다…", sendingBtn: "보내는 중…",
      failed: "메일을 보내지 못했습니다. 잠시 뒤 다시 시도하시거나 junkyushim@gmail.com으로 보내 주세요.",
      send: "보내기"
    },
    en: {
      open: "Open menu", close: "Close menu", all: "All",
      sent: "Your message has been sent. I will reply after reviewing it.",
      invalid: "Please fill in your name, email, and message. Organization is optional.",
      sending: "Sending…", sendingBtn: "Sending…",
      failed: "The message could not be sent. Please try again shortly or write to junkyushim@gmail.com.",
      send: "Send"
    },
    zh: {
      open: "打开菜单", close: "关闭菜单", all: "全部",
      sent: "留言已发送，确认后将尽快回复。",
      invalid: "请填写姓名、邮箱和咨询内容，所属机构可以留空。",
      sending: "正在发送…", sendingBtn: "发送中…",
      failed: "未能发送。请稍后重试，或直接发送邮件至 junkyushim@gmail.com。",
      send: "发送"
    }
  };
  var T = STRINGS[LANG] || STRINGS.ko;

  /* mobile menu — the button toggles the nav drawer below the header bar */
  function initMenu() {
    var head = document.querySelector(".site-head");
    var toggle = document.querySelector(".nav-toggle");
    if (!head || !toggle) return;

    function setOpen(open) {
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? T.close : T.open);
    }

    toggle.addEventListener("click", function (ev) {
      ev.preventDefault();
      setOpen(!document.body.classList.contains("nav-open"));
    });

    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && document.body.classList.contains("nav-open")) setOpen(false);
    });

    document.addEventListener("click", function (ev) {
      if (!document.body.classList.contains("nav-open")) return;
      if (!head.contains(ev.target)) setOpen(false);
    });

    var nav = document.getElementById("site-nav");
    if (nav) {
      nav.addEventListener("click", function (ev) {
        if (ev.target.closest("a")) setOpen(false);
      });
    }

    var wide = window.matchMedia("(min-width: 821px)");
    var onChange = function () { if (wide.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onChange);
    else if (wide.addListener) wide.addListener(onChange);
  }

  initMenu();

  function splitCats(el) {
    return (el.getAttribute("data-cat") || "").split(/\s+/).filter(Boolean);
  }

  function catLabel(bar, key) {
    var btn = bar.querySelector('.filter[data-filter="' + key + '"]');
    if (!btn) return key;
    var span = btn.querySelector(".n");
    var label = span ? btn.textContent.replace(span.textContent, "") : btn.textContent;
    return label.trim();
  }

  function initBar(bar) {
    var scope = document.querySelector(bar.getAttribute("data-filters"));
    if (!scope) return;

    var items = Array.prototype.slice.call(scope.querySelectorAll("[data-cat]"));
    var buttons = Array.prototype.slice.call(bar.querySelectorAll(".filter"));
    var status = bar.querySelector(".filter-status");
    var unit = bar.getAttribute("data-unit") || "건";
    var allLabel = bar.getAttribute("data-all-label") || T.all;

    /* a line under the bar that says what the selected field covers */
    var note = bar.parentNode ? bar.parentNode.querySelector(".filter-note") : null;
    if (bar.hasAttribute("data-no-note")) note = null;

    /* label each card with the fields it belongs to, so an item that sits in
       two fields does not look like the filter failed to change */
    items.forEach(function (el) {
      var cats = splitCats(el);
      if (!cats.length || el.querySelector(".cats") || !el.classList.contains("pub")) return;
      var host = el.querySelector("h3");
      if (!host) return;
      var holder = document.createElement("p");
      holder.className = "cats";
      cats.forEach(function (c) {
        var tag = document.createElement("span");
        tag.setAttribute("data-cat-key", c);
        tag.textContent = catLabel(bar, c);
        holder.appendChild(tag);
      });
      var anchor = el.querySelector(".venue") || host;
      anchor.parentNode.insertBefore(holder, anchor.nextSibling);
    });

    /* per-filter counts */
    if (!bar.hasAttribute("data-no-counts")) {
      buttons.forEach(function (b) {
        var key = b.getAttribute("data-filter");
        if (key === "all") return;
        var n = items.filter(function (el) { return splitCats(el).indexOf(key) > -1; }).length;
        var span = document.createElement("span");
        span.className = "n";
        span.textContent = " " + n;
        b.appendChild(span);
      });
    }

    function apply(key) {
      var shown = 0;
      items.forEach(function (el) {
        var ok = key === "all" || splitCats(el).indexOf(key) > -1;
        el.hidden = !ok;
        if (ok) shown += 1;
      });
      /* category groups: hide a heading whose books are all filtered out */
      Array.prototype.slice.call(scope.querySelectorAll(".shelf-group")).forEach(function (group) {
        var any = Array.prototype.some.call(group.querySelectorAll("[data-cat]"), function (el) {
          return !el.hidden;
        });
        group.hidden = !any;
      });
      buttons.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-filter") === key ? "true" : "false");
      });
      if (status) {
        status.textContent = key === "all"
          ? allLabel + " " + items.length + unit
          : shown + " / " + items.length + unit;
      }
      if (note) {
        var text = note.getAttribute("data-note-" + key);
        if (text) {
          note.innerHTML = text;
          note.hidden = false;
        } else {
          note.hidden = true;
        }
      }
      items.forEach(function (el) {
        var tags = el.querySelectorAll(".cats span");
        Array.prototype.forEach.call(tags, function (tag) {
          tag.classList.toggle("on", key !== "all" && tag.getAttribute("data-cat-key") === key);
        });
      });
      bar.setAttribute("data-active", key);
    }

    bar.addEventListener("click", function (ev) {
      var btn = ev.target.closest(".filter");
      if (!btn) return;
      var key = btn.getAttribute("data-filter");
      apply(key);
      if (history.replaceState) {
        history.replaceState(null, "", key === "all" ? location.pathname : "#" + key);
      }
      /* if the reader scrolled past the top of the list, bring the first result back into view */
      var head = document.querySelector(".site-head");
      var offset = (head ? head.getBoundingClientRect().height : 0) + 14;
      if (scope.getBoundingClientRect().top < offset) {
        var top = scope.getBoundingClientRect().top + window.pageYOffset - offset;
        window.scrollTo({ top: top > 0 ? top : 0, behavior: "smooth" });
      }
    });

    var initial = (location.hash || "").replace("#", "");
    var valid = buttons.some(function (b) { return b.getAttribute("data-filter") === initial; });
    apply(valid && initial ? initial : "all");
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-filters]")).forEach(initBar);

  /* keep in-page anchors clear of the sticky header */
  document.addEventListener("click", function (ev) {
    var link = ev.target.closest('a[href^="#"]');
    if (!link) return;
    var id = link.getAttribute("href").slice(1);
    var target = id && document.getElementById(id);
    if (!target) return;
    ev.preventDefault();
    var head = document.querySelector(".site-head");
    var toc = document.querySelector(".toc");
    /* a sticky toc stays on screen under the header, so the target must clear both */
    var tocH = toc && getComputedStyle(toc).position === "sticky" ? toc.getBoundingClientRect().height : 0;
    var offset = (head ? head.getBoundingClientRect().height : 0) + tocH + 18;
    var top = target.getBoundingClientRect().top + window.pageYOffset - offset;
    window.scrollTo({ top: top, behavior: "smooth" });
  });

  /* a cross-page #anchor lands short when webfonts swap in after the first paint */
  function realignHash() {
    var id = (location.hash || "").slice(1);
    if (!id) return;
    var target = document.getElementById(id);
    if (!target) return;
    var head = document.querySelector(".site-head");
    var toc = document.querySelector(".toc");
    var tocH = toc && getComputedStyle(toc).position === "sticky" ? toc.getBoundingClientRect().height : 0;
    var offset = (head ? head.getBoundingClientRect().height : 0) + tocH + 18;
    var top = target.getBoundingClientRect().top + window.pageYOffset - offset;
    window.scrollTo({ top: top > 0 ? top : 0 });
  }

  window.addEventListener("load", function () {
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(realignHash);
    } else {
      realignHash();
    }
  });

  /* a link that only changes the hash never fires load, so settle it the same way */
  window.addEventListener("hashchange", function () {
    setTimeout(realignHash, 80);
  });

  /* contact form — posts to formsubmit.co, which forwards to junkyushim@gmail.com */
  function initContactForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;

    var endpoint = "https://formsubmit.co/ajax/junkyushim@gmail.com";
    var status = form.querySelector(".form-status");
    var button = form.querySelector(".btn-send") || form.querySelector('button[type="submit"]');
    var label = button ? button.textContent : T.send;
    var sending = false;

    function setStatus(message, kind) {
      if (!status) return;
      status.textContent = message || "";
      status.className = "form-status" + (kind ? " " + kind : "");
    }

    function busy(on) {
      sending = on;
      if (!button) return;
      button.disabled = on;
      button.textContent = on ? T.sendingBtn : label;
    }

    function reveal() {
      if (status && status.scrollIntoView) {
        status.scrollIntoView({ block: "center", behavior: "smooth" });
      }
    }

    if (/[?&]sent=1/.test(location.search)) {
      setStatus(T.sent, "ok");
      reveal();
    }

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (sending) return;

      var honey = form.querySelector('[name="_honey"]');
      if (honey && honey.value) return;

      if (form.reportValidity && !form.reportValidity()) {
        setStatus(T.invalid, "err");
        return;
      }

      var data = new FormData(form);
      var name = (data.get("name") || "").toString().trim();
      var org = (data.get("affiliation") || "").toString().trim();
      var who = name + (org ? " · " + org : "");
      data.set("_subject", "[jaceshim.com 문의]" + (who ? " " + who : ""));
      data.set("_template", "table");

      var payload = {};
      data.forEach(function (value, key) {
        if (key === "_honey" || key === "_next") return;
        payload[key] = value;
      });

      busy(true);
      setStatus(T.sending, "");

      fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(payload)
      })        .then(function (res) {
          return res.json().catch(function () { return {}; }).then(function (json) {
            if (!res.ok) throw new Error((json && json.message) || "HTTP " + res.status);
            return json;
          });
        })
        .then(function (json) {
          var ok = json && (json.success === true || json.success === "true");
          if (!ok) throw new Error((json && json.message) || "전송에 실패했습니다.");
          form.reset();
          setStatus(T.sent, "ok");
          reveal();
        })
        .catch(function () {
          setStatus(T.failed, "err");
          reveal();
        })
        .then(function () { busy(false); });
    });
  }

  initContactForm();
})();
