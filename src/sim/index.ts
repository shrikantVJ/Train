/**
 * Where the train is. One Sim is one run of one train.
 *   state(now)   position, speed, status and where the number comes from. Call it with the ride clock, once a frame.
 *   sample(ms)   the same for any other moment (ribbon, ETAs) without disturbing the ride.
 *   timeAt(s)    when the front of the train reaches s, delays included.
 *   applyFix(f)  a GPS point, "we just left Trichy" or a reported delay. See providers/ for ready-made sources.
 * s is the FRONT of the loco. At a halt the train is centred on the platform, so stopS[i] = stationS[i] + half the train.
 * Nothing here is ever called live: without a fix younger than 30 minutes the source is 'timetable'.
 */
import type { LiveFix, RouteData, RouteTrack, TrainState } from '../core/contracts';
import { clamp } from '../core/rng';
import { Plan, EMPTY_SAMPLE, type Anchor, type Line } from './plan';
import { dynamicsFor } from './profile';
import { EVERY_DAY, istDate, istMidnight, KNOWN_DAYS, pickRun, type RunPick } from './runs';
import { buildHalts, buildLimits } from './stops';
import { clearFixes, loadFixes, saveFix } from './providers/store';

/** Extra facts a fix may carry. `stop` is an index into route.stops. */
export interface SimFix extends LiveFix { stop?: number; event?: 'arrived' | 'departed' }
export interface FixResult { ok: boolean; reason?: string }
export interface Sim { state(nowMs: number): TrainState; applyFix(f: LiveFix): unknown; clearFix(): void; /** ms when the train is at chainage s on this run */ timeAt(s: number): number; runStartMs: number }
export interface TrainSim extends Sim {
  /** `out` is filled and returned when given, so a frame loop allocates nothing. */
  state(nowMs: number, out?: TrainState): TrainState;
  sample(ms: number, out?: TrainState): TrainState;
  /** nowMs is the ride clock; defaults to the last state() call */
  applyFix(f: SimFix, nowMs?: number): FixResult;
  readonly runDate: string; readonly runEndMs: number; /** how this run relates to the moment it was picked */ readonly pick: RunPick;
  /** expected times with delays, and booked times; ms, one per stop */
  arrivalMs(i: number): number; departureMs(i: number): number; bookedArrivalMs(i: number): number; bookedDepartureMs(i: number): number;
  readonly stopS: Float64Array; readonly stationS: Float64Array;
  /** one plain sentence about where the position comes from */
  note(nowMs: number): string;
  /** the same time of day on this run, repeated for ever: a preview when no train is out. Label it a preview. */
  previewMs(nowMs: number): number;
  readonly fix: SimFix | null;
}
export interface SimOptions { /** departure days, bit 0 = Sunday */ days?: number; nowMs?: number; /** remember fixes in localStorage; default true */ persist?: boolean }

const FRESH = 30 * 60000, FAR = 6 * 3600000, MAX_FORWARD = 6000, MAX_BACK = 1200;
interface Glide { e: number; t0: number; T: number; s0: number; L: number }

