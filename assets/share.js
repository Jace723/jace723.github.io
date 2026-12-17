/* Share channels: WhatsApp link and a WeChat QR card, both rendered on the page itself. */
(function () {
  var lang = (document.documentElement.lang || 'ko').toLowerCase();
  var TEXT = {
    ko: { title: 'WeChat으로 공유', hint: '위챗에서 QR 코드를 스캔하거나 링크를 복사해 공유하세요', copy: '링크 복사', copied: '복사됨', close: '닫기' },
    en: { title: 'Share on WeChat', hint: 'Scan in WeChat or copy the link to share', copy: 'Copy link', copied: 'Copied', close: 'Close' },
    zh: { title: '在微信中分享', hint: '请在微信中扫码或复制链接分享', copy: '复制链接', copied: '已复制', close: '关闭' }
  };

  function t() {
    if (lang.indexOf('zh') === 0) return TEXT.zh;
    if (lang.indexOf('en') === 0) return TEXT.en;
    return TEXT.ko;
  }

  function copyText(value, done) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(value).then(done, function () { fallback(value, done); });
      return;
    }
    fallback(value, done);
  }

  function fallback(value, done) {
    var area = document.createElement('textarea');
    area.value = value;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    try { document.execCommand('copy'); done(); } catch (e) { window.prompt(value, value); }
    document.body.removeChild(area);
  }

  var overlay = null;
  var lastFocus = null;

  function close() {
    if (!overlay) return;
    overlay.parentNode.removeChild(overlay);
    overlay = null;
    document.removeEventListener('keydown', onKey);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function onKey(e) {
    if (e.key === 'Escape') close();
  }

  function open(button) {
    var strings = t();
    var url = button.getAttribute('data-url') || window.location.href.split('#')[0];
    var qr = button.parentNode.parentNode.querySelector('.share-qr');
    if (!qr) {
      qr = document.querySelector('.share-qr');
    }
    lastFocus = button;

    overlay = document.createElement('div');
    overlay.className = 'wx-overlay';
    overlay.innerHTML =
      '<div class="wx-card" role="dialog" aria-modal="true" aria-labelledby="wx-title">' +
        '<button type="button" class="wx-close" aria-label="' + strings.close + '">&times;</button>' +
        '<p class="wx-eyebrow">WeChat</p>' +
        '<h3 id="wx-title"></h3>' +
        '<div class="wx-qr"></div>' +
        '<p class="wx-hint"></p>' +
        '<button type="button" class="wx-copy"></button>' +
        '<p class="wx-url"></p>' +
      '</div>';

    overlay.querySelector('#wx-title').textContent = strings.title;
    overlay.querySelector('.wx-hint').textContent = strings.hint;
    overlay.querySelector('.wx-url').textContent = url.replace(/^https?:\/\//, '');

    var qrBox = overlay.querySelector('.wx-qr');
    if (qr && qr.firstElementChild) {
      qrBox.appendChild(qr.firstElementChild.cloneNode(true));
    }

    var copyBtn = overlay.querySelector('.wx-copy');
    copyBtn.textContent = strings.copy;
    copyBtn.addEventListener('click', function () {
      copyText(url, function () {
        copyBtn.textContent = strings.copied;
        window.setTimeout(function () { copyBtn.textContent = strings.copy; }, 2000);
      });
    });

    overlay.querySelector('.wx-close').addEventListener('click', close);
    overlay.addEventListener('click', function (e) { if (e.target === overlay) close(); });
    document.addEventListener('keydown', onKey);

    document.body.appendChild(overlay);
    window.setTimeout(function () { copyBtn.focus(); }, 30);
  }

  var copyTimer = null;

  function sayCopied(button) {
    var strings = t();
    var tip = button.querySelector('.share-tip');
    button.classList.add('is-copied');
    if (tip) tip.textContent = strings.copied;
    if (copyTimer) window.clearTimeout(copyTimer);
    copyTimer = window.setTimeout(function () {
      button.classList.remove('is-copied');
      if (tip) tip.textContent = '';
    }, 1800);
  }

  document.addEventListener('click', function (e) {
    var copyBtn = e.target.closest ? e.target.closest('[data-copy]') : null;
    if (copyBtn) {
      e.preventDefault();
      var target = copyBtn.getAttribute('data-url') || window.location.href.split('#')[0];
      copyText(target, function () { sayCopied(copyBtn); });
      return;
    }
    var trigger = e.target.closest ? e.target.closest('[data-wechat]') : null;
    if (trigger) {
      e.preventDefault();
      open(trigger);
    }
  });
})();
