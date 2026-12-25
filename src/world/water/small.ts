/** Small water: village ponds, and the flooded borrow pits beside the bank. Each is one mesh, rebuilt out of sight as the train moves. */
import type { Ctx } from '../../core/contracts';
import { clamp, hash2, smooth } from '../../core/rng';
import { CENTRE, groundAt, pondsNear } from '../terrain';
import { coverBody, lineDistance, Sheet, type Look } from './mesh';

export function* buildPonds(c: Ctx, s: number, range: number): Generator<void, Sheet> {
  const f = c.track.frameAt(s), x = f.x, y = f.y, z = f.z, out = new Sheet(x, y, z); yield;
  for (const w of pondsNear(x, z, range, s)) { const h = hash2(Math.round(w.x), Math.round(w.z)), look: Look = { tone: 0.15 + 0.5 * h, weed: h > 0.45 ? 0.35 + 0.65 * hash2(Math.round(w.z), 4) : 0.05, bank: 4 + 5 * h, flowX: 0, flowZ: 0 }; yield* coverBody(w, out, look, lineDistance(c.track, w.s0, w.s1, 700), 1, 1e9); }
  return out;
}

const STEP = 8, D0 = 9, D1 = 58, DD = 2.6;
/** Find the pits the terrain dug: a dip between the toe of the bank and the field, wet enough to hold the monsoon's water. */
export function* buildPits(c: Ctx, s0: number, s1: number): Generator<void, Sheet> {
  const m = c.track.frameAt(clamp((s0 + s1) / 2, 0, c.track.length)), out = new Sheet(m.x, m.y, m.z), q = { x: 0, y: 0, z: 0 }, nd = Math.floor((D1 - D0) / DD), H = new Float64Array(nd), n = Math.floor((s1 - s0) / STEP) + 1; let k = 0; yield;
  for (const side of [-1, 1]) {
    const L = new Float64Array(n).fill(NaN), A = new Float64Array(n), B = new Float64Array(n), wet = new Float64Array(n);
    for (let i = 0; i < n; i++) { const s = s0 + i * STEP; if (s < 0 || s > c.track.length) continue; let lo = Infinity, li = -1, w = 0; for (let j = 0; j < nd; j++) { c.track.at(s, CENTRE + side * (D0 + j * DD), 0, q); const g = groundAt(q.x, q.z, s); H[j] = g.h; if (j > 0 && j < nd - 1 && g.wet > 0.12 && g.h < lo) { lo = g.h; li = j; w = g.wet; } } if (++k % 3 === 0) yield; if (li < 0) continue;
      let b = li; while (b < nd - 1 && H[b + 1] > H[b] - 0.04 && b - li < 5) b++; let a = li; while (a > 0 && H[a - 1] > H[a] - 0.04 && li - a < 5) a--; const rim = Math.min(H[a], H[b]); if (rim - lo < 0.45) continue; L[i] = lo + Math.min((rim - lo) * 0.62, 0.8); A[i] = D0 + a * DD; B[i] = D0 + b * DD; wet[i] = w; }
    // level the water along each pit, stepping only where the ground really does
    for (let r = 0; r < 14; r++) for (let i = 1; i < n - 1; i++) if (L[i] === L[i]) { const p = L[i - 1] === L[i - 1] ? L[i - 1] : L[i], u = L[i + 1] === L[i + 1] ? L[i + 1] : L[i]; L[i] = Math.min(L[i] + 0.02, (p + 2 * L[i] + u) / 4); }
    let prev: number[] | null = null; for (let i = 0; i < n; i++) { if (!(L[i] === L[i])) { prev = null; continue; } const s = s0 + i * STEP, end = (i === 0 || L[i - 1] !== L[i - 1] || i === n - 1 || L[i + 1] !== L[i + 1]) ? 0 : 1, h = hash2(Math.floor(s / 90), side), look: Look = { tone: 0.2 + 0.4 * h, weed: h > 0.6 ? 0.5 : 0.1, bank: 1.2 + 2.2 * h + 1, flowX: 0, flowZ: 0 }, row: number[] = []; const f = c.track.frameAt(clamp(s, 0, c.track.length)), fx = f.rx * side, fz = f.rz * side;
      for (let j = 0; j < 5; j++) { const t = j / 4, d = A[i] + (B[i] - A[i]) * t; c.track.at(s, CENTRE + side * d, 0, q); const ins = Math.min(t, 1 - t) * (B[i] - A[i]) * 0.8 * end - 0.3 + end * 0.9; row.push(out.vert(q.x, L[i], q.z, ins, t < 0.5 ? fx : -fx, t < 0.5 ? fz : -fz, look)); }
      if (prev) for (let j = 0; j < 4; j++) side > 0 ? out.quad(prev[j], prev[j + 1], row[j], row[j + 1]) : out.quad(prev[j + 1], prev[j], row[j + 1], row[j]); prev = row; }
  }
  return out;
}
export const wetSeason = (water: number) => smooth(0.05, 0.3, water);
