/* Crafts page opening (her ask 12-31): the title 日本の手仕事 writes itself stroke by stroke in place
   (SVG in shop.html, built by scripts/brush_title.py), then the page fades in (CSS). When the writing ends,
   the plain title takes its place so every stroke shows whole. A tap skips it. Own code. */
(function () {
  var h = document.documentElement;
  if (!h.classList.contains("intro")) return;
  function finish() { h.classList.add("bc-skip"); }
  function go() {
    var a = document.getElementById("bw0"), all = document.querySelectorAll(".bc-svg animate"), last = all[all.length - 1];
    if (!a || !a.beginElement) return finish();
    try { a.beginElement(); } catch (e) { return finish(); }
    if (last) last.addEventListener("endEvent", finish);
    setTimeout(finish, 2200);   // in case the end event never comes
  }
  function skip() { finish(); h.classList.add("bc-tap"); document.removeEventListener("click", skip, true); }
  document.addEventListener("click", skip, true);
  setTimeout(function () { document.removeEventListener("click", skip, true); }, 2800);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
