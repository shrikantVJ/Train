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
  it('knows 22102 and leaves unknown running days unknown', () => { const t = trains.find((q) => q.no === '22102')!; expect([t.from, t.to, t.depMin, t.durMin, t.km, t.days]).toEqual(['MDU', 'LTT', 960, 1710, 1709, 32]); expect(trains.find((q) => q.no === '56824')!.days).toBe(0); });
  it('shows the same times on the map as in the ride for researched trains', async () => { const { routes } = JSON.parse(readFileSync(resolve(PUB, 'data/detailed.json'), 'utf8')) as { routes: string[] }; for (const no of routes) { const t = trains.find((q) => q.no === no)!, r = await store.route(no), S = r.stops, z = S[S.length - 1]; expect(t, no).toBeTruthy(); expect([t.depMin, t.durMin, t.km], no).toEqual([S[0].dep, z.arr! - S[0].dep!, z.km]); expect(t.days, no).toBeGreaterThan(0); } expect(trains.find((q) => q.no === '12951')!.depMin).toBe(1020); });
  it('gives ordered stop lists', async () => { for (const no of ['22102', '12951', '11017', '56824', trains[99].no]) { const s = await store.stops(no); expect(s.length).toBeGreaterThan(1); expect(s[0].arr).toBeNull(); expect(s[s.length - 1].dep).toBeNull(); for (let i = 1; i < s.length; i++) { expect(s[i].km).toBeGreaterThanOrEqual(s[i - 1].km); expect(s[i].arr!).toBeGreaterThanOrEqual(s[i - 1].dep!); } } expect((await store.stops('22102')).length).toBe(26); });
});
describe('positions', () => {
  it('is quick and inside India', () => { const now = at('2026-12-25T19:00:00'); store.positions(now); let best = 1e9, n = 0; for (let i = 0; i < 20; i++) { const a = performance.now(), r = store.positions(now + i * 1000); best = Math.min(best, performance.now() - a); n = r.count; } console.log(`positions: ${n} trains in ${best.toFixed(2)} ms`); expect(best).toBeLessThan(4); expect(n).toBeGreaterThan(1500); const d = store.positions(now).data; for (let i = 0; i < n; i++) { expect(d[i * 4 + 1]).toBeGreaterThan(67); expect(d[i * 4 + 1]).toBeLessThan(98); expect(Number.isFinite(d[i * 4 + 3])).toBe(true); } });
  it('runs 22102 on Fridays only, and moves it smoothly', () => {
    const idx = trains.findIndex((t) => t.no === '22102'), get = (ms: number) => { const r = store.positions(ms); for (let i = 0; i < r.count; i++) if (r.data[i * 4] === idx) return [r.data[i * 4 + 1], r.data[i * 4 + 2]]; return null; };
    expect(get(at('2026-12-25T15:59:00'))).toBeNull(); const tpj = get(at('2026-12-25T18:27:00'))!; expect(Math.hypot(tpj[0] - 78.685, tpj[1] - 10.795)).toBeLessThan(0.02); expect(get(at('2026-12-26T20:29:00'))).toBeTruthy(); expect(get(at('2026-12-26T21:00:00'))).toBeNull(); expect(get(at('2026-12-24T18:27:00'))).toBeNull();
    let p = get(at('2026-12-25T16:01:00'))!; for (let m = 62; m < 1700; m++) { const q = get(at('2026-12-25T15:00:00') + m * 60000)!; expect(111 * Math.hypot(q[0] - p[0], q[1] - p[1])).toBeLessThan(2.6); p = q; }
  });
});
describe('routes', () => {
  it('22102 matches the real line', async () => { const r = await store.route('22102'), t = check(r, 190, 1 / 36); expect(r.approxGeometry).toBe(false); expect(r.stops.length).toBe(26); expect(t.length / 1709e3).toBeGreaterThan(0.97); expect(t.length / 1709e3).toBeLessThan(1.02); expect(r.passing.length).toBeGreaterThan(200);
    const z = (c: string) => { const p = r.passing.find((q) => q.code === c)!; return t.frameAt(p.s).y; }; expect(Math.abs(z('LNL') - 622)).toBeLessThan(15); expect(z('LTT')).toBeLessThan(20); expect(Math.abs(z('GTL') - r.stops.find((s) => s.code === 'GTL')!.elev!)).toBeLessThan(8); for (const b of r.stations.TPJ.names.local!) expect(b).toBeTruthy(); });
  it('every researched route is sound and says where its facts come from', async () => {
    const { routes } = JSON.parse(readFileSync(resolve(PUB, 'data/detailed.json'), 'utf8')) as { routes: string[] };
    for (const no of routes) { const r = await store.route(no); try { check(r, 190, 1 / 36); } catch (e) { throw new Error(`${no}: ${(e as Error).message}`); } expect(r.approxGeometry, no).toBe(false);
      for (const f of r.features) if (!f.approx) expect(f.source, `${no} ${f.name}`).toMatch(/https?:/); const hard = r.features.filter((f) => (f.type === 'bridge' && f.params?.great !== 'part' /* only deepens the valley under a great bridge */) || f.type === 'tunnel'); for (let i = 1; i < hard.length; i++) expect(hard[i].s0, `${no} ${hard[i - 1].name} / ${hard[i].name}`).toBeGreaterThanOrEqual(hard[i - 1].s1);
      const facts = JSON.parse(readFileSync(resolve(PUB, `data/facts_${no}.json`), 'utf8')) as { km: number; text: string; source: string }[]; expect(facts.length, no).toBeGreaterThan(12); for (const f of facts) { expect(f.source, f.text).toMatch(/https?:/); expect(f.text.length, f.text).toBeLessThanOrEqual(140); expect(f.km).toBeLessThanOrEqual(r.stops[r.stops.length - 1].km + 1); }
      if (!['22102', '12951'].includes(no)) for (const p of r.passing) expect(r.stations[p.code]?.names.hi, `${no} ${p.code} Hindi name`).toBeTruthy(); }
  }, 60000);
  it('builds a rideable route for a wide sample', async () => { const pick = ['12951', '12301', '11017', '12626', '16346', '52243', '15906', '56824', ...trains.filter((_, i) => i % 210 === 7).map((t) => t.no)]; let worst = 0, name = ''; for (const no of pick) { const a = performance.now(), r = await store.route(no), ms = performance.now() - a; if (ms > worst) { worst = ms; name = no; } try { check(r, 90, 1 / 20); } catch (e) { throw new Error(`${no}: ${(e as Error).message}`); } } console.log(`${pick.length} routes, slowest ${name} ${worst.toFixed(0)} ms`); }, 60000);
  it('keeps the whole line and every reversal', async () => {
    for (const no of ['56833', '63594']) { const r = await store.route(no), km = r.stops[r.stops.length - 1].km, d = r.passing[r.passing.length - 1].s - r.passing[0].s; expect(d / 1000 / km, no).toBeGreaterThan(0.9); } // once stopped after a kilometre
    const r = await store.route('12175'), i = r.passing.findIndex((q) => q.code === 'ALD'); expect(r.passing[i].s - r.passing[i - 1].s).toBeGreaterThan(5000); expect(r.passing[i + 1].s - r.passing[i].s).toBeGreaterThan(5000); // runs into Allahabad and back out
  });
  it('knows which trains are researched', () => { expect(routeQuality('22102')).toBe('detailed'); expect(routeQuality('56833')).toBe('generated'); const c = routeQualityCounts(); expect(c.total).toBe(trains.length); expect(c.detailed + c.generated).toBe(c.total); });
  it('gives each class its own coaches, engine first, labels unique', async () => { const kinds: Record<string, string> = { '12301': 'ac3', '12002': 'chair', '12216': 'ac3', '56824': 'general', '47215': 'general', '16346': 'sleeper' }; for (const [no, k] of Object.entries(kinds)) { const c = (await store.route(no)).consist; expect(c.approx).toBe(true); expect(c.coaches[0].kind).toBe('loco'); expect(new Set(c.coaches.map((q) => q.label)).size, no).toBe(c.coaches.length); expect(c.coaches.filter((q) => q.kind === k).length, no).toBeGreaterThan(5); } });
  it('refuses unknown trains', async () => { await expect(store.route('99999')).rejects.toThrow(/not in the timetable/); });
});
