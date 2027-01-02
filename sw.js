/* Discover Nippon as an app (her ask, 1-2): pages opened once stay readable without a connection.
   Pages and data: the network first, the saved copy when offline. Versioned files (?v=): the saved copy first.
   Other pictures and files: the saved copy at once, refreshed in the background. */
var VERSION = "dn-v1";
var CORE = ["./", "index.html", "offline.html", "manifest.webmanifest", "assets/app/icon-192.png"];
self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== VERSION; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
function put(req, res) {
  if (res && res.ok && res.type === "basic") {
    var copy = res.clone();
    caches.open(VERSION).then(function (c) { c.put(req, copy); });
  }
  return res;
}
self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;      // other sites (photos from Commons, shops) go straight to the network
  var isPage = req.mode === "navigate" || /\.html$/.test(url.pathname) || url.pathname.slice(-1) === "/";
  var isData = /\.json$/.test(url.pathname) || /\.webmanifest$/.test(url.pathname);
  if (isPage || isData) {
    e.respondWith(fetch(req).then(function (res) { return put(req, res); }).catch(function () {
      return caches.match(req, { ignoreSearch: isPage }).then(function (hit) {
        return hit || (isPage ? caches.match("offline.html") : Response.error());
      });
    }));
    return;
  }
  if (url.search.indexOf("v=") >= 0) {
    e.respondWith(caches.match(req).then(function (hit) { return hit || fetch(req).then(function (res) { return put(req, res); }); }));
    return;
  }
  e.respondWith(caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) { return put(req, res); }).catch(function () { return hit; });
    return hit || net;
  }));
});
