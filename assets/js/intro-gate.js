/* Runs before the page shows: the opening animation is only for pages opened from the menu. Own code. */
(function () {
  try {
    if (sessionStorage.getItem("dn-intro") === "1") {
      sessionStorage.removeItem("dn-intro");
      document.documentElement.classList.add("intro");
    }
  } catch (e) {}
})();
