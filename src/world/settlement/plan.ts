/**
 * Where people live. Pure and deterministic per 500 m of line: the same village always stands in the same place. Real things (towns with
 * their populations, landmarks, crossings) come from route.features; the layout of lanes and which house stands where is artistic.
 */
import type { BiomeId, Ctx, RouteFeature } from '../../core/contracts';
import { clamp, hash2, mulberry, noise2, smooth } from '../../core/rng';
import { BIOMES } from '../biomes';
import { bodies, pondsNear, type WaterBody } from '../terrain';
import { bridgesOf, stationSpans, tunnelsOf } from '../track/layout';
import { clashes, occupy } from './occupied';
import { FOOT } from './parts';

export const CHUNK = 500;
/** ground: how the height is found. drop: metres sunk. far: distance where it is gone. lit: 1 keeps its lamps on all night. */
export interface Item { part: string; x: number; z: number; s: number; yaw: number; scale: number; far: number; tint: number; lit: number; dy: number; pitch?: boolean; onHill?: boolean; /** absolute world height wins over the ground */ y?: number; rotor?: number; still?: boolean }
export interface Lamp { x: number; z: number; s: number; h: number; kind: 0 | 1 | 2; size: number; color: number; seed: number; /** set when the height is already known */ y?: number }
export interface Wire { ax: number; az: number; bx: number; bz: number; s: number; pole: 'ht' | 'lt'; yaw: number }
export interface Chunk { i: number; items: Item[]; lamps: Lamp[]; wires: Wire[]; undo: (() => void)[] }
interface Town { mid: number; half: number; dc: number; R: number; core: number; pop: number }
interface Yard { s0: number; s1: number; lo: number; hi: number; halt: boolean }

const REGION: Record<string, string[]> = { tn_flat: ['house_tn_flat_a', 'house_tn_flat_b', 'house_tn_flat_c'], thatch: ['house_thatch_a', 'house_thatch_b'], ap_flat: ['house_ap_flat_a', 'house_ap_flat_b'], stone: ['house_stone_a', 'house_ap_flat_b'], mh_tile: ['house_mh_tile_a', 'house_mh_tile_b'], brick: ['house_brick_a', 'house_ap_flat_a'], town: ['town_house_a', 'town_house_b', 'town_house_c', 'town_house_d'], apartment: ['apt_mumbai_a', 'apt_mumbai_b'] };
const URBAN = new Set<BiomeId>(['urban', 'mumbai_urban']);
/** Yaw that turns a part's front (+X) to a world direction. */
const face = (dx: number, dz: number) => Math.atan2(-dz, dx);
type R = () => number; const pickOf = <T>(l: readonly T[], r: number) => l[Math.min(l.length - 1, Math.floor(r * l.length))];

/** Spans sorted into 1 km drawers, so a lookup touches only what is close. */
class Drawers<T> { private m = new Map<number, T[]>(); constructor(l: T[], span: (t: T) => [number, number]) { for (const t of l) { const [a, b] = span(t); for (let k = Math.floor(a / 1000); k <= b / 1000; k++) { let q = this.m.get(k); if (!q) this.m.set(k, (q = [])); q.push(t); } } } at(s: number): T[] { return this.m.get(Math.floor(s / 1000)) ?? NONE as T[]; } }
const NONE: unknown[] = [];

