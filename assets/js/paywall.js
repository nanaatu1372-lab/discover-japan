/* Discover Nippon Pass (her ask, 1-2): pay once, the N3 and N2 parts open.
   Off while data/paywall.json has no payment_link: then every page stays open as before.
   After paying, Stripe sends the buyer back with ?unlock=CODE; the code also works typed in on another device.
   The pass is kept in this browser (localStorage dn-pass). */
(function () {
  "use strict";
  var KEY = "dn-pass";
  var cfg = { payment_link: "", codes_sha256: [], price: {} };
  function has() { try { return localStorage.getItem(KEY) === "1"; } catch (e) { return false; } }
  function sha(s) {
    if (!window.crypto || !crypto.subtle) return Promise.resolve("");
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)).then(function (b) {
      return Array.prototype.map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
    });
  }
  function check(code) {
    code = String(code || "").trim().toUpperCase();
    if (!code) return Promise.resolve(false);
    return sha(code).then(function (h) {
      var ok = cfg.codes_sha256.indexOf(h) >= 0;
      if (ok) { try { localStorage.setItem(KEY, "1"); } catch (e) {} }
      return ok;
    });
  }
  function safeLink(u) { return /^https:\/\/(buy|checkout)\.stripe\.com\/[A-Za-z0-9_\-\/]+$/.test(u || "") ? u : ""; }
  var ready = fetch("data/paywall.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (c) {
    cfg.payment_link = safeLink(c.payment_link);
    if (!cfg.payment_link && /[?&]pwtest=1/.test(location.search)) cfg.payment_link = "https://buy.stripe.com/preview";   // preview of the locked view only
    cfg.codes_sha256 = Array.isArray(c.codes_sha256) ? c.codes_sha256 : [];
    cfg.price = c.price || {};
    var m = /[?&]unlock=([A-Za-z0-9\-]+)/.exec(location.search);
    return (m ? check(m[1]) : Promise.resolve(false)).then(function (ok) {
      if (m) {
        var u = location.pathname + location.search.replace(/([?&])unlock=[^&]*&?/, "$1").replace(/[?&]$/, "") + location.hash;
        try { history.replaceState(null, "", u); } catch (e) {}
        if (ok) notice(m[1].toUpperCase());
      }
    });
  });
  function notice(code) {
    var show = function () {
      var n = document.createElement("div");
      n.className = "pw-notice no-print"; n.setAttribute("role", "status");
      n.innerHTML = '<p><b><span data-lang="en">Thank you. Your pass is open.</span><span data-lang="ja">ありがとうございます。パスが開きました。</span></b></p>' +
        '<p><span data-lang="en">To open it on another phone or computer, use this code. Please keep it.</span><span data-lang="ja">別のスマホやパソコンでは、このコードで開けます。控えておいてください。</span></p>' +
        '<p class="pw-code-show" lang="en"></p><button type="button" class="cj-btn"><span data-lang="en">Close</span><span data-lang="ja">閉じる</span></button>';
      n.querySelector(".pw-code-show").textContent = code;
      n.querySelector("button").addEventListener("click", function () { n.remove(); });
      var main = document.getElementById("main") || document.body;
      main.insertBefore(n, main.firstChild);
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", show); else show();
  }
  function locked() { return !!cfg.payment_link && (!has() || /[?&]pwtest=1/.test(location.search)); }
  function el(tag, cls, html) { var n = document.createElement(tag); if (cls) n.className = cls; if (html) n.innerHTML = html; return n; }
  function box() {
    var p = cfg.price || {};
    var b = el("div", "pw-box no-print");
    if (window.DNPlay) {      // in the Google Play app: open with a code only, no outside payment link
      b.innerHTML =
        '<p class="pw-k"><span data-lang="en">Discover Nippon Pass</span><span data-lang="ja">Discover Nippon パス</span></p>' +
        '<h3><span data-lang="en">The rest of this lesson is in the pass</span><span data-lang="ja">このレッスンの続きは、パスで読めます</span></h3>' +
        '<form class="pw-code"><label><span data-lang="en">Have a pass code? Enter it here</span><span data-lang="ja">パスのコードをお持ちの方は、ここに入れてください</span>' +
        '<input type="text" name="c" autocomplete="off" spellcheck="false" inputmode="latin" placeholder="DN-XXXXXX"></label>' +
        '<button type="submit" class="cj-btn"><span data-lang="en">Open</span><span data-lang="ja">開く</span> &gt;</button>' +
        '<p class="pw-msg" role="status"></p></form>';
    } else b.innerHTML =
      '<p class="pw-k"><span data-lang="en">Discover Nippon Pass</span><span data-lang="ja">Discover Nippon パス</span></p>' +
      '<h3><span data-lang="en">Read the rest of this lesson</span><span data-lang="ja">このレッスンの続きを読む</span></h3>' +
      '<p><span data-lang="en">Pay once and open every N3 and N2 lesson, the practice and quizzes, and the N3 and N2 conjunctions. No subscription.</span>' +
      '<span data-lang="ja">一度の支払いで、N3とN2のレッスン・練習・クイズ、N3とN2の接続詞がすべて開きます。月額ではありません。</span></p>' +
      '<p class="pw-buy-row"><a class="btn-buy pw-buy" href="' + cfg.payment_link + '"><span data-lang="en">Get the pass' + (p.en ? " · " + p.en : "") + '</span><span data-lang="ja">パスを買う' + (p.ja ? "・" + p.ja : "") + '</span> &gt;</a></p>' +
      '<form class="pw-code"><label><span data-lang="en">Already bought it? Enter your code</span><span data-lang="ja">購入済みの方は、コードを入れてください</span>' +
      '<input type="text" name="c" autocomplete="off" spellcheck="false" inputmode="latin" placeholder="DN-XXXXXX"></label>' +
      '<button type="submit" class="cj-btn"><span data-lang="en">Open</span><span data-lang="ja">開く</span> &gt;</button>' +
      '<p class="pw-msg" role="status"></p></form>' +
      '<p class="pw-legal"><a href="legal-notice.html"><span data-lang="en">Legal notice (Japan)</span><span data-lang="ja">特定商取引法に基づく表記</span></a></p>';
    b.querySelector("form").addEventListener("submit", function (e) {
      e.preventDefault();
      var msg = b.querySelector(".pw-msg");
      check(b.querySelector("input").value).then(function (ok) {
        if (ok) location.reload();
        else msg.innerHTML = '<span data-lang="en">This code did not work. Please check it and try again.</span><span data-lang="ja">このコードでは開けませんでした。もう一度確かめてください。</span>';
      });
    });
    return b;
  }
  /* Lesson pages at N3 and above: the first lines stay open, the rest waits for the pass. */
  function lockLesson() {
    var art = document.querySelector("article.culture[data-paid]");
    if (!art) return;
    var kids = Array.prototype.slice.call(art.children), seen = 0, cut = -1;
    for (var i = 0; i < kids.length; i++) {
      if (kids[i].classList && kids[i].classList.contains("jline")) seen++;
      if (seen >= 4 || (seen >= 3 && kids[i].tagName === "HR")) { cut = i + 1; break; }
    }
    if (cut < 0) cut = Math.min(kids.length, 6);
    for (var j = cut; j < kids.length; j++) kids[j].classList.add("pw-hide");
    if (cut < kids.length) art.insertBefore(box(), kids[cut]); else art.appendChild(box());
    document.querySelectorAll(".listen, .worksheet, .lesson-tools [data-act=cards], .lesson-tools [data-act=quiz], .lesson-tools [data-act=print]").forEach(function (n) { n.classList.add("pw-hide"); });
    document.body.classList.add("pw-locked");
  }
  window.DNPass = { ready: ready, locked: locked, box: box };
  ready.then(function () { if (locked()) lockLesson(); });
})();
