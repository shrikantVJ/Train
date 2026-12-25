/**
 * One start-to-stop run between two stations, solved so that it takes exactly the scheduled time.
 *   accelerate: a(v) = a0 (1 - v / vb), strong at first and easing off with speed, like a loaded electric loco
 *   cruise:     one common speed, found by search, never above the local limit
 *   brake:      constant b
 * Every phase has a closed form for position, speed and the integral of position, so evaluation is exact at any instant.
 */
export interface Dynamics { a0: number; vb: number; b: number; vmax: number }
export const dynamicsFor = (vmaxKmh: number): Dynamics => { const vmax = Math.max(20, vmaxKmh / 3.6); return { a0: 0.35, vb: Math.max(55, vmax * 1.45), b: 0.45, vmax }; };

/**
 * Speed limits along the line: limit[i] m/s applies from from[i] to from[i + 1].
 * pace[i] is how briskly the driver runs there compared with the cruise speed of the leg (about 0.86 to 1.12), so a long run breathes
 * instead of holding one speed for three hours. It is invented, it averages out, and it fades away as the leg needs full speed.
 */
export interface Limits { from: Float64Array; limit: Float64Array; pace?: Float64Array }
export interface EndLimit { length: number; speed: number }
export interface LegSpec { s0: number; s1: number; v0: number; v1: number; time: number; limits: Limits; start?: EndLimit; end?: EndLimit }

const ACCEL = 0, CRUISE = 1, BRAKE = 2;
const upper = (a: Float64Array, v: number, n = a.length) => { let lo = 0, hi = n; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] <= v) lo = m + 1; else hi = m; } return lo; };
/** Relative position, speed and integral of position. One shared object: read it at once. */
export const legOut = { s: 0, v: 0, a: 0, S: 0 };

export class Leg {
  readonly time: number; readonly distance: number;
  /** true when the timetable asks for more than the line allows; the speeds were scaled up to keep the published times */
  readonly forced: boolean;
  private n = 0; private kind: Uint8Array; private t: Float64Array; private s: Float64Array; private v: Float64Array; private S: Float64Array; private k: number; private vb: number; private b: number;

  constructor(spec: LegSpec, dyn: Dynamics) {
    const z = zonesOf(spec), solver = new Solver(z, spec.v0, spec.v1, dyn); this.distance = spec.s1 - spec.s0; this.time = spec.time;
    const u = solver.solve(spec.time), total = solver.run(u, true), f = total / spec.time; this.forced = f > 1.0005;
    const P = solver.phases, n = P.length / 3; this.n = n; this.kind = new Uint8Array(n); this.t = new Float64Array(n + 1); this.s = new Float64Array(n + 1); this.v = new Float64Array(n + 1); this.S = new Float64Array(n + 1);
    // Scaling every speed by f and every acceleration by f^2 keeps the shape and divides the time by f, which also removes the last rounding error.
    this.k = (dyn.a0 / dyn.vb) * f; this.vb = dyn.vb * f; this.b = dyn.b * f * f;
    for (let i = 0; i < n; i++) { this.kind[i] = P[i * 3]; this.v[i] = P[i * 3 + 1] * f; const dt = P[i * 3 + 2] / f; this.t[i + 1] = this.t[i] + dt; this.phase(i, dt); this.s[i + 1] = this.s[i] + legOut.s; this.S[i + 1] = this.S[i] + this.s[i] * dt + legOut.S; }
  }
  private phase(i: number, t: number) {
    const v0 = this.v[i], o = legOut;
    if (this.kind[i] === CRUISE) { o.s = v0 * t; o.v = v0; o.a = 0; o.S = 0.5 * v0 * t * t; }
    else if (this.kind[i] === BRAKE) { const b = this.b; o.s = t * (v0 - 0.5 * b * t); o.v = v0 - b * t; o.a = -b; o.S = t * t * (0.5 * v0 - (b * t) / 6); }
    else { const k = this.k, g = this.vb - v0, m = -Math.expm1(-k * t); o.s = this.vb * t - (g * m) / k; o.v = v0 + g * m; o.a = k * g * (1 - m); o.S = 0.5 * this.vb * t * t - (g / k) * (t - m / k); }
  }
  /** t in seconds from the start of the leg; result in legOut, s relative to the start of the leg. */
  eval(t: number): void {
    const o = legOut; if (t <= 0 || this.n === 0) { o.s = 0; o.v = 0; o.a = 0; o.S = 0; return; }
    if (t >= this.time) { const n = this.n, e = this.t[n]; o.s = this.distance; o.v = 0; o.a = 0; o.S = this.S[n] + (t - e) * this.distance; return; }
    const i = Math.min(this.n - 1, upper(this.t, t, this.n) - 1), dt = t - this.t[i]; this.phase(i, dt); o.S += this.S[i] + this.s[i] * dt; o.s += this.s[i];
  }
  /** Fastest possible time for a leg at the normal limits, for working out how much delay can be recovered. */
  static minTime(spec: Omit<LegSpec, 'time'>, dyn: Dynamics): number { return new Solver(zonesOf({ ...spec, time: 0 }), spec.v0, spec.v1, dyn).run(1, false); }
}

