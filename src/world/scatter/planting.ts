/**
 * Where plants stand. Pure and deterministic: the same square of land always grows the same plants, whatever the train did before.
 * Fields follow parcelAt(), so a cotton parcel painted by the terrain is planted with cotton in the same row direction.
 * Placement is artistic: it follows the look of each region, not a survey.
 */
import type { BiomeId, Ctx, TrackFrame } from '../../core/contracts';
import { clamp, hash2, mulberry, noise2, smooth } from '../../core/rng';
import { BIOMES, type Biome } from '../biomes';
import { BUND_HALF, parcelAt, type Parcel } from '../terrain/fields';
import { bodies, type WaterBody } from '../terrain/waterShape';
import { groundAt, pondsNear } from '../terrain';
import { newSample, type Sample } from '../terrain/heightField';
import { bridgesOf, stationSpans, tracksIn, tunnelsOf, type StationSpan } from '../track/layout';
import { choose, pick, treesOf, type Layer } from './kinds';

/** Floats per plant: x, y, z (relative to the cell), scale, yaw, hue, distance where it is gone, packed slope. */
export const STRIDE = 8;
export interface Group { variant: number; data: Float32Array; count: number; /** farthest distance of the group */ reach: number }
export interface Cell { key: string; layer: Layer; x: number; y: number; z: number; radius: number; groups: Group[]; ready: boolean; job: Generator<void> | null }
export const CELL = { ground: 32, tree: 160 } as const;

/** Optional export of the settlement system; when missing it simply does not restrict planting. */
const hooks = import.meta.glob('../settlement/occupied.ts', { eager: true }) as Record<string, Record<string, unknown>>;
const occupied = () => hooks['../settlement/occupied.ts']?.occupiedAt as ((x: number, z: number, margin: number) => boolean) | undefined;

const spare = newSample();
/** Coarse copy of the ground under one cell. The full terrain function is costly, so plants read this instead. */
class GroundGrid {
  private h: Float64Array; private f: Float32Array; private m: Float32Array; private step: number; private w: number; hx = 0; hz = 0; field = 1; wet = 0; rock = 0;
  constructor(private x0: number, private z0: number, size: number, private n: number) { this.w = n + 1; this.step = size / n; this.h = new Float64Array(this.w * this.w); this.f = new Float32Array(this.w * this.w); this.m = new Float32Array(this.w * this.w * 2); }
  *build(hint: number, ctx: Ctx): Generator<void> {
    const { n, x0, z0 } = this; for (let j = 0, k = 0; j <= n; j++) { yield; for (let i = 0; i <= n; i++, k++) { const x = x0 + i * this.step, z = z0 + j * this.step; const s = sampleGround(x, z, hint, ctx); this.h[k] = s.h; this.f[k] = s.field; this.m[k * 2] = s.wet; this.m[k * 2 + 1] = s.rock; } }
  }
  /** World y; also sets hx, hz (slope) and field (0..1 farmed). */
  at(x: number, z: number): number { const n = this.w - 2, a = clamp((x - this.x0) / this.step, 0, n + 0.999), b = clamp((z - this.z0) / this.step, 0, n + 0.999), i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, k = j * this.w + i, H = this.h, F = this.f, p = H[k], q = H[k + 1], r = H[k + this.w], t = H[k + this.w + 1]; this.hx = ((q - p) * (1 - v) + (t - r) * v) / this.step; this.hz = ((r - p) * (1 - u) + (t - q) * u) / this.step; this.field = (F[k] * (1 - u) + F[k + 1] * u) * (1 - v) + (F[k + this.w] * (1 - u) + F[k + this.w + 1] * u) * v; const c = (Math.round(b) * this.w + Math.round(a)) * 2; this.wet = this.m[c]; this.rock = this.m[c + 1]; return (p * (1 - u) + q * u) * (1 - v) + (r * (1 - u) + t * u) * v; }
}
function sampleGround(x: number, z: number, hint: number, ctx: Ctx): Sample { spare.h = NaN; groundAt(x, z, hint, spare); if (Number.isNaN(spare.h)) { spare.h = ctx.terrain.heightAt(x, z, hint); spare.field = 1; spare.wet = spare.rock = 0; } return spare; }

