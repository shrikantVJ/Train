/**
 * Where every track lies, as pure functions of the route. No three.js here, so any module may import it.
 * Ours is d = 0, the opposite line d = +5.3; loops and platform strips are decided here together,
 * and src/world/station/plan.ts builds on them.
 * Exact yard plans are not public: loop count and turnout positions are artistic.
 */
import { stopS } from '../../core/stations';
import { trainLength } from '../../sim/stops';
import type { RouteData, RouteFeature, StationLayout } from '../../core/contracts';
import { clamp, smooth } from '../../core/rng';

export const G = { gauge: 1.676, railD: 0.874, line: 5.3, edge: 1.68, sleeper: 0.6, mast: 54, mastD: 3.1, contact: 5.6, catenary: 7.0, bedTop: -0.2, formation: -0.75 };
export interface Track { id: number; s0: number; s1: number; d(s: number): number; /** length of the turnout curve at each end, 0 for main lines */ lead: number; dMain: number; /** offset of the line it leaves */ dFrom: number }
export interface PlatformStrip { code: string; s0: number; s1: number; /** track-side edges; null = no face on that side */ left: number | null; right: number | null; dMin: number; dMax: number; /** first face number */ no: number }
/** stop: index in route.stops, -1 for stations we run through. s: where our train's nose stops, or the middle of a station we run through */
export interface StationSpan { code: string; name: string; s: number; s0: number; s1: number; layout: StationLayout; stop: number; tracks: Track[]; platforms: PlatformStrip[] }

const PLAT_W = 10, W = 2 * G.edge + PLAT_W; // 13.36, track to track across an island platform
/** Our train's nose stops at s, so a stop's platform lies mostly behind it; run-through stations are centred on s. Whole 12 m modules. */
export function platformRange(s: number, len: number, passing: boolean): [number, number] { const L = Math.round(Math.max(120, len) / 12) * 12, ahead = passing ? L / 2 : 36; return [s + ahead - L, s + ahead]; }
export const defaultLayout = (code: string, name: string): StationLayout => ({ code, platforms: 2, ourSide: -1, platformLen: 300, island: false, roof: 'shelters', fob: 0, tier: 3, names: { en: name.toUpperCase() }, approx: true });

