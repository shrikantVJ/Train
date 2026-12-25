import type { RouteData } from '../../core/contracts';
import type { SimFix } from '../index';
/** "We just passed Ariyalur." Works for the booked halts and for every small station in route.passing. */
export type StationEvent = 'passed' | 'arrived' | 'departed';
export function stationFix(route: RouteData, stopS: Float64Array, code: string, event: StationEvent, nowMs: number, agoMin = 0): SimFix | null {
  const asOfMs = nowMs - agoMin * 60000, i = route.stops.findIndex((q) => q.code === code), word = event === 'arrived' ? 'reached' : event === 'departed' ? 'left' : 'passed';
  if (i >= 0) return { source: 'user', asOfMs, stop: i, event: event === 'arrived' ? 'arrived' : 'departed', s: stopS[i], note: `You ${event === 'passed' ? 'left' : word} ${route.stops[i].name}` };
  const p = route.passing.find((q) => q.code === code); if (!p) return null; const half = stopS.length ? Math.max(0, stopS[0] - (route.passing.find((q) => q.code === route.stops[0].code)?.s ?? stopS[0])) : 0; return { source: 'user', asOfMs, s: p.s + half, note: `You ${word} ${p.name}` };
}
/** Stations worth offering in the "just passed" list: a few on each side of where we think the train is, nearest first. */
export function stationChoices(route: RouteData, s: number, count = 8): { code: string; name: string; s: number; halt: boolean }[] { const halts = new Set(route.stops.map((q) => q.code)); return route.passing.map((p) => ({ ...p, halt: halts.has(p.code) })).sort((a, b) => Math.abs(a.s - s) - Math.abs(b.s - s)).slice(0, count).sort((a, b) => a.s - b.s); }
