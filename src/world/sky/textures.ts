import * as THREE from 'three';
import { mulberry } from '../../core/rng';
/** Tiling value-noise fbm, 256 px: R billows, G finer wisps, B very fine grain, A ridged. Used for clouds and the Milky Way. */
export function noiseTexture(): THREE.DataTexture {
  const N = 256, d = new Uint8Array(N * N * 4), ch = (seed: number, f0: number, oct: number, ridge: boolean) => { const out = new Float32Array(N * N); let amp = 1, tot = 0, f = f0; const r = mulberry(seed);
    for (let o = 0; o < oct && f <= N; o++, f *= 2, amp *= 0.52) { const g = new Float32Array(f * f); for (let i = 0; i < g.length; i++) g[i] = r(); tot += amp; for (let y = 0; y < N; y++) { const v = (y * f) / N, yi = v | 0, a = v - yi, fy = a * a * a * (a * (a * 6 - 15) + 10), y0 = yi * f, y1 = ((yi + 1) % f) * f; for (let x = 0; x < N; x++) { const u = (x * f) / N, xi = u | 0, b = u - xi, fx = b * b * b * (b * (b * 6 - 15) + 10), x1 = (xi + 1) % f; let n = (g[y0 + xi] * (1 - fx) + g[y0 + x1] * fx) * (1 - fy) + (g[y1 + xi] * (1 - fx) + g[y1 + x1] * fx) * fy; if (ridge) n = 1 - Math.abs(2 * n - 1); out[y * N + x] += n * amp; } } }
    let lo = 9, hi = -9; for (const v of out) { if (v < lo) lo = v; if (v > hi) hi = v; } return out.map((v) => (v - lo) / (hi - lo)); };
  const a = ch(11, 4, 7, false), b = ch(23, 8, 6, false), c = ch(37, 32, 4, false), e = ch(51, 4, 7, true); for (let i = 0; i < N * N; i++) { d[i * 4] = a[i] * 255; d[i * 4 + 1] = b[i] * 255; d[i * 4 + 2] = c[i] * 255; d[i * 4 + 3] = e[i] * 255; }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
/**
 * Near side of the Moon painted from the real layout of its seas and rayed craters (positions are selenographic lon/lat, hand-entered
 * and rounded). RGB albedo in R, height-ish relief in G. North up, lunar east (Mare Crisium) to the right.
 */
export function moonTexture(N = 256): THREE.DataTexture {
  // lon, lat, radius deg, squash, darkness
  const seas = [[-16, 33, 19, 1, 1], [18, 28, 11.5, 1, 1], [31, 9, 14, 0.8, 1], [59, 17, 8, 0.75, 1], [52, -8, 11, 1.3, 0.85], [34, -15, 6, 1.1, 0.9], [-39, -24, 7, 1, 0.95], [-17, -21, 11, 0.9, 0.75], [-23, -10, 9, 0.8, 0.7], [-52, 10, 20, 1.5, 0.8], [-45, 30, 15, 1.2, 0.75], [-57, -8, 11, 1.2, 0.75], [3, 13, 6, 0.8, 0.75], [0, 56, 26, 0.13, 0.7], [-32, 57, 14, 0.2, 0.7], [-32, 45, 6, 0.8, 0.8], [-31, 7, 8, 1, 0.7], [87, -3, 6, 1.5, 0.6], [70, 0, 6, 0.8, 0.5]] as const;
  const rays = [[-11, -43, 1.7, 1, 38], [-20, 10, 1.7, 0.75, 14], [-38, 8, 1.1, 0.7, 10], [-47, 24, 1, 1, 6], [61, -9, 1.8, 0.45, 11], [60, 16, 0.8, 0.5, 6], [39, -11, 0.7, 0.3, 4], [17, 73, 1, 0.4, 9], [-68, -46, 1.2, 0.35, 8]] as const;
  const D = Math.PI / 180, dir = (lo: number, la: number) => [Math.cos(la * D) * Math.sin(lo * D), Math.sin(la * D), Math.cos(la * D) * Math.cos(lo * D)]; const S = seas.map((s) => ({ v: dir(s[0], s[1]), s })), R = rays.map((s) => ({ v: dir(s[0], s[1]), s }));
  const rnd = mulberry(77), cr = Array.from({ length: 520 }, () => { const la = Math.asin(rnd() * 2 - 1) / D, lo = rnd() * 180 - 90; return { v: dir(lo, la), r: (0.5 + 3.4 * rnd() ** 5) * D * (la < -10 ? 1.25 : 0.8), b: rnd() }; });
  const g = new Float32Array(64 * 64); for (let i = 0; i < g.length; i++) g[i] = rnd(); const vn = (x: number, y: number) => { const xi = Math.floor(x), yi = Math.floor(y), a = x - xi, b = y - yi, q = (i: number, j: number) => g[(j & 63) * 64 + (i & 63)], fx = a * a * (3 - 2 * a), fy = b * b * (3 - 2 * b); return (q(xi, yi) * (1 - fx) + q(xi + 1, yi) * fx) * (1 - fy) + (q(xi, yi + 1) * (1 - fx) + q(xi + 1, yi + 1) * fx) * fy; }, fb = (x: number, y: number) => vn(x, y) * 0.5 + vn(x * 2.1, y * 2.1) * 0.27 + vn(x * 4.3, y * 4.3) * 0.15 + vn(x * 9, y * 9) * 0.08;
  const px = new Uint8Array(N * N * 4), sm = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let x = ((i + 0.5) / N) * 2 - 1, y = ((j + 0.5) / N) * 2 - 1; x *= 1.03; y *= 1.03; const q = x * x + y * y; if (q > 1) { const s = 0.999 / Math.sqrt(q); x *= s; y *= s; } const z = Math.sqrt(Math.max(0, 1 - x * x - y * y)), w = fb(x * 7 + 9, y * 7 + 3) - 0.5, w2 = fb(x * 19 + 40, y * 19 + 7) - 0.5; let sea = 0;
    for (const { v, s } of S) { const dx = Math.atan2(x, z) - s[0] * D, la = Math.asin(y), dy = la - s[1] * D, e = Math.hypot(dx * Math.cos(la), dy / s[3]) / (s[2] * D); sea = Math.max(sea, s[4] * sm(1.12, 0.78, e + w * 0.75 + w2 * 0.25)); }
    let a = 0.76 + w * 0.2 + w2 * 0.16 - sea * (0.4 + w * 0.12), h = 0.5 + w2 * 0.25 * (1 - sea * 0.7);
    for (const c of cr) { const d = x * c.v[0] + y * c.v[1] + z * c.v[2]; if (d < 0.985) continue; const e = Math.acos(Math.min(1, d)) / c.r; if (e > 1.5) continue; const k = (1 - sea * 0.75) * (0.4 + 0.6 * c.b); h += k * (e < 0.85 ? -0.22 : 0.26 * sm(1.5, 1, e) * sm(0.8, 1, e)); a += k * (e < 0.85 ? -0.035 : 0.05 * sm(1.4, 1, e)); }
    for (const { v, s } of R) { const d = Math.acos(Math.min(1, x * v[0] + y * v[1] + z * v[2])) / D, an = Math.atan2(y - v[1], x - v[0]), st = Math.pow(Math.max(0, vn(an * 5.5 + s[0], s[1]) * 1.25 - 0.18), 1.6) * (0.6 + vn(an * 21, s[0] + 5) * 0.8); a += s[3] * (0.3 * Math.exp(-((d / s[2]) ** 2) * 0.35) + 0.26 * st * Math.exp(-d / (s[4] * 0.55)) * sm(s[2] * 0.7, s[2] * 1.6, d)); if (d < s[2] * 0.7) a -= 0.08 * s[3]; }
    const k = (j * N + i) * 4; px[k] = Math.min(255, Math.max(0, a * 255)); px[k + 1] = Math.min(255, Math.max(0, h * 255)); px[k + 2] = 0; px[k + 3] = 255; }
  const t = new THREE.DataTexture(px, N, N); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
