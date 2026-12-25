import { afterEach, describe, expect, it, vi } from 'vitest';
import { createLiveSync, createSim } from '../../src/sim';
import { createGpsProvider, stationFix } from '../../src/sim/providers';
import { createHttpProvider, readFix, type HttpConfig } from '../../src/sim/providers/http';
import { DAY1, ist, route as base, track } from './fixture';
const t0 = ist('2026-12-25T19:10'), sim = () => createSim(route, track, DAY1, { persist: false }), route = { ...base, passing: [...sim0().map((s, i) => ({ code: base.stops[i].code, name: base.stops[i].name, s })), { code: 'ALU', name: 'Ariyalur', s: 230000 }] };
function sim0() { return [...createSim(base, track, DAY1, { persist: false }).stationS]; }
const point = (s: number, t: number, o = {}) => { const p = track.latLonAt(s); return { lat: p.lat, lon: p.lon, accuracy: 20, speed: null, timeMs: t, ...o }; };
afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

describe('gps', () => {
  it('turns a phone in the middle of the train into the front of the train, with speed from the slope', () => { const g = createGpsProvider(route, track); let f = null; for (let k = 0; k < 5; k++) f = g.push(point(300000 + k * 125, t0 + k * 5000)); expect(f!.s).toBeCloseTo(300500 + 286.3, -1); expect(f!.speed).toBeCloseTo(25, 0); g.setCoach(0); expect(g.push(point(300625, t0 + 25000))!.s).toBeCloseTo(300637, -1); expect(g.status).toBe('on'); });
  it('drops vague, distant and impossible points', () => { const g = createGpsProvider(route, track); expect(g.push(point(300000, t0, { accuracy: 900 }))).toBeNull(); const p = track.latLonAt(300000); expect(g.push({ lat: p.lat + 0.2, lon: p.lon + 0.2, accuracy: 10, speed: 0, timeMs: t0 })).toBeNull(); expect(g.status).toBe('away'); expect(g.offLine).toBeGreaterThan(1500); expect(g.push(point(300000, t0 + 1000))).not.toBeNull(); expect(g.push(point(309000, t0 + 6000))).toBeNull(); });
  it('asks the phone only when started, and reports a refusal', () => { const watchPosition = vi.fn((_ok: unknown, no: (e: { code: number }) => void) => { queueMicrotask(() => no({ code: 1 })); return 7; }), clearWatch = vi.fn(); vi.stubGlobal('navigator', { geolocation: { watchPosition, clearWatch } }); const g = createGpsProvider(route, track); expect(watchPosition).not.toHaveBeenCalled(); g.start(); expect(g.status).toBe('asking'); return Promise.resolve().then(() => { expect(g.status).toBe('denied'); expect(clearWatch).toHaveBeenCalledWith(7); }); });
});
describe('user', () => {
  it('halts and small stations both work', () => { const s = sim(); expect(stationFix(route, s.stopS, 'TPJ', 'passed', t0)).toMatchObject({ source: 'user', stop: 2, event: 'departed' }); expect(stationFix(route, s.stopS, 'ALU', 'passed', t0, 3)).toMatchObject({ s: 230000 + s.stopS[0] - s.stationS[0], asOfMs: t0 - 180000 }); expect(stationFix(route, s.stopS, 'XX', 'passed', t0)).toBeNull(); });
});
describe('http adapter', () => {
  const c: HttpConfig = { enabled: true, label: 'P', url: 'https://x.test/{no}/{yyyymmdd}?k={key}', key: 'a b', headers: { K: '{key}' }, map: { delayMin: 'd.0.late', asOf: 'at', lat: 'p.lat', lon: 'p.lon' } };
  it('reads delay, position and three kinds of time', () => { expect(readFix({ d: [{ late: '12' }], at: t0 / 1000 }, c, t0 + 5000, route, track)).toMatchObject({ source: 'reported', delayMin: 12, asOfMs: t0 }); expect(readFix({ p: track.latLonAt(300000), at: new Date(t0).toISOString() }, c, t0 + 5000, route, track)!.s).toBeCloseTo(300286, -1); expect(readFix({ d: [{}] }, c, t0, route, track)).toBeNull(); expect(readFix(null, c, t0, route, track)).toBeNull(); });
  it('is silent until configured, then calls the user’s own address at most once per interval', async () => { let cfg: string | null = null; vi.stubGlobal('localStorage', { getItem: () => cfg }); const get = vi.fn(async () => new Response(JSON.stringify({ d: [{ late: 7 }], at: t0 }))), p = createHttpProvider(route, track, get as never); expect(p.available()).toBe(false); expect(await p.fetch('22102', DAY1, t0)).toBeNull(); expect(get).not.toHaveBeenCalled(); cfg = JSON.stringify(c); expect(await p.fetch('22102', DAY1, t0)).toMatchObject({ delayMin: 7 }); await p.fetch('22102', DAY1, t0 + 5000); expect(get).toHaveBeenCalledTimes(1); expect(get.mock.calls[0]).toMatchObject(['https://x.test/22102/20261225?k=a%20b', { headers: { K: 'a b' } }]); });
});
describe('live sync', () => {
  it('applies taps and GPS, but leaves a scrubbed ride alone', () => { vi.useFakeTimers(); let now = t0; const s = sim(), live = createLiveSync({ route, track, sim: s, now: () => now, real: () => t0 }); s.state(now); live.gps.push(point(s.sample(t0).s - 286 - 2000, t0, { speed: 25 })); expect(s.state(t0).source).toBe('gps'); live.clear(); now = t0 + 5 * 3600000; live.gps.push(point(400000, t0 + 60000)); expect(s.state(now).source).toBe('timetable'); now = t0; expect(live.station('TPJ', 'passed', 10).ok).toBe(true); expect(s.departureMs(2)).toBe(t0 - 600000); live.dispose(); });
});
