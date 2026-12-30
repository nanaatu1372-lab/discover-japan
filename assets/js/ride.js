/* Learn Japanese pages: the kabuki rider crosses the screen from left to right and the page
   is uncovered behind him; once he has left on the right, the whole page shows. Own code. */
(function () {
  "use strict";
  var cover = document.querySelector(".ride-cover"), bike = document.querySelector(".ride-bike");
  if (!cover || !bike) return;
  function end() { cover.remove(); bike.remove(); }
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) { end(); return; }
  var started = false, DUR = 2300;
  function run() {
    if (started) return; started = true;
    var t0 = null;
    function frame(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / DUR);
      p = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;      // ease in and out
      var vw = window.innerWidth, bw = bike.offsetWidth || 300;
      var x = -bw + p * (vw + bw * 1.05);
      bike.style.transform = "translateX(" + x + "px)";
      var edge = Math.max(0, x + bw * 0.45);                            // the page opens just behind him
      cover.style.clipPath = "inset(0 0 0 " + edge + "px)";
      if (p < 1) window.requestAnimationFrame(frame); else end();
    }
    window.requestAnimationFrame(frame);
  }
  if (bike.complete && bike.naturalWidth) run();
  else { bike.addEventListener("load", run); bike.addEventListener("error", end); setTimeout(function () { if (!started) end(); }, 1500); }
  ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) { window.addEventListener(ev, end, { once: true, passive: true }); });
})();
