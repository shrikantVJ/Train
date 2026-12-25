import type { StationLayout } from '../../core/contracts';
import type { StationSpan } from '../track/layout';

/** One platform slab in route coordinates, with the sides that face a track. */
export interface PlatformPlan { no: number; no2?: number; width: number; island: boolean; s0: number; s1: number; ours: boolean; /** the slab the station building stands behind */ main: boolean; dMin: number; dMax: number; faceMin: boolean; faceMax: boolean }
export interface Roof { a: number; b: number; kind: StationLayout['roof'] }
export interface StationPlan { s: number; s0: number; s1: number; mid: number; len: number; small: boolean; passing: boolean; platforms: PlatformPlan[]; /** +1: building on the right of the line */ buildingSide: -1 | 1; buildingD: number; dMin: number; dMax: number; roofs: Roof[]; fobs: number[] }
export const PLAT_H = 0.76, LOCO = 20.562, PITCH = 24.0;

/** Pure: decides roofs, footbridges and the building on top of the strips and loop lines that src/world/track/layout.ts owns. */
export function planStation(q: StationSpan): StationPlan {
  const l = q.layout, { s, s0, s1 } = q, len = s1 - s0, mid = (s0 + s1) / 2, passing = q.stop < 0, small = passing || (l.tier === 3 && l.platforms <= 2), ourEdge = l.ourSide < 0 ? -1.68 : 1.68;
  const P = q.platforms.map((p): PlatformPlan => ({ no: p.no, no2: p.left !== null && p.right !== null ? p.no + 1 : undefined, width: p.dMax - p.dMin, island: p.left !== null && p.right !== null, s0: p.s0, s1: p.s1, ours: Math.abs((l.ourSide < 0 ? p.dMax : p.dMin) - ourEdge) < 0.1, main: false, dMin: p.dMin, dMax: p.dMax, faceMin: p.left !== null, faceMax: p.right !== null }));
  // An island nearest the building side leaves room for platform 1 against the building, across the loop line. Keep the face count true by dropping a lone far face.
  const low = P.reduce((a, b) => (b.dMin < a.dMin ? b : a)); if (low.island && low.dMin < 0 && !passing) { const far = P.findIndex((p) => p.dMin > 0 && !p.island && !p.ours); if (far >= 0) P.splice(far, 1); P.push({ no: 1, width: 10, island: false, s0, s1, ours: false, main: false, dMin: low.dMin - 13.36, dMax: low.dMin - 3.36, faceMin: false, faceMax: true }); }
  P.sort((a, b) => a.dMin - b.dMin); let no = 1; for (const p of P) { p.no = no++; p.no2 = p.island ? no++ : undefined; }
  const lo = P.reduce((a, b) => (b.dMin < a.dMin ? b : a)), hi = P.reduce((a, b) => (b.dMax > a.dMax ? b : a)); let side: -1 | 1 = -1, d = lo.dMin - 3.36 - 2.2; if (!lo.faceMin) { lo.main = true; d = lo.dMin; } else if (!hi.faceMax) { hi.main = true; side = 1; d = hi.dMax; }
  const snap = (v: number) => s0 + Math.round((v - s0) / 12) * 12, roofs: Roof[] = [];
  if (l.roof === 'shelters') { const k = small ? (passing ? 1 : 2) : Math.max(3, Math.round(len / 130)), units = small ? 24 : 36; for (let i = 0; i < k; i++) { const a = snap(s0 + (len * (i + 0.5)) / k - units / 2); roofs.push({ a, b: a + units, kind: 'shelters' }); } }
  else { const f = l.roof === 'terminal' ? 0.46 : l.tier === 1 ? 0.34 : 0.26; roofs.push({ a: snap(mid - f * len), b: snap(mid + f * len), kind: l.roof }); }
  const nf = Math.min(3, Math.max(0, l.fob)), fobs = nf === 1 ? [snap(mid + len * 0.1) + 6] : Array.from({ length: nf }, (_, i) => snap(s0 + len * ((i + 0.75) / (nf + 0.5))) + 6);
  return { s, s0, s1, mid, len, small, passing, platforms: P, buildingSide: side, buildingD: d, dMin: lo.dMin, dMax: hi.dMax, roofs, fobs };
}

/** Room for a camera on our own platform: in the open air beyond the roof where there is any, clear of stairs, lamp posts and stalls. The station keeps this place free (see build.ts). */
export function photoSpot(p: StationPlan): { s: number; q: number } {
  const roofEnd = p.roofs.reduce((m, r) => (r.kind === 'shelters' ? m : Math.max(m, r.b)), -Infinity), nose = p.passing ? p.s1 - 60 : p.s; let s = Number.isFinite(roofEnd) && roofEnd < p.s1 - 45 ? Math.min(p.s1 - 26, Math.max(roofEnd + 14, nose - 34)) : p.passing ? p.mid + p.len * 0.22 : nose - 46;
  for (let k = 0; k < 40; k++) { const post = Math.abs(((s - p.s0 - 9 + 12) % 24) - 12), bad = p.fobs.some((q) => s > q - 30 && s < q + 9) || (post < 4 && !p.roofs.some((r) => s > r.a - 5 && s < r.b + 5)) || p.roofs.some((r) => r.kind === 'shelters' && s > r.a - 3 && s < r.b + 8 && Math.abs(((s - r.a - 3 + 3) % 6) - 3) < 1.2); if (!bad) break; s -= 1.5; }
  return { s: Math.max(p.s0 + 40, Math.min(p.s1 - 14, s)), q: 3.7 };
}
