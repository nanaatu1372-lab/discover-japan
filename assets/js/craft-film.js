/* Crafts page: the page opens as an old black-and-white film (grain, scratches, flicker), then turns to colour.
   The crafts are rows (mount.jp style); each row slides in and its picture turns from black-and-white to colour
   when it comes into view. A tap or key skips the film. Own code. */
(function () {
  "use strict";
  var html = document.documentElement, fx = document.querySelector(".film-fx");
  var FILM = 1800;
  function colour() {
    if (!html.classList.contains("film-on")) return;
    html.classList.add("film-colour");
    setTimeout(function () { if (fx) fx.classList.add("gone"); }, 50);
    setTimeout(function () { html.classList.remove("film-on", "film-colour"); if (fx) fx.remove(); watch(); }, 1000);
  }
  if (html.classList.contains("film-on")) {
    var t = setTimeout(colour, FILM);
    ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) {
      window.addEventListener(ev, function () { clearTimeout(t); colour(); }, { once: true, passive: true });
    });
  } else { if (fx) fx.remove(); }

  /* rows: slide in one after another, picture turns to colour */
  var io = null;
  function watch() {
    var rows = document.querySelectorAll(".craft-rows .crow:not(.seen)");
    if (!rows.length) return;
    if (!("IntersectionObserver" in window) || html.classList.contains("film-on")) {
      if (!html.classList.contains("film-on")) Array.prototype.forEach.call(rows, function (r) { r.classList.add("seen", "lit"); });
      return;
    }
    if (!io) io = new IntersectionObserver(function (entries) {
      var k = 0;
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var r = e.target; io.unobserve(r);
        setTimeout(function () { r.classList.add("seen"); }, k * 160);
        setTimeout(function () { r.classList.add("lit"); }, k * 160 + 650);
        k++;
      });
    }, { threshold: 0.25 });
    Array.prototype.forEach.call(rows, function (r) { io.observe(r); });
  }
  document.addEventListener("crafts:rendered", function () {
    /* after a filter or sort, show the new rows at once */
    if (io) Array.prototype.forEach.call(document.querySelectorAll(".craft-rows .crow"), function (r) { r.classList.add("seen", "lit"); });
    else watch();
  });
  if (!html.classList.contains("film-on")) watch();
})();
