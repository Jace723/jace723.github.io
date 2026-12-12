/* jaceshim.com — small enhancements: mobile menu, category filters, deep links, contact form */
(function () {
  "use strict";

  /* mobile menu — the button toggles the nav drawer below the header bar */
  function initMenu() {
    var head = document.querySelector(".site-head");
    var toggle = document.querySelector(".nav-toggle");
    if (!head || !toggle) return;

    function setOpen(open) {
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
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

    var wide = window.matchMedia("(min-width: 701px)");
    var onChange = function () { if (wide.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onChange);
    else if (wide.addListener) wide.addListener(onChange);
  }

  initMenu();

  function splitCats(el) {
    return (el.getAttribute("data-cat") || "").split(/\s+/).filter(Boolean);
  }

  function initBar(bar) {
    var scope = document.querySelector(bar.getAttribute("data-filters"));
    if (!scope) return;

    var items = Array.prototype.slice.call(scope.querySelectorAll("[data-cat]"));
    var buttons = Array.prototype.slice.call(bar.querySelectorAll(".filter"));
    var status = bar.querySelector(".filter-status");
    var unit = bar.getAttribute("data-unit") || "건";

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
          ? "전체 " + items.length + unit
          : shown + " / " + items.length + unit;
      }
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
    var offset = (head ? head.getBoundingClientRect().height : 0) + 18;
    var top = target.getBoundingClientRect().top + window.pageYOffset - offset;
    window.scrollTo({ top: top, behavior: "smooth" });
  });

  /* contact form — posts to formsubmit.co, which forwards to junkyushim@gmail.com */
  function initContactForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;

    var endpoint = "https://formsubmit.co/ajax/junkyushim@gmail.com";
    var status = form.querySelector(".form-status");
    var button = form.querySelector(".btn-send");
    var label = button ? button.textContent : "보내기";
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
      button.textContent = on ? "보내는 중…" : label;
    }

    function reveal() {
      if (status && status.scrollIntoView) {
        status.scrollIntoView({ block: "center", behavior: "smooth" });
      }
    }

    if (/[?&]sent=1/.test(location.search)) {
      setStatus("문의가 전송되었습니다. 확인 후 회신드리겠습니다.", "ok");
      reveal();
    }

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (sending) return;

      var honey = form.querySelector('[name="_honey"]');
      if (honey && honey.value) return;

      if (form.reportValidity && !form.reportValidity()) {
        setStatus("이름, 소속, 이메일, 문의 내용을 모두 적어 주세요.", "err");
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
      setStatus("보내는 중입니다…", "");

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
          setStatus("문의가 전송되었습니다. 확인 후 회신드리겠습니다.", "ok");
          reveal();
        })
        .catch(function () {
          setStatus("메일을 보내지 못했습니다. 잠시 뒤 다시 시도하시거나 junkyushim@gmail.com으로 보내 주세요.", "err");
          reveal();
        })
        .then(function () { busy(false); });
    });
  }

  initContactForm();
})();