export class Planner {
  private yardAt!: Drawers<Yard>; private holeAt!: Drawers<{ s0: number; s1: number; w: number }>; private townAt!: Drawers<Town>;
  private towns: Town[] = []; private yards: Yard[]; private water: WaterBody[]; private holes: { s0: number; s1: number; w: number }[] = []; private marks: RouteFeature[] = []; private cross: RouteFeature[] = []; private w = { x: 0, y: 0, z: 0 }; private nearWater: WaterBody[] = [];
  constructor(private ctx: Ctx, private rows: number) {
    const r = ctx.route; this.water = bodies(r, ctx.track); for (const b of bridgesOf(r)) this.holes.push({ s0: b.s0 - 12, s1: b.s1 + 12, w: 40 }); for (const t of tunnelsOf(r)) this.holes.push({ s0: t.s0 - 60, s1: t.s1 + 60, w: 90 });
    this.yards = stationSpans(r).map((p) => { let lo = -9, hi = 14; for (const a of p.platforms) { lo = Math.min(lo, a.dMin); hi = Math.max(hi, a.dMax); } for (const t of p.tracks) { lo = Math.min(lo, t.dMain - 3); hi = Math.max(hi, t.dMain + 3); } return { s0: p.s0, s1: p.s1, lo, hi, halt: p.stop >= 0 }; });
    for (const f of r.features) {
      if (f.type === 'town') { const pop = Number(f.params?.pop ?? ({ 3: 400000, 2: 60000, 1: 12000 } as Record<string, number>)[String(f.params?.size ?? 1)] ?? 15000); this.towns.push({ mid: (f.s0 + f.s1) / 2, half: Math.max(500, (f.s1 - f.s0) / 2), dc: f.side ? (f.d ?? 600) * f.side : 0, R: 260 + Math.sqrt(pop) * 1.3, core: clamp(Math.log10(pop) - 3.55, 0.35, 2.3), pop }); }
      if (f.type === 'landmark' && FOOT[String(f.params?.node ?? '')]) this.marks.push(f); if (f.type === 'levelcrossing' || (f.type === 'road' && f.params?.crossing)) this.cross.push(f);
    }
    this.yardAt = new Drawers(this.yards, (y) => [y.s0 - 320, y.s1 + 320]); this.holeAt = new Drawers(this.holes, (h) => [h.s0 - 60, h.s1 + 60]); this.townAt = new Drawers(this.towns, (q) => [q.mid - q.half * 1.15, q.mid + q.half * 1.15]);
  }
  /** 0 open country, about 1 a small town, over 2 the middle of a city. */
  density(s: number, d: number): number {
    let v = 0; for (const t of this.townAt.at(s)) { if (Math.abs(s - t.mid) > t.half * 1.15) continue; const a = (s - t.mid) / (t.half * 1.15), b = (d - t.dc) / t.R; v = Math.max(v, t.core * (1 - a * a - b * b)); }
    const m = this.ctx.track.biomeAt(s), id = m.mix > 0.5 ? m.b : m.a; if (id === 'mumbai_urban') v = Math.max(v, 1.5); else if (id === 'urban') v = Math.max(v, 0.62 * smooth(520, 200, Math.abs(d))); return v;
  }
  biome(s: number): BiomeId { const m = this.ctx.track.biomeAt(s); return m.mix > 0.5 ? m.b : m.a; }
  /** The countryside a town stands in, for its older houses. */
  private region(s: number): BiomeId { const id = this.biome(s); if (!URBAN.has(id)) return id; if (id === 'mumbai_urban') return 'konkan'; for (let k = 1; k < 14; k++) for (const e of [-1, 1]) { const q = this.biome(clamp(s + e * k * 5000, 0, this.ctx.track.length)); if (!URBAN.has(q)) return q; } return 'deccan_plateau'; }
  private house(id: BiomeId, r: R): string { const h = BIOMES[id].houses; let t = 0; for (const k in h) t += h[k]; let u = r() * t; for (const k in h) if ((u -= h[k]) <= 0) return pickOf(REGION[k] ?? REGION.ap_flat, r()); return 'house_ap_flat_a'; }
  /** Distance of the town's main street from our track. Bends round stations. */
  street(s: number, side: number): number { let d = 47 + 9 * noise2(s / 700 + side * 31, side * 7); for (const y of this.yardAt.at(s)) { if (s < y.s0 - 300 || s > y.s1 + 300) continue; const edge = (side < 0 ? -y.lo : y.hi) + (y.halt ? 74 : 40), k = smooth(y.s0 - 280, y.s0 - 40, s) * smooth(y.s1 + 280, y.s1 + 40, s); d = Math.max(d, d + (edge - d) * k); } return side > 0 ? d + 5.3 : d; }
  /** Is this spot of radius q clear of the railway, water, bridges and tunnels? */
  free(s: number, d: number, q: number, x: number, z: number): boolean {
    if (d > -11 - q && d < 16.5 + q) return false; if (s < 5 || s > this.ctx.track.length - 5) return false;
    for (const y of this.yardAt.at(s)) if (s > y.s0 - 30 - q && s < y.s1 + 30 + q && d > y.lo - (y.halt ? 52 : 12) - q && d < y.hi + (y.halt ? 52 : 12) + q) return false;
    for (const h of this.holeAt.at(s)) if (s > h.s0 - q && s < h.s1 + q && Math.abs(d) < h.w + q) return false;
    for (const w of this.nearWater) if (Math.abs(w.x - x) < w.radius + q && Math.abs(w.z - z) < w.radius + q && w.sd(x, z) > -q - 5) return false; return true;
  }
  plan(i: number): Chunk {
    const c: Chunk = { i, items: [], lamps: [], wires: [], undo: [] }, r = mulberry(Math.imul(i + 17, 2654435761)), s0 = i * CHUNK, mid = s0 + CHUNK / 2; if (mid < -CHUNK || mid > this.ctx.track.length + CHUNK) return c; const id = this.biome(clamp(mid, 0, this.ctx.track.length)), o = this.ctx.track.at(mid, 0, 0, this.w), ox = o.x, oz = o.z; this.nearWater = this.water.filter((w) => Math.hypot(w.x - ox, w.z - oz) < w.radius + 1100);
    this.landmarks(c, s0); this.crossings(c, s0, r);
    if (id === 'mumbai_urban') this.mumbai(c, s0, r); else this.town(c, s0, r);
    if (!URBAN.has(id)) { this.village(c, s0, id); this.country(c, s0, id, r); } this.lines(c, s0); return c;
  }
  /** Put a part at route coordinates, facing `turn` radians from the direction away from the track (0 = outward on the right). */
  private put(c: Chunk, part: string, s: number, d: number, yaw: number, o: Partial<Item> & { pad?: number; loose?: boolean; ghost?: boolean } = {}): Item | null {
    const f = FOOT[part], w = this.ctx.track.at(s, d, 0, this.w), sc = o.scale ?? 1, p = o.pad ?? 0.3; const q = Math.min(f[2] - f[0], f[3] - f[1]) / 2 * sc; if (!o.loose && !this.free(s, d, q, w.x, w.z)) return null; const e = o.still ? -1.4 : p; /* road pieces overlap their neighbours a little */ if (!o.ghost && clashes(w.x, w.z, yaw, f[0] * sc - e, f[1] * sc - p, f[2] * sc + e, f[3] * sc + p, o.still ? 0 : 0.4)) return null;
    if (!o.ghost) c.undo.push(occupy(w.x, w.z, yaw, f[0] * sc - p, f[1] * sc - p, f[2] * sc + p, f[3] * sc + p));
    const it: Item = { part, x: w.x, z: w.z, s, yaw, scale: sc, far: 130 + f[4] * 150, tint: 0xffffff, lit: 0, dy: -0.06, ...o }; c.items.push(it); return it;
  }
  private dir(s: number, a: number, b: number): number { const f = this.ctx.track.frameAt(s); return face(f.tx * a + f.rx * b, f.tz * a + f.rz * b); }
  private lamp(c: Chunk, it: Item | null, kind: 0 | 1 | 2, fx: number, h: number, size: number, color: number, r: number) { if (it) c.lamps.push({ x: it.x + Math.cos(it.yaw) * fx, z: it.z - Math.sin(it.yaw) * fx, s: it.s, h, kind, size, color, seed: r }); }
  private paint(r: R): number { const v = 0.8 + 0.25 * r(), a = (r() - 0.5) * 0.14, b = (r() - 0.5) * 0.1; const q = (x: number) => clamp(Math.round(x * 235), 60, 255); return (q(v + a) << 16) | (q(v) << 8) | q(v - a + b); }

