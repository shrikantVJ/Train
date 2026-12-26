/** Share this moment: a picture with its place and time, and a link that opens the same train at the same spot and minute. No seat, name or ticket is ever in it. */
import { stopS } from '../core/stations';
import { kmScale } from './scale';
import type { CameraMode, RouteData } from '../core/contracts';
import { getSeat } from '../world/interior';
import { el, istTime } from './dom';
import { dayName, tr } from './i18n';
import type { UIDeps } from './index';
import { sheet } from './sheet';

export interface Moment { train: string; ms: number; s: number; cam: CameraMode; side?: 'L' | 'R' }
const stamp = (ms: number) => new Date(ms + 198e5).toISOString().slice(0, 19), short = (s: string) => s.replace(/ (Jn|Junction)$/, '');
export function momentLink(m: Moment, page: string): string { const q = new URLSearchParams({ train: m.train, t: stamp(m.ms), at: String(Math.round(m.s)), cam: m.cam }); if (m.side) q.set('side', m.side); return `${page.split(/[?#]/)[0].replace(/index\.html$/, '')}?${q.toString().replace(/%3A/g, ':')}`; }
/** Only what a link of ours can hold; anything else is ignored. */
export function readMoment(q: URLSearchParams): Moment | null { const train = q.get('train') ?? '', at = Number(q.get('at')), t = q.get('t') ?? '', ms = /^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d)?$/.test(t) ? Date.parse(`${t}+05:30`) : NaN, cam = q.get('cam') ?? 'seat', side = q.get('side'); if (!/^\d{5}$/.test(train) || !q.has('at') || !Number.isFinite(at) || at < 0 || !Number.isFinite(ms)) return null; return { train, ms, s: at, cam: (['seat', 'door', 'cab', 'chase', 'drone', 'trackside', 'platform', 'orbit'].includes(cam) ? cam : 'seat') as CameraMode, ...(side === 'L' || side === 'R' ? { side } : {}) }; }
export function placeText(route: RouteData, s: number, length: number): string { const S = route.stops, km = kmScale(S, S.map((q) => stopS(route, q))).km(s), p = route.passing.length ? route.passing.reduce((a, b) => (Math.abs(b.s - s) < Math.abs(a.s - s) ? b : a)) : null; if (p) return tr(Math.abs(p.s - s) < 700 ? 'At {s}' : 'Near {s}', { s: short(p.name) }); return tr('Near {s}', { s: short(S.reduce((a, b) => (Math.abs(b.km - km) < Math.abs(a.km - km) ? b : a)).name) }); }
export function momentText(route: RouteData, s: number, length: number, ms: number): string[] { const S = route.stops; return [`${route.trainNo} ${tr('{a} to {b}', { a: short(S[0].name), b: short(S[S.length - 1].name) })}`, `${placeText(route, s, length)}, ${dayName(ms)}, ${istTime(ms)}`]; }
export function here(d: UIDeps): { m: Moment; text: string[]; link: string } | null { const r = d.ride(); if (!r) return null; const c = r.ctx, side = c.cameraMode === 'seat' ? getSeat()?.side : undefined, m: Moment = { train: c.route.trainNo, ms: d.now(), s: c.visualS, cam: c.cameraMode, ...(side ? { side } : {}) }; return { m, text: momentText(c.route, m.s, c.track.length, m.ms), link: momentLink(m, location.href) }; }

/** Writes two quiet lines along the bottom edge. */
export async function caption(b: Blob, lines: string[]): Promise<Blob> {
  const bmp = await createImageBitmap(b), cv = document.createElement('canvas'), W = (cv.width = bmp.width), H = (cv.height = bmp.height), g = cv.getContext('2d')!; g.drawImage(bmp, 0, 0); bmp.close(); let u = Math.max(13, Math.min(W, H) / 26); const fit = (t: string, w: number) => { g.font = `${w} ${u}px Khidki, system-ui, "Noto Sans", sans-serif`; return g.measureText(t).width; }; while (u > 9 && Math.max(fit(lines[0], 640), fit(lines[1], 440)) > W - u * 2.4) u *= 0.94;
  const s = g.createLinearGradient(0, H - u * 5.4, 0, H); s.addColorStop(0, 'rgba(8,10,13,0)'); s.addColorStop(1, 'rgba(8,10,13,.78)'); g.fillStyle = s; g.fillRect(0, H - u * 5.4, W, u * 5.4); g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; fit(lines[0], 640); g.fillText(lines[0], u * 1.2, H - u * 2.55); g.fillStyle = 'rgba(255,255,255,.86)'; fit(lines[1], 440); g.fillText(lines[1], u * 1.2, H - u * 1.2);
  return new Promise((r) => cv.toBlob((x) => r(x ?? b), 'image/jpeg', 0.93));
}
/** With a photo already taken, or one of what you see now. */
export function shareSheet(d: UIDeps, shot?: Blob, at = here(d)): HTMLElement | null {
  if (!at) return null; let words = true, file: File | null = null, url = ''; const img = el<HTMLImageElement>('img.k-shot', { alt: tr('The photo to share'), hidden: true }), say = el('p.k-note', { role: 'status' }, tr('Taking the photo')), save = el<HTMLAnchorElement>('a.k-soft', { download: `khidki-${at.m.train}.jpg` }, tr('Save photo')), text = `${at.text.join('\n')}\n${at.link}`;
  const copy = async () => { try { await navigator.clipboard.writeText(at.link); say.textContent = tr('Link copied. It opens this train at this place and minute.'); } catch { say.textContent = at.link; } };
  const send = el<HTMLButtonElement>('button.k-go', { onclick: async () => { const n = navigator as Navigator; if (!n.share) { await copy(); return; } try { await n.share(file && n.canShare?.({ files: [file] }) ? { files: [file], text } : { title: at.text[0], text: at.text.join('\n'), url: at.link }); } catch { /* closed by the person */ } } }, tr('share' in navigator ? 'Share' : 'Copy link')), mark = el('button.k-row.k-switch', { role: 'switch', onclick: () => { words = !words; void draw(); } }, el('div', {}, el('b', {}, tr('Place and time on the photo'))), el('i'));
  const raw = shot ? Promise.resolve(shot) : d.photo().catch(() => null); async function draw() { mark.setAttribute('aria-checked', String(words)); const b = await raw; if (!b) { img.hidden = save.hidden = mark.hidden = true; say.textContent = ''; return; } const out = words ? await caption(b, at!.text).catch(() => b) : b; if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(out); file = new File([out], `khidki-${at!.m.train}.jpg`, { type: 'image/jpeg' }); img.src = url; save.href = url; img.hidden = false; if (say.textContent === tr('Taking the photo')) say.textContent = ''; }
  const box = sheet(tr('Share this moment'), at.text.join('. '), img, say, mark, send, el('div.k-two', {}, save, 'share' in navigator ? el('button.k-soft', { onclick: () => void copy() }, tr('Copy link')) : el('button.k-soft', { onclick: () => box.remove() }, tr('Close'))), el('p.k-note', {}, tr('The link holds the train, place, time and view. Nothing about you or your ticket.'))); box.firstElementChild!.classList.add('k-high'); void draw();
  const t = setInterval(() => { if (!box.isConnected) { clearInterval(t); if (url) URL.revokeObjectURL(url); } }, 3000); return box;
}
