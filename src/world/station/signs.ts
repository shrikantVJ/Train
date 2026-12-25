import * as THREE from 'three';
import type { Ctx, StationLayout } from '../../core/contracts';
import { getFile } from '../../assets/files';

const FAM: Record<string, string> = { latin: 'KStnLatin', deva: 'KStnDeva', taml: 'KStnTaml', telu: 'KStnTelu', knda: 'KStnKnda' };
const SCRIPT: Record<string, string> = { ta: 'taml', te: 'telu', kn: 'knda', mr: 'deva' };
const loading = new Map<string, Promise<void>>();
/** Load only the scripts this board needs; a missing file falls back to the system font. */
export function loadFonts(l: StationLayout): Promise<unknown> {
  const need = ['latin']; if (l.names.hi || l.names.localLang === 'mr') need.push('deva'); const s = SCRIPT[l.names.localLang ?? '']; if (s && l.names.local) need.push(s);
  return Promise.all(need.map((id) => { let p = loading.get(id); if (!p) loading.set(id, (p = getFile(`fonts/${id}.woff2`).then((b) => new FontFace(FAM[id], b, { weight: '700' }).load()).then((f) => { document.fonts.add(f); }).catch(() => undefined))); return p; }));
}
export const font = (px: number, lang?: string) => `700 ${px}px ${lang ? `${FAM[SCRIPT[lang] ?? 'deva'] ?? 'KStnDeva'}, ` : ''}KStnLatin, "Noto Sans", sans-serif`;
const isDark = 0.94;

function fit(g: CanvasRenderingContext2D, t: string, cx: number, cy: number, maxW: number, px: number, lang?: string, squeeze = 0.62) {
  g.font = font(px, lang); const m = g.measureText(t); let sx = Math.min(1, maxW / m.width); let p = px; if (sx < squeeze) { p = px * (sx / squeeze); sx = squeeze; g.font = font(p, lang); }
  const k = g.measureText(t), h = k.actualBoundingBoxAscent - k.actualBoundingBoxDescent; g.save(); g.translate(cx, cy + h / 2); g.scale(sx, 1); g.fillText(t, 0, 0); g.restore();
}
export interface Rect { x: number; y: number; w: number; h: number }
const S = 1024;
export const NAME_RECT: Rect = { x: 0, y: 0, w: 1024, h: 546 }, WIDE_RECT: Rect = { x: 0, y: 552, w: 1024, h: 239 }, PF_RECT = (n: number): Rect => ({ x: (n % 8) * 128, y: 800 + Math.floor(n / 8) * 112, w: 112, h: 112 });