/** Local straight-plus-curvature approximation of the line near a cell: turns world points into route coordinates in a few flops. */
class LocalLine {
  readonly f: TrackFrame; readonly d0: number; private exact: boolean;
  constructor(private ctx: Ctx, readonly x: number, readonly z: number, hint: number) { const n = ctx.track.nearest(x, z, hint, 9000); this.f = ctx.track.frameAt(n.s); this.d0 = n.d; this.exact = Math.abs(n.d) < 260; }
  sd(x: number, z: number, out: { s: number; d: number }) { const f = this.f, a = x - f.x, b = z - f.z, t = a * f.tx + b * f.tz, n = a * f.rx + b * f.rz; if (this.exact && Math.abs(t) > 40) { const q = this.ctx.track.nearest(x, z, f.s + t, 250); out.s = q.s; out.d = q.d; return out; } const k = f.curvature; out.s = f.s + t; out.d = n + 0.5 * k * t * t; return out; }
}
class Sink {
  private lists = new Map<number, number[]>(); yMin = 1e9; yMax = -1e9;
  constructor(private cell: Cell) {}
  add(variant: number, x: number, y: number, z: number, scale: number, yaw: number, hue: number, gone: number, gx = 0, gz = 0) { if (variant < 0) return; let l = this.lists.get(variant); if (!l) this.lists.set(variant, (l = [])); const q = (g: number) => Math.round(clamp(g / 3 + 0.5, 0, 1) * 1023); l.push(x - this.cell.x, y, z - this.cell.z, scale, yaw, hue, gone, q(gx) * 1024 + q(gz)); this.yMin = Math.min(this.yMin, y); this.yMax = Math.max(this.yMax, y); }
  /** Longest-lived plants first, so far cells stop early. */
  finish() { const c = this.cell; c.y = this.lists.size ? (this.yMin + this.yMax) / 2 : 0; for (const [variant, l] of this.lists) { const n = l.length / STRIDE, order = Array.from({ length: n }, (_, i) => i).sort((a, b) => l[b * STRIDE + 6] - l[a * STRIDE + 6]), data = new Float32Array(l.length); order.forEach((o, i) => { for (let k = 0; k < STRIDE; k++) data[i * STRIDE + k] = k === 1 ? l[o * STRIDE + 1] - c.y : l[o * STRIDE + k]; }); c.groups.push({ variant, data, count: n, reach: data[6] }); } c.radius += this.lists.size ? (this.yMax - this.yMin) / 2 : 0; }
}

interface Yard { s0: number; s1: number; mid: number; dMin: number; dMax: number; halt: boolean }
/** Extent of a station's slabs and loop lines, whichever way the layout module describes them. */
function yardOf(p: StationSpan): Yard {
  const q = p as unknown as { plan?: { dMin: number; dMax: number }; platforms?: { dMin: number; dMax: number }[]; tracks?: { dMain: number }[] }; let lo = -9, hi = 14; for (const a of [...(q.platforms ?? []), ...(q.plan ? [q.plan] : [])]) { lo = Math.min(lo, a.dMin); hi = Math.max(hi, a.dMax); } for (const t of q.tracks ?? []) { lo = Math.min(lo, t.dMain - 3); hi = Math.max(hi, t.dMain + 3); }
  return { s0: p.s0, s1: p.s1, mid: (p.s0 + p.s1) / 2, dMin: lo, dMax: hi, halt: p.stop >= 0 };
}

