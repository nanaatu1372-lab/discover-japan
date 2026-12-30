/* Season pages: the season's animation at the top, and the list of places that follows the photos. Own code. */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- the animation at the top ---------- */
  var cv = document.querySelector(".sz-anim");
  if (cv) {
    var kind = cv.getAttribute("data-season");
    var ctx = cv.getContext("2d");
    var W = 0, H = 0, dpr = 1, items = [], sparks = [], running = false, visible = true, t = 0;
    var rnd = function (a, b) { return a + Math.random() * (b - a); };

    function size() {
      var r = cv.getBoundingClientRect();
      W = r.width; H = r.height; dpr = Math.min(2, window.devicePixelRatio || 1);
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    }
    var COUNT = { spring: 56, autumn: 34, winter: 130, summer: 0 };
    function make(top) {
      var x = rnd(-40, W + 40), y = top ? rnd(-H, H) : rnd(-80, -20);
      if (kind === "spring") return { x: x, y: y, s: rnd(6, 12), vy: rnd(0.5, 1.2), vx: rnd(0.2, 0.9), a: rnd(0, 6.3), va: rnd(0.01, 0.04), f: rnd(0, 6.3), c: ["#f6bccb", "#f9d2dc", "#f2a7ba", "#fde6ec"][Math.floor(rnd(0, 4))] };
      if (kind === "autumn") return { x: x, y: y, s: rnd(13, 24), vy: rnd(0.6, 1.4), vx: rnd(-0.3, 0.6), a: rnd(0, 6.3), va: rnd(-0.03, 0.03), f: rnd(0, 6.3), c: ["#c2412b", "#dd6a2c", "#e09a35", "#9d2c1f", "#b8562e"][Math.floor(rnd(0, 5))] };
      return { x: x, y: y, s: rnd(1, 3.4), vy: rnd(0.4, 1.3), vx: rnd(-0.2, 0.2), f: rnd(0, 6.3), o: rnd(0.45, 0.95) };
    }
    function reset() { items = []; for (var i = 0; i < (COUNT[kind] || 0) * Math.max(0.5, W / 1200); i++) items.push(make(true)); }

    function petal(p) {
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a); ctx.scale(Math.cos(p.f) * 0.9 + 0.1, 1);
      ctx.beginPath();
      ctx.moveTo(0, -p.s);
      ctx.bezierCurveTo(p.s * 0.9, -p.s * 0.6, p.s * 0.7, p.s * 0.8, 0, p.s);
      ctx.bezierCurveTo(-p.s * 0.7, p.s * 0.8, -p.s * 0.9, -p.s * 0.6, 0, -p.s);
      ctx.fillStyle = p.c; ctx.fill(); ctx.restore();
    }
    function leaf(p) {
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a); ctx.scale(Math.cos(p.f) * 0.85 + 0.15, 1);
      var s = p.s;
      ctx.beginPath();
      // a maple leaf: five points
      var pts = [[0, -1], [0.22, -0.42], [0.62, -0.62], [0.46, -0.12], [0.95, 0.05], [0.42, 0.22], [0.5, 0.62], [0.06, 0.4], [0, 0.55], [-0.06, 0.4], [-0.5, 0.62], [-0.42, 0.22], [-0.95, 0.05], [-0.46, -0.12], [-0.62, -0.62], [-0.22, -0.42]];
      for (var i = 0; i < pts.length; i++) { var q = pts[i]; if (i) ctx.lineTo(q[0] * s, q[1] * s); else ctx.moveTo(q[0] * s, q[1] * s); }
      ctx.closePath(); ctx.fillStyle = p.c; ctx.fill();
      ctx.beginPath(); ctx.moveTo(0, 0.5 * s); ctx.lineTo(0, 1.05 * s);
      ctx.strokeStyle = p.c; ctx.lineWidth = 1.2; ctx.stroke();
      ctx.restore();
    }
    function snow(p) {
      ctx.beginPath(); ctx.arc(p.x, p.y, p.s, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255,255,255," + p.o + ")"; ctx.fill();
    }
    function firework() {
      var x = rnd(W * 0.15, W * 0.9), y = rnd(H * 0.12, H * 0.5);
      var cols = ["#ffd66b", "#ff7a7a", "#ffffff", "#ff9ccf", "#9fd3ff"];
      var c = cols[Math.floor(rnd(0, cols.length))], n = Math.floor(rnd(40, 70)), sp = rnd(1.6, 3.2);
      for (var i = 0; i < n; i++) {
        var a = (i / n) * Math.PI * 2 + rnd(-0.05, 0.05), v = sp * rnd(0.75, 1.05);
        sparks.push({ x: x, y: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1, c: c });
      }
    }
    function frame() {
      if (!running) return;
      t++;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (kind === "summer") {
        ctx.globalCompositeOperation = "source-over";
        ctx.fillStyle = "rgba(14,22,44,0.22)";
        ctx.fillRect(0, 0, W, H);
        if (t % 55 === 1 || Math.random() < 0.006) firework();
        ctx.globalCompositeOperation = "lighter";
        for (var i = sparks.length - 1; i >= 0; i--) {
          var s = sparks[i];
          s.x += s.vx; s.y += s.vy; s.vy += 0.025; s.vx *= 0.985; s.vy *= 0.985; s.life -= 0.011;
          if (s.life <= 0) { sparks.splice(i, 1); continue; }
          ctx.globalAlpha = Math.max(0, s.life);
          ctx.fillStyle = s.c;
          ctx.fillRect(s.x, s.y, 2, 2);
        }
        ctx.globalAlpha = 1;
        ctx.globalCompositeOperation = "source-over";
      } else {
        ctx.clearRect(0, 0, W, H);
        for (var j = 0; j < items.length; j++) {
          var p = items[j];
          p.f += 0.03; p.y += p.vy; p.x += p.vx + Math.sin(p.f) * 0.5;
          if (p.a !== undefined) p.a += p.va;
          if (p.y > H + 30 || p.x > W + 60 || p.x < -60) { items[j] = make(false); continue; }
          if (kind === "spring") petal(p); else if (kind === "autumn") leaf(p); else snow(p);
        }
      }
      requestAnimationFrame(frame);
    }
    function start() { if (!running && visible && !document.hidden) { running = true; requestAnimationFrame(frame); } }
    function stop() { running = false; }
    function still() {
      // one quiet frame for people who prefer less motion
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      if (kind === "summer") { for (var k = 0; k < 3; k++) firework(); for (var s = 0; s < 34; s++) { sparks.forEach(function (q) { q.x += q.vx; q.y += q.vy; q.vy += 0.025; }); } sparks.forEach(function (q) { ctx.fillStyle = q.c; ctx.fillRect(q.x, q.y, 2, 2); }); return; }
      items.forEach(function (p) { if (kind === "spring") petal(p); else if (kind === "autumn") leaf(p); else snow(p); });
    }
    size(); reset();
    /* On the all-seasons page the animation follows the season you are reading */
    var page = document.querySelector(".sza");
    var want = kind, swapT = 0;
    function swap() {
      kind = want; sparks = []; items = [];
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      reset();
      if (reduce) still();
      cv.style.opacity = "1";
    }
    // only when the list moves into the next season: the colour blends over, the old animation fades out, the new one fades in
    function setKind(k) {
      if (!k || k === want) return;
      want = k;
      if (page) page.setAttribute("data-season", k);
      clearTimeout(swapT);
      if (reduce) { swap(); return; }
      cv.style.opacity = "0";
      swapT = setTimeout(swap, 600);
    }
    window.__szSetKind = setKind;
    if (reduce) still();
    else {
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) start(); else stop(); }).observe(cv);
      }
      document.addEventListener("visibilitychange", function () { if (document.hidden) stop(); else start(); });
      start();
    }
    var rt;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { size(); reset(); if (reduce) still(); }, 150); });
  }

  /* ---------- the list of places follows the photo in view ---------- */
  var list = document.querySelector(".sz-list");
  var slides = document.querySelectorAll(".sz-slide");
  if (list && slides.length && "IntersectionObserver" in window) {
    var links = list.querySelectorAll("a[data-i]");
    var cur = list.querySelector(".sz-cur");
    function setActive(i) {
      Array.prototype.forEach.call(links, function (a) { a.classList.toggle("on", Number(a.getAttribute("data-i")) === i); });
      if (cur) cur.textContent = (i < 9 ? "0" : "") + (i + 1);
      // keep the chosen name in view when the list is longer than the screen
      var on = list.querySelector("a.on"), box = list.querySelector("ol");
      if (on && list.scrollHeight > list.clientHeight + 4) {
        var top = on.offsetTop - list.clientHeight / 2;
        list.scrollTo({ top: Math.max(0, top), behavior: reduce ? "auto" : "smooth" });
      }
    }
    setActive(0);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) setActive(Number(en.target.getAttribute("data-i"))); });
    }, { rootMargin: "-45% 0px -45% 0px" });
    Array.prototype.forEach.call(slides, function (s) { io.observe(s); });
    Array.prototype.forEach.call(links, function (a) {
      a.addEventListener("click", function (e) {
        var target = document.getElementById(a.getAttribute("href").slice(1));
        if (!target) return;
        e.preventDefault();
        target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
        if (history.replaceState) history.replaceState(null, "", a.getAttribute("href"));
      });
    });
  }

  /* ---------- seasons.html: folio. Names scroll past a line; the one on the line turns red,
     the photo below shows that place, and the background follows its season ---------- */
  var fo = document.querySelector(".szf");
  if (fo) {
    var stage = fo.querySelector(".szf-stage"), box = fo.querySelector(".szf-names"), ol = fo.querySelector(".szf-list");
    var names = Array.prototype.slice.call(fo.querySelectorAll(".szf-name"));
    var phs = Array.prototype.slice.call(fo.querySelectorAll(".szf-ph"));
    var curEl = fo.querySelector(".szf-cur");
    var N = names.length, centers = [], active = -1, ticking = false;
    fo.style.setProperty("--n", String(N));   // set here: the page's security rules block inline styles
    function headerH() { var h = document.querySelector("header"); return h ? h.getBoundingClientRect().height : 0; }
    function measure() {
      centers = names.map(function (a) { return a.offsetTop + a.offsetHeight / 2; });
    }
    function focusY() { return box.clientHeight * (window.innerWidth >= 900 ? 0.5 : 0.42); }
    function range() {
      var top = fo.getBoundingClientRect().top + window.pageYOffset - headerH();
      return { top: top, len: Math.max(1, fo.offsetHeight - stage.offsetHeight) };
    }
    function load(i) {
      var f = phs[i]; if (!f) return;
      var im = f.querySelector("img[data-src]");
      if (im) { im.src = im.getAttribute("data-src"); im.removeAttribute("data-src"); }
    }
    function setActive(i) {
      if (i === active) return;
      active = i;
      names.forEach(function (a, j) { a.classList.toggle("on", j === i); if (j === i) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      phs.forEach(function (f, j) { f.classList.toggle("on", j === i); f.setAttribute("aria-hidden", j === i ? "false" : "true"); });
      for (var k = i - 1; k <= i + 2; k++) load(k);
      if (curEl) curEl.textContent = (i < 9 ? "0" : "") + (i + 1);
      if (window.__szSetKind) window.__szSetKind(names[i].getAttribute("data-season"));
    }
    function update() {
      ticking = false;
      var r = range();
      var p = Math.min(1, Math.max(0, (window.pageYOffset - r.top) / r.len));
      var f = p * (N - 1), a = Math.floor(f), b = Math.min(N - 1, a + 1), t = f - a;
      var c = centers[a] + (centers[b] - centers[a]) * t;
      ol.style.transform = "translate3d(0," + (focusY() - c) + "px,0)";
      setActive(Math.round(f));
    }
    function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    function go(i, smooth) {
      var r = range();
      window.scrollTo({ top: r.top + (N > 1 ? i / (N - 1) : 0) * r.len + 1, behavior: smooth && !reduce ? "smooth" : "auto" });
    }
    names.forEach(function (a, i) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        go(i, true);
        if (history.replaceState) history.replaceState(null, "", a.getAttribute("href"));
      });
    });
    measure(); update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", function () { measure(); update(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { measure(); update(); });
    // a link like seasons.html#autumn-tofukuji, or #winter, opens on that place
    var h = decodeURIComponent((location.hash || "").slice(1));
    if (h) {
      var idx = -1;
      names.forEach(function (a, i) { var id = a.getAttribute("href").slice(1); if (idx < 0 && (id === h || a.getAttribute("data-season") === h)) idx = i; });
      if (idx >= 0) setTimeout(function () { measure(); go(idx, false); update(); }, 60);
    }
  }
})();
