/**
 * Trains on the opposite line, for looks only. They are SIMULATED: a steady, repeatable stream with invented times, never shown as real trains.
 * Where the timetable gives a crossing (meets.ts), that train is drawn at its own moment and the invented ones near it are left out.
 * All of them share one speed map along the route, so none can catch up with the one ahead, and the same moment always shows the same trains.
 */
import type { Coach, CoachKind, RouteData, RouteTrack } from '../core/contracts';
import { clamp, hash2, noise2, smooth } from '../core/rng';
import { meetPlace, shownMeets } from './meets';
import { COACH_LENGTH, LOCO_LENGTH } from './stops';

export type TrafficKind = 'superfast' | 'express' | 'passenger' | 'light';
export interface TrafficTrain {
  id: number; kind: TrafficKind; /** chainage of the FRONT; the train runs toward smaller s, so its tail is at s + length */ s: number; tail: number; length: number;
  /** m/s along the ground, always positive */ speed: number; dir: -1; /** lateral offset of its line, right of ours */ d: number; coaches: Coach[]; livery: string; simulated: true;
}
export interface Traffic {
  /** Trains with any part within `range` metres of s. The array and its items are reused on the next call. */
  near(nowMs: number, s: number, range?: number): TrafficTrain[];
  /** Seconds until the next front meets ours at our present speed. */
  nextMeet(nowMs: number, s: number, speed: number): number;
  readonly simulated: true;
}
const HEADWAY = 21 * 60, JITTER = 0.3, CELL = 500, SEED = 7919;
const coach = (kind: CoachKind, asset: string, label = ''): Coach => ({ label, kind, asset }), many = (n: number, c: Coach) => Array.from({ length: n }, () => c);
const L = coach('loco', 'wap7'), G = coach('general', 'lhb_general'), S = coach('sleeper', 'lhb_sleeper'), B = coach('ac3', 'lhb_ac3'), A = coach('ac2', 'lhb_ac2'), E = coach('eog', 'lhb_eog');
const KINDS: { kind: TrafficKind; share: number; livery: string; coaches: Coach[] }[] = [
  { kind: 'express', share: 0.38, livery: 'lhb_red', coaches: [L, E, G, ...many(7, S), ...many(5, B), ...many(2, A), G, E] }, { kind: 'superfast', share: 0.3, livery: 'lhb_red', coaches: [L, E, ...many(4, S), ...many(10, B), ...many(3, A), E] },
  { kind: 'passenger', share: 0.24, livery: 'icf_blue', coaches: [L, ...many(12, G)] }, { kind: 'light', share: 0.08, livery: 'lhb_red', coaches: [L] },
];
const lengthOf = (c: Coach[]) => c.reduce((l, x) => l + (x.kind === 'loco' ? LOCO_LENGTH : COACH_LENGTH), 0), LENGTHS = KINDS.map((k) => lengthOf(k.coaches));

