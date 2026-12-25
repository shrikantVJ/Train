/** Search over trains, stations and cities. The timetable is from about 2016, so old city names are matched to today's. */
import type { TrainSummary } from '../core/contracts';
import { tr } from './i18n';

/** The part of src/data/network.ts used here. */
export interface TimetableLike {
  code: string[]; name: string[]; state: string[]; stIndex: Map<string, number>; trains: TrainSummary[]; index: Map<string, number>; lat: ArrayLike<number>; lon: ArrayLike<number>;
  first: ArrayLike<number>; sqSt: ArrayLike<number>; arr: ArrayLike<number>; depT: ArrayLike<number>; halts(row: number, t: number): boolean;
}
/** Several stations that a person would call by one name. */
export interface Place { label: string; sub: string; st: number[] }
export interface Call { t: TrainSummary; /** minutes from the start day's midnight */ at: number; to?: number; from: string; dest: string }

/** City -> [other names, stations that serve it]. Common knowledge of the network; stations not in the data are skipped. */
const CITIES: Record<string, [string, string]> = {
  Mumbai: ['bombay', 'CSTM LTT BCT BDTS DR DDR'], Delhi: ['new delhi', 'NDLS DLI NZM ANVT DEE'], Chennai: ['madras', 'MAS MS TBM'], Kolkata: ['calcutta howrah', 'HWH SDAH KOAA SHM'], Bengaluru: ['bangalore', 'SBC YPR BNC KJM'], Hyderabad: ['secunderabad', 'HYB SC KCG'],
  Tiruchchirappalli: ['trichy tiruchi tiruchirappalli', 'TPJ'], Prayagraj: ['allahabad', 'ALD'], Varanasi: ['banaras benares kashi', 'BSB'], Visakhapatnam: ['vizag vishakhapatnam', 'VSKP'], Kochi: ['cochin ernakulam', 'ERS ERN'], Thiruvananthapuram: ['trivandrum', 'TVC'], Ooty: ['udhagamandalam', 'UAM'],
  Vadodara: ['baroda', 'BRC'], Pune: ['poona', 'PUNE'], Mysuru: ['mysore', 'MYS'], Mangaluru: ['mangalore', 'MAQ MAJN'], Kozhikode: ['calicut', 'CLT'], Hubballi: ['hubli', 'UBL'], Kalaburagi: ['gulbarga', 'GR'], Goa: ['madgaon margao vasco', 'MAO VSG KRMI'], Lucknow: ['', 'LKO LJN'], Agra: ['', 'AGC AF'], Jamshedpur: ['tatanagar', 'TATA'],
};
/** Names people use now, where the data has an old or cramped one. */
const NAMES: Record<string, string> = { LTT: 'Mumbai Lokmanya Tilak', CSTM: 'Mumbai CSMT', BCT: 'Mumbai Central', BDTS: 'Mumbai Bandra Terminus', NZM: 'Delhi Hazrat Nizamuddin', ANVT: 'Delhi Anand Vihar', TPJ: 'Tiruchchirappalli Jn', SBC: 'Bengaluru City Jn', BNC: 'Bengaluru Cantt', VSKP: 'Visakhapatnam', ALD: 'Prayagraj Jn', TVC: 'Thiruvananthapuram Central', MYS: 'Mysuru Jn', MAQ: 'Mangaluru Central', UBL: 'Hubballi Jn', HYB: 'Hyderabad Deccan' };
export const plain = (s: string) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]+/g, ' ').replace(/\b(jn|junction|station|stn)\b/g, ' ').replace(/\s+/g, ' ').trim();
/** 3 whole phrase start, 2 every word starts one, 1 every word is inside, 0 no. */
export function score(hay: string, q: string): number { if (!q) return 0; if (hay.startsWith(q)) return 3; const w = q.split(' '), h = hay.split(' '); if (w.every((x) => h.some((y) => y.startsWith(x)))) return 2; return q.length > 3 && w.every((x) => hay.includes(x)) ? 1 : 0; }

