import type { RouteData, Stop } from './contracts';

const cache = new WeakMap<RouteData, Map<Stop, number>>();
/**
 * Where a stop really is along our track, in metres. Published km differ from the drawn line by up to 1% (14 km at Pune on 22102),
 * so nothing in the world may use stop.km for placement: always ask here.
 */
export function stopS(route: RouteData, stop: Stop): number { let m = cache.get(route); if (!m) cache.set(route, (m = solve(route))); return m.get(stop) ?? stop.km * 1000; }
function solve(route: RouteData): Map<Stop, number> {
  const out = new Map<Stop, number>(), named = new Map<string, number>(), p = route.points, n = p.length / 3, L = (n - 1) * route.step, S = route.stops, k0 = S[0]?.km ?? 0, kT = Math.max(1, (S[S.length - 1]?.km ?? 1) - k0); for (const q of route.passing) if (!named.has(q.code)) named.set(q.code, q.s); let prev = 0;
  for (const q of S) {
    const want = ((q.km - k0) / kT) * L, hit = named.get(q.code); let s = hit !== undefined && hit >= prev && Math.abs(hit - want) < Math.max(40000, L * 0.08) ? hit : -1;
    if (s < 0) { const w = Math.max(25000, L * 0.06), a = Math.max(0, Math.floor(Math.max(prev, want - w) / route.step)), b = Math.min(n - 1, Math.ceil((want + w) / route.step)), c = Math.cos((q.lat * Math.PI) / 180); let best = Infinity; for (let i = a; i <= b; i++) { const d = (p[i * 3] - q.lat) ** 2 + ((p[i * 3 + 1] - q.lon) * c) ** 2; if (d < best) { best = d; s = i * route.step; } } if (best > 0.005 || s < 0) s = Math.max(prev, Math.min(L, want)); }
    out.set(q, s); prev = s;
  }
  return out;
}
