/** All trains, stations and the rail geometry between them, in flat arrays. */
import type { Stop, TrainSummary, TrainType } from '../core/contracts';
import { unpack } from './pack';
export const DAY = 1440, IST = 330, D2R = Math.PI / 180, MISSING = 65535;
export const metres = (la: number, lo: number, lb: number, lp: number) => 111195 * Math.hypot(la - lb, (lo - lp) * Math.cos(((la + lb) / 2) * D2R));

class Timetable {
  readonly code: string[]; readonly name: string[]; readonly state: string[]; readonly zone: string[]; readonly lat: Float64Array; readonly lon: Float64Array; /** bit 0: place estimated, bit 1: timing point without a platform */ readonly approx: Uint8Array;
  readonly trains: TrainSummary[]; readonly index = new Map<string, number>(); readonly stIndex = new Map<string, number>();
  /** per train: first row in the stop arrays (length n+1) */ readonly first: Uint32Array; readonly dep: Uint16Array; readonly days: Uint8Array; readonly flag: Uint8Array;
  readonly sqSt: Uint16Array; /** minutes from the origin's midnight, float after filling gaps */ readonly arr: Float32Array; readonly depT: Float32Array; /** metres from origin along the rails */ readonly dist: Float32Array;
  /** hop i -> i+1: edge number, negative-1 coded when travelled backwards */ readonly hop: Int32Array;
  readonly edFirst: Uint32Array; readonly px: Float32Array; readonly py: Float32Array; readonly pl: Float32Array; readonly edLen: Uint32Array; readonly edA: Uint16Array; readonly edB: Uint16Array;
  constructor(buf: ArrayBuffer) {
    // Sections used as they are get their own memory, so the file itself can go.
    const { head, sec: view } = unpack(buf), own = new Set(['stFlag', 'edA', 'trDep', 'trDays', 'trFlag', 'sqSt']), sec = (k: string) => (own.has(k) ? view(k).slice() : view(k)) as ReturnType<typeof view>, split = (s: string) => s.split('|'); this.code = split(head.stCode); this.name = split(head.stName); this.state = split(head.stState); this.zone = split(head.stZone); this.code.forEach((c, i) => this.stIndex.set(c, i));
    this.lat = Float64Array.from(sec('stLat'), (v) => v / 1e5); this.lon = Float64Array.from(sec('stLon'), (v) => v / 1e5); this.approx = sec('stFlag') as Uint8Array;
    // edges
    const eA = (this.edA = sec('edA') as Uint16Array), dB = sec('edB'), eN = sec('edN'), dx = sec('edX'), dy = sec('edY'), ne = eA.length; this.edB = Uint16Array.from(eA, (a, i) => a + dB[i]); this.edLen = new Uint32Array(ne); this.edFirst = new Uint32Array(ne + 1); this.px = new Float32Array(dx.length); this.py = new Float32Array(dx.length); this.pl = new Float32Array(dx.length);
    const em = new Map<number, number>();
    for (let e = 0, k = 0; e < ne; e++) { let x = Math.round(this.lon[eA[e]] * 1e4), y = Math.round(this.lat[eA[e]] * 1e4), l = 0; this.edFirst[e] = k; for (let j = 0; j < eN[e]; j++, k++) { x += dx[k]; y += dy[k]; this.px[k] = x / 1e4; this.py[k] = y / 1e4; if (j) l += metres(this.py[k], this.px[k], this.py[k - 1], this.px[k - 1]); this.pl[k] = l; } this.edLen[e] = l; this.edFirst[e + 1] = k; em.set(eA[e] * 65536 + this.edB[e], e); }
    // trains
    const n = sec('trN'), km = sec('trKm'), ty = sec('trType'), no = split(head.trNo), nm = split(head.trName), trv = sec('sqTrv'), dw = sec('sqDw'), nt = n.length; this.dep = sec('trDep') as Uint16Array; this.days = sec('trDays') as Uint8Array; this.flag = sec('trFlag') as Uint8Array; this.sqSt = sec('sqSt') as Uint16Array; const m = this.sqSt.length;
    this.first = new Uint32Array(nt + 1); this.arr = new Float32Array(m); this.depT = new Float32Array(m); this.dist = new Float32Array(m); this.hop = new Int32Array(m); this.trains = new Array(nt);
    for (let t = 0, k = 0; t < nt; t++) {
      const a = k, z = k + n[t]; this.first[t] = a; let c = this.dep[t], d = 0;
      for (; k < z; k++) {
        if (trv[k] === MISSING) this.arr[k] = this.depT[k] = NaN; else { this.arr[k] = c += trv[k]; this.depT[k] = c += dw[k]; }
        if (k > a) d += this.edLen[this.hop[k - 1] < 0 ? -1 - this.hop[k - 1] : this.hop[k - 1]]; this.dist[k] = d;
        if (k < z - 1) { const p = this.sqSt[k], q = this.sqSt[k + 1], f = em.get(p * 65536 + q); this.hop[k] = f ?? -1 - em.get(q * 65536 + p)!; }
      }
      for (let i = a + 1; i < z; i++) if (Number.isNaN(this.arr[i])) { let j = i; while (Number.isNaN(this.arr[j])) j++; const t0 = this.depT[i - 1], t1 = this.arr[j], d0 = this.dist[i - 1], dd = this.dist[j] - d0 || 1; for (let q = i; q < j; q++) this.arr[q] = this.depT[q] = t0 + ((t1 - t0) * (this.dist[q] - d0)) / dd; }
      this.index.set(no[t], t); this.trains[t] = { no: no[t], name: nm[t], from: this.code[this.sqSt[a]], to: this.code[this.sqSt[z - 1]], type: head.types[ty[t]] as TrainType, depMin: this.dep[t], durMin: this.arr[z - 1] - this.dep[t], km: km[t], days: this.days[t] };
    }
    this.first[nt] = m;
  }
  halts(row: number, t: number) { return row === this.first[t] || row === this.first[t + 1] - 1 || this.flag[t] === 1 || this.depT[row] > this.arr[row]; }
  rowsOf(t: number) { const o: number[] = []; for (let r = this.first[t]; r < this.first[t + 1]; r++) if (this.halts(r, t)) o.push(r); return o; }
  stops(t: number): Stop[] {
    const a = this.first[t], z = this.first[t + 1] - 1, k = this.trains[t].km / (this.dist[z] / 1000 || 1), scale = k > 0.8 && k < 1.2 ? k : 1;
    return this.rowsOf(t).map((r) => { const s = this.sqSt[r], q: Stop = { code: this.code[s], name: this.name[s], lat: this.lat[s], lon: this.lon[s], km: Math.round((this.dist[r] / 1000) * scale * 10) / 10, arr: r === a ? null : Math.round(this.arr[r]), dep: r === z ? null : Math.round(this.depT[r]) }; if (this.state[s]) q.state = this.state[s]; if (this.zone[s]) q.zone = this.zone[s]; if (this.approx[s] & 1) q.approx = true; return q; });
  }
  /** rail polyline of a train as [lat, lon] pairs, and the metre mark of each halt or passing station */
  polyline(t: number): { pts: number[]; at: { row: number; i: number }[] } {
    const pts: number[] = [], at: { row: number; i: number }[] = [];
    for (let r = this.first[t]; r < this.first[t + 1]; r++) {
      at.push({ row: r, i: pts.length / 2 }); if (r === this.first[t + 1] - 1) { if (!pts.length) break; at[at.length - 1].i = pts.length / 2 - 1; break; }
      const h = this.hop[r], e = h < 0 ? -1 - h : h, a = this.edFirst[e], b = this.edFirst[e + 1]; if (h < 0) for (let i = b - 1; i >= a; i--) pts.push(this.py[i], this.px[i]); else for (let i = a; i < b; i++) pts.push(this.py[i], this.px[i]);
    }
    return { pts, at };
  }

