// Offline support. Code is always taken from the network first; models and pictures come from the saved copy.
// ASSETS changes whenever a file in assets/ or fonts/ changes (run tools/stamp.py).
const ASSETS = 'assets-9baf9fac28', CODE = 'code-1', SHELL = ['./', 'manifest.webmanifest', 'icons/icon-192.png'];
const heavy = u => /\/(assets|fonts|icons)\//.test(u.pathname);
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CODE).then(c => c.addAll(SHELL)).catch(() => { })); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k != ASSETS && k != CODE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('message', e => { const l = e.data && e.data.keep; if (!Array.isArray(l)) return; e.waitUntil((async () => { for (const s of l) { const u = new URL(s); if (u.origin != location.origin) continue; const c = await caches.open(heavy(u) ? ASSETS : CODE); if (!await c.match(s)) try { await c.add(s); } catch { } } })()); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method != 'GET' || u.origin != location.origin || r.headers.has('range')) return;
  if (heavy(u)) e.respondWith(caches.open(ASSETS).then(async c => { const hit = await c.match(r); if (hit) return hit; const f = await fetch(r); if (f.ok) c.put(r, f.clone()).catch(() => { }); return f; }));
  else e.respondWith(fetch(r).then(f => { if (f.ok) { const k = f.clone(); caches.open(CODE).then(c => c.put(r.mode == 'navigate' ? './' : r, k)).catch(() => { }); } return f; }).catch(async x => { const c = await caches.open(CODE), hit = await c.match(r.mode == 'navigate' ? './' : r, { ignoreSearch: true }); if (hit) return hit; throw x; }));
});
