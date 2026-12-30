/* Discover Nippon: lesson tools (print, flashcards, quiz, read aloud, learned marks).
   No server, no login: progress stays in this browser (localStorage). */
(function () {
  "use strict";
  var JA = function () { return document.documentElement.lang === "ja"; };
  var T = function (en, ja) { return JA() ? ja : en; };
  var KEY_DONE = "dn-learned", KEY_PRINT = "dn-print";
  function load(k) { try { return JSON.parse(localStorage.getItem(k) || "[]"); } catch (e) { return []; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  /* ---------- Read aloud (Japanese voice) ---------- */
  var canSpeak = "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;
  function jaVoice() {
    var vs = canSpeak ? speechSynthesis.getVoices() : [];
    for (var i = 0; i < vs.length; i++) if (/^ja/i.test(vs[i].lang)) return vs[i];
    return null;
  }
  function speak(text, rate) {
    if (!canSpeak) return;
    speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(text);
    u.lang = "ja-JP"; u.rate = rate || 0.9;
    var v = jaVoice(); if (v) u.voice = v;
    speechSynthesis.speak(u);
  }
  function speakBtn(text) {
    var b = el("button", "say no-print");
    b.type = "button";
    b.setAttribute("aria-label", T("Listen", "読み上げ"));
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    b.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); speak(text); });
    return b;
  }
  function addSpeakers(root) {
    if (!canSpeak) return;
    root.querySelectorAll(".jline .ja").forEach(function (p) {
      if (p.querySelector(".say")) return;
      p.appendChild(speakBtn(sayText(p)));
    });
  }

  /* Japanese text without furigana (for reading aloud and the quiz) */
  function sayText(p) {
    if (p.getAttribute("data-say")) return p.getAttribute("data-say");
    var c = p.cloneNode(true);
    c.querySelectorAll("rt, rp, .say").forEach(function (x) { x.remove(); });
    return c.textContent.trim();
  }
  function rubyHTML(p) {
    var c = p.cloneNode(true);
    c.querySelectorAll(".say").forEach(function (x) { x.remove(); });
    return c.innerHTML.trim();
  }

  /* ---------- Lines of the lesson ---------- */
  function lessonLines() {
    var out = [];
    document.querySelectorAll("article .jline").forEach(function (d) {
      var ja = d.querySelector(".ja"), en = d.querySelector(".en"), ro = d.querySelector(".romaji");
      if (ja && en && ja.textContent.trim() && en.textContent.trim())
        out.push({ ja: sayText(ja), html: rubyHTML(ja), en: en.textContent.trim(), ro: ro ? ro.textContent.trim() : "" });
    });
    return out;
  }

  /* ---------- Flashcards ---------- */
  function flashcards(panel, lines) {
    var deck = shuffle(lines), total = lines.length, known = 0;
    panel.innerHTML = "";
    var head = el("div", "pr-head");
    var count = el("p", "pr-count");
    var bar = el("div", "pr-bar"); var fill = el("span"); bar.appendChild(fill);
    head.appendChild(count); head.appendChild(bar);
    var card = el("button", "flash"); card.type = "button";
    var front = el("div", "flash-front"), back = el("div", "flash-back");
    card.appendChild(front); card.appendChild(back);
    var hint = el("p", "pr-hint", T("Tap the card to see the meaning.", "カードを押すと意味が出ます。"));
    var row = el("div", "pr-row");
    var again = el("button", "pr-btn", T("Again", "もう一度")); again.type = "button";
    var got = el("button", "pr-btn primary", T("Got it", "覚えた")); got.type = "button";
    var listen = el("button", "pr-btn", T("Listen", "聞く")); listen.type = "button";
    row.appendChild(again); if (canSpeak) row.appendChild(listen); row.appendChild(got);
    panel.appendChild(head); panel.appendChild(card); panel.appendChild(hint); panel.appendChild(row);
    function show() {
      count.textContent = T(known + " of " + total + " learned", total + "枚中 " + known + "枚 覚えた");
      fill.style.width = Math.round(known / total * 100) + "%";
      if (!deck.length) {
        card.hidden = true; hint.hidden = true; row.innerHTML = "";
        var done = el("p", "pr-done", T("All done! おつかれさまでした。", "全部できました！おつかれさまでした。"));
        var re = el("button", "pr-btn primary", T("Start again", "もう一度はじめる")); re.type = "button";
        re.addEventListener("click", function () { flashcards(panel, lines); });
        row.appendChild(done); row.appendChild(re);
        return;
      }
      var c = deck[0];
      card.classList.remove("flipped");
      front.innerHTML = ""; back.innerHTML = "";
      var fj = el("p", "fj"); fj.innerHTML = c.html || ""; if (!c.html) fj.textContent = c.ja;
      front.appendChild(fj); front.lang = "ja";
      if (c.ro) back.appendChild(el("p", "fr", c.ro));
      back.appendChild(el("p", "fe", c.en));
    }
    card.addEventListener("click", function () { card.classList.toggle("flipped"); });
    again.addEventListener("click", function () { deck.push(deck.shift()); show(); });
    got.addEventListener("click", function () { deck.shift(); known++; show(); });
    listen.addEventListener("click", function () { if (deck[0]) speak(deck[0].ja); });
    show();
  }

  /* ---------- Quick quiz (instant feedback) ---------- */
  function quiz(panel, lines) {
    var qs = shuffle(lines).slice(0, Math.min(8, lines.length)), i = 0, score = 0;
    panel.innerHTML = "";
    var head = el("div", "pr-head"); var count = el("p", "pr-count");
    var bar = el("div", "pr-bar"); var fill = el("span"); bar.appendChild(fill);
    head.appendChild(count); head.appendChild(bar);
    var q = el("p", "quiz-q"); q.lang = "ja";
    var opts = el("div", "quiz-opts");
    var fb = el("p", "quiz-fb"); fb.setAttribute("aria-live", "polite");
    var next = el("button", "pr-btn primary", T("Next", "次へ")); next.type = "button"; next.hidden = true;
    panel.appendChild(head); panel.appendChild(el("p", "pr-hint", T("What does this mean?", "どういう意味ですか？")));
    panel.appendChild(q); panel.appendChild(opts); panel.appendChild(fb); panel.appendChild(next);
    function show() {
      count.textContent = T("Question " + (i + 1) + " of " + qs.length, qs.length + "問中 " + (i + 1) + "問目");
      fill.style.width = Math.round(i / qs.length * 100) + "%";
      var c = qs[i];
      q.innerHTML = c.html || ""; if (!c.html) q.textContent = c.ja; if (canSpeak) q.appendChild(speakBtn(c.ja));
      fb.textContent = ""; fb.className = "quiz-fb"; next.hidden = true;
      var wrong = shuffle(lines.filter(function (x) { return x.en !== c.en; })).slice(0, 3);
      opts.innerHTML = "";
      shuffle(wrong.concat([c])).forEach(function (o) {
        var b = el("button", "quiz-opt", o.en); b.type = "button";
        b.addEventListener("click", function () {
          opts.querySelectorAll("button").forEach(function (x) { x.disabled = true; if (x.textContent === c.en) x.classList.add("right"); });
          if (o === c) { score++; fb.textContent = T("Correct! せいかい！", "せいかい！"); fb.classList.add("ok"); }
          else { b.classList.add("wrong"); fb.textContent = T("Not quite. The answer is marked.", "ざんねん。正しい答えに色がついています。"); fb.classList.add("ng"); }
          next.hidden = false; next.focus();
        });
        opts.appendChild(b);
      });
    }
    next.addEventListener("click", function () {
      i++;
      if (i < qs.length) { show(); return; }
      fill.style.width = "100%";
      q.textContent = ""; opts.innerHTML = ""; next.hidden = true;
      count.textContent = T("Your score", "結果");
      fb.className = "quiz-fb big";
      fb.textContent = score + " / " + qs.length + "  " + (score === qs.length ? T("Perfect! すごい！", "満点！すごい！") : T("Nice work. Try again to beat it.", "よくできました。もう一度やってみましょう。"));
      var re = el("button", "pr-btn", T("Try again", "もう一度")); re.type = "button";
      re.addEventListener("click", function () { quiz(panel, lines); });
      panel.appendChild(re);
      if (score * 2 >= qs.length) setTimeout(function () { openMatcha(true, true); }, 900);
    });
    show();
  }

  /* ---------- Lesson page ---------- */
  function initLesson() {
    var tools = document.querySelector(".lesson-tools[data-slug]");
    if (!tools) return;
    var slug = tools.getAttribute("data-slug");
    addSpeakers(document);
    var lines = lessonLines();
    var panel = el("section", "practice no-print"); panel.id = "practice"; panel.hidden = true;
    var art = document.querySelector("article.culture");
    var hint = art && art.querySelector(".kanji-hint");
    if (art) art.insertBefore(panel, hint ? hint.nextSibling : art.firstChild); else tools.parentNode.insertBefore(panel, tools.nextSibling);
    function open(kind) {
      panel.hidden = false;
      tools.querySelectorAll(".tool").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-act") === kind); });
      (kind === "quiz" ? quiz : flashcards)(panel, lines);
      panel.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    var learned = tools.querySelector('[data-act="learned"]');
    function paintLearned() {
      var on = load(KEY_DONE).indexOf(slug) > -1;
      if (!learned) return;
      learned.setAttribute("aria-pressed", String(on));
      learned.classList.toggle("on", on);
      learned.innerHTML = on ? T("✓ Learned", "✓ 学習済み") : T("Mark as learned", "学習済みにする");
    }
    tools.addEventListener("click", function (e) {
      var b = e.target.closest("[data-act]"); if (!b) return;
      var act = b.getAttribute("data-act");
      if (act === "print") window.print();
      else if (act === "cards" || act === "quiz") open(act);
      else if (act === "learned") {
        var d = load(KEY_DONE), k = d.indexOf(slug);
        if (k > -1) d.splice(k, 1); else d.push(slug);
        save(KEY_DONE, d); paintLearned();
      }
    });
    paintLearned();
    if (location.hash === "#practice" && lines.length >= 4) open("quiz");
  }

  /* ---------- Lesson list: learned marks + choose for print ---------- */
  function initIndex() {
    var items = document.querySelectorAll(".cwrap[data-slug]");
    if (!items.length) return;
    var done = load(KEY_DONE), pick = load(KEY_PRINT);
    var n = 0;
    items.forEach(function (w) {
      var s = w.getAttribute("data-slug");
      if (done.indexOf(s) > -1) { n++; var p = w.querySelector(".done-pill"); if (p) p.hidden = false; w.classList.add("is-done"); }
      var cb = w.querySelector(".pick input");
      if (cb) cb.checked = pick.indexOf(s) > -1;
    });
    var stat = document.querySelector(".progress-stat");
    if (stat && n) { stat.hidden = false; stat.querySelector(".learned-n").textContent = n; }
    var bar = document.querySelector(".print-bar");
    function paint() {
      var p = load(KEY_PRINT);
      if (!bar) return;
      bar.hidden = !p.length;
      bar.querySelector(".n").textContent = p.length;
    }
    document.addEventListener("change", function (e) {
      if (!e.target.matches(".pick input")) return;
      var p = load(KEY_PRINT), s = e.target.value, k = p.indexOf(s);
      if (e.target.checked && k < 0) p.push(s);
      if (!e.target.checked && k > -1) p.splice(k, 1);
      save(KEY_PRINT, p); paint();
    });
    if (bar) bar.querySelector(".clear").addEventListener("click", function () {
      save(KEY_PRINT, []);
      document.querySelectorAll(".pick input").forEach(function (c) { c.checked = false; });
      paint();
    });
    paint();
  }

  /* ---------- Print pack ---------- */
  function initPack() {
    var art = document.querySelector(".print-pack");
    if (!art) return;
    var box = art.querySelector("[data-pack]");
    var list = load(KEY_PRINT).filter(function (s) { return /^[a-z0-9-]+$/.test(s); });
    var ws = art.querySelector("[data-ws]");
    if (ws) ws.addEventListener("change", function () { art.classList.toggle("no-ws", !ws.checked); });
    art.querySelector('[data-act="print"]').addEventListener("click", function () { window.print(); });
    if (!list.length) return;
    box.innerHTML = "";
    var parser = new DOMParser();
    Promise.all(list.map(function (s) {
      return fetch("culture-" + s + ".html").then(function (r) { return r.ok ? r.text() : ""; }).catch(function () { return ""; });
    })).then(function (docs) {
      docs.forEach(function (html, i) {
        if (!html) return;
        var d = parser.parseFromString(html, "text/html");
        var a = d.querySelector("main article") || d.querySelector("main");
        if (!a) return;
        a.querySelectorAll(".no-print, .support, .culture-nav, iframe, .yt, script").forEach(function (x) { x.remove(); });
        var sec = el("section", "pack-lesson");
        if (i) sec.classList.add("page-break");
        var hero = d.querySelector(".culture-hero h1, main h1");
        if (hero && !a.querySelector("h1")) sec.appendChild(hero.cloneNode(true));
        Array.prototype.slice.call(a.childNodes).forEach(function (n) { sec.appendChild(document.importNode(n, true)); });
        box.appendChild(sec);
      });
      var c = art.querySelector(".pack-count");
      if (!c) { c = el("p", "pack-count no-print"); art.insertBefore(c, box); }
      c.textContent = T(box.children.length + " lessons ready to print.", box.children.length + "件のレッスンを印刷できます。");
    });
  }

  /* ---------- Matcha box: pick an amount, the bowl fills ---------- */
  var openMatcha = function () {};
  function initMatcha() {
    document.querySelectorAll(".matcha").forEach(function (m) {
      m.addEventListener("click", function (e) {
        var b = e.target.closest(".m-amt"); if (!b) return;
        m.setAttribute("data-level", b.getAttribute("data-level"));
        m.querySelectorAll(".m-amt").forEach(function (x) { var on = x === b; x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on)); });
        m.classList.add("in"); m.classList.remove("whisking"); void m.offsetWidth; m.classList.add("whisking");
      });
    });
    var wrap = document.querySelector(".m-float");
    if (!wrap || !wrap.querySelector(".m-fab")) return;
    var fab = wrap.querySelector(".m-fab"), pop = wrap.querySelector(".m-pop"), key = "dn-matcha-closed:" + location.pathname;
    var closed = false;
    try { closed = sessionStorage.getItem(key) === "1"; } catch (e) {}
    function showFab() { if (!closed) wrap.hidden = false; }
    function setOpen(on, cheer) {
      if (closed && !cheer) return;
      wrap.hidden = false;
      pop.hidden = !on; fab.setAttribute("aria-expanded", String(on));
      pop.querySelector(".m-cheer").hidden = !cheer;
      if (on) { pop.classList.remove("in"); void pop.offsetWidth; pop.classList.add("in"); }
    }
    openMatcha = setOpen;
    fab.addEventListener("click", function () { setOpen(pop.hidden, false); });
    pop.querySelector(".m-close").addEventListener("click", function () {
      closed = true; wrap.hidden = true;
      try { sessionStorage.setItem(key, "1"); } catch (e) {}
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) setOpen(false); });
    /* Not at first: only after the reader has scrolled a good part of the page, or stayed a while. */
    var shown = false;
    function check() {
      if (shown) return;
      var h = document.documentElement, depth = (h.scrollTop + innerHeight) / h.scrollHeight;
      if (depth > 0.4) { shown = true; showFab(); }
    }
    addEventListener("scroll", check, { passive: true });
    setTimeout(function () { if (!shown) { shown = true; showFab(); } }, 45000);
    /* Hide the floating button while the box at the end of the page is on screen. */
    var box = document.querySelector(".matcha.mini");
    if (box && "IntersectionObserver" in window) new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (pop.hidden) fab.style.visibility = en.isIntersecting ? "hidden" : ""; });
    }).observe(box);
  }

  /* ---------- Thank-you after a tip: steam turns into ありがとう ---------- */
  function initThanks() {
    if (new URLSearchParams(location.search).get("thanks") !== "1") return;
    var f = document.createElement("link");
    f.rel = "stylesheet";
    f.href = "https://fonts.googleapis.com/css2?family=Yuji+Syuku&text=" + encodeURIComponent("ありがとう") + "&display=swap";
    document.head.appendChild(f);
    var t = el("div", "thanks");
    t.setAttribute("role", "status");
    t.innerHTML = '<svg viewBox="0 0 520 260" aria-hidden="true"><g class="t-steam"><path d="M200 230c-20-26 20-40 0-70s20-44 0-70"/><path d="M260 236c-20-26 20-40 0-70s20-44 0-70"/><path d="M320 230c-20-26 20-40 0-70s20-44 0-70"/></g>' +
      '<text class="t-word" x="260" y="140" text-anchor="middle">ありがとう</text><text class="t-en" x="260" y="185" text-anchor="middle">Thank you for the matcha 🍵</text></svg>';
    var sr = el("span", "sr-only", T("Thank you for your support!", "応援ありがとうございます！")); t.appendChild(sr);
    t.addEventListener("click", function () { t.remove(); });
    t.addEventListener("animationend", function (e) { if (e.target === t) t.remove(); });
    document.body.appendChild(t);
    var m = document.querySelector(".matcha.mini");
    if (m) { m.classList.add("in"); }
    try { var u = new URL(location.href); u.searchParams.delete("thanks"); history.replaceState(null, "", u.toString()); } catch (e) {}
  }

  /* ---------- Furigana on/off + tap a kanji for its dictionary entry ---------- */
  var KEY_FURI = "dn-furi", kanjiData = null, kanjiLoading = null;
  function setFuri(on) {
    document.documentElement.classList.toggle("furi-off", !on);
    document.querySelectorAll('[data-act="furi"]').forEach(function (b) { b.setAttribute("aria-pressed", String(on)); b.classList.toggle("on", on); });
    try { localStorage.setItem(KEY_FURI, on ? "1" : "0"); } catch (e) {}
  }
  function setEn(on) {
    document.documentElement.classList.toggle("show-en", on);
    document.querySelectorAll('[data-act="en"]').forEach(function (b) { b.setAttribute("aria-pressed", String(on)); });
    try { localStorage.setItem("dn-en", on ? "1" : "0"); } catch (e) {}
  }
  function loadKanji() {
    if (kanjiData) return Promise.resolve(kanjiData);
    if (!kanjiLoading) kanjiLoading = fetch("data/kanji.json").then(function (r) { return r.json(); }).then(function (d) { kanjiData = d; return d; }).catch(function () { return {}; });
    return kanjiLoading;
  }
  var pop = null;
  function closePop() { if (pop) { pop.remove(); pop = null; } }
  function jlptLabel(j) { return { "4": "N5", "3": "N4", "2": "N3–N2", "1": "N1" }[j] || ""; }
  function showKanji(target) {
    var isRuby = target.tagName === "RUBY";
    var word = isRuby ? sayText(target) : target.textContent;
    var reading = isRuby && target.querySelector("rt") ? target.querySelector("rt").textContent : "";
    if (isRuby) target.classList.add("show");
    closePop();
    pop = el("div", "kpop"); pop.setAttribute("role", "dialog");
    var x = el("button", "kpop-x", "×"); x.type = "button"; x.setAttribute("aria-label", T("Close", "閉じる"));
    x.addEventListener("click", closePop);
    var head = el("div", "kpop-head");
    var w = el("p", "kpop-word", word); w.lang = "ja";
    head.appendChild(w);
    if (reading) head.appendChild(el("p", "kpop-read", reading));
    if (canSpeak) head.appendChild(speakBtn(reading || word));
    pop.appendChild(x); pop.appendChild(head);
    var body = el("div", "kpop-body", T("Loading…", "読みこみ中…"));
    pop.appendChild(body);
    document.body.appendChild(pop);
    var r = target.getBoundingClientRect();
    var top = r.bottom + window.pageYOffset + 8, left = Math.max(12, Math.min(r.left + window.pageXOffset, window.pageXOffset + document.documentElement.clientWidth - 332));
    pop.style.top = top + "px"; pop.style.left = left + "px";
    loadKanji().then(function (d) {
      body.innerHTML = "";
      word.split("").filter(function (ch) { return /[\u4e00-\u9fff々]/.test(ch); }).forEach(function (ch) {
        var e = d[ch]; if (!e) return;
        var row = el("div", "kpop-k");
        var big = el("span", "kpop-ch", ch); big.lang = "ja";
        var info = el("div", "kpop-info");
        if (e.m) info.appendChild(el("p", "kpop-mean", e.m.join(", ")));
        if (e.on) info.appendChild(el("p", "kpop-r", T("On: ", "音読み：") + e.on.join("・")));
        if (e.kun) info.appendChild(el("p", "kpop-r", T("Kun: ", "訓読み：") + e.kun.map(function (k) { return k.replace(/\.(.+)$/, "（$1）"); }).join("・")));
        var meta = [e.s + T(" strokes", "画")];
        if (e.j) meta.push("JLPT " + jlptLabel(e.j));
        if (e.g) meta.push(T("Grade ", "学年 ") + e.g);
        info.appendChild(el("p", "kpop-meta", meta.join(" · ")));
        var a = el("a", "kpop-more", T("More on Jisho >", "Jishoで詳しく >"));
        a.href = "https://jisho.org/search/" + encodeURIComponent(ch + " #kanji"); a.target = "_blank"; a.rel = "noopener";
        info.appendChild(a);
        row.appendChild(big); row.appendChild(info); body.appendChild(row);
      });
      if (!body.children.length) body.textContent = "";
    });
  }
  function initKanji() {
    var art = document.querySelector("article.culture");
    if (!art) return;
    var saved = "1"; try { saved = localStorage.getItem(KEY_FURI) || "1"; } catch (e) {}
    setFuri(saved !== "0");
    var en = "0"; try { en = localStorage.getItem("dn-en") || "0"; } catch (e) {}
    setEn(en === "1");
    document.addEventListener("click", function (e) {
      var b = e.target.closest('[data-act="furi"]');
      var be = e.target.closest('[data-act="en"]');
      if (be) { setEn(!document.documentElement.classList.contains("show-en")); return; }
      if (b) { setFuri(document.documentElement.classList.contains("furi-off")); document.querySelectorAll("ruby.show").forEach(function (r) { r.classList.remove("show"); }); return; }
      if (pop && pop.contains(e.target)) return;
      var k = e.target.closest("article.culture ruby, article.culture .kj, .practice ruby, .practice .kj");
      if (k && !e.target.closest(".say")) { e.preventDefault(); showKanji(k); return; }
      closePop();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closePop(); });
  }

  /* ---------- Reading progress + table of contents ---------- */
  function initProgress() {
    var bar = document.querySelector(".lx-progress span"), art = document.querySelector("article.culture");
    if (!bar || !art) return;
    var links = Array.prototype.slice.call(document.querySelectorAll(".lx-toc a"));
    var heads = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
    var ticking = false;
    function update() {
      ticking = false;
      var r = art.getBoundingClientRect(), total = r.height - innerHeight * 0.5;
      var done = Math.min(1, Math.max(0, -r.top / (total > 0 ? total : 1)));
      bar.style.width = (done * 100).toFixed(1) + "%";
      var cur = -1;
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 140) cur = i; });
      links.forEach(function (a, i) { a.classList.toggle("on", i === cur); });
    }
    addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    addEventListener("resize", update);
    update();
  }

  /* ---------- Multiple choice (reading questions) ---------- */
  function initMcq() {
    Array.prototype.forEach.call(document.querySelectorAll(".mcq"), function (box) {
      var ans = +box.getAttribute("data-ans"), fb = box.querySelector(".mcq-fb");
      var btns = box.querySelectorAll(".mcq-opt");
      Array.prototype.forEach.call(btns, function (b, i) {
        b.addEventListener("click", function () {
          if (box.classList.contains("done")) return;
          if (i + 1 === ans) {
            b.classList.add("right"); box.classList.add("done");
            fb.textContent = jaMode() ? "正解！" : "Correct!";
          } else {
            b.classList.add("wrong");
            fb.textContent = jaMode() ? "ざんねん。もう一度どうぞ。" : "Not quite. Try again.";
          }
        });
      });
    });
  }
  function jaMode() { return document.documentElement.getAttribute("lang") === "ja" || document.documentElement.classList.contains("lang-ja"); }

  /* ---------- Likes: one per person per lesson, the same count for everyone (Firebase Firestore) ---------- */
  function initLikes() {
    var btns = document.querySelectorAll("[data-like]"), pills = document.querySelectorAll("[data-like-count]");
    if (!btns.length && !pills.length) return;
    var KEY = "dn-liked";
    var liked = {}; try { liked = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
    function mark() {
      Array.prototype.forEach.call(btns, function (b) {
        var on = !!liked[b.getAttribute("data-like")];
        b.setAttribute("aria-pressed", String(on)); b.classList.toggle("on", on);
      });
    }
    function show(counts) {
      Array.prototype.forEach.call(btns, function (b) {
        var n = counts[b.getAttribute("data-like")], el = b.querySelector(".like-n");
        if (el && n) { el.textContent = n; el.hidden = false; }
      });
      Array.prototype.forEach.call(pills, function (p) {
        var n = counts[p.getAttribute("data-like-count")];
        if (n) { p.querySelector("b").textContent = n; p.hidden = false; }
      });
    }
    mark();
    fetch("data/likes.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (cfg) {
      var on = cfg.projectId && cfg.apiKey;
      var base = on ? "https://firestore.googleapis.com/v1/projects/" + encodeURIComponent(cfg.projectId) + "/databases/(default)/documents" : "";
      var docName = function (s) { return "projects/" + cfg.projectId + "/databases/(default)/documents/likes/" + s; };
      var slugs = {};
      Array.prototype.forEach.call(btns, function (b) { slugs[b.getAttribute("data-like")] = 1; });
      Array.prototype.forEach.call(pills, function (p) { slugs[p.getAttribute("data-like-count")] = 1; });
      var counts = {};
      if (on) {
        fetch(base + ":batchGet?key=" + encodeURIComponent(cfg.apiKey), { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ documents: Object.keys(slugs).map(docName) }) })
          .then(function (r) { return r.json(); })
          .then(function (rows) {
            (rows || []).forEach(function (row) {
              if (row.found) counts[row.found.name.split("/").pop()] = +((row.found.fields || {}).n || {}).integerValue || 0;
            });
            show(counts);
          }).catch(function () {});
      }
      Array.prototype.forEach.call(btns, function (b) {
        b.addEventListener("click", function () {
          var s = b.getAttribute("data-like");
          if (liked[s]) return;                      // one like per person on this device
          liked[s] = Date.now();
          try { localStorage.setItem(KEY, JSON.stringify(liked)); } catch (e) {}
          mark();
          counts[s] = (counts[s] || 0) + 1; show(counts);
          b.classList.add("pop"); setTimeout(function () { b.classList.remove("pop"); }, 600);
          if (on) fetch(base + ":commit?key=" + encodeURIComponent(cfg.apiKey), { method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ writes: [{ transform: { document: docName(s), fieldTransforms: [{ fieldPath: "n", increment: { integerValue: "1" } }] } }] }) }).catch(function () {});
        });
      });
    }).catch(function () {});
  }

  /* ---------- Kana chart: tap a letter to hear it ---------- */
  function initKana() {
    document.addEventListener("click", function (e) {
      var k = e.target.closest && e.target.closest(".kana");
      if (!k) return;
      speak(k.getAttribute("data-say"), 0.8);
      k.classList.add("said"); setTimeout(function () { k.classList.remove("said"); }, 500);
    });
  }

  var started = false;
  function start() { if (started) return; started = true; initLesson(); initIndex(); initPack(); initMatcha(); initThanks(); initKanji(); initProgress(); initMcq(); initLikes(); initKana(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  if (canSpeak) speechSynthesis.onvoiceschanged = function () {};
})();

