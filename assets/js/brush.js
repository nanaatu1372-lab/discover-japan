/* Crafts page opening (her ask 12-31): 日本の手仕事 written as if with a brush, then the page fades in.
   The writing is all CSS; this only lets a tap skip it and takes the cover away when it ends. Own code. */
(function () {
  var c = document.querySelector(".brush-cover");
  if (!c) return;
  function done() { if (c.parentNode) c.parentNode.removeChild(c); }
  c.addEventListener("click", function () { c.classList.add("bc-skip"); setTimeout(done, 400); });
  c.addEventListener("animationend", function (e) { if (e.target === c) done(); });
})();
