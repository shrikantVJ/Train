/** Pure height and ground-cover function for the whole route. No three.js here: deterministic, hint-tolerant, continuous everywhere. */
import { stopS } from '../../core/stations';
import type { BiomeId, RouteData, RouteFeature, RouteTrack, TrackFrame } from '../../core/contracts';
import { clamp, hash2, smooth } from '../../core/rng';
import { BIOMES } from '../biomes';
import { newLand, type RealLand } from './realLand';
import { bodies, type WaterBody } from './waterShape';

/** Formation (top of the bank) sits this far below rail top; centre of the two-line formation is at d = CENTRE. */
export const FORMATION_DROP = 0.78, CENTRE = 2.65, HALF_FORMATION = 6.5, RIBBON_W = 60, STATION_HALF = 60;
export const GROUND_LAYERS = ['soil_red', 'soil_black', 'grass_dry', 'grass_green', 'paddy_mud', 'gravel', 'sand', 'asphalt'] as const;

export interface Sample {
  h: number; /** 1 inside the railway ribbon, 0 beyond it: grid tiles sink under the ribbon there */ sink: number; s: number; d: number; dist: number;
  field: number; rock: number; sand: number; wet: number; form: number; veg: number; tint: [number, number, number]; g: Float32Array;
}
export const newSample = (): Sample => ({ h: 0, sink: 0, s: 0, d: 0, dist: 0, field: 0, rock: 0, sand: 0, wet: 0, form: 0, veg: 0, tint: [1, 1, 1], g: new Float32Array(8) });

interface Bio { und: number; hill: number; thr: number; share: number; gran: number; bas: number; sst: number; lat: number; esc: number; near: number; far: number; rocky: number; field: number; veg: number; water: number; urban: number; tint: [number, number, number]; g: Float32Array; /** bare rock share */ bare: number }
const NUMS = ['und', 'hill', 'thr', 'share', 'gran', 'bas', 'sst', 'lat', 'esc', 'near', 'far', 'rocky', 'field', 'veg', 'water', 'urban', 'bare'] as const;
const ESC: Partial<Record<BiomeId, number>> = { ghats: 190, himalaya_foot: 240, konkan: 46, seshachalam: 34, assam: 20, kerala: 18 };
const hex = (c: string): [number, number, number] => { const n = parseInt(c.slice(1), 16), f = (v: number) => Math.pow(v / 255, 2.2); return [f(n >> 16), f((n >> 8) & 255), f(n & 255)]; };
function bioOf(id: BiomeId): Bio {
  const B = BIOMES[id], g = new Float32Array(8); let bare = 0; for (const [k, w] of Object.entries(B.ground)) { const i = (GROUND_LAYERS as readonly string[]).indexOf(k); if (i >= 0) g[i] += w; else bare += w; } const sh = clamp(B.hills.share, 0.004, 0.96), r = B.hills.rock, wild = sh > 0.55;
  return { und: B.undulation, hill: B.hills.height, share: sh, thr: 0.2 * Math.log((1 - sh) / sh), gran: r === 'granite' ? 1 : 0, bas: r === 'basalt' ? 1 : r === 'limestone' ? 0.7 : 0, sst: r === 'sandstone' ? 1 : 0, lat: r === 'laterite' ? 1 : r === 'limestone' ? 0.3 : 0, esc: ESC[id] ?? 0, near: wild ? 26 : sh > 0.3 ? 70 : 190, far: (wild ? 420 : sh > 0.3 ? 520 : 900) + B.hills.height * (wild ? 0.3 : 0.9), rocky: wild ? 1 : r === 'granite' || r === 'basalt' ? 0.35 : 0.15, field: B.field.share > 0 ? 1 : 0, veg: B.treeDensity, water: B.water, urban: id === 'urban' || id === 'mumbai_urban' ? 1 : 0, tint: hex(B.tint), g, bare };
}
const mixBio = (a: Bio, b: Bio, t: number): Bio => { const o = {} as Record<string, unknown>; for (const k of Object.keys(a) as (keyof Bio)[]) { const p = a[k], q = b[k]; o[k] = typeof p === 'number' ? p + ((q as number) - p) * t : Array.from(p as ArrayLike<number>, (v, i) => v + ((q as ArrayLike<number>)[i] - v) * t); } (o as unknown as Bio).g = Float32Array.from((o as unknown as Bio).g); return o as unknown as Bio; };

/** Gradient noise in about [-1, 1]. Value noise shows its square lattice on mountains; this does not. Octaves are rotated against each other. */
const GX = Float64Array.from({ length: 256 }, (_, i) => Math.cos((i / 256) * Math.PI * 2) * 1.55), GY = Float64Array.from({ length: 256 }, (_, i) => Math.sin((i / 256) * Math.PI * 2) * 1.55);
const ih = (x: number, y: number) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return (h ^ (h >>> 16)) & 255; };
export function noise2(x: number, y: number): number { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10), a = ih(xi, yi), b = ih(xi + 1, yi), c = ih(xi, yi + 1), d = ih(xi + 1, yi + 1), p = GX[a] * fx + GY[a] * fy, q = GX[b] * (fx - 1) + GY[b] * fy, r = GX[c] * fx + GY[c] * (fy - 1), t = GX[d] * (fx - 1) + GY[d] * (fy - 1), m = p + (q - p) * u; return m + (r + (t - r) * u - m) * v; }
export function fbm2(x: number, y: number, oct: number): number { let a = 1, s = 0, n = 0; for (let i = 0; i < oct; i++) { s += a * noise2(x, y); n += a; a *= 0.5; const t = (0.8 * x - 0.6 * y) * 2.03 + 17.3; y = (0.6 * x + 0.8 * y) * 2.03 - 9.1; x = t; } return (s / n) * 1.25; }

