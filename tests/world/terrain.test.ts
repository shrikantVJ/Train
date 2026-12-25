import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'; import fs from 'node:fs'; import zlib from 'node:zlib';
import type { RouteData } from '../../src/core/contracts'; import { createRouteTrack } from '../../src/sim/routeTrack'; import { HeightField, newSample } from '../../src/world/terrain/heightField'; import { RealLand } from '../../src/world/terrain/realLand'; import { parcelAt, setFieldContext, CROP_LOOKS, type Parcel } from '../../src/world/terrain/fields';

const r = JSON.parse(zlib.gunzipSync(fs.readFileSync('public/data/route_22102.json.gz')).toString()) as RouteData, track = createRouteTrack(r); let hf: HeightField;
beforeAll(async () => { vi.stubGlobal('document', { getElementById: () => null }); vi.stubGlobal('fetch', async (p: string) => new Response(fs.readFileSync(`public/${String(p).replace(/^.*(terrain\/)/, '$1')}`))); const land = await RealLand.load('22102'); expect(land).toBeTruthy(); hf = new HeightField(r, track, land); }); afterAll(() => vi.unstubAllGlobals());
const spots = [40_000, 120_000, 420_000, 620_000, 780_000, 900_000, 1_010_000, 1_150_000, 1_300_000, 1_430_000, 1_610_000];

describe('land along 22102', () => {
  it.each(spots)('is smooth and stays off the track at %i m', (s0) => {
    const q = { x: 0, y: 0, z: 0 }, o = newSample(); let worst = 0;
    for (const side of [-1, 1]) for (let s = s0; s < s0 + 1200; s += 300) { let last = NaN; for (let d = 60; d < 2600; d += 2) { track.at(s, side * d, 0, q); hf.sample(q.x, q.z, s, o); expect(Number.isFinite(o.h)).toBe(true); if (last === last && o.rock < 0.2 && d > 440) worst = Math.max(worst, Math.abs(o.h - last)); last = o.h; for (const v of [o.field, o.rock, o.wet, o.veg]) { expect(v).toBeGreaterThanOrEqual(0); expect(v).toBeLessThanOrEqual(1); } } }
    expect(worst).toBeLessThan(5); // metres over a 2 m step
    if (!hf.inTunnel(s0)) { track.at(s0, 2.65, 0, q); expect(hf.sample(q.x, q.z, s0, o).h).toBeLessThan(q.y - 0.5); }
  });
  it('builds ground fast enough to stream', () => { const q = { x: 0, y: 0, z: 0 }, o = newSample(); hf.sample(0, 0, 0, o); let n = 0; const t0 = performance.now(); for (let d = 100; d < 4000; d += 40) for (let e = 0; e < 40; e++) { track.at(1_065_000 + e * 40, d, 0, q); hf.sample(q.x, q.z, 1_065_000, o); n++; } const us = ((performance.now() - t0) / n) * 1000; console.log(`terrain sample ${us.toFixed(1)} us`); expect(us).toBeLessThan(150); });
});
describe('parcels', () => {
  it('have a known crop, and a boundary where the parcel changes', () => {
    setFieldContext(() => 'deccan_plateau'); let prev: Parcel | null = null; for (let x = 0; x < 3000; x += 0.5) { const p = parcelAt(x, 777, 'deccan_plateau', {} as Parcel); expect(CROP_LOOKS[p.crop]).toBeTruthy(); if (prev && prev.id !== p.id) expect(Math.min(p.edge, prev.edge)).toBeLessThan(0.6); prev = p; } setFieldContext(null);
  });
});
