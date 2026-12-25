import { describe, expect, it } from 'vitest';
import { typicalConsist, vandeSet } from '../../src/data/consists';
import { bogieOf, dimsOf, hasCab, hasPanto, isSet, liveryOf, ownPaint } from '../../src/world/train/consist';
import { gunzipSync } from 'node:zlib'; import { readFileSync } from 'node:fs';
const route = (no: string) => JSON.parse(gunzipSync(readFileSync(`public/data/route_${no}.json.gz`)).toString());
describe('Vande Bharat trainset', () => {
  it('has a cab at each end, no engine, and pantographs where the published formation puts them', () => {
    for (const [n, pan] of [[8, [3, 6]], [16, [3, 6, 11, 14]], [20, [3, 6, 11, 15, 18]]] as const) { const c = vandeSet(n); expect(c.length).toBe(n); expect(c[0]).toMatchObject({ kind: 'loco', asset: 'vande_dtc' }); expect(c[n - 1].asset).toBe('vande_dtc'); expect(c.flatMap((q, i) => (hasPanto(q.asset) ? [i + 1] : []))).toEqual(pan); expect(new Set(c.map((q) => q.label)).size).toBe(n); }
  });
  it('is what an estimated Vande Bharat gets', () => { const c = typicalConsist('vandebharat', { no: '20901', name: 'Vande Bharat', km: 520, durMin: 330, depMin: 360 }); expect(c.coaches.length).toBe(16); expect(c.coaches.every((q) => isSet(q.asset))).toBe(true); });
  it('knows its size, bogie and four paints', () => { const q = vandeSet(8)[0]; expect(dimsOf(q)).toMatchObject({ length: 24, width: 3.24 }); expect(bogieOf(q)).toBe('bogie_fiat'); expect(hasCab(q.asset)).toBe(true); for (const l of ['vandebharat', 'vandebharat_orange']) expect(Object.keys(liveryOf(l)!).sort()).toEqual(['a', 'b', 'c', 'd']); });
  it('the WAP-5 has two axle bogies and its own paint', () => { const q = { label: 'WAP-5', kind: 'loco' as const, asset: 'wap5' }; expect(dimsOf(q).length).toBeCloseTo(18.162); expect(bogieOf(q)).toBe('wap5_bogie'); expect(ownPaint('wap5') && hasPanto('wap5')).toBe(true); });
});
describe('great bridges in the detailed routes', () => {
  it('Chenab and Anji Khad carry their model and a deep valley under the main span', () => {
    const F = route('26401').features.filter((f: { type: string }) => f.type === 'bridge'), g = (k: string) => F.find((f: { params?: { great?: string } }) => f.params?.great === k), part = F.filter((f: { params?: { great?: string } }) => f.params?.great === 'part'), c = g('chenab'), a = g('anji'); expect(c && a).toBeTruthy(); expect(part.length).toBe(2);
    expect(c.params.archMid - 233.5).toBeGreaterThan(c.s0); expect(c.params.archMid + 233.5).toBeLessThan(c.s1); expect(a.params.pylonAt - a.s0).toBeCloseTo(328, 0); expect(a.s1 - a.params.pylonAt).toBeGreaterThan(183);
  });
  it('the arch stands on a straight', () => { const r = route('26401'), c = r.features.find((f: { params?: { great?: string } }) => f.params?.great === 'chenab'), P = r.points, i0 = Math.ceil((c.params.archMid - 233) / 100), i1 = Math.floor((c.params.archMid + 233) / 100), k = Math.cos((P[3 * i0] * Math.PI) / 180), h = (i: number) => Math.atan2((P[3 * i + 4] - P[3 * i + 1]) * k, P[3 * i + 3] - P[3 * i]); for (let i = i0; i < i1; i++) expect(Math.abs(h(i) - h(i0))).toBeLessThan(0.01); });
  it('the Godavari bridge has 28 bowstring spans', () => { const f = route('12841').features.find((q: { params?: { great?: string } }) => q.params?.great === 'godavari'); expect(Math.round((f.s1 - f.s0) / f.params.greatSpanM)).toBe(28); });
});
