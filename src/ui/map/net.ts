/** Rail network for drawing, read straight from the timetable pack so the lines and the trains can never disagree. */
import { getBytes, unpack } from '../../data/pack';
import { mx, my } from './geo';

export interface Net {
  code: string[]; name: string[]; /** station places, map km */ x: Float32Array; y: Float32Array; /** stations by importance, busiest first */ order: Uint32Array; busy: Float32Array;
  /** edge polylines: points first[e] .. first[e+1] */ first: Uint32Array; px: Float32Array; py: Float32Array; /** trains using each edge */ load: Float32Array;
  /** full polyline of one train through every station on its way, with the point index of each station */ trace(no: string): { xy: number[]; at: { code: string; i: number }[] } | null;
}
export async function loadNet(): Promise<Net> {
  const { head, sec } = unpack(await getBytes('data/india.bin.gz')), code = head.stCode.split('|'), name = head.stName.split('|'), la = sec('stLat'), lo = sec('stLon'), S = code.length, x = Float32Array.from(lo, (v) => mx(v / 1e5)), y = Float32Array.from(la, (v) => my(v / 1e5));
  const eA = sec('edA'), dB = sec('edB'), eN = sec('edN'), dx = sec('edX'), dy = sec('edY'), E = eA.length, first = new Uint32Array(E + 1), px = new Float32Array(dx.length), py = new Float32Array(dx.length), pair = new Map<number, number>();
  for (let e = 0, k = 0; e < E; e++) { let X = Math.round((lo[eA[e]] / 1e5) * 1e4), Y = Math.round((la[eA[e]] / 1e5) * 1e4); first[e] = k; for (let j = 0; j < eN[e]; j++, k++) { X += dx[k]; Y += dy[k]; px[k] = mx(X / 1e4); py[k] = my(Y / 1e4); } first[e + 1] = k; pair.set(eA[e] * 65536 + eA[e] + dB[e], e); }
  const n = sec('trN'), sq = sec('sqSt'), dw = sec('sqDw'), nos = head.trNo.split('|'), row = new Uint32Array(n.length + 1), index = new Map<string, number>(), busy = new Float32Array(S), load = new Float32Array(E);
  const edge = (a: number, b: number): [number, boolean] | null => { const f = pair.get(a * 65536 + b); if (f !== undefined) return [f, false]; const r = pair.get(b * 65536 + a); return r === undefined ? null : [r, true]; };
  for (let t = 0, k = 0; t < n.length; t++) { row[t] = k; index.set(nos[t], t); for (let i = 0; i < n[t]; i++, k++) { busy[sq[k]] += dw[k] > 0 || i === 0 || i === n[t] - 1 ? 2 : 0.6; if (i) { const e = edge(sq[k - 1], sq[k]); if (e) load[e[0]]++; } } row[t + 1] = k; }
  const order = Uint32Array.from({ length: S }, (_, i) => i).filter((i) => busy[i] > 0).sort((a, b) => busy[b] - busy[a]);
  return { code, name, x, y, order, busy, first, px, py, load, trace(no) {
    const t = index.get(no); if (t === undefined) return null; const xy: number[] = [], at: { code: string; i: number }[] = [];
    for (let k = row[t]; k < row[t + 1]; k++) { if (k > row[t]) { const e = edge(sq[k - 1], sq[k]); if (e) { const a = first[e[0]], b = first[e[0] + 1]; if (e[1]) for (let i = b - 1; i >= a; i--) xy.push(px[i], py[i]); else for (let i = a; i < b; i++) xy.push(px[i], py[i]); } } at.push({ code: code[sq[k]], i: Math.max(0, xy.length / 2 - 1) }); }
    if (at.length) at[0].i = 0; return { xy, at };
  } };
}
