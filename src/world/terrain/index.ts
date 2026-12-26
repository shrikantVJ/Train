/**
 * Streamed terrain: a quadtree of world-grid tiles that morph between levels (no cracks, no popping) plus a fine ribbon that follows
 * the railway with exact bank, drain, cutting and tunnel shapes. All building is time-sliced on the main thread.
 *
 * For other systems (all safe before init: they return neutral values):
 *   ctx.terrain.heightAt(x, z, hintS)      world y of the visible surface; exact inside 60 m of the line
 *   groundAt(x, z, hintS)                  Sample: height + field/rock/sand/wet/form/veg masks (0..1)
 *   fieldMaskAt(x, z, hintS)               0..1, plant crops where > 0.5
 *   pondsNear(x, z, radius, hintS)         small ponds as WaterBody (level, sd)
 *   parcelAt (./fields), bodies (./waterShape), FORMATION_DROP / CENTRE (./heightField)
 */
import * as THREE from 'three';
import { riding } from '../../assets/turn';
import type { Ctx, RouteTrack, System } from '../../core/contracts';
import type { LandId } from '../biomes';
import { clamp } from '../../core/rng';
import { setFieldContext } from './fields';
import { CENTRE, FORMATION_DROP, HeightField, RIBBON_W, newSample, type Sample } from './heightField';
import { createTerrainMaterials, type TerrainMaterials } from './material';
import { RealLand } from './realLand';
import type { WaterBody } from './waterShape';

export { parcelAt } from './fields'; export { bodies } from './waterShape'; export type { WaterBody } from './waterShape'; export { CENTRE, FORMATION_DROP, HALF_FORMATION, RIBBON_W } from './heightField';

let field: HeightField | null = null; const shared = newSample();
export const groundAt = (x: number, z: number, hintS: number, out: Sample = shared): Sample => (field ? field.sample(x, z, hintS, out) : out);
/** For tests and tools: answer groundAt and landAt from this field without starting the system. */
export const useField = (f: HeightField | null) => { field = f; };
/** The land at a chainage, finer than the route's own biomes: a, b and how far a has turned into b. */
export const landAt = (s: number, track: RouteTrack): { a: LandId; b: LandId; mix: number } => (field ? field.landAt(s) : track.biomeAt(s));
export const fieldMaskAt = (x: number, z: number, hintS: number): number => (field ? field.sample(x, z, hintS, shared).field : 0);
export const pondsNear = (x: number, z: number, r: number, hintS: number): WaterBody[] => (field ? field.pondsNear(x, z, r, hintS) : []);

const LEVELS = 7, T0 = 128;
const TIER = { low: { n: 16, r: 0.8, far: 9000, a: 200, b: 1000, c: 2600, rowA: 5 }, medium: { n: 20, r: 0.95, far: 13000, a: 400, b: 1600, c: 3200, rowA: 4 }, high: { n: 28, r: 1.05, far: 18000, a: 600, b: 2000, c: 4000, rowA: 4 }, ultra: { n: 40, r: 1.15, far: 25000, a: 800, b: 2800, c: 5600, rowA: 2.5 } } as const;

