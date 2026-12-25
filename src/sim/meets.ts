/**
 * Trains that cross yours, worked out from the timetable: which one, where and when. Everything here is an estimate, because both trains are.
 * A pair of stations that both trains call at or pass, in opposite order and the same distance apart, is one stretch of shared line. On it the two times are straight lines that meet once.
 */
import { typicalConsist } from '../data/consists';
import type { Coach, RouteData, TrainSummary } from '../core/contracts';
import { clamp } from '../core/rng';
import { istDate, istMidnight, istWeekday } from './runs';
import { COACH_LENGTH, LOCO_LENGTH } from './stops';

export interface Meet {
  /** stays the same when a delay moves the meeting */ id: number; no: string; name: string; type: TrainSummary['type']; from: string; to: string; /** the moment the two engines are side by side, and where */ ms: number; s: number; /** the other line is on the right in India */ side: 1;
  /** m/s of the other train there */ speed: number; /** set when they meet in a station */ station: string | null; /** ms, when the other train stands there */ stand: { arr: number; dep: number; centre: number } | null; /** false: the timetable does not say on which days it runs */ sure: boolean; coaches: Coach[]; livery: string; length: number;
}
/** What is used of src/data/network.ts */
export interface Timetable { stIndex: Map<string, number>; name: string[]; trains: TrainSummary[]; first: ArrayLike<number>; sqSt: ArrayLike<number>; arr: ArrayLike<number>; depT: ArrayLike<number>; dist: ArrayLike<number>; days: ArrayLike<number> }
export interface Mine { route: RouteData; timeAt(s: number): number; arrivalMs(i: number): number; departureMs(i: number): number }
const DAY = 864e5;

export function findMeets(net: Timetable, me: Mine, fromMs = -Infinity): Meet[] {
  const { route } = me, n = route.stops.length, start = me.departureMs(0), end = me.arrivalMs(n - 1), halt = new Map(route.stops.map((q, i) => [q.code, i])), at = new Map<number, number>(), K: { s: number; a: number; d: number }[] = [];
  for (const p of [...route.passing].sort((x, y) => x.s - y.s)) { const st = net.stIndex.get(p.code); if (st === undefined || at.has(st)) continue; const h = halt.get(p.code), t = h === undefined ? me.timeAt(p.s) : 0; at.set(st, K.length); K.push({ s: p.s, a: h === undefined ? t : h ? me.arrivalMs(h) : start - 20 * 60000, d: h === undefined ? t : h < n - 1 ? me.departureMs(h) : end + 20 * 60000 }); }
  const out: Meet[] = [], add = (t: number, day: number, ms: number, s: number, speed: number, k: number | null, stand: Meet['stand']) => {
    const q = net.trains[t], mask = net.days[t], date = istDate(day + DAY / 2); if (ms < fromMs || ms < start - 60000 || ms > end || (mask && !(mask & (1 << istWeekday(date))))) return; if (out.some((m) => Math.abs(m.ms - ms) < 25000 && Math.abs(m.s - s) < 600)) return; // one train that runs under two numbers
    const c = typicalConsist(q.type, q), length = c.coaches.reduce((l, x) => l + (x.kind === 'loco' ? LOCO_LENGTH : COACH_LENGTH), 0); out.push({ id: 1e6 + Number(q.no.replace(/\D/g, '')) * 8 + (((day / DAY) | 0) % 8), no: q.no, name: q.name, type: q.type, from: q.from, to: q.to, ms, s, side: 1, speed, station: k === null ? null : (route.passing.find((p) => net.stIndex.get(p.code) === net.sqSt[k])?.name ?? null), stand, sure: mask !== 0, coaches: c.coaches, livery: c.livery, length });
  };
  /** midnights of the start days that put a clock time between two moments */
  const days = (lo: number, hi: number, f: (zero: number) => void) => { for (let z = istMidnight(istDate(lo)); z <= hi; z += DAY) if (z >= lo && z <= hi) f(z); };
  for (let t = 0; t < net.trains.length; t++) {
    const other = net.trains[t]; if (other.no === route.trainNo || (!net.days[t] && (other.type === 'special' || /weekly|special|\bspl\b/i.test(other.name)))) continue; /* a weekly or holiday train whose day is unknown is most likely not out today */ let r0 = -1, k0 = -1;
    for (let r = net.first[t]; r < net.first[t + 1]; r++) {
      const k = at.get(net.sqSt[r]); if (k === undefined) continue; const p = r0, kp = k0; r0 = r; k0 = k; if (p < 0) continue; const back = k < kp, gap = Math.abs(K[k].s - K[kp].s), theirs = net.dist[r] - net.dist[p]; if (!back || Math.abs(theirs - gap) > 0.07 * gap + 1500) continue;
      const lo = K[k], hi = K[kp], dep = net.depT[p] * 60000, arr = net.arr[r] * 60000; if (!(arr > dep)) continue; const speed = clamp(gap / ((arr - dep) / 1000), 6, 40);
      // on the open line: it has left the far station before we get there, and reaches the near one after we have left
      days(lo.d - arr + 1, hi.a - dep - 1, (z) => { let a = lo.s, b = hi.s; const their = (s: number) => z + dep + ((hi.s - s) / gap) * (arr - dep); for (let i = 0; i < 14; i++) { const m = (a + b) / 2; if (me.timeAt(m) < their(m)) a = m; else b = m; } const s = (a + b) / 2; add(t, z, me.timeAt(s), s, speed, null, null); });
      // in the station it is coming to: both are there at once
      const leave = net.depT[r] * 60000; days(lo.a - leave, lo.d - arr, (z) => { const ms = Math.max(lo.a, z + arr); add(t, z, ms, lo.s, speed, r, { arr: z + arr, dep: Math.max(z + arr, z + leave), centre: lo.s }); });
    }
  }
  return out.sort((a, b) => a.ms - b.ms);
}

/** Where the nose of the other train is. It runs toward smaller s. */
export function meetPlace(m: Meet, nowMs: number, out: { s: number; v: number }): { s: number; v: number } {
  const q = m.stand; if (!q || q.dep - q.arr < 20000) { out.s = m.s - (m.speed * (nowMs - m.ms)) / 1000; out.v = m.speed; return out; }
  const s0 = q.centre - m.length / 2, v = Math.min(m.speed, 20), run = (dt: number, a: number) => { const t = v / a; return dt < t ? ((out.v = a * dt), 0.5 * a * dt * dt) : ((out.v = v), 0.5 * v * t + v * (dt - t)); }; out.v = 0;
  out.s = nowMs < q.arr ? s0 + run((q.arr - nowMs) / 1000, 0.45) : nowMs > q.dep ? s0 - run((nowMs - q.dep) / 1000, 0.3) : s0; return out;
}
/** The list the 3D world should show on the other line, by train number of the ride. Set by the interface once it has been worked out. */
const known = new Map<string, Meet[]>();
export function showMeets(no: string, list: Meet[] | null) { if (list) known.set(no, list); else known.delete(no); }
export const shownMeets = (no: string): readonly Meet[] => known.get(no) ?? [];
