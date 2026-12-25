/** Checks one train end to end the way the app does: data store -> track -> sim. Bundled and run by coverage.mjs. */
import { readdirSync } from 'node:fs';
import { createDataStore } from '../../src/data';
import * as Data from '../../src/data';
import { isNarrow } from '../../src/data/consists';
import { createRouteTrack, createSim } from '../../src/sim';
export const store = createDataStore();
export const quality = (no: string) => (Data as any).routeQuality?.(no) ?? 'generated';
/** Every packed model counts as known, so a new vehicle needs no change here. */
const ASSETS = new Set(readdirSync('public/assets').filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)));
export interface Row { no: string; type: string; bad: string[]; warn: string[]; ms: number; [k: string]: unknown }
export async function check(no: string, type: string, official: number | null): Promise<Row> {
  const bad: string[] = [], warn: string[] = [], a0 = performance.now(), R: Row = { no, type, bad, warn, ms: 0 };
  try {
    const r = await store.route(no); R.ms = performance.now() - a0; const p = r.points, n = p.length / 3, t = createRouteTrack(r), L = t.length;
    let steep = 0, uneven = 0, lo = 1e9, hi = -1e9; for (let i = 0; i < p.length; i++) if (!Number.isFinite(p[i])) { bad.push('points not finite'); break; }
    for (let i = 0; i < n; i++) { const y = p[i * 3 + 2]; lo = Math.min(lo, y); hi = Math.max(hi, y); if (i) { steep = Math.max(steep, Math.abs(y - p[i * 3 - 1]) / r.step); const d = 111195 * Math.hypot(p[i * 3] - p[i * 3 - 3], (p[i * 3 + 1] - p[i * 3 - 2]) * Math.cos((p[i * 3] * Math.PI) / 180)); uneven = Math.max(uneven, Math.abs(d - r.step)); } }
    if (uneven > 5) bad.push(`uneven step ${uneven.toFixed(1)}`); const ng = isNarrow(no); if (steep > (ng ? 1 / 32.5 : 1 / 36)) bad.push(`grade 1 in ${(1 / steep).toFixed(0)}`);
    // radius from headings 120 m apart, every 60 m, straight from the samples
    let k = 0; const fr = {} as any, H: number[] = []; for (let s = 140, i = 0; s < L - 100; s += 60, i++) { const h = t.frameAt(s, fr).heading; H.push(h); if (i > 1) { const d = h - H[i - 2], q = Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) / 120; if (q > k) k = q; } } R.radius = Math.round(1 / Math.max(k, 1e-6)); if (1 / k < (ng ? 60 : 150)) bad.push(`radius ${(1 / k).toFixed(0)} m`);
    const S = r.stops, km = S[S.length - 1].km - S[0].km, first = r.passing[0]?.s ?? 0, last = r.passing[r.passing.length - 1]?.s ?? L, geo = (last - first) / 1000; R.km = km; R.geo = +geo.toFixed(1); R.official = official; R.grade = +(1 / Math.max(steep, 1e-6)).toFixed(0); R.top = Math.round(hi); R.n = S.length;
    if (km > 3 && (geo < 0.6 * km || geo > 1.6 * km)) bad.push(`drawn line is ${geo.toFixed(0)} km, should be ${km}`); else if (geo > 5 && Math.abs(geo / km - 1) > 0.25) warn.push(`length ${geo.toFixed(0)} km against ${km} timetable`); if (official && Math.abs(geo / official - 1) > 0.25 && Math.abs(geo - official) > 5) warn.push(`length ${geo.toFixed(0)} km against ${official} published`);
    if (S.length < 2) bad.push('under 2 stops'); for (let i = 1; i < S.length; i++) if (S[i].km < S[i - 1].km || (S[i].arr ?? 1e9) < (S[i - 1].dep ?? 0)) { bad.push('stops not in order'); break; }
    let prev = -1; for (const q of r.passing) { if (q.s < prev || q.s > L) { bad.push('stations not in order'); break; } prev = q.s; }
    if (r.biomes[0].s0 !== 0 || Math.abs(r.biomes[r.biomes.length - 1].s1 - L) > 1) bad.push('biomes do not cover the line'); for (let i = 1; i < r.biomes.length; i++) if (r.biomes[i].s0 !== r.biomes[i - 1].s1) { bad.push('biome gap'); break; }
    for (const f of r.features) if (!(f.s0 >= 0 && f.s1 <= L && f.s1 >= f.s0)) { bad.push(`feature ${f.type} out of range`); break; } R.rivers = r.features.filter((f) => f.type === 'bridge').length; R.towns = r.features.filter((f) => f.type === 'town' && f.params?.pop).length;
    for (const q of S) if (!r.stations[q.code]) { bad.push(`no layout for ${q.code}`); break; }
    const c = r.consist.coaches; R.coaches = c.length; const gap = r.sources.find((q) => q.includes('drawn as a straight line')); if (gap) warn.push(gap); R.quality = quality(no); if (c.length < 4 || c[0].kind !== 'loco') bad.push('consist'); if (c.some((q) => !ASSETS.has(q.asset))) bad.push('unknown asset'); if (new Set(c.map((q) => q.label)).size !== c.length) warn.push('coach labels repeat');
    const now = Date.parse('2026-12-25T12:00:00+05:30'), sim = createSim(r, t, '2026-12-25', { persist: false, nowMs: now }), e = sim.state(sim.runEndMs + 1000), mid = { s: 0 };
    if (e.status !== 'arrived' || Math.abs(e.s - sim.stopS[S.length - 1]) > 1) bad.push(`does not arrive (${e.status})`); let sp = -1, v = 0; for (let i = 0; i <= 60; i++) { const q = sim.sample(sim.runStartMs + ((sim.runEndMs - sim.runStartMs) * i) / 60); if (!Number.isFinite(q.s) || q.s < sp - 1) { bad.push('position runs backwards'); break; } sp = q.s; v = Math.max(v, q.speed * 3.6); } R.vmax = Math.round(v); void mid; if (v > 165) warn.push(`needs ${v.toFixed(0)} km/h to keep time`);
    let same = 0; for (let i = 1; i < S.length; i++) if (sim.stationS[i] - sim.stationS[i - 1] < 150) same++; if (same) warn.push(`${same} pairs of stops on one spot`);
  } catch (e) { bad.push(`throws: ${String((e as Error).message ?? e).slice(0, 90)}`); }
  R.total = performance.now() - a0; return R;
}