/** Station name atlas: the big yellow board, a long hanging version, and platform number plates. */
export function drawNameAtlas(l: StationLayout, wideAspect = 5.4): HTMLCanvasElement {
  const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d')!; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const n = l.names;
  const paint = (r: Rect, vig = true) => { g.fillStyle = '#f2bd0c'; g.fillRect(r.x, r.y, r.w, r.h); if (!vig) return; let seed = 7; for (const ch of n.en) seed = (seed * 31 + ch.charCodeAt(0)) >>> 0; const rnd = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
    // Sun-faded top, dust along the bottom, a few drips from the frame bolts.
    const gr = g.createLinearGradient(0, r.y, 0, r.y + r.h); gr.addColorStop(0, 'rgba(255,240,190,.20)'); gr.addColorStop(0.45, 'rgba(255,240,190,0)'); gr.addColorStop(0.8, 'rgba(110,70,20,.03)'); gr.addColorStop(1, 'rgba(95,60,25,.26)'); g.fillStyle = gr; g.fillRect(r.x, r.y, r.w, r.h);
    for (let i = 0; i < 26; i++) { const x = r.x + rnd() * r.w, w = 2 + rnd() * 7, h = r.h * (0.1 + rnd() * 0.35), d = g.createLinearGradient(0, r.y, 0, r.y + h); d.addColorStop(0, `rgba(90,60,25,${0.05 + rnd() * 0.09})`); d.addColorStop(1, 'rgba(90,60,25,0)'); g.fillStyle = d; g.fillRect(x, r.y, w, h); } };
  const rows: { t: string; lang?: string; k: number }[] = []; if (n.local && n.local !== n.hi) rows.push({ t: n.local, lang: n.localLang, k: 0.86 }); if (n.hi) rows.push({ t: n.hi, lang: 'hi', k: 0.92 }); rows.push({ t: n.en, k: 1 });
  const r = NAME_RECT; paint(r); g.strokeStyle = '#17130d'; g.lineWidth = 9; g.strokeRect(r.x + 17, r.y + 17, r.w - 34, r.h - 34); g.fillStyle = `rgba(18,15,12,${isDark})`;
  const foot = l.elev !== undefined ? 74 : 20, top = 40, H = r.h - top - foot - 26, rh = H / rows.length; rows.forEach((q, i) => fit(g, q.t, r.x + r.w / 2, r.y + top + rh * (i + 0.5), r.w - 110, rh * 0.83 * q.k * (rows.length < 2 ? 0.6 : 1), q.lang));
  if (l.elev !== undefined) { g.fillRect(r.x + 60, r.y + r.h - foot - 22, r.w - 120, 3); fit(g, `समुद्र तल से ऊँचाई ${l.elev.toFixed(2)} मी.`, r.x + r.w * 0.29, r.y + r.h - 58, r.w * 0.4, 34, 'hi'); fit(g, `M.S.L. ${l.elev.toFixed(2)} M`, r.x + r.w * 0.74, r.y + r.h - 58, r.w * 0.36, 36); }
  // Long hanging board: drawn square to the quad's own aspect.
  const w = WIDE_RECT; paint(w, false); g.fillStyle = `rgba(18,15,12,${isDark})`; const sq = w.w / w.h / wideAspect; g.save(); g.translate(w.x, w.y); g.scale(1, 1); const k = rows.length, cw = w.w / k; void sq; if (k > 1) rows.forEach((q, i) => fit(g, q.t, cw * (i + 0.5), w.h / 2, cw - 36, w.h * 0.46, q.lang)); else fit(g, n.en, w.w / 2, w.h / 2, w.w - 60, w.h * 0.6); g.restore();
  for (let i = 0; i < 16; i++) { const p = PF_RECT(i); g.fillStyle = '#123a7a'; g.fillRect(p.x, p.y, p.w, p.h); g.fillStyle = '#f6f4ee'; g.beginPath(); g.arc(p.x + 56, p.y + 56, 46, 0, 7); g.fill(); g.fillStyle = '#123a7a'; if (i) fit(g, String(i), p.x + 56, p.y + 56, 68, 66); }
  return c;
}
export function canvasTexture(c: HTMLCanvasElement, ctx: Ctx, flipY = true) { const t = new THREE.CanvasTexture(c); t.flipY = flipY; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(ctx.quality.anisotropy * 2, ctx.renderer.capabilities.getMaxAnisotropy()); return t; }

