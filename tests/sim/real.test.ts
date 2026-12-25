import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import type { RouteData, TrainState } from '../../src/core/contracts';
import { createRouteTrack, createSim } from '../../src/sim';
import { DAY1 } from './fixture';
const file = new URL('../../public/data/route_22102.json.gz', import.meta.url);
/** The shipped route, once the data agent has written it. */
describe.skipIf(!existsSync(file))('real 22102 route file', () => {
  it('can be ridden from end to end on time, within the train’s top speed', () => {
    const r = JSON.parse(gunzipSync(readFileSync(file)).toString()) as RouteData, t0 = performance.now(), track = createRouteTrack(r), sim = createSim(r, track, DAY1, { persist: false }), made = performance.now() - t0, n = r.stops.length, o = {} as TrainState, vmax = r.consist.vmaxKmh / 3.6, rows: string[] = []; let slowest = 0;
    for (let i = 0; i + 1 < n; i++) { let top = 0, p = sim.stopS[i]; const a = sim.departureMs(i), b = sim.arrivalMs(i + 1), w = performance.now(); sim.sample(a + 20000, o); slowest = Math.max(slowest, performance.now() - w); for (let t = a; t <= b; t += 4000) { sim.sample(t, o); expect(o.s).toBeGreaterThanOrEqual(p - 1e-6); p = o.s; top = Math.max(top, o.speed); } expect(sim.sample(b, o).s).toBeCloseTo(sim.stopS[i + 1], 5); const avg = (sim.stopS[i + 1] - sim.stopS[i]) / ((b - a) / 1000); rows.push(`${r.stops[i].code}-${r.stops[i + 1].code} ${((sim.stopS[i + 1] - sim.stopS[i]) / 1000).toFixed(1)} km (booked ${r.stops[i + 1].km - r.stops[i].km}) avg ${(avg * 3.6).toFixed(0)} top ${(top * 3.6).toFixed(0)} km/h${top > vmax + 1e-6 ? '  OVER' : ''}`); }
    if (process.env.SIM_TABLE) process.stderr.write(`\nsetup ${made.toFixed(0)} ms, slowest leg solve ${slowest.toFixed(1)} ms, ${(track.length / 1000).toFixed(0)} km\n${rows.join('\n')}`); expect(rows.filter((x) => x.endsWith('OVER'))).toEqual([]); expect(made).toBeLessThan(3000);
  }, 30000);
});
