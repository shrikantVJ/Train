import { readdirSync, readFileSync } from 'node:fs'; import { gunzipSync } from 'node:zlib'; import { describe, expect, it } from 'vitest';
import type { RouteData } from '../../src/core/contracts'; import { createRouteTrack, createSim } from '../../src/sim'; import { trainLength } from '../../src/sim/stops'; import { stationSpans } from '../../src/world/track/layout';
const dir = new URL('../../public/data/', import.meta.url), files = readdirSync(dir).filter((f) => /^route_(22102|12951|12123|26401|10103)\.json\.gz$/.test(f));
describe('the train and the platform share one place', () => {
  it.each(files)('%s', (f) => {
    const r = JSON.parse(gunzipSync(readFileSync(new URL(f, dir))).toString()) as RouteData, sim = createSim(r, createRouteTrack(r), undefined, { persist: false }), L = trainLength(r), len = (r.points.length / 3 - 1) * r.step;
    for (const q of stationSpans(r)) { if (q.stop <= 0 || q.stop >= r.stops.length - 1 || q.s > len - 50) continue; const nose = sim.stopS[q.stop], on = Math.min(nose, q.s1) - Math.max(nose - L, q.s0); expect(Math.abs(q.s - nose), `${q.code} nose`).toBeLessThan(400); expect(on / Math.min(L, q.s1 - q.s0), `${q.code} share of the platform or train that lies together`).toBeGreaterThan(0.85); }
  });
});
