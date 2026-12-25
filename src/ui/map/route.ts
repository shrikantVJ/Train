/** The drawn route of one train: the rail polyline through every station it passes, with its halts placed on it. */
import type { Stop, TrainType } from '../../core/contracts';
import type { Net } from './net';
import { mx, my } from './geo';

export interface PathStop { code: string; name: string; x: number; y: number; s: number; arr: number | null; dep: number | null; halt: boolean }
export interface TrainPath { no: string; type: TrainType; xy: number[]; s: number[]; stops: PathStop[]; length: number }

export function buildPath(no: string, type: TrainType, stops: Stop[], net: Net): TrainPath {
  const tr = net.trace(no), src = tr && tr.xy.length >= 4 ? tr.xy : stops.flatMap((p) => [mx(p.lon), my(p.lat)]), xy: number[] = [], s: number[] = [], out: PathStop[] = [], remap: number[] = []; let len = 0;
  for (let i = 0; i < src.length; i += 2) { const n = xy.length; if (n) { const d = Math.hypot(src[i] - xy[n - 2], src[i + 1] - xy[n - 1]); if (d > 0.004) { len += d; xy.push(src[i], src[i + 1]); s.push(len); } } else { xy.push(src[i], src[i + 1]); s.push(0); } remap.push(s.length - 1); }
  let k = 0; stops.forEach((p, i) => { let j = -1; if (tr) for (let q = k; q < tr.at.length; q++) if (tr.at[q].code === p.code) { j = remap[tr.at[q].i]; k = q + 1; break; } if (!tr) j = remap[i]; const halt = i === 0 || i === stops.length - 1 || p.arr === null || p.dep === null || p.dep > p.arr;
    if (j < 0) { const q = project({ xy, s } as TrainPath, mx(p.lon), my(p.lat)), a = at({ xy, s } as TrainPath, q.s); out.push({ code: p.code, name: p.name, x: a.x, y: a.y, s: Math.max(q.s, out[out.length - 1]?.s ?? 0), arr: p.arr, dep: p.dep, halt }); } else out.push({ code: p.code, name: p.name, x: xy[j * 2], y: xy[j * 2 + 1], s: s[j], arr: p.arr, dep: p.dep, halt }); });
  return { no, type, xy, s, stops: out, length: len };
}
/** Nearest chainage on the path to a map point. */
export function project(p: TrainPath, x: number, y: number): { s: number; d: number } { let best = Infinity, bs = 0; const q = p.xy; for (let i = 0; i + 3 < q.length; i += 2) { const dx = q[i + 2] - q[i], dy = q[i + 3] - q[i + 1], l = dx * dx + dy * dy || 1e-9, k = Math.max(0, Math.min(1, ((x - q[i]) * dx + (y - q[i + 1]) * dy) / l)), e = (q[i] + dx * k - x) ** 2 + (q[i + 1] + dy * k - y) ** 2; if (e < best) { best = e; bs = p.s[i / 2] + k * Math.sqrt(l); } } return { s: bs, d: Math.sqrt(best) }; }
export function at(p: TrainPath, s: number): { x: number; y: number; heading: number } { let a = 0, b = p.s.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (p.s[m] <= s) a = m; else b = m; } const l = p.s[b] - p.s[a] || 1e-9, k = Math.max(0, Math.min(1, (s - p.s[a]) / l)), q = p.xy, dx = q[b * 2] - q[a * 2], dy = q[b * 2 + 1] - q[a * 2 + 1]; return { x: q[a * 2] + dx * k, y: q[a * 2 + 1] + dy * k, heading: Math.atan2(dx, dy) }; }
const IST = 19800000, DAY = 86400000;
/** Timetable position, used when the store has no running position for this train. Tries today's run and earlier ones. */
export function timetableS(p: TrainPath, ms: number): number | null {
  const mid = Math.floor((ms + IST) / DAY) * DAY - IST, st = p.stops, d0 = st[0]?.dep, dn = st[st.length - 1]?.arr; if (d0 == null || dn == null) return null;
  for (let k = 0; k <= Math.ceil(dn / 1440); k++) { const t = (ms - mid) / 60000 + k * 1440; if (t < d0 || t > dn) continue; for (let i = 0; i + 1 < st.length; i++) { const a = st[i].dep ?? st[i].arr, b = st[i + 1].arr ?? st[i + 1].dep; if (a == null || b == null) continue; if (t < a) return st[i].s; if (t <= b) return st[i].s + (st[i + 1].s - st[i].s) * (b > a ? (t - a) / (b - a) : 1); } return st[st.length - 1].s; }
  return null;
}
export const hhmm = (m: number | null) => m == null ? '' : `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(Math.floor(m) % 60).padStart(2, '0')}`;