export class Planter {
  private water: WaterBody[]; private spans: Yard[]; private solid: { s0: number; s1: number; d0: number; d1: number }[] = []; private green: Record<string, number> = {};
  constructor(private ctx: Ctx) {
    const r = ctx.route; this.water = bodies(r, ctx.track); this.spans = stationSpans(r).map(yardOf);
    for (const b of bridgesOf(r)) this.solid.push({ s0: b.s0 - 4, s1: b.s1 + 4, d0: -15, d1: 20 }); for (const t of tunnelsOf(r)) { this.solid.push({ s0: t.s0 - 60, s1: t.s0 + 14, d0: -13, d1: 18 }, { s0: t.s1 - 14, s1: t.s1 + 60, d0: -13, d1: 18 }); }
    for (const f of r.features) { if (f.type === 'levelcrossing' || f.type === 'road') this.solid.push({ s0: f.s0 - 7, s1: Math.max(f.s1, f.s0 + 6) + 7, d0: -400, d1: 400 }); if (f.type === 'landmark') { const d = Math.abs(f.d ?? 60) * (f.side || 1), w = Math.max(30, (f.s1 - f.s0) / 2); this.solid.push({ s0: (f.s0 + f.s1) / 2 - w, s1: (f.s0 + f.s1) / 2 + w, d0: d - w, d1: d + w }); } }
    for (const [k, b] of Object.entries(BIOMES)) this.green[k] = ((b.ground.grass_green ?? 0) + (b.ground.paddy_mud ?? 0) * 0.7) / Math.max(0.05, (b.ground.grass_green ?? 0) + (b.ground.paddy_mud ?? 0) * 0.7 + (b.ground.grass_dry ?? 0) + (b.ground.soil_red ?? 0) * 0.5 + (b.ground.soil_black ?? 0) * 0.45);
  }
  /** Rail, platforms, station yard, bridges, roads and landmarks. margin in metres. */
  private blocked(s: number, d: number, margin: number): boolean {
    if (d > -5.5 - margin && d < 11 + margin) return true;
    for (const p of this.spans) if (s > p.s0 - 60 && s < p.s1 + 60) { const { dMin, dMax, mid, halt } = p; if (s > p.s0 - 8 && s < p.s1 + 8 && d > dMin - 5 - margin && d < dMax + 5 + margin) return true; if (Math.abs(s - mid) < (halt ? 90 : 22) && d < dMin && d > dMin - (halt ? 48 : 16)) return true; }
    if (Math.abs(d) < 60) for (const t of tracksIn(this.ctx.route, s - 2, s + 2)) if (Math.abs(d - t.d(s)) < 4.2 + margin) return true;
    for (const b of this.solid) if (s > b.s0 && s < b.s1 && d > b.d0 - margin && d < b.d1 + margin) return true; return false;
  }
  /** Metres inside the nearest water (negative on land). */
  private wet(near: WaterBody[], x: number, z: number): { sd: number; body: WaterBody | null } { let m = -999, b: WaterBody | null = null; for (const w of near) { const q = w.sd(x, z); if (q > m) { m = q; b = w; } } return { sd: m, body: b }; }
  private nearWater(x: number, z: number, r: number, hint: number) { const hit = (w: WaterBody) => Math.hypot(w.x - x, w.z - z) < w.radius + r; return [...this.water.filter(hit), ...pondsNear(x, z, 200 + r, hint).filter(hit)]; }
  private biome(s: number, r: number): { id: BiomeId; b: Biome } { const m = this.ctx.track.biomeAt(s), id = r < m.mix ? m.b : m.a; return { id, b: BIOMES[id] }; }

  makeCell(layer: Layer, i: number, j: number, hint: number): Cell { const C = CELL[layer], c: Cell = { key: `${layer[0]}${i},${j}`, layer, x: (i + 0.5) * C, y: 0, z: (j + 0.5) * C, radius: C * 0.71 + (layer === 'tree' ? 14 : 2), groups: [], ready: false, job: null }; c.job = layer === 'tree' ? this.trees(c, i, j, hint) : this.ground(c, i, j, hint); return c; }

