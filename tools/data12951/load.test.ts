import { existsSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import type { DataStore, RouteData, TrainSummary } from '../../src/core/contracts'; import { createDataStore, routeQuality, routeQualityCounts } from '../../src/data'; import { createRouteTrack } from '../../src/sim/routeTrack';
const PUB = resolve(__dirname, '../../public'); let store: DataStore, trains: TrainSummary[];
beforeAll(async () => {
  Object.assign(globalThis, { document: { getElementById: () => null }, fetch: async (u: string) => { const f = resolve(PUB, u.replace(/^\//, '')); if (!existsSync(f)) return new Response('', { status: 404 }); return new Response(readFileSync(f), { headers: { 'content-type': 'application/octet-stream' } }); } });
  store = createDataStore(); trains = await store.trains();
});
const at = (iso: string) => Date.parse(iso + '+05:30');
const check = (r: RouteData, minR: number, maxGrade: number) => {
  const t = createRouteTrack(r), L = t.length; expect(r.points.length / 3).toBe(L / r.step + 1); let tight = 0, steep = 0;
  for (let i = 0; i < r.points.length; i += 3) { if (![r.points[i], r.points[i + 1], r.points[i + 2]].every(Number.isFinite)) throw new Error('NaN at ' + i); }
  for (let i = 3; i < r.points.length; i += 3) { const d = 111195 * Math.hypot(r.points[i] - r.points[i - 3], (r.points[i + 1] - r.points[i - 2]) * Math.cos((r.points[i] * Math.PI) / 180)); if (Math.abs(d - r.step) > 4) throw new Error(`uneven step ${d} at ${i / 3}`); steep = Math.max(steep, Math.abs(r.points[i + 2] - r.points[i - 1]) / r.step); }
  for (let s = 200; s < L - 200; s += 100) { const a = t.frameAt(s - 60).heading, b = t.frameAt(s + 60).heading, k = Math.abs(Math.atan2(Math.sin(b - a), Math.cos(b - a))) / 120; tight = Math.max(tight, k); }
  expect(1 / tight).toBeGreaterThan(minR); expect(steep).toBeLessThan(maxGrade);
  let p = -1; for (const q of r.passing) { expect(q.s).toBeGreaterThanOrEqual(p); expect(q.s).toBeLessThanOrEqual(L); p = q.s; }
  expect(r.biomes[0].s0).toBe(0); expect(Math.abs(r.biomes[r.biomes.length - 1].s1 - L)).toBeLessThan(1); for (let i = 1; i < r.biomes.length; i++) expect(r.biomes[i].s0).toBe(r.biomes[i - 1].s1);
  for (const f of r.features) { expect(f.s0).toBeGreaterThanOrEqual(0); expect(f.s1).toBeLessThanOrEqual(L); expect(f.s1).toBeGreaterThanOrEqual(f.s0); }
  for (const q of r.stops) expect(r.stations[q.code], q.code).toBeTruthy(); expect(r.consist.coaches.length).toBeGreaterThan(3); return t;
};
describe('index', () => {
  it('has every usable train with sane numbers', () => { expect(trains.length).toBeGreaterThan(5150); expect(new Set(trains.map((t) => t.no)).size).toBe(trains.length); for (const t of trains) { expect(t.durMin, t.no).toBeGreaterThan(0); expect(t.depMin).toBeLessThan(1440); expect(t.name.length).toBeGreaterThan(2); } });
  it('12951 real', async () => { const r = await store.route('12951'); expect([r.approxGeometry, r.features.length, r.passing.length, r.stops.length, routeQuality('12951')]).toEqual([false, 320, 199, 8, 'detailed']); const t = check(r, 300, 1 / 120); expect(t.length).toBe(1386000); });
});
