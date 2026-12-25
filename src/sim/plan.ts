/**
 * A plan is one complete, consistent account of a run: when the train reaches and leaves every halt, and where it is in between.
 * The timetable gives the first plan. A fix gives a new one: the past is bent to agree with the fix, the future recovers lost time the way
 * real trains do (a little faster within the limits, shorter halts, never leaving before the booked time).
 *
 * Position is the average of the raw run curve over a 2h = 6 s window. That keeps it exact at the stops, never backward, and makes
 * acceleration continuous too, so the coach does not jerk when brakes go on.
 */
import { Leg, legOut, type Dynamics, type EndLimit, type Limits } from './profile';
import { MIN_LEG_TIME, type Halts } from './stops';

export const H = 3; const EARLY = 300, RECOVER = 0.06, HELD_SECONDS = 90;
export interface Line { halts: Halts; limits: Limits; dyn: Dynamics }
interface Segment { t0: number; t1: number; s0: number; s1: number; v0: number; v1: number; /** halt index for a stand, halt we left for a run */ i: number; stand: boolean; leg: Leg | null; start?: EndLimit; end?: EndLimit; d0: number; d1: number }
/** What a fix says, in run seconds and chainage of the train's front. */
export type Anchor = { t: number; kind: 'arrived' | 'departed'; i: number } | { t: number; kind: 'moving'; s: number; v: number | null; held: boolean };
export interface Sample { s: number; v: number; a: number; delay: number; prev: number; standing: boolean }
export const EMPTY_SAMPLE = (): Sample => ({ s: 0, v: 0, a: 0, delay: 0, prev: 0, standing: true });
const YARD_OUT: EndLimit = { length: 650, speed: 45 / 3.6 }, YARD_IN: EndLimit = { length: 600, speed: 50 / 3.6 }, TERMINAL: EndLimit = { length: 700, speed: 30 / 3.6 };