  // ---------- ground cover ----------
  private *ground(c: Cell, i: number, j: number, hint: number): Generator<void> {
    const { ctx } = this, C = CELL.ground, line = new LocalLine(ctx, c.x, c.z, hint), sink = new Sink(c), r = mulberry(Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ 0x51), S = line.f.s, near = this.nearWater(c.x, c.z, 40, line.f.s), q = { s: 0, d: 0 }, pc = {} as Parcel, busy = occupied(), T = ctx.terrain, Q = ctx.quality;
    const range = groundRange(Q), { id, b } = this.biome(S, hash2(i, j)), green = this.green[id] ?? 0.4, x0 = c.x - C / 2, z0 = c.z - C / 2; let n = 0; const urban = id === 'urban' || id === 'mumbai_urban', grid = new GroundGrid(x0, z0, C, Math.abs(line.d0) < 46 ? 16 : 6); yield* grid.build(S, ctx);
    const place = (v: number, x: number, z: number, sc: number, yaw: number, hue: number, gone: number, y?: number) => { let h = grid.at(x, z); const { hx, hz } = grid, flat = y !== undefined; if (flat) h = y; else { if (Math.abs(hx) + Math.abs(hz) > 2.2) return; if (Math.abs(q.d - 2.6) < 13) h = T.heightAt(x, z, q.s); } sink.add(v, x, h - 0.02, z, sc, yaw, hue, gone, flat ? 0 : hx, flat ? 0 : hz); };
    /** Thinner with distance: a few plants stay to the end of the range, most leave earlier. */
    const gone = (k = 1) => { const u = hash2(n * 7 + i, j * 13 + n); return range * k * (0.34 + 0.66 * u * u); };
    // 1. Crops: each parcel in the cell has its own rotated lattice, so rows run straight through cell borders.
    if (Math.abs(line.d0) > 6 && !urban) {
      const seen = new Map<number, Parcel>(); for (let a = 0; a <= 4; a++) for (let e = 0; e <= 4; e++) { const p = parcelAt(x0 + (a / 4) * C, z0 + (e / 4) * C, id); if (!seen.has(p.id)) seen.set(p.id, { ...p }); } yield;
      for (const p of seen.values()) {
        if (p.fallow || p.crop === 'ploughed' || p.crop === 'banana') continue; const v = pick(p.crop === 'paddy' && ripe(p.rnd) ? 'paddy_gold' : p.crop, 0); if (v < 0) continue; const step = p.crop === 'sugarcane' ? 2 : 1.5, cs = Math.cos(p.dir), sn = Math.sin(p.dir), u0 = c.x * cs + c.z * sn, v0 = -c.x * sn + c.z * cs, R = C * 0.71, hueP = (p.rnd - 0.5) * 1.5, tall = 0.86 + 0.28 * hash2(p.id | 0, 5);
        for (let a = Math.floor((u0 - R) / step); a <= (u0 + R) / step; a++) for (let e = Math.floor((v0 - R) / step); e <= (v0 + R) / step; e++) {
          const u = (a + 0.5) * step, w = (e + 0.5) * step, x = u * cs - w * sn, z = u * sn + w * cs; if (x < x0 || x >= x0 + C || z < z0 || z >= z0 + C) continue; if ((++n & 15) === 0) yield;
          parcelAt(x, z, id, pc); if (pc.id !== p.id || pc.edge < BUND_HALF + 0.45 || pc.path < 2.4) continue; line.sd(x, z, q); if (Math.abs(q.d - 2.6) < railLand(q.s, q.d) || this.blocked(q.s, q.d, 2)) continue; grid.at(x, z); if (grid.field < 0.5) continue; if (near.length && this.wet(near, x, z).sd > -3) continue; if (busy?.(x, z, 1)) continue;
          const patchy = noise2(x / 11, z / 11); if (patchy < -0.62 && p.crop !== 'paddy') continue; place(v, x, z, tall * (0.93 + 0.12 * patchy), -p.dir + (hash2(a, e) > 0.5 ? Math.PI : 0), clamp(hueP + 0.35 * patchy, -1, 1), gone(p.crop === 'sugarcane' ? 1.5 : 1));
        }
      }
    }
    // 2. Everything that is not cropped: embankment grass, weeds by the ballast, bunds, fallow land, banks of water.
    const G = 1.45, lush = BIOMES[id].water; for (let gx = Math.ceil(x0 / G); gx * G < x0 + C; gx++) for (let gz = Math.ceil(z0 / G); gz * G < z0 + C; gz++) {
      if ((++n & 15) === 0) yield; const h1 = hash2(gx, gz), h2 = hash2(gx + 9173, gz), h3 = hash2(gx, gz - 5519), x = (gx + 0.5 + (h1 - 0.5) * 0.9) * G, z = (gz + 0.5 + (h2 - 0.5) * 0.9) * G; line.sd(x, z, q); const w = near.length ? this.wet(near, x, z) : null, yaw = h3 * 6.283, out = Math.max(-q.d, q.d - 5.3); /* metres outside the nearer rail line */
      if (w && w.sd > -5 && Math.abs(q.d - 2.6) > 9) { const bed = w.body!; if (w.sd > 0) { if (!bed.dry && bed.kind !== 'river' && w.sd > 2 && w.sd < 26 && noise2(x / 14, z / 14) > 0.18 && h1 < 0.6) place(pick('lotus_patch', 0), x, z, 1, yaw, h2 - 0.5, gone(1.2), bed.level); else if (w.sd < 1.4 && !bed.dry && h1 < 0.5) place(pick('reeds', 0), x, z, 0.75 + 0.5 * h2, yaw, h2 - 0.5, gone(1.5), bed.level - 0.15); continue; } if (h1 < (bed.dry ? 0.12 : 0.5) * (0.6 + noise2(x / 17, z / 17))) { place(pick('reeds', 0), x, z, 0.7 + 0.5 * h2, yaw, h2 * 1.2 - 0.6, gone(1.5)); continue; } }
      if (this.blocked(q.s, q.d, 0) || busy?.(x, z, 0.3)) continue; const moist = clamp(green + 0.45 * noise2(x / 38, z / 38) + (w ? smooth(-30, -3, w.sd) * 0.4 : 0), 0, 1), clump = 0.6 * noise2(x / 6.5, z / 6.5) + 0.4 * noise2(x / 21, z / 21), kind = h2 < moist ? 'grass_green' : 'grass_dry', hue = clamp((h3 - 0.5) * 0.9 + clump * 0.5, -1, 1);
      grid.at(x, z); const { wet, rock } = grid; if (wet > 0.45) { if (h1 < 0.3 + 0.3 * clump) place(pick('reeds', 0), x, z, 0.5 + 0.45 * h2, yaw, h2 - 0.5, gone(1.3)); continue; } if (rock > 0.35 && h1 < rock * 1.1) continue; // borrow pits grow reeds, bare rock grows little
      if (Math.abs(q.d - 2.6) < railLand(q.s, q.d)) {
        if (out < 8.2) { if (clump + h1 * 0.9 > 0.42) place(pick(h3 < 0.62 ? 'weeds_track' : kind, h2), x, z, 0.55 + 0.5 * h3, yaw, hue, gone(0.7)); continue; }
        if (h1 < 0.02 + 0.05 * smooth(9, 17, out) * (1 + clump)) { const sp = choose(b.shrubs, h3); place(pick(sp === 'reeds' ? 'scrub' : sp, h2), x, z, 0.6 + 0.65 * h2, yaw, hue, gone(1.7)); continue; }
        if (clump > -0.34 + 0.25 * h1) place(pick(kind, h3), x, z, 0.62 + 0.5 * h3 + 0.3 * clump, yaw, hue, gone(0.95)); continue;
      }
      parcelAt(x, z, id, pc); grid.at(x, z); const field = grid.field > 0.5; if (field && !pc.fallow && !urban) {
        if (pc.edge < BUND_HALF + 0.35 && pc.path > 1.9) { if (h1 < 0.72) place(pick(h3 < 0.06 && lush < 0.3 ? 'scrub' : h2 < moist + 0.15 ? 'grass_green' : 'grass_dry', h3), x, z, 0.5 + 0.4 * h3, yaw, hue, gone(0.9)); } else if (pc.path > 1.2 && pc.path < 2.6 && h1 < 0.5) place(pick(kind, h3), x, z, 0.5 + 0.3 * h3, yaw, hue, gone(0.8)); else if (pc.crop === 'ploughed' && h1 < 0.012) place(pick('weeds_track', 0), x, z, 0.6, yaw, hue, gone(0.7)); continue;
      }
      if (h1 < (urban ? 0.012 : 0.035) * (1.3 + clump)) { const sp = choose(b.shrubs, h3); place(pick(sp === 'reeds' ? 'scrub' : sp, h2), x, z, 0.7 + 0.8 * h2, yaw, hue, gone(1.8)); } else if (clump > (urban ? 0.22 : -0.08) + 0.2 * h1) place(pick(kind, h3), x, z, 0.6 + 0.5 * h3, yaw, hue, gone(0.9));
    }
    sink.finish(); c.ready = true; void r;
  }

