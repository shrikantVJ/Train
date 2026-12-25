// Many views in one browser: node dev/track.shots.mjs "<base query>" name "s=8000&eye=..&at=.." name2 "..." [--w 1100 --h 650]
import fs from 'node:fs'; import chromium from '@sparticuz/chromium'; import puppeteer from 'puppeteer-core';
const a = process.argv.slice(2); let w = 1100, h = 650; for (let i = a.length - 1; i >= 0; i--) if (a[i] === '--w' || a[i] === '--h') { const v = +a[i + 1]; if (a[i] === '--w') w = v; else h = v; a.splice(i, 2); }
// @file: first line is the base query, then one 'name query' per line, read when the browser slot is free.
if (a[0]?.startsWith('@')) { const L = fs.readFileSync(a[0].slice(1), 'utf8').split('\n').filter(Boolean); a.length = 0; a.push(L[0]); for (const l of L.slice(1)) { const i = l.indexOf(' '); a.push(l.slice(0, i), l.slice(i + 1)); } }
const base = a.shift(), b = await puppeteer.launch({ executablePath: await chromium.executablePath(), headless: 'shell', protocolTimeout: 500000, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
try {
  const p = await b.newPage(); await p.setViewport({ width: w, height: h }); p.on('console', (m) => { if (['error', 'warn', 'warning'].includes(m.type())) console.log(`[${m.type()}]`, m.text().slice(0, 1500)); }); p.on('pageerror', (e) => console.log('[pageerror]', String(e.stack ?? e).slice(0, 900)));
  const t0 = Date.now(); await p.goto(`http://127.0.0.1:5173/dev/track.html?${base}&${a[1]}`, { waitUntil: 'domcontentloaded', timeout: 90000 }); await p.waitForFunction('window.__ready === true', { timeout: 120000, polling: 300 }).catch(() => console.log('not ready')); console.log('ready', Date.now() - t0);
  for (let i = 0; i < a.length; i += 2) { const r = await p.evaluate((q) => window.__shot(q), a[i + 1]); fs.writeFileSync(`shots/track-${a[i]}.png`, Buffer.from(r.url.split(',')[1], 'base64')); console.log(a[i], `tris ${r.tris} calls ${r.calls} ${r.ms} ms`); }
} finally { await b.close(); }
