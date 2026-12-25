/* Khidki offline worker. Rules, in order of importance:
 * 1. Nobody is ever stuck on an old build. The page itself is always asked for from the network first; the kept copy is used only when there is no answer.
 * 2. Every other file is kept under its content number from version.json (tools/version.mjs writes it at build time), so a changed file is fetched again and an unchanged one never is.
 *    Without version.json everything goes to the network first, so a build that forgot it still updates.
 * 3. A new page is kept for offline use only once all of its own scripts are kept too.
 * Only files of this site are touched. Nothing is sent anywhere. */
const FILES = 'khidki-files-1', META = 'khidki-meta-1', ROOT = new URL('./', self.location.href).href, PAGE = ROOT + 'index.html', LIST = ROOT + 'version.json', SLOW = 4000;
/* names that already carry a content hash, written by the bundler */
const HASHED = /\/assets\/[^/]+-[\w-]{8}\.(?:js|css|woff2|webp|bin|png|svg)$/;
let live = null;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('khidki-') && k !== FILES && k !== META) await caches.delete(k); await self.clients.claim(); await refresh(); })()));
self.addEventListener('message', (e) => { if (e.data === 'refresh') e.waitUntil(refresh()); });

const within = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('slow')), ms))]);
const put = async (cache, key, res) => { try { await cache.put(key, res); } catch { /* storage is full: the ride still works, it is only not kept */ } };
const good = (r) => r && r.ok && r.type === 'basic' && r.status === 200;

/** The list of content numbers: fresh when it answers in time, else the one kept from last time. */
async function fetchList() {
  try { const r = await within(fetch(LIST, { cache: 'no-store' }), SLOW); if (!good(r)) throw 0; const j = await r.clone().json(); if (!j.files) throw 0; await put(await caches.open(META), LIST, r); return j; }
  catch { const k = await (await caches.open(META)).match(LIST); return k ? k.json() : null; }
}
const list = () => (live ??= (async () => { const k = await (await caches.open(META)).match(LIST); return k ? k.json() : fetchList(); })());

/** Keep the newest page and everything it starts with, then forget what no page uses any more. */
let busy = null;
const refresh = () => (busy ??= (async () => {
  const v = await (live = fetchList()), c = await caches.open(FILES), r = await fetch(PAGE, { cache: 'no-cache' }).catch(() => null); if (!good(r)) return; const html = await r.clone().text();
  const own = v ? Object.keys(v.files).filter((f) => HASHED.test('/' + f) || v.shell.includes(f)) : [...html.matchAll(/(?:src|href)="\.\/([^"]+)"/g)].map((m) => m[1]);
  for (const f of own) { const res = await answer(new Request(ROOT + f), v); if (!res || !res.ok) return; } await put(c, PAGE, r); if (!v) return;
  for (const q of await c.keys()) { const u = new URL(q.url), path = (u.origin + u.pathname).slice(ROOT.length); if (path !== 'index.html' && !(path in v.files)) await c.delete(q); }
})().catch(() => {}).finally(() => { busy = null; }));

/** One file: kept copy with the right number, else the network, else any older copy. */
async function answer(req, v) {
  const u = new URL(req.url), url = u.origin + u.pathname, path = url.slice(ROOT.length), c = await caches.open(FILES), hashed = HASHED.test(u.pathname), n = v?.files?.[path]?.[0], key = hashed || !n ? url : `${url}?v=${n}`;
  if (hashed || n) { const k = await c.match(key); if (k) return k; }
  try {
    const r = await fetch(hashed ? url : key, hashed ? {} : { cache: 'no-cache' });
    if (good(r)) {
      if (hashed || !n) { await put(c, key, r.clone()); return r; }
      // just after a release the host can still hand out yesterday's file: use it, but never keep it under today's number
      const b = await r.arrayBuffer(), h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map((x) => x.toString(16).padStart(2, '0')).join(''), copy = () => new Response(b, { headers: { 'content-type': r.headers.get('content-type') ?? 'application/octet-stream' } });
      if (h.startsWith(n)) { await put(c, key, copy()); for (const q of await c.keys(url, { ignoreSearch: true })) if (q.url !== key) await c.delete(q); } return copy();
    }
    if (r.status === 404 || r.status < 500) return r; throw 0;
  } catch (e) { const k = await c.match(url, { ignoreSearch: true }); if (k) return k; throw e; }
}
async function page(e) {
  const c = await caches.open(FILES), kept = await c.match(PAGE), net = fetch(e.request.url.split('#')[0], { cache: 'no-cache' }); live = fetchList();
  try { const r = await (kept ? within(net, SLOW) : net); if (!r.ok && kept) throw 0; e.waitUntil(refresh()); return r; } catch (x) { net.catch(() => {}); if (!kept) throw x; e.waitUntil(refresh()); return kept; }
}
self.addEventListener('fetch', (e) => {
  const q = e.request; if (q.method !== 'GET' || !q.url.startsWith(ROOT) || q.headers.has('range')) return; const path = new URL(q.url).pathname;
  if (q.mode === 'navigate') { if (path === new URL(ROOT).pathname || path.endsWith('/index.html')) e.respondWith(page(e)); return; }
  if (q.url.startsWith(LIST)) { e.respondWith((async () => { const v = await list(); return new Response(JSON.stringify(v ?? {}), { headers: { 'content-type': 'application/json' } }); })()); return; } if (path.endsWith('/sw.js')) return;
  e.respondWith((async () => answer(q, await list()))());
});
