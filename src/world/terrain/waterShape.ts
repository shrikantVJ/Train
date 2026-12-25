/**
 * Shapes of rivers and lakes shared by terrain (carves the bed) and water (draws the surface).
 * bodies(route, track) is pure and cached per route. For each body:
 *   level     world y of still water. Terrain guarantees ground below `level` inside (deeper to the middle) and at least 0.5 m above it outside.
 *   sd(x, z)  approximate metres INSIDE the water edge (positive in water, negative on land). For dry rivers this is the edge of the sand bed.
 *   channel(x, z) for dry rivers: metres inside a running braid (negative on the sand bars, which stand 0.3-0.9 m above level).
 *   A simple water mesh: any plane at `level` a little wider than the shape; the terrain cuts the shoreline.
 * Small ponds need ground height, so they come from the terrain system: pondsNear() in ./index.
 */
import type { RouteData, RouteFeature, RouteTrack } from '../../core/contracts';
import { clamp, hash2, noise2, smooth } from '../../core/rng';

export interface WaterBody {
  kind: 'river' | 'lake' | 'pond'; feature?: RouteFeature; level: number; dry: boolean; x: number; z: number; /** bounding radius */ radius: number; s0: number; s1: number;
  sd(x: number, z: number): number; channel(x: number, z: number): number;
  /** rivers: point on the centreline `a` metres from the bridge along the river (positive to the right of travel) and the half width there */
  centre?(a: number, out: { x: number; z: number; half: number }): { x: number; z: number; half: number };
}
export const RIVER_REACH = 5200;
const num = (f: RouteFeature, k: string, d: number) => { const v = Number(f.params?.[k]); return Number.isFinite(v) ? v : d; };

