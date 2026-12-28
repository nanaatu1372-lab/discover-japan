/* Opening for the first visit: a hinomaru that fades and zooms into the site. Loaded in <head> so there is no flash. */
(function () {
  try {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!reduce && !localStorage.getItem("dj-intro")) {
      document.documentElement.classList.add("intro-on");
      localStorage.setItem("dj-intro", "1");
    }
  } catch (e) { /* storage blocked: skip the opening */ }
})();