export function createSim(route: RouteData, track: RouteTrack, runDate?: string, opts: SimOptions = {}): TrainSim {
  const halts = buildHalts(route, track), dyn = dynamicsFor(route.consist.vmaxKmh || 110), line: Line = { halts, limits: buildLimits(route, track, dyn.vmax), dyn }, base = Plan.timetable(line), last = halts.count - 1;
  const days = opts.days ?? (route as { days?: number }).days ?? KNOWN_DAYS[route.trainNo] ?? EVERY_DAY, depMin = halts.dep[0] / 60, arrMin = halts.arr[last] / 60, persist = opts.persist ?? true, auto = !runDate, no = route.trainNo;
  let plan = base, fix: SimFix | null = null, glide: Glide | null = null, lastNow = NaN, pick: RunPick, zero = 0, checked = NaN;
  const q = EMPTY_SAMPLE(), rel = (ms: number) => (ms - zero) / 1000, abs = (t: number) => zero + t * 1000;

  function start(p: RunPick) { pick = p; zero = istMidnight(p.runDate); plan = base; fix = null; glide = null; if (persist) for (const f of loadFixes(no, p.runDate)) take(f, NaN); }
  /** Without a fixed date the sim follows the clock: move time to another week and it picks the run for that week. */
  function follow(ms: number) { if (!auto || Math.abs(ms - checked) < 60000 || (ms > abs(plan.dep[0]) - FAR && ms < abs(plan.arr[last]) + FAR)) return; checked = ms; const p = pickRun(ms, days, depMin, arrMin); if (p.runDate !== pick.runDate) start(p); else pick = p; }

  /** Position on the plan plus what is left of the last correction. */
  function shown(ms: number) { const t = rel(ms), g = glide; plan.sample(t, q); if (!g || t < g.t0) return; if (g.T) { const x = (t - g.t0) / g.T; if (x < 1) q.s += g.e * (1 - x * x * x * (x * (x * 6 - 15) + 10)); } else { const x = (q.s - g.s0) / g.L; if (x >= 0 && x < 1) { q.s += g.e * (1 - x * x * (3 - 2 * x)); q.v *= 1 - (g.e * 6 * x * (1 - x)) / g.L; } } }

  function fill(ms: number, o: TrainState): TrainState {
    shown(ms); const t = rel(ms), done = t >= plan.arr[last], early = t < plan.dep[0]; o.no = no; o.runDate = pick.runDate; o.s = q.s; o.speed = q.v; o.accel = q.a; o.status = early ? 'scheduled' : done ? 'arrived' : q.standing ? 'halted' : 'running'; o.delayMin = q.delay / 60; o.prev = q.prev; o.next = Math.min(last, q.prev + 1); o.etaNextMs = abs(plan.arr[o.next]);
    const age = fix ? ms - fix.asOfMs : NaN, fresh = age > -60000 && age <= FRESH; o.source = fresh ? fix!.source : 'timetable'; o.asOfMs = fresh ? fix!.asOfMs : ms;
    o.doorsOpen = q.standing && (early ? t > plan.dep[0] - 1800 : done ? t < plan.arr[last] + 1800 : t > plan.arr[q.prev] + 1.5 && t < plan.dep[q.prev] - 2); return o;
  }

  function take(f: SimFix, now: number): FixResult {
    const no_ = (reason: string): FixResult => ({ ok: false, reason }), t = rel(f.asOfMs); if (!Number.isFinite(t)) return no_('no time given'); if (fix && f.asOfMs < fix.asOfMs) return no_('older than what we already know'); if (fix && f.source === 'reported' && fix.source !== 'reported' && f.asOfMs - fix.asOfMs < 10 * 60000) return no_('a better position is still fresh');
    let x: Anchor, until = NaN; // until: we know the train is still standing at that moment
    if (f.stop !== undefined && f.event && f.stop >= 0 && f.stop <= last) x = { t, kind: f.stop === 0 ? 'departed' : f.stop === last ? 'arrived' : f.event, i: f.stop };
    else if (f.s !== undefined && Number.isFinite(f.s)) {
      const s = f.s; if (s < -500 || s > track.length + 500) return no_('not on this route'); let near = 0; for (let i = 1; i <= last; i++) if (Math.abs(halts.s[i] - s) < Math.abs(halts.s[near] - s)) near = i; const gap = Math.abs(halts.s[near] - s), still = f.speed !== undefined && f.speed < 1, atStop = still ? gap < 450 : f.source === 'user' ? Math.min(gap, Math.abs(halts.centre[near] - s)) < 60 : false;
      if (atStop && near === 0) x = { t: still ? Math.max(plan.dep[0], t + 30) : t, kind: 'departed', i: 0 };
      else if (atStop && (still || near === last)) { const known = plan.arr[near]; x = { t: known <= t && (!fix || known > rel(fix.asOfMs) - 7200) && t - known < 7200 ? known : t, kind: 'arrived', i: near }; }
      else if (atStop) x = { t, kind: 'departed', i: near }; else if (s >= halts.s[last]) x = { t, kind: 'arrived', i: last }; else if (s <= halts.s[0]) x = { t: still ? t + 30 : t, kind: 'departed', i: 0 };
      else x = { t, kind: 'moving', s, v: f.speed ?? null, held: still };
    } else if (f.delayMin !== undefined && Number.isFinite(f.delayMin)) {
      const d = f.delayMin * 60, tb = t - d; if (tb <= halts.dep[0]) x = { t: halts.dep[0] + Math.max(0, d), kind: 'departed', i: 0 }; else { const b = base.sample(tb, EMPTY_SAMPLE()); if (b.standing) until = halts.dep[b.prev] + d; x = b.standing ? { t: halts.arr[b.prev] + d, kind: 'arrived', i: b.prev } : { t, kind: 'moving', s: b.s, v: b.v, held: false }; }
    } else return no_('no position or delay given');
    if (x.kind === 'arrived' && f.speed !== undefined && f.speed < 1) until = t + 30;
    // A point that agrees with what we already show only refreshes the age, so GPS jitter never shakes the train.
    if (x.kind === 'moving' && fix) { const p = plan.sample(t, EMPTY_SAMPLE()); if (Math.abs(p.s - x.s) < Math.max(60, p.v * 3) && x.held === p.v < 1) { fix = f; return { ok: true }; } }
    const was = Number.isFinite(now) ? (shown(now), q.s) : NaN; let next = plan.replan(base, x); if (typeof next === 'string') return no_(next);
    // Standing longer than planned: the booked halt is over but we are still here, so leaving moves on with the clock.
    if (x.kind === 'arrived' && x.i < last && next.dep[x.i] < until) { const r = next.replan(base, { t: until, kind: 'departed', i: x.i }); if (typeof r !== 'string') { const a = r.arr.slice(); a[x.i] = Math.min(x.t, r.dep[x.i]); next = new Plan(line, base, a, r.dep, null, r.mark); } }
    plan = next; fix = f; glide = null; if (Number.isFinite(was)) ease(now, was); return { ok: true };
  }
  /** Ahead of what we showed: run on quickly. Slightly behind: slow down until the real train catches up. Far behind: cut, because trains do not roll backwards. */
  function ease(now: number, was: number) {
    const t = rel(now), p = plan.sample(t, EMPTY_SAMPLE()), e = was - p.s; if (Math.abs(e) < 0.5) return;
    if (e < 0) { if (-e <= MAX_FORWARD) glide = { e, t0: t, T: clamp(-e / 40, 4, 40), s0: 0, L: 0 }; return; }
    const room = p.standing ? 0 : halts.s[Math.min(last, p.prev + 1)] - p.s, L = Math.min(room, 2.4 * e + 100); if (e <= MAX_BACK && L >= 1.6 * e) glide = { e, t0: t, T: 0, s0: p.s, L };
  }

  start(runDate ? { runDate, phase: pickPhase(runDate) } : pickRun(opts.nowMs ?? Date.now(), days, depMin, arrMin));
  function pickPhase(d: string): RunPick['phase'] { const now = opts.nowMs ?? Date.now(), z = istMidnight(d); return now < z + depMin * 60000 ? 'upcoming' : now <= z + arrMin * 60000 ? 'active' : 'finished'; }
  const blank = () => ({}) as TrainState;
  return {
    state(ms, out) { follow(ms); lastNow = ms; return fill(ms, out ?? blank()); }, sample: (ms, out) => fill(ms, out ?? blank()),
    applyFix(f, nowMs) { const now = nowMs ?? lastNow, r = take(f, now); if (r.ok && persist) saveFix(no, pick.runDate, f); return r; },
    clearFix() { const was = Number.isFinite(lastNow) ? (shown(lastNow), q.s) : NaN; plan = base; fix = null; glide = null; if (persist) clearFixes(no, pick.runDate); if (Number.isFinite(was)) ease(lastNow, was); },
    timeAt: (s) => abs(plan.timeAt(s)), get runStartMs() { return abs(plan.dep[0]); }, get runEndMs() { return abs(plan.arr[last]); }, get runDate() { return pick.runDate; }, get pick() { return pick; }, get fix() { return fix; },
    arrivalMs: (i) => abs(plan.arr[i]), departureMs: (i) => abs(plan.dep[i]), bookedArrivalMs: (i) => abs(base.arr[i]), bookedDepartureMs: (i) => abs(base.dep[i]), stopS: halts.s, stationS: halts.centre,
    note(ms) {
      const t = rel(ms); if (t < plan.dep[0] && !fix) return `Leaves ${route.stops[0].name} on ${pick.runDate}. Not running yet.`; if (t > plan.arr[last] && !fix) return `This run finished on ${istDate(abs(plan.arr[last]))} by the timetable.`; if (!fix || ms < fix.asOfMs - 60000) return 'Estimated from the timetable.';
      const m = Math.max(0, Math.round((ms - fix.asOfMs) / 60000)), ago = m < 1 ? 'just now' : m === 1 ? '1 minute ago' : m < 120 ? `${m} minutes ago` : `${Math.round(m / 60)} hours ago`, what = { gps: 'your phone’s GPS', user: 'what you told us', reported: 'a reported status', timetable: 'the timetable' }[fix.source]; return ms - fix.asOfMs <= FRESH ? `From ${what}, ${ago}.` : `Estimated again: the last word was ${what}, ${ago}.`;
    },
    previewMs(ms) { const a = abs(plan.dep[0]), T = Math.ceil((plan.arr[last] - plan.dep[0]) / 86400) * 86400000; return a + ((((ms - a) % T) + T) % T); },
  };
}
export { createRouteTrack } from './routeTrack';
export { createTraffic, type Traffic, type TrafficTrain } from './traffic';
export { createLiveSync, type LiveSync } from './providers';
export { coachOffset, projectLatLon, trainLength } from './stops';
export { activeRuns, istDate, istMidnight, pickRun } from './runs';
export { findMeets, meetPlace, showMeets, shownMeets, type Meet } from './meets';