/** Interleaved-free vertex set, reused between tiles. */
class Patch {
  readonly geo = new THREE.BufferGeometry(); readonly mesh: THREE.Mesh; pos: Float32Array; m: Float32Array; nn: Int16Array; n2: Int16Array; sa: Uint8Array; g0: Uint8Array; g1: Uint8Array; ti: Uint8Array;
  constructor(readonly count: number, mat: THREE.Material) {
    const at = (a: THREE.TypedArray, k: number, norm: boolean, name: string) => { const b = new THREE.BufferAttribute(a, k, norm); this.geo.setAttribute(name, b); return a; };
    this.pos = at(new Float32Array(count * 3), 3, false, 'position') as Float32Array; this.m = at(new Float32Array(count), 1, false, 'aM') as Float32Array; this.nn = at(new Int16Array(count * 4), 4, true, 'aNn') as Int16Array; this.n2 = at(new Int16Array(count * 4), 4, true, 'aN2') as Int16Array; this.sa = at(new Uint8Array(count * 4), 4, true, 'aSA') as Uint8Array; this.g0 = at(new Uint8Array(count * 4), 4, true, 'aG0') as Uint8Array; this.g1 = at(new Uint8Array(count * 4), 4, true, 'aG1') as Uint8Array; this.ti = at(new Uint8Array(count * 4), 4, true, 'aTint') as Uint8Array;
    this.geo.boundingSphere = new THREE.Sphere(); this.mesh = new THREE.Mesh(this.geo, mat); this.mesh.receiveShadow = true; this.mesh.castShadow = false; this.mesh.visible = false; this.mesh.matrixAutoUpdate = true; this.mesh.name = 'terrain';
  }
  cover(i: number, s: Sample) { const q = i * 4, c = (v: number) => Math.round(clamp(v, 0, 1) * 255); this.sa[q] = c(s.field); this.sa[q + 1] = c(s.rock); this.sa[q + 2] = c(s.sand); this.sa[q + 3] = c(s.wet); for (let k = 0; k < 4; k++) { this.g0[q + k] = c(s.g[k]); this.g1[q + k] = c(s.g[k + 4]); } this.ti[q] = c(s.tint[0]); this.ti[q + 1] = c(s.tint[1]); this.ti[q + 2] = c(s.tint[2]); this.ti[q + 3] = c(s.veg); }
  normal(a: Int16Array, i: number, x: number, y: number, z: number, w: number) { const l = 32767 / Math.hypot(x, y, z); a[i * 4] = x * l; a[i * 4 + 1] = y * l; a[i * 4 + 2] = z * l; a[i * 4 + 3] = clamp(w, 0, 1) * 32767; }
  copy(to: number, from: number, dy: number) { const p = this.pos; p[to * 3] = p[from * 3]; p[to * 3 + 1] = p[from * 3 + 1] - dy; p[to * 3 + 2] = p[from * 3 + 2]; this.m[to] = this.m[from] - dy; for (const a of [this.nn, this.n2, this.sa, this.g0, this.g1, this.ti]) for (let k = 0; k < 4; k++) a[to * 4 + k] = a[from * 4 + k]; }
  private own: THREE.BufferAttribute | null = null;
  /** A private index list in a buffer that is reused, so recycling tiles never leaks index buffers. */
  setOwnIndex(a: number[], max: number) { if (!this.own || this.own.array.length < a.length) { this.own = new THREE.BufferAttribute(new Uint16Array(Math.max(max, a.length)), 1); this.own.usage = THREE.DynamicDrawUsage; } (this.own.array as Uint16Array).set(a); this.own.needsUpdate = true; this.geo.setIndex(this.own); this.geo.setDrawRange(0, a.length); }
  setSharedIndex(i: THREE.BufferAttribute) { this.geo.setIndex(i); this.geo.setDrawRange(0, Infinity); }
  upload() { for (const k in this.geo.attributes) (this.geo.attributes[k] as THREE.BufferAttribute).needsUpdate = true; }
}
const tkey = (l: number, ix: number, iz: number) => ((ix + 32768) * 65536 + iz + 32768) * 8 + l;
interface Tile { key: number; l: number; ix: number; iz: number; patch: Patch | null; ready: boolean; used: number; dist: number; H: Float32Array | null }
interface Seg { key: string; k: 0 | 1 | 2; s0: number; s1: number; patch: Patch | null; ready: boolean; used: number; dist: number; rows: Float64Array; H: Float32Array }
type Job = { pri: number; run: (deadline: number) => boolean; owner: Tile | Seg };

const HALF = [0, 1.7, 3.4, 4.9, 5.9, 6.5, 6.75, 7.1, 7.55, 8.0, 8.6, 9.3, 10.2, 11.2, 12.4, 13.8, 15.3, 17, 19, 21, 23.2, 25.6, 28.2, 31, 34, 37.5, 41.5, 46, 51, 55.5, RIBBON_W];
const mirror = (h: number[]) => [...h.slice(1).reverse().map((v) => -v), ...h];
const COLS = [mirror(HALF), mirror([0, 3.4, 5.9, 6.5, 7.1, 8, 9.3, 11.2, 13.8, 17, 21, 25.6, 31, 37.5, 46, RIBBON_W]), mirror([0, 5.5, 6.6, 9, 13, 19, 30, 45, RIBBON_W])], SEG_LEN = [100, 200, 400], BLOCK = 400;

