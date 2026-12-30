/* Lessons from zero: each picture starts as an old ink print and turns into its modern colour version
   when its row comes into view (or when you point at it). Own code. */
(function () {
  "use strict";
  var rows = document.querySelectorAll(".lesson-rows .lrow");
  if (!rows.length) return;
  if (!("IntersectionObserver" in window)) { Array.prototype.forEach.call(rows, function (r) { r.classList.add("lit"); }); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { var r = e.target; setTimeout(function () { r.classList.add("lit"); }, 450); io.unobserve(r); }
    });
  }, { threshold: 0.6 });
  Array.prototype.forEach.call(rows, function (r) { io.observe(r); });
})();