const ridge = (x: number, z: number, oct: number) => { let a = 0.56, s = 0, w = 1; for (let i = 0; i < oct; i++) { let n = 1 - Math.min(1, Math.abs(noise2(x, z)) * 1.15); n = n * n * w; w = clamp(n * 1.9, 0, 1); s += n * a; a *= 0.5; const t = (0.8 * x - 0.6 * z) * 2.07 + 31.7; z = (0.6 * x + 0.8 * z) * 2.07 - 13.3; x = t; } return s; };
const billow = (x: number, z: number) => { const n = Math.abs(noise2(x, z)); return Math.sqrt(1 - Math.min(1, n * 1.35)); };
const smax = (a: number, b: number, k: number) => { const h = clamp(0.5 + (0.5 * (a - b)) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h); };
const smin = (a: number, b: number, k: number) => -smax(-a, -b, k);
const num = (f: RouteFeature, k: string, d: number) => { const v = Number(f.params?.[k]); return Number.isFinite(v) ? v : d; };

const L = 128, ST = 100;
interface Hill { node: boolean; x: number; z: number; r: number; h: number; seed: number; tx: number; tz: number; el: number; side: number; shape: string; rock: string; lam: number }
interface Flat { s0: number; s1: number }
export class HeightField {
  readonly n: number; private X: Float64Array; private Z: Float64Array; private Y: Float64Array; private A: Float64Array; private bios: (Bio | undefined)[] = []; private macro = new Map<number, Float64Array>(); private coarse = new Map<number, Float64Array>(); private fr = {} as TrackFrame;
  readonly water: WaterBody[]; private hills: Hill[] = []; private flats: Flat[] = []; readonly tunnels: RouteFeature[]; readonly bridges: RouteFeature[]; private cuts: RouteFeature[]; private pondCells = new Map<number, WaterBody | null>(); private noPond = false;
  private byS: Map<number, { flats: Flat[]; tunnels: RouteFeature[]; bridges: RouteFeature[]; cuts: RouteFeature[]; river: boolean }> = new Map();
  /** Real height and cover under the point last given to relief(). */ private land = newLand();
  constructor(readonly route: RouteData, readonly track: RouteTrack, private real: RealLand | null = null) {
    const n = (this.n = Math.floor(track.length / ST) + 1); this.X = new Float64Array(n); this.Z = new Float64Array(n); this.Y = new Float64Array(n); this.A = new Float64Array(n).fill(NaN); for (let i = 0; i < n; i++) { const f = track.frameAt(i * ST, this.fr); this.X[i] = f.x; this.Z[i] = f.z; this.Y[i] = f.y; }
    this.water = bodies(route, track); const F = route.features; this.tunnels = F.filter((f) => f.type === 'tunnel' && f.s1 - f.s0 > 20); this.bridges = F.filter((f) => f.type === 'bridge' && f.s1 - f.s0 >= 8); this.cuts = F.filter((f) => f.type === 'cutting' || f.type === 'embankment');
    // a mapped river without its own bridge still needs an opening
    for (const w of this.water) if (w.feature?.type === 'river' && !this.bridges.some((b) => b.s0 < w.s1 && b.s1 > w.s0)) this.bridges.push({ type: 'bridge', s0: w.s0 - 12, s1: w.s1 + 12, side: 0, approx: true });
    for (const f of F) if (f.type === 'hill') { const mid = (f.s0 + f.s1) / 2, p = track.frameAt(mid, this.fr), side = f.side || 1, h = num(f, 'height', 120), r = Math.max(h * 1.05, num(f, 'radius', clamp((f.s1 - f.s0) / 2, h * 1.5, 9000))), shape = String(f.params?.shape ?? 'dome'), d = Math.max(Math.abs(f.d ?? 0), Math.min(r, 700) * 0.55 + 60) * side; this.hills.push({ node: !!f.params?.node, x: p.x + p.rx * d, z: p.z + p.rz * d, r, h, seed: (mid / 10) | 0, tx: p.tx, tz: p.tz, el: clamp(r / Math.max(200, Math.abs(d) * 0.8), shape === 'ridge' ? 2.6 : 1, 4.5), side, shape, rock: String(f.params?.rock ?? 'granite'), lam: clamp(r * 0.75, 260, 1700) }); }
    const seen: number[] = []; const add = (s: number, len: number) => { if (seen.some((q) => Math.abs(q - s) < 200)) return; seen.push(s); this.flats.push({ s0: s - len / 2 - 90, s1: s + len / 2 + 90 }); };
    for (const p of route.passing) add(p.s, route.stations[p.code]?.platformLen ?? 420); for (const st of route.stops) if (!route.passing.some((p) => p.code === st.code)) add(stopS(route, st), route.stations[st.code]?.platformLen ?? 600);
  }
  private near100(i: number) { let e = this.byS.get(i); if (e) return e; const s = i * ST, hit = <T extends { s0: number; s1: number }>(a: T[], m: number) => a.filter((f) => f.s0 - m < s + ST && f.s1 + m > s); e = { flats: hit(this.flats, 260), tunnels: hit(this.tunnels, 420), bridges: hit(this.bridges, 200), cuts: hit(this.cuts, 200), river: this.water.some((w) => w.feature?.type === 'river' && w.s0 - 400 < s && w.s1 + 400 > s) }; if (this.byS.size > 4000) this.byS.clear(); this.byS.set(i, e); return e; }
  private pure = new Map<BiomeId, Bio>(); private mixed = [0, 1].map(() => mixBio(bioOf('ghats'), bioOf('konkan'), 0.5)); private mi = 0;
  private pureBio(id: BiomeId) { let b = this.pure.get(id); if (!b) this.pure.set(id, (b = bioOf(id))); return b; }
  private bioAt(i: number): Bio { let b = this.bios[i]; if (!b) { const m = this.track.biomeAt(i * ST), A = this.pureBio(m.a); b = this.bios[i] = m.mix <= 0 || m.a === m.b ? A : mixBio(A, this.pureBio(m.b), m.mix); } return b; }
  /** Biome numbers at a chainage, linear between 100 m marks so nothing steps. The result is scratch: use it before the next-but-one call. */
  bio(s: number): Bio { const f = clamp(s / ST, 0, this.n - 1.001), i = Math.floor(f), a = this.bioAt(i), b = this.bioAt(i + 1); if (a === b) return a; const o = this.mixed[(this.mi ^= 1)], t = f - i; for (const k of NUMS) (o[k] as number) = (a[k] as number) + ((b[k] as number) - (a[k] as number)) * t; for (let k = 0; k < 3; k++) o.tint[k] = a.tint[k] + (b.tint[k] - a.tint[k]) * t; for (let k = 0; k < 8; k++) o.g[k] = a.g[k] + (b.g[k] - a.g[k]) * t; return o; }
  biomeId(x: number, z: number, hint: number): BiomeId { const i = this.nearIdx(x, z, hint), m = this.track.biomeAt(clamp(i * ST + 900 * noise2(x / 2300, z / 2300), 0, this.track.length)); return hash2(Math.round(x / 97), Math.round(z / 89)) < m.mix ? m.b : m.a; }
  private bi = 0;
  nearIdx(x: number, z: number, hint: number): number {
    const X = this.X, Z = this.Z, n = this.n, c = clamp(Math.round(hint / ST), 0, n - 1), a = Math.max(0, c - 300), b = Math.min(n - 1, c + 300); let bd = Infinity, bi = c; for (let i = a; i <= b; i += 8) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < bd) { bd = q; bi = i; } }
    const a2 = Math.max(0, bi - 9), b2 = Math.min(n - 1, bi + 9); for (let i = a2; i <= b2; i++) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < bd) { bd = q; bi = i; } } this.bi = bi; return bi;
  }
  /** Distance to the centreline polyline using the index from nearIdx. */
  private lineDist(x: number, z: number, i: number) { let best = Infinity; for (let k = Math.max(0, i - 1); k <= Math.min(this.n - 2, i); k++) { const ax = this.X[k], az = this.Z[k], dx = this.X[k + 1] - ax, dz = this.Z[k + 1] - az, t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1); best = Math.min(best, Math.hypot(x - ax - dx * t, z - az - dz * t)); } return best; }
  /** Exact chainage and offset close to the line. */
  sd(x: number, z: number, i: number, o: { s: number; d: number }) { let s = i * ST; const f = this.fr, len = this.track.length; for (let k = 0; k < 4; k++) { this.track.frameAt(s, f); const e = (x - f.x) * f.tx + (z - f.z) * f.tz; s = clamp(s + clamp(e / (1 - f.curvature * ((x - f.x) * f.rx + (z - f.z) * f.rz) || 1), -ST, ST), 0, len); if (Math.abs(e) < 0.002) break; } this.track.frameAt(s, f); o.s = s; o.d = (x - f.x) * f.rx + (z - f.z) * f.rz; return o; }
  /** Relief that is tied to the line: subtracted at the rails so the ground meets them, rising and falling away from them. Real height where it is
   * known, sharpened with ridges, benches and boulders that a 450 m grid cannot hold; invented relief elsewhere. `ref` is rail level, used past the strip. */
  private relief(x: number, z: number, b: Bio, lat: number, lon: number, ref: number, dist: number): number {
    const D = this.land; if (this.real) this.real.at(lat, lon, D); const c = D.cov; let r = b.und * 1.9 * fbm2(x / 1250, z / 1250, 3) * (1 - 0.6 * Math.min(1, b.esc / 200)) * (1 - 0.72 * c);
    if (b.esc > 1 && c < 1) { const wx = x + 420 * noise2(x / 1700, z / 1700), wz = z + 420 * noise2(x / 1700 + 9, z / 1700 - 4); r += (1 - c) * b.esc * (1.25 * fbm2(wx / 2600, wz / 2600, 2) + 0.75 * (ridge(wx / 1500, wz / 1500, 3) - 0.5)); }
    if (c <= 0) return this.real ? r + ref : r; let h = D.h; this.steep = 0; this.crest = 0; const st = smooth(0.035, 0.3, D.slope) * smooth(8, 45, D.prom) * (0.12 + 0.88 * smooth(60, 460, dist)) * (dist > 0 ? 1 : 0);
    if (st > 0.004) { const wx = x + 130 * noise2(x / 640, z / 640), wz = z + 130 * noise2(x / 640 + 5.2, z / 640 - 3.1), rg = ridge(wx / 980, wz / 980, 5), gl = ridge(wx / 310 + 3, wz / 310, 3); this.steep = st; this.crest = rg; h += st * Math.min(105, 12 + D.prom * 0.32) * (1.35 * (rg - 0.44) - 0.32 * (1 - gl));
      if (b.bas > 0.01) { const T = 44, t = h / T + 0.3 * noise2(x / 900, z / 900) + 0.06 * noise2(x / 130, z / 130), fl = Math.floor(t), ft = t - fl; h += b.bas * 0.8 * st * T * (smooth(0.5, 0.94, ft) * 0.84 + ft * 0.16 - ft); }
      if (b.sst > 0.01) { const T = 62, t = h / T + 0.3 * noise2(x / 700, z / 700), fl = Math.floor(t), ft = t - fl; h += b.sst * 0.55 * st * T * (smooth(0.45, 0.96, ft) - ft); }
      if (b.gran > 0.01) h += b.gran * st * (10 * billow(x / 34, z / 34) + 3.6 * billow(x / 12 + 3, z / 12) - 9); }
    return r + c * h + (1 - c) * ref;
  }
  private steep = 0; private crest = 0;
  private node(i: number, j: number, hint: number, C: number): Float64Array {
    const map = C === L ? this.macro : this.coarse, key = i * 4194304 + j; let m = map.get(key); if (m) return m; const x = i * C, z = j * C, k = this.nearIdx(x, z, hint), dm = this.lineDist(x, z, k), step = dm > 1600 ? 4 : dm > 500 ? 2 : 1, reach = dm * 1.8 + 3500, W = Math.min(420, Math.ceil((reach / ST) * 1.6)), a = 95 * 95; let sw = 0, sy = 0, ss = 0, s2 = 0;
    // the taper follows distance, not index, so nothing jumps where the nearest point switches across a bend
    for (let q = Math.max(0, k - W); q < Math.min(this.n, k + W); q++) { if (step > 1 && q % step) continue; const e2 = (this.X[q] - x) ** 2 + (this.Z[q] - z) ** 2; if (e2 >= reach * reach) continue; const d2 = e2 + a, t = 1 - e2 / (reach * reach), w2 = (t * t) / (d2 * d2) * 1e9, w = (w2 / d2) * 1e6; let A = this.A[q]; if (A !== A) { const ll = this.track.latLonAt(q * ST); A = this.A[q] = this.relief(this.X[q], this.Z[q], this.bio(q * ST), ll.lat, ll.lon, this.Y[q], 0); } sw += w; sy += w * (this.Y[q] - A); s2 += w2; ss += w2 * q * ST; }
    const ll = this.track.latLonAt(k * ST), KM = 111195.08; m = new Float64Array([sy / sw, ss / s2, ll.lat - (z - this.Z[k]) / KM, ll.lon + (x - this.X[k]) / (KM * Math.cos((ll.lat - (z - this.Z[k]) / KM / 2) * 0.0174533))]); if (map.size > 60000) map.clear(); map.set(key, m); return m;
  }
  private wu = new Float64Array(4); private wv = new Float64Array(4); private mBase = 0; private mS = 0; private mLat = 0; private mLon = 0;
  /** Smooth rail level (minus anchored relief) and smooth chainage: a 128 m lattice near the line, 1 km far away, blended between. */
  private macroAt(x: number, z: number, hint: number, dist: number) { const t = smooth(1900, 3300, dist); if (t < 1) this.lattice(x, z, hint, L); if (t > 0) { const b = this.mBase, s = this.mS, la = this.mLat, lo = this.mLon; this.lattice(x, z, hint, 1024); if (t < 1) { this.mBase = b + (this.mBase - b) * t; this.mS = s + (this.mS - s) * t; this.mLat = la + (this.mLat - la) * t; this.mLon = lo + (this.mLon - lo) * t; } } }
  private lattice(x: number, z: number, hint: number, C: number) {
    const fx = x / C, fz = z / C, i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j; let b = 0, s = 0, la = 0, lo = 0; const wu = this.wu, wv = this.wv, bs = (t: number, o: Float64Array) => { const t2 = t * t, t3 = t2 * t, r = 1 - t; o[0] = (r * r * r) / 6; o[1] = (3 * t3 - 6 * t2 + 4) / 6; o[2] = (-3 * t3 + 3 * t2 + 3 * t + 1) / 6; o[3] = t3 / 6; }; bs(u, wu); bs(v, wv);
    for (let q = 0; q < 4; q++) for (let p = 0; p < 4; p++) { const m = this.node(i + p - 1, j + q - 1, hint, C), w = wu[p] * wv[q]; b += m[0] * w; s += m[1] * w; la += m[2] * w; lo += m[3] * w; } this.mBase = b; this.mS = s; this.mLat = la; this.mLon = lo;
  }
  private rockiness = 0; private hillK = 0;
  private hillAt(x: number, z: number, b: Bio, dist: number): number {
    this.rockiness = 0; this.hillK = 0; const c = this.land.cov; if (c > 0) { const k = this.steep; this.hillK = k * c; this.rockiness = c * clamp(k * (0.3 + 0.8 * this.crest) * (0.55 + 0.5 * b.rocky + 0.35 * b.gran), 0, 1); if (c > 0.999) return 0; } const F = smooth(b.near, b.far, dist) * (1 - c); if (F <= 0) return 0; const sq = 1 - 0.45 * b.sst, wx = (x + 300 * noise2(x / 820, z / 820)) * sq, wz = z + 300 * noise2(x / 820 + 5.2, z / 820 - 3.1), m = fbm2(wx / 2700 + 7.7, wz / 2700 - 2.2, 3); const e = smooth(b.thr - 0.03, b.thr + 0.36, m); if (e <= 0) return 0;
    const r = ridge(wx / 1150, wz / 1150, 5); let h = 0;
    if (b.gran > 0.01) { const eg = 1 - Math.pow(1 - e, 2.1); h += b.gran * (b.hill * eg * (0.5 + 0.55 * r) + eg * (9 * billow(x / 31, z / 31) + 3.4 * billow(x / 12 + 3, z / 12))); }
    if (b.sst > 0.01) { const h0 = b.hill * e * (0.42 + 0.8 * r), T = 58, t = h0 / T + 0.25 * noise2(x / 500, z / 500), ft = t - Math.floor(t); h += b.sst * (h0 * 0.62 + 0.38 * T * (Math.floor(t) + smooth(0.45, 1, ft))); }
    if (b.bas > 0.01) { const h0 = b.hill * e * (0.36 + 0.86 * r), T = clamp(b.hill / 9, 9, 52), t = h0 / T + 0.35 * noise2(x / 640, z / 640), fl = Math.floor(t), ft = t - fl; h += b.bas * (h0 * 0.38 + 0.62 * T * (fl + smooth(0.62, 0.98, ft) * 0.86 + ft * 0.14)); }
    if (b.lat > 0.01) h += b.lat * b.hill * e * (0.62 + 0.4 * r);
    const gully = ridge(wx / 330 + 3, wz / 330, 3), k = e * F; h *= 1 - 0.3 * (1 - gully) * Math.min(1, 4 * e * (1 - e) + 0.25); h = Math.max(0, h) * F; this.hillK = Math.max(this.hillK, k); this.rockiness = Math.max(this.rockiness, clamp(k * (0.35 + 0.75 * r) * (0.5 + 0.5 * b.rocky + 0.35 * b.gran), 0, 1)); return h;
  }
  /** Named hills from the route data: height, radius, rock and shape (dome, ridge, range, escarpment, mesa, cone, spire, cliff, twin). */
  private featureHills(x: number, z: number, dist: number): number {
    let h = 0; for (const q of this.hNear) {
      const known = this.land.cov * (q.node ? 0 : smooth(500, 1100, q.r)); if (known > 0.99) continue; const dx = x - q.x, dz = z - q.z, R = q.r * 1.6; if (Math.abs(dx) > R || Math.abs(dz) > R) continue; let a = dx * q.tx + dz * q.tz; const b = (-dx * q.tz + dz * q.tx) * q.el * q.side; if (q.shape === 'twin') a = Math.abs(a) * 1.5 - q.r * 0.62; const wob = 0.24 * noise2(x / (q.lam * 0.9) + q.seed, z / (q.lam * 0.9)) + 0.16 * noise2(x / (q.r * 0.6) - q.seed, z / (q.r * 0.6)), r = (Math.hypot(a, b) / q.r) * (1 + wob); if (r > 1.3) continue;
      const rg = ridge(x / q.lam + q.seed, z / q.lam, 5); let e = 1 - smooth(0.04, 1.25, r), k: number; const S = q.shape;
      if (S === 'mesa') k = 0.42 * e + 0.58 * smooth(0.42, 0.58, e + 0.12 * (rg - 0.5)); else if (S === 'escarpment') { const f = smooth(-0.95, -0.55, b / q.r + 0.25 * (rg - 0.5)); k = Math.pow(e, 0.45) * (0.25 + 0.75 * f) * (0.66 + 0.4 * rg); } else if (S === 'cone') k = Math.pow(e, 1.5) * (0.85 + 0.25 * rg); else if (S === 'spire') k = 0.72 * Math.pow(e, 1.3) * (0.6 + 0.5 * rg) + 0.42 * smooth(0.86, 0.97, e); else if (S === 'cliff') k = 0.5 * e + 0.5 * smooth(0.5, 0.62, e + 0.1 * (rg - 0.5)); else if (S === 'range' || S === 'ridge') k = Math.pow(e, 0.8) * (0.42 + 0.78 * rg); else k = 1 - Math.pow(1 - e, 1.9); if (S === 'dome') k *= 0.72 + 0.36 * rg;
      let v = q.h * k; if (q.rock !== 'granite') { const T = q.rock === 'basalt' ? clamp(q.h / 9, 14, 52) : 70, t = v / T + 0.3 * noise2(x / 700, z / 700), fl = Math.floor(t), mixT = q.rock === 'basalt' ? 0.6 : 0.34; v = v * (1 - mixT) + mixT * T * (fl + smooth(0.6, 0.98, t - fl)); } else v += e * (8 * billow(x / 29, z / 29) + 3 * billow(x / 11, z / 11)) * Math.min(1, q.h / 90);
      v = Math.max(0, v) * (1 - 0.2 * (1 - ridge(x / 310 + 3, z / 310, 3)) * e) * smooth(16, 50 + q.h * 0.75, dist); v = Math.max(0, v * (1 - known) - this.land.cov * this.land.prom); if (v > h) h = v; const c = clamp(v / (q.h * 0.4), 0, 1); this.hillK = Math.max(this.hillK, c); this.rockiness = Math.max(this.rockiness, c * (0.3 + 0.7 * rg) * (q.rock === 'granite' ? 1.05 : 0.9));
    } return h;
  }
  /** Small ponds and village tanks: at most one per 1.3 km cell, share by biome.water. */
  private pond(ci: number, cj: number, hint: number): WaterBody | null {
    const key = ci * 1048576 + cj; let p = this.pondCells.get(key); if (p !== undefined) return p; p = null; const C = 1300, r0 = hash2(ci, cj * 3 + 1); const x = (ci + 0.2 + 0.6 * hash2(ci + 5, cj)) * C, z = (cj + 0.2 + 0.6 * hash2(ci, cj + 9)) * C, i = this.nearIdx(x, z, hint), b = this.bio(i * ST), dist = this.lineDist(x, z, i);
    if (r0 < b.water * 1.15 && b.esc < 100 && dist > 95 && !this.water.some((w) => Math.hypot(w.x - x, w.z - z) < w.radius + 200 && w.sd(x, z) > -160)) { const R = Math.min(dist - 60, 26 + 60 * hash2(ci + 2, cj + 2)); this.noPond = true; const t = newSample(); this.sample(x, z, i * ST, t); this.noPond = false; if (this.hillK < 0.05) { const level = t.h - 1.0, el = 0.6 + 0.8 * hash2(ci, cj + 77), sq = hash2(ci + 9, cj) < 0.4; const sd = (px: number, pz: number) => { const dx = (px - x) * el, dz = (pz - z) / el; const q = sq ? Math.max(Math.abs(dx), Math.abs(dz)) + 0.15 * Math.min(Math.abs(dx), Math.abs(dz)) : Math.hypot(dx, dz); return R * (1 + 0.16 * noise2(px / 30, pz / 30)) - q; }; p = { kind: 'pond', level, dry: false, x, z, radius: R * 1.9, s0: i * ST, s1: i * ST, sd, channel: sd }; } }
    this.pondCells.set(key, p); return p;
  }
  pondsNear(x: number, z: number, r: number, hint: number): WaterBody[] { const o: WaterBody[] = [], C = 1300; for (let j = Math.floor((z - r) / C); j <= Math.floor((z + r) / C); j++) for (let i = Math.floor((x - r) / C); i <= Math.floor((x + r) / C); i++) { const p = this.pond(i, j, hint); if (p && Math.hypot(p.x - x, p.z - z) < r) o.push(p); } return o; }

  private at0 = -1e9; private wNear: WaterBody[] = []; private hNear: Hill[] = [];
  /** Only the water and hills within about 30 km of the train are worth testing. */
  private gather(hint: number) { if (Math.abs(hint - this.at0) < 1500) return; this.at0 = hint; const f = this.track.frameAt(clamp(hint, 0, this.track.length), this.fr), x = f.x, z = f.z; this.wNear = this.water.filter((w) => Math.hypot(w.x - x, w.z - z) < w.radius + 31000); this.hNear = this.hills.filter((w) => Math.hypot(w.x - x, w.z - z) < w.r * 2 + 31000); }
  private q = { s: 0, d: 0 };
  /** Everything about the ground at a world point. Pass s/d when already known (ribbon) to skip the search. */
  sample(x: number, z: number, hint: number, o: Sample, ks?: number, kd?: number): Sample {
    this.gather(hint);
    const i = ks === undefined ? this.nearIdx(x, z, hint) : clamp(Math.round(ks / ST), 0, this.n - 1), dist0 = ks === undefined ? this.lineDist(x, z, i) : Math.abs(kd!); let s = i * ST, d = dist0; const close = dist0 < 420; if (ks !== undefined) { s = ks; d = kd!; this.track.frameAt(s, this.fr); } else if (close) { this.sd(x, z, i, this.q); s = this.q.s; d = this.q.d; }
    const Yt = close ? this.fr.y : 0, dist = close ? Math.abs(d) : dist0; this.macroAt(x, z, hint, dist); const b = this.bio(this.mS + (dist > 200 ? 700 * noise2(x / 2100, z / 2100) * smooth(200, 1500, dist) : 0)), lit = this.relief(x, z, b, this.mLat, this.mLon, this.real ? this.railAt(this.mS) : 0, dist + 1), hill = this.hillAt(x, z, b, dist), D = this.land;
    let nat = this.mBase - 1.75 + lit + hill + 0.5 * fbm2(x / 55, z / 55, 2) * (1 + b.rocky) + (dist < 900 ? 0.1 * noise2(x / 7, z / 7) : 0); if (this.hNear.length) nat += this.featureHills(x, z, dist);
    this.small(x, z, b, dist); nat += this.smallH;
    const hk = this.hillK; let rock = this.rockiness + b.bare * 0.45 * smooth(0.05, 0.5, noise2(x / 60, z / 60) + b.bare * 0.6), form = 0, sand = 0, wet = 0, field = b.field * (1 - this.smallNoField) * (1 - smooth(0.03, 0.12, hk)) * (1 - smooth(60, 200, b.esc) * 0.8 * (1 - D.cov)); if (D.cov > 0) { const e2 = 0.34 * noise2(x / 210, z / 210) + 0.16 * noise2(x / 63, z / 63); field *= 1 - D.cov * (1 - smooth(0.3, 0.5, D.crop + e2)); rock = Math.max(rock, D.cov * D.bare * 0.35); } const gully = this.smallGully; sand = gully * 0.8; rock = Math.max(rock, this.smallRock); const dc = Math.abs(d - CENTRE);
    const e = close ? this.near100(clamp(Math.floor(s / ST), 0, this.n - 1)) : null; let tunnel = false, inBridge = 0, st = 0;
    if (e) {
      const wild = Math.min(1, b.esc / 150 + b.rocky * 0.5), tw = 1 - 0.46 * D.cov, w = 1 - smooth(34, 330 * tw, dist); nat += (1 - smooth(50, 400 * tw, dist)) * noise2(s / 700 + 3, d > 0 ? 1.5 : 1.9) * Math.min(6, 1.25 + b.und * 0.16);
      for (const f of e.cuts) { const m = smooth(0, 60, Math.min(s - f.s0, f.s1 - s)) * (1 - smooth(50, 260, dist)); if (m > 0) nat = nat * (1 - m) + (Yt + (f.type === 'cutting' ? num(f, 'depth', 6) : -num(f, 'height', 5)) + noise2(s / 60, d / 60) * 0.6) * m; }
      const lo = -(5 + 11 * wild), hi = 5.5 + 13 * wild, df = nat - Yt, cl = df < lo ? lo - 3 * (1 - Math.exp((df - lo) / 8)) : df > hi ? hi + 3 * (1 - Math.exp((hi - df) / 8)) : df; nat = Yt + df + (cl - df) * w;
      for (const f of e.flats) st = Math.max(st, smooth(0, 240, Math.min(s - f.s0 + 240, f.s1 + 240 - s))); if (st > 0) { const k = st * (1 - smooth(66, 300, dist)); nat += (Yt - 1.5 + 0.15 * noise2(x / 23, z / 23) - nat) * k; }
      for (const f of e.bridges) { const u = Math.min(s - f.s0, f.s1 - s); if (u > -45 - dist * 0.35) { const len = f.s1 - f.s0, deep = num(f, 'height', e.river ? 5.5 : len > 110 ? clamp(len * 0.11, 14, 34) : 6.2), away = Math.max(0, dc - 9), k = smooth(0, Math.min(len * 0.48 + away * 0.6, deep * 1.5 + away * 0.8), u + (e.river ? 6 : 0) + away * 0.35 + 14 * smooth(6, 70, away) * noise2(x / 38, z / 38)) * (1 - smooth(60, 420 * tw, dist)), floor = Yt - deep - noise2(x / 40, z / 40) + clamp(nat - Yt, -60, 60) * 0.55 * smooth(5, 60, away); nat = Math.min(nat, nat + (floor - nat) * k); if (u > 0) inBridge = Math.max(inBridge, u); } }
      for (const f of e.tunnels) { const u = Math.min(s - f.s0, f.s1 - s), len = f.s1 - f.s0; if (u > 0) tunnel = true; const cov = u > 0 ? 11.5 + Math.min(len * 0.16, 85) * smooth(0, Math.min(len * 0.5, 260), u) : 11.5 + u * 0.13; if (cov > 0) nat += (smax(nat, Yt + cov * (1 - 0.7 * smooth(40, 300, dist)) + 1.5 * noise2(x / 19, z / 19), 3) - nat) * (1 - smooth(110 * tw, 415 * tw, dist + 40 * tw * noise2(x / 90, z / 90))) * smooth(-88, -14, u); rock = Math.max(rock, 0.5 * smooth(-60, 0, u) * (1 - smooth(50, 300, dist))); }
    }
    // water: beds, sand bars and banks
    const water = (W: WaterBody) => { const dx = x - W.x, dz = z - W.z; if (Math.abs(dx) > W.radius + 420 || Math.abs(dz) > W.radius + 420) return; const q = W.sd(x, z), B = W.kind === 'pond' ? 26 : 420; if (q < -B) return; const out = -q; let on = nat;
      const fl = W.level + 0.55 + Math.min(Math.max(0, out) * 0.09, 1.9), fade = 1 - smooth(B * 0.4, B, out); on += (Math.max(nat, fl) - nat) * fade; const cap = W.level + 0.7 + Math.max(0, out) * (W.kind === 'pond' ? 0.5 : 0.34); if (on > cap) on = cap; let bed: number; if (W.dry) { const ch = W.channel(x, z), bar = W.level + 0.32 + 0.34 * (1 + noise2(x / 33, z / 33)) + 0.08 * noise2(x / 6, z / 6); bed = bar + (W.level - 0.25 - clamp(ch * 0.08, 0, 0.9) - bar) * smooth(-3.5, 2, ch); wet = Math.max(wet, smooth(-7, 0, ch) * smooth(-2, 1, q)); } else bed = W.level - 0.2 - Math.min(q * 0.07, 2.4);
      const k = smooth(-2.6, W.dry ? 3 : 2.2, q); nat = on + (bed - on) * k; if (W.kind !== 'pond') sand = Math.max(sand, smooth(-9, 1.5, q) * (W.dry ? 1 : W.kind === 'river' ? 0.7 : 0.35)); wet = Math.max(wet, W.dry ? 0 : smooth(-4.5, 0.5, q)); field *= smooth(5, 15, out); rock *= smooth(2, 25, out); };
    for (const W of this.wNear) water(W); if (!this.noPond && b.water > 0.02) { const C = 1300, ci = Math.floor(x / C), cj = Math.floor(z / C); const P = this.pond(ci, cj, hint); if (P) water(P); }
    let h = nat;
    if (e && dc < 130 && !tunnel) {
      const hw = HALF_FORMATION + (STATION_HALF - HALF_FORMATION) * st, F = Yt - FORMATION_DROP - 0.018 * Math.min(dc, 7), over = Math.max(0, dc - hw), q = inBridge > 0 ? Math.hypot(over, inBridge * 1.35) : over, rockCut = clamp(b.rocky * 0.8 + b.esc / 400, 0, 1), rough = (0.16 + 0.5 * rockCut) * noise2(s / 5.5, d / 3.5) * smooth(0, 2.5, over), bank = F - q * 0.5 + rough * 0.6;
      const cutting = nat > F && inBridge <= 0, trench = cutting ? smooth(0.1, 0.7, nat - F) * 0.55 * (1 - st) * Math.max(0, 1 - Math.abs(dc - hw - 1.05) / 0.95) : 0, wall = F + Math.max(0, dc - hw - 2.1) * (0.85 + 1.5 * rockCut) + rough * 2;
      if (inBridge > 0) h = q < 60 ? smax(nat, bank, 0.5) : nat; else if (q <= 0) h = F; else { h = smax(nat, bank, Math.min(0.7, 0.2 + over * 0.3)); h = nat > F ? Math.min(smin(h, wall, Math.min(1.1, 0.05 + over * 0.2)), Math.max(nat, F)) - trench : h; if (dc < hw + 0.8 && nat > F) h = Math.min(h, F + 0.02); }
      const hb = F - nat; /* side drain at the toe of the bank, half silted */ if (hb > 0.25 && inBridge <= 0) { const t = (dc - hw - 2 * hb - 2.4 - 0.7 * noise2(s / 37, d > 0 ? 3.1 : 8.4)) / 1.15, k = Math.exp(-t * t) * (1 - st) * (0.55 + 0.45 * noise2(s / 90, 5.5)); h -= 0.55 * k; wet = Math.max(wet, k * smooth(0.1, 0.4, b.water) * 0.8); } if (hb > 0.7 && st < 0.02 && inBridge <= 0 && !e.river) { const side = d > CENTRE ? 1 : 0, g = smooth(0.02, 0.3, noise2(s / 170 + side * 40, side * 7.7)), u = dc - (hw + 2 * hb + 5.5), ww = 9 + 4 * noise2(s / 45, 3.3 + side); if (g > 0 && u > -2 && u < ww + 3) { const p = g * smooth(0, 3.4, u) * (1 - smooth(ww - 3.4, ww, u)) * (0.95 + 0.4 * noise2(s / 31, 8)); h -= p * 1.15; wet = Math.max(wet, p * smooth(0.12, 0.5, b.water) * 0.9); sand *= 1 - p; } }
      form = inBridge > 0 ? 1 - smooth(0, 2, q) : 1 - smooth(hw + 0.1, hw + (st > 0 ? 6 : 1.1), dc); if (nat > F + 0.4 && over > 1.6) rock = Math.max(rock, rockCut * smooth(1.6, 3.2, over) * smooth(0, 1, nat - h + 0.35) * smooth(1.8, 5.5, nat - F)); if (st > 0) form *= 1 - st * 0.8 * smooth(13, 30, dc + 7 * noise2(x / 14, z / 14)); field *= smooth(17 + 2 * Math.max(0, hb), 22 + 2 * Math.max(0, hb), dc) * (1 - st * (1 - smooth(80, 130, dc)));
    } else if (e && tunnel) field = 0;
    const dRib = close ? dc : dist; o.sink = 1 - smooth(RIBBON_W - 7, RIBBON_W - 1, dRib); o.h = h; o.s = s; o.d = close ? d : NaN; o.dist = dist; o.field = clamp(field, 0, 1); o.rock = clamp(rock, 0, 1); o.sand = sand; o.wet = wet; o.form = form; o.veg = clamp((0.25 + 1.1 * this.smallNoField * (1 - this.smallRock) + hk * 1.2 * (1 - 0.35 * D.cov)) * b.veg + D.cov * D.tree * 0.55, 0, 1) * (1 - form); o.tint = b.tint; o.g.set(b.g); return o;
  }
  private smallH = 0; private smallNoField = 0; private smallGully = 0; private smallRock = 0;
  /** Relief too small for the 450 m height data, placed by noise and so artistic: gentle rolls, dry stream beds (nullahs) lined with scrub, and bare granite knolls where the rock is granite. */
  private small(x: number, z: number, b: Bio, dist: number) {
    this.smallH = this.smallNoField = this.smallGully = this.smallRock = 0; if (dist < 55 || b.urban > 0.5) return; const away = smooth(55, 260, dist); let h = Math.min(3.2, 0.5 + b.und * 0.2) * fbm2(x / 330 + 4.1, z / 330, 2) * away;
    if (b.und > 2.4 && dist < 4200) { const n = noise2(x / 820 + 31.7, z / 820) + 0.3 * noise2(x / 210, z / 210 - 8.8), w = Math.abs(n) * 610, on = smooth(-0.05, 0.12, noise2(x / 2900 - 6.1, z / 2900 + 2.7)) * smooth(55, 130, dist); if (w < 46 && on > 0.01) { const wide = 5 + 5 * (1 + noise2(x / 400, z / 400)), k = on * (1 - smooth(wide * 0.45, wide * 1.7, w)), depth = Math.min(3, 1 + b.und * 0.16); h -= depth * k; this.smallGully = on * (1 - smooth(wide * 0.3, wide * 0.8, w)); this.smallNoField = on * (1 - smooth(wide * 1.6, wide * 1.6 + 12, w)); } }
    if (b.gran > 0.3 && dist > 150 && dist < 5200) { const C = 1150, i = Math.floor(x / C), j = Math.floor(z / C), q = hash2(i * 7 + 3, j * 5 - 11); if (q < 0.10 + 1.1 * b.share) { const R = 45 + 120 * hash2(i + 61, j) ** 1.5, px = (i + 0.25 + 0.5 * hash2(i, j + 19)) * C, pz = (j + 0.25 + 0.5 * hash2(i - 23, j)) * C, el = 0.7 + 0.7 * hash2(i, j - 5), dx = (x - px) * el, dz = (z - pz) / el, r = (Math.hypot(dx, dz) / R) * (1 + 0.3 * noise2(x / 60, z / 60)); if (r < 1.25) { const e = 1 - smooth(0.05, 1.15, r), up = b.gran * smooth(150, 300, dist); h += up * R * (0.13 + 0.16 * q / (0.1 + 1.1 * b.share)) * (1 - (1 - e) ** 1.7) * (0.72 + 0.4 * billow(x / 38, z / 38)) + up * e * (3.2 * billow(x / 13 + 2, z / 13) - 1.6); this.smallRock = up * smooth(0.18, 0.55, e + 0.25 * noise2(x / 24, z / 24)); this.smallNoField = Math.max(this.smallNoField, up * smooth(0.02, 0.12, e)); } } }
    this.smallH = h;
  }
  private railAt(s: number) { const f = clamp(s / ST, 0, this.n - 1.001), i = Math.floor(f); return this.Y[i] + (this.Y[i + 1] - this.Y[i]) * (f - i); }
  /** Level of the bank top at a chainage; used inside tunnels where the ground surface is far above. */
  formation(s: number) { return this.track.frameAt(s, this.fr).y - FORMATION_DROP; }
  inTunnel(s: number) { for (const f of this.tunnels) if (s > f.s0 && s < f.s1) return true; return false; }
}