export function createTerrainSystem(): System {
  let ctx: Ctx, hf: HeightField, mats: TerrainMaterials, cfg: (typeof TIER)[keyof typeof TIER], ranges: number[] = [], frame = 0, disposed = false; const tiles = new Map<number, Tile>(), segs = new Map<string, Seg>(), jobs: Job[] = [], smp = newSample(), floors = new THREE.Group(), indexCache = new Map<string, THREE.BufferAttribute>(); let freeT: Patch[] = [], shown = new Set<THREE.Mesh>(), next = new Set<THREE.Mesh>(); const blockState = new Map<number, 0 | 1 | 2>();
  let dbg: { fast: boolean } | null = null; const samples: Sample[] = [], scratch: Sample[] = []; const limbo: Patch[] = []; let fx = 1e12, fz = 1e12, busy = true, hole = true, last = 0;

  // ---------- grid tiles ----------
  const gridIndex = (n: number, cull: ((a: number, b: number, c: number) => boolean) | null) => { const w = n + 1, a: number[] = [], tri = (p: number, q: number, r: number) => { if (!cull || !cull(p, q, r)) a.push(p, q, r); }; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const p = j * w + i, q = p + 1, r = p + w, t = r + 1; if ((i + j) & 1) { tri(p, r, q); tri(q, r, t); } else { tri(p, r, t); tri(p, t, q); } }
    const base = w * w, ring = (k: number) => (k < n ? k : k < 2 * n ? (k - n) * w + n : k < 3 * n ? n * w + n - (k - 2 * n) : (4 * n - k) * w); for (let k = 0; k < 4 * n; k++) { const p = ring(k), q = ring((k + 1) % (4 * n)), pb = base + k, qb = base + ((k + 1) % (4 * n)); if (cull && cull(p, q, q)) continue; a.push(p, q, pb, q, qb, pb); } return a; };
  /** The coarsest land to the horizon comes before anything else, so there is never a hole; after it, whatever is nearest. */
  const priOf = (t: Tile) => (t.l === LEVELS - 1 ? -100 + t.dist * 1e-4 : t.dist / 2 ** (t.l * 0.5));
  function tileJob(t: Tile): Job {
    const n = cfg.n, size = T0 * 2 ** t.l, st = size / n, x0 = t.ix * size, z0 = t.iz * size, w = n + 5; let row = 0; const H = new Float32Array(w * w), K = new Float32Array(w * w), D = new Float32Array(w * w), P = (freeT.pop() ?? new Patch((n + 1) ** 2 + 4 * n, mats.tile[t.l])); P.mesh.material = mats.tile[t.l]; const sink = (l: number) => (l < 0 ? 0 : 0.5 + (T0 * 2 ** l) / n * 0.07);
    const hint = ctx.visualS;
    const finish = () => {
      const s1 = sink(t.l), s2 = sink(t.l + 1), h1 = (i: number, j: number) => { const q = (j + 2) * w + i + 2; return H[q] - K[q] * s1; }, h2 = (i: number, j: number) => { const q = (j + 2) * w + i + 2; return H[q] - K[q] * s2; }; const cy = H[(n / 2 + 2) * w + n / 2 + 2]; let lo = 1e9, hi = -1e9, rib = false;
      for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
        const v = j * (n + 1) + i, y = h1(i, j); let y2: number; const ox = i & 1, oz = j & 1; if (!ox && !oz) y2 = h2(i, j); else if (ox && !oz) y2 = (h2(i - 1, j) + h2(i + 1, j)) / 2; else if (!ox) y2 = (h2(i, j - 1) + h2(i, j + 1)) / 2; else y2 = (((i - 1) / 2 + (j - 1) / 2) & 1) ? (h2(i + 1, j - 1) + h2(i - 1, j + 1)) / 2 : (h2(i - 1, j - 1) + h2(i + 1, j + 1)) / 2;
        P.pos[v * 3] = (i - n / 2) * st; P.pos[v * 3 + 1] = y - cy; P.pos[v * 3 + 2] = (j - n / 2) * st; P.m[v] = y2 - cy; lo = Math.min(lo, y, y2); hi = Math.max(hi, y, y2); const q = (j + 2) * w + i + 2; if (K[q] > 0) rib = true;
        const nx = H[q - 1] - H[q + 1], nz = H[q - w] - H[q + w], nx2 = H[q - 2] - H[q + 2], nz2 = H[q - 2 * w] - H[q + 2 * w], lap = (H[q - 2] + H[q + 2] + H[q - 2 * w] + H[q + 2 * w]) / 4 - H[q], ao = 0.9 - (lap / (st * 2)) * 1.5; P.normal(P.nn, v, nx, 2 * st, nz, ao); P.normal(P.n2, v, nx2, 4 * st, nz2, samples[q].form); P.cover(v, samples[q]);
      }
      const base = (n + 1) ** 2, ring = (k: number) => (k < n ? k : k < 2 * n ? (k - n) * (n + 1) + n : k < 3 * n ? n * (n + 1) + n - (k - 2 * n) : (4 * n - k) * (n + 1)); for (let k = 0; k < 4 * n; k++) P.copy(base + k, ring(k), st * 0.35 + 0.4);
      if (rib && st <= 17) { const dc = (v: number) => D[(Math.floor(v / (n + 1)) + 2) * w + (v % (n + 1)) + 2]; P.setOwnIndex(gridIndex(n, (a, b, c) => Math.max(dc(a), dc(b), dc(c)) < RIBBON_W - 3), n * n * 6 + n * 24); } else { const key = `${n}`; let idx = indexCache.get(key); if (!idx) indexCache.set(key, (idx = new THREE.BufferAttribute(Uint16Array.from(gridIndex(n, null)), 1))); P.setSharedIndex(idx); }
      P.geo.boundingSphere!.center.set(0, (lo + hi) / 2 - cy, 0); P.geo.boundingSphere!.radius = Math.hypot(size * 0.7072, (hi - lo) / 2 + st); P.mesh.userData.world = { x: x0 + size / 2, y: cy, z: z0 + size / 2 }; P.upload(); if (!P.mesh.parent) ctx.scene.add(P.mesh); t.patch = P; t.H = t.l === 0 ? H : null; t.ready = true;
    };
    return { owner: t, pri: priOf(t), run(deadline) {
      while (row < w) { const z = z0 + (row - 2) * st; for (let i = 0; i < w; i++) { const q = row * w + i, s = samples[q] ?? (samples[q] = newSample()); hf.sample(x0 + (i - 2) * st, z, hint, s); H[q] = s.h; K[q] = s.sink; D[q] = Number.isNaN(s.d) ? 1e6 : Math.abs(s.d - CENTRE); } row++; if (row < w && performance.now() > deadline) return false; } finish(); return true; } };
  }
  const tileOf = (l: number, ix: number, iz: number): Tile => { const key = tkey(l, ix, iz); let t = tiles.get(key); if (!t) { t = { key, l, ix, iz, patch: null, ready: false, used: frame, dist: 0, H: null }; tiles.set(key, t); jobs.push(tileJobLazy(t)); } t.used = frame; return t; };
  // samples[] is shared scratch, so only one tile may be in progress at a time: the job is created when it starts
  const tileJobLazy = (t: Tile): Job => { let j: Job | null = null; return { owner: t, get pri() { return priOf(t); }, run: (d) => (j ??= tileJob(t)).run(d) }; };
  const rectDist = (l: number, ix: number, iz: number, x: number, z: number) => { const s = T0 * 2 ** l, dx = Math.max(ix * s - x, 0, x - (ix + 1) * s), dz = Math.max(iz * s - z, 0, z - (iz + 1) * s); return Math.hypot(dx, dz); };
  function visit(l: number, ix: number, iz: number, x: number, z: number) {
    const d = rectDist(l, ix, iz, x, z); if (l > 0 && d < ranges[l - 1] * 1.22) { let ok = true; for (let q = 0; q < 4; q++) { const c = tileOf(l - 1, ix * 2 + (q & 1), iz * 2 + (q >> 1)); c.dist = rectDist(l - 1, c.ix, c.iz, x, z); if (!c.ready) ok = false; } if (d < ranges[l - 1] && ok) { for (let q = 0; q < 4; q++) visit(l - 1, ix * 2 + (q & 1), iz * 2 + (q >> 1), x, z); return; } }
    const t = tileOf(l, ix, iz); t.dist = d; if (t.ready) next.add(t.patch!.mesh); else hole = true;
  }

  // ---------- railway ribbon ----------
  function segRows(k: 0 | 1 | 2, s0: number, s1: number): Float64Array { const step = [cfg.rowA, 12.5, 50][k], n = Math.max(1, Math.round((s1 - s0) / step)), r = new Float64Array(n + 1); for (let i = 0; i <= n; i++) r[i] = s0 + ((s1 - s0) * i) / n; for (const t of hf.tunnels) for (const [e, dir] of [[t.s0, 1], [t.s1, -1]] as const) if (e > s0 + step && e < s1 - step) { const i = clamp(Math.round((e - s0) / step), 1, n - 2); if (dir > 0) { r[i] = e - 0.02; r[i + 1] = e + 0.35; } else { r[i] = e - 0.35; r[i + 1] = e + 0.02; } } return r; }
  function segJob(g: Seg): Job {
    const cols = COLS[g.k], nc = cols.length, nr = g.rows.length, w = nc + 2, tot = nr + 2; let row = 0; let P: Patch; const X = new Float64Array(w * tot), Z = new Float64Array(w * tot), H = new Float32Array(w * tot), sm = scratch; const q = { x: 0, y: 0, z: 0 };
    const finish = () => {
      P = new Patch(nr * nc + 2 * nr, mats.ribbon); const c = (Math.floor(nr / 2) + 1) * w + Math.floor(nc / 2) + 1, cx = X[c], cy = H[c], cz = Z[c]; let lo = 1e9, hi = -1e9, rad = 0; g.H = new Float32Array(nr * nc);
      for (let j = 0; j < nr; j++) for (let i = 0; i < nc; i++) { const v = j * nc + i, a = (j + 1) * w + i + 1, y = H[a], s = sm[a]; g.H[v] = y; P.pos[v * 3] = X[a] - cx; P.pos[v * 3 + 1] = y - cy; P.pos[v * 3 + 2] = Z[a] - cz; P.m[v] = y - cy; lo = Math.min(lo, y); hi = Math.max(hi, y); rad = Math.max(rad, Math.hypot(X[a] - cx, Z[a] - cz));
        const ux = X[a + 1] - X[a - 1], uy = H[a + 1] - H[a - 1], uz = Z[a + 1] - Z[a - 1], tx = X[a + w] - X[a - w], ty = H[a + w] - H[a - w], tz = Z[a + w] - Z[a - w]; let nx = uy * tz - uz * ty, ny = uz * tx - ux * tz, nz = ux * ty - uy * tx; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; } if (!(ny > 1e-9)) ny = 1; const dc = Math.abs(cols[i]), hw = 6.5, toe = dc > hw && dc < hw + 1.2 ? 0.86 : 0.93; P.normal(P.nn, v, nx, ny, nz, toe); P.normal(P.n2, v, nx, ny, nz, s.form); P.cover(v, s); }
      for (let j = 0; j < nr; j++) { P.copy(nr * nc + j * 2, j * nc, 2.5); P.copy(nr * nc + j * 2 + 1, j * nc + nc - 1, 2.5); }
      const ix: number[] = []; for (let j = 0; j < nr - 1; j++) { const sa = g.rows[j], sb = g.rows[j + 1]; const portal = hf.tunnels.some((t) => (sa <= t.s0 && sb > t.s0) || (sa < t.s1 && sb >= t.s1)); for (let i = 0; i < nc - 1; i++) { const p = j * nc + i, u = p + 1, r = p + nc, t = r + 1; if (portal && Math.max(Math.abs(cols[i]), Math.abs(cols[i + 1])) < 6.2) continue; ix.push(p, u, r, u, t, r); } const L = nr * nc + j * 2, R = L + 1; ix.push(j * nc, (j + 1) * nc, L, (j + 1) * nc, L + 2, L, j * nc + nc - 1, R, (j + 1) * nc + nc - 1, (j + 1) * nc + nc - 1, R, R + 2); }
      P.geo.setIndex(nr * nc > 65000 ? new THREE.BufferAttribute(Uint32Array.from(ix), 1) : new THREE.BufferAttribute(Uint16Array.from(ix), 1)); P.geo.boundingSphere!.center.set(0, (lo + hi) / 2 - cy, 0); P.geo.boundingSphere!.radius = Math.hypot(rad, (hi - lo) / 2 + 3); P.mesh.userData.world = { x: cx, y: cy, z: cz }; P.mesh.name = 'terrain-bank'; P.upload(); ctx.scene.add(P.mesh); g.patch = P; g.ready = true;
    };
    return { owner: g, get pri() { return g.dist * 0.6 - 60; }, run(deadline) { while (row < tot) { const s = row === 0 ? g.rows[0] - (g.rows[1] - g.rows[0]) : row > nr ? g.rows[nr - 1] + (g.rows[nr - 1] - g.rows[nr - 2]) : g.rows[row - 1]; for (let i = 0; i < w; i++) { const dc = i === 0 ? cols[0] - 4 : i > nc ? cols[nc - 1] + 4 : cols[i - 1], a = row * w + i, d = CENTRE + dc; ctx.track.at(s, d, 0, q); X[a] = q.x; Z[a] = q.z; const o = sm[a] ?? (sm[a] = newSample()); hf.sample(q.x, q.z, s, o, s, d); H[a] = o.h; } row++; if (row < tot && performance.now() > deadline) return false; } finish(); return true; } };
  }
  const segOf = (k: 0 | 1 | 2, i: number): Seg => { const key = `${k}/${i}`; let g = segs.get(key); if (!g) { const s0 = i * SEG_LEN[k], s1 = Math.min(ctx.track.length, s0 + SEG_LEN[k]); g = { key, k, s0, s1, patch: null, ready: false, used: frame, dist: 0, rows: segRows(k, s0, s1), H: new Float32Array(0) }; segs.set(key, g); const h = g; let j: Job | null = null; jobs.push({ owner: h, get pri() { return h.dist * 0.6 - 60; }, run: (d) => (j ??= segJob(h)).run(d) }); } g.used = frame; return g; };
  function ribbon(s: number, h: number) {
    const a = Math.max(0, Math.floor((s - cfg.c) / BLOCK)), b = Math.min(Math.ceil(ctx.track.length / BLOCK) - 1, Math.floor((s + cfg.c) / BLOCK)); for (let q = a; q <= b; q++) { const s0 = q * BLOCK, d = Math.hypot(Math.max(s0 - s, 0, s - s0 - BLOCK), h * 1.4), want = d < cfg.a ? 0 : d < cfg.b ? 1 : 2, cur = blockState.get(q); const get = (k: 0 | 1 | 2) => { const l: Seg[] = [], m = BLOCK / SEG_LEN[k]; for (let i = 0; i < m; i++) if (s0 + i * SEG_LEN[k] < ctx.track.length - 1) { const g = segOf(k, q * m + i); g.dist = d; l.push(g); } return l; };
      if (d < cfg.a + 250 && want === 1) get(0); if (d < cfg.b + 300 && want === 2) get(1); const l = get(want); if (l.every((g) => g.ready)) { blockState.set(q, want); l.forEach((g) => next.add(g.patch!.mesh)); } else if (cur !== undefined && cur !== want) { const o = get(cur); o.forEach((g) => g.ready && next.add(g.patch!.mesh)); } else l.forEach((g) => (g.ready ? next.add(g.patch!.mesh) : g.dist < 260 && (hole = true))); }
  }

  /** Tunnel floors: the bank continues under the hill as a plain strip. */
  function buildFloors() { for (const t of hf.tunnels) { const n = Math.max(2, Math.ceil((t.s1 - t.s0) / 12) + 1), P = new Patch(n * 2, mats.ribbon), q = { x: 0, y: 0, z: 0 }, o = newSample(); o.form = 1; o.g[5] = 1; o.tint = [0.2, 0.17, 0.14]; const c = ctx.track.at((t.s0 + t.s1) / 2, CENTRE, 0, { x: 0, y: 0, z: 0 }), ix: number[] = []; for (let i = 0; i < n; i++) for (let k = 0; k < 2; k++) { const v = i * 2 + k; ctx.track.at(t.s0 - 0.5 + ((t.s1 - t.s0 + 1) * i) / (n - 1), CENTRE + (k ? 6 : -6), -FORMATION_DROP - 0.1, q); P.pos.set([q.x - c.x, q.y - c.y, q.z - c.z], v * 3); P.m[v] = q.y - c.y; P.normal(P.nn, v, 0, 1, 0, 0.45); P.normal(P.n2, v, 0, 1, 0, 1); P.cover(v, o); if (i && k) ix.push(v - 3, v - 2, v - 1, v - 2, v, v - 1); } P.geo.setIndex(ix); P.geo.boundingSphere!.radius = (t.s1 - t.s0) * 0.6 + 10; P.mesh.userData.world = c; P.mesh.name = 'terrain-tunnel-floor'; P.mesh.userData.s = [t.s0, t.s1]; floors.userData.list = [...((floors.userData.list as THREE.Mesh[]) ?? []), P.mesh]; ctx.scene.add(P.mesh); } }

  // ---------- queries ----------
  /** Building time this frame. It follows the clock, not the frame count, so slow phones fill the land as fast as quick ones; after a jump the first pictures wait a little for ground. */
  function share(): number { const now = performance.now(), gap = Math.min(900, now - last); last = now; if (riding()) return Math.min(hole ? 14 : 8, Math.max(2.6, gap * (jobs.length > 60 ? 0.24 : 0.12))); return hole ? clamp(gap * 0.5, 24, 260) : clamp(gap * (jobs.length > 60 ? 0.24 : 0.12), jobs.length > 120 ? 9 : 2.6, 160); }

  const loc = { s: 0, d: 0 };
  /** Height of the drawn triangles: the ribbon's own grid near the line, the finest tile next, the pure function beyond. */
  function heightAt(x: number, z: number, hint: number): number {
    const i = hf.nearIdx(x, z, hint); hf.sd(x, z, i, loc); const dc = loc.d - CENTRE, inside = Math.abs(dc) < RIBBON_W - 0.01 && loc.s >= 0 && loc.s < ctx.track.length - 0.01;
    if (inside) { if (Math.abs(dc) < 6 && hf.inTunnel(loc.s)) return hf.formation(loc.s); const g = segs.get(`0/${Math.floor(loc.s / 100)}`); if (g?.ready) { const R = g.rows, nr = R.length, C = COLS[0], nc = C.length; let j = clamp(Math.floor(((loc.s - g.s0) / (g.s1 - g.s0)) * (nr - 1)), 0, nr - 2); while (j > 0 && loc.s < R[j]) j--; while (j < nr - 2 && loc.s >= R[j + 1]) j++; let lo = 0, hi = nc - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (C[m] <= dc) lo = m; else hi = m; } const u = (dc - C[lo]) / (C[lo + 1] - C[lo]), v = (loc.s - R[j]) / (R[j + 1] - R[j]), H = g.H, p = H[j * nc + lo], q = H[j * nc + lo + 1], r = H[(j + 1) * nc + lo], t = H[(j + 1) * nc + lo + 1]; return u + v <= 1 ? p + (q - p) * u + (r - p) * v : t + (r - t) * (1 - u) + (q - t) * (1 - v); } }
    else { const ix = Math.floor(x / T0), iz = Math.floor(z / T0), t = tiles.get(tkey(0, ix, iz)); if (t?.ready && t.H) { const n = cfg.n, w = n + 5, st = T0 / n, fx = (x - ix * T0) / st, fz = (z - iz * T0) / st, a = Math.min(n - 1, Math.floor(fx)), b = Math.min(n - 1, Math.floor(fz)), u = fx - a, v = fz - b, q = (b + 2) * w + a + 2, H = t.H, p = H[q], p1 = H[q + 1], p2 = H[q + w], p3 = H[q + w + 1]; if ((a + b) & 1) return u + v <= 1 ? p + (p1 - p) * u + (p2 - p) * v : p3 + (p2 - p3) * (1 - u) + (p1 - p3) * (1 - v); return u > v ? p + (p1 - p) * u + (p3 - p1) * v : p + (p3 - p2) * u + (p2 - p) * v; } }
    return hf.sample(x, z, hint, smp).h;
  }

  function release(t: Tile) { if (t.patch) { t.patch.mesh.visible = false; if (freeT.length < 40) freeT.push(t.patch); else { t.patch.mesh.removeFromParent(); t.patch.geo.dispose(); } } tiles.delete(t.key); }
  function work(budget: number): boolean { if (!jobs.length) return true; const end = performance.now() + budget; while (jobs.length) { if (!cur) { let bi = 0, bp = Infinity; for (let i = 0; i < jobs.length; i++) { const o = jobs[i].owner; if (frame - o.used > 20) { if ('ix' in o) tiles.delete(o.key); else segs.delete(o.key); jobs.splice(i--, 1); continue; } const p = jobs[i].pri; if (p < bp) { bp = p; bi = i; } } if (!jobs.length) return true; cur = jobs[bi]; } if (!cur.run(end)) return false; jobs.splice(jobs.indexOf(cur), 1); cur = null; if (performance.now() > end) return !jobs.length; } return true; }
  let cur: Job | null = null;
  function select() { frame++; const o = ctx.origin, cam = ctx.camera.position, f = ctx.track.frameAt(ctx.visualS); let x = cam.x + o.x, z = cam.z + o.z; if (Math.hypot(x - f.x, z - f.z) > 3000) { x = f.x; z = f.z; } if (!busy && Math.hypot(x - fx, z - fz) < 1.5 && frame % 12) { mats.focus(ctx, fx, fz); return; } busy = jobs.length > 0; fx = x; fz = z; next.clear(); hole = false; const sz = T0 * 2 ** (LEVELS - 1); for (let j = Math.floor((z - cfg.far) / sz); j <= Math.floor((z + cfg.far) / sz); j++) for (let i = Math.floor((x - cfg.far) / sz); i <= Math.floor((x + cfg.far) / sz); i++) if (rectDist(LEVELS - 1, i, j, x, z) < cfg.far) visit(LEVELS - 1, i, j, x, z);
    const n = ctx.track.nearest(x, z, ctx.visualS, 1200); ribbon(clamp(n.s, ctx.visualS - 1500, ctx.visualS + 1500), Math.max(0, cam.y - (f.y - o.y) - 40)); for (const m of shown) if (!next.has(m)) m.visible = false; for (const m of next) m.visible = true; const t = shown; shown = next; next = t; mats.focus(ctx, x, z); for (const m of (floors.userData.list as THREE.Mesh[] | undefined) ?? []) { const [a, b] = m.userData.s as [number, number]; m.visible = ctx.visualS > a - 1500 && ctx.visualS < b + 1500; } }
  function evict() { if (tiles.size > shown.size * 1.7 + 60) for (const t of tiles.values()) if (t.ready && frame - t.used > 240) release(t); for (const g of segs.values()) if (g.ready && frame - g.used > 400) { g.patch!.mesh.removeFromParent(); g.patch!.geo.dispose(); segs.delete(g.key); } if (blockState.size > 400) blockState.clear(); }
  function configure() { cfg = TIER[ctx.quality.tier]; ranges = Array.from({ length: LEVELS }, (_, l) => T0 * 2 ** l * 3.1 * cfg.r); }
  /** Build what the first picture needs: the coarse land to the horizon and everything within about 300 m. The rest streams in. */
  async function fill() { const open = () => jobs.some((j) => j.pri < 300); for (let k = 0; k < 40 && !disposed; k++) { busy = true; select(); let done = false, i = 0; while (!(done = work(24) || !open()) && i++ < 4000) { await new Promise((r) => setTimeout(r)); } if (done) { busy = true; select(); if (!open()) break; } } }

  return {
    name: 'terrain',
    async init(c) {
      ctx = c; configure(); field = hf = new HeightField(c.route, c.track, await RealLand.load(c.route.trainNo)); setFieldContext((x, z) => hf.biomeId(x, z, ctx.visualS)); ctx.terrain = { heightAt }; mats = await createTerrainMaterials(c, ranges, (x, z) => hf.biomeId(x, z, ctx.visualS)); buildFloors(); const t0 = performance.now(); const f = c.track.frameAt(c.visualS); if (c.camera.position.lengthSq() < 1) c.camera.position.set(f.x - c.origin.x, 3, f.z - c.origin.z); await fill(); dbg = (window as never as Record<string, unknown>).__terrain = { hf, ms: Math.round(performance.now() - t0), tiles, segs, heightAt, fast: false, pending: () => jobs.length } as never;
    },
    update(c) { ctx = c; select(); if (limbo.length && !jobs.length) { for (const p of limbo) { p.mesh.removeFromParent(); p.geo.dispose(); } limbo.length = 0; } work(dbg?.fast ? 400 : share()); if (frame % 60 === 0) evict(); },
    setQuality(c) { const r = TIER[c.quality.tier]; if (r === cfg) return; /* the old land stays up until the new one is built */ for (const t of tiles.values()) if (t.patch) limbo.push(t.patch); tiles.clear(); for (const g of segs.values()) if (g.patch) limbo.push(g.patch); segs.clear(); blockState.clear(); freeT.forEach((p) => { p.mesh.removeFromParent(); p.geo.dispose(); }); freeT = []; jobs.length = 0; cur = null; indexCache.clear(); shown.clear(); configure(); mats.retune(c.quality.tier); busy = true; ranges.forEach((v, i) => ((mats.tile[i].userData.morph as { value: THREE.Vector2 }).value.set(v * 0.84, v * 0.98))); },
    dispose() { disposed = true; for (const t of tiles.values()) t.patch?.geo.dispose(); for (const g of segs.values()) g.patch?.geo.dispose(); mats?.dispose(); setFieldContext(null); if (field === hf) field = null; },
  };
}