interface Zones { len: Float64Array; lim: Float64Array; pace: Float64Array }
function zonesOf(p: LegSpec): Zones {
  const { s0, s1, limits } = p, cuts = [s0], pace: number[] = [], a = p.start, b = p.end, L = s1 - s0, la = a ? Math.min(a.length, L * 0.3) : 0, lb = b ? Math.min(b.length, L * 0.3) : 0;
  for (let i = upper(limits.from, s0); i < limits.from.length && limits.from[i] < s1; i++) cuts.push(limits.from[i]); if (la) cuts.push(s0 + la); if (lb) cuts.push(s1 - lb); cuts.push(s1); cuts.sort((x, y) => x - y);
  const len: number[] = [], lim: number[] = [];
  for (let i = 0; i + 1 < cuts.length; i++) { const l = cuts[i + 1] - cuts[i]; if (l < 1e-9) continue; const m = cuts[i] + l / 2; const at = Math.max(0, upper(limits.from, m) - 1), w = limits.pace?.[at] ?? 1; let v = limits.limit[at]; if (la && m < s0 + la) v = Math.min(v, a!.speed); if (lb && m > s1 - lb) v = Math.min(v, b!.speed); if (lim.length && lim[lim.length - 1] === v && pace[pace.length - 1] === w) len[len.length - 1] += l; else { len.push(l); lim.push(v); pace.push(w); } }
  return { len: Float64Array.from(len), lim: Float64Array.from(lim), pace: Float64Array.from(pace) };
}

