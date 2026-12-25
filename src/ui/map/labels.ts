/** Text over the map: greedy collision with hysteresis, soft fades, cached sprites so 150 labels cost almost nothing per frame. */
import { damp } from '../../core/rng';
import { FONT } from './style';

export interface LabelStyle { size: number; weight: number; color: string; spacing?: number; italic?: boolean; pill?: string; halo?: number; /** second line, smaller */ sub?: { size: number; weight: number; color: string } }
export interface LabelCand { key: string; text: string; sub?: string; style: string; x: number; y: number; /** lower wins */ pr: number; /** distance from the point, px */ gap: number; anchors: string; /** keeps the point itself clear */ solid?: boolean; alpha?: number; ref?: number }
interface Sprite { c: HTMLCanvasElement; w: number; h: number }
interface Live { cand: LabelCand; a: number; on: boolean; anchor: string; sp: Sprite; bx: number; by: number }
type Project = (x: number, y: number, out: { x: number; y: number; s: number }) => boolean;

export class LabelLayer {
  readonly canvas = document.createElement('canvas'); private g = this.canvas.getContext('2d')!; private live = new Map<string, Live>(); private sprites = new Map<string, Sprite>(); private w = 1; private h = 1; private dpr = 1; private p = { x: 0, y: 0, s: 0 }; private boxes: number[] = [];
  constructor(private styles: Record<string, LabelStyle>) { Object.assign(this.canvas.style, { position: 'absolute', inset: '0', width: '100%', height: '100%', pointerEvents: 'none' }); this.canvas.setAttribute('aria-hidden', 'true'); document.fonts?.addEventListener?.('loadingdone', () => { this.sprites.clear(); this.live.forEach((l) => (l.sp = this.sprite(l.cand))); }); }
  resize(w: number, h: number, dpr: number) { this.w = w; this.h = h; if (dpr !== this.dpr) this.sprites.clear(); this.dpr = dpr; this.canvas.width = Math.round(w * dpr); this.canvas.height = Math.round(h * dpr); this.live.forEach((l) => (l.sp = this.sprite(l.cand))); }

  private sprite(c: LabelCand): Sprite {
    const key = `${c.style}|${c.text}|${c.sub ?? ''}`; let s = this.sprites.get(key); if (s) return s; if (this.sprites.size > 1200) this.sprites.clear();
    const st = this.styles[c.style], cv = document.createElement('canvas'), g = cv.getContext('2d')!, font = (z: number, w: number) => `${st.italic ? 'italic ' : ''}${w} ${z}px ${FONT}`, sp = `${st.spacing ?? 0}px`; const set = (z: number, w: number) => { g.font = font(z, w); (g as unknown as { letterSpacing: string }).letterSpacing = sp; (g as unknown as { fontKerning: string }).fontKerning = 'normal'; };
    set(st.size, st.weight); const tw = g.measureText(c.text).width; let sw = 0; if (c.sub && st.sub) { set(st.sub.size, st.sub.weight); sw = g.measureText(c.sub).width; }
    const px = st.pill ? 7 : 3, py = st.pill ? 4 : 2, lh = st.size * 1.18, w = Math.ceil(Math.max(tw, sw) + px * 2), h = Math.ceil(lh + (c.sub && st.sub ? st.sub.size * 1.25 : 0) + py * 2); cv.width = Math.ceil(w * this.dpr); cv.height = Math.ceil(h * this.dpr); g.scale(this.dpr, this.dpr);
    if (st.pill) { g.fillStyle = st.pill; g.beginPath(); g.roundRect(0.5, 0.5, w - 1, h - 1, 5.5); g.fill(); g.strokeStyle = 'rgba(255,255,255,.13)'; g.lineWidth = 1; g.stroke(); }
    const line = (t: string, z: number, wt: number, col: string, y: number) => { set(z, wt); g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; if (!st.pill) { g.strokeStyle = `rgba(6,9,15,${st.halo ?? 0.8})`; g.lineWidth = 3.2; g.strokeText(t, px, y); } g.fillStyle = col; g.fillText(t, px, y); };
    line(c.text, st.size, st.weight, st.color, py + st.size * 0.94); if (c.sub && st.sub) line(c.sub, st.sub.size, st.sub.weight, st.sub.color, py + lh + st.sub.size * 0.92);
    s = { c: cv, w, h }; this.sprites.set(key, s); return s;
  }
  private box(a: string, x: number, y: number, gap: number, s: Sprite): [number, number] { return a === 'r' ? [x + gap, y - s.h / 2] : a === 'l' ? [x - gap - s.w, y - s.h / 2] : a === 't' ? [x - s.w / 2, y - gap - s.h] : a === 'b' ? [x - s.w / 2, y + gap] : [x - s.w / 2, y - s.h / 2]; }
  private free(x: number, y: number, w: number, h: number): boolean { const b = this.boxes; for (let i = 0; i < b.length; i += 4) if (x < b[i + 2] && x + w > b[i] && y < b[i + 3] && y + h > b[i + 1]) return false; return true; }