  /** Estimated place of every running train. Unknown running days (0) count as daily, so a train longer than a day appears once per run on the line. */
  positions(nowMs: number, out: Float32Array): number {
    const M = nowMs / 60000 + IST, nt = this.trains.length; let c = 0;
    for (let t = 0; t < nt; t++) {
      const D = this.dep[t], a = this.first[t], z = this.first[t + 1] - 1, dur = this.arr[z] - D, mask = this.days[t];
      for (let day = Math.floor((M - D) / DAY); ; day--) {
        const m = M - day * DAY; if (m - D > dur) break; if (mask && !(mask & (1 << ((((day + 4) % 7) + 7) % 7)))) continue;
        let lo = a, hi = z; while (hi - lo > 1) { const q = (lo + hi) >> 1; if (this.arr[q] <= m) lo = q; else hi = q; } // last row already reached
        if (c * 4 + 4 > out.length) return c; out[c * 4] = t; this.place(t, lo, m, a, z, out, c * 4 + 1); c++;
      }
    }
    return c;
  }
  private place(t: number, r: number, m: number, a: number, z: number, out: Float32Array, o: number) {
    const t0 = this.depT[r], T = this.arr[r + 1] - t0; let f = 0;
    if (m > t0 && T > 0) { // trapezoid speed: ramps where the train really halts
      const u = Math.min(m - t0, T), ha = this.halts(r, t) ? Math.min(1.5, T / 3) : 0, hb = this.halts(r + 1, t) ? Math.min(1.2, T / 3) : 0, v = 1 / (T - ha / 2 - hb / 2);
      f = u < ha ? (v * u * u) / (2 * ha) : u > T - hb ? 1 - (v * (T - u) * (T - u)) / (2 * hb) : v * (u - ha / 2);
    }
    const h = this.hop[r], e = h < 0 ? -1 - h : h, i0 = this.edFirst[e], i1 = this.edFirst[e + 1] - 1, L = this.pl[i1], x = h < 0 ? L * (1 - f) : L * f; let i = i0; while (i < i1 - 1 && this.pl[i + 1] < x) i++;
    if (i1 === i0) { out[o] = this.px[i0]; out[o + 1] = this.py[i0]; out[o + 2] = 0; return; }
    const w = this.pl[i + 1] > this.pl[i] ? (x - this.pl[i]) / (this.pl[i + 1] - this.pl[i]) : 0, dx = this.px[i + 1] - this.px[i], dy = this.py[i + 1] - this.py[i], s = h < 0 ? -1 : 1; out[o] = this.px[i] + dx * w; out[o + 1] = this.py[i] + dy * w; out[o + 2] = Math.atan2(dx * s * Math.cos(this.py[i] * D2R), dy * s);
  }
}
/** The map, the ride and the panels all ask for the timetable; one copy (15 MB) serves them all. */
let shared: { size: number; net: WeakRef<Timetable> } | null = null;
export type Network = Timetable;
export const Network = function (buf: ArrayBuffer): Timetable { const had = shared?.size === buf.byteLength ? shared.net.deref() : undefined; if (had) return had; const net = new Timetable(buf); shared = { size: buf.byteLength, net: new WeakRef(net) }; return net; } as unknown as new (buf: ArrayBuffer) => Timetable;
