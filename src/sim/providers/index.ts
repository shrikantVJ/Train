/**
 * Every source of a real position, behind one switch.
 *   const live = createLiveSync({ route, track, sim, now });
 *   button "Use my GPS":      live.gps.start()           (only from a tap: it makes the phone ask)
 *   button "Just passed X":   live.station('ALU', 'passed')
 *   "Forget it":              live.clear()
 * Accepted fixes go to sim.applyFix and to onFix. Real sources are used only while the ride clock shows the present; a scrubbed ride is left alone.
 */
import type { Bus, LiveFix, PositionProvider, RouteData, RouteTrack } from '../../core/contracts';
import type { FixResult, SimFix, TrainSim } from '../index';
import { createGpsProvider, type GpsProvider } from './gps';
import { createHttpProvider } from './http';
import { stationChoices, stationFix, type StationEvent } from './user';

export interface LiveSync {
  readonly gps: GpsProvider; readonly providers: PositionProvider[]; register(p: PositionProvider): void;
  station(code: string, event: StationEvent, agoMin?: number): FixResult; choices(count?: number): ReturnType<typeof stationChoices>; report(delayMin: number): FixResult; clear(): void;
  /** ask every available source now */ poll(): Promise<void>; onFix(f: (x: LiveFix, r: FixResult) => void): () => void; dispose(): void;
}
export function createLiveSync(o: { route: RouteData; track: RouteTrack; sim: TrainSim; now(): number; bus?: Bus; everyMs?: number; real?(): number }): LiveSync {
  const { route, track, sim } = o, real = o.real ?? Date.now, gps = createGpsProvider(route, track), list: PositionProvider[] = [gps, createHttpProvider(route, track)], subs = new Set<(x: LiveFix, r: FixResult) => void>(), present = () => Math.abs(o.now() - real()) < 90000; let seen = '';
  function apply(f: SimFix): FixResult { const r = sim.applyFix(f, o.now()); if (r.ok) o.bus?.emit('sync', f); subs.forEach((s) => s(f, r)); return r; }
  const auto = (f: LiveFix) => { const id = `${f.source}${f.asOfMs}`; if (id === seen || !present()) return; seen = id; apply(f); }; const off = gps.onFix(auto);
  async function poll() { if (!present()) return; for (const p of list) if (p !== gps && p.available()) try { const f = await p.fetch(route.trainNo, sim.runDate, o.now()); if (f) auto(f); } catch (e) { console.warn(`[live:${p.id}]`, e); } }
  const timer = setInterval(() => void poll(), o.everyMs ?? 60000); void poll();
  return {
    gps, providers: list, register: (p) => { list.push(p); }, poll, choices: (n) => stationChoices(route, sim.sample(o.now()).s, n), report: (delayMin) => apply({ source: 'user', asOfMs: o.now(), delayMin, note: `You said ${Math.round(delayMin)} min late` }), clear: () => sim.clearFix(),
    station(code, event, ago = 0) { const f = stationFix(route, sim.stopS, code, event, o.now(), ago); return f ? apply(f) : { ok: false, reason: 'station not on this route' }; }, onFix: (f) => (subs.add(f), () => { subs.delete(f); }), dispose() { clearInterval(timer); off(); gps.stop(); },
  };
}
export { createGpsProvider, type GpsProvider, type GpsStatus } from './gps'; export { getHttpConfig, setHttpConfig, type HttpConfig } from './http'; export { stationChoices, stationFix, type StationEvent } from './user';
