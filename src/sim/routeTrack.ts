import type { LatLon, RouteData, RouteTrack, TrackFrame } from '../core/contracts';
import { clamp, smooth } from '../core/rng';

const R = 6371008.8, D = Math.PI / 180;
/** Turns lat/lon/elevation samples into a smooth metric curve. x/z accumulate locally exact metres, so 1700 km stays true to scale. */
export function createRouteTrack(route: RouteData): RouteTrack {
  const p = route.points, n = p.length / 3, step = route.step, X = new Float64Array(n), Y = new Float64Array(n), Z = new Float64Array(n);
  Y[0] = p[2]; for (let i = 1; i < n; i++) { const la = p[i * 3], lo = p[i * 3 + 1], pa = p[i * 3 - 3], po = p[i * 3 - 2]; X[i] = X[i - 1] + Math.cos(((la + pa) / 2) * D) * R * (lo - po) * D; Z[i] = Z[i - 1] - R * (la - pa) * D; Y[i] = p[i * 3 + 2]; }
  const length = (n - 1) * step, h = (a: Float64Array, i: number) => a[i < 0 ? 0 : i >= n ? n - 1 : i];
  const cr = (a: Float64Array, i: number, t: number) => { const a0 = i > 0 ? a[i - 1] : 2 * a[0] - a[1], a1 = a[i], a2 = h(a, i + 1), a3 = i + 2 < n ? a[i + 2] : 2 * a[n - 1] - a[n - 2]; return a1 + 0.5 * t * (a2 - a0 + t * (2 * a0 - 5 * a1 + 4 * a2 - a3 + t * (3 * (a1 - a2) + a3 - a0))); };
  const dr = (a: Float64Array, i: number, t: number) => { const a0 = i > 0 ? a[i - 1] : 2 * a[0] - a[1], a1 = a[i], a2 = h(a, i + 1), a3 = i + 2 < n ? a[i + 2] : 2 * a[n - 1] - a[n - 2]; return 0.5 * (a2 - a0 + 2 * t * (2 * a0 - 5 * a1 + 4 * a2 - a3) + 3 * t * t * (3 * (a1 - a2) + a3 - a0)); };
  const dir = (s: number) => { const f = clamp(s, 0, length - 1e-6) / step, i = Math.floor(f), t = f - i, x = dr(X, i, t), z = dr(Z, i, t); return Math.atan2(-z, x); };
  function frameAt(s: number, o?: TrackFrame): TrackFrame {
    const f0 = o ?? ({} as TrackFrame), over = s < 0 ? s : s > length ? s - length : 0, f = clamp(s, 0, length - 1e-6) / step, i = Math.floor(f), t = f - i; let tx = dr(X, i, t), tz = dr(Z, i, t); const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    f0.s = s; f0.x = cr(X, i, t) + tx * over; f0.y = cr(Y, i, t); f0.z = cr(Z, i, t) + tz * over; f0.tx = tx; f0.tz = tz; f0.rx = -tz; f0.rz = tx; f0.grade = dr(Y, i, t) / step; f0.heading = Math.atan2(tx, -tz);
    let k = dir(s + 12) - dir(s - 12); if (k > Math.PI) k -= 2 * Math.PI; if (k < -Math.PI) k += 2 * Math.PI; f0.curvature = k / 24; return f0;
  }
  const tmp = {} as TrackFrame;
  const at: RouteTrack['at'] = (s, d, hh, out) => { frameAt(s, tmp); out.x = tmp.x + tmp.rx * d; out.y = tmp.y + hh; out.z = tmp.z + tmp.rz * d; return out; };
  function nearest(x: number, z: number, hint: number, range = 3000): { s: number; d: number } {
    const a = clamp(Math.floor((hint - range) / step), 0, n - 1), b = clamp(Math.ceil((hint + range) / step), 0, n - 1); let bi = a, bd = Infinity; for (let i = a; i <= b; i++) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < bd) { bd = q; bi = i; } }
    let s = bi * step; for (let k = 0; k < 4; k++) { frameAt(s, tmp); s = clamp(s + clamp((x - tmp.x) * tmp.tx + (z - tmp.z) * tmp.tz, -step, step), 0, length); } frameAt(s, tmp); const dd = (x - tmp.x) * tmp.rx + (z - tmp.z) * tmp.rz; return { s, d: Math.sign(dd || 1) * Math.hypot(x - tmp.x, z - tmp.z) };
  }
  const latLonAt = (s: number): LatLon => { const f = clamp(s, 0, length - 1e-6) / step, i = Math.floor(f), t = f - i; return { lat: p[i * 3] + (p[i * 3 + 3] - p[i * 3]) * t, lon: p[i * 3 + 1] + (p[i * 3 + 4] - p[i * 3 + 1]) * t }; };
  function biomeAt(s: number) { const b = route.biomes; let i = b.findIndex((q) => s < q.s1); if (i < 0) i = b.length - 1; const W = 1500; if (i > 0 && s - b[i].s0 < W) return { a: b[i - 1].id, b: b[i].id, mix: 0.5 + 0.5 * smooth(0, W, s - b[i].s0) }; if (i < b.length - 1 && b[i].s1 - s < W) return { a: b[i].id, b: b[i + 1].id, mix: 0.5 - 0.5 * smooth(0, W, b[i].s1 - s) }; return { a: b[i].id, b: b[i].id, mix: 0 }; }
  return { length, frameAt, at, nearest, latLonAt, biomeAt };
}
