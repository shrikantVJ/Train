// Several real-app views from one browser. tools/slot.sh node tools/terrain/views.mjs <outdir> <w>x<h> "name;<port>;cam=seat&s=70000&t=2026-12-25T16:40" ...
// Afterwards it takes more views, one per line, from <outdir>/cmd until 50 s pass without any (9 minutes at most).
import chromium from '@sparticuz/chromium'; import puppeteer from 'puppeteer-core'; import { existsSync, readFileSync, renameSync } from 'node:fs';
const [out, size, ...first] = process.argv.slice(2), [w, h] = size.split('x').map(Number), T0 = Date.now(), log = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(0) + 's', ...a);
const b = await puppeteer.launch({ executablePath: await chromium.executablePath(), headless: 'shell', protocolTimeout: 180000, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
async function one(v) {
  const [name, port, q] = v.split(';'), p = await b.newPage(); await p.setViewport({ width: w, height: h }); p.on('console', (m) => { if (['error', 'warn', 'warning'].includes(m.type()) && !/404|GPU stall|swiftshader/i.test(m.text())) log(name, m.text().slice(0, 1200)); }); p.on('pageerror', (e) => log(name, '[pageerror]', String(e.stack ?? e).slice(0, 700)));
  try {
    await p.goto(`http://127.0.0.1:${port}/index.html?train=22102&q=medium&${q}`, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__ready===true', { timeout: 120000, polling: 400 }).catch(() => log(name, 'not ready')); await p.evaluate(() => { if (window.__terrain) window.__terrain.fast = true; });
    await p.waitForFunction('!window.__terrain||window.__terrain.pending()<4', { timeout: 30000, polling: 500 }).catch(() => log(name, 'still building')); await new Promise((r) => setTimeout(r, 1500)); await p.screenshot({ path: `${out}/${name}.png` });
    log(name, await p.evaluate(() => { let n = 0, t = 0; const T = window.__terrain; if (T) { const add = (m) => { if (m?.visible) { n++; t += Math.min(m.geometry.index.count, m.geometry.drawRange.count) / 3; } }; for (const q of T.tiles.values()) add(q.patch?.mesh); for (const q of T.segs.values()) add(q.patch?.mesh); } return JSON.stringify({ meshesOn: n, trisOn: t, buildMs: T?.ms, ...window.__stats }); }));
  } catch (e) { log(name, String(e).slice(0, 300)); } await p.close();
}
const run = async (l) => { const q = [...l]; await Promise.all([0, 1].map(async () => { while (q.length) await one(q.shift()); })); log('batch done'); };
try { await run(first); let idle = Date.now(); while (Date.now() - idle < 50000 && Date.now() - T0 < 540000) { if (existsSync(`${out}/cmd`)) { renameSync(`${out}/cmd`, `${out}/cmd.run`); await run(readFileSync(`${out}/cmd.run`, 'utf8').split('\n').filter(Boolean)); idle = Date.now(); } await new Promise((r) => setTimeout(r, 400)); } } finally { await b.close(); }