/* ---------- Newsletter box (bottom right): pick a prefecture, get its news by email ---------- */
(function () {
  "use strict";
  function start() {
    var w = document.querySelector(".nl-float");
    if (!w) return;
    var tab = w.querySelector(".nl-tab"), form = w.querySelector(".nl-form"), x = w.querySelector(".nl-x"), msg = w.querySelector(".nl-msg");
    var key = "dn-nl-closed";
    try { var c = Number(localStorage.getItem(key) || 0); if (c && Date.now() - c < 7 * 864e5) { w.hidden = true; return; } } catch (e) {}
    function ja() { return document.documentElement.getAttribute("lang") === "ja"; }
    function setOpen(on) {
      form.hidden = !on; tab.setAttribute("aria-expanded", String(on)); w.classList.toggle("open", on);
      if (on) { var s = form.querySelector("select"); if (s) s.focus(); }
    }
    tab.addEventListener("click", function () { setOpen(form.hidden); });
    x.addEventListener("click", function () {
      w.hidden = true;
      try { localStorage.setItem(key, String(Date.now())); } catch (e) {}
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !form.hidden) setOpen(false); });
    // on a prefecture page, that prefecture is chosen already
    var m = /sightseeing-([a-z-]+)\.html/.exec(location.pathname);
    var sel = form.querySelector("select");
    if (m && sel) {
      var want = m[1].replace(/-/g, " ").toLowerCase();
      for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value.toLowerCase() === want) sel.selectedIndex = i;
    }
    form.addEventListener("submit", function (e) {
      if (!form.getAttribute("data-ready")) {
        e.preventDefault();
        msg.textContent = ja() ? "登録の受付はもうすぐ始まります。" : "Sign-up opens soon.";
        return;
      }
      setTimeout(function () {
        msg.textContent = ja() ? "あと少し：届いたメールで登録を確かめてください。" : "Almost done: please confirm in the email we just sent.";
        form.reset();
      }, 300);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();

/* ---------- Matcha box (bottom right): open it, pick an amount, go to the secure page ---------- */
(function () {
  "use strict";
  function start() {
    var w = document.querySelector(".mt-float");
    if (!w) return;
    var tab = w.querySelector(".mt-tab"), pop = w.querySelector(".mt-pop"), x = w.querySelector(".mt-x");
    var key = "dn-mt-closed";
    try { if (sessionStorage.getItem(key) === "1") { w.hidden = true; return; } } catch (e) {}
    function setOpen(on) { pop.hidden = !on; tab.setAttribute("aria-expanded", String(on)); w.classList.toggle("open", on); }
    tab.addEventListener("click", function () { setOpen(pop.hidden); });
    x.addEventListener("click", function () { w.hidden = true; try { sessionStorage.setItem(key, "1"); } catch (e) {} });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) setOpen(false); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