  private town(c: Chunk, s0: number, r: R) {
    if (this.density(s0, 0) < 0.02 && this.density(s0 + CHUNK, 0) < 0.02 && this.density(s0 + 250, 300) < 0.02 && this.density(s0 + 250, -300) < 0.02 && this.density(s0 + 250, -900) < 0.02 && this.density(s0 + 250, 900) < 0.02) return; const reg = this.region(s0 + 250);
    for (const side of [-1, 1]) {
      // Main street with lamps, wires and hoardings.
      for (let s = s0 + 6; s < s0 + CHUNK; s += 12) { const d = this.street(s, side), n = this.density(s, d * side); if (n < 0.22) continue; const d2 = this.street(s + 6, side) - this.street(s - 6, side); this.put(c, 'road12', s, d * side, this.dir(s, 12, d2 * side), { pad: 0.2, pitch: true, dy: 0.05, far: 800, still: true }); }
      for (let s = s0 + 14, k = 0; s < s0 + CHUNK; s += 34, k++) { const d = this.street(s, side), n = this.density(s, d * side); if (n < 0.22) continue; const led = n > 1 && k % 3 > 0, l = this.put(c, led ? 'street_light_led' : 'street_light', s, (d + 4.9) * side, this.dir(s, 0, -side), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1, led ? 0xdfeaff : 0xffa347, r()); }
      const max = this.rows; for (let row = 0; row < max; row++) {
        const back = row === 0, lane = Math.floor((row + 1) / 2), off = row === 0 ? -13.5 : row === 1 ? 13.5 : 13.5 + (lane - 1) * 36 + (row % 2 ? 18.5 : -1.5) - 0, far = row < 2 ? 1500 : row < 4 ? 760 : 620;
        for (let s = s0 + 3 + r() * 4; s < s0 + CHUNK;) {
          const D = this.street(s, side) + off, n = this.density(s, D * side), block = ((s % 84) + 84) % 84; let step = 12.6; if (block < 9) { s += 9 - block + 0.5; continue; } if (r() > clamp(n * 1.15 + (row < 2 ? 0.15 : -0.05), 0, 0.96)) { s += step * (0.6 + r()); continue; }
          const big = n > 1.15 && r() < 0.09 + 0.05 * n, shop = row < 2 && r() < 0.3 + 0.12 * n, townish = r() < n * 0.62; let part = big && row > 0 ? (r() < 0.25 && n > 1.8 ? 'office_glass' : 'apt_mumbai_a') : shop ? (r() < 0.55 ? 'shop_row_a' : 'shop_row_b') : townish ? pickOf(REGION.town, r()) : this.house(reg, r); if (part === 'house_thatch_a' && n > 0.7) part = 'house_ap_flat_b';
          const f = FOOT[part], w = f[3] - f[1]; s += w / 2 + 0.5; const it = this.put(c, part, s, (D + (r() - 0.5) * 1.6) * side, this.dir(s, 0, back || (row > 1 && row % 2 === 0) ? side : -side), { tint: this.paint(r), far: f[4] > 20 ? 2400 : far, lit: shop && r() < 0.3 ? 1 : 0, pad: 0.1 }); if (it) this.lamp(c, it, 1, f[2] - 0.6, 2.7, part.startsWith('apt') ? 0.9 : 0.55, r() < 0.55 ? 0xffc27a : 0xe8f1ff, r()); s += w / 2 + r() * 2.2;
        }
      }
      // Things a town has: overhead tank, masts, hoardings, people and parked wheels on the street.
      const n0 = this.density(s0 + 250, this.street(s0 + 250, side) * side); if (n0 > 0.25) {
        if (r() < 0.3) this.put(c, r() < 0.5 ? 'overhead_tank' : 'water_tower', s0 + r() * CHUNK, (this.street(s0 + 250, side) + 32 + r() * 60) * side, r() * 6.28, { far: 2000 }); if (r() < 0.42) this.mast(c, s0 + r() * CHUNK, (this.street(s0 + 250, side) + 32 + r() * 80) * side, r); if (r() < 0.6) { const s = s0 + r() * CHUNK, b = this.put(c, r() < 0.5 ? 'billboard' : 'hoarding', s, (this.street(s, side) - 9) * side, this.dir(s, 0.45, -side), { far: 900, lit: 1 }); this.lamp(c, b, 1, 1.5, 7, 0.8, 0xeaf2ff, 0); }
        const folk = ['person_stand_a', 'person_stand_b', 'person_walk_a', 'person_walk_b', 'person_saree_a', 'person_saree_b', 'motorbike', 'scooter', 'auto_rickshaw', 'bicycle', 'motorbike', 'cow', 'dog_sleeping']; for (let k = 0; k < 6 + 9 * n0; k++) { const s = s0 + r() * CHUNK, d = this.street(s, side) + (r() < 0.5 ? -1 : 1) * (3.9 + r() * 1.3), p = pickOf(folk, r()); this.put(c, p, s, d * side, r() < 0.7 ? this.dir(s, r() < 0.5 ? 1 : -1, (r() - 0.5) * 0.6) : r() * 6.28, { ghost: true, far: p.startsWith('auto') ? 300 : 190 }); }
      }
    }
  }
  private mast(c: Chunk, s: number, d: number, r: R) { const it = this.put(c, 'cell_tower', s, d, r() * 6.28, { far: 2600, lit: 1 }); this.lamp(c, it, 2, 0, 42.6, 1.4, 0xff2a14, r()); }

