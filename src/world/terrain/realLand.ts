/**
 * Real ground height and land cover (15 arc seconds, about 450 m) in a strip along a mapped route. Packed by tools/terrain/pack_corridor.py.
 * Height: "Global Map - Global version - Version 2" (made from GMTED2010). Cover: "GLCNMO Version 3", (c) Geospatial Information
 * Authority of Japan, Chiba University and Collaborating Organizations. Where there is no data `cov` falls to 0 and the invented relief takes over.
 */
import { getBytes } from '../../data/pack';
import { clamp } from '../../core/rng';

export interface LandSample { /** 0 no data, 1 real */ cov: number; h: number; /** height above the lowest ground nearby */ prom: number; slope: number; crop: number; tree: number; urban: number; bare: number }
export const newLand = (): LandSample => ({ cov: 0, h: 0, prom: 0, slope: 0, crop: 1, tree: 0, urban: 0, bare: 0 });
interface Head { north: number; west: number; res: number; block: number; rows: number; cols: number; cells: number }

export class RealLand {
  private g: Int16Array; private c: Uint8Array; private floor: Float32Array; private corner: Uint8Array; private W: number; private H: number; /** where each block of the strip is kept; blocks outside it take no room (12 of 13.6 MB) */ private slot: Int32Array;
  private cell(y: number, x: number): number { const B = this.hd.block, k = this.slot[((y / B) | 0) * this.hd.cols + ((x / B) | 0)]; return k < 0 ? -1 : k + (y % B) * B + (x % B); }
  private high(y: number, x: number): number { const k = this.cell(y, x); return k < 0 ? 0 : this.g[k]; }
  private constructor(private hd: Head, buf: ArrayBuffer, at: number) {
    const { rows, cols, block: B, cells: N } = hd, W = (this.W = cols * B), H = (this.H = rows * B), keep = new Uint8Array(buf, at, Math.ceil((rows * cols) / 8)); at += keep.length; const lo = new Uint8Array(buf, at, N), hi = new Uint8Array(buf, at + N, N), lc = new Uint8Array(buf, at + 2 * N, N), g = (this.g = new Int16Array(N)), c = (this.c = new Uint8Array(N)), slot = (this.slot = new Int32Array(rows * cols).fill(-1)), has = (r: number, q: number) => r >= 0 && q >= 0 && r < rows && q < cols && (keep[(r * cols + q) >> 3] >> ((r * cols + q) & 7)) & 1;
    let k = 0, room = 0; const mn = new Float32Array(rows * cols).fill(1e9); for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) if (has(r, q)) { slot[r * cols + q] = room; room += B * B; }
    for (let y = 0; y < H; y++) { const r = (y / B) | 0; for (let q = 0; q < cols; q++) { if (!has(r, q)) continue; for (let x = q * B; x < (q + 1) * B; x++) { const i = this.cell(y, x), z = lo[k] | (hi[k] << 8), e = z & 1 ? -((z + 1) >> 1) : z >> 1, up = y ? this.high(y - 1, x) : 0, le = x ? this.high(y, x - 1) : 0, ul = x && y ? this.high(y - 1, x - 1) : 0; g[i] = e + le + up - ul; c[i] = lc[k++]; const m = r * cols + q; if (g[i] < mn[m]) mn[m] = g[i]; } } }
    // lowest ground around each block, and block corners that are wholly inside the strip
    this.floor = new Float32Array(rows * cols); this.corner = new Uint8Array((rows + 1) * (cols + 1)); for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) { let m = 1e9; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (has(r + a, q + b)) m = Math.min(m, mn[(r + a) * cols + q + b]); this.floor[r * cols + q] = m > 1e8 ? 0 : m; }
    for (let r = 1; r < rows; r++) for (let q = 1; q < cols; q++) this.corner[r * (cols + 1) + q] = has(r - 1, q - 1) && has(r, q - 1) && has(r - 1, q) && has(r, q) ? 1 : 0;
  }
  static async load(trainNo: string): Promise<RealLand | null> {
    try { const b = await getBytes(`terrain/corridor_${trainNo}.bin.gz`), n = new DataView(b).getUint32(0, true); return new RealLand(JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))) as Head, b, 4 + n); } catch { return null; }
  }
  /** C1 height, slope and soft land-cover shares at a place. */
  at(lat: number, lon: number, o: LandSample): LandSample {
    const { north, west, res, block: B, rows, cols } = this.hd, W = this.W, H = this.H, X = (lon - west) * res, Y = (north - lat) * res; o.cov = 0; if (!(X > 2 && Y > 2 && X < W - 3 && Y < H - 3)) return o;
    { const u = X / B, v = Y / B, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * (cols + 1) + i, C = this.corner, w = (C[k] * (1 - a) + C[k + 1] * a) * (1 - b) + (C[k + cols + 1] * (1 - a) + C[k + cols + 2] * a) * b; o.cov = w * w * (3 - 2 * w); if (w <= 0) return o; }
    const x = X - 0.5, y = Y - 0.5, i = Math.floor(x), j = Math.floor(y), t = x - i, s = y - j; let h = 0, dx = 0, dy = 0;
    const w0 = -0.5 * t * (1 - t) * (1 - t), w1 = 1 + t * t * (1.5 * t - 2.5), w2 = t * (0.5 + t * (2 - 1.5 * t)), w3 = 0.5 * t * t * (t - 1), d0 = -0.5 + 2 * t - 1.5 * t * t, d1 = t * (4.5 * t - 5), d2 = 0.5 + 4 * t - 4.5 * t * t, d3 = t * (1.5 * t - 1);
    for (let q = 0; q < 4; q++) { const r = j + q - 1, a = this.high(r, i - 1), b = this.high(r, i), c = this.high(r, i + 1), d = this.high(r, i + 2), v = q === 0 ? -0.5 * s * (1 - s) * (1 - s) : q === 1 ? 1 + s * s * (1.5 * s - 2.5) : q === 2 ? s * (0.5 + s * (2 - 1.5 * s)) : 0.5 * s * s * (s - 1), dv = q === 0 ? -0.5 + 2 * s - 1.5 * s * s : q === 1 ? s * (4.5 * s - 5) : q === 2 ? 0.5 + 4 * s - 4.5 * s * s : s * (1.5 * s - 1), row = a * w0 + b * w1 + c * w2 + d * w3; h += row * v; dy += row * dv; dx += (a * d0 + b * d1 + c * d2 + d * d3) * v; }
    o.h = h; o.slope = Math.hypot(dx, dy) / 455;
    { const u = clamp(X / B - 0.5, 0, cols - 1.001), v = clamp(Y / B - 0.5, 0, rows - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * cols + i, F = this.floor; o.prom = Math.max(0, h - ((F[k] * (1 - a) + F[k + 1] * a) * (1 - b) + (F[k + cols] * (1 - a) + F[k + cols + 1] * a) * b)); }
    o.crop = o.tree = o.urban = o.bare = 0; for (let q = 0; q < 2; q++) for (let p = 0; p < 2; p++) { const k = this.cell(j + q, i + p), c = k < 0 ? 0 : this.c[k], w = (p ? t : 1 - t) * (q ? s : 1 - s); if (c >= 11 && c <= 13) o.crop += w; else if (c <= 6 || c === 14) o.tree += w; else if (c === 18) o.urban += w; else if (c === 16 || c === 10) o.bare += w; if (c === 7) o.tree += w * 0.5; }
    return o;
  }
}
