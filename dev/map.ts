/** Map test bed: /dev/map.html?t=2026-12-25T19:10&train=22102&z=3&lat=19&lon=73&tilt=40&follow=1&rate=1&sheet=1 (t is IST) */
import { createBus } from '../src/core/bus'; import { createDataStore } from '../src/data'; import { createMap } from '../src/ui/map';
const q = new URLSearchParams(location.search), g = window as unknown as Record<string, unknown>, t0 = q.has('t') ? Date.parse(q.get('t')! + '+05:30') : Date.now(), r0 = Date.now(), rate = Number(q.get('rate') ?? 1), now = () => t0 + (Date.now() - r0) * rate;
const store = createDataStore();
const map = createMap({ root: document.getElementById('r')!, bus: createBus(), store, now, onSelect: (no) => { console.log('[k] select', no); if (no) void map.focusTrain(no); else map.clear(); } }); map.show(); g.map = map; const loop = () => { requestAnimationFrame(loop); map.update(); }; loop(); await map.ready;
if (q.has('z')) map.flyTo(Number(q.get('lat') ?? 19.05), Number(q.get('lon') ?? 73.2), Number(q.get('z'))); if (q.has('train')) { await map.focusTrain(q.get('train')!); if (q.has('follow')) { await new Promise((r) => setTimeout(r, 500)); map.follow(); } }
if (q.has('sheet')) { const s = document.createElement('div'); s.style.cssText = 'position:fixed;left:0;right:0;bottom:0;height:46%;background:#0b0f17e8;border-radius:22px 22px 0 0'; document.body.append(s); }
setTimeout(() => { g.__ready = true; }, Number(q.get('settle') ?? 6000));
