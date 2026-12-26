import type { Coach, RouteData, RouteTrack } from '../core/contracts';
import { dimsOf } from '../world/train/consist';
import { clamp, hash2 } from '../core/rng';
import type { Limits } from './profile';

const R = 6371008.8, D = Math.PI / 180;
/** Real length of each make (LHB 24.0 m, ICF 22.3 m, suburban 21.3 m, engines their own), the same numbers the 3D train is drawn with. */
const lengthOf = (c: Coach) => dimsOf(c).length;
export const rakeLength = (l: readonly Coach[]): number => l.reduce((n, c) => n + lengthOf(c), 0);
export function trainLength(route: RouteData): number { return rakeLength(route.consist.coaches) || 300; }
/** Distance from the front of the train to the middle of a coach, for turning a phone's position into the train's. */
export function coachOffset(route: RouteData, index: number): number { let l = 0; const c = route.consist.coaches; for (let i = 0; i < Math.min(index, c.length); i++) l += lengthOf(c[i]); return l + (c[index] ? lengthOf(c[index]) : 24) / 2; }

/** Chainage of a place, searched between two chainages. `off` is the distance from the line in metres. */
export function projectLatLon(route: RouteData, track: RouteTrack, lat: number, lon: number, from = 0, to = track.length, near?: number): { s: number; off: number } {
  const p = route.points, st = route.step, n = p.length / 3, a = clamp(Math.floor(from / st), 0, n - 1), b = clamp(Math.ceil(to / st), a, n - 1), kx = Math.cos(lat * D) * R * D, ky = R * D; let bi = a, best = Infinity;
  for (let i = a; i <= b; i++) { const dx = (p[i * 3 + 1] - lon) * kx, dy = (p[i * 3] - lat) * ky; let q = dx * dx + dy * dy; if (near !== undefined) { const m = (i * st - near) * 0.01; q += m * m; } if (q < best) { best = q; bi = i; } }
  const g = track.latLonAt(bi * st), f = track.frameAt(bi * st), r = track.nearest(f.x + (lon - g.lon) * kx, f.z - (lat - g.lat) * ky, bi * st, st * 3); return { s: clamp(r.s, from, to), off: Math.abs(r.d) };
}

/** Halts in route coordinates with clean, always increasing times. Seconds count from 00:00 IST on the run's start date. */
export interface Halts { count: number; /** station centre */ centre: Float64Array; /** where the FRONT of the train stands, so the train is centred on the platform */ s: Float64Array; arr: Float64Array; dep: Float64Array }
export const MIN_LEG_TIME = 40;

export function buildHalts(route: RouteData, track: RouteTrack): Halts {
  const S = route.stops, n = S.length, centre = new Float64Array(n), s = new Float64Array(n), arr = new Float64Array(n), dep = new Float64Array(n), L = track.length, km0 = S[0].km, kmT = Math.max(1, S[n - 1].km - km0), half = trainLength(route) / 2;
  const named = new Map<string, number>(); for (const q of route.passing) if (!named.has(q.code)) named.set(q.code, q.s);
  let prev = 0;
  for (let i = 0; i < n; i++) {
    const want = ((S[i].km - km0) / kmT) * L, win = Math.max(25000, L * 0.06); let q = projectLatLon(route, track, S[i].lat, S[i].lon, clamp(want - win, prev, L), clamp(want + win, prev, L), want);
    if (q.off > 3000) { const g = projectLatLon(route, track, S[i].lat, S[i].lon, prev, L); if (g.off < q.off) q = g; if (q.off > 8000) q = { s: clamp(want, prev, L), off: 0 }; }
    const m = named.get(S[i].code); centre[i] = m !== undefined && Math.abs(m - q.s) < 2000 && m >= prev ? m : q.s; prev = centre[i];
  }
  for (let i = 0; i < n; i++) s[i] = clamp(centre[i] + half, i ? s[i - 1] : 0, L);
  let t = -Infinity;
  for (let i = 0; i < n; i++) { let a = S[i].arr ?? S[i].dep ?? t / 60 + 1, d = S[i].dep ?? S[i].arr ?? a; while (a * 60 < t) a += 1440; while (d < a) d += 1440; if (i && a * 60 < t + MIN_LEG_TIME) a = (t + MIN_LEG_TIME) / 60; if (d < a) d = a; arr[i] = a * 60; dep[i] = d * 60; t = dep[i]; }
  arr[0] = dep[0]; dep[n - 1] = arr[n - 1]; return { count: n, centre, s, arr, dep };
}

/** Line speed limits from curve radius (Indian broad-gauge rule V = 4.35 sqrt(R - 67) km/h) and the ghats. Estimated from our geometry, not from the working timetable. */
export function buildLimits(route: RouteData, track: RouteTrack, vmax: number): Limits {
  const G = 100, n = Math.max(1, Math.floor(track.length / G)), head = new Float64Array(n + 1), lim = new Float64Array(n), f = track.frameAt(0); for (let i = 0; i <= n; i++) head[i] = track.frameAt(i * G, f).heading;
  const ghats = route.biomes.filter((b) => b.id === 'ghats');
  for (let i = 0; i < n; i++) { let k = head[Math.min(n, i + 1)] - head[Math.max(0, i - 1)]; k = Math.abs(Math.atan2(Math.sin(k), Math.cos(k))) / (G * (i ? 2 : 1)); const r = 1 / Math.max(k, 1e-6); let v = r > 3000 ? 999 : Math.max(45, Math.floor((4.35 * Math.sqrt(Math.max(1, r - 67))) / 5) * 5); for (const g of ghats) if (i * G >= g.s0 && i * G < g.s1) v = Math.min(v, 60); lim[i] = Math.min(vmax, v / 3.6); }
  // A limit holds a little before and after its curve, then equal neighbours merge. Pace changes every 5 km.
  const from: number[] = [], out: number[] = [], pace: number[] = []; for (let i = 0; i < n; i++) { const v = Math.min(lim[i], lim[Math.max(0, i - 1)], lim[Math.min(n - 1, i + 1)]), w = 0.86 + 0.26 * hash2(Math.floor((i * G) / 5000), 2210), k = out.length - 1; if (k < 0 || out[k] !== v || pace[k] !== w) { from.push(i * G); out.push(v); pace.push(w); } } return { from: Float64Array.from(from), limit: Float64Array.from(out), pace: Float64Array.from(pace) };
}