/** The one rule for water height, relative to rail level over the feature. */
export function waterLevelFor(f: RouteFeature, track: RouteTrack, route?: RouteData): number {
  if (f.params?.level !== undefined) return num(f, 'level', 0); let y = Infinity; for (let i = 0; i <= 8; i++) y = Math.min(y, track.frameAt(f.s0 + ((f.s1 - f.s0) * i) / 8).y);
  const br = route?.features.find((b) => b.type === 'bridge' && b.s0 < f.s1 && b.s1 > f.s0), pier = br ? num(br, 'pierHeightM', 0) : 0;
  return f.type === 'lake' ? y - num(f, 'drop', 3.4) : y - num(f, 'clearance', pier ? pier + 1.8 : clamp(5.5 + (f.s1 - f.s0) * 0.008, 6, 11));
}
function river(f: RouteFeature, track: RouteTrack, route: RouteData): WaterBody {
  const mid = (f.s0 + f.s1) / 2, F = track.frameAt(mid), seed = Math.round(mid / 10), half0 = Math.max(5, (f.s1 - f.s0) / 2 - 6), skew = (hash2(seed, 3) - 0.5) * 0.7, c = Math.cos(skew), s = Math.sin(skew), ax = F.rx * c + F.tx * s, az = F.rz * c + F.tz * s, bx = -az, bz = ax, level = waterLevelFor(f, track, route);
  const amp = clamp(half0 * 1.5, 45, 300), lam = clamp(half0 * 13, 520, 4200), ph = hash2(seed, 7) * 6.28, dry = f.params?.dry !== undefined ? !!Number(f.params.dry) || f.params.dry === 'true' : false, half1 = half0 * c;
  const off = (a: number) => { const k = smooth(30 + half0 * 0.4, 500 + half0, Math.abs(a)); return k * amp * (Math.sin(a / lam * 6.28 + ph) - Math.sin(ph) * Math.exp(-Math.abs(a) / 900) + 0.45 * Math.sin(a / lam * 14.1 + ph * 2.3)); };
  const half = (a: number) => half1 * (1 + smooth(60, 600, Math.abs(a)) * 0.38 * noise2(a / (lam * 0.35) + seed, 4.5)) * (1 - smooth(RIVER_REACH - 900, RIVER_REACH, Math.abs(a)));
  const sd = (x: number, z: number) => { const dx = x - F.x, dz = z - F.z, a = dx * ax + dz * az; if (Math.abs(a) > RIVER_REACH) return -999; const b = dx * bx + dz * bz - off(a), h = half(a); return h - Math.abs(b) * 0.93 + 0.06 * half1 * noise2(x / 37, z / 37) * smooth(20, 80, Math.abs(a)); };
  const channel = (x: number, z: number) => { const dx = x - F.x, dz = z - F.z, a = dx * ax + dz * az, b = dx * bx + dz * bz - off(a), h = half(a); if (!dry) return h - Math.abs(b); let m = -999; const n = half0 > 110 ? 3 : half0 > 35 ? 2 : 1; for (let i = 0; i < n; i++) { const cb = h * 0.72 * Math.sin(a / (h * 3.1 + 60) + i * 2.3 + ph) * (n > 1 ? 1 : 0.5), cw = Math.max(2.2, h * 0.1 * (1 + 0.6 * noise2(a / 90 + i * 9, seed))) ; m = Math.max(m, cw - Math.abs(b - cb) * 0.8); } return Math.min(m, h - Math.abs(b)); };
  return { kind: 'river', feature: f, level, dry, x: F.x, z: F.z, radius: RIVER_REACH, s0: f.s0, s1: f.s1, sd, channel, centre: (a, o) => { const q = off(a); o.x = F.x + ax * a + bx * q; o.z = F.z + az * a + bz * q; o.half = half(a); return o; } };
}
function lake(f: RouteFeature, track: RouteTrack): WaterBody {
  const mid = (f.s0 + f.s1) / 2, F = track.frameAt(mid), L = Math.max(60, (f.s1 - f.s0) / 2), W = clamp(num(f, 'width', f.params?.areaHa ? (num(f, 'areaHa', 20) * 1e4) / (1.57 * L) : L), 60, 5200) / 2, side = f.side || (hash2(mid | 0, 5) > 0.5 ? 1 : -1), dc = Math.max(Math.abs(f.d ?? 0), W * 1.18 + 34), cx = F.x + F.rx * dc * side, cz = F.z + F.rz * dc * side, level = waterLevelFor(f, track), sx = (mid / 100) | 0;
  const sd = (x: number, z: number) => { const dx = x - cx, dz = z - cz, a = (dx * F.tx + dz * F.tz) / L, b = (dx * F.rx + dz * F.rz) / W, r = Math.hypot(a, b); if (r > 2.5) return -999; const w = 1 + 0.2 * noise2(a * 1.7 + sx, b * 1.7) + 0.09 * noise2(a * 5 + sx, b * 5 + 3); return (1 - r * w) * Math.min(W, L) * 0.95; };
  return { kind: 'lake', feature: f, level, dry: false, x: cx, z: cz, radius: Math.max(L, W) * 1.35, s0: f.s0, s1: f.s1, sd, channel: sd };
}
/** A river that keeps company with the line for some kilometres (type lake with params.river): a winding band at a steady offset. */
function besideRiver(f: RouteFeature, track: RouteTrack): WaterBody {
  const half0 = num(f, 'width', 150) / 2, side = f.side || 1, d = Math.max(Math.abs(f.d ?? 0), half0 * 1.5 + 70), n = Math.max(3, Math.ceil((f.s1 - f.s0) / 300) + 1), P: [number, number][] = [], q = { x: 0, y: 0, z: 0 }, seed = (f.s0 / 50) | 0, level = waterLevelFor(f, track), dry = !!Number(f.params?.dry ?? 0); let cx = 0, cz = 0;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), s = f.s0 + (f.s1 - f.s0) * t, out = d + Math.min(d * 0.45, half0 * 2.4 + 90) * noise2(i * 0.33 + seed, 2.5) + (1 - smooth(0, 0.22, Math.min(t, 1 - t))) * 900; track.at(s, side * out, 0, q); P.push([q.x, q.z]); cx += q.x / n; cz += q.z / n; }
  let R = 0; for (const p of P) R = Math.max(R, Math.hypot(p[0] - cx, p[1] - cz)); const bank = { a: 0, b: 0 };
  const loc = (x: number, z: number) => { let best = Infinity, L = 0; for (let i = 0; i < n - 1; i++) { const [ax, az] = P[i], dx = P[i + 1][0] - ax, dz = P[i + 1][1] - az, len = Math.hypot(dx, dz) || 1, t = clamp(((x - ax) * dx + (z - az) * dz) / (len * len), 0, 1), e = Math.hypot(x - ax - dx * t, z - az - dz * t); if (e < best) { best = e; bank.a = L + t * len; bank.b = Math.sign((x - ax) * dz - (z - az) * dx) * e; } L += len; } return best; };
  const half = (a: number) => half0 * (1 + 0.3 * noise2(a / 330 + seed, 1.5)) * smooth(-40, 500, Math.min(a, (n - 1) * 300 - a));
  const sd = (x: number, z: number) => { const e = loc(x, z); return e > half0 * 1.6 + 460 ? -999 : half(bank.a) - e + half0 * 0.05 * noise2(x / 35, z / 35); };
  const channel = (x: number, z: number) => { const e = loc(x, z), h = half(bank.a), a = bank.a; if (!dry) return h - e; let m = -999; for (let i = 0; i < 3; i++) m = Math.max(m, Math.max(2.5, h * 0.09) - Math.abs(bank.b - h * 0.72 * Math.sin(a / (h * 3 + 70) + i * 2.2)) * 0.8); return Math.min(m, h - e); };
  return { kind: 'river', feature: f, level, dry, x: cx, z: cz, radius: R + half0 * 1.5, s0: f.s0, s1: f.s1, sd, channel };
}
const cache = new WeakMap<RouteData, WaterBody[]>();
/** All mapped rivers and lakes along the route, in route order. */
export function bodies(route: RouteData, track: RouteTrack): WaterBody[] {
  let b = cache.get(route); if (!b) cache.set(route, (b = route.features.filter((f) => f.type === 'river' || f.type === 'lake').map((f) => (f.type === 'river' ? river(f, track, route) : Number(f.params?.river) ? besideRiver(f, track) : lake(f, track))).sort((p, q) => p.s0 - q.s0))); return b;
}