export class Plan {
  private seg: Segment[] = []; private starts: Float64Array;
  constructor(readonly line: Line, readonly base: Plan | null, readonly arr: Float64Array, readonly dep: Float64Array, private join: { i: number; t: number; s: number; v: number; hold: number; d: number } | null, readonly mark: { tau: number; d: number }) {
    const { s, count } = line.halts, B = base ?? this, late = (a: Float64Array, b: Float64Array, i: number) => a[i] - b[i];
    for (let i = 0; i < count; i++) {
      const first = i === 0, last = i === count - 1, da = late(arr, B.arr, i), dd = late(dep, B.dep, i); this.seg.push({ t0: first ? -Infinity : arr[i] - H, t1: last ? Infinity : dep[i] + H, s0: s[i], s1: s[i], v0: 0, v1: 0, i, stand: true, leg: null, d0: first ? dd : da, d1: last ? da : dd }); if (last) break;
      const start = first ? TERMINAL : YARD_OUT, end = i === count - 2 ? TERMINAL : YARD_IN, t0 = dep[i] + H, t1 = arr[i + 1] - H, d1 = late(arr, B.arr, i + 1), j = join && join.i === i ? join : null;
      if (!j) { this.seg.push({ t0, t1, s0: s[i], s1: s[i + 1], v0: 0, v1: 0, i, stand: false, leg: null, start, end, d0: dd, d1 }); continue; }
      const tj = j.hold ? j.t - H : j.t, th = j.hold ? j.t + j.hold + H : j.t; this.seg.push({ t0, t1: tj, s0: s[i], s1: j.s, v0: 0, v1: j.v, i, stand: false, leg: null, start, d0: dd, d1: j.d }); if (j.hold) this.seg.push({ t0: tj, t1: th, s0: j.s, s1: j.s, v0: 0, v1: 0, i, stand: false, leg: null, d0: j.d, d1: j.d + j.hold }); this.seg.push({ t0: th, t1, s0: j.s, s1: s[i + 1], v0: j.v, v1: 0, i, stand: false, leg: null, end, d0: j.d + j.hold, d1 });
    }
    this.starts = Float64Array.from(this.seg, (q) => q.t0);
  }
  private find(t: number) { let lo = 0, hi = this.starts.length; while (lo < hi) { const m = (lo + hi) >> 1; if (this.starts[m] <= t) lo = m + 1; else hi = m; } return lo - 1; }
  /** Legs are solved the first time someone looks at them, so a new plan costs next to nothing. */
  private leg(q: Segment): Leg | null { if (q.leg || q.stand || q.s1 - q.s0 < 0.01) return q.leg; return (q.leg = new Leg({ s0: q.s0, s1: q.s1, v0: q.v0, v1: q.v1, time: q.t1 - q.t0, limits: this.line.limits, start: q.start, end: q.end }, this.line.dyn)); }
  private raw(k: number, t: number) { const q = this.seg[k], l = this.leg(q); if (l) l.eval(t - q.t0); else legOut.s = 0; return q.s0 + legOut.s; }
  /** Average position over [a, b], relative to `ref` to keep every digit. */
  private mean(a: number, b: number, ref: number) { let k = this.find(a), sum = 0, x = a; for (;;) { const q = this.seg[k], e = Math.min(b, q.t1), l = this.leg(q); if (l) { l.eval(e - q.t0); const S1 = legOut.S; l.eval(x - q.t0); sum += S1 - legOut.S; } sum += (q.s0 - ref) * (e - x); if (q.t1 >= b) break; x = e; k++; } return ref + sum / (b - a); }
  sample(t: number, o: Sample): Sample {
    const k = this.find(t), q = this.seg[k];
    if (q.stand && t >= (q.i ? this.arr[q.i] : -Infinity) && t <= (q.i < this.line.halts.count - 1 ? this.dep[q.i] : Infinity)) { o.s = q.s0; o.v = 0; o.a = 0; o.standing = true; o.prev = q.i; const w = this.dep[q.i] - this.arr[q.i]; o.delay = w > 0 ? q.d0 + (q.d1 - q.d0) * Math.min(1, Math.max(0, (t - this.arr[q.i]) / w)) : q.d1; return o; }
    const a = this.find(t - H), b = this.find(t + H), ra = this.raw(a, t - H), va = this.vAt(a), rb = this.raw(b, t + H), vb = this.vAt(b);
    o.s = this.mean(t - H, t + H, ra); o.v = (rb - ra) / (2 * H); o.a = (vb - va) / (2 * H); o.standing = false; o.prev = q.stand ? (t < this.arr[q.i] ? q.i - 1 : q.i) : q.i; o.delay = q.stand ? (t < this.arr[q.i] ? q.d0 : q.d1) : q.d0 + ((q.d1 - q.d0) * (t - q.t0)) / (q.t1 - q.t0); return o;
  }
  private vAt(k: number) { return this.seg[k].leg ? legOut.v : 0; }
  pos(t: number) { return this.mean(t - H, t + H, this.raw(this.find(t - H), t - H)); }
  /** First moment the train's front reaches s. */
  timeAt(s: number): number {
    const { s: S, count } = this.line.halts; if (s <= S[0]) return this.dep[0]; if (s >= S[count - 1]) return this.arr[count - 1]; let i = 0, h = count - 1; while (i < h) { const m = (i + h + 1) >> 1; if (S[m] < s) i = m; else h = m - 1; }
    let lo = this.dep[i], hi = this.arr[i + 1]; for (let n = 0; n < 60 && hi - lo > 1e-7; n++) { const m = (lo + hi) / 2; if (this.pos(m) >= s) hi = m; else lo = m; } return hi;
  }
  /** Legs whose booked time could not be met within the limits. */
  forced(): number[] { return this.seg.filter((q) => !q.stand && this.leg(q)?.forced).map((q) => q.i); }

  /** Booked times are kept to the second wherever a train could keep them. Some entries in the open timetable are impossible (300 km/h passenger trains);
   *  there the train runs flat out and arrives when it can, and the lost minutes are won back from the next halts and legs. */
  static timetable(line: Line): Plan { const { arr, dep, count } = line.halts, first = new Plan(line, null, arr, dep, null, { tau: dep[0], d: 0 }); for (let i = 0; i + 1 < count; i++) { const t = dep[i] + first.fastest(i) * 1.001; if (t <= arr[i + 1]) continue; const w = Math.min(dep[i + 1] - arr[i + 1], 30); arr[i + 1] = Math.ceil(t); dep[i + 1] = i + 2 === count ? arr[i + 1] : Math.max(dep[i + 1], arr[i + 1] + w); } return new Plan(line, null, line.halts.arr.slice(), line.halts.dep.slice(), null, { tau: line.halts.dep[0], d: 0 }); }
  private static minT = new WeakMap<Line, Float64Array>();
  private fastest(i: number) { let m = Plan.minT.get(this.line); if (!m) Plan.minT.set(this.line, (m = new Float64Array(this.line.halts.count).fill(-1))); if (m[i] < 0) { const s = this.line.halts.s; m[i] = 2 * H + Leg.minTime({ s0: s[i], s1: s[i + 1], v0: 0, v1: 0, limits: this.line.limits, start: i ? YARD_OUT : TERMINAL, end: i === this.line.halts.count - 2 ? TERMINAL : YARD_IN }, this.line.dyn); } return m[i]; }

