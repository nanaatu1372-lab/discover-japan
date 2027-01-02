/* Discover Nippon — Nihongo Michi
   One small script, no outside libraries.
   Safety: every text from the data files is set with textContent (never as HTML),
   and only https:// or same-site links are allowed. */
(function () {
  "use strict";

  var CONTACT = "nihongomichi.support@gmail.com";

  /* ---------- Opened from the Google Play app (her pick 1-2): the app starts with ?source=play.
     Kept for this visit only (sessionStorage), so the website in a normal browser is not changed.
     In the app: no "add to home screen" box, and the pass can only be opened with a code
     (Google Play's rules: digital content in an Android app is sold through Google Play). ---------- */
  var PLAY = false;
  try {
    if (/[?&]source=play(&|$)/.test(location.search) || /^android-app:\/\//.test(document.referrer)) sessionStorage.setItem("dn-play", "1");
    PLAY = sessionStorage.getItem("dn-play") === "1";
  } catch (e) {}
  if (PLAY) document.documentElement.classList.add("in-play");
  window.DNPlay = PLAY;

  /* ---------- Words used on every page ---------- */
  var T = {
    en: {
      menu: "Menu", close: "Close menu", concept: "Concept", shop: "Shop",
      newsletter: "Newsletter", newsTitle: "Get seasonal picks from Japan", newsSub: "(Free, about once a month)",
      closeNews: "Close newsletter",
      blogTitle: "Japan Blog", blogEmpty: "The first posts are on their way: konbini finds, Japanese brands and everyday Japan.", placesTitle: "Japan by season", placesLead: "Things to do in Japan in each season, with links to each area's guide.",
      shopTitle: "Japanese crafts", shopLead: "Six Japanese crafts, made in Japan, from the 2026 yearly ranking of Style Store, a Japanese shop for everyday tools and tableware.",
      notesTitle: "Journal", notesLead: "Notes on Japanese language and culture, from note.",
      learnTitle: "Learn Japanese", skip: "Skip to content", viewAll: "View all", newsTitle: "Travel news", videoTitle: "Watch", watchOnYouTube: "Watch on YouTube", readOnNote: "Read on note",
      all: "All", sort: "Sort", sortDefault: "Recommended", sortName: "Name A–Z",
      buy: "Buy at", visit: "Open", price: "PRICE", maker: "Maker",
      story: "Story", materials: "Materials & care", background: "Background", howToBuy: "How to buy",
      howToBuyText: "This button opens the seller's own page. Prices, stock and shipping are shown there.",
      disclosure: "PR: Some links on this site are affiliate links. If you buy through them, Nihongo Michi may earn a small commission at no extra cost to you.",
      own: "Nihongo Michi", affiliate: "PR", makerDirect: "From the maker",
      photo: "Photo", seasonWinter: "Winter", seasonSpring: "Spring", seasonSummer: "Summer", seasonAutumn: "Autumn",
      guide: "Area guide", guideTitle: "Japan travel guide by prefecture", aboutTitle: "What is Discover Nippon?", notFound: "This item was not found.", back: "Back",
      footAbout: "About", footFollow: "Follow", footContact: "Contact",
      appTitle: "Use as an app", appInstall: "Add to home screen", appLead: "Open Discover Nippon from your home screen, like an app. Pages you have opened stay readable offline.", appIos: "On iPhone or iPad: open this site in Safari, tap Share, then Add to Home Screen.", appAndroid: "On Android: open the browser menu (⋮), then Add to Home screen or Install app.", appDone: "You are using the app.",
      forMakers: "For makers", privacy: "Privacy & affiliate policy", legal: "Legal notice",
      loadError: "Sorry, this list could not be loaded."
    },
    ja: {
      menu: "MENU", close: "メニューを閉じる", concept: "コンセプト", shop: "ショップ",
      newsletter: "ニュースレター", newsTitle: "日本の季節のおすすめを届けます", newsSub: "（無料・月1回ほど）",
      closeNews: "ニュースレターを閉じる",
      blogTitle: "Japan Blog", blogEmpty: "最初の記事を準備中です。コンビニの新作、日本のブランド、日本の毎日のこと。", placesTitle: "季節の日本", placesLead: "季節ごとに、日本でできること。各地のガイドにつながります。",
      shopTitle: "日本の手仕事", shopLead: "暮らしの道具の店「スタイルストア」2026年の年間ランキングから選んだ、日本製の工芸品6点。",
      notesTitle: "読みもの", notesLead: "日本語と日本文化についての記事（note）。",
      learnTitle: "日本語を学ぶ", skip: "本文へ移動", viewAll: "すべて見る", newsTitle: "旅行ニュース（英語の記事）", videoTitle: "動画", watchOnYouTube: "YouTubeで見る", readOnNote: "noteで読む",
      all: "すべて", sort: "並び替え", sortDefault: "おすすめ順", sortName: "名前順",
      buy: "購入する：", visit: "ひらく", price: "価格", maker: "作り手",
      story: "ストーリー", materials: "素材・お手入れ", background: "背景", howToBuy: "購入方法",
      howToBuyText: "ボタンを押すと販売元のページがひらきます。価格・在庫・送料はそちらで確認できます。",
      disclosure: "PR：このサイトにはアフィリエイトリンクがあります。リンクから購入されると、Nihongo Michi に紹介料が入ることがあります（お客様の負担は増えません）。",
      own: "Nihongo Michi", affiliate: "PR", makerDirect: "作り手から直接",
      photo: "写真", seasonWinter: "冬", seasonSpring: "春", seasonSummer: "夏", seasonAutumn: "秋",
      guide: "エリアガイド", guideTitle: "都道府県別の観光ガイド", aboutTitle: "Discover Nipponとは", notFound: "この商品は見つかりませんでした。", back: "戻る",
      footAbout: "サイトについて", footFollow: "フォロー", footContact: "お問い合わせ",
      appTitle: "アプリとして使う", appInstall: "ホーム画面に追加", appLead: "ホーム画面から、アプリのように開けます。一度開いたページは、電波がなくても読めます。", appIos: "iPhone・iPad：Safariでこのサイトを開き、共有ボタン、「ホーム画面に追加」の順に押します。", appAndroid: "Android：ブラウザのメニュー（⋮）から「ホーム画面に追加」または「アプリをインストール」を押します。", appDone: "アプリで使っています。",
      forMakers: "職人・作り手の方へ", privacy: "プライバシーとアフィリエイトについて", legal: "特定商取引法に基づく表記",
      loadError: "一覧を読みこめませんでした。"
    }
  };

  /* ---------- Language ---------- */
  function getLang() {
    var q = new URLSearchParams(location.search).get("lang");
    if (q === "ja" || q === "en") { try { localStorage.setItem("dj-lang", q); } catch (e) {} return q; }
    try { var s = localStorage.getItem("dj-lang"); if (s === "ja" || s === "en") return s; } catch (e) {}
    return "en";
  }
  var LANG = getLang();
  function t(key) { return (T[LANG] && T[LANG][key]) || T.en[key] || key; }
  function pick(obj) {
    if (obj == null) return "";
    if (typeof obj === "string") return obj;
    return obj[LANG] || obj.en || obj.ja || "";
  }
  function setLang(l) {
    try { localStorage.setItem("dj-lang", l); } catch (e) {}
    var u = new URL(location.href); u.searchParams.delete("lang");
    location.replace(u.toString());
  }
  document.documentElement.lang = LANG;

  /* ---------- Safe helpers ---------- */
  function safeUrl(u) {
    if (!u || typeof u !== "string") return "";
    u = u.trim();
    if (u === "mailto:" + CONTACT) return u;
    if (/^https:\/\//i.test(u)) return u;
    if (/^[a-z0-9_\-]+\.html(\?[a-z0-9=&_\-%]*)?(#[a-z0-9_\-]*)?$/i.test(u)) return u;
    if (/^assets\/(notes|photos|goods|guide)\/[a-z0-9_\-]+\.(jpg|jpeg|png|webp)$/i.test(u)) return u;
    return "";
  }
  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v == null || v === false) return;
      if (k === "text") n.textContent = v;
      else if (typeof v === "function" && k.slice(0, 2) === "on") n.addEventListener(k.slice(2), v);
      else if (k === "class") n.className = v;
      else if (k === "href") { var s = safeUrl(v); if (s) n.setAttribute("href", s); }
      else if (k === "src") { var s2 = safeUrl(v); if (s2) n.setAttribute("src", s2); }
      else n.setAttribute(k, v);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }
  function extLink(attrs, children, sponsored) {
    var a = el("a", attrs, children);
    if (/^https:/i.test(a.getAttribute("href") || "")) {
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener noreferrer" + (sponsored ? " sponsored nofollow" : ""));
    }
    return a;
  }
  function getJSON(path) {
    return fetch(path, { credentials: "same-origin" }).then(function (r) {
      if (!r.ok) throw new Error(path);
      return r.json();
    });
  }
  function img(src, alt, label) {
    var i = el("img", { src: src, alt: alt || "", loading: "lazy", decoding: "async", referrerpolicy: "no-referrer" });
    // If a photo cannot load, show a quiet box with the name instead of a broken image
    i.addEventListener("error", function () {
      var box = el("span", { class: "placeholder", text: label || alt || "" });
      if (i.parentNode) i.parentNode.replaceChild(box, i);
    });
    return i;
  }
  function fail(container) { container.textContent = t("loadError"); }

  /* ---------- Static text on the page ---------- */
  function applyStaticText() {
    document.querySelectorAll("[data-t]").forEach(function (n) { n.textContent = t(n.getAttribute("data-t")); });
  }

  /* ---------- Header, menu, footer, newsletter ---------- */
  function buildChrome() {
    var header = document.getElementById("site-header");
    var tab = null;
    if (header) {
      var sw = el("div", { class: "lang-switch", role: "group", "aria-label": "Language / 言語" });
      ["en", "ja"].forEach(function (l) {
        var b = el("button", { type: "button", "aria-pressed": String(LANG === l), text: l.toUpperCase(), lang: l });
        b.addEventListener("click", function () { if (l !== LANG) setLang(l); });
        sw.appendChild(b);
      });
      tab = el("button", { class: "burger", type: "button", "aria-controls": "drawer", "aria-expanded": "false", "aria-label": t("menu") },
        [el("span"), el("span"), el("span")]);
      header.appendChild(el("div", { class: "bar" }, [
        el("div", { class: "left" }, [tab, el("a", { class: "brand", href: "index.html", "aria-label": "Discover Nippon" },
          ["Disc", el("span", { class: "sun", "aria-hidden": "true" }), "ver Nippon"])]),
        sw
      ]));
    }
    var backdrop = el("div", { class: "drawer-backdrop" });
    var drawer = el("nav", { class: "drawer", id: "drawer", "aria-label": "Menu" });
    var closeBtn = el("button", { class: "close", type: "button", "aria-label": t("close"), text: "×" });
    drawer.appendChild(closeBtn);
    function open(v) {
      document.body.classList.toggle("menu-open", v);
      tab.setAttribute("aria-expanded", String(v));
      if (v) closeBtn.focus(); else if (tab) tab.focus();
    }
    if (tab) tab.addEventListener("click", function () { open(true); });
    closeBtn.addEventListener("click", function () { open(false); });
    backdrop.addEventListener("click", function () { open(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && document.body.classList.contains("menu-open")) open(false); });
    document.body.appendChild(backdrop); document.body.appendChild(drawer);
    /* the Learn Japanese openings play only when a page is opened from this menu (her ask, 12-30) */
    drawer.addEventListener("click", function (e) {
      var a = e.target.closest ? e.target.closest("a[href]") : null;
      if (a) { try { sessionStorage.setItem("dn-intro", "1"); } catch (x) {} }
    });

    getJSON("data/menu.json").then(function (m) {
      // Each group is a fold-out: tap the group name to show its pages
      var here = location.pathname.split("/").pop() || "index.html";
      (m.groups || []).forEach(function (g) {
        if (g.direct) {
          // pages shown straight in the menu, with no fold-out
          (g.items || []).forEach(function (it) {
            var a = el("a", { class: "top-link", href: it.href, text: LANG === "ja" ? (it.ja || it.en) : (it.en || it.ja) });
            if (it.href === here) a.setAttribute("aria-current", "page");
            drawer.appendChild(a);
          });
          return;
        }
        var list = el("div", { class: "group-items" });
        var isHere = false;
        (g.items || []).forEach(function (it) {
          var label = LANG === "ja" ? (it.ja || it.en) : (it.en || it.ja);
          var a = it.external ? extLink({ href: it.href }, [label, el("span", { class: "ext", text: "›" })]) : el("a", { href: it.href, text: label });
          if (!it.external && it.href === here + location.search.replace(/[?&]lang=(en|ja)/, "")) { isHere = true; a.setAttribute("aria-current", "page"); }
          list.appendChild(a);
        });
        var group = el("details", { class: "group" }, [el("summary", { text: pick(g.title) }), list]);
        if (isHere) group.open = true;
        drawer.appendChild(group);
      });
    }).catch(function () {});

    var footer = document.getElementById("site-footer");
    if (footer) {
      var w = el("div", { class: "wrap" });
      w.appendChild(el("div", {}, [
        el("h3", { text: t("footAbout") }),
        el("a", { href: "concept.html", text: t("concept") }),
        el("a", { href: "concept.html#makers", text: t("forMakers") }),
        el("a", { href: "privacy.html", text: t("privacy") }),
        el("a", { href: "legal-notice.html", text: t("legal") })
      ]));
      w.appendChild(el("div", {}, [
        el("h3", { text: t("footFollow") }),
        extLink({ href: "https://note.com/nihongomichi", text: "note" }),
        extLink({ href: "https://www.instagram.com/nihongo_michi3/", text: "Instagram" }),
        extLink({ href: "https://www.tiktok.com/@nihongomichi3", text: "TikTok" })
      ]));
      w.appendChild(el("div", {}, [
        el("h3", { text: t("footContact") }),
        el("a", { href: "mailto:" + CONTACT, text: CONTACT })
      ]));
      w.appendChild(appBox());
      w.appendChild(el("p", { class: "fine", id: "credits" }));
      w.appendChild(el("p", { class: "fine", text: t("disclosure") + "  © Nihongo Michi" }));
      footer.appendChild(w);
    }
  }

  /* ---------- Use the site as an app (her ask, 1-2): install button + how-to, in the footer ---------- */
  var installEvt = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); installEvt = e;
    var b = document.querySelector(".app-install"); if (b) b.hidden = false;
  });
  function standalone() { return (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) || window.navigator.standalone === true; }
  function appBox() {
    if (PLAY) return el("div", { hidden: true });
    var box = el("div", { class: "app-box" }, [el("h3", { text: t("appTitle") })]);
    if (standalone()) { box.appendChild(el("p", { text: t("appDone") })); return box; }
    box.appendChild(el("p", { text: t("appLead") }));
    var b = el("button", { type: "button", class: "app-install", text: t("appInstall") + " >" });
    b.hidden = !installEvt;
    b.addEventListener("click", function () {
      if (!installEvt) return;
      installEvt.prompt();
      installEvt.userChoice.then(function () { installEvt = null; b.hidden = true; }).catch(function () {});
    });
    box.appendChild(b);
    var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    box.appendChild(el("p", { class: "fine", text: ios ? t("appIos") : t("appAndroid") }));
    return box;
  }
  /* ---------- Visitor counter (her ask, 1-2): Cloudflare Web Analytics, no cookies.
     Off until data/analytics.json has her token. ---------- */
  if (location.protocol === "https:") {
    fetch("data/analytics.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (a) {
      var tok = a && typeof a.cloudflare_token === "string" ? a.cloudflare_token.trim() : "";
      if (!/^[0-9a-f]{32}$/i.test(tok)) return;
      var sc = document.createElement("script");
      sc.defer = true;
      sc.src = "https://static.cloudflareinsights.com/beacon.min.js";
      sc.setAttribute("data-cf-beacon", JSON.stringify({ token: tok }));
      document.head.appendChild(sc);
    }).catch(function () {});
  }
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    window.addEventListener("load", function () { navigator.serviceWorker.register("sw.js").catch(function () {}); });
  }

  /* ---------- Photo credits (listed once, at the bottom of the page) ---------- */
  var seenCredits = {};
  function addCredit(text, url) {
    if (!text || seenCredits[text]) return;
    seenCredits[text] = 1;
    var box = document.getElementById("credits");
    if (!box) return;
    if (!box.firstChild) box.appendChild(document.createTextNode(t("photo") + ": "));
    else box.appendChild(document.createTextNode(" / "));
    box.appendChild(extLink({ href: url, text: text }));
  }

  /* ---------- Cards ---------- */
  function seasonOf(cfg) {
    var key = cfg.current;
    if (key && key !== "auto" && cfg.seasons[key]) return key;
    var m = new Date().getMonth() + 1;
    return Object.keys(cfg.seasons).filter(function (k) { return (cfg.seasons[k].months || []).indexOf(m) > -1; })[0] || "winter";
  }
  function placeCard(p) {
    var thumb = el("div", { class: "thumb" }, [p.image ? img(p.image, pick(p.name)) : el("span", { class: "placeholder", text: pick(p.name) })]);
    var a = extLink({ class: "card", href: p.link }, [
      thumb,
      el("div", { class: "meta" }, [
        el("div", { class: "code", text: pick(p.prefecture).toUpperCase() }),
        el("h3", { class: "name", text: pick(p.name) }),
        el("p", { class: "sub", text: pick(p.text) })
      ])
    ]);
    addCredit(p.credit, p.credit_url);
    return a;
  }
  function badgeFor(p) {
    if (p.type === "own") return el("span", { class: "badge", text: t("own") });
    if (p.type === "maker") return el("span", { class: "badge", text: t("makerDirect") });
    return el("span", { class: "badge", text: t("affiliate") });
  }
  // A product with no photo yet still gets a designed tile, never an empty grey box.
  var CAT_MARK = { tableware: "器", tools: "道具" };
  function productArt(p) {
    return el("span", { class: "ph-art" }, [el("b", { text: CAT_MARK[p.category] || "工" }), el("span", { text: pick(p.name) })]);
  }
  function productCard(p) {
    addCredit(p.credit, p.credit_url);
    return el("a", { class: "card product-card", href: "product.html?id=" + encodeURIComponent(p.id) }, [
      el("div", { class: "thumb" }, [p.image ? img(p.image, pick(p.name)) : productArt(p)]),
      el("div", { class: "meta" }, [
        el("div", { class: "code", text: pick(p.code || "") + (p.type === "affiliate" ? " · PR" : "") }),
        el("h3", { class: "name", text: pick(p.name) }),
        el("div", { class: "sub", text: pick(p.maker) })
      ])
    ]);
  }
  /* Crafts page: laid out like a magazine spread (her reference, 12-30): a free-standing photo, the name written
     vertically, a small black tag with the kind and price, the place, and a short note. */
  function craftRow(p, i) {
    if (p.credit) addCredit(p.credit, p.credit_url);
    var tag = pick(p.kind || "") + (p.yen ? (LANG === "ja" ? " " + p.yen.toLocaleString("ja-JP") + "円" : " ¥" + p.yen.toLocaleString("en-US")) : "");
    var rank = (LANG === "ja" ? "スタイルストア年間ランキング " + p.rank + "位" : "Style Store yearly ranking #" + p.rank) + (p.type === "affiliate" ? " · PR" : "");
    return el("li", { class: "mz-item" + (i % 2 ? " mz-alt" : "") + (p.frame === "square" ? " mz-sq" : "") }, [
      el("a", { class: "mz-a", href: "product.html?id=" + encodeURIComponent(p.id), onclick: rememberShopSpot }, [
        el("span", { class: "mz-pic" }, [p.image ? img(p.image, pick(p.name)) : productArt(p)]),
        el("span", { class: "mz-v" }, [
          el("span", { class: "mz-name", lang: "ja", text: p.tate || pick(p.name) }),
          el("span", { class: "mz-tag", text: tag }),
          el("span", { class: "mz-place", text: pick(p.code || "") })
        ]),
        el("span", { class: "mz-txt" }, [
          el("span", { class: "mz-en", text: pick(p.name) }),
          el("span", { class: "mz-d", text: pick(p.story) }),
          el("span", { class: "mz-rank", text: rank + "  >" })
        ])
      ])
    ]);
  }
  function noteCard(n) {
    return extLink({ class: "card note-card", href: n.url }, [
      el("div", { class: "thumb" }, [n.image ? img(n.image, "", "note") : el("span", { class: "placeholder", text: "note" })]),
      el("div", { class: "meta" }, [
        el("div", { class: "date", text: n.date || "" }),
        el("h3", { class: "name", text: n.title })
      ])
    ]);
  }

  /* ---------- Pages ---------- */
  var pages = {};

  pages.home = function () {
    var heroBox = document.getElementById("hero");
    var placesBox = document.getElementById("home-places");
    var shopBox = document.getElementById("home-shop");
    var notesBox = document.getElementById("home-notes");

    /* Top: 4 slides that change every 3 seconds and can be swiped (her ask, 12-30):
       a place from this season (a different one on each visit), the shop, lessons by level, Japan Blog */
    Promise.all([getJSON("data/seasons.json"), getJSON("data/places.json"), getJSON("data/season-pages.json"),
                 getJSON("data/blog.json").catch(function () { return { posts: [] }; })]).then(function (r) {
      var cfg = r[0], key = seasonOf(cfg), s = cfg.seasons[key];
      var spots = ((r[2][key] || {}).spots || []);
      var sp = spots.length ? spots[Math.floor(Math.random() * spots.length)] : null;
      var post = (r[3].posts || [])[0];
      var JA = LANG === "ja";
      var seasonName = { spring: ["Spring", "春"], summer: ["Summer", "夏"], autumn: ["Autumn", "秋"], winter: ["Winter", "冬"] }[key] || ["", ""];
      var slides = [];
      if (sp) {
        slides.push({ href: key + "-" + sp.id + ".html", img: sp.img, alt: sp.alt, pos: "center",
          eyebrow: JA ? seasonName[1] + "のおすすめ · " + sp.pref[1] : "Japan in " + seasonName[0] + " · " + sp.pref[0],
          title: JA ? sp.name[1] : sp.name[0], lead: JA ? sp.text[1] : sp.text[0] });
        if (sp.credit) addCredit(sp.credit[1], sp.credit[0]);
      }
      slides.push({ href: "goods.html", img: "assets/goods/shop-hero-shibuya.webp", alt: "Ukiyo-e style picture of a rider crossing a busy Tokyo street",
        eyebrow: JA ? "Discover Nippon · ショップ" : "Discover Nippon · Shop", title: "REVIVAL JAPANESE CULTURE", lead: "COMING SOON", cls: "hc-shop" });
      slides.push({ href: "japanese-0-class.html", img: "assets/guide/kabuki-cafe.webp", alt: "Ukiyo-e style picture of a kabuki actor studying in a Shibuya cafe", pos: "center 38%",
        eyebrow: JA ? "日本語を学ぶ" : "Learn Japanese", title: JA ? "レベル別レッスン" : "Lessons by level",
        lead: JA ? "0からJLPT N1まで。" : "From zero to JLPT N1." });
      /* Japan Blog: only once there is a post (her ask, 12-30) */
      if (post) slides.push({ href: post.url || "japan-blog.html", img: post.image || "assets/goods/shop-hero-train.webp", alt: pick(post.title), eyebrow: "Japan Blog", title: pick(post.title), lead: pick(post.excerpt || "") });

      heroBox.classList.add("home-carousel");
      heroBox.setAttribute("aria-label", "Discover Nippon");
      var track = el("div", { class: "hc-track" });
      slides.forEach(function (d, i) {
        var im = el("img", { src: d.img, alt: d.alt || "", referrerpolicy: "no-referrer" });
        if (i === 0) im.setAttribute("fetchpriority", "high"); else im.setAttribute("loading", "lazy");
        if (d.pos) im.style.objectPosition = d.pos;
        var cap = el("div", { class: "caption" }, [
          el("p", { class: "season-tag", text: d.eyebrow }),
          el(i === 0 ? "h1" : "h2", { class: "hc-title", text: d.title }),
          d.lead ? el("p", { class: "lead", text: d.lead }) : null]);
        track.appendChild(el("a", { class: "hc-slide" + (d.cls ? " " + d.cls : ""), href: d.href, draggable: "false" }, [el("figure", {}, [im]), cap]));
      });
      heroBox.appendChild(track);
      var dots = el("p", { class: "hc-dots" });
      slides.forEach(function (d, i) {
        var b = el("button", { type: "button", "aria-label": (i + 1) + " / " + slides.length });
        b.addEventListener("click", function () { go(i); hold(); });
        dots.appendChild(b);
      });
      heroBox.appendChild(dots);

      /* the slides move with a transform (steady on iPhone); swipe or drag to change them by hand */
      var idx = 0;
      function cur() { return idx; }
      function place(px) { track.style.transform = "translateX(calc(" + (-idx * 100) + "% + " + (px || 0) + "px))"; }
      function mark() { Array.prototype.forEach.call(dots.children, function (b, k) { b.classList.toggle("on", k === idx); }); }
      function go(i) { idx = (i + slides.length) % slides.length; track.classList.remove("drag"); place(0); mark(); }
      mark();
      /* every 3 seconds; waits a little after the visitor swipes or taps */
      var pausedUntil = 0, hover = false;
      function hold() { pausedUntil = Date.now() + 6000; }
      heroBox.addEventListener("mouseenter", function () { hover = true; });
      heroBox.addEventListener("mouseleave", function () { hover = false; });
      if (!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches)) {
        setInterval(function () {
          if (document.hidden || hover || Date.now() < pausedUntil) return;
          go(idx + 1);
        }, 3000);
      }
      var down = false, moved = false, x0 = 0, y0 = 0, dx = 0, sideways = null;
      function start(x, y) { down = true; moved = false; sideways = null; x0 = x; y0 = y; dx = 0; hold(); }
      function move(x, y, e) {
        if (!down) return;
        dx = x - x0;
        if (sideways === null && (Math.abs(dx) > 6 || Math.abs(y - y0) > 6)) sideways = Math.abs(dx) > Math.abs(y - y0);
        if (!sideways) return;
        if (e && e.cancelable) e.preventDefault();
        moved = true; track.classList.add("drag"); place(dx);
      }
      function stop() {
        if (!down) return; down = false;
        if (sideways) go(idx + (dx < -40 ? 1 : dx > 40 ? -1 : 0)); else place(0);
        track.classList.remove("drag"); hold();
      }
      track.addEventListener("touchstart", function (e) { start(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
      track.addEventListener("touchmove", function (e) { move(e.touches[0].clientX, e.touches[0].clientY, e); }, { passive: false });
      track.addEventListener("touchend", stop);
      track.addEventListener("touchcancel", stop);
      track.addEventListener("mousedown", function (e) { start(e.clientX, e.clientY); e.preventDefault(); });
      window.addEventListener("mousemove", function (e) { if (down) move(e.clientX, e.clientY); });
      window.addEventListener("mouseup", stop);
      track.addEventListener("click", function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);

      if (placesBox) {
        var list = (r[1].places || []).filter(function (p) { return (p.seasons || []).indexOf(key) > -1; }).slice(0, 3);
        list.forEach(function (p) { placesBox.appendChild(placeCard(p)); });
      }
    }).catch(function () { if (placesBox) fail(placesBox); });

    /* Japan Blog: the newest three posts, or a short note while there are none */
    var blogBox = document.getElementById("home-blog");
    if (blogBox) getJSON("data/blog.json").then(function (d) {
      var ps = (d.posts || []).slice(0, 3);
      if (!ps.length) { blogBox.classList.remove("grid", "three"); blogBox.appendChild(el("p", { class: "blog-empty-h", text: t("blogEmpty") })); return; }
      ps.forEach(function (p) {
        var thumb = el("div", { class: "thumb" }, [p.cover ? img(p.cover, pick(p.title)) : el("span", { class: "placeholder", text: pick(p.title) })]);
        blogBox.appendChild(el("a", { class: "card blog-card", href: "blog-" + p.slug + ".html" }, [thumb, el("div", { class: "meta" }, [
          el("div", { class: "code", text: (p.category ? pick(p.category).toUpperCase() + " · " : "") + (p.date || "") }),
          el("h3", { class: "name", text: pick(p.title) }),
          el("p", { class: "sub", text: pick(p.description) })])]));
      });
    }).catch(function () {});

    var newsBox = document.getElementById("home-news");
    if (newsBox) getJSON("data/news.json").then(function (d) {
      var list = document.getElementById("news-list");
      (d.items || []).slice(0, 6).forEach(function (n) {
        var a = extLink({ href: n.link }, [
          el("span", { class: "news-meta", text: (n.date || "") + " · " + (n.source || "") }),
          el("span", { class: "news-head", text: n.title })
        ]);
        if (a.getAttribute("href")) list.appendChild(el("li", {}, [a]));
      });
      if (list.children.length) newsBox.hidden = false;
    }).catch(function () {});

    if (shopBox) getJSON("data/products.json").then(function (d) {
      (d.products || []).slice(0, 3).forEach(function (p) { shopBox.appendChild(productCard(p)); });
    }).catch(function () { fail(shopBox); });

    if (notesBox) getJSON("data/notes.json").then(function (d) {
      (d.notes || []).slice(0, 3).forEach(function (n) { notesBox.appendChild(noteCard(n)); });
    }).catch(function () { fail(notesBox); });
  };

  /* Seasons page: the season items on the wave picture; tap one and a small card with that season's places opens. */
  var SPOTS = { spring: [86.7, 26.5], summer: [72.2, 59.3], autumn: [19, 9.5], winter: [53, 54.5] };
  var SEASON_MORE = { spring: "japan-in-spring.html", summer: "japan-in-summer.html", autumn: "japan-in-autumn.html", winter: "japan-in-winter.html" };
  var SEASON_EN = { spring: "Spring", summer: "Summer", autumn: "Autumn", winter: "Winter" };
  pages.places = function () {
    var box = document.getElementById("season-spots");
    if (!box) return;
    var stage = box.parentNode;
    Promise.all([getJSON("data/seasons.json"), getJSON("data/season-spots.json")]).then(function (r) {
      var cfg = r[0], spotsData = r[1].seasons || {}, cards = {}, buttons = {}, current = null;
      function close() {
        current = null;
        Object.keys(cards).forEach(function (k) { cards[k].classList.remove("show"); cards[k].hidden = true; buttons[k].classList.remove("active"); buttons[k].setAttribute("aria-expanded", "false"); });
      }
      // Put the card on the picture, beside the item that was pressed, and keep it inside the picture.
      function place(k) {
        var card = cards[k];
        var W = box.offsetWidth, H = box.offsetHeight, gap = 10;
        card.style.maxHeight = (H - 2 * gap) + "px";
        var cw = card.offsetWidth, ch = card.offsetHeight;
        var x = SPOTS[k][0] / 100 * W, y = SPOTS[k][1] / 100 * H, r = buttons[k].offsetWidth / 2;
        var left = x < W / 2 ? x + r + gap : x - r - gap - cw;
        left = Math.max(gap, Math.min(W - cw - gap, left));
        var top = Math.max(gap, Math.min(H - ch - gap, y - ch / 2));
        card.style.left = left + "px"; card.style.top = top + "px";
      }
      Object.keys(SPOTS).forEach(function (k) {
        var s = cfg.seasons[k]; if (!s) return;
        var page = SEASON_MORE[k];
        var b = el("button", { class: "spot spot-" + k, type: "button", "aria-expanded": "false", "aria-controls": "season-" + k },
          [el("span", { class: "spot-label", text: SEASON_EN[k] }), el("span", { class: "spot-hit" })]);
        b.style.left = SPOTS[k][0] + "%"; b.style.top = SPOTS[k][1] + "%";
        box.appendChild(b); buttons[k] = b;
        var list = el("ul", { class: "sc-list" });
        (spotsData[k] || []).forEach(function (p) {
          list.appendChild(el("li", {}, [el("a", { href: page + "#" + p.key }, [el("strong", { text: pick(p.name) }), document.createTextNode(" · " + pick(p.prefecture))])]));
        });
        var closeBtn = el("button", { class: "pc-close", type: "button", "aria-label": LANG === "ja" ? "閉じる" : "Close", text: "×" });
        closeBtn.addEventListener("click", close);
        var card = el("div", { class: "pref-card season-card", id: "season-" + k, role: "dialog", "aria-label": SEASON_EN[k] }, [
          closeBtn,
          el("div", { class: "pc-name", text: pick(s.title) }),
          el("p", { class: "pc-intro", text: pick(s.sub || s.text) }),
          list,
          el("div", { class: "pc-foot" }, [el("a", { class: "pc-more", href: page, text: (LANG === "ja" ? "もっと見る" : "MORE") + " >" })])
        ]);
        card.hidden = true;
        box.appendChild(card); cards[k] = card;
        b.addEventListener("click", function () {
          var open = current === k; close();
          if (open) return;
          current = k;
          b.classList.add("active"); b.setAttribute("aria-expanded", "true");
          card.hidden = false; place(k);
          requestAnimationFrame(function () { requestAnimationFrame(function () { card.classList.add("show"); }); });
          history.replaceState(null, "", "#season-" + k);
        });
      });
      document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
      window.addEventListener("resize", function () { if (current) place(current); });
      var m = location.hash.match(/^#season-(\w+)/);
      if (m && buttons[m[1]]) buttons[m[1]].click();
    }).catch(function () { fail(box); });
  };

  /* Product page sections (her ask 12-31, like her reference site): opening grows the section smoothly and
     the text fades in; closing fades it out and folds it away. */
  function smoothAcc(d) {
    var sum = d.querySelector("summary"), body = d.querySelector(".acc-body");
    if (!sum || !body || !body.animate) return;
    var busy = false;
    sum.addEventListener("click", function (e) {
      e.preventDefault();
      if (busy) return;
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) { d.open = !d.open; return; }
      busy = true;
      if (!d.open) {
        d.open = true;
        var h = body.offsetHeight;
        var pb = getComputedStyle(body).paddingBottom;
        body.animate([{ height: "0px", paddingBottom: "0px", opacity: 0, transform: "translateY(-6px)" },
                      { height: h + "px", paddingBottom: pb, opacity: 1, transform: "translateY(0)" }],
                     { duration: 480, easing: "cubic-bezier(.2,.7,.2,1)" }).onfinish = function () { busy = false; };
      } else {
        var h2 = body.offsetHeight, pb2 = getComputedStyle(body).paddingBottom;
        var an = body.animate([{ height: h2 + "px", paddingBottom: pb2, opacity: 1, transform: "translateY(0)" },
                               { height: "0px", paddingBottom: "0px", opacity: 0, transform: "translateY(-6px)" }],
                              { duration: 420, easing: "cubic-bezier(.2,.7,.2,1)", fill: "forwards" });
        an.onfinish = function () { d.open = false; an.cancel(); busy = false; };
      }
    });
  }

  /* Crafts list (her ask 12-31): opening a craft and coming back returns to the same place in the list. */
  function rememberShopSpot() {
    try {
      sessionStorage.setItem("dn-shop-y", String(window.scrollY || 0));
      sessionStorage.setItem("dn-shop-url", "shop.html" + location.search);
    } catch (e) {}
  }
  function restoreShopSpot() {
    try {
      if (sessionStorage.getItem("dn-shop-return") !== "1") return;
      sessionStorage.removeItem("dn-shop-return");
      var y = parseInt(sessionStorage.getItem("dn-shop-y") || "0", 10) || 0;
      if ("scrollRestoration" in history) history.scrollRestoration = "manual";
      requestAnimationFrame(function () { window.scrollTo(0, y); setTimeout(function () { window.scrollTo(0, y); }, 120); });
    } catch (e) {}
  }

  pages.shop = function () {
    var box = document.getElementById("shop-grid");
    var bar = document.getElementById("cat-filter");
    getJSON("data/products.json").then(function (d) {
      var all = d.products || [];
      var cat = new URLSearchParams(location.search).get("cat") || "all";
      if (cat === "tools") cat = "kitchen";   // older menu links
      if (cat !== "all" && !(d.categories || []).some(function (c) { return c.id === cat; })) cat = "all";
      function render() {
        box.textContent = "";
        var list = all.filter(function (p) { return cat === "all" || p.category === cat; });
        list.forEach(function (p, i) { box.appendChild(box.classList.contains("craft-rows") ? craftRow(p, i) : productCard(p)); });
        document.dispatchEvent(new CustomEvent("crafts:rendered"));
        restoreShopSpot();
        var cnt = document.getElementById("shop-count"); if (cnt) cnt.textContent = String(all.length);
        bar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.key === cat)); });
      }
      [{ id: "all", en: T.en.all, ja: T.ja.all }].concat(d.categories || []).forEach(function (c) {
        var b = el("button", { class: "pill", type: "button", text: LANG === "ja" ? c.ja : c.en });
        b.dataset.key = c.id;
        b.addEventListener("click", function () { cat = c.id; render(); });
        bar.appendChild(b);
      });
      render();
    }).catch(function () { fail(box); });
  };

  pages.product = function () {
    var box = document.getElementById("product");
    var id = new URLSearchParams(location.search).get("id");
    getJSON("data/products.json").then(function (d) {
      var p = (d.products || []).filter(function (x) { return x.id === id; })[0];
      if (!p) { box.appendChild(el("p", { text: t("notFound") })); return; }
      document.title = pick(p.name) + " | Discover Nippon";
      var gallery = el("div", { class: "gallery" }, [p.image ? img(p.image, pick(p.name)) : productArt(p)]);
      var accs = [["story", p.story], ["materials", p.materials], ["background", p.background], ["howToBuy", { en: T.en.howToBuyText, ja: T.ja.howToBuyText }]]
        .filter(function (x) { return pick(x[1]); })
        .map(function (x, i) {
          var dEl = el("details", { class: "acc" }, [el("summary", { text: t(x[0]) }), el("div", { class: "acc-body", text: pick(x[1]) })]);
          if (i === 0) dEl.open = true;
          smoothAcc(dEl);
          return dEl;
        });
      var info = el("div", { class: "info" }, [
        el("div", { class: "code", text: pick(p.code || "") }),
        el("h1", { text: pick(p.name) }),
        el("p", { class: "price" }, [el("span", { text: t("price") }), pick(p.price)]),
        el("p", { class: "where", text: t("maker") + ": " + pick(p.maker) }),
        badgeFor(p),
        extLink({ class: "buy", href: p.buy_url, text: (LANG === "ja" ? t("buy") + (p.shop || "") : t("buy") + " " + (p.shop || "")) + " >" }, null, p.type === "affiliate")
      ].concat(accs).concat([
        p.type === "affiliate" ? el("p", { class: "disclosure", text: t("disclosure") }) : null,
        null
      ]));
      addCredit(p.credit, p.credit_url);
      var backTo = "shop.html";
      try { backTo = sessionStorage.getItem("dn-shop-url") || "shop.html"; } catch (e) {}
      if (!/^shop\.html(\?cat=[a-z]+)?$/.test(backTo)) backTo = "shop.html";
      box.appendChild(el("a", { class: "back", href: backTo, "aria-label": t("back"), text: "‹",
        onclick: function () { try { sessionStorage.setItem("dn-shop-return", "1"); } catch (e) {} } }));
      box.appendChild(el("div", { class: "detail" }, [gallery, info]));
    }).catch(function () { fail(box); });
  };

  pages.journal = function () {
    var box = document.getElementById("notes-grid");
    getJSON("data/notes.json").then(function (d) {
      (d.notes || []).forEach(function (n) { box.appendChild(noteCard(n)); });
    }).catch(function () { fail(box); });
  };

  /* ---------- Prefecture map: tap a prefecture, the map zooms in and its guide opens ---------- */
  function initMap() {
    var svg = document.querySelector(".jmap-svg");
    if (!svg) return;
    var full = svg.getAttribute("data-full").split(" ").map(Number);
    var back = document.querySelector(".jmap-back");
    var hint = document.querySelector(".jmap-hint");
    var panels = document.querySelectorAll(".pref-card");
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var current = full.slice();
    var anim = null;
    Array.prototype.forEach.call(panels, function (p) { p.hidden = true; });
    document.querySelector(".jmap").classList.add("js");

    function setBox(b) { current = b; svg.setAttribute("viewBox", b.map(function (v) { return v.toFixed(1); }).join(" ")); }
    function zoomTo(b) {
      if (anim) cancelAnimationFrame(anim);
      if (reduce) { setBox(b); return; }
      var from = current.slice(), t0 = null, dur = 650;
      function step(ts) {
        if (t0 === null) t0 = ts;
        var k = Math.min(1, (ts - t0) / dur);
        var e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        setBox(from.map(function (v, i) { return v + (b[i] - v) * e; }));
        if (k < 1) anim = requestAnimationFrame(step);
      }
      anim = requestAnimationFrame(step);
    }
    function boxFor(a) {
      var bb = a.getAttribute("data-bbox").split(",").map(Number);
      var w = bb[2] - bb[0], h = bb[3] - bb[1];
      var pad = Math.max(w, h) * 0.35 + 20;
      var x = bb[0] - pad, y = bb[1] - pad; w += pad * 2; h += pad * 2;
      var ratio = full[2] / full[3];          // keep the map's shape so nothing is stretched
      if (w / h > ratio) { var nh = w / ratio; y -= (nh - h) / 2; h = nh; }
      else { var nw = h * ratio; x -= (nw - w) / 2; w = nw; }
      // leave room for the card: on the right on wide screens, at the bottom on phones
      if (window.innerWidth <= 700) y += h * 0.12; else x += w * 0.22;
      return [x, y, w, h];
    }
    function open(slug, push) {
      var a = svg.querySelector('a[data-pref="' + slug + '"]');
      var panel = document.getElementById("pref-" + slug);
      if (!a || !panel) return;
      Array.prototype.forEach.call(svg.querySelectorAll("a.pref"), function (x) { x.classList.toggle("active", x === a); });
      Array.prototype.forEach.call(panels, function (p) { p.hidden = p !== panel; });
      if (hint) hint.hidden = true;
      back.hidden = false;
      // the prefecture turns red first, then the map zooms in
      setTimeout(function () { svg.classList.add("zoomed"); zoomTo(boxFor(a)); }, reduce ? 0 : 280);
      if (push !== false && history.replaceState) history.replaceState(null, "", "#pref-" + slug);
      Array.prototype.forEach.call(panels, function (p) { p.classList.remove("show"); });
      setTimeout(function () { panel.classList.add("show"); }, reduce ? 0 : 700);
    }
    function closeAll() {
      Array.prototype.forEach.call(svg.querySelectorAll("a.pref"), function (x) { x.classList.remove("active"); });
      Array.prototype.forEach.call(panels, function (p) { p.hidden = true; });
      svg.classList.remove("zoomed");
      if (hint) hint.hidden = false;
      back.hidden = true;
      zoomTo(full.slice());
      if (history.replaceState) history.replaceState(null, "", location.pathname + location.search);
    }
    svg.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a.pref");
      if (!a) return;
      e.preventDefault();
      if (a.classList.contains("active")) { closeAll(); return; }
      open(a.getAttribute("data-pref"));
    });
    back.addEventListener("click", closeAll);
    Array.prototype.forEach.call(document.querySelectorAll(".pc-close"), function (b) { b.addEventListener("click", closeAll); });
    // 5G / No Signal: show only the big-city or only the countryside prefectures in red
    var modes = document.querySelectorAll(".jmap-modes .mode");
    Array.prototype.forEach.call(modes, function (b) {
      b.addEventListener("click", function () {
        var on = b.getAttribute("aria-pressed") !== "true";
        Array.prototype.forEach.call(modes, function (o) { o.setAttribute("aria-pressed", "false"); });
        svg.classList.remove("mode-city", "mode-country");
        if (on) { b.setAttribute("aria-pressed", "true"); svg.classList.add("mode-" + b.getAttribute("data-mode")); }
      });
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !back.hidden) closeAll(); });
    var m = /^#pref-([a-z]+)$/.exec(location.hash);
    if (m) open(m[1], false);
  }

  function initIntro() {
    var root = document.documentElement;
    if (!root.classList.contains("intro-on")) return;
    function done() { root.classList.add("intro-done"); }
    document.addEventListener("click", done, { once: true });
    document.addEventListener("keydown", done, { once: true });
    setTimeout(done, 1600);
  }

  /* ---------- Fade in as you scroll (product cards and others with .reveal) ---------- */
  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!items.length) return;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      items.forEach(function (n) { n.classList.add("in"); });
      return;
    }
    document.documentElement.classList.add("reveal-on");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (n) { io.observe(n); });
  }

  /* ---------- Filter chips and search for card lists (materials, culture) ---------- */
  function initFilters() {
    var list = document.querySelector("[data-filter-list]");
    if (!list) return;
    var items = Array.prototype.slice.call(list.children);
    var chips = document.querySelectorAll(".filterbar .chip, .level-pick .chip");
    var box = document.querySelector("[data-search-input]");
    var empty = document.querySelector(".empty-note");
    var current = "all";
    function apply() {
      var q = (box && box.value || "").trim().toLowerCase();
      var shown = 0;
      items.forEach(function (n) {
        var tags = (n.getAttribute("data-tags") || "").split(" ");
        var ok = (current === "all" || tags.indexOf(current) >= 0) && (!q || (n.getAttribute("data-search") || "").indexOf(q) >= 0);
        n.hidden = !ok;
        if (ok) { shown++; n.classList.add("in"); }
      });
      list.classList.toggle("filtered", current !== "all" || !!q);
      if (empty) empty.hidden = shown > 0;
    }
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        chips.forEach(function (x) { x.classList.remove("on"); x.setAttribute("aria-pressed", "false"); });
        c.classList.add("on"); c.setAttribute("aria-pressed", "true");
        current = c.getAttribute("data-filter");
        apply();
        if (c.classList.contains("level")) {
          var top = list.getBoundingClientRect().top + window.pageYOffset - 90;
          window.scrollTo({ top: top, behavior: "smooth" });
        }
      });
    });
    if (box) box.addEventListener("input", apply);
  }

  /* ---------- Start ---------- */
  var started = false;
  function start() {
    if (started) return; started = true;
    applyStaticText();
    buildChrome();
    var page = document.body.getAttribute("data-page");
    if (pages[page]) pages[page]();
    initMap();
    initIntro();
    initReveal();
    initFilters();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
