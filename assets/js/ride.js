/* Learn Japanese pages: the kabuki rider crosses the screen from left to right and the page
   is uncovered behind him; once he has left on the right, the whole page shows. Own code. */
(function () {
  "use strict";
  var cover = document.querySelector(".ride-cover"), bike = document.querySelector(".ride-bike");
  if (!cover || !bike) return;
  if (!document.documentElement.classList.contains("intro")) { (cover.remove && cover.remove()); if (typeof bike !== "undefined" && bike) bike.remove(); return; }
  function end() { cover.remove(); bike.remove(); }
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) { end(); return; }
  var started = false, DUR = 2800;
  function run() {
    if (started) return; started = true;
    var t0 = null;
    function frame(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / DUR);
      p = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;      // ease in and out
      var vw = window.innerWidth, vh = window.innerHeight, bw = bike.offsetWidth || 300;
      var r = bike.getBoundingClientRect(), mid = r.top + r.height / 2;
      /* a ">" opening: its point just behind the bike, its two arms trailing back and spreading
         to the top and bottom of the screen, so the page widens out from behind him */
      var depth = Math.max(vw, vh) * 0.55;
      var x = -bw + p * (vw + depth + bw * 0.6);
      bike.style.transform = "translateX(" + x + "px)";
      var tip = x + bw * 0.4, back = tip - depth;
      cover.style.clipPath = "polygon(" + back + "px 0px, " + (vw + 2) + "px 0px, " + (vw + 2) + "px " + (vh + 2) + "px, " +
        back + "px " + (vh + 2) + "px, " + tip + "px " + mid + "px)";
      if (p < 1) window.requestAnimationFrame(frame); else end();
    }
    window.requestAnimationFrame(frame);
  }
  if (bike.complete && bike.naturalWidth) run();
  else { bike.addEventListener("load", run); bike.addEventListener("error", end); setTimeout(function () { if (!started) end(); }, 1500); }
  ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) { window.addEventListener(ev, end, { once: true, passive: true }); });
})();
