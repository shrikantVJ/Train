import { readFileSync } from 'node:fs';
import type { Coach, RouteData, Stop } from '../../src/core/contracts';
import { createRouteTrack } from '../../src/sim/routeTrack';
const R = 6371008.8, D = Math.PI / 180, STEP = 100;
export const TIMETABLE = JSON.parse(readFileSync(new URL('../../data/source/route22102/timetable.json', import.meta.url), 'utf8')) as Stop[];
/** A gently winding line through the given stops, resampled every 100 m. */
export function lineThrough(stops: Stop[], vmaxKmh = 110, coaches = 24, no = '22102'): RouteData {
  const way: [number, number][] = []; for (let i = 0; i + 1 < stops.length; i++) { const a = stops[i], b = stops[i + 1], n = 40; for (let k = 0; k < n; k++) { const t = k / n, w = Math.sin(t * Math.PI) ** 2 * Math.sin(t * Math.PI * 4) * 0.018; way.push([a.lat + (b.lat - a.lat) * t - (b.lon - a.lon) * w, a.lon + (b.lon - a.lon) * t + (b.lat - a.lat) * w]); } } way.push([stops.at(-1)!.lat, stops.at(-1)!.lon]);
  const pts: number[] = [way[0][0], way[0][1], 50]; let need = STEP; for (let i = 0; i + 1 < way.length; i++) { const [la, lo] = way[i], [lb, lp] = way[i + 1], L = Math.hypot((lp - lo) * Math.cos(((la + lb) / 2) * D), lb - la) * D * R; let x = need; for (; x <= L; x += STEP) pts.push(la + ((lb - la) * x) / L, lo + ((lp - lo) * x) / L, 50); need = x - L; }
  const c: Coach[] = [{ label: 'ENG', kind: 'loco', asset: 'wap7' }, ...Array.from({ length: coaches - 1 }, (_, i) => ({ label: `S${i}`, kind: 'sleeper' as const, asset: 'lhb_sleeper' }))], len = (pts.length / 3 - 1) * STEP;
  return { trainNo: no, name: 'Test', stops, step: STEP, points: pts, biomes: [{ s0: 0, s1: len * 0.93, id: 'deccan_plateau' }, { s0: len * 0.93, s1: len * 0.955, id: 'ghats' }, { s0: len * 0.955, s1: len, id: 'mumbai_urban' }], features: [], stations: {}, consist: { coaches: c, livery: 'lhb_red', source: 'test', approx: true, vmaxKmh }, passing: [], approxGeometry: true, sources: [] };
}
export const route = lineThrough(TIMETABLE), track = createRouteTrack(route);
export const ist = (x: string) => Date.parse(`${x}+05:30`);
export const DAY1 = '2026-12-25';