export class Directory {
  private keys: string[]; private busy: Uint32Array; private cities: { key: string[]; place: Place }[] = []; private trainKeys: string[];
  constructor(private n: TimetableLike) {
    this.busy = new Uint32Array(n.code.length); for (let r = 0; r < n.sqSt.length; r++) this.busy[n.sqSt[r]]++;
    this.keys = n.code.map((c) => plain(`${this.name(c)} `)); const old = n.name.map(plain); this.keys = this.keys.map((k, i) => (k === old[i] ? k : `${k}|${old[i]}`));
    for (const [city, [alt, codes]] of Object.entries(CITIES)) { const st = codes.split(' ').map((c) => n.stIndex.get(c)).filter((x): x is number => x !== undefined); if (st.length > 1) this.cities.push({ key: [plain(city), ...alt.split(' ').filter(Boolean)], place: { label: city, sub: tr('All {n} main stations', { n: st.length }), st } }); else if (st.length) this.keys[st[0]] += `|${plain(city)}|${alt.split(' ').join('|')}`; }
    this.trainKeys = n.trains.map((t) => plain(`${t.name} ${this.short(t.from)} ${this.short(t.to)}`));
  }
  /** Station name for a code; the code itself when unknown. */
  name(code: string): string { const i = this.n.stIndex.get(code); return NAMES[code] ?? (i === undefined ? code : this.n.name[i]); }
  /** Without "Jn", for tight rows. */
  short(code: string): string { return this.name(code).replace(/ (Jn|Junction)$/i, ''); }
  place(i: number): Place { const c = this.n.code[i], st = this.n.state[i]; return { label: this.name(c), sub: st ? `${c}, ${st}` : c, st: [i] }; }
  byCode(code: string): Place | null { const i = this.n.stIndex.get(code); return i === undefined ? null : this.place(i); }

  places(raw: string, max = 8): Place[] {
    const q = plain(raw); if (q.length < 2) return [];
    const out = this.cities.filter((c) => c.key.some((k) => k.startsWith(q))).map((c) => c.place), code = raw.trim().toUpperCase(), hits: [number, number][] = [];
    this.keys.forEach((k, i) => { if (!this.busy[i]) return; const s = this.n.code[i] === code ? 9 : Math.max(...k.split('|').map((x) => score(x, q))); if (s) hits.push([i, s * 400 + Math.min(390, this.busy[i])]); });
    return [...out, ...hits.sort((a, b) => b[1] - a[1]).slice(0, max).map(([i]) => this.place(i))].slice(0, max);
  }
  trains(raw: string, max = 30): TrainSummary[] {
    const q = plain(raw); if (!q) return []; const digits = /^\d+$/.test(q), code = raw.trim().toUpperCase(), hits: [number, number][] = [];
    this.n.trains.forEach((t, i) => { const s = digits ? (t.no === q ? 9 : t.no.startsWith(q) ? 3 : 0) : t.from === code || t.to === code ? 2 : score(this.trainKeys[i], q); if (s) hits.push([i, s]); });
    return hits.sort((a, b) => b[1] - a[1] || a[0] - b[0]).slice(0, max).map(([i]) => this.n.trains[i]);
  }
  private call(t: number, at: number, to?: number): Call { const s = this.n.trains[t]; return { t: s, at, to, from: this.short(s.from), dest: this.short(s.to) }; }
  /** Trains that stop at a place, next departure first. */
  at(p: Place, nowMin: number, max = 40): Call[] {
    const n = this.n, set = new Set(p.st), out: Call[] = [];
    for (let t = 0; t < n.trains.length; t++) for (let r = n.first[t]; r < n.first[t + 1]; r++) if (set.has(n.sqSt[r]) && n.halts(r, t)) { out.push(this.call(t, r === n.first[t + 1] - 1 ? n.arr[r] : n.depT[r])); break; }
    return byClock(out, nowMin).slice(0, max);
  }
  /** Trains that stop at A and later at B, next departure first. */
  between(a: Place, b: Place, nowMin: number, max = 60): Call[] {
    const n = this.n, A = new Set(a.st), B = new Set(b.st), out: Call[] = [];
    for (let t = 0; t < n.trains.length; t++) { let dep = -1; for (let r = n.first[t]; r < n.first[t + 1]; r++) { const s = n.sqSt[r]; if (dep < 0) { if (A.has(s) && n.halts(r, t)) dep = n.depT[r]; } else if (B.has(s) && n.halts(r, t)) { out.push(this.call(t, dep, n.arr[r])); break; } } }
    return byClock(out, nowMin).slice(0, max);
  }
  near(lat: number, lon: number, max = 8): { place: Place; km: number }[] {
    const n = this.n, c = Math.cos((lat * Math.PI) / 180), d: [number, number][] = []; for (let i = 0; i < n.code.length; i++) if (this.busy[i] > 1) d.push([i, 111.2 * Math.hypot(n.lat[i] - lat, (n.lon[i] - lon) * c)]);
    return d.sort((x, y) => x[1] - y[1]).slice(0, max).map(([i, km]) => ({ place: this.place(i), km }));
  }
}
const byClock = (c: Call[], now: number) => { const w = (m: number) => (((m - now) % 1440) + 1440) % 1440; return c.sort((a, b) => w(a.at) - w(b.at)); };