  /** Decide which labels show. Cheap enough to run a few times a second. */
  place(cands: LabelCand[], project: Project, max = 130) {
    const p = this.p, b = this.boxes; b.length = 0; const keep = new Set<string>(); for (const c of cands) { const l = this.live.get(c.key); if (l?.on) c.pr -= 0.35; } cands.sort((a, c) => a.pr - c.pr);
    let n = 0; for (const c of cands) {
      if (n >= max) break; if (!project(c.x, c.y, p) || p.x < -40 || p.y < -20 || p.x > this.w + 40 || p.y > this.h + 20) continue; const sp = this.sprite(c), was = this.live.get(c.key), order = was?.on ? was.anchor + c.anchors : c.anchors, pad = c.style === 'train' ? 2 : 3;
      for (const a of order) { const [x, y] = this.box(a, p.x, p.y, c.gap, sp); if (x < 2 || x + sp.w > this.w - 2 || !this.free(x - pad, y - 1, sp.w + pad * 2, sp.h + 2)) continue; b.push(x - pad, y - 1, x + sp.w + pad, y + sp.h + 1); if (c.solid) b.push(p.x - 4, p.y - 4, p.x + 4, p.y + 4); keep.add(c.key); n++; if (was) { was.cand = c; was.on = true; was.sp = sp; if (was.anchor !== a) { was.anchor = a; was.a *= 0.3; } } else this.live.set(c.key, { cand: c, a: 0, on: true, anchor: a, sp, bx: 0, by: 0 }); break; }
    }
    this.live.forEach((l, k) => { if (!keep.has(k)) l.on = false; });
  }
  /** Draw and fade. `move` may refresh the position of labels tied to moving things. Returns true while fading. */
  draw(dt: number, project: Project, move: (l: LabelCand) => boolean): boolean {
    const g = this.g, d = this.dpr, p = this.p; let busy = false; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.canvas.width, this.canvas.height); const ki = damp(9, dt), ko = damp(14, dt);
    this.live.forEach((l, key) => { const goal = l.on ? l.cand.alpha ?? 1 : 0; if (Math.abs(goal - l.a) > 0.01) { l.a += (goal - l.a) * (goal > l.a ? ki : ko); busy = true; } else l.a = goal; if (!l.on && l.a < 0.02) { this.live.delete(key); return; } if (l.cand.ref !== undefined && !move(l.cand)) { l.on = false; } if (!project(l.cand.x, l.cand.y, p)) return; const [x, y] = this.box(l.anchor, p.x, p.y, l.cand.gap, l.sp); l.bx = x; l.by = y; if (x > this.w || y > this.h || x + l.sp.w < 0 || y + l.sp.h < 0) return; g.globalAlpha = l.a; g.drawImage(l.sp.c, Math.round(x * d), Math.round(y * d)); });
    return busy;
  }
  hit(x: number, y: number, prefix: string): LabelCand | null { for (const [k, l] of this.live) if (l.on && k.startsWith(prefix) && x > l.bx - 4 && x < l.bx + l.sp.w + 4 && y > l.by - 6 && y < l.by + l.sp.h + 6) return l.cand; return null; }
  has(key: string) { return !!this.live.get(key)?.on; }
}
