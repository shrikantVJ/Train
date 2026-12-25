import type { LiveFix, PositionProvider, RouteData, RouteTrack } from '../../core/contracts';
import { coachOffset, projectLatLon, trainLength } from '../stops';

export type GpsStatus = 'off' | 'asking' | 'searching' | 'on' | 'away' | 'denied' | 'unavailable';
export interface GpsProvider extends PositionProvider {
  /** Call ONLY from a tap: this is what makes the phone ask for permission. */ start(): void; stop(): void; readonly status: GpsStatus; /** metres from the line at the last good point */ readonly offLine: number;
  /** which vehicle of the consist the phone is in (index in route.consist.coaches); null = middle of the train */ setCoach(i: number | null): void;
  onChange(f: () => void): () => void; onFix(f: (x: LiveFix) => void): () => void; /** feed a point by hand, for tests and replays */ push(p: GpsPoint): LiveFix | null;
}
export interface GpsPoint { lat: number; lon: number; accuracy: number; speed: number | null; timeMs: number }
export const MAX_OFF_LINE = 1500; const MAX_ACCURACY = 250, MAX_SPEED = 62, EVERY = 8000;

/** The phone's own position, matched to the track. Points stay on the device. */
export function createGpsProvider(route: RouteData, track: RouteTrack): GpsProvider {
  let status: GpsStatus = 'off', watch: number | null = null, offLine = NaN, ahead = trainLength(route) / 2, last: LiveFix | null = null, sent = 0; const hist: { t: number; s: number; acc: number }[] = [], ch = new Set<() => void>(), fx = new Set<(x: LiveFix) => void>();
  const set = (s: GpsStatus) => { if (s !== status) { status = s; ch.forEach((f) => f()); } }, geo = () => (globalThis.navigator as Navigator | undefined)?.geolocation;
  /** Speed: Doppler from the phone when it has one, else the slope over the last points. */
  function speed(p: GpsPoint) { if (p.speed !== null && Number.isFinite(p.speed) && p.speed >= 0 && p.speed < MAX_SPEED) return p.speed; const a = hist[0], b = hist[hist.length - 1]; if (!a || b.t - a.t < 8000 || Math.abs(b.s - a.s) < a.acc + b.acc) return a && b.t - a.t > 20000 ? 0 : undefined; const v = (b.s - a.s) / ((b.t - a.t) / 1000); return v >= 0 && v < MAX_SPEED ? v : undefined; }
  function push(p: GpsPoint): LiveFix | null {
    if (!(p.accuracy <= MAX_ACCURACY) || !Number.isFinite(p.lat + p.lon)) return null; const h = hist[hist.length - 1], hint = h && p.timeMs - h.t < 600000 ? h.s : null; if (h && p.timeMs <= h.t) return null; let q = hint === null ? projectLatLon(route, track, p.lat, p.lon) : projectLatLon(route, track, p.lat, p.lon, Math.max(0, hint - 5000), Math.min(track.length, hint + 40000)); if (q.off > MAX_OFF_LINE && hint !== null) q = projectLatLon(route, track, p.lat, p.lon);
    offLine = q.off; if (q.off > MAX_OFF_LINE) { hist.length = 0; last = null; set('away'); return null; }
    if (h && Math.abs(q.s - h.s) > MAX_SPEED * ((p.timeMs - h.t) / 1000) + p.accuracy + h.acc) { hist.length = 0; hist.push({ t: p.timeMs, s: q.s, acc: p.accuracy }); return null; }
    hist.push({ t: p.timeMs, s: q.s, acc: p.accuracy }); while (hist.length > 2 && p.timeMs - hist[0].t > 30000) hist.shift(); set('on'); last = { source: 'gps', asOfMs: p.timeMs, s: q.s + ahead, speed: speed(p), note: `within ${Math.round(p.accuracy)} m` }; if (last.speed === undefined) delete last.speed; if (p.timeMs - sent >= EVERY) { sent = p.timeMs; fx.forEach((f) => f(last!)); } return last;
  }
  return {
    id: 'gps', label: 'This phone’s GPS', available: () => !!geo(), fetch: async (_n, _r, now) => (last && now - last.asOfMs < 120000 ? last : null), get status() { return status; }, get offLine() { return offLine; }, push,
    start() { const g = geo(); if (!g) return set('unavailable'); if (watch !== null) return; set('asking'); watch = g.watchPosition((p) => { if (status === 'asking') set('searching'); push({ lat: p.coords.latitude, lon: p.coords.longitude, accuracy: p.coords.accuracy, speed: p.coords.speed, timeMs: p.timestamp }); }, (e) => { if (e.code === 1) { this.stop(); set('denied'); } else if (status !== 'on') set('searching'); }, { enableHighAccuracy: true, maximumAge: 5000, timeout: 30000 }); },
    stop() { if (watch !== null) geo()?.clearWatch(watch); watch = null; hist.length = 0; last = null; sent = 0; set('off'); }, setCoach(i) { ahead = i === null ? trainLength(route) / 2 : coachOffset(route, i); }, onChange: (f) => (ch.add(f), () => { ch.delete(f); }), onFix: (f) => (fx.add(f), () => { fx.delete(f); }),
  };
}
