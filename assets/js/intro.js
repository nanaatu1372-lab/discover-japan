/* Opening on the top page, every time it opens: a hinomaru that fades and zooms into the site.
   Loaded in <head> so there is no flash. Skipped for people who ask for less motion. */
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce) document.documentElement.classList.add("intro-on");
})();
