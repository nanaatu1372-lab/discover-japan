/* Crafts page: start in the old black-and-white film look before anything shows. Own code. */
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce) document.documentElement.classList.add("film-on");
})();
