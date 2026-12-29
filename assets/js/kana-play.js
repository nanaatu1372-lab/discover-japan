/* Hiragana page: words by first letter, word builder, and shiritori against the computer.
   Word list: data/kana-words.json (original list made for this site). */
(function () {
  "use strict";
  var lab = document.querySelector(".wordlab");
  if (!lab) return;
  var WORDS = [], BY = {}, KNOWN = {};
  var canSpeak = "speechSynthesis" in window;
  function speak(t) {
    if (!canSpeak) return;
    speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(t); u.lang = "ja-JP"; u.rate = 0.85;
    var vs = speechSynthesis.getVoices();
    for (var i = 0; i < vs.length; i++) if (/^ja/i.test(vs[i].lang)) { u.voice = vs[i]; break; }
    speechSynthesis.speak(u);
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function B(en, ja) { return '<span data-lang="en">' + en + '</span><span data-lang="ja">' + ja + '</span>'; }
  var SMALL = { "ゃ": "や", "ゅ": "ゆ", "ょ": "よ", "ぁ": "あ", "ぃ": "い", "ぅ": "う", "ぇ": "え", "ぉ": "お", "っ": "つ", "ゎ": "わ" };
  function toHira(s) { return s.replace(/[\u30a1-\u30f6]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); }); }
  function clean(s) { return toHira((s || "").trim()).replace(/\s+/g, ""); }
  function base(c) { return (c || "").normalize("NFD").replace(/[\u3099\u309a]/g, ""); }
  var BYB = {};
  function lastKana(w) {
    var i = w.length - 1;
    while (i > 0 && w[i] === "ー") i--;
    var c = w[i];
    return SMALL[c] || c;
  }
  function card(w) {
    return '<li class="wl-word"><span class="wl-pic" aria-hidden="true">' + esc(w.e || w.k[0]) + '</span><span class="wl-k" lang="ja">' + esc(w.k) +
      '</span><span class="wl-en">' + esc(w.en) + '</span><button type="button" class="wl-say" data-say="' + esc(w.k) + '" aria-label="Listen">▶</button></li>';
  }

  /* 1. Tap a letter in the chart: words that start with it */
  var panel = document.querySelector(".kana-words");
  function showWords(k) {
    if (!panel) return;
    var list = (BY[k] || []).slice(0, 8);
    panel.hidden = false;
    panel.innerHTML = '<p class="wl-head"><b lang="ja">' + esc(k) + '</b> ' +
      (list.length ? B("Words that start with " + esc(k), esc(k) + "ではじまることば") : B("No words in our list start with this letter yet.", "この字ではじまることばは、まだリストにありません。")) +
      '</p>' + (list.length ? '<ul class="wl-list">' + list.map(card).join("") + "</ul>" : "");
  }
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest(".kana-grid .kana");
    if (t && panel && t.closest(".kana-grid") === document.querySelector(".kana-grid")) showWords(t.getAttribute("data-say"));
    var s = e.target.closest && e.target.closest(".wl-say");
    if (s) speak(s.getAttribute("data-say"));
  });

  /* 2. Word builder and 3. shiritori share one input and one keyboard */
  var input = lab.querySelector(".wl-input");
  var out = lab.querySelector(".wl-result");
  var log = lab.querySelector(".wl-chain");
  var need = lab.querySelector(".wl-need");
  lab.querySelector(".wl-keys").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    var k = b.getAttribute("data-k");
    if (k === "⌫") input.value = input.value.slice(0, -1);
    else if (k === "゛" || k === "゜") {
      var v = input.value, c = v.slice(-1);
      var n = c.normalize("NFD").replace(/[\u3099\u309a]/g, "");
      var m = (n + (k === "゛" ? "\u3099" : "\u309a")).normalize("NFC");
      if (m.length === 1) input.value = v.slice(0, -1) + m;
    } else if (k === "小") {
      var big = { "や": "ゃ", "ゆ": "ゅ", "よ": "ょ", "つ": "っ", "あ": "ぁ", "い": "ぃ", "う": "ぅ", "え": "ぇ", "お": "ぉ" };
      var v2 = input.value, c2 = v2.slice(-1);
      if (big[c2]) input.value = v2.slice(0, -1) + big[c2];
    } else input.value += k;
    speak(k.length === 1 && /[ぁ-ん]/.test(k) ? k : "");
  });
  lab.querySelector(".wl-clear").addEventListener("click", function () { input.value = ""; out.innerHTML = ""; });
  lab.querySelector(".wl-check").addEventListener("click", function () {
    var w = clean(input.value); if (!w) return;
    var hits = KNOWN[w];
    if (hits) {
      out.innerHTML = '<ul class="wl-list">' + hits.map(card).join("") + "</ul>";
      speak(w);
    } else {
      out.innerHTML = '<p class="wl-miss">' + B("<b>" + esc(w) + "</b> is not in our word list yet. Check the spelling, or try another word.",
        "「" + esc(w) + "」は、まだことばリストにありません。つづりを見なおすか、ほかのことばをためしてね。") + "</p>";
    }
  });

  /* Shiritori */
  var used = {}, req = "", over = false, chain = [];
  function line(who, w, note) {
    var info = KNOWN[w] ? KNOWN[w][0] : null;
    chain.push('<li class="' + who + '"><span class="who">' + (who === "you" ? B("You", "あなた") : B("Computer", "コンピューター")) +
      '</span> <b lang="ja">' + esc(w) + "</b>" + (info ? ' <span class="wl-pic" aria-hidden="true">' + esc(info.e) + '</span> <span class="wl-en">' + esc(info.en) + "</span>" : "") +
      (note ? ' <span class="wl-note">' + note + "</span>" : "") + "</li>");
    log.innerHTML = chain.join("");
  }
  function setNeed() {
    need.innerHTML = over ? "" : req ? B("Next word starts with <b lang=\"ja\">" + esc(req) + "</b>", "つぎは「<b>" + esc(req) + "</b>」ではじまることば") : B("Start with any word.", "すきなことばから始めてね。");
  }
  function end(msg) { over = true; log.insertAdjacentHTML("beforeend", '<li class="wl-end">' + msg + "</li>"); setNeed(); }
  lab.querySelector(".wl-play").addEventListener("click", function () {
    if (over) return;
    var w = clean(input.value);
    if (!/^[ぁ-んー]{2,}$/.test(w)) { out.innerHTML = '<p class="wl-miss">' + B("Use hiragana, at least 2 letters.", "ひらがな2字以上で入れてね。") + "</p>"; return; }
    if (req && base(w[0]) !== base(req)) { out.innerHTML = '<p class="wl-miss">' + B("Your word must start with <b lang=\"ja\">" + esc(req) + "</b>.", "「" + esc(req) + "」ではじまることばにしてね。") + "</p>"; return; }
    out.innerHTML = ""; input.value = "";
    if (used[w]) { line("you", w); return end(B("That word was already used. You lose!", "そのことばは、もう使ったよ。あなたの負け！")); }
    used[w] = 1;
    line("you", w, KNOWN[w] ? "" : B("(not in our list, but OK)", "（リストにないけどOK）"));
    speak(w);
    if (lastKana(w) === "ん") return end(B("It ends in ん. You lose! Try again.", "「ん」で終わったので、あなたの負け！もう一回やってみよう。"));
    var r = lastKana(w);
    var opts = (BY[r] || []).concat((BYB[base(r)] || []).filter(function (x) { return x.k[0] !== r; })).filter(function (x) { return !used[x.k] && lastKana(x.k) !== "ん"; });
    if (!opts.length) return end(B("The computer can't think of a word. You win! 🎉", "コンピューターはことばが見つからない。あなたの勝ち！🎉"));
    var exact = opts.filter(function (x) { return x.k[0] === r; });
    var pool = exact.length ? exact : opts;
    var c = pool[Math.floor(Math.random() * pool.length)];
    used[c.k] = 1; req = lastKana(c.k);
    setTimeout(function () { line("cpu", c.k); speak(c.k); setNeed(); }, 700);
  });
  lab.querySelector(".wl-reset").addEventListener("click", function () {
    used = {}; req = ""; over = false; chain = []; log.innerHTML = ""; out.innerHTML = ""; input.value = ""; setNeed();
  });
  setNeed();

  fetch("data/kana-words.json").then(function (r) { return r.json(); }).then(function (d) {
    WORDS = d;
    d.forEach(function (w) { (BY[w.k[0]] = BY[w.k[0]] || []).push(w); (BYB[base(w.k[0])] = BYB[base(w.k[0])] || []).push(w); (KNOWN[w.k] = KNOWN[w.k] || []).push(w); });
  }).catch(function () {});
})();
