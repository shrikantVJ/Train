/** Builds a rideable route for any train straight from the network: real rail alignment, coarse real terrain, estimated everything else. */
import { biomeFor } from '../world/biomes';
import type { BiomeId, BiomeSpan, RouteData, RouteFeature, StationLayout } from '../core/contracts';
import { hash2 } from '../core/rng'; import { isNarrow, typicalConsist } from './consists'; import { profile, toCurve } from './curve'; import { isGap } from './gaps'; import { D2R, metres, type Network } from './network'; import type { Dem } from './pack';
const STEP = 100, LEAD = 1500, TAIL = 700, HILLS: Partial<Record<BiomeId, number>> = { ghats: 1 / 40, himalaya_foot: 1 / 40 };
/** [name, lat, lon, people], Natural Earth */
export type City = [name: string, lat: number, lon: number, people: number];
/** radius of the built-up area in metres, a rule of thumb: 2 km for 100,000 people, 6.5 km for a million, never over 16 km */
const builtUp = (people: number) => Math.min(16000, 650 * Math.sqrt(people / 1e4));
export type River = [name: string, rank: number, lat: number, lon: number];
const SMALL = 'Placed where the 9 km ground grid dips; not a mapped stream';
const inMumbai = (la: number, lo: number) => la > 18.88 && la < 19.33 && lo > 72.78 && lo < 73.06;