  /** A new plan that agrees with the fix, or a reason why the fix cannot be true for this run. */
  replan(base: Plan, x: Anchor): Plan | string {
    const { halts, limits, dyn } = this.line, n = halts.count, last = n - 1, arr = this.arr.slice(), dep = this.dep.slice(), bA = base.arr, bD = base.dep; let i: number, tau: number, join: Plan['join'] = null, v = 0;
    if (x.kind === 'moving') { if (x.s < halts.s[0] || x.s >= halts.s[last]) return 'outside the run'; i = 0; while (i < last - 1 && halts.s[i + 1] <= x.s) i++; tau = base.timeAt(x.s); v = x.held ? 0 : (x.v ?? base.sample(tau, EMPTY_SAMPLE()).v); v = Math.min(v, dyn.vmax); if (x.t < bD[i] - EARLY) return 'before the booked departure'; }
    else { i = x.i; tau = x.kind === 'arrived' ? bA[i] : bD[i]; if (x.kind === 'departed' && x.t < bD[i] - EARLY) return 'before the booked departure'; if (x.kind === 'arrived' && i && x.t < bD[i - 1] - EARLY + (halts.s[i] - halts.s[i - 1]) / dyn.vmax) return 'earlier than a train could get there'; }
    const d = x.t - tau; if (Math.abs(d) > 24 * 3600) return 'more than a day from the timetable';
    // The past: spread the change in delay evenly since the last thing we knew.
    const m = this.mark, span = tau - m.tau; for (let j = 0; j <= i; j++) { const at = (y: number) => m.d + (d - m.d) * Math.min(1, Math.max(0, (y - m.tau) / span)); if (span > 60 && bA[j] > m.tau) arr[j] = bA[j] + at(bA[j]); if (span > 60 && bD[j] > m.tau) dep[j] = Math.max(bD[j], bD[j] + at(bD[j])); }
    const dwell = (j: number) => { const w = bD[j] - bA[j]; return Math.min(w, Math.max(60, 0.6 * w)); };
    if (x.kind === 'moving') { const need = halts.s[i] < x.s - 0.01 ? Leg.minTime({ s0: halts.s[i], s1: x.s, v0: 0, v1: v, limits, start: i ? YARD_OUT : TERMINAL }, dyn) : 0; dep[i] = Math.min(dep[i], x.t - 2 * H - Math.max(10, need)); if (dep[i] < bD[i] - EARLY) dep[i] = Math.min(bD[i] - EARLY, x.t - 2 * H - 10); }
    else if (x.kind === 'departed') { dep[i] = x.t; arr[i] = Math.min(arr[i], x.t - Math.min(60, dwell(i))); } else { arr[i] = x.t; dep[i] = i === last ? x.t : Math.max(bD[i], x.t + dwell(i)); }
    for (let j = i; j > 0; j--) { arr[j] = Math.min(arr[j], dep[j]); dep[j - 1] = Math.min(dep[j - 1], Math.max(arr[j] - this.fastest(j - 1), Math.min(bD[j - 1], arr[j] - MIN_LEG_TIME))); } arr[0] = Math.min(arr[0], dep[0]);
    // The future.
    let j = i;
    if (x.kind === 'moving') {
      const rem = bA[i + 1] - tau, hold = x.held ? HELD_SECONDS : 0, least = Leg.minTime({ s0: x.s, s1: halts.s[i + 1], v0: v, v1: 0, limits, end: i === last - 1 ? TERMINAL : YARD_IN }, dyn) + 2 * H, dd = d + hold; arr[i + 1] = Math.max(x.t + hold + least, x.t + hold + rem - (dd >= 0 ? Math.min(dd, RECOVER * rem) : -Math.min(-dd, 0.08 * rem))); join = { i, t: x.t, s: x.s, v, hold, d }; j = i + 1; if (j < last) dep[j] = Math.max(bD[j], arr[j] + dwell(j)); else dep[j] = arr[j];
    }
    for (; j < last; j++) { const r = bA[j + 1] - bD[j], dd = dep[j] - bD[j]; arr[j + 1] = dep[j] + r - (dd >= 0 ? Math.max(0, Math.min(dd, RECOVER * r, r - 1.03 * this.fastest(j))) : -Math.min(-dd, 0.08 * r)); dep[j + 1] = j + 1 === last ? arr[j + 1] : Math.max(bD[j + 1], arr[j + 1] + dwell(j + 1)); }
    return new Plan(this.line, base, arr, dep, join, { tau, d });
  }
}
