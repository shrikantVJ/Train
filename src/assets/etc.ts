/**
 * Pictures in the form graphics chips keep them in: ETC2 (colour, half a byte a pixel instead of four) and EAC (one byte for two channels, used for relief).
 * Every phone chip that runs WebGL 2 reads them. We download small WebP files and turn them into blocks here, in a worker, so nothing extra is downloaded.
 */
export const enum Kind { /** colour or masks, no see-through parts */ rgb = 0, /** colour with see-through parts */ rgba = 1, /** relief: x and y only, the shader works out z */ rg = 2 }
export const blockBytes = (k: Kind) => (k === Kind.rgb ? 8 : 16);
export const levelBytes = (w: number, h: number, k: Kind) => ((w + 3) >> 2) * ((h + 3) >> 2) * blockBytes(k);

const MA = [2, 5, 9, 13, 18, 24, 33, 47], MB = [8, 17, 29, 42, 60, 80, 106, 183];
const px = new Int32Array(48), half = new Int32Array(16), sel = new Uint8Array(16), best = new Uint8Array(8);
const c8 = (v: number) => (v < 0 ? 0 : v > 255 ? 255 : v);
/** Pixel numbers of the two halves, for a side by side and a stacked split. Blocks count down the columns first, as the format does. */
const SPLIT = [[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]], [[0, 1, 4, 5, 8, 9, 12, 13], [2, 3, 6, 7, 10, 11, 14, 15]]];
/** One half: the best brightness table for a base colour. Returns the error, leaves the choice per pixel in best[]. */
function table(list: number[], r: number, g: number, b: number): [number, number] {
  let e = 1e12, t = 0; for (let i = 0; i < 8; i++) half[i] = (px[list[i] * 3] - r) * 2 + (px[list[i] * 3 + 1] - g) * 5 + (px[list[i] * 3 + 2] - b); // brightness off the base, times 8
  for (let k = 0; k < 8; k++) { const a = MA[k] * 8, q = MB[k] * 8, m = (a + q) >> 1; let s = 0; for (let i = 0; i < 8; i++) { const d = half[i] < 0 ? -half[i] : half[i], x = d - (d > m ? q : a); s += x * x; } if (s < e) { e = s; t = k; } }
  const m = (MA[t] + MB[t]) * 4; for (let i = 0; i < 8; i++) { const d = half[i]; best[i] = (d < 0 ? 2 : 0) | ((d < 0 ? -d : d) > m ? 1 : 0); } return [e, t];
}
/** Colour block at o in out. */
function colour(out: Uint8Array, o: number) {
  // the split whose halves are each closest to one colour
  let flip = 0, E = Infinity; const M = [0, 0, 0, 0, 0, 0]; for (let f = 0; f < 2; f++) { let v = 0; const m = [0, 0, 0, 0, 0, 0]; for (let h = 0; h < 2; h++) for (let c = 0; c < 3; c++) { let s = 0, q = 0; const l = SPLIT[f][h]; for (let i = 0; i < 8; i++) { const x = px[l[i] * 3 + c]; s += x; q += x * x; } m[h * 3 + c] = s / 8; v += q - (s * s) / 8; } if (v < E) { E = v; flip = f; for (let i = 0; i < 6; i++) M[i] = m[i]; } }
  const q5 = M.map((v) => Math.round((v * 31) / 255)), d = [q5[3] - q5[0], q5[4] - q5[1], q5[5] - q5[2]], diff = d.every((x) => x >= -4 && x <= 3), B = diff ? q5.map((v) => (v << 3) | (v >> 2)) : M.map((v) => Math.round((v * 15) / 255) * 17);
  let hi = 0, lo = 0; const T = [0, 0]; for (let h = 0; h < 2; h++) { const l = SPLIT[flip][h]; T[h] = table(l, B[h * 3], B[h * 3 + 1], B[h * 3 + 2])[1]; for (let i = 0; i < 8; i++) sel[l[i]] = best[i]; }
  for (let i = 0; i < 16; i++) { hi |= (sel[i] >> 1) << i; lo |= (sel[i] & 1) << i; }
  if (diff) for (let c = 0; c < 3; c++) out[o + c] = (q5[c] << 3) | (d[c] & 7); else for (let c = 0; c < 3; c++) out[o + c] = (Math.round((M[c] * 15) / 255) << 4) | Math.round((M[c + 3] * 15) / 255);
  out[o + 3] = (T[0] << 5) | (T[1] << 2) | (diff ? 2 : 0) | flip; out[o + 4] = hi >> 8; out[o + 5] = hi & 255; out[o + 6] = lo >> 8; out[o + 7] = lo & 255;
}
/** Four of the format's sixteen step tables: even steps, wide ends, fine middle. */
const EAC: [number, number[]][] = [[0, [-3, -6, -9, -15, 2, 5, 8, 14]], [2, [-2, -5, -8, -13, 1, 4, 7, 12]], [15, [-3, -5, -7, -9, 2, 4, 6, 8]], [13, [-1, -2, -3, -10, 0, 1, 2, 9]]];
const one = new Int32Array(16), pick = new Uint8Array(16), keep = new Uint8Array(16);
/** Single channel block (alpha, or one axis of relief) at o. fine: eleven bits, for relief. */
function single(out: Uint8Array, o: number, fine: boolean) {
  let lo = 255, hi = 0; for (let i = 0; i < 16; i++) { if (one[i] < lo) lo = one[i]; if (one[i] > hi) hi = one[i]; } const mid = (lo + hi) / 2, span = hi - lo; let e = Infinity, bt = 13, bm = 1, bb = Math.round(mid); pick.fill(4);
  if (span > 0) for (const [t, s] of EAC) { const mul = Math.max(1, Math.min(15, Math.round(span / (s[7] - s[3])))), base = Math.max(0, Math.min(255, Math.round(mid - ((s[7] + s[3]) * mul) / 2))), off = fine ? 0.5 : 0; let err = 0; for (let i = 0; i < 16 && err < e; i++) { let b = 1e9, k = 0; for (let j = 0; j < 8; j++) { const v = c8(base + off + s[j] * mul) - one[i], q = v * v; if (q < b) { b = q; k = j; } } err += b; keep[i] = k; } if (err < e) { e = err; bt = t; bm = mul; bb = base; pick.set(keep); if (e === 0) break; } }
  out[o] = bb; out[o + 1] = (bm << 4) | bt; let bits = 0, n = 0, w = o + 2; for (let i = 0; i < 16; i++) { bits = (bits << 3) | pick[i]; n += 3; while (n >= 8) { n -= 8; out[w++] = (bits >> n) & 255; } bits &= (1 << n) - 1; }
}
/** One picture into blocks. */
export function encode(d: Uint8ClampedArray | Uint8Array, w: number, h: number, kind: Kind, out: Uint8Array, at = 0): void {
  for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) {
    if (kind === Kind.rg) { for (let c = 0; c < 2; c++) { for (let i = 0; i < 16; i++) one[i] = d[(Math.min(h - 1, y + (i & 3)) * w + Math.min(w - 1, x + (i >> 2))) * 4 + c]; single(out, at + c * 8, true); } at += 16; continue; }
    for (let i = 0; i < 16; i++) { const p = (Math.min(h - 1, y + (i & 3)) * w + Math.min(w - 1, x + (i >> 2))) * 4; px[i * 3] = d[p]; px[i * 3 + 1] = d[p + 1]; px[i * 3 + 2] = d[p + 2]; one[i] = d[p + 3]; }
    if (kind === Kind.rgba) { single(out, at, false); at += 8; } colour(out, at); at += 8;
  }
}
const SQ = new Float32Array(256).map((_, i) => i * i);
/** The next smaller size. Colours are averaged as light (squares), so far surfaces keep their brightness; see-through pixels do not count. */
export function smaller(d: Uint8ClampedArray | Uint8Array, w: number, h: number, colour: boolean, alpha: boolean): Uint8ClampedArray {
  const W = Math.max(1, w >> 1), H = Math.max(1, h >> 1), o = new Uint8ClampedArray(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const a = (Math.min(h - 1, y * 2) * w + Math.min(w - 1, x * 2)) * 4, b = w > 1 ? a + 4 : a, c = h > 1 ? a + w * 4 : a, e = c + (b - a), q = (y * W + x) * 4;
    if (alpha) { const A = d[a + 3], B = d[b + 3], C = d[c + 3], D = d[e + 3], s = A + B + C + D; for (let k = 0; k < 3; k++) o[q + k] = s ? Math.sqrt((SQ[d[a + k]] * A + SQ[d[b + k]] * B + SQ[d[c + k]] * C + SQ[d[e + k]] * D) / s) : (d[a + k] + d[b + k] + d[c + k] + d[e + k]) / 4; o[q + 3] = s / 4; }
    else if (colour) { for (let k = 0; k < 3; k++) o[q + k] = Math.sqrt((SQ[d[a + k]] + SQ[d[b + k]] + SQ[d[c + k]] + SQ[d[e + k]]) / 4); o[q + 3] = 255; } else for (let k = 0; k < 4; k++) o[q + k] = (d[a + k] + d[b + k] + d[c + k] + d[e + k] + 2) >> 2;
  } return o;
}
/** Every size down to one pixel, each in its own array. */
export function pyramid(d: Uint8ClampedArray, w: number, h: number, kind: Kind, colour: boolean): { data: Uint8Array; width: number; height: number }[] {
  const out: { data: Uint8Array; width: number; height: number }[] = []; for (;;) { const b = new Uint8Array(levelBytes(w, h, kind)); encode(d, w, h, kind, b); out.push({ data: b, width: w, height: h }); if (w === 1 && h === 1) return out; d = smaller(d, w, h, colour, kind === Kind.rgba); w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); }
}
