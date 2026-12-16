/* Service Worker: App-Huelle offline, Daten und Modelle immer frisch aus dem Netz. */
const V = "v2";
const PROPS = "props-v1";
const SHELL = `shell-${V}`, RUNTIME = `rt-${V}`;
const FILES = ["./", "index.html", "style.css", "office.css", "app.js", "office3d.js", "vendor/three.module.min.js", "vendor/addons/loaders/GLTFLoader.js", "vendor/addons/utils/BufferGeometryUtils.js", "manifest.webmanifest", "icon-192.png"];

self.addEventListener("install", (e) => { e.waitUntil(caches.open(SHELL).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => ![SHELL, RUNTIME, PROPS].includes(k)).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin) return;           // GitHub-API & CDN: normal
  if (u.search === "?o=1" && /\/model\.glb$/.test(u.pathname)) {            // Bueroobjekte: Cache zuerst (Modelle sind gross)
    e.respondWith(caches.open(PROPS).then(async (c) => { const hit = await c.match(r); if (hit) return hit; const res = await fetch(r); if (res.ok) c.put(r, res.clone()); return res; }));
    return;
  }
  if (/\.(json)$/.test(u.pathname) || /\/assets\/.+\.(glb|fbx|zip)$/.test(u.pathname)) return;   // Daten & Modelle: immer Netz
  if (/\/assets\/.+\.(webp|png|jpg)$/.test(u.pathname)) {                    // Vorschaubilder: Cache zuerst, begrenzt
    e.respondWith(caches.open(RUNTIME).then(async (c) => {
      const hit = await c.match(r); if (hit) return hit;
      const res = await fetch(r); if (res.ok) { c.put(r, res.clone()); c.keys().then((ks) => ks.length > 300 && c.delete(ks[0])); } return res;
    }).catch(() => fetch(r)));
    return;
  }
  e.respondWith(fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(SHELL).then((c) => c.put(r, cp)); } return res; }).catch(() => caches.match(r, { ignoreSearch: true }).then((h) => h || caches.match("index.html"))));   // Huelle: Netz zuerst, offline aus Cache
});
