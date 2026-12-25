/** Deterministic helpers: the same chainage always grows the same tree. */
export function hash2(x: number, y: number): number { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export function mulberry(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
/** Value noise in [-1, 1], safe for large world coordinates (doubles). */
export function noise2(x: number, y: number): number { const xi = Math.floor(x), yi = Math.floor(y), u = fade(x - xi), v = fade(y - yi); const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1); return ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v) * 2 - 1; }
export function fbm2(x: number, y: number, oct = 4, lac = 2.03, gain = 0.5): number { let a = 1, f = 1, s = 0, n = 0; for (let i = 0; i < oct; i++) { s += a * noise2(x * f + i * 17.3, y * f - i * 9.1); n += a; a *= gain; f *= lac; } return s / n; }
export const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** Frame-rate independent damping factor. */
export const damp = (lambda: number, dt: number) => 1 - Math.exp(-lambda * dt);