  // ---------- trees ----------
  /** One 12.5 m square of land offers one place for a tree; what stands there depends on bunds, houses, hills, groves and the railway fence. */
  private *trees(c: Cell, i: number, j: number, hint: number): Generator<void> {
    const { ctx } = this, C = CELL.tree, line = new LocalLine(ctx, c.x, c.z, hint), sink = new Sink(c), near = this.nearWater(c.x, c.z, 120, line.f.s), q = { s: 0, d: 0 }, pc = {} as Parcel, pd = {} as Parcel, busy = occupied(), T = ctx.terrain, range = treeRange(ctx.quality), keep = 0.55 + 0.45 * ctx.quality.treeDensity, rail = line.f.y, x0 = c.x - C / 2, z0 = c.z - C / 2, G = 12.5, grid = new GroundGrid(x0, z0, C, 8), away = Math.abs(line.d0); let n = 0; yield* grid.build(line.f.s, ctx);
    const put = (v: number, x: number, z: number, h: number, scale: number, r2: number, hue = 0) => { const y = away > 500 ? grid.at(x, z) : T.heightAt(x, z, q.s); sink.add(v, x, y - 0.08, z, scale, r2 * 6.283, clamp((hash2((x * 3) | 0, (z * 3) | 0) - 0.5) * 1.5 + hue, -1, 1), range * h); };
    const village = (x: number, z: number) => !!busy && (busy(x + 15, z + 9, 2) || busy(x - 15, z - 9, 2) || busy(x + 9, z - 15, 2) || busy(x - 9, z + 15, 2));
    for (let gx = Math.ceil(x0 / G); gx * G < x0 + C; gx++) for (let gz = Math.ceil(z0 / G); gz * G < z0 + C; gz++) {
      if ((++n & 7) === 0) yield; const h1 = hash2(gx + 31, gz - 77), h2 = hash2(gx * 3 + 5, gz * 7 - 1), h3 = hash2(gx - 911, gz + 407), h4 = hash2(gx * 5 - 17, gz * 11 + 3), h5 = hash2(gx * 13 + 7, gz * 17 - 5); if (h4 > keep) continue;
      let x = (gx + h2) * G, z = (gz + h3) * G; line.sd(x, z, q); const { id, b } = this.biome(q.s, h4 / keep), D = b.treeDensity, mix = treesOf(id), urban = id === 'urban' || id === 'mumbai_urban'; parcelAt(x, z, id, pc);
      const above = grid.at(x, z) - rail, steep = Math.hypot(grid.hx, grid.hz), field = !pc.fallow && grid.field > 0.5, grove = noise2(x / 210 + 3.1, z / 210) + 0.45 * noise2(x / 71, z / 71), hill = (above > 14 || steep > 0.24) && Math.abs(q.d) > 30; let p = 0, sp = choose(mix, h1), size = 0.78 + 0.42 * h2;
      if ((grid.rock > 0.6 && h2 < grid.rock * 0.8) || steep > 1.1) continue;
      if (hill) { const wood = 0.5 + 0.5 * noise2(x / 130, z / 130); p = (D > 0.6 ? 0.3 + 0.7 * wood * D : 0.1 + 0.55 * D + 0.25 * wood) * (1 - smooth(0.6, 1.1, steep)); if (/coconut|palmyra|banana|eucalyptus|peepal|gulmohar/.test(sp)) sp = D > 0.6 ? 'teak' : 'prosopis'; else if (D < 0.5 && h3 < 0.4) sp = 'prosopis'; size *= 0.85; }
      else if (h5 < 0.62 && away < 900 && village(x, z)) { p = 0.62; if (/prosopis|babul|bare|teak/.test(sp)) sp = h1 < 0.5 ? 'neem' : h1 < 0.7 ? 'mango' : 'tamarind'; if (h3 < 0.1) sp = 'peepal'; }
      else if (urban) p = 0.2;
      else {
        const lined = hash2(pc.id | 0, 12), t = 0.55 - 0.42 * D;
        if (grove > t + 0.1) { p = 0.62; if (pc.edge > 6 && field && grove < t + 0.42) p = 0.05; }
        else if (field && pc.edge < 6.5) { // pull the tree onto the bund: whole field edges are lined, others have a tree here and there
          const e = 1.2, ex = parcelAt(x + e, z, id, pd).edge - pc.edge, ez = parcelAt(x, z + e, id, pd).edge - pc.edge, l = Math.hypot(ex, ez); if (l > 0.3) { x -= (ex / l) * (pc.edge - 0.1); z -= (ez / l) * (pc.edge - 0.1); } p = lined < 0.34 + 0.4 * D ? 0.4 + 0.35 * D : 0.09 + 0.12 * D; if (sp === 'banana') sp = 'coconut'; if (lined < 0.1 && 'eucalyptus' in mix) sp = 'eucalyptus'; }
        else if (pc.fallow) { p = 0.16 + 0.3 * D; if (h3 < 0.45 && D < 0.6) sp = h3 < 0.25 ? 'prosopis' : 'babul'; } else p = 0.008 + 0.014 * D;
        if (h3 < 0.01 && p > 0.2) sp = 'banyan';
      }
      line.sd(x, z, q); const out = Math.max(-q.d, q.d - 5.3), side = q.d > 0 ? 1 : 0; if (out < 23) continue; // the fence line has its own pass below
      if (out < 95) p *= 0.3 + 0.7 * smooth(-0.15, 0.3, noise2(q.s / 130, side ? 3.3 : 9.1)); // open views, then a screen of trees
      if (h5 > p || this.blocked(q.s, q.d, 3.5) || busy?.(x, z, 2.5)) continue; if (near.length && this.wet(near, x, z).sd > -4) continue; if (pc.path < 2.4 && field) continue;
      put(pick(sp, h3), x, z, 0.62 + 0.38 * (h4 / keep), size, h1); if (grove > 0.66 - 0.4 * D && !hill && !urban && h1 < 0.5) put(pick(sp, h2), x + 3 + 3 * h2, z - 3 + 5 * h3, 0.55 + 0.45 * h1, 0.7 + 0.3 * h3, h4);
    }
    // The railway fence: thorn thickets that run for a hundred metres or two, then open, with self-sown trees standing in them.
    if (away < C) {
      const S = 2.6, at = { x: 0, y: 0, z: 0 }; for (let k = Math.ceil((line.f.s - C) / S); k * S < line.f.s + C; k++) for (const side of [-1, 1]) {
        if ((++n & 15) === 0) yield; const h1 = hash2(k, side * 7 + 3), h2 = hash2(k * 3 + 1, side * 5), h3 = hash2(k - 71, side * 11), h4 = hash2(k * 7, side * 13 + 2), s1 = k * S + (h1 - 0.5) * 2.4, { id, b } = this.biome(s1, h4), D = b.treeDensity, urban = id === 'urban' || id === 'mumbai_urban';
        const thick = noise2(s1 / 118, side * 3.7 + 9) + 0.5 * noise2(s1 / 37, side * 5.1), dense = smooth(urban ? 0.12 : -0.2, 0.34, thick); if (h2 > 0.05 + 0.85 * dense) continue; const tall = h3 < 0.13 + 0.12 * D, out = tall ? 16.5 + 7 * h1 : 12.2 + 8.5 * h1 * h1 + 2.2 * noise2(s1 / 23, side), d = side < 0 ? -out : out + 5.3; ctx.track.at(s1, d, 0, at); const { x, z } = at; if (x < x0 || x >= x0 + C || z < z0 || z >= z0 + C) continue;
        q.s = s1; q.d = d; if (this.blocked(s1, d, 2) || busy?.(x, z, 1.5)) continue; if (near.length && this.wet(near, x, z).sd > -2) continue; grid.at(x, z); if (Math.hypot(grid.hx, grid.hz) > 1.3) continue;
        if (tall) { let sp = choose(treesOf(id), h4); if (/coconut|banyan|banana|teak|peepal|eucalyptus/.test(sp)) sp = h1 < 0.5 ? 'neem' : 'babul'; put(pick(sp, h1), x, z, 0.8, 0.62 + 0.4 * h2, h4); } else put(pick('thicket', h3 * 1.2 - 0.15), x, z, 0.3 + 0.5 * h4, 0.62 + 0.55 * h1 * dense + 0.2 * h4, h2, 0.2);
      }
    }
    // Shade trees along the roads that cross the line.
    if (away < 700) for (const r of ctx.route.features) if ((r.type === 'levelcrossing' || r.type === 'road') && Math.abs((r.s0 + r.s1) / 2 - line.f.s) < C) { const mid = (r.s0 + Math.max(r.s1, r.s0 + 6)) / 2, half = Math.max(3, (r.s1 - r.s0) / 2) + 8.6, at = { x: 0, y: 0, z: 0 }; for (let k = -52; k <= 52; k++) for (const e of [-1, 1]) { const h1 = hash2(k * 5 + 3, e * 9 + (r.s0 | 0)), h2 = hash2(k + 90, e * 3 + (r.s0 | 0)); if (h1 < 0.3) continue; const d = k * 12.5 + 4 * h2, s1 = mid + e * (half + 1.6 * h1); if (Math.max(-d, d - 5.3) < 24) continue; ctx.track.at(s1, d, 0, at); if (at.x < x0 || at.x >= x0 + C || at.z < z0 || at.z >= z0 + C) continue; q.s = s1; q.d = d; if (busy?.(at.x, at.z, 2) || (near.length && this.wet(near, at.x, at.z).sd > -3)) continue; put(pick(h2 < 0.5 ? 'neem' : h2 < 0.78 ? 'tamarind' : h2 < 0.9 ? 'gulmohar' : 'peepal', h1), at.x, at.z, 0.9, 0.7 + 0.35 * h1, h2); } }
    // Banana gardens are planted as trees on a tight lattice.
    if (Math.abs(line.d0) < 480) { const id = this.biome(line.f.s, 0.5).id; for (let gx = Math.ceil(x0 / 3.1); gx * 3.1 < x0 + C; gx++) for (let gz = Math.ceil(z0 / 3.1); gz * 3.1 < z0 + C; gz++) { if ((++n & 31) === 0) yield; const x = gx * 3.1, z = gz * 3.1; parcelAt(x, z, id, pc); if (pc.crop !== 'banana') { continue; } if (pc.edge < 1.6 || pc.path < 3) continue; line.sd(x, z, q); if (Math.abs(q.d - 2.6) < railLand(q.s, q.d) + 1 || this.blocked(q.s, q.d, 2) || (grid.at(x, z), grid.field < 0.5) || (near.length && this.wet(near, x, z).sd > -4)) continue; const u = hash2(gx, gz); put(pick('banana', 0), x, z, (130 + 260 * u * u) / range, 0.62 + 0.3 * hash2(gz, gx), u, hash2(gx + 5, gz)); } }
    sink.finish(); c.ready = true;
  }
}
/** Late December: about a third of the paddy is turning gold; the terrain mixes its canopy colour by the same number. */
export const ripe = (rnd: number) => rnd > 0.68;
/** Half width of railway land from the middle of the two lines; the fence wanders a little. */
export const railLand = (s: number, d: number) => 19 + 3.5 * noise2(s / 160, d > 0 ? 2.5 : 8.5);
export const groundRange = (q: { grassRange: number }) => 22 + q.grassRange * 1.05;
export const treeRange = (q: { terrainRange: number }) => clamp(q.terrainRange * 0.62, 900, 3600);
