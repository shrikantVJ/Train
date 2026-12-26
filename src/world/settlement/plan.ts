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

const REGION: Record<string, string[]> = {
  tn_flat: ['tn_tile_a', 'tn_tile_b', 'tn_tile_c', 'tn_tile_a', 'rcc_a', 'rcc_b', 'rcc_e', 'rcc_f', 'rcc_c', 'house_tn_flat_a', 'house_tn_flat_b', 'house_tn_flat_c'], thatch: ['house_thatch_a', 'house_thatch_b', 'tn_tile_b'], ap_flat: ['house_ap_flat_a', 'house_ap_flat_b', 'rcc_a', 'rcc_b', 'rcc_e', 'rcc_d', 'stone_b', 'stone_a', 'rcc_raw', 'tin_b'],
  stone: ['stone_a', 'stone_b', 'stone_c', 'house_stone_a', 'stone_a', 'house_ap_flat_b', 'tin_c'], mh_tile: ['house_mh_tile_a', 'house_mh_tile_b', 'tin_a', 'tin_b', 'tin_c', 'tin_d', 'rcc_b', 'rcc_e', 'rcc_raw', 'tin_a'], brick: ['house_brick_a', 'rcc_raw', 'rcc_d', 'house_ap_flat_a', 'rcc_b'],
  town: ['row_a', 'row_b', 'row_c', 'row_d', 'row_f', 'row_g', 'row_j', 'row_b', 'rcc_c', 'rcc_d', 'town_house_a', 'town_house_b', 'town_house_c', 'town_house_d'], apartment: ['row_h', 'row_i', 'row_h', 'apt_mumbai_a'],
};
/** What lies about behind an Indian house. Weights by hand. */
const YARD = ['washing', 'tree_a', 'tree_b', 'tree_c', 'shrub', 'outhouse', 'lean_to', 'wood_pile', 'drums', 'banana', 'rubbish', 'washing', 'brick_pile', 'shrub', 'hand_pump', 'cot', 'creeper', 'tulsi', 'motorbike', 'bicycle'], FARMYARD = ['tree_a', 'tree_b', 'tree_c', 'haystack', 'cattle_shed', 'lean_to', 'wood_pile', 'buffalo', 'cow', 'goat', 'goat', 'banana', 'shrub', 'cot', 'hand_pump', 'washing', 'bullock_cart', 'rubbish', 'shrub'];
/** Script on the walls follows the country outside: Tamil, Devanagari, or English only where neither picture fits. */
const script = (id: BiomeId): 'ta' | 'mr' | 'en' => id.startsWith('tn_') || id === 'palar_lakes' ? 'ta' : id === 'deccan_plateau' || id === 'bhima_sugarcane' || id === 'ghats' || id === 'konkan' || id === 'mumbai_urban' ? 'mr' : 'en';
const ADS = { ta: [0, 1, 4, 5, 0, 1], mr: [2, 3, 4, 2, 3, 5], en: [4, 5, 4, 5, 5, 4] }, TEA = { ta: ['tea_a', 'tea_c'], mr: ['tea_b', 'tea_c'], en: ['tea_c'] }, SHOPS = { ta: ['row_a', 'row_d', 'row_e', 'row_i', 'rcc_f'], mr: ['row_a', 'row_d', 'row_g', 'rcc_f'], en: ['row_a', 'row_d', 'rcc_f'] }, WRONG = { ta: ['row_g'], mr: ['row_e', 'row_i'], en: ['row_g', 'row_e', 'row_i'] };
/** Where the lamp by the door hangs, in front of the part's origin. */
const lampX = (part: string) => part.startsWith('rcc') ? 3.8 : part.startsWith('tn_') ? 3.2 : part.startsWith('tin') ? 2.95 : part.startsWith('stone') ? 3.2 : part.startsWith('row') ? 5.5 : Math.min(4.4, FOOT[part][2] - 0.6);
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
  street(s: number, side: number): number { let d = 46.5 + 5 * noise2(s / 700 + side * 31, side * 7); for (const y of this.yardAt.at(s)) { if (s < y.s0 - 300 || s > y.s1 + 300) continue; const edge = (side < 0 ? -y.lo : y.hi) + (y.halt ? 74 : 40), k = smooth(y.s0 - 280, y.s0 - 40, s) * smooth(y.s1 + 280, y.s1 + 40, s); d = Math.max(d, d + (edge - d) * k); } return side > 0 ? d + 5.3 : d; }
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
    if (!o.ghost) c.undo.push(occupy(w.x, w.z, yaw, f[0] * sc - p, f[1] * sc - p, f[2] * sc + p, f[3] * sc + p, f[4] * sc));
    const it: Item = { part, x: w.x, z: w.z, s, yaw, scale: sc, far: 130 + f[4] * 150, tint: 0xffffff, lit: 0, dy: -0.06, ...o }; c.items.push(it); return it;
  }
  private dir(s: number, a: number, b: number): number { const f = this.ctx.track.frameAt(s); return face(f.tx * a + f.rx * b, f.tz * a + f.rz * b); }
  private lamp(c: Chunk, it: Item | null, kind: 0 | 1 | 2, fx: number, h: number, size: number, color: number, r: number) { if (it) c.lamps.push({ x: it.x + Math.cos(it.yaw) * fx, z: it.z - Math.sin(it.yaw) * fx, s: it.s, h, kind, size, color, seed: r }); }
  private paint(r: R): number { const v = 0.8 + 0.25 * r(), a = (r() - 0.5) * 0.14, b = (r() - 0.5) * 0.1; const q = (x: number) => clamp(Math.round(x * 235), 60, 255); return (q(v + a) << 16) | (q(v) << 8) | q(v - a + b); }

  /** House keeps the bedtime of its door lamp: the seed travels in the colour's alpha, below one half. */
  private home(c: Chunk, part: string, s: number, d: number, yaw: number, r: R, o: Partial<Item> & { pad?: number } = {}): Item | null { const seed = 0.02 + 0.98 * r(), it = this.put(c, part, s, d, yaw, { tint: this.paint(r), far: 1300, ...o, lit: o.lit || seed * 0.44 }); if (it) this.lamp(c, it, o.lit ? 0 : 1, lampX(part), 2.55, 0.5, r() < 0.62 ? 0xffbd70 : 0xe8f1ff, seed); return it; }
  /** Runs of boundary wall at distance d(s): plaster, brick, stone, adverts, hedges and the gaps people walk through. */
  private boundary(c: Chunk, a: number, b: number, side: number, d: (s: number) => number, key: number, ads: number, share: number, rural = false) {
    const plain = rural ? ['hedge_6', 'cw_e', 'hedge_6', 'cw_d', 'wire_6', 'cw_c', 'cw_a'] : ['cw_a', 'cw_b', 'cw_c', 'cw_a', 'cw_d', 'cw_c', 'cw_b']; for (let k = Math.ceil(a / 6); k * 6 < b; k++) { const s = k * 6 + 3, run = Math.floor((k + 40 * noise2(k / 9, key)) / 8), h = (q: number) => hash2(run * 7 + q, key); if (h(1) > share || hash2(k, key + 5) < 0.05) continue; const D = d(s), ad = h(2) < ads && hash2(k, key + 9) < 0.8, part = ad ? `ad_${ADS[script(this.region(s))][Math.floor(hash2(run, key + 3) * 6)]}` : k % 9 === 4 && !rural ? 'yard_gate' : pickOf(plain, h(3)); this.put(c, part, s, D * side, this.dir(s, d(s + 3) - d(s - 3) ? (d(s - 3) - d(s + 3)) / 6 : 0, -side), { pad: -0.05, far: 620, dy: 0, still: true, loose: true, tint: this.paint(() => h(4)) }); }
  }
  /** Clutter of one yard: centre, half size along the line and across it. */
  private yard(c: Chunk, s: number, d: number, hs: number, hd: number, r: R, n: number, rural: boolean) { for (let k = 0; k < n; k++) { const p = pickOf(rural ? FARMYARD : YARD, r()), wash = p === 'washing' || p === 'outhouse' || p === 'lean_to'; this.put(c, p, s + f2(r) * hs, d + f2(r) * hd, wash ? this.dir(s, r() < 0.4 ? 1 : 0.1 * f2(r), d > 0 ? -1 : 1) : r() * 6.28, { far: p === 'haystack' || p === 'cattle_shed' || p.startsWith('tree') ? 700 : 260, pad: p.startsWith('tree') ? -1.5 : 0.05, tint: p.startsWith('tree') || p === 'shrub' ? this.leaf(r) : 0xffffff }); } }
  private edge(s: number, side: number): number { let d = side < 0 ? 22.3 : 27; /* outside cameras travel at 20 m on the left */ for (const y of this.yardAt.at(s)) if (s > y.s0 - 70 && s < y.s1 + 70) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + (y.halt ? 54 : 14)); return d + 1.5 * noise2(s / 90, side * 13); }

  private leaf(r: R): number { const v = 0.72 + 0.28 * r(), w = r() * 0.16; return (Math.round((v - 0.06 + w) * 255) << 16) | (Math.round(v * 250) << 8) | Math.round((v - 0.1 - w * 0.5) * 255); }
  private town(c: Chunk, s0: number, r: R) {
    if (this.density(s0, 0) < 0.02 && this.density(s0 + CHUNK, 0) < 0.02 && this.density(s0 + 250, 300) < 0.02 && this.density(s0 + 250, -300) < 0.02 && this.density(s0 + 250, -900) < 0.02 && this.density(s0 + 250, 900) < 0.02) return; const reg = this.region(s0 + 250), sc = script(reg);
    for (const side of [-1, 1]) {
      // Main street with lamps, wires and hoardings.
      for (let s = s0 + 6; s < s0 + CHUNK; s += 12) { const d = this.street(s, side), n = this.density(s, d * side); if (n < 0.22) continue; const d2 = this.street(s + 6, side) - this.street(s - 6, side); this.put(c, 'road12', s, d * side, this.dir(s, 12, d2 * side), { pad: 0.2, pitch: true, dy: 0.05, far: 800, still: true }); }
      let prev: Item | null = null; for (let s = s0 + 14, k = 0; s < s0 + CHUNK; s += 34, k++) { const d = this.street(s, side), n = this.density(s, d * side); if (n < 0.22) { prev = null; continue; } const led = n > 1 && k % 3 > 0, l = this.put(c, led ? 'street_light_led' : 'street_light', s, (d + 4.9) * side, this.dir(s, 0, -side), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1, led ? 0xdfeaff : 0xffa347, r()); const yaw = this.dir(s, 1, 0), p: Item | null = this.put(c, k % 7 === 3 ? 'transformer' : 'power_pole', s + 9, (d - 4.8) * side, yaw, { ghost: true, far: 650, dy: 0 }); if (p && prev) c.wires.push({ ax: prev.x, az: prev.z, bx: p.x, bz: p.z, s, pole: 'lt', yaw }); prev = p; }
      // What the passenger sees first: the railway boundary, rubbish thrown over it, and the yards behind the houses.
      const wallD = (s: number) => this.edge(s, side), n1 = this.density(s0 + 250, 30 * side); for (let a = s0; a < s0 + CHUNK; a += 50) if (this.density(a + 25, 30 * side) > 0.2) this.boundary(c, a, a + 50, side, wallD, side * 3 + 11, 0.22 + 0.16 * n1, 0.92);
      for (let s = s0 + r() * 12; s < s0 + CHUNK; s += 9 + 22 * r()) { if (this.density(s, 25 * side) < 0.25) continue; const u = r(), D = wallD(s); this.put(c, u < 0.55 ? 'rubbish' : u < 0.85 ? 'shrub' : 'creeper', s, (D - 1.2 - 2.4 * r()) * side, r() * 6.28, { loose: true, ghost: true, far: 260, scale: 0.7 + 0.7 * r() }); if (r() < 0.12) this.put(c, pickOf(['person_walk_a', 'person_walk_b', 'goat', 'cow', 'dog_sleeping', 'person_sit_b'], r()), s + 3, (D - 2) * side, r() * 6.28, { ghost: true, loose: true, far: 200 }); }
      // side lanes between the blocks, from the wall to the last row
      for (let k = Math.ceil((s0 - 3.5) / 84); k * 84 + 3.5 < s0 + CHUNK; k++) { const s = k * 84 + 3.5, D = this.street(s, side); for (let d = wallD(s) + 6; d < D + 11.8 + (this.rows / 2) * 34; d += 12) { if (Math.abs(d - D) < 9.5 || this.density(s, d * side) < 0.22) continue; this.put(c, 'lane12', s, d * side, this.dir(s, 0, side), { ghost: true, pitch: true, far: 420, dy: -0.08, tint: 0xf2ece2 }); if (r() < 0.35) this.put(c, pickOf(['person_walk_a', 'person_saree_a', 'goat', 'motorbike', 'cow', 'person_stand_c', 'scooter'], r()), s + 1.2 * f2(r), (d + 3) * side, r() * 6.28, { ghost: true, far: 210 }); } }
      const max = this.rows; for (let row = 0; row < max; row++) {
        const back = row === 0, lane = Math.floor((row + 1) / 2), off = row === 0 ? -11.2 : row === 1 ? 11.8 : 11.8 + (lane - 1) * 34 + (row % 2 ? 17.6 : 0), far = row < 2 ? 1500 : 1100;
        for (let s = s0 + 3 + r() * 4; s < s0 + CHUNK;) {
          const D = this.street(s, side) + off, n = this.density(s, D * side), block = ((s % 84) + 84) % 84; let step = 10; if (block < 7) { s += 7 - block + 0.5; continue; } if (r() > clamp(n * 1.3 + (row < 2 ? 0.5 : 0.08), 0, 0.97)) { if (n > 0.1 && row < 3) this.yard(c, s + 5, (D - 1) * side, 4, 4, r, 4, n < 0.5); s += step * (0.6 + r()); continue; }
          const big = n > 1.25 && r() < 0.08 + 0.05 * n, shop = row === 1 && r() < 0.3 + 0.12 * n, townish = r() < 0.12 + n * 0.75; let part = big && row > 0 ? (r() < 0.2 && n > 1.9 ? 'office_glass' : pickOf(REGION.apartment, r())) : shop ? (r() < 0.4 ? 'shop_row_a' : r() < 0.5 ? 'shop_row_b' : pickOf(SHOPS[sc], r())) : townish ? (n > 0.9 && r() < 0.1 ? pickOf(REGION.apartment.slice(0, 3), r()) : pickOf(REGION.town, r())) : this.house(reg, r); if (part.startsWith('house_thatch') && n > 0.7) part = 'house_ap_flat_b'; if (WRONG[sc].includes(part)) part = 'row_c';
          const f = FOOT[part], w = f[3] - f[1], tight = part.startsWith('row') && n > 0.55; s += w / 2 + (tight ? 0.05 : 0.5); const push = row < 2 ? Math.max(0, f[2] + 4.3 - Math.abs(off)) * Math.sign(off) : 0, it = this.home(c, part, s, (D + push + f2(r) * (tight ? 0.3 : 0.8)) * side, this.dir(s, 0, back || (row > 1 && row % 2 === 0) ? side : -side), r, { far: f[4] > 20 ? 2400 : far, lit: shop && r() < 0.45 ? 1 : 0, pad: 0.02 });
          if (it && back) { const q = D - 5.4 - wallD(s); if (q > 1.6) this.yard(c, s, (D - 5.6 - q / 2) * side, w / 2, Math.max(0.2, q / 2 - 1), r, 3 + Math.floor(r() * 4), n < 0.45); } else if (it && r() < 0.6) this.yard(c, s, (D + (row % 2 ? 8.2 : -8.2)) * side, w / 2, 0.9, r, 2, n < 0.4); s += w / 2 + (tight ? (r() < 0.15 ? 2.5 : 0.05) : 0.4 + r() * 2.4);
        }
      }
      // Things a town has: overhead tank, masts, hoardings, people and parked wheels on the street.
      const n0 = this.density(s0 + 250, this.street(s0 + 250, side) * side); if (n0 > 0.25) {
        if (r() < 0.3) this.put(c, r() < 0.5 ? 'overhead_tank' : 'water_tower', s0 + r() * CHUNK, (this.street(s0 + 250, side) + 32 + r() * 60) * side, r() * 6.28, { far: 2000 }); if (r() < 0.42) this.mast(c, s0 + r() * CHUNK, (this.street(s0 + 250, side) + 32 + r() * 80) * side, r); if (r() < 0.4) this.worship(c, s0 + r() * CHUNK, (this.street(s0 + 250, side) + 30) * side, -side, reg, r); if (r() < 0.6) { const s = s0 + r() * CHUNK, b = this.put(c, r() < 0.5 ? 'billboard' : 'hoarding', s, (this.street(s, side) - 6.5) * side, this.dir(s, 0.45, -side), { far: 900, lit: 1 }); this.lamp(c, b, 1, 1.5, 7, 0.8, 0xeaf2ff, 0); }
        const folk = ['person_stand_a', 'person_stand_b', 'person_walk_a', 'person_walk_b', 'person_saree_a', 'person_saree_b', 'motorbike', 'scooter', 'auto_rickshaw', 'bicycle', 'motorbike', 'cow', 'dog_sleeping']; for (let k = 0; k < 6 + 9 * n0; k++) { const s = s0 + r() * CHUNK, d = this.street(s, side) + (r() < 0.5 ? -1 : 1) * (3.9 + r() * 1.3), p = pickOf(folk, r()); this.put(c, p, s, d * side, r() < 0.7 ? this.dir(s, r() < 0.5 ? 1 : -1, (r() - 0.5) * 0.6) : r() * 6.28, { ghost: true, far: p.startsWith('auto') ? 300 : 190 }); }
        for (let k = 0; k < 1 + 2 * n0; k++) { const s = s0 + r() * CHUNK, it = this.put(c, pickOf(TEA[sc], r()), s, (this.street(s, side) - 5.6) * side, this.dir(s, 0, side), { far: 420, lit: 1, pad: 0 }); this.lamp(c, it, 0, 1.1, 2.1, 0.5, 0xe8f3ff, 0); }
      }
    }
  }
  /** A small temple, mosque, church or shrine, by what is usual in the region. Generic buildings, not real ones. */
  private worship(c: Chunk, s: number, d: number, toward: number, id: BiomeId, r: R) { const rt = this.ctx.route, lat = rt.points[Math.max(0, Math.min(rt.points.length / 3 - 1, Math.round(s / rt.step))) * 3] ?? 20, south = lat < 16.8 && id !== 'konkan', tn = id.startsWith('tn_') || id === 'palar_lakes', u = r(), part = u < 0.2 ? 'mosque_small' : u < 0.27 && tn ? 'church_village' : u < 0.6 ? (south ? 'gopuram_small' : 'temple_mh') : 'shrine_small', it = this.put(c, part, s, d, this.dir(s, 0, toward), { far: part === 'shrine_small' ? 900 : 3000, lit: 1, dy: -0.2 }); this.lamp(c, it, 0, 3, part === 'shrine_small' ? 2.6 : 6, 0.9, part === 'mosque_small' ? 0xbfffd8 : 0xffa54a, r()); }
  private mast(c: Chunk, s: number, d: number, r: R) { const it = this.put(c, 'cell_tower', s, d, r() * 6.28, { far: 2600, lit: 1 }); this.lamp(c, it, 2, 0, 42.6, 1.4, 0xff2a14, r()); }

  /** Mumbai: boundary walls, huts against the line, chawls, then apartment slabs and towers behind. */
  private mumbai(c: Chunk, s0: number, r: R) {
    const wall = ['wall_railway_6', 'wall_railway_6_b', 'wall_railway_6_c', 'wall_railway_6_d', 'wall_railway_6_e'];
    for (const side of [-1, 1]) {
      for (let s = s0 + 3; s < s0 + CHUNK; s += 6) { if (noise2(s / 160, side * 5) < -0.55) continue; let d = side < 0 ? 12.2 : 17.8; for (const y of this.yardAt.at(s)) if (s > y.s0 - 60 && s < y.s1 + 60) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + 6); const w = this.ctx.track.at(s, d * side, 0, this.w); if (this.holeAt.at(s).some((h) => s > h.s0 && s < h.s1) || !this.free(s, (d + 9) * side, 0.5, w.x, w.z)) continue; this.put(c, pickOf(wall, hash2(Math.floor(s / 6), side)), s, d * side, this.dir(s, 0, -side), { loose: true, pad: 0.1, far: 420, dy: 0 }); }
      for (let s = s0 + r() * 9; s < s0 + CHUNK; s += 7 + 13 * r()) { const d = (side < 0 ? 10.6 : 16.2) + r(); if (!this.yardAt.at(s).some((y) => s > y.s0 - 40 && s < y.s1 + 40)) this.put(c, r() < 0.75 ? 'rubbish' : 'shrub', s, d * side, r() * 6.28, { loose: true, ghost: true, far: 240, scale: 0.6 + 0.6 * r() }); }
      const zone = (s: number) => hash2(Math.floor(s / 140) * 3 + side, 91);
      for (let s = s0 + 4; s < s0 + CHUNK;) { const z = zone(s), part = z < 0.36 ? 'slum_cluster' : z < 0.56 ? 'chawl_a' : z < 0.86 ? pickOf(['apt_mumbai_a', 'apt_mumbai_b'], r()) : z < 0.93 ? 'factory_shed' : ''; if (!part) { s += 30; continue; } const f = FOOT[part], w = f[3] - f[1]; s += w / 2 + 1; let d = (z < 0.36 ? 26 : z < 0.56 ? 30 : z < 0.86 ? 38 : 44) + r() * 3; for (const y of this.yardAt.at(s)) if (s > y.s0 - 70 && s < y.s1 + 70) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + (y.halt ? 70 : 28)); d += side > 0 ? 5.3 : 0;
        const it = this.put(c, part, s, d * side, this.dir(s, 0, z < 0.8 ? -side : side), { tint: this.paint(r), pad: 0.2, far: f[4] > 12 ? 1900 : 900, lit: 0 }); this.lamp(c, it, part === 'slum_cluster' ? 0 : 1, f[2], 4, 0.6, r() < 0.5 ? 0xffb765 : 0xeaf2ff, r()); if (part === 'slum_cluster') this.put(c, 'slum_cluster', s, (d + 17) * side, this.dir(s, 0, side), { tint: this.paint(r), far: 600 }); s += w / 2 + (z < 0.36 ? 0.4 : 5 + r() * 9); }
      for (let k = 0; k < 2; k++) for (let s = s0 + 10 + r() * 20; s < s0 + CHUNK; s += 36 + r() * 24) { const d = (k ? 165 : 98) + r() * 34, u = r(); if (u < 0.14) continue; const part = k ? (u < 0.42 ? 'tower_modern' : u < 0.8 ? 'apt_mumbai_c' : 'office_glass') : (u < 0.55 ? 'apt_mumbai_b' : u < 0.8 ? 'apt_mumbai_c' : 'apt_mumbai_a'), it = this.put(c, part, s, d * side, this.dir(s, 0, r() < 0.7 ? -side : side), { tint: this.paint(r), far: k ? 3000 : 2300, scale: 0.94 + r() * 0.12 }); if (part === 'tower_modern' || part === 'apt_mumbai_c') this.lamp(c, it, 2, 0, FOOT[part][4] * (it?.scale ?? 1), 1.3, 0xff2a14, r()); }
      for (let s = s0 + 17; s < s0 + CHUNK; s += 40) { let d = 66; for (const y of this.yardAt.at(s)) if (s > y.s0 - 70 && s < y.s1 + 70) d = Math.max(d, (side < 0 ? -y.lo : y.hi) + 60); const l = this.put(c, 'street_light_led', s, d * side, this.dir(s, 0, -side), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1.1, r() < 0.4 ? 0xffa347 : 0xdfeaff, r()); }
    }
  }

  private villageAt(k: number, len: number): { s: number; side: number; d: number; n: number; key: number } { const h = (q: number) => hash2(k * 31 + q, Math.round(len)); return { s: (k + 0.18 + 0.64 * h(1)) * len, side: h(2) < 0.5 ? -1 : 1, d: h(3) < 0.62 ? 0 : 45 + 260 * h(4) ** 1.5, n: Math.round(22 + 40 * h(5) * h(6) + 16 * h(6)), key: Math.floor(h(7) * 1e9) }; }
  /**
   * A village seen from its back door. Lanes run roughly along the line; the nearest row turns its back to it, with a hedge or wall, a yard,
   * then the house. Plots thin out toward the ends, some stay empty for trees, and further rows stand behind the first.
   */
  private village(c: Chunk, s0: number, id: BiomeId) {
    const len = BIOMES[id].villageEveryKm * 1000 * 0.34, list: { s: number; side: number; d: number; n: number; key: number }[] = []; for (let k = Math.floor(s0 / len) - 1; k <= (s0 + CHUNK) / len; k++) { const v = this.villageAt(k, len); if (v.s >= s0 && v.s < s0 + CHUNK) list.push(v); }
    for (const f of this.cross) { const s = f.s0; if (f.type === 'levelcrossing' && s >= s0 && s < s0 + CHUNK) for (const e of [-1, 1]) if (e > 0 || hash2(Math.round(s), 9) < 0.6) list.push({ s: s + e * (62 + 20 * hash2(Math.round(s), 6)), side: hash2(Math.round(s), 4 + e) < 0.5 ? -1 : 1, d: 0, n: 22, key: Math.round(s) + e }); }
    for (const v of list) {
      const near = this.edge(v.s, v.side) + 2 + v.d; if (this.density(v.s, (near + 30) * v.side) > 0.3) continue; const r = mulberry(v.key), tilt = f2(r) * (v.d > 60 ? 0.35 : 0.1), rows = Math.min(this.rows, v.n < 24 ? 3 : v.n < 36 ? 4 : 5), L = Math.min(330, (v.n / rows) * 15.5 + 26), ca = Math.cos(tilt), sa = Math.sin(tilt), at = (u: number, w: number): [number, number] => [v.s + u * ca - w * sa, (near + u * sa * v.side + w * ca + (v.d > 60 ? L * 0.5 * Math.abs(sa) : 0)) * v.side], yawOf = (u: number, w: number) => this.dir(v.s, u * ca - w * sa, (u * sa * v.side + w * ca) * v.side);
      const bend = (u: number) => 3.2 * Math.sin(u / 38 + v.key), cross = [-0.22, 0.27].map((q) => (q + 0.08 * f2(r)) * L), depth = (row: number) => 10.5 + row * 19.2 + 1.3 * Math.floor(row / 2);
      const hex = parseInt(BIOMES[id].tint.slice(1), 16), lift = (q: number) => Math.min(255, Math.round((((hex >> q) & 255) + 70) * 0.94)), earth = (lift(16) << 16) | (lift(8) << 8) | lift(0);
      // lanes: one between every pair of rows, and paths across
      for (let row = 0; row < rows; row += 2) for (let u = -L / 2; u < L / 2; u += 12) { const w = depth(row) + 9.6 + bend(u), [s, d] = at(u, w); this.put(c, 'lane12', s, d, yawOf(1, (bend(u + 6) - bend(u - 6)) / 12), { pad: 0, pitch: true, tint: earth, far: 420, still: true, dy: -0.07 }); } for (const q of cross) for (let w = 2; w < depth(rows - 1) + 6; w += 12) { const [s, d] = at(q, w); this.put(c, 'lane12', s, d, yawOf(0, 1), { pad: 0, pitch: true, tint: earth, far: 420, still: true, dy: -0.07 }); }
      // the edge toward the railway
      const kind = Math.floor(r() * 3), ads = v.d < 20 && r() < 0.35; for (let u = -L / 2; u < L / 2; u += 6) { const run = Math.floor((u + L) / 24), h = hash2(run, v.key); if (h > 0.72 || cross.some((q) => Math.abs(q - u - 3) < 4)) continue; const [s, d] = at(u + 3, 0.6 + 0.5 * bend(u)), part = ads && h < 0.24 ? `ad_${ADS[script(id)][Math.floor(hash2(run, v.key + 1) * 6)]}` : [['hedge_6', 'hedge_6', 'cw_e'], ['cw_e', 'cw_d', 'hedge_6'], ['cw_c', 'cw_a', 'wire_6']][kind][Math.floor(h * 4.1) % 3]; this.put(c, part, s, d, yawOf(0, -1), { pad: -0.05, still: true, far: 620, dy: 0, tint: this.paint(() => h) }); }
      for (let row = 0; row < rows; row++) { const away = row % 2 === 0, from = -L / 2 * (1 - 0.12 * row * r()), to = L / 2 * (1 - 0.12 * row * r()); for (let u = from; u < to;) {
        const edge = Math.abs(u) / (L / 2), part = this.house(id, r), f = FOOT[part], w = f[3] - f[1]; if (cross.some((q) => u < q + 2.5 && u + w > q - 2.5)) { u += 5; continue; } if (r() < 0.1 + 0.3 * edge * edge) { const [s, d] = at(u + 5, depth(row) - 1); this.yard(c, s, d, 4.5, 4, r, 1 + Math.floor(r() * 2), true); u += 9 + 7 * r(); continue; }
        const [s, d] = at(u + w / 2, depth(row) + bend(u) + (away ? 1 : -1) * (7 - f[2])), it = this.home(c, part, s, d, yawOf(0, away ? 1 : -1) + f2(r) * 0.07, r, { scale: 0.94 + 0.1 * r(), pad: 0.1 }); if (it) { const back = away ? -1 : 1, [a, b] = at(u + w / 2, depth(row) + bend(u) + back * 7.6); this.yard(c, a, b, w / 2 + 0.5, 2, r, row === 0 ? 3 + Math.floor(r() * 3) : 1 + Math.floor(r() * 2), r() < 0.55); if (r() < 0.3) { const [a2, b2] = at(u + w / 2 + 2, depth(row) + bend(u) - back * 6.6); this.put(c, pickOf(['motorbike', 'bicycle', 'cot', 'person_sit_a', 'person_sit_b', 'person_saree_a', 'goat', 'tulsi'], r()), a2, b2, r() * 6.28, { far: 200, ghost: true }); } } u += w + (r() < 0.25 ? 4 + 5 * r() : 0.7 + 2 * r());
      } }
      // poles and lamps along the first lanes
      for (let row = 0; row < rows; row += 2) { let prev: Item | null = null; for (let u = -L / 2 + 4, k = row; u < L / 2; u += 33, k++) { const [s, d] = at(u, depth(row) + 7.4 + bend(u)), yaw = yawOf(1, 0), p: Item | null = this.put(c, k % 8 === 5 ? 'transformer' : 'power_pole', s, d, yaw, { ghost: true, far: 650, dy: 0 }); if (p && k % 2 === 0) this.lamp(c, p, 0, 0, 6.4, 0.8, r() < 0.5 ? 0xffc88a : 0xe6efff, r()); if (p && prev) c.wires.push({ ax: prev.x, az: prev.z, bx: p.x, bz: p.z, s, pole: 'lt', yaw }); prev = p; } }
      const extra = (p: string, u: number, w: number, y = r() * 6.28, o: Partial<Item> & { ghost?: boolean } = {}) => { const [s, d] = at(u, w); return this.put(c, p, s, d, y, o); }; { const [s, d] = at(-L / 2 - 14, depth(0) + 8); this.worship(c, s, d, -v.side, id, r); } extra('hand_pump', cross[0] + 3.4, depth(0) + 13, r() * 6, { ghost: true, far: 260 }); extra('well', L / 2 + 9, 14); if (r() < 0.5) extra('water_tower', L * 0.3, depth(rows - 1) + 18, r() * 6, { far: 2000 }); if (r() < 0.4) { const [s, d] = at(L * 0.5 + 16, depth(1)); this.mast(c, s, d, r); } const tea = extra(pickOf(TEA[script(id)], r()), cross[1] + 5.5, depth(0) + 9.6 + 4.6, yawOf(0, -1), { far: 420, lit: 1 }); this.lamp(c, tea, 0, 1.1, 2.1, 0.5, 0xe8f3ff, 0);
      const life = ['person_saree_a', 'person_stand_a', 'person_walk_a', 'person_sit_a', 'person_stand_c', 'person_saree_b', 'cow', 'goat', 'goat', 'dog_sleeping', 'buffalo', 'motorbike', 'person_walk_b', 'person_sit_b', 'auto_rickshaw', 'tractor_trolley']; for (let k = 0; k < 9 + v.n * 0.3; k++) { const u = f2(r) * L * 0.5, w = r() < 0.35 ? -1.5 - 2 * r() : depth(r() < 0.7 ? 0 : 2) + 9.6 + bend(u) + f2(r) * 1.6; const [s, d] = at(u, w); this.put(c, pickOf(life, r()), s, d, r() * 6.28, { ghost: true, far: 200 }); } for (let k = 0; k < 4; k++) { const [s, d] = at(f2(r) * L * 0.5, -1 - 2 * r()); this.put(c, r() < 0.6 ? 'rubbish' : 'shrub', s, d, r() * 6, { ghost: true, far: 240, scale: 0.6 + 0.6 * r() }); }
    }
  }
  /** One family's farmstead: a house or two round a swept yard, hedge about it, cattle and fodder. */
  private farm(c: Chunk, s: number, d: number, id: BiomeId, r: R) {
    const side = d < 0 ? -1 : 1, turn = f2(r) * 0.8, it = this.home(c, this.house(id, r), s, d, this.dir(s, Math.sin(turn), -side * Math.cos(turn)), r); if (!it) return; if (r() < 0.55) this.home(c, this.house(id, r), s + 13, d + side * (3 + 4 * r()), this.dir(s, -1, -side * 0.2), r); const inward = -side; for (let k = 0; k < 5; k++) this.put(c, pickOf(FARMYARD, r()), s + f2(r) * 12, d + inward * (7 + 6 * r()), r() * 6.28, { far: 500 }); this.put(c, 'haystack', s - 13, d + side * 3 * r(), r() * 6.28, { far: 900 }); this.put(c, 'banana', s - 7, d + side * 7, 0, { far: 300 }); for (let k = 0; k < 3; k++) this.put(c, pickOf(['tree_a', 'tree_b', 'tree_c'], r()), s + (k - 1) * 14 + 3 * f2(r), d + side * (9 + 4 * r()), r() * 6, { far: 900, pad: -1.5, tint: this.leaf(r) });
    for (let k = 0; k < 7; k++) { const a = s - 20 + k * 6; if (k !== 3) this.put(c, r() < 0.8 ? 'hedge_6' : 'cw_e', a, d + inward * 15, this.dir(s, 0, inward), { still: true, pad: -0.05, far: 420 }); } for (const e of [-1, 1]) for (let k = 0; k < 3; k++) if (r() < 0.75) this.put(c, 'hedge_6', s + e * 22, d + inward * (12 - k * 6), this.dir(s, 1, 0), { still: true, pad: -0.05, far: 420 }); const p = this.put(c, 'power_pole', s + 7, d + inward * 6, r() * 6, { ghost: true, far: 650, dy: 0 }); if (r() < 0.6) this.lamp(c, p, 0, 0, 6.4, 0.7, 0xe6efff, r());
  }
  /** Lone farmhouses, pump houses, cattle with egrets, people on field paths. */
  private country(c: Chunk, s0: number, id: BiomeId, r: R) {
    const b = BIOMES[id], people = clamp(6 / b.villageEveryKm, 0.4, 2); for (let k = 0; k < 4; k++) if (r() < 0.42 * people) { const s = s0 + r() * CHUNK, d = (r() < 0.5 ? -1 : 1) * (40 + 300 * r() ** 2.6); if (this.density(s, d) < 0.2) this.farm(c, s, d, id, r); }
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
      if (f.type === 'levelcrossing') { for (const side of [-1, 1]) { let ds = 0; for (let d = 65; d < 440; d += 12) { const n = 26 * noise2(d / 190, s + side) * smooth(62, 170, d); const a = this.dir(s + ds, (n - ds), 12 * side); this.put(c, 'road12', s + n, d * side + (side > 0 ? 5.3 : 0), a, { loose: true, pad: 0.3, pitch: true, dy: 0.05, far: 700, still: true }); ds = n; } const wait = ['person_stand_a', 'motorbike', 'auto_rickshaw', 'person_saree_a', 'bicycle', 'motorbike', 'person_walk_a', 'scooter', 'car_hatch', 'person_stand_d', 'tractor_trolley', 'cow']; let q = side < 0 ? 11.5 : 17; for (let k = 0; k < 7; k++) { const p = pickOf(wait, r()), F = FOOT[p]; q += (F[2] - F[0]) / 2 + 0.3; this.put(c, p, s + side * (1.3 + 1.1 * f2(r)), side * q, p.startsWith('person') ? r() * 6.28 : this.dir(s, 0, -side), { ghost: true, loose: true, far: 330, dy: 0.02 }); if (r() < 0.6) this.put(c, pickOf(['person_stand_b', 'person_saree_b', 'person_stand_c', 'bicycle'], r()), s - side * (1 + r()), side * (q + f2(r)), r() * 6.28, { ghost: true, loose: true, far: 260, dy: 0.02 }); q += (F[2] - F[0]) / 2 + 0.4; }
        const tea = this.put(c, pickOf(TEA[script(this.region(s))], r()), s - 8.5, side * (side < 0 ? 26 : 32), this.dir(s, 1, 0), { loose: true, far: 420, lit: 1 }); this.lamp(c, tea, 0, 1.1, 2.1, 0.5, 0xe8f3ff, 0); for (let k = 0; k < 3; k++) { const l = this.put(c, 'street_light', s + 5.5, side * (24 + k * 34), this.dir(s, -1, 0), { ghost: true, far: 420 }); this.lamp(c, l, 0, 2, 8.8, 1, 0xffa347, r()); } } continue; }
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
