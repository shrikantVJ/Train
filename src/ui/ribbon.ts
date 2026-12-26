import type { RouteData } from '../core/contracts';
import { BIOMES } from '../world/biomes';
import { el, istTime, num } from './dom';
import { tr } from './i18n';
import { icon } from './icons';
import { sunHeight } from './running';
import type { Scale } from './scale';

interface Source { route: RouteData; length: number; scale: Scale; timeAt(s: number): number }
/** The whole journey as one strip: ground height, land colour, night, stops. Drag to look, let go to travel there. */
export function createRibbon(o: { seek(ms: number): void; now(): void; awake(): void }) {
  const cv = el<HTMLCanvasElement>('canvas'), left = el('span'), right = el('span'), back = el('button.k-now', { hidden: true, onclick: () => o.now() }, tr('Back to now')), tip = el('div.k-tip', { hidden: true }), strip = el('div.k-strip', { role: 'slider', tabIndex: 0, ariaLabel: tr('Journey. Drag, or use the arrow keys, to travel along the route'), 'aria-valuemin': 0 }, cv, tip), root = el('div.k-rib', {}, el('div.k-ribtop', {}, left, back, right), strip);
  let src: Source | null = null, base: HTMLCanvasElement | null = null, key = '', at = 0, drag: number | null = null, live = true, painted = 0;
  const endKm = () => src!.route.stops[src!.route.stops.length - 1].km, dpr = () => Math.min(2, devicePixelRatio || 1);

  function paint() {
    if (!src) return; const { route: R } = src, w = Math.max(2, Math.round(strip.clientWidth * dpr())), h = Math.max(2, Math.round(strip.clientHeight * dpr())), c = document.createElement('canvas'), g = c.getContext('2d')!, n = R.points.length / 3; c.width = cv.width = w; c.height = cv.height = h;
    let top = 60; for (let i = 0; i < n; i += 10) top = Math.max(top, R.points[i * 3 + 2]); const ground = (x: number) => h * (0.86 - 0.62 * (R.points[Math.min(n - 1, Math.round((x / w) * (n - 1))) * 3 + 2] / top));
    let b = 0; for (let x = 0; x < w; x++) { const s = (x / w) * src.length; while (b < R.biomes.length - 1 && s > R.biomes[b].s1) b++; g.fillStyle = BIOMES[R.biomes[b].id].tint; g.fillRect(x, ground(x), 1, h); }
    const fade = g.createLinearGradient(0, 0, 0, h); fade.addColorStop(0, 'rgba(12,14,18,0)'); fade.addColorStop(1, 'rgba(12,14,18,.62)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = fade; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = 'source-over'; const cell = Math.max(2, Math.round(w / 160)); for (let x = 0; x < w; x += cell) { const s = (x / w) * src.length, i = Math.min(n - 1, Math.round((x / w) * (n - 1))) * 3, a = sunHeight(src.timeAt(s), R.points[i], R.points[i + 1]), k = Math.min(1, Math.max(0, (0.05 - a) / 0.2)); if (k > 0) { g.fillStyle = `rgba(10,18,52,${(k * 0.5).toFixed(3)})`; g.fillRect(x, 0, cell, h); } }
    g.fillStyle = 'rgba(255,248,232,.9)'; g.beginPath(); for (const s of R.stops) { const x = Math.min(w - 2 * dpr(), Math.max(2 * dpr(), (src.scale.s(s.km) / src.length) * w)); g.moveTo(x, h * 0.9); g.arc(x, h * 0.9, 1.6 * dpr(), 0, 7); } g.fill(); base = c; painted = performance.now();
  }
  function draw() { if (!base) return; const g = cv.getContext('2d')!, w = cv.width, h = cv.height, x = (drag ?? at) * w; g.clearRect(0, 0, w, h); g.globalAlpha = 0.45; g.drawImage(base, 0, 0); g.globalAlpha = 1; if (x < w - 1) g.drawImage(base, x, 0, w - x, h, x, 0, w - x, h); if (drag !== null) { g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(at * w, 0, dpr(), h); } g.fillStyle = '#ffb23e'; g.fillRect(Math.min(w - 2, Math.max(0, x - dpr())), 0, 2 * dpr(), h); }
  const near = (km: number) => src!.route.stops.reduce((a, b) => (Math.abs(b.km - km) < Math.abs(a.km - km) ? b : a));
  function show(f: number) { drag = Math.min(0.9995, Math.max(0.0005, f)); const km = src!.scale.km(drag * src!.length), s = near(km); tip.hidden = false; root.classList.add('drag'); tip.replaceChildren(el('b', {}, istTime(src!.timeAt(drag * src!.length))), tr(Math.abs(s.km - km) < 6 ? 'At {s}' : 'Near {s}', { s: s.name })); const w = strip.clientWidth, half = tip.offsetWidth / 2; tip.style.left = `${Math.min(w - half, Math.max(half, drag * w))}px`; draw(); }
  const go = () => { if (drag === null || !src) return; const f = drag; drag = null; tip.hidden = true; root.classList.remove('drag'); at = f; o.seek(src.timeAt(f * src.length)); draw(); }, fx = (e: PointerEvent) => { const b = strip.getBoundingClientRect(); return (e.clientX - b.left) / b.width; };
  strip.addEventListener('pointerdown', (e) => { if (!src) return; strip.setPointerCapture(e.pointerId); show(fx(e)); }); strip.addEventListener('pointermove', (e) => { if (drag !== null) { o.awake(); show(fx(e)); } }); strip.addEventListener('pointerup', go); strip.addEventListener('pointercancel', () => { drag = null; tip.hidden = true; root.classList.remove('drag'); draw(); });
  strip.addEventListener('keydown', (e) => { const k = ({ ArrowLeft: -0.005, ArrowRight: 0.005, PageDown: 0.05, PageUp: -0.05 } as Record<string, number>)[e.key]; if (!k || !src) return; e.preventDefault(); e.stopPropagation(); show(at + k); go(); });
  back.prepend(icon('back', 14));
  return {
    root, get dragging() { return drag !== null; },
    set(s: Source) { src = s; key = ''; }, live(v: boolean) { live = v; back.hidden = v; right.hidden = !v; },
    update(s: number) {
      if (!src || !strip.clientWidth) return; const k = `${strip.clientWidth}x${strip.clientHeight}`; if (k !== key || performance.now() - painted > 90000) { key = k; paint(); }
      if (drag !== null) return; at = Math.min(1, Math.max(0, s / src.length)); const km = src.scale.km(at * src.length); left.textContent = tr('{k} km from {s}', { k: num(km), s: src.route.stops[0].name.replace(/ (Jn|Junction)$/, '') }); if (live) right.textContent = tr('{k} km to go', { k: num(endKm() - km) }); strip.setAttribute('aria-valuemax', String(Math.round(endKm()))); strip.setAttribute('aria-valuenow', String(Math.round(km))); strip.setAttribute('aria-valuetext', `${Math.round(km)} km. ${tr('Near {s}', { s: near(km).name })}`); draw();
    },
  };
}
