import { afterEach, describe, expect, it, vi } from 'vitest'; import fs from 'node:fs';
import type { Stop } from '../../src/core/contracts'; import { cleanPnr, lookupPnr, providers, type PnrProvider } from '../../src/pnr'; import { sunHeight, whereNow } from '../../src/ui/running'; import { hm, runDays, spanMin } from '../../src/ui/dom'; import { crop } from '../../src/ui/crop'; import { progressOf } from '../../src/ui/progress';
afterEach(() => vi.restoreAllMocks());
const PNR = '4512' + '367890', fake = (f: PnrProvider['lookup'], on = true): PnrProvider => ({ id: 'x', label: 'X', available: () => on, lookup: f });
describe('PNR', () => {
  it('accepts exactly ten digits', () => { expect(cleanPnr(PNR)).toBe(PNR); expect(cleanPnr('451-236 7890')).toBe(PNR); for (const bad of ['', '123', PNR + '1', 'abcdefghij', '451236789O', '٤٥١٢٣٦٧٨٩٠']) expect(cleanPnr(bad)).toBeNull(); });
  it('ships with no provider', async () => { expect(providers).toHaveLength(0); expect(await lookupPnr(PNR)).toEqual({ ok: false, reason: 'no-provider' }); });
  it('never asks a provider that is off, or about a bad number', async () => { const f = vi.fn(async () => null); await lookupPnr(PNR, [fake(f, false)]); await lookupPnr('12', [fake(f)]); expect(f).not.toHaveBeenCalled(); });
  it('sends, logs and stores nothing', async () => {
    const net = vi.fn(), store = vi.fn(); vi.stubGlobal('fetch', net); vi.stubGlobal('localStorage', { setItem: store, getItem: () => null }); const logs = (['log', 'warn', 'error', 'info', 'debug'] as const).map((k) => vi.spyOn(console, k).mockImplementation(() => {}));
    await lookupPnr(PNR); const r = await lookupPnr(PNR, [fake(async (p) => { throw new Error(`bad ${p}`); })]); expect(r).toEqual({ ok: false, reason: 'failed' }); expect(JSON.stringify(r)).not.toContain(PNR); expect(net).not.toHaveBeenCalled(); expect(store).not.toHaveBeenCalled(); logs.forEach((l) => expect(l).not.toHaveBeenCalled()); vi.unstubAllGlobals();
  });
  it('has no way out in its source', () => { expect(fs.readFileSync('src/pnr/index.ts', 'utf8')).not.toMatch(/fetch\(|XMLHttp|sendBeacon|console\.|localStorage|sessionStorage|location\./); });
  it('returns a seat from an approved provider', async () => { const seat = { train: '22102', date: '2026-12-25', coach: 'S5', berth: 39 }; expect(await lookupPnr(PNR, [fake(async () => seat)])).toEqual({ ok: true, seat }); });
});
const S = (km: number, arr: number | null, dep: number | null) => ({ code: String(km), name: String(km), lat: 0, lon: 0, km, arr, dep }) as Stop, run = [S(0, null, 960), S(100, 1080, 1085), S(300, 1500, null)], at = (day: string, m: number) => Date.parse(`${day}T00:00:00+05:30`) + m * 60000;
describe('where a train should be', () => {
  it('moves between stops, waits at them and crosses midnight', () => { const a = whereNow(run, 127, at('2026-12-25', 1020))!; expect(a.state).toBe('running'); expect(a.km).toBeCloseTo(50); expect(a.kmh).toBeCloseTo(50); expect(whereNow(run, 127, at('2026-12-25', 1082))!.halted).toBe(true); expect(whereNow(run, 127, at('2026-12-26', 30))!.next).toBe(2); });
  it('respects running days', () => { const fri = 1 << 5; expect(whereNow(run, fri, at('2026-12-25', 1020))!.state).toBe('running'); const w = whereNow(run, fri, at('2026-12-26', 1020))!; expect(w.state).toBe('waiting'); expect(w.inMin).toBeCloseTo(6 * 1440 - 60); });
  it('knows day from night', () => { expect(sunHeight(at('2026-12-25', 740), 12, 78)).toBeGreaterThan(0.8); expect(sunHeight(at('2026-12-25', 20), 12, 78)).toBeLessThan(-0.8); expect(Math.abs(sunHeight(at('2026-12-25', 1078), 9.9, 78.1))).toBeLessThan(0.08); });
});
describe('small things', () => {
  it('writes times and days plainly', () => { expect(hm(1445)).toBe('00:05'); expect(spanMin(61)).toBe('1 h 1 min'); expect(spanMin(120)).toBe('2 h'); expect(runDays(0)).toContain('not known'); expect(runDays(1 << 5)).toBe('Runs Fri'); });
  it('crops to the centre', () => { expect(crop(400, 900, 1)).toEqual({ x: 0, y: 250, w: 400, h: 400 }); expect(crop(1600, 900, 0.8).h).toBe(900); });
  it('progress never goes back or claims to be done', () => { expect(progressOf(5, 10, 50, 0.4)).toBe(0.4); expect(progressOf(60, 60, 50, 0)).toBe(0.98); });
});
