/* Crafts page opening (her ask 12-31): the big title 日本の手仕事 writes itself in place, stroke by stroke in
   stroke order, like a brush, then the page fades in (CSS). Drawn on a canvas so it also works on iPhone.
   The stroke centre lines come from scripts/brush_title.py; they only uncover the real glyph. A tap skips it. Own code. */
(function () {
  var h = document.documentElement;
  if (/brushslow/.test(location.hash)) h.classList.add("intro");
  if (!h.classList.contains("intro")) return;
  var S = [[["M26,12 L26,92", 82.0], ["M26,12 L74,12 L74,92", 130.0], ["M26,51 L74,51", 50.0], ["M26,88 L74,88", 50.0]], [["M8,30 L92,30", 86.0], ["M50,6 L50,96", 92.0], ["M49,34 Q34,62 8,80", 64.2], ["M51,34 Q66,62 92,80", 64.2], ["M30,72 L70,72", 42.0]], [["M56,22 C52,48 44,72 30,82 C17,90 9,70 14,52 C21,30 44,17 66,22 C89,28 96,56 82,73 C74,83 63,89 52,91", 277.4]], [["M74,8 Q50,18 22,22", 56.0], ["M14,40 L86,40", 74.0], ["M8,61 L92,61", 86.0], ["M50,16 L50,93 L39,86", 92.0]], [["M40,6 Q28,32 8,52", 58.3], ["M24,36 L24,96", 62.0], ["M38,37 L96,37", 60.0], ["M67,8 L67,88", 82.0], ["M38,88 L96,88", 60.0]], [["M10,13 L90,13", 82.0], ["M28,22 L28,40", 20.0], ["M28,22 L72,22 L72,40", 64.0], ["M28,40 L72,40", 46.0], ["M6,53 L94,53", 90.0], ["M18,63 L82,63 L82,80", 83.0], ["M18,80 L82,80", 66.0], ["M50,4 L50,95 L39,88", 106.0]]];
  var TEXT = "日本の手仕事";
  var SLOW = /brushslow/.test(location.hash) ? 12 : 1;   // for checking the writing frame by frame
  function finish() { h.classList.add("bc-skip"); }
  function skip() { finish(); h.classList.add("bc-tap"); document.removeEventListener("click", skip, true); }
  document.addEventListener("click", skip, true);
  setTimeout(function () { document.removeEventListener("click", skip, true); }, 2800);
  function dbg(m) { if (SLOW === 1) return; var d = document.getElementById("bc-dbg"); if (!d) { d = document.createElement("p"); d.id = "bc-dbg"; document.body.appendChild(d); } d.textContent += " | " + m; }
  window.addEventListener("error", function (e) { dbg("ERR " + e.message); });
  function go() {
    var box = document.querySelector(".mz-t-b"), txt = box && box.querySelector(".bc-txt");
    dbg("go box " + !!box + " txt " + !!txt + " p2d " + !!window.Path2D);
    if (!box || !txt || !window.Path2D) return finish();
    var cs = getComputedStyle(box), em = parseFloat(cs.fontSize) || 40, dpr = Math.min(window.devicePixelRatio || 1, 3);
    var cv = document.createElement("canvas");
    cv.className = "bc-cv"; cv.setAttribute("aria-hidden", "true");
    cv.width = Math.round(em * dpr); cv.height = Math.round(em * 6 * dpr);
    box.appendChild(cv);
    var r = cv.getBoundingClientRect(); dbg("cv " + Math.round(r.width) + "x" + Math.round(r.height) + " at " + Math.round(r.left) + "," + Math.round(r.top) + " em " + em + " dpr " + dpr);
    var g = cv.getContext("2d"), k = em * dpr / 100;
    var font = "800 " + (100 * k) + "px " + cs.fontFamily;
    var ink = document.createElement("canvas");   // the whole title, drawn once
    ink.width = cv.width; ink.height = cv.height;
    var gi = ink.getContext("2d");
    gi.fillStyle = "#bc002d"; gi.font = font; gi.textAlign = "center"; gi.textBaseline = "alphabetic";
    for (var i = 0; i < TEXT.length; i++) gi.fillText(TEXT[i], 50 * k, (i * 100 + 87) * k);
    var list = [], t = 0;
    S.forEach(function (strokes, ci) {
      if (ci) t += 0.04;
      strokes.forEach(function (s) {
        var dur = Math.max(0.035, Math.min(0.16, s[1] / 1500));
        list.push({ ci: ci, p: new Path2D(s[0]), len: s[1], t0: t, t1: t + dur }); t += dur;
      });
    });
    var total = t, start = null;
    function frame(now) {
      if (h.classList.contains("bc-skip")) return;
      if (start === null) start = now;
      var el = (now - start) / 1000 / SLOW;
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = "source-over"; g.clearRect(0, 0, cv.width, cv.height);
      g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = "#000"; g.lineWidth = 32;
      list.forEach(function (s) {
        if (el <= s.t0) return;
        var f = Math.min(1, (el - s.t0) / (s.t1 - s.t0));
        g.setTransform(k, 0, 0, k, 0, s.ci * 100 * k);
        g.setLineDash([s.len * f, s.len + 1]);
        g.stroke(s.p);
      });
      g.setTransform(1, 0, 0, 1, 0, 0); g.setLineDash([]);
      g.globalCompositeOperation = "source-in";   // keep the title's ink only where the brush has passed
      g.drawImage(ink, 0, 0);
      if (SLOW > 1 && !frame.n) { frame.n = 1; dbg("frame ok total " + total.toFixed(2) + " font " + font); }
      if (el < total + 0.3) requestAnimationFrame(frame); else finish();
    }
    var ready = Promise.race([document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve(), new Promise(function (r) { setTimeout(r, 200); })]);
    ready.then(function () { requestAnimationFrame(frame); });
    setTimeout(finish, 4000 * SLOW);   // never leave the title hidden
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
