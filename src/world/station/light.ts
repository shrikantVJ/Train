import { clamp, smooth } from '../../core/rng';

/** A lamp in station coordinates. `i` is intensity in the contract's surface units times metres squared. */
export interface Lamp { s: number; d: number; h: number; i: number; r: number; g: number; b: number }
/** A roof plan rectangle: under it the sky is mostly hidden. */
export interface Cover { s0: number; s1: number; d0: number; d1: number; h: number }
const CELL = 12;
/** Analytic light for one station: it bakes the slabs per vertex and tints every person and bench by where they stand. */
export class LightField {
  private cells = new Map<number, Lamp[]>(); readonly lamps: Lamp[] = []; readonly covers: Cover[] = [];
  add(l: Lamp) { this.lamps.push(l); const a = Math.floor((l.s - 24) / CELL), b = Math.floor((l.s + 24) / CELL); for (let k = a; k <= b; k++) { let c = this.cells.get(k); if (!c) this.cells.set(k, (c = [])); c.push(l); } }
  cover(c: Cover) { this.covers.push(c); }
  /** rgb = lamp light on a mostly upward surface, a = sky visibility */
  at(s: number, d: number, h: number, up: number, out: Float32Array | number[], o = 0) {
    let r = 0, g = 0, b = 0; const c = this.cells.get(Math.floor(s / CELL));
    if (c) for (const l of c) { const ds = l.s - s, dd = l.d - d, dh = l.h - h, q = ds * ds + dd * dd; if (q > 560) continue; const r2 = q + dh * dh, inv = 1 / Math.sqrt(r2), cs = dh > 0 ? dh * inv : 0, f = (l.i * (up * cs + (1 - up) * 0.55) * (1 - smooth(300, 560, q))) / (r2 + 0.6); r += l.r * f; g += l.g * f; b += l.b * f; }
    let sky = 1; for (const k of this.covers) { if (h > k.h) continue; const e = Math.min(s - k.s0, k.s1 - s, d - k.d0, k.d1 - d); sky = Math.min(sky, 1 - 0.8 * smooth(-3.2, 3.4, e)); }
    out[o] = r; out[o + 1] = g; out[o + 2] = b; out[o + 3] = sky;
  }
  roofed(s: number, d: number) { let v = 0; for (const k of this.covers) v = Math.max(v, smooth(-0.8, 1.2, Math.min(s - k.s0, k.s1 - s, d - k.d0, k.d1 - d))); return v; }
}
export const encodeLamp = (v: number) => clamp(Math.sqrt(v / 4), 0, 1);
