// Several views in one browser session: node dev/scatter.shots.mjs "<query>" name "eye=..&at=..&fov=..;eye=.." [w] [h] [waitMs]
// While fixing: put "<query>|<name>|<views>" in /tmp/scatter.go within 90 s of the last picture to reload and shoot again in the same session.
import fs from 'node:fs'; import chromium from '@sparticuz/chromium'; import puppeteer from 'puppeteer-core';
let [query, name, views, w = '960', h = '600', wait = '2500'] = process.argv.slice(2); const GO = '/tmp/scatter.go';
const b = await puppeteer.launch({ executablePath: await chromium.executablePath(), headless: 'shell', protocolTimeout: 300000, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
try {
  for (let round = 0; round < 4; round++) {
    const p = await b.newPage(); await p.setViewport({ width: +w, height: +h, deviceScaleFactor: 1 }); let lines = 0; p.on('console', (m) => { if (lines++ < 30 && ['error', 'warn', 'warning', 'info'].includes(m.type())) console.log(`[${m.type()}]`, m.text().slice(0, 1500)); }); p.on('pageerror', (e) => console.log('[pageerror]', String(e.stack ?? e).slice(0, 900)));
    const t = Date.now(); await p.goto(`http://127.0.0.1:5173/dev/scatter.html?${query}&${views.split(';')[0]}`, { waitUntil: 'domcontentloaded', timeout: 120000 }); await p.waitForFunction('window.__ready === true', { timeout: 150000, polling: 500 }).catch(() => console.log('not ready')); console.log('ready', Date.now() - t, 'ms');
    await p.evaluate(() => { window.__khidki.engine.paused = true; }); let i = 0;
    for (const v of views.split(';')) { // step frames by hand: the software renderer is too slow to share with a running loop
      const t1 = Date.now(), url = await p.evaluate(async (q) => { for (const [k, x] of new URLSearchParams(q)) window.__q.set(k, x); const e = window.__khidki.engine; e.ctx.camera; for (let n = 0; n < 4; n++) { e.frame(0.3); await new Promise((r) => setTimeout(r, 0)); } const t = performance.now(); for (let n = 0; n < 60 && window.__scatter.queue > 5 && performance.now() - t < 25000; n++) for (const s of e.ready) if (s.name === 'scatter') s.update(e.ctx); e.frame(0.3); const b = await e.photo(); return new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); }, v);
      const f = `shots/${name}-${i++}.jpg`; fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); console.log(f, Date.now() - t1, 'ms', await p.evaluate('JSON.stringify([window.__scatter, { calls: window.__khidki.engine.renderer.info.render.calls, tris: window.__khidki.engine.renderer.info.render.triangles }])')); }
    await p.close(); console.log('waiting'); let k = 0; while (!fs.existsSync(GO) && k++ < 90) await new Promise((r) => setTimeout(r, 1000)); if (!fs.existsSync(GO)) break; [query, name, views] = fs.readFileSync(GO, 'utf8').trim().split('|'); fs.unlinkSync(GO); console.log('--- round', name);
  }
} finally { await b.close(); }