  /** Mumbai: boundary walls, huts against the line, chawls, then apartment slabs and towers behind. */
  private mumbai(c: Chunk, s0: number, r: R) {
    const wall = ['wall_railway_6', 'wall_railway_6_b', 'wall_railway_6_c', 'wall_railway_6_d', 'wall_railway_6_e'];
    for (const side of [-1, 1]) {
      for (let s = s0 + 3; s < s0 + CHUNK; s += 6) { if (noise2(s / 160, side * 5) < -0.55) continue; let d = side < 0 ? 12.2 : 17.8; for (const y of this.yardAt.at(s)) if (s > y.s0 - 60 && s < y.s1 + 60) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + 6); const w = this.ctx.track.at(s, d * side, 0, this.w); if (this.holeAt.at(s).some((h) => s > h.s0 && s < h.s1) || !this.free(s, (d + 9) * side, 0.5, w.x, w.z)) continue; this.put(c, pickOf(wall, hash2(Math.floor(s / 6), side)), s, d * side, this.dir(s, 0, -side), { loose: true, pad: 0.1, far: 420, dy: 0 }); }
      const zone = (s: number) => hash2(Math.floor(s / 140) * 3 + side, 91);
      for (let s = s0 + 4; s < s0 + CHUNK;) { const z = zone(s), part = z < 0.36 ? 'slum_cluster' : z < 0.56 ? 'chawl_a' : z < 0.86 ? pickOf(['apt_mumbai_a', 'apt_mumbai_b'], r()) : z < 0.93 ? 'factory_shed' : ''; if (!part) { s += 30; continue; } const f = FOOT[part], w = f[3] - f[1]; s += w / 2 + 1; let d = (z < 0.36 ? 26 : z < 0.56 ? 30 : z < 0.86 ? 38 : 44) + r() * 3; for (const y of this.yardAt.at(s)) if (s > y.s0 - 70 && s < y.s1 + 70) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + (y.halt ? 70 : 28)); d += side > 0 ? 5.3 : 0;
        const it = this.put(c, part, s, d * side, this.dir(s, 0, z < 0.8 ? -side : side), { tint: this.paint(r), pad: 0.2, far: f[4] > 12 ? 1900 : 900, lit: 0 }); this.lamp(c, it, part === 'slum_cluster' ? 0 : 1, f[2], 4, 0.6, r() < 0.5 ? 0xffb765 : 0xeaf2ff, r()); if (part === 'slum_cluster') this.put(c, 'slum_cluster', s, (d + 17) * side, this.dir(s, 0, side), { tint: this.paint(r), far: 600 }); s += w / 2 + (z < 0.36 ? 0.4 : 5 + r() * 9); }
      for (let k = 0; k < 2; k++) for (let s = s0 + 10 + r() * 20; s < s0 + CHUNK; s += 36 + r() * 24) { const d = (k ? 165 : 98) + r() * 34, u = r(); if (u < 0.14) continue; const part = k ? (u < 0.42 ? 'tower_modern' : u < 0.8 ? 'apt_mumbai_c' : 'office_glass') : (u < 0.55 ? 'apt_mumbai_b' : u < 0.8 ? 'apt_mumbai_c' : 'apt_mumbai_a'), it = this.put(c, part, s, d * side, this.dir(s, 0, r() < 0.7 ? -side : side), { tint: this.paint(r), far: k ? 3000 : 2300, scale: 0.94 + r() * 0.12 }); if (part === 'tower_modern' || part === 'apt_mumbai_c') this.lamp(c, it, 2, 0, FOOT[part][4] * (it?.scale ?? 1), 1.3, 0xff2a14, r()); }
      for (let s = s0 + 17; s < s0 + CHUNK; s += 40) { let d = 66; for (const y of this.yardAt.at(s)) if (s > y.s0 - 70 && s < y.s1 + 70) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + 60); const l = this.put(c, 'street_light_led', s, d * side, this.dir(s, 0, -side), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1.1, r() < 0.4 ? 0xffa347 : 0xdfeaff, r()); }
    }
  }

  private villageAt(k: number, len: number, s0: number): { s: number; side: number; d: number; n: number; key: number } { const h = (q: number) => hash2(k * 31 + q, Math.round(len)); void s0; const close = h(3) < 0.45; return { s: (k + 0.18 + 0.64 * h(1)) * len, side: h(2) < 0.5 ? -1 : 1, d: close ? 75 + 70 * h(4) : 160 + 300 * h(4), n: Math.round(12 + 26 * h(5) * h(6) + 8 * h(6)), key: Math.floor(h(7) * 1e9) }; }
  private village(c: Chunk, s0: number, id: BiomeId) {
    const len = BIOMES[id].villageEveryKm * 1000 * 0.4, list: { s: number; side: number; d: number; n: number; key: number }[] = []; for (let k = Math.floor(s0 / len) - 1; k <= (s0 + CHUNK) / len; k++) { const v = this.villageAt(k, len, s0); if (v.s >= s0 && v.s < s0 + CHUNK) list.push(v); }
    for (const f of this.cross) { const s = f.s0; if (f.type === 'levelcrossing' && s >= s0 && s < s0 + CHUNK) list.push({ s: s + 24, side: hash2(Math.round(s), 4) < 0.5 ? -1 : 1, d: 95, n: 16, key: Math.round(s) }); }
    for (const v of list) {
      if (this.density(v.s, v.d * v.side) > 0.3) continue; const r = mulberry(v.key), turn = f2(r) * 0.5 + (r() < 0.5 ? 0 : Math.PI / 2), ca = Math.cos(turn), sa = Math.sin(turn); const at = (u: number, w: number): [number, number] => [v.s + u * ca - w * sa, v.d * v.side + (u * sa + w * ca)]; const L = 26 + v.n * 3.4; const lanes: [number, number, number, number][] = [[-L / 2, 0, 1, 0], [-L * 0.1, 0, 0, 1]]; if (v.n > 24) lanes.push([L * 0.32, 0, 0, -1]); if (v.n > 34) lanes.push([-L * 0.4, 0, 0, -1]);
      const yawOf = (s: number, a: number, b: number) => this.dir(s, a * ca - b * sa, a * sa + b * ca);
      lanes.forEach(([u0, w0, du, dw], q) => { const n = q ? L * 0.55 : L; for (let a = 6; a < n; a += 12) { const [s, d] = at(u0 + du * a, w0 + dw * a); this.put(c, 'lane12', s, d, yawOf(s, du, dw), { pad: 0.1, pitch: true, dy: 0.0, far: 420, still: true }); }
        const count = q ? v.n * 0.3 : v.n * 0.62; let done = 0; for (let a = q ? 15 : 5; a < n && done < count; a += 6.4) { const e = done % 2 ? 1 : -1; const part = this.house(id, r), f = FOOT[part], o = f[2] + 2.1 + r() * 1.6, [s, d] = at(u0 + du * a - dw * e * o, w0 + dw * a + du * e * o); const it = this.put(c, part, s, d, yawOf(s, dw * e, -du * e) + (r() - 0.5) * 0.14, { tint: this.paint(r), far: 1300, scale: 0.93 + 0.14 * r() }); if (it) { this.lamp(c, it, 1, 4.4, 2.5, 0.5, r() < 0.7 ? 0xffbd70 : 0xe8f1ff, r()); if (r() < 0.32) { const p = pickOf(['haystack', 'cattle_shed', 'motorbike', 'bicycle', 'bullock_cart'], r()), [s2, d2] = at(u0 + du * (a + 3) - dw * e * (o + 11), w0 + dw * (a + 3) + du * e * (o + 11)); this.put(c, p, s2, d2, r() * 6.28, {}); } } done++; }
        let prev: Item | null = null; for (let a = 4, k = 0; a <= n; a += 32, k++) { const [s, d] = at(u0 + du * a - dw * 2.5, w0 + dw * a + du * 2.5), yaw = yawOf(s, du, dw), p: Item | null = this.put(c, 'power_pole', s, d, yaw, { ghost: true, far: 650, dy: 0 }); if (p && k % 2 === 0) this.lamp(c, p, 0, 0, 6.4, 0.8, r() < 0.5 ? 0xffc88a : 0xe6efff, r()); if (p && prev) c.wires.push({ ax: prev.x, az: prev.z, bx: p.x, bz: p.z, s, pole: 'lt', yaw }); prev = p; } });
      const extra = (p: string, u: number, w: number, y = r() * 6.28, o: Partial<Item> = {}) => { const [s, d] = at(u, w); return this.put(c, p, s, d, y, o); }; const sh = extra('shrine_small', -L / 2 - 7, 3, yawOf(v.s, 1, 0), { lit: 1, far: 900 }); this.lamp(c, sh, 0, 3, 2.6, 0.7, 0xff9a40, r()); extra('well', L * 0.18, -26); if (r() < 0.6) extra('water_tower', L * 0.45, 24, r() * 6, { far: 2000 }); if (r() < 0.4) { const [s, d] = at(L * 0.6, -30); this.mast(c, s, d, r); } extra('transformer', -L * 0.3, -9);
      const life = ['person_saree_a', 'person_stand_a', 'person_walk_a', 'person_sit_a', 'person_stand_c', 'person_saree_b', 'cow', 'goat', 'goat', 'dog_sleeping', 'buffalo', 'motorbike', 'person_walk_b', 'person_sit_b', 'auto_rickshaw', 'tractor_trolley']; for (let k = 0; k < 9 + v.n * 0.4; k++) { const u = (r() - 0.5) * L, w = (r() < 0.5 ? -1 : 1) * (2 + r() * 1.6); const [s, d] = at(u, w); this.put(c, pickOf(life, r()), s, d, r() * 6.28, { ghost: true, far: 200 }); }
    }
  }
  /** Lone farmhouses, pump houses, cattle with egrets, people on field paths. */
  private country(c: Chunk, s0: number, id: BiomeId, r: R) {
    const b = BIOMES[id], people = clamp(6 / b.villageEveryKm, 0.4, 2); for (let k = 0; k < 4; k++) if (r() < 0.45 * people) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (45 + 330 * r() * r()), part = this.house(id, r), it = this.density(s, d) > 0.2 ? null : this.put(c, part, s, d, this.dir(s, r() - 0.5, d < 0 ? 1 : -1), { tint: this.paint(r), far: 1300 }); if (it) { this.lamp(c, it, 1, 4.4, 2.5, 0.6, r() < 0.7 ? 0xffbd70 : 0xe8f1ff, r() * 0.8); this.put(c, 'haystack', s + 14, d + 5, r() * 6.28, {}); } }
    if (r() < 0.55 * b.field.share * 1.3) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (28 + 170 * r()), it = this.put(c, 'pump_house', s, d, r() * 6.28, { tint: this.paint(r) }); this.lamp(c, it, 1, 2.5, 2.4, 0.45, 0xffd9a0, r()); }
    if (r() < 0.6) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (22 + 90 * r() * r()), kind = id.startsWith('tn_delta') || r() < 0.3 ? 'buffalo' : 'cow_graze', n = 2 + Math.floor(r() * 5), h = r() * 6.28; for (let k = 0; k < n; k++) this.put(c, r() < 0.7 ? kind : 'cow', s + f2(r) * 9, d + f2(r) * 7, h + f2(r) * 0.9, { far: 330 }); for (let k = 0; k < n * 1.4 * (0.3 + b.water * 2); k++) this.put(c, 'egret_stand', s + f2(r) * 11, d + f2(r) * 9, r() * 6.28, { far: 210, ghost: true }); if (r() < 0.6) this.put(c, r() < 0.5 ? 'person_stand_b' : 'person_saree_b', s + 8, d + 6, r() * 6.28, { far: 210 }); }
    if (r() < 0.3) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (20 + 50 * r()); for (let k = 0; k < 5; k++) this.put(c, 'goat', s + f2(r) * 6, d + f2(r) * 4, r() * 6.28, { far: 190 }); this.put(c, 'person_walk_b', s + 5, d, r() * 6.28, { far: 210 }); }
    if (r() < 0.22) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (26 + 60 * r()); this.put(c, r() < 0.5 ? 'tractor_trolley' : 'bullock_cart', s, d, this.dir(s, r() < 0.5 ? 1 : -1, f2(r) * 0.4), { far: 420 }); } if (r() < 0.05) this.put(c, 'brick_kiln', s0 + r() * CHUNK, (r() < 0.5 ? -1 : 1) * (170 + 250 * r()), r() * 6.28, { far: 2200, lit: 1 });
  }
  /** Pylons that march beside the line and then step over it, one route every 11 km of open country. */
  private pylonD(s: number): number | null { const C = 11000, k = Math.floor(s / C), h = hash2(k, 77), a = (h * 0.4 + 0.05) * C + k * C, u = (s - a) / 5200; if (u < 0 || u > 1) return null; const side = hash2(k, 78) < 0.5 ? -1 : 1; return side * (560 - 900 * smooth(0.25, 0.8, u) - 60 * Math.sin(u * 9)); }
  private lines(c: Chunk, s0: number) {
    const P = 250; for (let k = Math.ceil(s0 / P); k * P < s0 + CHUNK; k++) { const s = k * P, d = this.pylonD(s), e = this.pylonD(s + P); if (d === null) continue; const w = this.ctx.track.at(s, d, 0, this.w), ax = w.x, az = w.z; if (e === null) { this.pylon(c, s, d, this.dir(s, 1, 0)); continue; } const q = this.ctx.track.at(s + P, e, 0, this.w), yaw = face(q.x - ax, q.z - az); this.pylon(c, s, d, yaw); c.wires.push({ ax, az, bx: q.x, bz: q.z, s, pole: 'ht', yaw }); }
  }
  private pylon(c: Chunk, s: number, d: number, yaw: number) { if (Math.abs(d - 2.6) > 18) this.put(c, 'pylon_ht', s, d, yaw, { ghost: true, loose: true, far: 2600, dy: 0 }); }

  /** Roads that meet the line: village roads at gates run on into the country; highways fly over. */
  private crossings(c: Chunk, s0: number, r: R) {
    for (const f of this.cross) { const s = (f.s0 + f.s1) / 2; if (s < s0 || s >= s0 + CHUNK) continue;
      if (f.type === 'levelcrossing') { for (const side of [-1, 1]) { let ds = 0; for (let d = 65; d < 440; d += 12) { const n = 26 * noise2(d / 190, s + side) * smooth(62, 170, d); const a = this.dir(s + ds, (n - ds), 12 * side); this.put(c, 'road12', s + n, d * side + (side > 0 ? 5.3 : 0), a, { loose: true, pad: 0.3, pitch: true, dy: 0.05, far: 700, still: true }); ds = n; } for (let k = 0; k < 3; k++) { const l = this.put(c, 'street_light', s + 5.5, side * (24 + k * 34), this.dir(s, -1, 0), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1, 0xffa347, r()); } } continue; }
      if (String(f.params?.crossing) !== 'overbridge' || this.yardAt.at(s).some((y) => s > y.s0 - 40 && s < y.s1 + 40)) continue; const top = this.ctx.track.frameAt(s).y - 1.3; for (let k = -11; k <= 11; k++) { const d = 2.65 + k * 24 + 0.6, up = Math.max(0, Math.abs(k) - 1.4) * 0.95; this.put(c, 'flyover_seg_24', s, d, this.dir(s, 0, 1), { loose: true, pad: 0.5, far: 2200, y: top - up, lit: 1 }); if (Math.abs(k) < 10 && k % 2) for (const e of [-1, 1]) { const l = this.put(c, 'street_light', s + e * 7.9, d, this.dir(s, -e, 0), { ghost: true, loose: true, far: 700, y: top - up + 9.0 }); if (l) c.lamps.push({ x: l.x, z: l.z, s, h: 8.8, kind: 0, size: 1.1, color: 0xffa347, seed: r(), y: top - up + 9.0 }); } }
    }
  }
  /** Real landmarks at their real side and distance. Reads two chunks early so that big ones are in place in time. */
  private landmarks(c: Chunk, s0: number) {
    for (const f of this.marks) { const s = (f.s0 + f.s1) / 2; if (s < s0 || s >= s0 + CHUNK) continue; const node = String(f.params!.node), side = f.side || 1, d = Math.abs(f.d ?? 300) * side + (side > 0 ? 0 : 0), F = FOOT[node], n = Number(f.params!.count ?? 1), lit = f.params!.floodlit ? 1 : 0, reach = Math.max(4200, F[4] * 60), yaw = this.dir(s, 0, -side);
      if (Math.abs(d) > 9000) { for (let k = 0; k < 42; k++) { const w = this.ctx.track.at(s + (hash2(k, 1) - 0.5) * 3000 + k * 60, d * (0.92 + 0.1 * hash2(k, 2)), 0, this.w); c.lamps.push({ x: w.x, z: w.z, s, h: 0, kind: 0, size: 3, color: 0xffb765, seed: hash2(k, 3), y: this.ctx.track.frameAt(s).y + 230 + 10 * k * (0.5 + hash2(k, 4)) }); } continue; }
      const put = (ds: number, dd: number, y: number, o: Partial<Item> = {}) => this.put(c, node, s + ds, d + dd, y, { loose: true, pad: 3, far: reach, lit, onHill: !!f.params!.onHill, dy: -0.35, ...o });
      if (node === 'wind_turbine') { for (let k = 0; k < n; k++) { const it = put((hash2(k, 9) - 0.5) * 5600, (Math.floor(k / 8) - 1.6) * 900 * -side - side * 2600 + hash2(k, 8) * 300, yaw + 0.3, { far: 5200, rotor: hash2(k, 5) * 6 }); this.lamp(c, it, 2, 0, 81, 2, 0xff2a14, 0.3); } continue; }
      if (node === 'meenakshi_gopuram') { for (const [a, b, y] of [[0, -120, 0], [0, 120, 0], [-110, 0, Math.PI / 2], [110, 0, Math.PI / 2]]) this.lamp(c, put(a, b, yaw + y), 0, 0, 53, 1.6, 0xffd9a0, 0); continue; }
      const it = put(0, 0, yaw); if (lit && it) this.lamp(c, it, 0, 0, F[4] + 1, 1.8, 0xffcf8a, 0); if (/plant|mill/.test(node) && it) { for (let k = 0; k < 16; k++) { const w = this.ctx.track.at(s + (hash2(k, 21) - 0.5) * 210, d + (hash2(k, 22) - 0.5) * 90, 0, this.w); c.lamps.push({ x: w.x, z: w.z, s, h: 5 + 34 * hash2(k, 23) ** 2, kind: 0, size: 1.6, color: hash2(k, 24) < 0.6 ? 0xffa850 : 0xe8f2ff, seed: 0 }); } this.lamp(c, it, 2, 0, F[4] + 1, 2.4, 0xff2a14, 0.2); }
    }
  }
  /** Towns within reach, for lights on the horizon. */
  lights(s: number, reach: number) { return this.towns.filter((t) => Math.abs(t.mid - s) < reach + t.half); }
}
const f2 = (r: R) => r() * 2 - 1;
