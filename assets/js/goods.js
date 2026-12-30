/* Goods page: products from the shop Worker (Printful), bought through Stripe Checkout. Own code. */
(function () {
  "use strict";
  function ja() { return document.documentElement.getAttribute("lang") === "ja"; }
  function T(en, jp) { return ja() ? jp : en; }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function money(p, c) {
    try { return new Intl.NumberFormat(ja() ? "ja-JP" : "en-US", { style: "currency", currency: c }).format(parseFloat(p)); }
    catch (e) { return c + " " + p; }
  }
  function hero() {
    var sec = document.querySelector(".shop-hero");
    if (!sec) return;
    var track = sec.querySelector(".sh-track"), dots = sec.querySelectorAll(".sh-dots i");
    function cur() { return Math.round(track.scrollLeft / Math.max(1, track.clientWidth)); }
    function mark() { var i = cur(); Array.prototype.forEach.call(dots, function (d, k) { d.classList.toggle("on", k === i); }); }
    track.addEventListener("scroll", function () { window.requestAnimationFrame(mark); }, { passive: true });
    track.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault(); track.scrollTo({ left: (cur() + (e.key === "ArrowRight" ? 1 : -1)) * track.clientWidth, behavior: "smooth" });
      }
    });
    /* mouse: drag sideways to change the picture */
    var down = false, x0 = 0, s0 = 0;
    track.addEventListener("mousedown", function (e) { down = true; x0 = e.clientX; s0 = track.scrollLeft; track.classList.add("drag"); e.preventDefault(); });
    window.addEventListener("mousemove", function (e) { if (down) track.scrollLeft = s0 - (e.clientX - x0); });
    window.addEventListener("mouseup", function (e) {
      if (!down) return; down = false; track.classList.remove("drag");
      var dx = e.clientX - x0, i = Math.round(s0 / track.clientWidth) + (dx < -40 ? 1 : dx > 40 ? -1 : 0);
      track.scrollTo({ left: i * track.clientWidth, behavior: "smooth" });
    });
    mark();
  }
  function start() {
    hero();
    var box = document.querySelector(".goods");
    if (!box) return;
    if (new URLSearchParams(location.search).get("thanks") === "1") box.querySelector(".goods-thanks").hidden = false;
    var worker = box.getAttribute("data-worker");
    if (!worker) return;   // shop not connected yet: the preview cards stay
    var grid = box.querySelector("[data-goods-grid]"), msg = box.querySelector(".goods-msg");
    fetch(worker + "/products").then(function (r) { return r.json(); }).then(function (list) {
      if (!Array.isArray(list) || !list.length) return;
      grid.innerHTML = "";
      var soon = box.querySelector("[data-goods-soon]"); if (soon) soon.hidden = true;
      list.forEach(function (p) {
        var card = el("article", "goods-card");
        var fig = el("figure"), img = el("img"); img.src = p.variants[0].image || p.image; img.alt = p.name; img.loading = "lazy";
        fig.appendChild(img); card.appendChild(fig);
        card.appendChild(el("h3", "", p.name));
        var price = el("p", "goods-price", money(p.variants[0].price, p.variants[0].currency));
        card.appendChild(price);
        var sel = null;
        if (p.variants.length > 1) {
          sel = el("select", "goods-size"); sel.setAttribute("aria-label", T("Size / colour", "サイズ・色"));
          p.variants.forEach(function (v) {
            var o = el("option", "", [v.color, v.size].filter(Boolean).join(" / ") || v.name); o.value = v.id; sel.appendChild(o);
          });
          sel.addEventListener("change", function () {
            var v = p.variants.filter(function (x) { return String(x.id) === sel.value; })[0];
            if (v) { price.textContent = money(v.price, v.currency); if (v.image) img.src = v.image; }
          });
          card.appendChild(sel);
        }
        var buy = el("button", "btn-buy goods-buy", T("Buy", "購入する") + " >"); buy.type = "button";
        buy.addEventListener("click", function () {
          buy.disabled = true; buy.textContent = T("Opening checkout…", "お支払い画面を開いています…");
          fetch(worker + "/checkout", { method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ variant: sel ? sel.value : p.variants[0].id, quantity: 1 }) })
            .then(function (r) { return r.json(); })
            .then(function (d) { if (d.url && /^https:\/\/checkout\.stripe\.com\//.test(d.url)) location.href = d.url; else throw new Error(); })
            .catch(function () {
              buy.disabled = false; buy.textContent = T("Buy", "購入する") + " >";
              msg.hidden = false; msg.textContent = T("Sorry, checkout could not open. Please try again.", "お支払い画面を開けませんでした。もう一度お試しください。");
            });
        });
        card.appendChild(buy);
        grid.appendChild(card);
      });
    }).catch(function () {});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
