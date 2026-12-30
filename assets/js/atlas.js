/* Map of Japan (japan-travel-guide.html).
   Spin the Earth, hover a prefecture to light it red, tap it to fly in and open its sights. Own code, no libraries. */
(function () {
  "use strict";
  var root = document.querySelector(".atlas");
  if (!root) return;
  var stage = root.querySelector(".at-stage");
  var cv = root.querySelector(".at-canvas");
  var ctx = cv.getContext("2d");
  var tip = root.querySelector(".at-tip");
  var names = JSON.parse(document.getElementById("atlas-names").textContent);
  var cards = {};
  Array.prototype.forEach.call(root.querySelectorAll(".at-card"), function (c) { cards[c.getAttribute("data-pref")] = c; });
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var D = Math.PI / 180;
  var RED = "#bc002d";

  var prefs = [];          // {slug, rings, box, path}
  var W = 0, H = 0, dpr = 1, R0 = 1;
  var view = { lon: 137, lat: 37, R: 1, cx: 0, cy: 0 };   // R and cx in CSS px
  var hover = null, selected = null, need = true, anim = null, spin = !reduce, lastTouch = 0;
  var JAPAN = [127.5, 30.8, 146, 45.6];

  function isPhone() { return W < 760; }
  function panelW() { return selected && !isPhone() ? Math.min(440, W * 0.37) : 0; }

  function size() {
    var r = stage.getBoundingClientRect();
    W = r.width; H = r.height;
    dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.style.width = W + "px"; cv.style.height = H + "px";
    R0 = Math.min(W, H) * 0.4;
    need = true;
  }

  /* orthographic projection; points behind the Earth are pushed onto its edge */
  function proj(lon, lat, v, out) {
    var l = (lon - v.lon) * D, p = lat * D, p0 = v.lat * D;
    var cp = Math.cos(p), sp = Math.sin(p), c0 = Math.cos(p0), s0 = Math.sin(p0), cl = Math.cos(l);
    var x = cp * Math.sin(l), y = c0 * sp - s0 * cp * cl, c = s0 * sp + c0 * cp * cl;
    if (c < 0) { var n = Math.sqrt(x * x + y * y) || 1; x /= n; y /= n; }
    out[0] = v.cx + x * v.R; out[1] = v.cy - y * v.R; out[2] = c;
    return out;
  }

  var pt = [0, 0, 0];
  var buf = [];
  function ringPath(rings, v, path) {
    for (var i = 0; i < rings.length; i++) {
      var r = rings[i], vis = false, n = r.length;
      for (var j = 0; j < n; j++) {
        proj(r[j][0], r[j][1], v, pt);
        if (pt[2] > 0) vis = true;
        buf[2 * j] = pt[0]; buf[2 * j + 1] = pt[1];
      }
      if (!vis) continue;           // wholly on the far side
      path.moveTo(buf[0], buf[1]);
      for (j = 1; j < n; j++) path.lineTo(buf[2 * j], buf[2 * j + 1]);
      path.closePath();
    }
    return path;
  }

  function graticule(v) {
    ctx.beginPath();
    var lon, lat, s;
    for (lon = -180; lon < 180; lon += 15) {
      s = false;
      for (lat = -80; lat <= 80; lat += 4) {
        proj(lon, lat, v, pt);
        if (pt[2] > 0) { if (s) ctx.lineTo(pt[0], pt[1]); else ctx.moveTo(pt[0], pt[1]); s = true; } else s = false;
      }
    }
    for (lat = -75; lat <= 75; lat += 15) {
      s = false;
      for (lon = -180; lon <= 180; lon += 4) {
        proj(lon, lat, v, pt);
        if (pt[2] > 0) { if (s) ctx.lineTo(pt[0], pt[1]); else ctx.moveTo(pt[0], pt[1]); s = true; } else s = false;
      }
    }
    ctx.strokeStyle = "rgba(255,255,255,0.06)";
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  function draw() {
    need = false;
    var v = view;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    var zoomK = v.R / R0;
    for (var i = 0; i < prefs.length; i++) {
      var p = prefs[i];
      p.path = ringPath(p.rings, v, new Path2D());
      var on = p.slug === hover || p.slug === selected;
      ctx.fillStyle = on ? RED : (selected ? "#d9d6d1" : "#a7a29a");
      ctx.fill(p.path);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = Math.min(1.6, 0.6 + zoomK / 60);
      ctx.stroke(p.path);
    }
    // capital of the chosen prefecture
    if (selected && names[selected] && names[selected].ll) {
      var ll = names[selected].ll;
      proj(ll[0], ll[1], v, pt);
      if (pt[2] > 0) {
        ctx.beginPath(); ctx.arc(pt[0], pt[1], 4.5, 0, Math.PI * 2);
        ctx.fillStyle = "#ffffff"; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = "#141414"; ctx.stroke();
        ctx.font = "700 13px Helvetica, Arial, sans-serif";
        ctx.lineWidth = 3; ctx.strokeStyle = "#ffffff";
        var lang = document.documentElement.getAttribute("lang") === "ja" ? 1 : 0;
        ctx.strokeText(names[selected].cap[lang], pt[0] + 9, pt[1] + 4);
        ctx.fillStyle = "#141414";
        ctx.fillText(names[selected].cap[lang], pt[0] + 9, pt[1] + 4);
      }
    }
  }

  function loop() {
    if (inertia && !dragging && !anim) {
      view.lon -= inertia.x; view.lat = clampLat(view.lat + inertia.y); clampView();
      inertia.x *= 0.93; inertia.y *= 0.93;
      if (Math.abs(inertia.x) + Math.abs(inertia.y) < 0.002) inertia = null;
      need = true;
    }
    if (need) draw();
    requestAnimationFrame(loop);
  }

  function clampLat(l) { return Math.max(24, Math.min(46, l)); }
  function clampView() {
    view.lon = Math.max(126, Math.min(148, view.lon));
    view.lat = clampLat(view.lat);
    var min = fitBox(JAPAN).R * 0.9;
    if (view.R < min) view.R = min;
  }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

  function fitBox(b) {
    var lon = (b[0] + b[2]) / 2, lat = (b[1] + b[3]) / 2;
    var pw = panelW(), sheet = isPhone() && selected ? H * 0.62 : 0;
    var aw = (W - pw) * 0.40, ah = (H - sheet) * 0.40;
    var dx = Math.sin(Math.max(0.2, (b[2] - b[0]) / 2) * D) * Math.cos(lat * D);
    var dy = Math.sin(Math.max(0.2, (b[3] - b[1]) / 2) * D);
    var R = Math.min(aw / dx, ah / dy);
    R = Math.max(R0, Math.min(R0 * 90, R));
    return { lon: lon, lat: lat, R: R, cx: (W - pw) / 2, cy: (H - sheet) / 2 };
  }

  function fly(to, dur) {
    if (anim) cancelAnimationFrame(anim.raf);
    inertia = null;
    if (reduce || !dur) { view.lon = to.lon; view.lat = to.lat; view.R = to.R; view.cx = to.cx; view.cy = to.cy; need = true; anim = null; return; }
    var from = { lon: view.lon, lat: view.lat, R: view.R, cx: view.cx, cy: view.cy };
    var dl = ((to.lon - from.lon) % 360 + 540) % 360 - 180;
    // zoom out a little in the middle of a long flight, then dive in
    var far = false;
    var t0 = performance.now();
    anim = { raf: 0 };
    (function step(now) {
      var t = Math.min(1, (now - t0) / dur), e = ease(t);
      view.lon = from.lon + dl * e;
      view.lat = from.lat + (to.lat - from.lat) * e;
      var lr = Math.log(from.R) + (Math.log(to.R) - Math.log(from.R)) * e;
      if (far && !reduce) lr -= Math.sin(Math.PI * t) * 0.35;
      view.R = Math.exp(lr);
      view.cx = from.cx + (to.cx - from.cx) * e;
      view.cy = from.cy + (to.cy - from.cy) * e;
      need = true;
      if (t < 1) anim.raf = requestAnimationFrame(step); else anim = null;
    })(t0);
  }

  function toJapan(d) { fly(fitBox(JAPAN), d === undefined ? 1200 : d); }

  function prefBox(slug) {
    for (var i = 0; i < prefs.length; i++) if (prefs[i].slug === slug) return prefs[i].box;
    return null;
  }

  function open(slug, push) {
    var card = cards[slug], box = prefBox(slug);
    if (!card || !box) return;
    spin = false;
    selected = slug; hover = null;
    Object.keys(cards).forEach(function (k) { cards[k].hidden = k !== slug; cards[k].classList.remove("show"); });
    stage.classList.add("has-card");
    var b = box.slice();
    var pad = Math.max(b[2] - b[0], b[3] - b[1]) * 0.45 + 0.6;
    b[0] -= pad; b[1] -= pad; b[2] += pad; b[3] += pad;
    fly(fitBox(b), 1500);
    setTimeout(function () { card.classList.add("show"); card.scrollTop = 0; }, reduce ? 0 : 450);
    if (push !== false && history.replaceState) history.replaceState(null, "", "#pref-" + slug);
    need = true;
  }
  function close(silent) {
    if (!selected) return;
    var c = cards[selected];
    if (c) { c.classList.remove("show"); c.hidden = true; }
    selected = null;
    stage.classList.remove("has-card");
    if (history.replaceState) history.replaceState(null, "", location.pathname + location.search);
    if (!silent) toJapan();
    need = true;
  }


  /* the photos of each prefecture's sights: swipe sideways, the sight's name in the list turns red */
  Object.keys(cards).forEach(function (k) {
    var card = cards[k], strip = card.querySelector(".at-slides");
    if (!strip) return;
    var slides = strip.querySelectorAll(".at-slide"), lis = card.querySelectorAll(".at-sights li"), dots = card.querySelectorAll(".at-dots i");
    var credit = card.querySelector(".at-credit"), cur = -1;
    var paired = slides.length === lis.length;   // until every sight has its photo, the list is not tied to the slides
    function mark(i) {
      if (i === cur) return;
      cur = i;
      if (paired) Array.prototype.forEach.call(lis, function (li, j) { li.classList.toggle("on", j === i); });
      Array.prototype.forEach.call(dots, function (d, j) { d.classList.toggle("on", j === i); });
      var s = slides[i];
      if (credit && s) {
        var c = s.getAttribute("data-credit"), pg = s.getAttribute("data-page");
        credit.textContent = "";
        if (c) {
          var a = document.createElement("a");
          a.href = pg; a.target = "_blank"; a.rel = "noopener noreferrer";
          a.textContent = (document.documentElement.getAttribute("lang") === "ja" ? "写真: " : "Photo: ") + c;
          credit.appendChild(a);
        }
      }
    }
    strip.addEventListener("scroll", function () { mark(Math.round(strip.scrollLeft / Math.max(1, strip.clientWidth))); }, { passive: true });
    Array.prototype.forEach.call(lis, function (li, j) {
      var b = li.querySelector(".at-sight");
      if (b && paired) b.addEventListener("click", function () { strip.scrollTo({ left: j * strip.clientWidth, behavior: reduce ? "auto" : "smooth" }); mark(j); });
    });
    mark(0);
  });

  /* "Open the … guide": the O turns into the red sun, rolls to the right end, then grows over the page as it fades, and the guide opens */
  Array.prototype.forEach.call(root.querySelectorAll(".at-more"), function (a) {
    a.addEventListener("click", function (e) {
      if (reduce || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      var dot = a.querySelector(".om-dot");
      var o = a.querySelector('[data-lang="' + (document.documentElement.getAttribute("lang") === "ja" ? "ja" : "en") + '"] .om-o') || a.querySelector(".om-o");
      if (!dot) return;
      e.preventDefault();
      var href = a.getAttribute("href");
      var ar = a.getBoundingClientRect();
      var start = o && o.offsetParent ? o.getBoundingClientRect() : { left: ar.left + 18, top: ar.top + ar.height / 2 - 8, width: 16, height: 16 };
      var size = Math.max(12, start.height * 0.78);
      var x0 = start.left + start.width / 2 - size / 2, y = ar.top + ar.height / 2 - size / 2;
      var x1 = ar.right - size - 14;
      a.classList.add("go");
      dot.style.display = "none";
      var sun = document.createElement("i");
      sun.className = "sun-cover";
      sun.style.cssText = "left:" + x0 + "px;top:" + y + "px;width:" + size + "px;height:" + size + "px;";
      document.body.appendChild(sun);
      var far = Math.hypot(Math.max(x1, innerWidth - x1), Math.max(y, innerHeight - y)) * 2.2 / size;
      var roll = sun.animate([{ transform: "translateX(0)" }, { transform: "translateX(" + (x1 - x0) + "px)" }],
        { duration: 520, easing: "cubic-bezier(.5,0,.2,1)", fill: "forwards" });
      roll.onfinish = function () {
        // a short hold at the end, then a slow, film-like swell over the page as it fades
        var tx = "translateX(" + (x1 - x0) + "px) ";
        var grow = sun.animate([{ transform: tx + "scale(1)", opacity: 1, offset: 0 },
          { transform: tx + "scale(1)", opacity: 1, offset: 0.12 },
          { transform: tx + "scale(" + far * 0.35 + ")", opacity: 0.85, offset: 0.55 },
          { transform: tx + "scale(" + far + ")", opacity: 0.08, offset: 1 }],
          { duration: 1700, easing: "cubic-bezier(.65,0,.35,1)", fill: "forwards" });
        grow.onfinish = leave;
      };
      var gone = false, safety = setTimeout(leave, 3200);   // in case an animation never ends
      // go only once: two navigations put the page in the history twice, so Back needed two taps
      function leave() { if (gone) return; gone = true; clearTimeout(safety); location.href = href; }
    });
  });

  /* coming back with the browser's Back button: take the red circle away */
  function clearSun() {
    Array.prototype.forEach.call(document.querySelectorAll(".sun-cover"), function (x) { x.remove(); });
    Array.prototype.forEach.call(document.querySelectorAll(".at-more.go"), function (a) {
      a.classList.remove("go"); var d = a.querySelector(".om-dot"); if (d) d.style.display = "";
    });
  }
  window.addEventListener("pageshow", clearSun);
  window.addEventListener("pagehide", function () { setTimeout(clearSun, 0); });

  /* hit test in CSS px */
  function hit(x, y) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var dx = x - view.cx, dy = y - view.cy;
    if (dx * dx + dy * dy > view.R * view.R) return null;
    for (var i = prefs.length - 1; i >= 0; i--) {
      if (prefs[i].path && ctx.isPointInPath(prefs[i].path, x * dpr, y * dpr)) return prefs[i].slug;
    }
    return null;
  }

  function label(slug) {
    var n = names[slug];
    var ja = document.documentElement.getAttribute("lang") === "ja";
    return ja ? n.ja : n.en + "  " + n.ja;
  }

  /* pointer: drag to move, tap to choose, pinch to zoom */
  var dragging = false, down = null, moved = 0, inertia = null, last = null, pts = {}, pinch = null;
  function local(e) { var r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  cv.addEventListener("pointerdown", function (e) {
    pts[e.pointerId] = local(e);
    var ids = Object.keys(pts);
    if (ids.length === 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), R: view.R };
      dragging = false;
      return;
    }
    down = local(e); last = { p: down, t: performance.now() }; moved = 0;
    dragging = true; inertia = null; spin = false;
    if (anim) { cancelAnimationFrame(anim.raf); anim = null; }
    if (e.pointerType === "touch") lastTouch = Date.now();
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });
  cv.addEventListener("pointermove", function (e) {
    var p = local(e);
    if (pts[e.pointerId]) pts[e.pointerId] = p;
    if (pinch) {
      var ids = Object.keys(pts);
      if (ids.length === 2) {
        var a = pts[ids[0]], b = pts[ids[1]];
        view.R = Math.min(R0 * 90, pinch.R * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d); clampView();
        need = true;
      }
      return;
    }
    if (dragging && down) {
      var dx = p[0] - last.p[0], dy = p[1] - last.p[1];
      moved += Math.abs(dx) + Math.abs(dy);
      var k = 57.3 / view.R;
      view.lon -= dx * k; view.lat = clampLat(view.lat + dy * k); clampView();
      var now = performance.now(), dt = Math.max(8, now - last.t);
      inertia = { x: dx * k * 16 / dt, y: dy * k * 16 / dt };
      last = { p: p, t: now };
      need = true;
      if (moved > 6) { tip.hidden = true; stage.classList.add("dragging"); }
      return;
    }
    if (e.pointerType === "touch" || Date.now() - lastTouch < 600) return;
    var h = hit(p[0], p[1]);
    if (h !== hover) { hover = h; need = true; }
    cv.style.cursor = h ? "pointer" : "grab";
    if (h) {
      tip.textContent = label(h);
      tip.style.transform = "translate(" + Math.round(p[0] + 14) + "px," + Math.round(p[1] + 14) + "px)";
      tip.hidden = false;
    } else tip.hidden = true;
  });
  function up(e) {
    delete pts[e.pointerId];
    if (pinch) { if (Object.keys(pts).length < 2) pinch = null; return; }
    if (!dragging) return;
    dragging = false;
    stage.classList.remove("dragging");
    if (moved < 6 && down) {
      inertia = null;
      var h = hit(down[0], down[1]);
      if (h) { if (h === selected) close(); else open(h); }
    }
    down = null;
  }
  cv.addEventListener("pointerup", up);
  cv.addEventListener("pointercancel", function (e) { delete pts[e.pointerId]; dragging = false; pinch = null; down = null; stage.classList.remove("dragging"); });
  cv.addEventListener("pointerleave", function () { if (!dragging && hover) { hover = null; need = true; tip.hidden = true; } });
  // pinch on a trackpad (ctrl + wheel); plain scrolling still scrolls the page
  cv.addEventListener("wheel", function (e) {
    if (!e.ctrlKey) return;
    e.preventDefault();
    view.R = Math.min(R0 * 90, view.R * Math.exp(-e.deltaY * 0.01)); clampView();
    need = true;
  }, { passive: false });

  Array.prototype.forEach.call(root.querySelectorAll(".at-close"), function (b) { b.addEventListener("click", function () { close(); }); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && selected) close(); });
  // the list under the map flies to the prefecture first; a second tap opens the guide
  Array.prototype.forEach.call(root.querySelectorAll(".at-index a[data-pref]"), function (a) {
    a.addEventListener("click", function (e) {
      var s = a.getAttribute("data-pref");
      if (selected === s) return;
      e.preventDefault();
      var hd = document.querySelector(".site-header");
      window.scrollTo({ top: stage.getBoundingClientRect().top + window.pageYOffset - (hd ? hd.offsetHeight : 0), behavior: reduce ? "auto" : "smooth" });
      setTimeout(function () { open(s); }, reduce ? 0 : 350);
    });
  });
  // the JA / EN switch changes the capital's label
  new MutationObserver(function () { need = true; }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });

  var resizeT;
  window.addEventListener("resize", function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(function () {
      var oldR0 = R0; size();
      view.R *= R0 / oldR0;
      if (selected) open(selected, false);
      else toJapan(0);
      need = true;
    }, 120);
  });

  function json(u) { return fetch(u).then(function (r) { if (!r.ok) throw r; return r.json(); }); }
  size();
  view.R = R0; view.cx = W / 2; view.cy = H / 2;
  root.classList.add("js");
  requestAnimationFrame(loop);
  json("data/globe-japan.json").then(function (j) {
    Object.keys(j).forEach(function (code) { prefs.push({ slug: j[code].slug, rings: j[code].r, box: j[code].b }); });
    need = true;
    var m = /^#pref-([a-z-]+)$/.exec(location.hash);
    if (m && cards[m[1]]) { setTimeout(function () { open(m[1], false); }, reduce ? 0 : 500); }
    else toJapan(0);
  });
})();
