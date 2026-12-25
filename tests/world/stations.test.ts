import { describe, expect, it } from 'vitest'; import fs from 'node:fs'; import zlib from 'node:zlib';
import type { RouteData } from '../../src/core/contracts'; import { createRouteTrack } from '../../src/sim/routeTrack'; import { createSim } from '../../src/sim'; import { stationSpans } from '../../src/world/track/layout';
// The platform must stand where the simulated train stops. Published km once put Pune's platform 14 km away from the train.
describe.each(['22102', '12951'])('%s', (no) => {
  const r = JSON.parse(zlib.gunzipSync(fs.readFileSync(`public/data/route_${no}.json.gz`)).toString()) as RouteData, sim = createSim(r, createRouteTrack(r), undefined, { persist: false }), spans = stationSpans(r);
  it.each(r.stops.map((s, i) => [s.name, i] as const))('%s has its platform where the train halts', (_n, i) => { const q = spans.find((x) => x.stop === i)!; expect(q).toBeTruthy(); expect(Math.abs(q.s - sim.stationS[i])).toBeLessThan(400); });
});
