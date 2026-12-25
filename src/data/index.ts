/** Data store: every train in India from three small packed files, plus hand-tuned route files where they exist. See docs/DATA.md. */
import { getJson } from '../assets/files';
import type { DataStore, RouteData } from '../core/contracts';
import { Network } from './network'; import { getBytes, unpackDem, type Dem } from './pack'; import { buildRoute, type City, type River } from './route';
/** Trains with a sourced, full-detail route in public/data/route_<no>.json.gz. The list is public/data/detailed.json: add a number there once its file exists. */
export const DETAILED = new Set(['22102']); let listed: Promise<unknown> | null = null, total = 0;
const loadList = () => (listed ??= getJson<{ routes: string[] }>('data/detailed.json').then((j) => { for (const no of j.routes) DETAILED.add(no); }).catch((e) => console.warn('detailed.json not read', e)));
/** 'detailed' = researched stations, coaches and landmarks; 'generated' = real line and timetable, everything beside the line estimated by rule. Right as soon as trains() has resolved. */
export const routeQuality = (no: string): 'detailed' | 'generated' => (DETAILED.has(no.trim()) ? 'detailed' : 'generated');
export const routeQualityCounts = () => ({ total, detailed: DETAILED.size, generated: Math.max(0, total - DETAILED.size) });

export function createDataStore(): DataStore {
  let net: Network | null = null, netP: Promise<Network> | null = null, extra: Promise<[Dem, River[], City[]]> | null = null, busy: Uint32Array | null = null, buf = new Float32Array(0); const routes = new Map<string, Promise<RouteData>>(), none = new Float32Array(0);
  const load = () => (netP ??= Promise.all([getBytes('data/india.bin.gz'), loadList()]).then(([b]) => { net = new Network(b); total = net.trains.length; return net; }).catch((e) => { netP = null; throw e; }));
  const find = (N: Network, no: string) => { const t = N.index.get(no.trim()); if (t === undefined) throw new Error(`Train ${no} is not in the timetable`); return t; };
  async function make(no: string): Promise<RouteData> {
    const N = await load(), t = find(N, no); if (DETAILED.has(no)) { try { return await getJson<RouteData>(`data/route_${no}.json.gz`); } catch (e) { DETAILED.delete(no); console.warn('detailed route missing, building one', e); } }
    extra ??= Promise.all([getBytes('data/dem.bin.gz').then(unpackDem), getJson<River[]>('data/rivers.json.gz').catch(() => [] as River[]), getJson<City[]>('data/cities.json').catch(() => [] as City[])]).catch((e) => { extra = null; throw e; }); const [dem, rivers, cities] = await extra;
    if (!busy) { busy = new Uint32Array(N.code.length); for (let q = 0; q < N.trains.length; q++) for (const r of N.rowsOf(q)) busy[N.sqSt[r]]++; }
    return buildRoute(N, dem, rivers, cities, t, busy);
  }
  const route = (no: string) => { let p = routes.get(no); if (!p) { p = make(no); routes.set(no, p); p.catch(() => routes.delete(no)); if (routes.size > 4) routes.delete(routes.keys().next().value!); } return p; };
  return {
    route,
    async trains() { return (await load()).trains; },
    async stops(no) { const N = await load(); if (DETAILED.has(no)) { const r = await route(no).catch(() => null); if (r) return r.stops; } return N.stops(find(N, no)); },
    positions(nowMs, out) { if (!net) { void load().catch(() => {}); return { count: 0, data: out ?? none }; } if (!out || out.length < 4) { if (!buf.length) buf = new Float32Array(net.trains.length * 4 * 2); out = buf; } return { count: net.positions(nowMs, out), data: out }; },
  };
}