export function createTraffic(route: RouteData, track: RouteTrack): Traffic {
  const n = Math.max(2, Math.ceil(track.length / CELL) + 1), W = new Float64Array(n), V = new Float64Array(n), R = track.length, seed = [...route.trainNo].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, SEED);
  // W[i] = seconds an opposing train needs from the far end of the route to chainage R - i * CELL.
  const speedAt = (s: number) => { const b = track.biomeAt(clamp(s, 0, R)), slow = (id: string) => (id === 'ghats' ? 13 : id === 'mumbai_urban' || id === 'urban' ? 15 : 24), v = slow(b.a) + (slow(b.b) - slow(b.a)) * b.mix; return v * (1 + 0.16 * noise2(s / 9000, seed % 1000)); };
  for (let i = 0; i < n; i++) V[i] = speedAt(R - i * CELL); for (let i = 1; i < n; i++) W[i] = W[i - 1] + (2 * CELL) / (V[i] + V[i - 1]);
  // Speed is linear in distance inside a cell, so the time is too smooth to notice; we interpolate time and speed.
  const timeTo = (s: number) => { const f = (R - s) / CELL; if (f <= 0) return (f * CELL) / V[0]; if (f >= n - 1) return W[n - 1] + ((f - n + 1) * CELL) / V[n - 1]; const i = Math.floor(f); return W[i] + (W[i + 1] - W[i]) * (f - i); };
  const where = { s: 0, v: 0 }, at = (e: number) => { if (e <= 0) { where.s = R - e * V[0]; where.v = V[0]; return; } if (e >= W[n - 1]) { where.s = R - (n - 1) * CELL - (e - W[n - 1]) * V[n - 1]; where.v = V[n - 1]; return; } let lo = 0, hi = n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (W[m] <= e) lo = m; else hi = m; } where.s = R - (lo + (e - W[lo]) / (W[hi] - W[lo])) * CELL; where.v = CELL / (W[hi] - W[lo]); };
  const leaves = (k: number) => (k + (hash2(k, seed) - 0.5) * 2 * JITTER) * HEADWAY, kindOf = (k: number) => { let x = hash2(k, seed + 1), i = 0; while (i < KINDS.length - 1 && (x -= KINDS[i].share) > 0) i++; return i; };
  const pool: TrafficTrain[] = [], out: TrafficTrain[] = [], LONG = Math.max(...LENGTHS);
  const real: { s: number; v: number }[] = [], places: { s: number; v: number }[] = [];
  /** Trains the timetable puts here, first. Their number and make-up are estimates too. */
  function booked(nowMs: number, s: number, range: number, m: number): number { let n = 0; real.length = 0; for (const q of shownMeets(route.trainNo)) { if (Math.abs(q.ms - nowMs) > 20 * 60000) continue; const w = meetPlace(q, nowMs, (places[n++] ??= { s: 0, v: 0 })); if (Math.abs(w.s - s) < range + 6000) real.push(w); if (w.s > s + range || w.s + q.length < s - range) continue; const o = (pool[m] ??= {} as TrafficTrain); o.id = q.id; o.kind = q.type === 'superfast' || q.type === 'rajdhani' ? 'superfast' : 'express'; o.s = w.s; o.length = q.length; o.tail = w.s + q.length; o.speed = w.v; o.dir = -1; o.d = 5.3; o.coaches = q.coaches; o.livery = q.livery; o.simulated = true; out[m++] = o; } return m; }
  return {
    simulated: true,
    near(nowMs, s, range = 2500) {
      const now = nowMs / 1000, k0 = Math.ceil((now - timeTo(s - range - LONG)) / HEADWAY - JITTER) - 1, k1 = Math.floor((now - timeTo(s + range + LONG)) / HEADWAY + JITTER) + 1; let m = booked(nowMs, s, range, 0);
      for (let k = k0; k <= k1; k++) { at(now - leaves(k)); const c = kindOf(k), len = LENGTHS[c]; if (where.s > s + range || where.s + len < s - range || real.some((q) => Math.abs(q.s - where.s) < 3500)) continue; const o = (pool[m] ??= {} as TrafficTrain), K = KINDS[c]; o.id = k; o.kind = K.kind; o.s = where.s; o.length = len; o.tail = where.s + len; o.speed = where.v; o.dir = -1; o.d = 5.3; o.coaches = K.coaches; o.livery = K.livery; o.simulated = true; out[m++] = o; }
      out.length = m; return out;
    },
    nextMeet(nowMs, s, speed) { const now = nowMs / 1000, k0 = Math.floor((now - timeTo(s)) / HEADWAY - JITTER) - 1; let best = Infinity; for (let k = k0 + 4; k >= k0 - 1; k--) { at(now - leaves(k)); if (where.s <= s) continue; best = Math.min(best, timeUntil(now - leaves(k), s, speed)); } return best; },
  };
  function timeUntil(e: number, s: number, speed: number) { let lo = 0, hi = 4 * 3600; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; at(e + m); if (where.s > s + speed * m) lo = m; else hi = m; } return hi; }
}
// Kept so callers can fade a meeting in and out: 0 far away, 1 when the two trains overlap.
export const beside = (t: TrafficTrain, s: number, length: number) => { const gap = Math.max(t.s - s, s - length - t.tail); return 1 - smooth(0, 250, gap); };
