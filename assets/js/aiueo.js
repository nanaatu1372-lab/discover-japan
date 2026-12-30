/* Learn Japanese pages (all but Lessons by level): あ い う え お appear one by one in the middle,
   then お swells over the screen as it fades, and the page shows, like the map's red sun. Own code. */
(function () {
  "use strict";
  var cover = document.querySelector(".kana-cover");
  if (!cover) return;
  if (!document.documentElement.classList.contains("intro")) { (cover.remove && cover.remove()); if (typeof bike !== "undefined" && bike) bike.remove(); return; }
  var letters = cover.querySelectorAll(".kc-l");
  function end() { if (cover.parentNode) cover.remove(); }
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !cover.animate) { end(); return; }
  var STEP = 115, gone = false;
  function finish() { if (gone) return; gone = true; end(); }
  /* one at a time in the same spot: each kana shows, then gives way to the next */
  Array.prototype.forEach.call(letters, function (l, i) {
    var last = i === letters.length - 1;
    var frames = last ? [{ opacity: 0, transform: "scale(.9)" }, { opacity: 1, transform: "none" }]
                      : [{ opacity: 0, transform: "scale(.9)" }, { opacity: 1, transform: "none", offset: 0.3 }, { opacity: 1, transform: "none", offset: 0.92 }, { opacity: 0, transform: "none" }];
    l.animate(frames, { duration: last ? 120 : STEP, delay: i * STEP, easing: "ease-out", fill: last ? "both" : "both" });
  });
  var o = letters[letters.length - 1];
  setTimeout(function () {
    /* the others go, お grows to cover the screen and fades, and the page shows behind it */
    /* the earlier kana are already gone (they each fade out on their own), so only お is on screen */
    Array.prototype.forEach.call(letters, function (l) { if (l !== o) l.remove(); });
    var r = o.getBoundingClientRect();
    var far = 2.2 * Math.max(window.innerWidth, window.innerHeight) / Math.max(10, r.height);
    var grow = o.animate([
      { transform: "scale(1)", opacity: 1 },
      { transform: "scale(1.15)", opacity: 1, offset: 0.12 },
      { transform: "scale(" + far * 0.35 + ")", opacity: 0.55, offset: 0.55 },
      { transform: "scale(" + far + ")", opacity: 0.08 }
    ], { duration: 1700, easing: "cubic-bezier(.65,0,.35,1)", fill: "forwards" });
    cover.animate([{ backgroundColor: "rgba(255,255,255,1)" }, { backgroundColor: "rgba(255,255,255,1)", offset: 0.3 }, { backgroundColor: "rgba(255,255,255,0)" }],
      { duration: 1500, easing: "ease-out", fill: "forwards" });
    grow.onfinish = finish;
  }, letters.length * STEP + 120);
  setTimeout(finish, 5200);
  ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) { window.addEventListener(ev, finish, { once: true, passive: true }); });
})();
