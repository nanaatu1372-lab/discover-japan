/* Lessons by level page: the words appear one letter at a time on white; then a red circle (the
   flag's sun) pops up at the right edge and each silent clip of a lesson theme opens out of it,
   a new one every 2 seconds, under the level buttons. Own code. */
(function () {
  "use strict";
  var hero = document.querySelector(".vhero");
  if (!hero) return;
  var vids = [].slice.call(hero.querySelectorAll(".vh-v"));
  var dot = hero.querySelector(".vh-dot");
  var now = hero.querySelector(".vh-now"), cr = hero.querySelector(".vh-cr");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var cur = -1, EVERY = 2000, POP = 350, OPEN = 800, timer = null;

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

  function load(v) { if (v && !v.getAttribute("src")) { v.setAttribute("src", v.getAttribute("data-src")); v.load(); } }
  function play(v) { try { v.currentTime = 0; } catch (e) {} var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  function label(v) {
    if (now) {
      now.setAttribute("href", v.getAttribute("data-href"));
      var sp = now.querySelectorAll("[data-lang]");
      if (sp[0]) sp[0].textContent = v.getAttribute("data-en");
      if (sp[1]) sp[1].textContent = v.getAttribute("data-ja");
    }
    if (cr) cr.textContent = v.getAttribute("data-credit");
  }
  /* the red circle pops, then the next clip opens out of it and fills the screen */
  function show(i) {
    var v = vids[i];
    cur = i;
    load(v); play(v);
    load(vids[(i + 1) % vids.length]);
    if (dot) dot.classList.add("pop");
    setTimeout(function () {
      if (dot) dot.classList.remove("pop");
      v.classList.add("open");
      label(v);
      setTimeout(function () {
        vids.forEach(function (x) { if (x !== v) { x.classList.remove("shown", "open"); try { x.pause(); } catch (e) {} } });
        v.classList.remove("open"); v.classList.add("shown");
      }, OPEN);
    }, POP);
  }
  function next() { show((cur + 1) % vids.length); }

  function start() {
    if (reduce) { hero.classList.add("go", "vid", "done"); vids[0].classList.add("shown"); label(vids[0]); return; }
    hero.classList.add("go");
    load(vids[0]);
    var letters = hero.querySelectorAll("[data-split] .ch").length;
    var t1 = Math.min(2600, 900 + letters * 35);
    setTimeout(function () { hero.classList.add("vid"); show(0); timer = setInterval(next, EVERY); }, t1);
    setTimeout(function () { hero.classList.add("done"); }, t1 + 900);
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
  /* stop when the page is hidden, carry on when it comes back */
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { clearInterval(timer); timer = null; vids.forEach(function (x) { try { x.pause(); } catch (e) {} }); }
    else if (hero.classList.contains("vid") && !reduce && !timer) { if (vids[cur]) play(vids[cur]); timer = setInterval(next, EVERY); }
  });
})();