// ---------- LED boards ----------
export const LED = { main: { x: 0, y: 0, w: 1024, h: 352 } as Rect, other: (i: number): Rect => ({ x: (i % 3) * 340, y: 352 + Math.floor(i / 3) * 116, w: 340, h: 116 }), coach: (i: number): Rect => ({ x: (i % 5) * 204, y: 704 + Math.floor(i / 5) * 48, w: 204, h: 48 }), clock: { x: 680, y: 584, w: 340, h: 116 } as Rect };
export interface LedState { main: string[]; mainLang?: string; others: { pf: string; lines: string[] }[]; coaches: string[]; clock: string }
/** Dot-matrix boards. Text is drawn at one pixel per diode, enlarged without smoothing, then cut into round diodes by a mask. */
export class LedAtlas {
  readonly canvas = document.createElement('canvas'); readonly tex: THREE.CanvasTexture; private g: CanvasRenderingContext2D; private small = document.createElement('canvas'); private sg: CanvasRenderingContext2D; private mask: CanvasPattern; private last = '';
  constructor(ctx: Ctx) { const c = this.canvas; c.width = c.height = 1024; this.g = c.getContext('2d')!; this.sg = this.small.getContext('2d', { willReadFrequently: false })!; const m = document.createElement('canvas'); m.width = m.height = 4; const q = m.getContext('2d')!; q.fillStyle = 'rgba(4,4,6,.93)'; q.fillRect(0, 0, 4, 4); q.globalCompositeOperation = 'destination-out'; q.fillStyle = '#000'; q.beginPath(); q.arc(2, 2, 1.72, 0, 7); q.fill(); this.mask = this.g.createPattern(m, 'repeat')!; this.tex = canvasTexture(c, ctx); }
  private panel(r: Rect, color: string, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) {
    const w = r.w / 4, h = r.h / 4, s = this.small, g = this.sg; if (s.width < 256) { s.width = 256; s.height = 88; } g.fillStyle = '#0a0506'; g.fillRect(0, 0, w, h); g.fillStyle = color; g.textBaseline = 'alphabetic'; g.textAlign = 'center'; draw(g, w, h); const o = this.g; o.imageSmoothingEnabled = false; o.drawImage(s, 0, 0, w, h, r.x, r.y, r.w, r.h); o.save(); o.translate(r.x, r.y); o.fillStyle = this.mask; o.fillRect(0, 0, r.w, r.h); o.restore();
  }
  draw(st: LedState) {
    const key = JSON.stringify(st); if (key === this.last) return; this.last = key; const amber = '#ff9a1f', red = '#ff3b22';
    this.panel(LED.main, amber, (g, w, h) => { fit(g, st.main[0] ?? '', w / 2, h * 0.19, w - 8, 27, st.mainLang, 0.5); g.fillStyle = '#ffe04a'; fit(g, st.main[1] ?? '', w / 2, h * 0.51, w - 8, 25, undefined, 0.5); g.fillStyle = '#ff5a2a'; fit(g, st.main[2] ?? '', w / 2, h * 0.82, w - 8, 21, undefined, 0.5); });
    st.others.slice(0, 8).forEach((o, i) => this.panel(LED.other(i), i % 2 ? amber : red, (g, w, h) => { fit(g, o.lines[0] ?? '', w / 2, h * 0.27, w - 4, 13, undefined, 0.5); fit(g, o.lines[1] ?? '', w / 2, h * 0.75, w - 4, 12, undefined, 0.5); }));
    for (let i = 0; i < 30; i++) this.panel(LED.coach(i), red, (g, w, h) => { const t = st.coaches[i]; if (t) fit(g, t, w / 2, h / 2, w - 2, 11.5, undefined, 0.6); });
    this.panel(LED.clock, red, (g, w, h) => fit(g, st.clock, w / 2, h / 2, w - 8, 25)); this.tex.needsUpdate = true;
  }
}
/** Merged quads that share one atlas. */
export class QuadMesh {
  private pos: number[] = []; private nor: number[] = []; private uv: number[] = []; private col: number[] = []; private idx: number[] = [];
  /** corners bl, br, tl, tr in group space */
  add(p: THREE.Vector3[], n: THREE.Vector3, r: Rect, lamp = [0, 0, 0, 1]) { const b = this.pos.length / 3, u0 = r.x / S, u1 = (r.x + r.w) / S, v0 = 1 - (r.y + r.h) / S, v1 = 1 - r.y / S; for (const q of p) { this.pos.push(q.x, q.y, q.z); this.nor.push(n.x, n.y, n.z); this.col.push(...lamp.slice(0, 3).map((v) => Math.min(1, Math.sqrt(v / 4))), lamp[3]); } this.uv.push(u0, v0, u1, v0, u0, v1, u1, v1); this.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); }
  build(m: THREE.Material): THREE.Mesh | null { if (!this.idx.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 4)); g.setIndex(this.idx); g.computeBoundingSphere(); return new THREE.Mesh(g, m); }
}
