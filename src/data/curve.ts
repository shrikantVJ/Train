/** Turns a station-to-station rail polyline into an even, railway-smooth centreline with a gentle height profile. */
import { D2R } from './network';
const R = 6371008.8;
export interface Curve { lat: Float64Array; lon: Float64Array; n: number; step: number }
/** Vertices where the train truly turns back: within 1 km of a halt, and 1.2 km before and after it the line is in the same place. Shorter double-backs are yard stubs. */
function reversals(p: number[], halts?: number[]): Set<number> {
  if (!halts?.length) return new Set(); const n = p.length / 2, D = new Float64Array(n), out = new Set<number>(), gap = (a: number[], b: number[]) => 111195 * Math.hypot(a[0] - b[0], (a[1] - b[1]) * Math.cos(a[0] * D2R)), v = (i: number) => [p[i * 2], p[i * 2 + 1]]; for (let i = 1; i < n; i++) D[i] = D[i - 1] + gap(v(i), v(i - 1));
  const at = (d: number, from: number) => { let i = from; while (i > 0 && D[i] > d) i--; while (i < n - 2 && D[i + 1] < d) i++; const t = Math.min(1, Math.max(0, (d - D[i]) / (D[i + 1] - D[i] || 1))); return [p[i * 2] + (p[i * 2 + 2] - p[i * 2]) * t, p[i * 2 + 1] + (p[i * 2 + 3] - p[i * 2 + 1]) * t]; };
  let last = -1, lastD = -1e9, best = Infinity;
  for (let i = 1; i < n - 1; i++) { if (D[i] < 1200 || D[n - 1] - D[i] < 1200) continue; const g = gap(at(D[i] - 1200, i), at(D[i] + 1200, i)); if (g > 500 || !halts.some((h) => Math.abs(D[h] - D[i]) < 1000)) continue; const k = gap(at(D[i] - 300, i), at(D[i] + 300, i)) + g * 0.1; if (D[i] - lastD < 1500) { if (k < best) { out.delete(last); out.add((last = i)); lastD = D[i]; best = k; } } else { out.add((last = i)); lastD = D[i]; best = k; } }
  return out;
}
/** drop doubled-back stubs that appear where two hops meet on different yard tracks */
export function clean(p: number[], halts?: number[]): number[] {
  const o: number[] = [], fix: boolean[] = [], ends = reversals(p, halts);
  const seg = (i: number, j: number) => { const k = Math.cos(o[i] * D2R); return [(o[j + 1] - o[i + 1]) * k * 111195, (o[j] - o[i]) * 111195]; };
  for (let i = 0; i < p.length; i += 2) {
    o.push(p[i], p[i + 1]); fix.push(ends.has(i / 2));
    for (;;) { const m = o.length; if (m < 4) break; const b = seg(m - 4, m - 2), lb = Math.hypot(b[0], b[1]); if (lb < 1.5) { o.length = m - 2; const f = fix.pop()!; fix[fix.length - 1] ||= f; break; } if (m < 6 || fix[fix.length - 2]) break; const a = seg(m - 6, m - 4), la = Math.hypot(a[0], a[1]); if ((a[0] * b[0] + a[1] * b[1]) / (la * lb || 1) < -0.25 && Math.min(la, lb) < 700) { const x = o[m - 2], y = o[m - 1]; o.length = m - 4; o.push(x, y); fix.splice(fix.length - 2, 1); } else break; }
  }
  return o;
}
/** Where a train really changes ends at a station the line doubles back. A rider cannot follow a hairpin, so it becomes a balloon loop past the platform (artistic). */
export function loops(p: number[]): number[] {
  const o: number[] = [], Q = 330, n = p.length / 2;
  for (let i = 0; i < n; i++) {
    const la = p[i * 2], lo = p[i * 2 + 1]; o.push(la, lo); if (i === 0 || i === n - 1) continue; const k = Math.cos(la * D2R), ax = (lo - p[i * 2 - 1]) * k, ay = la - p[i * 2 - 2], bx = (p[i * 2 + 3] - lo) * k, by = p[i * 2 + 2] - la, A = Math.hypot(ax, ay), B = Math.hypot(bx, by); if ((ax * bx + ay * by) / (A * B || 1) > -0.45) continue;
    const ux = ax / A, uy = ay / A, put = (x: number, y: number) => o.push(la + (x * uy + y * ux) / 111195, lo + (x * ux - y * uy) / 111195 / k), S3 = Math.sqrt(3) * Q;
    for (let a = 10; a <= 60; a += 10) put(Q * Math.sin(a * D2R), Q * (1 - Math.cos(a * D2R))); for (let a = 140; a >= -140; a -= 10) put(S3 + Q * Math.cos(a * D2R), Q * Math.sin(a * D2R)); for (let a = 60; a >= 10; a -= 10) put(Q * Math.sin(a * D2R), -Q * (1 - Math.cos(a * D2R))); o.push(la, lo);
  }
  return o;
}
function resample(x: Float64Array, y: Float64Array, ds: number): [Float64Array, Float64Array] {
  const n = x.length; let L = 0; for (let i = 1; i < n; i++) L += Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]); const m = Math.max(2, Math.floor(L / ds) + 1), X = new Float64Array(m), Y = new Float64Array(m); let i = 1, d = 0, l = Math.hypot(x[1] - x[0], y[1] - y[0]);
  for (let k = 0; k < m; k++) { const s = k * ds; while (s > d + l && i < n - 1) { d += l; i++; l = Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]); } const t = l ? (s - d) / l : 0; X[k] = x[i - 1] + (x[i] - x[i - 1]) * t; Y[k] = y[i - 1] + (y[i] - y[i - 1]) * t; }
  return [X, Y];
}
/** like stepping a pair of dividers along the line: every chord is exactly ds */
function dividers(x: Float64Array, y: Float64Array, ds: number): [Float64Array, Float64Array] {
  const X = [x[0]], Y = [y[0]]; let px = x[0], py = y[0];
  for (let i = 1, t0 = 0; i < x.length; ) { const ax = x[i - 1], ay = y[i - 1], dx = x[i] - ax, dy = y[i] - ay, fx = ax - px, fy = ay - py, a = dx * dx + dy * dy, b = 2 * (fx * dx + fy * dy), c = fx * fx + fy * fy - ds * ds, D = b * b - 4 * a * c, t = a > 0 && D >= 0 ? (-b + Math.sqrt(D)) / (2 * a) : 2; if (t <= 1 + 1e-9 && t > t0) { px = ax + dx * t; py = ay + dy * t; X.push(px); Y.push(py); t0 = t; } else { i++; t0 = -1e-6; } } // the slack catches a step that ends exactly on a vertex; without it the walk never finds its way out again
  return [Float64Array.from(X), Float64Array.from(Y)];
}
export function gauss(a: Float64Array, sg: number, mask?: Float64Array): Float64Array {
  const n = a.length, k = Math.ceil(sg * 3), w = new Float64Array(k + 1); let t = 0; for (let i = 0; i <= k; i++) { w[i] = Math.exp(-0.5 * (i / sg) ** 2); t += i ? 2 * w[i] : w[i]; } const o = new Float64Array(n);
  for (let i = 0; i < n; i++) { if (mask && !(mask[i] > 0)) { o[i] = a[i]; continue; } let v = a[i] * w[0]; for (let j = 1; j <= k; j++) v += w[j] * ((i - j < 0 ? 2 * a[0] - a[Math.min(n - 1, j - i)] : a[i - j]) + (i + j >= n ? 2 * a[n - 1] - a[Math.max(0, 2 * n - 2 - i - j)] : a[i + j])); v /= t; o[i] = mask ? a[i] + (v - a[i]) * Math.min(1, mask[i]) : v; }
  return o;
}
/** a double-back spread over a few yard vertices becomes a single sharp turn, so loops() can see it */
export function sharpen(p: number[]): number[] {
  const n = p.length / 2, D = new Float64Array(n), k = (i: number) => Math.cos(p[i * 2] * D2R), gap = (i: number, j: number) => 111195 * Math.hypot(p[i * 2] - p[j * 2], (p[i * 2 + 1] - p[j * 2 + 1]) * k(i)); for (let i = 1; i < n; i++) D[i] = D[i - 1] + gap(i, i - 1);
  const pos = (d: number): [number, number] => { let a = 0, b = n - 1; if (d <= 0) return [p[0], p[1]]; if (d >= D[b]) return [p[b * 2], p[b * 2 + 1]]; while (b - a > 1) { const m = (a + b) >> 1; if (D[m] <= d) a = m; else b = m; } const t = (d - D[a]) / (D[b] - D[a] || 1); return [p[a * 2] + (p[b * 2] - p[a * 2]) * t, p[a * 2 + 1] + (p[b * 2 + 1] - p[a * 2 + 1]) * t]; };
  const cut: [number, number, number][] = []; for (let i = 1; i < n - 1; i++) { if (D[i] < 450 || D[n - 1] - D[i] < 450) continue; const a = pos(D[i] - 400), b = pos(D[i] + 400), g = 111195 * Math.hypot(a[0] - b[0], (a[1] - b[1]) * k(i)); if (g < 420) { const c = cut[cut.length - 1]; if (c && D[i] - c[1] < 900) { if (g < c[2]) cut[cut.length - 1] = [i, D[i], g]; } else cut.push([i, D[i], g]); } }
  if (!cut.length) return p; const o: number[] = []; for (let i = 0; i < n; i++) { const c = cut.find((q) => Math.abs(D[i] - q[1]) < 300); if (!c) o.push(p[i * 2], p[i * 2 + 1]); else if (c[0] === i) { const a = pos(D[i] - 300), b = pos(D[i] + 300); o.push(...a, p[i * 2], p[i * 2 + 1], ...b); } } return o;
}
export function toCurve(pts: number[], step: number, lead: number, tail: number, minR: number, halts?: number[]): Curve {
  const p = loops(sharpen(clean(pts, halts))), m = p.length / 2; let x: Float64Array = new Float64Array(m + 2), y: Float64Array = new Float64Array(m + 2); // local metres, same metric as RouteTrack; y north
  for (let i = 1; i < m; i++) { x[i + 1] = x[i] + Math.cos(((p[i * 2] + p[i * 2 - 2]) / 2) * D2R) * R * (p[i * 2 + 1] - p[i * 2 - 1]) * D2R; y[i + 1] = y[i] + R * (p[i * 2] - p[i * 2 - 2]) * D2R; }
  const ext = (i: number, j: number, k: number, d: number) => { const l = Math.hypot(x[i] - x[j], y[i] - y[j]) || 1; x[k] = x[i] + ((x[i] - x[j]) / l) * d; y[k] = y[i] + ((y[i] - y[j]) / l) * d; }; ext(1, Math.min(m, 2), 0, lead); ext(m, Math.max(1, m - 1), m + 1, tail);
  const lat0 = p[0] + (y[0] / R) / D2R, lon0 = p[1] + x[0] / R / D2R / Math.cos(((p[0] + lat0) / 2) * D2R), ds = 40; [x, y] = resample(x, y, ds); x = gauss(x, 2.6); y = gauss(y, 2.6);
  for (let it = 0; it < 70; it++) { // relax anything tighter than a railway would build
    const n = x.length, W = it < 24 ? 8 : it < 44 ? 16 : 32, mask = new Float64Array(n); let bad = false; for (let i = 2; i < n - 2; i++) { const ax = x[i] - x[i - 2], ay = y[i] - y[i - 2], bx = x[i + 2] - x[i], by = y[i + 2] - y[i], k = Math.abs(Math.atan2(ax * by - ay * bx, ax * bx + ay * by)) / (2 * ds); if (k > 1 / minR) { bad = true; for (let j = Math.max(1, i - W); j <= Math.min(n - 2, i + W); j++) mask[j] = Math.max(mask[j], 1 - Math.abs(j - i) / (W + 1)); } }
    if (!bad) break; x = gauss(x, W * 0.375, mask); y = gauss(y, W * 0.375, mask);
  }
  [x, y] = dividers(x, y, step);
  for (let it = 0; it < 30; it++) { // the last few kinks that only show at the final spacing
    const n = x.length, mask = new Float64Array(n); let bad = false; for (let i = 1; i < n - 1; i++) { const ax = x[i] - x[i - 1], ay = y[i] - y[i - 1], bx = x[i + 1] - x[i], by = y[i + 1] - y[i]; if (Math.abs(Math.atan2(ax * by - ay * bx, ax * bx + ay * by)) / step > 1.35 / minR) { bad = true; for (let j = Math.max(1, i - 5); j <= Math.min(n - 2, i + 5); j++) mask[j] = Math.max(mask[j], 1 - Math.abs(j - i) / 6); } }
    if (!bad) break; [x, y] = dividers(gauss(x, 1.2, mask), gauss(y, 1.2, mask), step);
  }
  const n = x.length, lat = new Float64Array(n), lon = new Float64Array(n); lat[0] = lat0; lon[0] = lon0; for (let i = 1; i < n; i++) { lat[i] = lat0 + ((y[i] - y[0]) / R) / D2R; lon[i] = lon[i - 1] + (x[i] - x[i - 1]) / R / D2R / Math.cos(((lat[i] + lat[i - 1]) / 2) * D2R); }
  return { lat, lon, n, step };
}
/** Coarse ground heights -> a line with railway grades. flat: chainages that must be level. */
export function profile(z: Float64Array, step: number, maxGrade: number, flat: number[]): Float64Array {
  const n = z.length, env = (s: number) => { const o = Float64Array.from(z, (v) => v * s), g = maxGrade * step; for (let i = 1; i < n; i++) o[i] = Math.min(o[i], o[i - 1] + g); for (let i = n - 2; i >= 0; i--) o[i] = Math.min(o[i], o[i + 1] + g); return o; };
  const a = env(1), b = env(-1); const o = new Float64Array(n); for (let i = 0; i < n; i++) o[i] = Math.max(3, a[i] * 0.7 - b[i] * 0.3); // lines keep to valleys
  const w = Math.round(900 / step), src = o.slice(); for (const s of flat) { const c = Math.round(s / step), v = src[Math.min(n - 1, Math.max(0, c))]; for (let i = Math.max(0, c - w); i <= Math.min(n - 1, c + w); i++) { const m = Math.exp(-((((i - c) * step) / 450) ** 4)); o[i] += (v - o[i]) * m; } }
  return limitGrade(gauss(o, 3), maxGrade * step);
}
/** Halfway between the highest line below and the lowest line above that never climb faster than g per sample, so the result cannot either. */
function limitGrade(o: Float64Array, g: number): Float64Array { const n = o.length, a = o.slice(), b = o.slice(); for (let i = 1; i < n; i++) { a[i] = Math.min(a[i], a[i - 1] + g); b[i] = Math.max(b[i], b[i - 1] - g); } for (let i = n - 2; i >= 0; i--) { a[i] = Math.min(a[i], a[i + 1] + g); b[i] = Math.max(b[i], b[i + 1] - g); } for (let i = 0; i < n; i++) a[i] = (a[i] + b[i]) / 2; return a; }
