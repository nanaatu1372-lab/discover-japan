/* Crafts page opening (her ask 12-31): the title 日本の手仕事 writes itself stroke by stroke in place
   (SVG in shop.html, built by scripts/brush_title.py), then the page fades in (CSS). A tap skips it. Own code. */
(function () {
  var h = document.documentElement;
  if (!h.classList.contains("intro")) return;
  function go() {
    var a = document.getElementById("bw0");
    if (a && a.beginElement) { try { a.beginElement(); return; } catch (e) {} }
    h.classList.add("bc-skip");
  }
  function skip() { h.classList.add("bc-skip"); document.removeEventListener("click", skip, true); }
  document.addEventListener("click", skip, true);
  setTimeout(function () { document.removeEventListener("click", skip, true); }, 2800);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
