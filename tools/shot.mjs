// Screenshot a page of the shared dev server. node tools/shot.mjs "<path?query>" out.png [--w 412] [--h 915] [--dpr 1] [--wait 1500] [--timeout 90000] [--eval "js"] [--frames 1 --every 500]
import chromium from '@sparticuz/chromium'; import puppeteer from 'puppeteer-core';
const a = process.argv.slice(2), o = { w: 1280, h: 720, dpr: 1, wait: 1500, timeout: 90000, eval: '', frames: 1, every: 500, base: 'http://127.0.0.1:5173' };
for (let i = a.length - 1; i >= 0; i--) if (a[i].startsWith('--')) { const [k, v] = a.splice(i, 2); const n = k.slice(2); o[n] = typeof o[n] === 'number' ? +v : v; }
const [url, out = 'shots/shot.png'] = a;
const b = await puppeteer.launch({ executablePath: await chromium.executablePath(), headless: 'shell', protocolTimeout: 180000, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files', '--disable-dev-shm-usage'] });
const p = await b.newPage(); await p.setViewport({ width: o.w, height: o.h, deviceScaleFactor: o.dpr, isMobile: o.w < 700, hasTouch: o.w < 700 });
p.on('console', (m) => { if (['error', 'warn', 'warning'].includes(m.type()) || m.text().startsWith('[k]')) console.log(`[${m.type()}]`, m.text().slice(0, 600)); }); p.on('pageerror', (e) => console.log('[pageerror]', String(e.stack ?? e).slice(0, 900)));
try {
  await p.goto(/^(https?|file):/.test(url) ? url : o.base + (url.startsWith('/') ? url : '/' + url), { waitUntil: 'domcontentloaded', timeout: o.timeout });
  await p.waitForFunction('window.__ready === true', { timeout: o.timeout, polling: 500 }).catch(() => console.log('[shot] __ready not set in time'));
  if (o.eval) { const r = await p.evaluate(o.eval); if (r !== undefined) console.log('[eval]', JSON.stringify(r)); } await new Promise((r) => setTimeout(r, o.wait));
  for (let i = 0; i < o.frames; i++) { const f = o.frames > 1 ? out.replace(/\.png$/, `-${i}.png`) : out; await p.screenshot({ path: f }); console.log('saved', f); if (i < o.frames - 1) await new Promise((r) => setTimeout(r, o.every)); }
  const s = await p.evaluate('window.__stats ? JSON.stringify(window.__stats) : null'); if (s) console.log('[stats]', s);
} finally { await b.close(); }