function spanOf(route: RouteData, code: string, name: string, s: number, stop: number): StationSpan {
  const l = route.stations[code] ?? defaultLayout(code, name), [p0, p1] = platformRange(s, l.platformLen, stop < 0), st: StationSpan = { code, name, s, s0: p0, s1: p1, layout: l, stop, tracks: [], platforms: [] };
  const strip = (dMin: number, no: number, left: boolean, right: boolean) => st.platforms.push({ code, s0: p0, s1: p1, dMin, dMax: dMin + PLAT_W, left: left ? dMin : null, right: right ? dMin + PLAT_W : null, no });
  // Loops form a ladder: each leaves the line next to it, so a parent is at full offset before its child starts.
  const ld: { d: number; from: number; fromD: number; full: number }[] = [], loop = (d: number, from: number, fromD: number) => ld.push({ d, from, fromD, full: 45 }) - 1;
  let faces = Math.max(1, l.platforms), no = 1; const max = l.tier === 1 ? 4 : 3;
  if (l.ourSide < 0) {
    if (l.island && faces > 1) { strip(-G.edge - PLAT_W, no, true, true); loop(-W, -1, 0); faces -= 2; no += 2; } else { strip(-G.edge - PLAT_W, no, false, true); faces--; no++; }
    let d = G.line, from = -1; for (let n = 0; faces > 0 && n < max; n++) { const two = faces > 1; strip(d + G.edge, no, true, two); if (!two) break; from = loop(d + W, from, d); d += W; if (faces > 2) { from = loop(d + G.line, from, d); d += G.line; } faces -= 2; no += 2; }
  } else { strip(G.edge, no, true, faces > 1); faces -= 2; no += 2; if (faces > 0) { const two = faces > 1; strip(-G.edge - PLAT_W, no, two, true); if (two) loop(-W, -1, 0); } }
  const lead = (q: { d: number; fromD: number }) => Math.max(75, Math.abs(q.d - q.fromD) * 17); for (let i = ld.length - 1; i >= 0; i--) if (ld[i].from >= 0) { const q = ld[ld[i].from]; q.full = Math.max(q.full, ld[i].full + lead(ld[i]) + 25); }
  ld.forEach((q, id) => { const L = lead(q), a = p0 - q.full - L, b = p1 + q.full + L; st.tracks.push({ id, s0: a, s1: b, lead: L, dMain: q.d, dFrom: q.fromD, d: (x) => q.fromD + (q.d - q.fromD) * smooth(a, a + L, x) * (1 - smooth(b - L, b, x)) }); });
  return st;
}
const spans = new WeakMap<RouteData, StationSpan[]>(), tracks = new WeakMap<RouteData, Track[]>();
const lenOf = (route: RouteData) => (route.points.length / 3 - 1) * route.step;
export function stationSpans(route: RouteData): StationSpan[] {
  let r = spans.get(route); if (r) return r; r = []; const len = lenOf(route);
  /* the train stands with its middle at the station, so its nose is half a train further on, exactly as in src/sim/stops.ts */ const half = trainLength(route) / 2; route.stops.forEach((q, i) => r!.push(spanOf(route, q.code, q.name, clamp(stopS(route, q) + half, 0, len), i)));
  for (const p of route.passing) if (!r.some((q) => q.code === p.code || Math.abs(q.s - p.s) < 900)) r.push(spanOf(route, p.code, p.name, p.s, -1)); r.sort((a, b) => a.s - b.s); spans.set(route, r); return r;
}
/** Opposite line: 5.3 m to the right, swinging out to 13.36 m where our platform stands between the two (layout.ourSide = +1). */
export function oppositeD(route: RouteData, s: number): number {
  let d = G.line; for (const q of stationSpans(route)) if (q.layout.ourSide > 0 && s > q.s0 - 300 && s < q.s1 + 300) d += (W - G.line) * smooth(q.s0 - 230, q.s0 - 20, s) * (1 - smooth(q.s1 + 20, q.s1 + 230, s)); return d;
}
/** All tracks: 0 ours, 1 opposite, then station loops. Loops that would meet a bridge or tunnel are dropped so they never hang in the air. */
export function tracksOf(route: RouteData): Track[] {
  let t = tracks.get(route); if (t) return t; const len = lenOf(route), shifts = stationSpans(route).some((q) => q.layout.ourSide > 0);
  t = [{ id: 0, s0: -400, s1: len + 400, d: () => 0, lead: 0, dMain: 0, dFrom: 0 }, { id: 1, s0: -400, s1: len + 400, d: shifts ? (s) => oppositeD(route, s) : () => G.line, lead: 0, dMain: G.line, dFrom: G.line }];
  const hard = route.features.filter((f) => (f.type === 'bridge' && f.side === 0) || f.type === 'tunnel');
  for (const q of stationSpans(route)) for (const l of q.tracks) { if (hard.some((f) => f.s1 > l.s0 && f.s0 < l.s1)) continue; t.push({ ...l, id: t.length }); }
  tracks.set(route, t); return t;
}
export const tracksIn = (route: RouteData, a: number, b: number) => tracksOf(route).filter((t) => t.s1 > a && t.s0 < b);

