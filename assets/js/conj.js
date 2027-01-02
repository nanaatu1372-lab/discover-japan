/* Japanese conjunctions (接続詞カード): Nihongo Michi's practice set, split by level (her ask, 1-2).
   The page lists every practice with its level; the level buttons (app.js initFilters) show one level.
   A practice opens in place by its hash, like #quiz or #news-2. The content is in data/conjunctions.json. */
(function () {
  "use strict";
  var root = document.getElementById("cj-view");
  if (!root) return;
  var home = document.getElementById("cj-home");
  var D, UI, lists, secById, themeJa;
  var SINGLE = ["cards", "quiz", "level", "apguide"];
  var LVNAME = { n4: "N4", n3: "N3", n2: "N2" };
  var visited = {};
  try { visited = JSON.parse(localStorage.getItem("dn-conj-seen") || "{}") || {}; } catch (e) { visited = {}; }
  function see(k) { visited[k] = 1; try { localStorage.setItem("dn-conj-seen", JSON.stringify(visited)); } catch (e) {} }
  function strip(h) { return String(h || "").replace(/<rt>.*?<\/rt>/g, "").replace(/<[^>]+>/g, ""); }
  function shuffle(a) { return a.map(function (x) { return [Math.random(), x]; }).sort(function (p, q) { return p[0] - q[0]; }).map(function (p) { return p[1]; }); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function fgT(s) { return (D.T && D.T[s]) || s; }
  function curLevel() {
    var c = document.querySelector(".level-pick .chip.on");
    return c ? c.getAttribute("data-filter") : "all";
  }
  function itemized(id) { return id in lists; }
  /* pay-once pass (her ask, 1-2): N3/N2 practice opens with the pass; the first item of each stays free */
  function P() { return window.DNPass && window.DNPass.locked(); }
  function paidSec(s) { return String(s.lv || "").split(/\s+/).indexOf("n4") < 0; }
  var uid = 0;

  /* ---------- routing ---------- */
  function parse() {
    var h = (location.hash || "").slice(1);
    if (h[0] === "/") h = h.slice(1).replace("/", "-");
    var p = h.split("-");
    return { sec: p[0] || "", n: p[1] ? parseInt(p[1], 10) : 0 };
  }
  function go(h) { location.hash = h; }
  document.addEventListener("click", function (e) {
    var lk = e.target.closest && e.target.closest('a[href^="#/"]');
    if (lk && root.contains(lk)) { e.preventDefault(); go(lk.getAttribute("href").slice(2).split("/").filter(Boolean).join("-")); }
  });

  function render(keepScroll) {
    var r = parse();
    var s = secById[r.sec];
    if (!s) {
      root.hidden = true; root.innerHTML = "";
      if (home) home.hidden = false;
      return;
    }
    if (home) home.hidden = true;
    root.hidden = false;
    var off = document.body.classList.contains("cj-nofg");
    var fromLv = /[?&]lv=(n[2-4])/.exec(location.search);
    var LVPAGE = { n4: ["japanese-beginner.html", "Beginner lessons", "初級のレッスン"], n3: ["japanese-intermediate.html", "Intermediate lessons", "中級のレッスン"], n2: ["japanese-advanced.html", "Advanced lessons", "上級のレッスン"] };
    var back = fromLv ? '<a href="' + LVPAGE[fromLv[1]][0] + '#conjunctions">&lt; <span data-lang="en">' + LVPAGE[fromLv[1]][1] + '</span><span data-lang="ja">' + LVPAGE[fromLv[1]][2] + '</span></a>'
      : '<a href="#/">&lt; <span data-lang="en">All practice</span><span data-lang="ja">練習の一覧</span></a>';
    var h = '<div class="cj-back">' + back +
      '<button type="button" class="cj-btn cj-fg" aria-pressed="' + !off + '"><span data-lang="en" data-fg data-on="Furigana on" data-off="Furigana off">Furigana ' + (off ? "off" : "on") + '</span>' +
      '<span data-lang="ja" data-fg data-on="ふりがな ON" data-off="ふりがな OFF">ふりがな ' + (off ? "OFF" : "ON") + '</span></button></div>';
    root.innerHTML = h + '<div class="cj-main"></div>';
    var m = root.querySelector(".cj-main");
    var L = lists[r.sec];
    if (SINGLE.indexOf(r.sec) >= 0 && paidSec(s) && P()) { m.innerHTML = head(s, s.title, s.desc); m.appendChild(window.DNPass.box()); }
    else if (SINGLE.indexOf(r.sec) >= 0) { see(r.sec); singlePage(m, s); }
    else if (!r.n || r.n < 1 || r.n > L.length) indexPage(m, s);
    else if (r.n > 1 && paidSec(s) && P()) { m.innerHTML = head(s, s.title, ""); m.appendChild(window.DNPass.box()); }
    else { see(r.sec + "/" + r.n); itemPage(m, s, r.n); }
    document.title = strip(s.title) + (r.n ? " " + r.n : "") + " | Japanese conjunctions | Discover Nippon";
    widths(root);
    if (keepScroll !== true) {
      var top = root.getBoundingClientRect().top + window.pageYOffset - 80;
      window.scrollTo(0, Math.max(0, top));
    }
  }
  function widths(n) { n.querySelectorAll("[data-w]").forEach(function (x) { x.style.width = x.getAttribute("data-w") + "%"; }); }

  function head(s, title, meta) {
    return '<div class="cj-ph"><p class="eyebrow">' + esc(s.en) + ' · <span class="cj-lv">' + lvTags(s.lv) + '</span></p><h2>' + title + '</h2></div>' + (meta ? '<p class="cj-meta">' + meta + "</p>" : "");
  }
  function lvTags(lv) { return String(lv).split(" ").map(function (x) { return LVNAME[x] || x; }).join(" · "); }

  /* ---------- lists ---------- */
  function indexPage(m, s) {
    var L = lists[s.id];
    var h = head(s, s.title, s.desc) + '<p class="cj-pick">' + UI.pick + "</p>";
    if (["news", "culture", "books", "apmail", "apstory", "appres"].indexOf(s.id) >= 0) {
      h += '<ol class="cj-items">' + L.map(function (it, i) {
        var seen = visited[s.id + "/" + (i + 1)];
        var sub = s.id === "news" ? it.date : (s.id === "books" ? it.author + "・" + it.era : "");
        return '<li><a class="cj-item' + (seen ? " seen" : "") + '" href="#/' + s.id + "/" + (i + 1) + '"><span class="n">' + (i + 1) + '</span><span class="t">' + it.title + (sub ? '<small>' + sub + "</small>" : "") + '</span><span class="go">' + (seen ? UI.visited + " " : "") + "&gt;</span></a></li>";
      }).join("") + "</ol>";
    } else {
      h += '<div class="cj-nums">' + L.map(function (it, i) {
        var seen = visited[s.id + "/" + (i + 1)];
        var sm = s.id === "fix" ? strip(it.label) : s.id === "sum" ? strip(it.type).slice(0, 6) : (s.id === "story" ? strip(it.connective).split("・")[0] : "");
        return '<a class="cj-num' + (seen ? " seen" : "") + '" href="#/' + s.id + "/" + (i + 1) + '">' + (i + 1) + (sm ? "<small>" + esc(sm) + "</small>" : "") + "</a>";
      }).join("") + "</div>";
    }
    m.innerHTML = h;
  }
  function numBar(s, n) {
    var L = lists[s.id], h = '<nav class="cj-numbar" aria-label="Questions">';
    for (var i = 1; i <= L.length; i++) h += '<a href="#/' + s.id + "/" + i + '" class="' + (i === n ? "on" : (visited[s.id + "/" + i] ? "seen" : "")) + '"' + (i === n ? ' aria-current="page"' : "") + ">" + i + "</a>";
    return h + "</nav>";
  }
  function pager(s, n) {
    var L = lists[s.id];
    var prev = n > 1 ? '<a class="cj-btn" href="#/' + s.id + "/" + (n - 1) + '">&lt; ' + strip(UI.prev).replace(/[←→]/g, "").trim() + "</a>" : "<span></span>";
    var next = n < L.length ? '<a class="cj-btn dark" href="#/' + s.id + "/" + (n + 1) + '">' + strip(UI.next).replace(/[←→]/g, "").trim() + " &gt;</a>" : '<a class="cj-btn dark" href="#/' + s.id + '">' + UI.list + " &gt;</a>";
    return '<div class="cj-pn">' + prev + '<a class="cj-btn" href="#/' + s.id + '">' + UI.list + "</a>" + next + "</div>";
  }

  /* ---------- shared widgets ---------- */
  function practice(o) {
    var id = "cjp" + (++uid);
    var chips = (o.chips || []).map(function (c) { return '<button type="button" class="cj-chip" data-w="" data-word="' + esc(c[0]) + '" data-mode="' + (c[1] || "start") + '">' + (D.CH[c[0]] || esc(c[0])) + "</button>"; }).join("");
    var html = '<div class="cj-practice" id="' + id + '">' +
      (o.instr ? '<p class="cj-small">' + o.instr + "</p>" : "") +
      (o.ruby ? '<button type="button" class="cj-btn" data-a="ruby" aria-expanded="false">ふりがなつきで<ruby>読<rt>よ</rt></ruby>む</button><div class="cj-rubybox" hidden><p class="lbl">ふりがなつきの<ruby>文<rt>ぶん</rt></ruby>（<ruby>読<rt>よ</rt></ruby>むだけ）</p><div class="cj-passage">' + o.ruby + "</div></div>" : "") +
      (chips ? '<div class="cj-chips">' + chips + "</div>" : "") +
      '<textarea lang="ja" placeholder="' + esc(strip(o.ph || "")) + '" rows="' + (o.rows || 3) + '">' + esc(o.init || "") + "</textarea>" +
      '<div class="cj-cnt"><span class="c">0字</span><span>' + (o.notarget ? "" : UI.target + "：" + o.min + "〜" + o.max + UI.chars) + "</span></div>" +
      '<div class="cj-btns">' + (o.init ? '<button type="button" class="cj-btn" data-a="reset">' + D.T.fix_reset + "</button>" : "") + '<button type="button" class="cj-btn" data-a="clear">' + UI.clear + '</button><button type="button" class="cj-btn dark" data-a="model">' + (o.btn || UI.model) + "</button></div>" +
      '<div class="cj-model" hidden><p class="lbl">' + (o.tag || UI.model_tag) + (o.used ? "（" + UI.used + "：" + o.used + "）" : "") + "</p>" + o.model + "</div></div>";
    return { html: html, bind: function () { bindPractice(id, o); } };
  }
  function toggle(el) { el.hidden = !el.hidden; return !el.hidden; }
  function bindPractice(id, o) {
    var box = document.getElementById(id); if (!box) return;
    var ta = box.querySelector("textarea"), c = box.querySelector(".c"), md = box.querySelector(".cj-model");
    function upd() { var n = ta.value.length; c.textContent = n + "字"; c.className = "c " + (o.notarget ? "" : (n >= o.min && n <= o.max ? "ok" : (n ? "warn" : ""))); }
    ta.addEventListener("input", upd); upd();
    box.querySelectorAll(".cj-chip").forEach(function (b) {
      b.addEventListener("click", function () {
        var w = b.getAttribute("data-word");
        if (b.getAttribute("data-mode") === "cursor") { var p = ta.selectionStart || ta.value.length; ta.value = ta.value.slice(0, p) + w + ta.value.slice(p); }
        else if (ta.value.indexOf(w) !== 0) ta.value = w + ta.value;
        ta.focus(); upd();
      });
    });
    var rb = box.querySelector("[data-a=ruby]"), rbx = box.querySelector(".cj-rubybox");
    if (rb) rb.addEventListener("click", function () { rb.setAttribute("aria-expanded", String(toggle(rbx))); });
    var rs = box.querySelector("[data-a=reset]"); if (rs) rs.addEventListener("click", function () { ta.value = o.init; upd(); });
    box.querySelector("[data-a=clear]").addEventListener("click", function () { ta.value = ""; upd(); });
    box.querySelector("[data-a=model]").addEventListener("click", function () { toggle(md); });
  }
  function mcq(q, onDone) {
    var id = "cjm" + (++uid);
    var opts = shuffle(q.options);
    var html = '<div class="cj-mcq" id="' + id + '"><div class="cj-q">' + q.context.replace("___", '<span class="cj-blank">？</span>') + '</div><div class="cj-opts">' +
      opts.map(function (o) { return '<button type="button" class="cj-opt" data-o="' + encodeURIComponent(strip(o)) + '">' + o + "</button>"; }).join("") + '</div><p class="cj-fb" aria-live="polite"></p></div>';
    return { html: html, bind: function () {
      var box = document.getElementById(id); if (!box) return;
      box.querySelectorAll(".cj-opt").forEach(function (b) {
        b.addEventListener("click", function () {
          var ok = decodeURIComponent(b.getAttribute("data-o")) === strip(q.correct);
          box.querySelectorAll(".cj-opt").forEach(function (x) { x.disabled = true; if (decodeURIComponent(x.getAttribute("data-o")) === strip(q.correct)) x.classList.add("correct"); });
          if (!ok) b.classList.add("wrong");
          box.querySelector(".cj-fb").innerHTML = '<b class="' + (ok ? "ok" : "ng") + '">' + (ok ? UI.ok : UI.ng) + "</b> " + q.explain;
          if (onDone) onDone(ok);
        });
      });
    } };
  }
  function quizFlow(m, items) {
    var cur = 0, score = 0;
    var wrap = document.createElement("div");
    wrap.className = "cj-box";
    m.appendChild(wrap);
    function show() {
      if (cur >= items.length) {
        var pct = score / items.length;
        var msg = pct >= .9 ? UI.high : (pct >= .6 ? UI.mid : UI.low);
        wrap.innerHTML = '<div class="cj-center"><p>' + UI.done + '</p><p class="cj-score">' + score + " / " + items.length + "</p><p>" + msg + '</p><p><button type="button" class="cj-btn dark" data-a="again">' + UI.restart + "</button></p></div>";
        wrap.querySelector("[data-a=again]").addEventListener("click", function () { cur = 0; score = 0; show(); });
        return;
      }
      var q = mcq(items[cur], function (ok) { if (ok) score++; wrap.querySelector(".nx").hidden = false; });
      wrap.innerHTML = '<div class="cj-prog"><i data-w="' + (cur / items.length * 100) + '"></i></div><p class="cj-small">' + UI.q + " " + (cur + 1) + " / " + items.length + "</p>" + q.html + '<div class="cj-btns"><button type="button" class="cj-btn dark nx" hidden>' + strip(UI.next).replace(/[←→]/g, "").trim() + " &gt;</button></div>";
      widths(wrap);
      q.bind();
      wrap.querySelector(".nx").addEventListener("click", function () { cur++; show(); });
    }
    show();
  }

  /* ---------- single pages ---------- */
  function cardsHtml() {
    var lv = curLevel();
    var cs = D.cards.filter(function (c) { return lv === "all" || c.lv === lv; });
    if (!cs.length) cs = D.cards;
    var lk = P();
    return '<div class="cj-cards">' + cs.map(function (c) {
      if (lk && c.lv !== "n4") return '<article class="cj-card pw-card"><p class="cj-card-lv">' + LVNAME[c.lv] + '</p><h3 class="word" lang="ja">' + c.word + '</h3><p class="en">' + esc(c.en) + '</p><p class="cj-small"><span data-lang="en">Examples and notes open with the pass.</span><span data-lang="ja">例文と説明は、パスで開きます。</span></p></article>';
      return '<article class="cj-card"><p class="cj-card-lv">' + LVNAME[c.lv] + '</p><h3 class="word" lang="ja">' + c.word + '</h3><p class="en">' + esc(c.en) + "</p>" +
        c.ex.map(function (e) { return '<p class="ex" lang="ja">' + e[0] + "</p>" + (e[1] ? '<p class="ex-en">' + esc(e[1]) + "</p>" : ""); }).join("") +
        (c.sp ? '<dl class="cj-use"><div><dt><span data-lang="en">Speaking</span><span data-lang="ja">話すとき</span></dt><dd lang="ja">' + esc(c.sp) + '</dd></div><div><dt><span data-lang="en">Writing</span><span data-lang="ja">書くとき</span></dt><dd lang="ja">' + esc(c.wr) + "</dd></div></dl>" : "") +
        '<p class="note" lang="ja">' + c.note + "</p></article>";
    }).join("") + "</div>" + (lv !== "all" ? '<p class="cj-small"><span data-lang="en">Showing the ' + LVNAME[lv] + ' cards. To see all 8, go back to the list and choose All.</span><span data-lang="ja">' + LVNAME[lv] + 'のカードだけを出しています。8まい全部は、一覧にもどって「すべて」を選ぶと見られます。</span></p>' : "");
  }
  function singlePage(m, s) {
    m.innerHTML = head(s, s.title, s.desc);
    if (s.id === "cards") {
      m.insertAdjacentHTML("beforeend", cardsHtml() + '<div class="cj-pn"><span></span><a class="cj-btn dark" href="#/quiz">' + secById.quiz.title + " &gt;</a></div>");
      if (P() && curLevel() !== "n4") m.insertBefore(window.DNPass.box(), m.querySelector(".cj-pn"));
    } else if (s.id === "quiz") quizFlow(m, D.questions);
    else if (s.id === "level") quizFlow(m, D.level);
    else if (s.id === "apguide") apGuide(m);
  }
  function apGuide(m) {
    var h = '<div class="cj-box"><h3>' + D.T_ap.exam_title + "</h3>" + D.T_ap.exam + "</div>";
    h += '<div class="cj-box"><h3>' + D.T_ap.theme_title + '</h3><p class="cj-small">テーマを<ruby>押<rt>お</rt></ruby>すと、くわしく<ruby>見<rt>み</rt></ruby>られます。</p><div class="cj-themes">' + D.ap.themes.map(function (t, i) { return '<button type="button" class="cj-theme" data-i="' + i + '"><b>' + esc(t[0]) + "</b>" + t[1] + '<span class="cj-small">' + t[2] + "</span></button>"; }).join("") + '</div><div id="cj-theme-detail"></div></div>';
    h += '<div class="cj-box"><h3>' + D.T_ap.tips_title + "</h3>" + D.T_ap.tips + "</div>";
    h += '<div class="cj-box"><h3>' + D.T_ap.link_title + "</h3>" + D.T_ap.links + "</div>";
    h += '<p class="cj-small">' + D.T_ap.note + "</p>";
    m.insertAdjacentHTML("beforeend", h);
    m.querySelectorAll("a[href^='http']").forEach(function (a) { a.target = "_blank"; a.rel = "noopener noreferrer"; });
    m.querySelectorAll(".cj-theme").forEach(function (b) {
      b.addEventListener("click", function () {
        var th = D.ap.themes[+b.getAttribute("data-i")], ex = D.ap.theme_extra[th[0]];
        var rel = ex.related.filter(function (r) { return r[0].indexOf("news/") !== 0; }).concat(lists.news.map(function (n, i) { return ["news/" + (i + 1), n.title, n.tags]; }).filter(function (x) { return x[2].indexOf(th[0]) >= 0; }).map(function (x) { return [x[0], x[1]]; }));
        m.querySelectorAll(".cj-theme").forEach(function (x) { x.classList.toggle("on", x === b); });
        var box = document.getElementById("cj-theme-detail");
        box.innerHTML = '<div class="cj-box inner"><h3>' + esc(th[0]) + "・" + th[1] + '</h3><p class="cj-small">' + th[2] + "</p><p><b>" + UI.vocab + '</b></p><div class="cj-vocab">' + ex.vocab.map(function (v) { return "<div>" + v[0] + "<small>" + esc(v[1]) + "</small></div>"; }).join("") + "</div><p>" + ex.prompt + "</p><p><b>" + UI.relate + '</b></p><div class="cj-chips">' + rel.map(function (r) { return '<a class="cj-chip" href="#/' + r[0] + '">' + r[1] + " &gt;</a>"; }).join("") + "</div></div>";
        box.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });
    });
  }

  /* ---------- item pages ---------- */
  function box(title, inner, step) { return '<div class="cj-box">' + (title ? "<h3>" + (step ? '<span class="cj-step">' + step + "</span>" : "") + title + "</h3>" : "") + inner + "</div>"; }
  function itemPage(m, s, n) {
    var it = lists[s.id][n - 1];
    var binds = [], h = "", p;
    if (s.id === "sum") {
      p = practice({ min: 70, max: 90, ph: "", instr: D.T.sum_hint, chips: [["だから", "cursor"], ["でも", "cursor"], ["さらに", "cursor"], ["実は", "cursor"]], model: it.model, used: it.used });
      h += head(s, s.title + " " + n) + numBar(s, n) + box("", '<p class="cj-badge">' + it.type + '</p><div class="cj-passage">' + it.text + '<span class="cj-len">' + strip(it.text).length + UI.chars + "</span></div>") + box("", p.html);
      binds.push(p.bind);
    } else if (["tsu", "kono", "kek"].indexOf(s.id) >= 0) {
      var cfg = {
        tsu: { min: 25, max: 40, chips: [["つまり、"], ["要するに、"], ["このように、"], ["結局、"]], ph: "つまり、…ということだ。", instr: D.T.tsu_i },
        kono: { min: 15, max: 35, chips: [["このように、"]], ph: "このように、…ことができる。", instr: D.T.kono_i },
        kek: { min: 10, max: 30, chips: [["結局、"]], ph: "結局、…。", instr: D.T.kek_i }
      }[s.id];
      p = practice({ min: cfg.min, max: cfg.max, ph: cfg.ph, instr: cfg.instr, chips: cfg.chips, model: it.model });
      h += head(s, s.title + " " + n) + numBar(s, n) + box("", '<div class="cj-passage">' + it.details + "</div>") + box("", p.html);
      binds.push(p.bind);
    } else if (s.id === "story") {
      var first = strip(it.connective).split("・")[0] + "、";
      p = practice({ min: 10, max: 60, ph: first + "…", instr: D.T.story_i, chips: [[first]], model: it.model });
      h += head(s, s.title + " " + n) + numBar(s, n) + box("", '<p class="cj-small">' + D.T.opening + '</p><div class="cj-passage">' + it.opening + "</div><p>" + D.T.use + "「" + it.connective + "」</p>" + p.html);
      binds.push(p.bind);
    } else if (s.id === "fix") {
      var mdl = "<div>" + it.model + "</div><ol>" + it.points.map(function (q) { return "<li><b>" + q[0] + '</b> &gt; <b class="cj-good">' + q[1] + '</b><br><span class="cj-small">' + q[2] + "</span></li>"; }).join("") + "</ol>";
      p = practice({ min: 0, max: 0, notarget: true, rows: 9, init: it.plain, ruby: it.text, instr: it.task, model: mdl, btn: D.T.fix_btn, tag: D.T.fix_tag });
      h += head(s, s.title + " " + n, it.label + "・" + D.T.fix_count.replace("N", it.points.length)) + numBar(s, n) + box("", p.html);
      binds.push(p.bind);
    } else if (s.id === "news") {
      h += newsPage(s, it, n, binds);
    } else if (s.id === "culture") {
      h += culturePage(s, it, n, binds);
    } else if (s.id === "books") {
      h += bookPage(s, it, n, binds);
    } else if (s.id === "apmail") {
      p = practice({ min: 120, max: 260, rows: 8, ph: D.T.mail_ph, instr: D.T.mail_i, chips: [["それから、", "cursor"], ["でも、", "cursor"], ["さらに、", "cursor"], ["実は、", "cursor"], ["ところで、", "cursor"]], model: it.model });
      h += head(s, it.title, D.T.ap_mail_meta) + numBar(s, n) + box(UI.mail, '<div class="cj-mail" lang="ja">' + it.mail + "</div>") + box(UI.tasks, tasks(it.tasks)) + box(UI.yourmail, p.html);
      binds.push(p.bind);
    } else if (s.id === "apstory") {
      p = practice({ min: 120, max: 260, rows: 8, ph: D.T.story_ph, instr: D.T.story_ap_i, chips: [["でも、", "cursor"], ["だから、", "cursor"], ["さらに、", "cursor"], ["実は、", "cursor"], ["つまり、", "cursor"], ["結局、", "cursor"]], model: it.model });
      h += head(s, it.title, D.T.ap_story_meta) + numBar(s, n) + box(UI.scenes, it.scenes.map(function (x) { return "<p>" + x + "</p>"; }).join("")) + box(UI.tasks, tasks(it.tasks)) + box(UI.yourstory, p.html);
      binds.push(p.bind);
    } else if (s.id === "appres") {
      p = practice({ min: 100, max: 220, rows: 7, ph: D.T.pres_ph, instr: D.T.pres_i, chips: [["つまり、", "cursor"], ["このように、", "cursor"], ["一方、", "cursor"], ["結局、", "cursor"], ["私は〜と思います。", "cursor"]], model: it.model });
      h += head(s, it.title, D.T.ap_pres_meta + "：" + it.theme.split(" / ").map(function (t) { return '<span class="cj-tag">' + esc(t) + "</span>"; }).join("")) + numBar(s, n) + box(UI.outline, it.outline.map(function (x) { return "<p>" + x + "</p>"; }).join("")) + box(UI.yourpres, p.html);
      binds.push(p.bind);
    }
    h += pager(s, n);
    m.innerHTML = h;
    m.querySelectorAll("a[href^='http']").forEach(function (a) { a.target = "_blank"; a.rel = "noopener noreferrer"; });
    binds.forEach(function (b) { b(); });
  }
  function tasks(list) { return '<div class="cj-tasks">' + list.map(function (t) { return '<label><input type="checkbox"> ' + t + "</label>"; }).join("") + "</div>"; }

  function newsPage(s, it, n, binds) {
    var tags = it.tags.map(function (t) { return '<span class="cj-tag">' + esc(t) + "・" + (themeJa[t] || "") + "</span>"; }).join("");
    var p = practice({ min: 70, max: 90, rows: 3, ph: "", instr: D.T.news_sum_i, chips: [["つまり、", "cursor"], ["要するに、", "cursor"], ["さらに、", "cursor"], ["このように、", "cursor"]], model: it.model });
    binds.push(p.bind);
    var h = head(s, it.title, it.date) + '<p class="cj-tags">' + tags + "</p>" + numBar(s, n);
    h += box(UI.vocab, '<div class="cj-vocab">' + it.vocab.map(function (v) { return "<div>" + v[0] + "<small>" + esc(v[1]) + "</small></div>"; }).join("") + "</div>", 1);
    h += box(UI.read, '<div class="cj-passage">' + it.text + '<span class="cj-len">' + strip(it.text).length + UI.chars + "</span></div>", 2);
    h += box(UI.summ, p.html, 3);
    var d = '<p class="cj-small">' + UI.frames + '</p><div class="cj-chips">' + it.frames.map(function (f) { return '<button type="button" class="cj-chip cj-fr" data-f="' + encodeURIComponent(strip(f)) + '">' + f + "</button>"; }).join("") + "</div>";
    it.discuss.forEach(function (q, i) {
      d += '<div class="cj-disc"><p><b>Q' + (i + 1) + ".</b> " + q[0] + '</p><textarea class="cj-dt" lang="ja" rows="3" placeholder="ここに自分の答えを書いてみよう…"></textarea><div class="cj-btns"><button type="button" class="cj-btn cj-smp" data-i="' + i + '">' + UI.sample + '</button></div><div class="cj-model" data-smp="' + i + '" hidden><p class="lbl">' + UI.model_tag + "</p>" + q[1] + "</div></div>";
    });
    h += box(UI.disc, d, 4);
    h += box(UI.ap, "<p>" + it.tags.map(function (t) { return '<span class="cj-tag">' + esc(t) + "</span>" + (themeJa[t] || ""); }).join("　") + "</p>" + tasks(D.T.ap_checks) + '<p class="cj-small">' + it.links.map(function (l) { return '<a href="#/' + l[0] + '">' + l[1] + " &gt;</a>"; }).join("　") + "</p>", 5);
    h += '<p class="cj-small cj-src"><b>' + UI.src + "</b>：" + it.source.map(function (x) { return '<a href="' + esc(x[1]) + '">' + x[0] + " &gt;</a>"; }).join("、") + "<br>" + D.T.src_note + "</p>";
    binds.push(function () {
      var last = null;
      root.querySelectorAll(".cj-dt").forEach(function (t) { t.addEventListener("focus", function () { last = t; }); });
      root.querySelectorAll(".cj-fr").forEach(function (c) {
        c.addEventListener("click", function () {
          var t = last || root.querySelector(".cj-dt"); if (!t) return;
          t.value += decodeURIComponent(c.getAttribute("data-f")).replace("〜", ""); t.focus();
        });
      });
      root.querySelectorAll(".cj-smp").forEach(function (b) {
        b.addEventListener("click", function () { toggle(root.querySelector('[data-smp="' + b.getAttribute("data-i") + '"]')); });
      });
    });
    return h;
  }

  function apcBuilder(it) {
    var a = it.apc, U = D.APCUI, id = "cja" + (++uid);
    var steps = [["STEP 1", U.s1, a.s1], ["STEP 2", U.s2, a.s2], ["STEP 3", U.s3, a.s3]];
    var stepHtml = steps.map(function (s, i) {
      return '<div class="cj-stp" data-i="' + i + '"' + (i ? " hidden" : "") + '><p class="stq"><span class="cj-badge">' + s[0] + "</span> " + s[1] + '</p><p class="cj-small">' + U.hint + '</p><div class="cj-choices">' +
        s[2].map(function (o) { return '<button type="button" class="cj-chip" data-t="' + encodeURIComponent(o[1]) + '">' + o[0] + "</button>"; }).join("") +
        '</div><textarea lang="ja" rows="2" placeholder="ここにかきます"></textarea></div>';
    }).join("");
    var fin = '<div class="cj-stp" data-i="3" hidden><p class="stq"><span class="cj-badge">STEP 4</span> ' + U.s4 + "</p>" +
      '<p class="cj-small">' + U.c1 + '</p><div class="cj-chips" data-g="c1"><button type="button" class="cj-chip sel" data-v="一方、"><ruby>一方<rt>いっぽう</rt></ruby>、</button><button type="button" class="cj-chip" data-v="それに対して、">それに<ruby>対<rt>たい</rt></ruby>して、</button></div>' +
      '<p class="cj-small">' + U.c2 + '</p><div class="cj-chips" data-g="c2"><button type="button" class="cj-chip sel" data-v="このように、">このように、</button><button type="button" class="cj-chip" data-v="そして、">そして、</button></div>' +
      '<div class="cj-btns"><button type="button" class="cj-btn dark" data-a="join">' + U.join + "</button></div>" +
      '<textarea class="fin" lang="ja" rows="7" placeholder="' + esc(strip(U.fin_ph)) + '"></textarea>' +
      '<div class="cj-cnt"><span class="c">0字</span><span>' + U.target + "</span></div>" +
      '<div class="cj-tasks"><p><b>' + U.check + "</b></p>" + [U.k1, U.k2, U.k3, U.k4].map(function (k) { return '<label><input type="checkbox"> ' + k + "</label>"; }).join("") + "</div>" +
      '<div class="cj-btns"><button type="button" class="cj-btn" data-a="model">' + U.model + '</button></div><div class="cj-model" hidden><p class="lbl">' + U.model_lbl + "</p>" + a.model + "</div></div>";
    var html = '<div class="cj-box cj-apc" id="' + id + '"><h3>' + U.title + '</h3><p class="cj-small">' + U.theme + "：" + esc(a.theme) + "</p><p><b>" + a.q + '</b></p><p class="cj-small">' + U.intro + "</p>" + stepHtml + fin + "</div>";
    return { html: html, bind: function () {
      var b = document.getElementById(id); if (!b) return;
      var stp = Array.prototype.slice.call(b.querySelectorAll(".cj-stp"));
      stp.slice(0, 3).forEach(function (s, i) {
        var ta = s.querySelector("textarea");
        function chk() { var ok = ta.value.trim().length > 0; s.classList.toggle("done", ok); if (ok && stp[i + 1]) stp[i + 1].hidden = false; }
        ta.addEventListener("input", chk);
        s.querySelectorAll(".cj-chip").forEach(function (c) {
          c.addEventListener("click", function () {
            s.querySelectorAll(".cj-chip").forEach(function (x) { x.classList.remove("sel"); }); c.classList.add("sel");
            ta.value = decodeURIComponent(c.getAttribute("data-t")); chk(); ta.focus();
          });
        });
      });
      b.querySelectorAll("[data-g]").forEach(function (g) {
        g.querySelectorAll(".cj-chip").forEach(function (c) {
          c.addEventListener("click", function () { g.querySelectorAll(".cj-chip").forEach(function (x) { x.classList.remove("sel"); }); c.classList.add("sel"); });
        });
      });
      var fta = b.querySelector("textarea.fin"), cc = b.querySelector(".cj-cnt .c");
      function upd() { var n = fta.value.length; cc.textContent = n + "字"; cc.className = "c " + (n >= 80 && n <= 200 ? "ok" : (n ? "warn" : "")); }
      fta.addEventListener("input", upd);
      function val(g) { return b.querySelector("[data-g=" + g + "] .sel").getAttribute("data-v"); }
      b.querySelector("[data-a=join]").addEventListener("click", function () {
        function v(i) { return stp[i].querySelector("textarea").value.trim(); }
        fta.value = v(0) + val("c1") + v(1) + val("c2") + v(2); upd(); fta.focus();
      });
      var md = b.querySelector(".cj-model");
      b.querySelector("[data-a=model]").addEventListener("click", function () { toggle(md); });
    } };
  }
  function culturePage(s, it, n, binds) {
    var q = mcq(it.quiz); binds.push(q.bind);
    var h = head(s, it.title) + numBar(s, n);
    h += box("", '<div class="cj-passage">' + it.text + '</div><details class="cj-en"><summary>' + UI.gist + "</summary><p>" + esc(it.en) + "</p></details>");
    h += box(UI.comp, '<table class="cj-cmp">' + it.compare.map(function (c) { return "<tr><th>" + c[0] + "</th><td>" + c[1] + "</td></tr>"; }).join("") + "</table>");
    h += box(UI.quiztime, q.html);
    var ap = apcBuilder(it); h += ap.html; binds.push(ap.bind);
    var p = practice({ min: 30, max: 120, rows: 3, ph: "", instr: "", chips: [], btn: UI.frames, tag: UI.frames, model: "<div>" + it.hint + "</div>" });
    h += box(UI.disc, "<p>" + it.discuss + "</p>" + p.html);
    binds.push(p.bind);
    return h;
  }
  function bookPage(s, it, n, binds) {
    var qs = it.quiz.map(function (q) { return mcq(q); }); qs.forEach(function (q) { binds.push(q.bind); });
    var p = practice({ min: 15, max: 50, rows: 2, ph: "つまり、…。", instr: D.T.book_sum_i, chips: [["つまり、"], ["要するに、"]], model: it.model });
    binds.push(p.bind);
    var p2 = practice({ min: 30, max: 120, rows: 3, ph: "", instr: "", chips: [], btn: UI.frames, tag: UI.frames, model: "<div>" + it.hint + "</div>" });
    binds.push(p2.bind);
    var h = head(s, it.title, it.author + "・" + it.era) + numBar(s, n);
    h += box(UI.about, '<div class="cj-passage">' + it.story + "</div>");
    h += box(UI.why, "<p>" + it.famous + "</p>");
    h += box(UI.memo, "<p>" + it.compare + "</p>");
    h += box(UI.quiztime, qs.map(function (q) { return q.html; }).join('<hr class="cj-hr">'));
    h += box(UI.summ2, p.html);
    h += box(UI.disc, "<p>" + it.discuss + "</p>" + p2.html);
    return h;
  }

  /* ---------- furigana switch and start ---------- */
  document.addEventListener("click", function (e) {
    var fg = e.target.closest && e.target.closest(".cj-fg");
    if (!fg) return;
    var off = document.body.classList.toggle("cj-nofg");
    document.querySelectorAll(".cj-fg").forEach(function (b) {
      b.setAttribute("aria-pressed", String(!off));
      b.querySelectorAll("[data-fg]").forEach(function (x) { x.textContent = off ? x.getAttribute("data-off") : x.getAttribute("data-on"); });
    });
  });
  function openLevelFromUrl() {
    var m = /[?&]lv=(n[1-5])/.exec(location.search);
    if (!m) return;
    var c = document.querySelector('.level-pick .chip[data-filter="' + m[1] + '"]');
    if (c) setTimeout(function () { if (!c.classList.contains("on")) c.click(); }, 0);
  }
  Promise.all([fetch("data/conjunctions.json").then(function (r) { return r.json(); }), window.DNPass ? window.DNPass.ready : null]).then(function (all) {
    var data = all[0];
    D = data; UI = D.UI;
    lists = { sum: D.passages, tsu: D.tsu, kono: D.kono, kek: D.kek, story: D.story, fix: D.fix, news: D.news, culture: D.culture, books: D.books, apmail: D.ap.emails, apstory: D.ap.stories, appres: D.ap.pres };
    secById = {}; D.sections.forEach(function (s) { secById[s.id] = s; });
    themeJa = {}; D.ap.themes.forEach(function (t) { themeJa[t[0]] = t[1]; });
    window.addEventListener("hashchange", function () { render(); });
    openLevelFromUrl();
    if (parse().sec) render(); else render(true);
  }).catch(function () {
    root.hidden = false;
    root.innerHTML = '<p class="cj-small"><span data-lang="en">The practice could not load. Please open the page again.</span><span data-lang="ja">練習を読みこめませんでした。ページを開き直してください。</span></p>';
  });
})();