class Solver {
  phases: number[] = []; private w: Float64Array; private c: Float64Array; private keep = false;
  constructor(private z: Zones, private v0: number, private v1: number, private d: Dynamics) { this.w = new Float64Array(z.len.length + 1); this.c = new Float64Array(z.len.length); }
  /** distance and time needed to accelerate from rest to v */
  private F(v: number) { const { a0, vb } = this.d; return -(vb / a0) * (v + vb * Math.log1p(-v / vb)); }
  private G(v: number) { const { a0, vb } = this.d; return -(vb / a0) * Math.log1p(-v / vb); }
  private dF(v: number) { return v / (this.d.a0 * (1 - v / this.d.vb)); }
  private reach(v: number, L: number, cap: number) { const y = this.F(v) + L; if (this.F(cap) <= y) return cap; let x = Math.min(cap, Math.sqrt(2 * this.d.a0 * y)); for (let i = 0; i < 12; i++) { const e = (this.F(x) - y) / this.dF(x); x -= e; if (Math.abs(e) < 1e-10) break; } return Math.max(v, x); }
  private add(kind: number, v: number, t: number) { if (this.keep && t > 1e-9) this.phases.push(kind, v, t); return t; }
  /** u from 0 to 1 raises the cruise speed to vmax; 1 to 2 also lifts the local limits. Returns the total time. */
  run(u: number, keep: boolean): number {
    const { len, lim, pace } = this.z, m = len.length, { w, c } = this, { b, vmax } = this.d; this.keep = keep; if (keep) this.phases = []; if (!m) return 0; const vc = Math.max(0.05, Math.min(1, u) * vmax), lift = Math.max(0, u - 1), free = Math.min(1, u) ** 4;
    for (let i = 0; i < m; i++) c[i] = Math.min(vmax, vc * (pace[i] + (1 - pace[i]) * free), lim[i] + Math.max(0, vmax - lim[i]) * lift);
    w[0] = this.v0; for (let i = 0; i < m; i++) { const cap = i + 1 < m ? Math.min(c[i], c[i + 1]) : Math.min(c[i], this.v1); w[i + 1] = w[i] > c[i] ? Math.max(cap, Math.sqrt(Math.max(0, w[i] * w[i] - 2 * b * len[i]))) : w[i] >= cap ? cap : this.reach(w[i], len[i], cap); }
    w[m] = Math.min(w[m], this.v1); for (let i = m - 1; i >= 0; i--) w[i] = Math.min(w[i], Math.sqrt(w[i + 1] * w[i + 1] + 2 * b * len[i]));
    let T = 0;
    for (let i = 0; i < m; i++) {
      let L = len[i], vi = w[i]; const vo = w[i + 1], cap = c[i];
      if (vi > cap) { const e = Math.max(cap, vo), sb = (vi * vi - e * e) / (2 * b); if (sb >= L - 1e-9 || e > cap) { T += this.add(BRAKE, vi, (vi - vo) / b); continue; } T += this.add(BRAKE, vi, (vi - cap) / b); L -= sb; vi = cap; }
      const Fi = this.F(vi); let vp = Math.max(cap, vo), sA = this.F(vp) - Fi, sB = (vp * vp - vo * vo) / (2 * b);
      if (sA + sB > L) { const lo = Math.max(vi, vo); for (let q = 0; q < 14; q++) { const e = (this.F(vp) - Fi + (vp * vp - vo * vo) / (2 * b) - L) / (this.dF(vp) + vp / b); vp -= e; if (Math.abs(e) < 1e-10) break; } vp = Math.max(lo, vp); sA = this.F(vp) - Fi; sB = (vp * vp - vo * vo) / (2 * b); }
      const cr = Math.max(0, L - sA - sB); T += this.add(ACCEL, vi, this.G(vp) - this.G(vi)); T += this.add(CRUISE, vp, cr / Math.max(vp, 1e-6)); T += this.add(BRAKE, vp, (vp - vo) / b);
    }
    return T;
  }
  /** Finds u so the leg takes `time`. Time falls as u rises. */
  solve(time: number): number {
    if (this.run(2, false) >= time) return 2; const mid = this.run(1, false) - time; let lo = 0.02, hi = 1, f = this.run(0.02, false) - time, g = mid; if (mid > 0) { lo = 1; hi = 2; f = mid; g = this.run(2, false) - time; } if (f <= 0) return lo;
    // False position on 1/T with the Illinois step, a handful of passes; the last millisecond is absorbed by the scale in Leg.
    f = 1 / time - 1 / (f + time); g = 1 / time - 1 / (g + time); let side = 0;
    for (let i = 0; i < 60; i++) { const m = i > 30 ? (lo + hi) / 2 : hi - (g * (hi - lo)) / (g - f), T = this.run(m, false), e = 1 / time - 1 / T; if (Math.abs(T - time) < 1e-3) return m; if (e > 0) { lo = m; f = e; if (side === 1) g /= 2; side = 1; } else { hi = m; g = e; if (side === -1) f /= 2; side = -1; } } return hi;
  }
}