// ---------- structures ----------
export type BridgeKind = 'truss' | 'girder' | 'psc' | 'arch';
export interface Bridge { f: RouteFeature; s0: number; s1: number; kind: BridgeKind; span: number; n: number; ballasted: boolean }
export const SPAN: Record<BridgeKind, number> = { truss: 45.72, girder: 18.3, psc: 30.5, arch: 12 };
const bridges = new WeakMap<RouteData, Bridge[]>();
export function bridgesOf(route: RouteData): Bridge[] {
  let r = bridges.get(route); if (r) return r; r = [];
  for (const f of route.features) if (f.type === 'bridge' && f.side === 0) { const len = f.s1 - f.s0, k = String(f.params?.kind ?? '') as BridgeKind; let kind: BridgeKind = k in SPAN ? k : len > 300 ? 'girder' : 'psc'; const m = Number(f.params?.spanM) || SPAN[kind]; if (kind === 'girder' && m > 28) kind = 'psc'; // the 30 m girder kit piece is the concrete one
    const n = Math.max(1, Math.round(len / m)), span = Math.min(SPAN[kind] * 1.35, Math.max(SPAN[kind] * 0.8, len / n)), mid = (f.s0 + f.s1) / 2; r.push({ f, kind, n, span, s0: mid - (n * span) / 2, s1: mid + (n * span) / 2, ballasted: kind === 'psc' || kind === 'arch' }); }
  bridges.set(route, r); return r;
}
const tuns = new WeakMap<RouteData, RouteFeature[]>();
export function tunnelsOf(route: RouteData): RouteFeature[] { let r = tuns.get(route); if (!r) tuns.set(route, (r = route.features.filter((f) => f.type === 'tunnel'))); return r; }
/** Sky visibility on the track inside tunnels: 1 outside, falling to near zero about 20 m in. */
export function openSky(route: RouteData, s: number): number { for (const f of tunnelsOf(route)) if (s > f.s0 - 6 && s < f.s1 + 6) { const q = Math.min(s - f.s0, f.s1 - s); return clamp(q < 0 ? 0.75 - q * 0.04 : 0.75 * Math.exp(-q / 7), 0.004, 1); } return 1; }

// ---------- signals ----------
export type SignalRole = 'auto' | 'distant' | 'home' | 'starter';
export interface SignalPost { s: number; d: number; dir: 1 | -1; role: SignalRole; stop: number; no: string }
const sigs = new WeakMap<RouteData, SignalPost[]>();
/** Our line's signals stand on its left, facing the oncoming train; the opposite line has its own set facing the other way. */
export function signalsOf(route: RouteData): SignalPost[] {
  let r = sigs.get(route); if (r) return r; r = []; const len = (route.points.length / 3 - 1) * route.step, st = stationSpans(route); const bad = (s: number) => tunnelsOf(route).some((f) => s > f.s0 - 30 && s < f.s1 + 30) || bridgesOf(route).some((b) => s > b.s0 - 10 && s < b.s1 + 10);
  const put = (s: number, dir: 1 | -1, role: SignalRole, stop: number) => { for (let k = 0; k < 40 && bad(s); k++) s -= 25 * dir; if (s > 50 && s < len - 50) r!.push({ s, d: dir > 0 ? -2.95 : G.line + 2.95, dir, role, stop, no: `S${Math.round(s / 100)}` }); };
  for (const q of st) { const a = q.s0 - 300, b = q.s1 + 60; put(a, 1, 'home', q.stop); put(a - 1000, 1, 'distant', q.stop); put(b, 1, 'starter', q.stop); put(q.s1 + 300, -1, 'home', -1); put(q.s1 + 1300, -1, 'distant', -1); put(q.s0 - 60, -1, 'starter', -1); }
  const base = r.slice(); for (const dir of [1, -1] as const) for (let s = 1100; s < len; s += 1300) if (!base.some((q) => q.dir === dir && Math.abs(q.s - s) < 900)) put(s, dir, 'auto', -1);
  r.sort((a, b) => a.s - b.s); sigs.set(route, r); return r;
}

/** Tunnel lamps sit every 6 m on alternating walls (at 3, 9 left and 6 right in each 12 m lining tile). Light on the track floor, 0..1. */
/** Portal pieces hold the first metres of the barrel. */
export const PORTAL = 1.5;
export const LAMP_STEP = 6;
export function tunnelLamp(route: RouteData, s: number): number { for (const f of tunnelsOf(route)) if (s > f.s0 && s < f.s1) { const q = (s - f.s0 - PORTAL) % LAMP_STEP, e = Math.min(q, LAMP_STEP - q); return (0.3 / (1 + (e / 2.2) ** 2) + 0.12) * smooth(0, 6, Math.min(s - f.s0, f.s1 - s)); } return 0; }
export const bridgeAt = (route: RouteData, s: number, pad = 0) => bridgesOf(route).find((b) => s > b.s0 - pad && s < b.s1 + pad);
