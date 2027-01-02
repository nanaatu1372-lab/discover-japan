/* Lessons by level page: the words appear one letter at a time on white, then silent clips of
   lesson themes fade in and play one after another under the level buttons. Own code. */
(function () {
  "use strict";
  var hero = document.querySelector(".vhero");
  if (!hero) return;
  var vids = [].slice.call(hero.querySelectorAll(".vh-v"));
  var now = hero.querySelector(".vh-now"), cr = hero.querySelector(".vh-cr");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var cur = 0;

  /* split the words into letters (each language separately) */
  [].slice.call(hero.querySelectorAll("[data-split] [data-lang]")).forEach(function (el) {
    var t = el.textContent, n = 0;
    el.setAttribute("aria-label", t);
    el.textContent = "";
    Array.from(t).forEach(function (ch) {
      var s = document.createElement("span");
      s.className = "ch"; s.setAttribute("aria-hidden", "true");
      s.textContent = ch;
      s.style.transitionDelay = (n * 0.07) + "s";
      n += 1;
      el.appendChild(s);
    });
  });

  function load(v) { if (!v.getAttribute("src")) { v.setAttribute("src", v.getAttribute("data-src")); v.load(); } }
  function label(v) {
    if (now) {
      now.setAttribute("href", v.getAttribute("data-href"));
      var sp = now.querySelectorAll("[data-lang]");
      if (sp[0]) sp[0].textContent = v.getAttribute("data-en");
      if (sp[1]) sp[1].textContent = v.getAttribute("data-ja");
    }
    if (cr) cr.textContent = v.getAttribute("data-credit");
  }
  function play(i) {
    var v = vids[i];
    load(v);
    vids.forEach(function (x, j) { x.classList.toggle("on", j === i); if (j !== i) { try { x.pause(); } catch (e) {} } });
    label(v);
    try { v.currentTime = 0; } catch (e) {}
    var p = v.play(); if (p && p.catch) p.catch(function () {});
    if (vids.length > 1) load(vids[(i + 1) % vids.length]);
  }
  vids.forEach(function (v, i) {
    v.addEventListener("ended", function () { if (i === cur) { cur = (cur + 1) % vids.length; play(cur); } });
  });

  function start() {
    if (reduce) { hero.classList.add("go", "vid", "done"); label(vids[0]); return; }
    hero.classList.add("go");
    load(vids[0]);
    var letters = hero.querySelectorAll("[data-split] .ch").length;
    setTimeout(function () { hero.classList.add("vid"); play(0); }, Math.min(2600, 900 + letters * 35));
    setTimeout(function () { hero.classList.add("done"); }, Math.min(3400, 1700 + letters * 35));
  }
  /* wait for the kabuki rider to leave, when he rides in */
  var cover = document.querySelector(".ride-cover");
  if (cover && document.documentElement.classList.contains("intro")) {
    var t = setInterval(function () { if (!document.body.contains(cover)) { clearInterval(t); start(); } }, 100);
    setTimeout(function () { clearInterval(t); if (!hero.classList.contains("go")) start(); }, 6000);
  } else {
    start();
  }
  /* keep the small matcha box out of the way while the opening fills the screen */
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) {
      document.documentElement.classList.toggle("vh-on", es[0].intersectionRatio > 0.5);
    }, { threshold: [0, 0.5, 1] }).observe(hero);
  }
  /* pause when the page is hidden or the hero is scrolled away */
  document.addEventListener("visibilitychange", function () {
    var v = vids[cur]; if (!v) return;
    if (document.hidden) v.pause(); else if (hero.classList.contains("vid")) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  });
})();
