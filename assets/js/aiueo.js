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
  var STEP = 140, gone = false;
  function finish() { if (gone) return; gone = true; end(); }
  Array.prototype.forEach.call(letters, function (l, i) {
    l.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }],
      { duration: 220, delay: i * STEP, easing: "cubic-bezier(.2,.7,.2,1)", fill: "both" });
  });
  var o = letters[letters.length - 1];
  setTimeout(function () {
    /* the others go, お grows to cover the screen and fades, and the page shows behind it */
    Array.prototype.forEach.call(letters, function (l, i) {
      if (l !== o) l.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, fill: "forwards" });
    });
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
  }, letters.length * STEP + 220);
  setTimeout(finish, 5200);
  ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) { window.addEventListener(ev, finish, { once: true, passive: true }); });
})();
