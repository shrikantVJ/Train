/**
 * A running-status service that the USER has signed up for. Off until configured; no service is built in and none is called by default.
 * Save this JSON under localStorage 'khidki.http' (the settings screen can write it with setHttpConfig):
 *   { "enabled": true, "label": "My provider", "url": "https://api.example.com/live/{no}?date={date}&key={key}", "key": "...",
 *     "headers": { "X-Api-Key": "{key}" }, "everySec": 120,
 *     "map": { "delayMin": "data.delay", "asOf": "data.updated_at", "lat": "data.lat", "lon": "data.lng", "station": "data.current_station.code", "speedKmh": "data.speed" } }
 * {no} train number, {date} 2026-12-25, {yyyymmdd} 20261225, {dd-mm-yyyy} 25-12-2026, {key} the key. Paths are dotted, with numbers for list items.
 * Give at least delayMin, or lat and lon. asOf may be seconds, milliseconds or ISO text; without it the answer counts as "now".
 * The key sits in this browser's storage in plain text: use a restricted key. The service must allow calls from a web page (CORS) and its terms must allow this use.
 */
import type { LiveFix, PositionProvider, RouteData, RouteTrack } from '../../core/contracts';
import { projectLatLon, trainLength } from '../stops';
import { MAX_OFF_LINE } from './gps';

export interface HttpConfig { enabled: boolean; label?: string; url: string; key?: string; headers?: Record<string, string>; everySec?: number; map: { delayMin?: string; asOf?: string; lat?: string; lon?: string; station?: string; speedKmh?: string } }
const KEY = 'khidki.http';
export function getHttpConfig(): HttpConfig | null { try { const c = JSON.parse(globalThis.localStorage?.getItem(KEY) ?? 'null'); return c && typeof c.url === 'string' && c.map ? c : null; } catch { return null; } }
export function setHttpConfig(c: HttpConfig | null): void { if (c) localStorage.setItem(KEY, JSON.stringify(c)); else localStorage.removeItem(KEY); }
export const pick = (o: unknown, path?: string): unknown => (path ? path.split('.').reduce<unknown>((x, k) => (x !== null && typeof x === 'object' && Object.hasOwn(x, k) ? (x as Record<string, unknown>)[k] : undefined), o) : undefined);
const num = (v: unknown) => { const x = typeof v === 'number' ? v : typeof v === 'string' && v.trim() !== '' ? Number(v) : NaN; return Number.isFinite(x) ? x : undefined; };
const when = (v: unknown, now: number) => { const x = num(v), t = x !== undefined ? (x < 1e11 ? x * 1000 : x) : typeof v === 'string' ? Date.parse(v) : NaN; return Number.isFinite(t) ? Math.min(t, now) : now; };
export function readFix(json: unknown, c: HttpConfig, now: number, route: RouteData, track: RouteTrack): LiveFix | null {
  const m = c.map, asOfMs = when(pick(json, m.asOf), now), lat = num(pick(json, m.lat)), lon = num(pick(json, m.lon)), kmh = num(pick(json, m.speedKmh)), delayMin = num(pick(json, m.delayMin)), base = { source: 'reported' as const, asOfMs, note: c.label ?? 'Reported by your provider' };
  if (lat !== undefined && lon !== undefined && (lat || lon)) { const q = projectLatLon(route, track, lat, lon); if (q.off <= MAX_OFF_LINE) return { ...base, s: q.s + trainLength(route) / 2, ...(kmh !== undefined && kmh >= 0 && kmh < 220 ? { speed: kmh / 3.6 } : {}) }; }
  if (delayMin !== undefined && Math.abs(delayMin) < 1440) return { ...base, delayMin }; const code = pick(json, m.station), p = route.passing.find((x) => x.code === code); return p ? { ...base, s: p.s + trainLength(route) / 2 } : null;
}
export function createHttpProvider(route: RouteData, track: RouteTrack, get: typeof fetch = (...a) => fetch(...a)): PositionProvider {
  let at = -Infinity, last: LiveFix | null = null;
  return {
    id: 'http', get label() { return getHttpConfig()?.label ?? 'Your status service'; }, available: () => !!getHttpConfig()?.enabled,
    async fetch(no, runDate, now) {
      const c = getHttpConfig(); if (!c?.enabled) return null; if (now - at < Math.max(30, c.everySec ?? 120) * 1000 && now >= at) return last; at = now; const [y, m, d] = runDate.split('-'), v: Record<string, string> = { no, date: runDate, yyyymmdd: y + m + d, 'dd-mm-yyyy': `${d}-${m}-${y}`, key: c.key ?? '' }, put = (t: string, enc: boolean) => t.replace(/\{([\w-]+)\}/g, (a, k) => (k in v ? (enc ? encodeURIComponent(v[k]) : v[k]) : a));
      const url = put(c.url, true); if (!/^https:\/\//.test(url)) return null; const headers = Object.fromEntries(Object.entries(c.headers ?? {}).map(([k, x]) => [k, put(x, false)]));
      try { const r = await get(url, { headers, credentials: 'omit', referrerPolicy: 'no-referrer', signal: AbortSignal.timeout(12000) }); if (!r.ok) return (last = null); return (last = readFix(await r.json(), c, now, route, track)); } catch { return (last = null); }
    },
  };
}
