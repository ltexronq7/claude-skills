// Jesus Buddy service worker — the Word stays with you offline
const CACHE = "jesusbuddy-v1";
const SHELL = ["/", "/index.html", "/kjv.json", "/topics.json", "/manifest.webmanifest", "/icon-192.png", "/icon-512.png"];

self.addEventListener("install", (e) => {
  // Cache each shell asset independently so one failure (e.g. a slow/blocked
  // request) doesn't abort the whole install, per caches.addAll's all-or-nothing behavior.
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => Promise.allSettled(SHELL.map((url) => c.add(url))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // Never cache API calls
  if (url.pathname.startsWith("/api/")) return;
  // Cache-first for the shell and Bible data, network fallback + refresh
  e.respondWith(
    caches.match(e.request).then((hit) =>
      hit ||
      fetch(e.request).then((res) => {
        if (res.ok && e.request.method === "GET" && url.origin === location.origin) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copy));
        }
        return res;
      }).catch(() => caches.match("/index.html"))
    )
  );
});