export function buildRoute(net: Network, dem: Dem, rivers: River[], cities: City[], t: number, busy: Uint32Array): RouteData {
  const tr = net.trains[t], ng = isNarrow(tr.no), { pts, at } = net.polyline(t), c = toCurve(pts, STEP, LEAD, TAIL, ng ? 200 : 300, at.filter((q) => net.halts(q.row, t)).map((q) => q.i)), { lat, lon, n } = c, len = (n - 1) * STEP;
  // chainage of every station: search forward from the previous one so loops and reversals stay in order
  const rows: { r: number; s: number }[] = []; let from = 0; const a0 = net.first[t], last = net.first[t + 1] - 1, total = net.dist[last] || 1;
  for (let r = a0; r <= last; r++) {
    const st = net.sqSt[r], la = net.lat[st], lo = net.lon[st], prev = rows[rows.length - 1], guess = prev ? prev.s + net.dist[r] - net.dist[r - 1] : LEAD, w = 6000 + 0.03 * total, i0 = Math.min(n - 1, Math.max(from, Math.floor((guess - w) / STEP))), i1 = Math.min(n - 1, Math.ceil((guess + w) / STEP)); let b = i0, bd = Infinity, bc = Infinity;
    // where a train turns back it passes some places twice, so being near the expected distance counts as well as being near the station
    for (let i = i0; i <= i1; i++) { const d = metres(la, lo, lat[i], lon[i]), c = d + 0.1 * Math.abs(i * STEP - guess); if (c < bc) { bc = c; bd = d; b = i; } }
    const s = Math.min(len, bd < 2500 ? b * STEP : Math.max(from * STEP, guess)); rows.push({ r, s }); from = Math.min(n - 1, Math.round(s / STEP) + (r < last ? 1 : 0));
  }
  let gapKm = 0; for (let r = a0; r < last; r++) if (isGap(net.code[net.sqSt[r]], net.code[net.sqSt[r + 1]])) gapKm += (net.dist[r + 1] - net.dist[r]) / 1000;
  // land
  const biomes: BiomeSpan[] = [], tiers = new Map<number, 1 | 2 | 3>(), tier = (st: number) => { let v = tiers.get(st); if (!v) tiers.set(st, (v = busy[st] >= 90 ? 1 : busy[st] >= 30 ? 2 : 3)); return v; };
  const town = new Uint8Array(n), big: { name: string; people: number; s0: number; s1: number; d: number }[] = [];
  for (const [name, la, lo, people] of cities) { // cities the line runs through or beside
    const R = builtUp(people), dLat = R / 111195, dLon = dLat / Math.cos(la * D2R); let a = -1, b = -1, m = -1, md = R; for (let i = 0; i < n; i++) { const y = Math.abs(lat[i] - la); if (y > dLat) { i += Math.min(400, Math.floor(((y - dLat) * 111195) / STEP)); continue; } if (Math.abs(lon[i] - lo) > dLon) continue; const d = metres(la, lo, lat[i], lon[i]); if (d > R) continue; if (a < 0) a = i; b = i; if (d < md) { md = d; m = i; } if (b > a) town[i] = 1; }
    if (m < 0) continue; const j = Math.min(n - 1, m + 1), i = j - 1, k = Math.cos(la * D2R), side = (lon[j] - lon[i]) * k * (la - lat[i]) - (lat[j] - lat[i]) * (lo - lon[i]) * k > 0 ? -1 : 1; big.push({ name, people, s0: Math.max(0, a * STEP - 500), s1: Math.min(len, b * STEP + 500), d: Math.round(md) * side });
  }
  for (const { r, s } of rows) { const st = net.sqSt[r], q = tier(st), w = q === 1 ? 3000 : q === 2 && net.halts(r, t) ? 1600 : 0; if (w) for (let i = Math.max(0, Math.floor((s - w) / STEP)); i <= Math.min(n - 1, (s + w) / STEP); i++) town[i] = 1; }
  const push = (s: number, id: BiomeId) => { const p = biomes[biomes.length - 1]; if (p && p.id === id) p.s1 = s + 1000; else { if (p) p.s1 = s; biomes.push({ s0: s, s1: s + 1000, id }); } };
  for (let s = 0; s < len; s += 1000) { const i = Math.min(n - 1, s / STEP + 5); push(s, inMumbai(lat[i], lon[i]) ? 'mumbai_urban' : town[i] ? 'urban' : biomeFor(lat[i], lon[i])); }
  for (let i = biomes.length - 2; i > 0; i--) if (biomes[i].s1 - biomes[i].s0 < 3000 && biomes[i].id !== 'urban') { biomes[i - 1].s1 = biomes[i].s1; biomes.splice(i, 1); if (biomes[i] && biomes[i].id === biomes[i - 1].id) { biomes[i - 1].s1 = biomes[i].s1; biomes.splice(i, 1); } }
  biomes[0].s0 = 0; biomes[biomes.length - 1].s1 = len;
  const z = new Float64Array(n); for (let i = 0; i < n; i++) z[i] = Math.max(3, dem.at(lat[i], lon[i])); let hilly = 0; for (const b of biomes) hilly = Math.max(hilly, HILLS[b.id] ?? 0);
  for (let i = 80; i < n; i += 10) { const q = Math.abs(z[i] - z[i - 80]) / (80 * STEP); if (q > 1 / 70) hilly = Math.max(hilly, 1 / 40); else if (q > 1 / 110) hilly = Math.max(hilly, 1 / 60); } // the coarse ground itself climbs faster than a plains line may
  const y = profile(z, STEP, ng && hilly >= 1 / 40 ? 1 / 33 : hilly || 1 / 110, rows.filter((q) => net.halts(q.r, t)).map((q) => q.s)), points = new Float64Array(n * 3); for (let i = 0; i < n; i++) { points[i * 3] = lat[i]; points[i * 3 + 1] = lon[i]; points[i * 3 + 2] = y[i]; }
  const curveAt = (i: number) => { const a = Math.atan2((lon[i + 1] - lon[i]) * Math.cos(lat[i] * D2R), lat[i + 1] - lat[i]), b = Math.atan2((lon[i] - lon[i - 1]) * Math.cos(lat[i] * D2R), lat[i] - lat[i - 1]), d = a - b; return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) / STEP; };
  // things on the way
  const features: RouteFeature[] = [], src = 'Natural Earth river lines; width and bridge type estimated';
  for (const [name, rank, la, lo] of rivers) {
    let b = -1, bd = 1500; for (let i = 0; i < n; i += 5) { if (Math.abs(lat[i] - la) > 0.02) continue; const d = metres(la, lo, lat[i], lon[i]); if (d < bd) { bd = d; b = i; } } if (b < 0) continue;
    const w = rank <= 3 ? 1100 : rank <= 5 ? 900 : rank <= 6 ? 650 : rank <= 7 ? 420 : 220, s = Math.min(len - w, Math.max(w, b * STEP)); if (features.some((f) => f.type === 'river' && Math.abs(f.s0 - s) < 2500)) continue; const label = name || 'River';
    features.push({ type: 'river', s0: s - w / 2, s1: s + w / 2, side: 0, name: label, params: { dry: rank > 5 && la < 24 ? 1 : 0 }, approx: true, source: src }, { type: 'bridge', s0: s - w / 2 - 30, s1: s + w / 2 + 30, side: 0, name: `${label} bridge`, params: { kind: w > 500 ? 'truss' : 'girder' }, approx: true, source: src });
  }
  // Where the coarse ground dips there is water to cross. These small bridges stand in for streams no open map here shows.
  let low = 0, up = 0, lastS = -1e9; const busyAt = (s: number, m: number) => features.some((f) => s > f.s0 - m && s < f.s1 + m) || rows.some((q) => Math.abs(q.s - s) < 1300);
  for (let i = 1; i < n; i++) { if (z[i] < z[low]) { low = i; up = z[i]; } else if (z[i] > up) up = z[i]; if (up - z[low] < 3) continue; const s = low * STEP, w = 40 + 50 * hash2(low, t); if (low > 20 && s < len - 2500 && s - lastS > 7000 && !busyAt(s, 1500)) { lastS = s; features.push({ type: 'river', s0: s - w / 2, s1: s + w / 2, side: 0, params: { dry: lat[low] < 24 && lat[low] > 12 ? 1 : 0, minor: 1 }, approx: true, source: SMALL }, { type: 'bridge', s0: s - w / 2 - 12, s1: s + w / 2 + 12, side: 0, params: { kind: 'girder', minor: 1 }, approx: true, source: SMALL }); } while (i < n - 1 && z[i + 1] >= z[i]) i++; low = i; up = z[i]; }
  for (const q of big) features.push({ type: 'town', s0: q.s0, s1: q.s1, ...(Math.abs(q.d) > 1200 ? { side: Math.sign(q.d) as -1 | 1, d: Math.abs(q.d) } : { side: 0 as const }), name: q.name, params: { pop: q.people, size: q.people > 1e6 ? 3 : 2 }, approx: true, source: 'Natural Earth populated places; extent estimated from the number of people' });
  for (let i = 40; i < n - 40; i += 70 + Math.floor(50 * hash2(i, t + 5))) { // village roads across the line, at the spacing used for 22102
    const s = i * STEP + 30, near = rows.reduce((a, b) => (Math.abs(b.s - s) < Math.abs(a.s - s) ? b : a)); if (town[i] || Math.abs(near.s - s) < 900 || features.some((f) => f.type !== 'town' && s > f.s0 - 250 && s < f.s1 + 250) || curveAt(i) > 1 / 700) continue;
    features.push({ type: 'levelcrossing', s0: s, s1: s + 10, side: 0, name: `Village road crossing near ${net.name[net.sqSt[near.r]]}`, params: { gated: 1, roadM: 4, typical: 1 }, approx: true, source: 'typical spacing, not surveyed; may be an underpass today' });
  }
  const stations: Record<string, StationLayout> = {};
  for (const { r, s } of rows) {
    const st = net.sqSt[r], q = tier(st), halt = net.halts(r, t), code = net.code[st]; if (!halt && q === 3) continue; const end = r === last || r === a0;
    const plats = q === 1 ? Math.min(8, 4 + Math.floor(busy[st] / 60)) : q === 2 ? 3 + (busy[st] >= 55 ? 1 : 0) : 2, hill = ng && hilly >= 1 / 40;
    stations[code] = { code, platforms: plats, ourSide: -1, platformLen: ng ? 240 : q === 3 ? 420 : 600, island: false, roof: hill ? 'heritage' : q === 1 ? (end ? 'terminal' : 'peb') : 'shelters', fob: q === 3 ? 0 : q === 1 && plats > 5 ? 2 : 1, elev: Math.round(y[Math.min(n - 1, Math.round(s / STEP))]), tier: q, names: { en: net.name[st].toUpperCase() }, approx: true, source: 'Layout estimated from how many trains call here' };
    if (halt && !big.some((b) => s > b.s0 && s < b.s1)) features.push({ type: 'town', s0: Math.max(0, s - (q === 1 ? 4000 : q === 2 ? 1500 : 500)), s1: Math.min(len, s + (q === 1 ? 4000 : q === 2 ? 1500 : 500)), side: 0, name: net.name[st], params: { size: 4 - q }, approx: true });
  }
  features.sort((p, q) => p.s0 - q.s0); const stops = net.stops(t); { let j = 0; for (const { r, s } of rows) if (net.halts(r, t)) { const i = Math.min(n - 1, Math.round(s / STEP)); stops[j].lat = lat[i]; stops[j].lon = lon[i]; stops[j++].elev = Math.round(y[i]); } }
  return { trainNo: tr.no, name: tr.name, stops, step: STEP, points, biomes, features, stations, consist: typicalConsist(tr.type, tr), passing: rows.filter(({ r }) => !(net.approx[net.sqSt[r]] & 2) || net.halts(r, t)).map(({ r, s }) => ({ code: net.code[net.sqSt[r]], name: net.name[net.sqSt[r]], s: Math.round(s) })), approxGeometry: true,
    sources: ['Timetable and stations: DataMeet railways (CC0), about 2016; times may have changed', 'Rail alignment: INDIAN-SHAPEFILES by datta07 (MIT), simplified', 'Ground height: ITU-R P.1511-2 grid, about 9 km cells', src, 'Cities and their population: Natural Earth', ...(gapKm ? [`${Math.round(gapKm)} km of this line are missing from the rail data and drawn as a straight line`] : []), ...(ng ? ['This is a metre or narrow gauge line; track, engine and coaches are drawn as broad gauge'] : [])] };
}
