/* Japanese from zero: small games, tracing pad and beat bars. Stars are kept on this device. */
(function () {
  "use strict";
  var canSpeak = "speechSynthesis" in window;
  function speak(t, rate) {
    if (!canSpeak || !t) return;
    speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(t); u.lang = "ja-JP"; u.rate = rate || 0.85;
    var vs = speechSynthesis.getVoices();
    for (var i = 0; i < vs.length; i++) if (/^ja/i.test(vs[i].lang)) { u.voice = vs[i]; break; }
    speechSynthesis.speak(u);
  }
  function B(en, ja) { return '<span data-lang="en">' + en + '</span><span data-lang="ja">' + ja + '</span>'; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function options(ans, pool, n) { var o = [ans]; shuffle(pool).forEach(function (x) { if (o.length < (n || 3) && o.indexOf(x) < 0) o.push(x); }); return shuffle(o); }

  /* ---------- stars ---------- */
  var KEY = "dn-stars";
  function stars() { try { return +localStorage.getItem(KEY) || 0; } catch (e) { return 0; } }
  function addStar() { var n = stars() + 1; try { localStorage.setItem(KEY, n); } catch (e) {} showStars(); return n; }
  function showStars() { document.querySelectorAll("[data-stars]").forEach(function (el) { el.textContent = stars(); }); }
  function burst(el) {
    var r = el.getBoundingClientRect(), box = document.createElement("div");
    box.className = "burst"; box.style.left = (r.left + r.width / 2) + "px"; box.style.top = (r.top + r.height / 2) + "px";
    for (var i = 0; i < 10; i++) { var s = document.createElement("i"); s.style.setProperty("--a", (i * 36) + "deg"); box.appendChild(s); }
    document.body.appendChild(box); setTimeout(function () { box.remove(); }, 900);
  }

  /* ---------- question makers ---------- */
  var HIRA = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん".split("");
  var NUMS = [["いち", 1], ["に", 2], ["さん", 3], ["よん", 4], ["ご", 5], ["ろく", 6], ["なな", 7], ["はち", 8], ["きゅう", 9], ["じゅう", 10]];
  var THINGS = ["🍎", "🐟", "🌸", "⭐", "🍙", "🐣"];
  var HOURS = ["いちじ", "にじ", "さんじ", "よじ", "ごじ", "ろくじ", "しちじ", "はちじ", "くじ", "じゅうじ", "じゅういちじ", "じゅうにじ"];
  var COLS = [["あか", "#d7263d", "red"], ["あお", "#1f6feb", "blue"], ["きいろ", "#f2c200", "yellow"], ["みどり", "#2e9e5b", "green"], ["しろ", "#ffffff", "white"], ["くろ", "#111111", "black"], ["ピンク", "#f48fb1", "pink"], ["むらさき", "#7b4bb7", "purple"]];
  var POS = [["うえ", "on", 0, -1], ["した", "under", 0, 1], ["なか", "in", 0, 0], ["みぎ", "right of", 1, 0], ["ひだり", "left of", -1, 0]];
  var DAYS = [["月", "げつようび", "Monday"], ["火", "かようび", "Tuesday"], ["水", "すいようび", "Wednesday"], ["木", "もくようび", "Thursday"], ["金", "きんようび", "Friday"], ["土", "どようび", "Saturday"], ["日", "にちようび", "Sunday"]];
  var KATA = [["☕", "コーヒー"], ["📺", "テレビ"], ["🍞", "パン"], ["🏨", "ホテル"], ["📷", "カメラ"], ["🍦", "アイス"], ["🍰", "ケーキ"], ["🚌", "バス"], ["🚕", "タクシー"], ["🎹", "ピアノ"], ["🍌", "バナナ"], ["⚽", "サッカー"]];
  var VERBS = [["🍽", "たべます", "eat"], ["🥤", "のみます", "drink"], ["👀", "みます", "watch"], ["🚶", "いきます", "go"], ["🛌", "ねます", "sleep"], ["⏰", "おきます", "get up"], ["🛍", "かいます", "buy"], ["📖", "よみます", "read"], ["✍️", "かきます", "write"], ["🎵", "ききます", "listen"]];
  var PAIRS = [["おばさん", "おばあさん", "👩", "👵"], ["おじさん", "おじいさん", "👨", "👴"], ["ゆき", "ゆうき", "❄️", "💪"], ["きて", "きって", "👋", "📮"], ["おと", "おっと", "🔔", "🤵"], ["びょういん", "びよういん", "🏥", "💇"]];
  var PART = [["わたし＿がくせいです。", "は", ["は", "を", "に"]], ["コーヒー＿のみます。", "を", ["を", "は", "の"]], ["わたし＿かばんです。", "の", ["の", "を", "か"]], ["がくせいです＿。", "か", ["か", "の", "を"]], ["がっこう＿いきます。", "へ", ["へ", "を", "の"]], ["これ＿ほんです。", "は", ["は", "を", "へ"]]];

  function clock(h, m) {
    var ha = ((h % 12) + m / 60) * 30, ma = m * 6, s = '<svg viewBox="0 0 120 120" class="g-clock" aria-hidden="true"><circle cx="60" cy="60" r="54" fill="#fff" stroke="#111" stroke-width="4"/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6; s += '<line x1="' + (60 + 46 * Math.sin(a)) + '" y1="' + (60 - 46 * Math.cos(a)) + '" x2="' + (60 + 52 * Math.sin(a)) + '" y2="' + (60 - 52 * Math.cos(a)) + '" stroke="#111" stroke-width="3"/>'; }
    return s + '<line x1="60" y1="60" x2="60" y2="30" stroke="#111" stroke-width="6" stroke-linecap="round" transform="rotate(' + ha + ' 60 60)"/><line x1="60" y1="60" x2="60" y2="16" stroke="#bc002d" stroke-width="3" stroke-linecap="round" transform="rotate(' + ma + ' 60 60)"/><circle cx="60" cy="60" r="5" fill="#111"/></svg>';
  }
  function scene(p) {
    var cx = 60 + p[2] * 62, cy = 62 + p[3] * 40;
    var s = '<svg viewBox="0 0 240 150" class="g-scene" aria-hidden="true"><rect x="80" y="52" width="80" height="58" rx="6" fill="#fff" stroke="#111" stroke-width="3"/><path d="M80 52 L96 38 L176 38 L160 52 Z M160 52 L176 38 L176 96 L160 110 Z" fill="#f3f0eb" stroke="#111" stroke-width="3" stroke-linejoin="round"/>';
    var x = 120 + p[2] * 82, y = p[3] < 0 ? 22 : p[3] > 0 ? 132 : 84;
    return s + '<text x="' + x + '" y="' + y + '" font-size="30" text-anchor="middle">🐈</text></svg>';
  }

  var MAKE = {
    hiragana: function () { var k = pick(HIRA); return { show: '<p class="g-prompt">' + B("Listen. Which letter is it?", "きいて、どの字？") + '</p><button type="button" class="g-replay">▶</button>', say: k, ans: k, opts: options(k, HIRA, 4), big: true }; },
    katakana: function () { var w = pick(KATA); return { show: '<p class="g-emoji">' + w[0] + '</p>', ans: w[1], opts: options(w[1], KATA.map(function (x) { return x[1]; })), say: w[1] }; },
    pronunciation: function () { var p = pick(PAIRS), i = Math.random() < .5 ? 0 : 1; return { show: '<p class="g-prompt">' + B("Listen. Which word did you hear?", "きいて、どっち？") + '</p><button type="button" class="g-replay">▶</button>', say: p[i], ans: p[i], opts: [p[0], p[1]], labelOf: (function () { var m = {}; m[p[0]] = p[2] + " " + p[0]; m[p[1]] = p[3] + " " + p[1]; return m; })() }; },
    "basic-grammar": function () { var q = pick(PART); return { show: '<p class="g-sentence" lang="ja">' + q[0].replace("＿", '<b class="g-blank">？</b>') + '</p>', ans: q[1], opts: shuffle(q[2]), say: q[0].replace("＿", q[1]), big: true }; },
    numbers: function () { var n = pick(NUMS), t = pick(THINGS), s = ""; for (var i = 0; i < n[1]; i++) s += t; return { show: '<p class="g-emoji g-count">' + s + '</p><p class="g-prompt">' + B("How many?", "いくつ？") + '</p>', ans: n[0], opts: options(n[0], NUMS.map(function (x) { return x[0]; })), say: n[0] }; },
    calendar: function () { var d = pick(DAYS); return { show: '<p class="g-kanji" lang="ja">' + d[0] + '<small>曜日</small></p><p class="g-prompt">' + d[2] + '</p>', ans: d[1], opts: options(d[1], DAYS.map(function (x) { return x[1]; })), say: d[1] }; },
    colours: function () { var c = pick(COLS); return { show: '<p class="g-sentence" lang="ja">' + c[0] + '</p><p class="g-prompt">' + B("Tap this colour.", "この色をタップ！") + '</p>', ans: c[0], opts: options(c[0], COLS.map(function (x) { return x[0]; }), 4), swatch: COLS, say: c[0] }; },
    position: function () { var p = pick(POS); return { show: scene(p) + '<p class="g-sentence" lang="ja">ねこは はこの <b class="g-blank">？</b> に います。</p>', ans: p[0], opts: options(p[0], POS.map(function (x) { return x[0]; })), say: "ねこは はこの " + p[0] + " に います" }; },
    time: function () { var h = 1 + Math.floor(Math.random() * 12), half = Math.random() < .4; var a = HOURS[h - 1] + (half ? "はん" : ""); var pool = HOURS.map(function (x) { return x + (half ? "はん" : ""); }); return { show: clock(h, half ? 30 : 0) + '<p class="g-prompt">' + B("What time is it?", "なんじ？") + '</p>', ans: a, opts: options(a, pool), say: a }; },
    verbs: function () { var v = pick(VERBS); return { show: '<p class="g-emoji">' + v[0] + '</p><p class="g-prompt">' + v[2] + '</p>', ans: v[1], opts: options(v[1], VERBS.map(function (x) { return x[1]; })), say: v[1] }; }
  };

  function initGame(box) {
    var kind = box.getAttribute("data-game"), make = MAKE[kind]; if (!make) return;
    var stage = box.querySelector(".g-stage"), opts = box.querySelector(".g-opts"), fb = box.querySelector(".g-fb"), sc = box.querySelector(".g-score");
    var round = 0, right = 0, q, locked = false, TOTAL = 8;
    function next() {
      if (round >= TOTAL) {
        stage.innerHTML = '<p class="g-done">' + B("You got " + right + " out of " + TOTAL + "!", TOTAL + "もん中 " + right + "もん せいかい！") + "</p>";
        opts.innerHTML = '<button type="button" class="btn g-again">' + B("Play again", "もう一回") + "</button>"; fb.innerHTML = ""; return;
      }
      round++; locked = false; q = make(); stage.innerHTML = q.show; fb.innerHTML = "";
      sc.textContent = round + " / " + TOTAL;
      opts.innerHTML = q.opts.map(function (o, i) {
        var sw = q.swatch ? q.swatch.filter(function (c) { return c[0] === o; })[0] : null;
        var label = q.labelOf ? q.labelOf[o] : o;
        if (sw) return '<button type="button" class="g-opt g-sw" data-v="' + o + '" style="--c:' + sw[1] + '" aria-label="' + sw[2] + '"></button>';
        return '<button type="button" class="g-opt' + (q.big ? " big" : "") + '" data-v="' + o + '" lang="ja">' + label + "</button>";
      }).join("");
      if (q.say && /g-replay/.test(q.show)) setTimeout(function () { speak(q.say); }, 250);
    }
    box.addEventListener("click", function (e) {
      if (e.target.closest(".g-again")) { round = 0; right = 0; next(); return; }
      if (e.target.closest(".g-replay")) { speak(q.say); return; }
      if (e.target.closest(".g-start")) { box.classList.add("on"); next(); return; }
      var b = e.target.closest(".g-opt"); if (!b || locked) return;
      if (b.getAttribute("data-v") === q.ans) {
        locked = true; right++; b.classList.add("ok"); burst(b); addStar(); speak(q.say);
        fb.innerHTML = '<span class="g-ok">' + B("Great! ⭐ +1", "せいかい！⭐ +1") + "</span>";
        setTimeout(next, 1100);
      } else {
        b.classList.add("ng"); b.disabled = true;
        fb.innerHTML = '<span class="g-ng">' + B("Not quite. Try again.", "おしい！もう一回。") + "</span>";
      }
    });
  }

  /* ---------- beat bars: one box per sound ---------- */
  function morae(w) { var out = []; for (var i = 0; i < w.length; i++) { var c = w[i]; if (/[ゃゅょぁぃぅぇぉャュョァィゥェォ]/.test(c) && out.length) out[out.length - 1] += c; else out.push(c); } return out; }
  function initBeats(el) {
    el.querySelectorAll(".beat-row").forEach(function (row) {
      var w = row.getAttribute("data-w"), m = morae(w);
      row.querySelector(".beats").innerHTML = m.map(function (x) { return "<i>" + x + "</i>"; }).join("");
      row.addEventListener("click", function () {
        var cells = row.querySelectorAll(".beats i"); speak(w, 0.7);
        cells.forEach(function (c, i) { c.classList.remove("on"); setTimeout(function () { c.classList.add("on"); }, 120 + i * 330); });
        setTimeout(function () { cells.forEach(function (c) { c.classList.remove("on"); }); }, 600 + cells.length * 330);
      });
    });
  }

  /* ---------- tracing pad ---------- */
  function initTrace(pad) {
    var cv = pad.querySelector("canvas"), ctx = cv.getContext("2d"), letterEl = pad.querySelector(".tr-letter"), drawing = false;
    function size() { var r = cv.getBoundingClientRect(), d = window.devicePixelRatio || 1; cv.width = r.width * d; cv.height = r.height * d; ctx.setTransform(d, 0, 0, d, 0, 0); ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.lineWidth = 10; ctx.strokeStyle = "#bc002d"; }
    size(); window.addEventListener("resize", size);
    function pos(e) { var r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    cv.addEventListener("pointerdown", function (e) { drawing = true; cv.setPointerCapture(e.pointerId); var p = pos(e); ctx.beginPath(); ctx.moveTo(p[0], p[1]); e.preventDefault(); });
    cv.addEventListener("pointermove", function (e) { if (!drawing) return; var p = pos(e); ctx.lineTo(p[0], p[1]); ctx.stroke(); e.preventDefault(); });
    ["pointerup", "pointercancel", "pointerleave"].forEach(function (t) { cv.addEventListener(t, function () { drawing = false; }); });
    function clear() { ctx.clearRect(0, 0, cv.width, cv.height); }
    pad.querySelector(".tr-clear").addEventListener("click", clear);
    pad.querySelector(".tr-done").addEventListener("click", function (e) { burst(e.currentTarget); addStar(); speak(letterEl.textContent); setTimeout(clear, 500); });
    document.addEventListener("click", function (e) {
      var k = e.target.closest && e.target.closest(".kana"); if (!k) return;
      letterEl.textContent = k.getAttribute("data-say"); clear();
    });
  }

  function start() {
    document.querySelectorAll(".game[data-game]").forEach(initGame);
    document.querySelectorAll(".beat-set").forEach(initBeats);
    document.querySelectorAll(".trace-pad").forEach(initTrace);
    showStars();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
