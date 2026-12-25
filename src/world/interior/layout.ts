/** Interior geometry shared by lighting, props and picking. Vehicle frame: +X front, +Y up from rail top, +Z right. Mirrors blender/lib/specs.py. */
import type { Coach } from '../../core/contracts';

export interface Layout {
  asset: string; ac: boolean; pitch: number; firstX: number; bays: number; berthsPerBay: number; floor: number; ceil: number; wallZ: number;
  winW: number; winH: number; winY: number; /** horizontal bars per opening, 0 when sealed */ bars: number;
  /** main bay (left, -Z) and side bay (right, +Z) edges */ mainZ: number; sideZ: number; berths: { main: [number, number, number]; side: [number, number] }; doorX: number;
}
const base = { pitch: 1.8, floor: 1.303, ceil: 1.303 + 2.35, wallZ: 1.545, mainZ: 0.4, sideZ: 0.98, doorX: 10.95, berthsPerBay: 8 };
export const SLEEPER: Layout = { ...base, asset: 'int_sleeper', ac: false, firstX: -8.1, bays: 10, winW: 1.12, winH: 0.68, winY: 1.303 + 0.78 + 0.34, bars: 6, berths: { main: [0.45, 1.05, 1.68], side: [0.45, 1.45] } };
export const AC3: Layout = { ...base, asset: 'int_ac3', ac: true, firstX: -7.2, bays: 9, winW: 1.12, winH: 0.68, winY: 1.303 + 0.78 + 0.34, bars: 0, berths: { main: [0.45, 1.05, 1.68], side: [0.45, 1.45] } };
export const layoutFor = (c: Coach | undefined): Layout => (c && (c.interior === 'int_ac3' || ['ac3', 'ac2', 'ac1', 'chair'].includes(c.kind)) ? AC3 : SLEEPER);
export const bayX = (l: Layout, bay: number) => l.firstX + (bay - 1) * l.pitch;

export type Side = 'L' | 'R';
export interface Seat { coach: string; bay: number; berth: number; side: Side }
/** LHB numbering: in each bay 1-3 and 4-6 are lower, middle, upper across the main bay, 7 side lower, 8 side upper. */
export const BERTH_KIND = ['Lower', 'Middle', 'Upper', 'Lower', 'Middle', 'Upper', 'Side lower', 'Side upper'];
export function seatFromBerth(l: Layout, coach: string, berth: number): Seat { const b = Math.min(Math.max(1, Math.round(berth)), l.bays * l.berthsPerBay), i = (b - 1) % 8; return { coach, bay: Math.floor((b - 1) / 8) + 1, berth: b, side: i >= 6 ? 'R' : 'L' }; }
/** Accepts "S5-33", "33", "S5" or "bay:6", "side:L". Unknown text keeps the current seat. */
export function parseSeat(v: string | number, cur: Seat, layoutOf: (coach: string) => Layout | null): Seat {
  const t = String(v).trim().toUpperCase(); let m = /^(?:([A-Z]+\d*)[-/ ])?(\d{1,2})$/.exec(t);
  if (m) { const coach = m[1] ?? cur.coach, l = layoutOf(coach); return l ? seatFromBerth(l, coach, +m[2]) : cur; }
  m = /^BAY[:= ]?(\d{1,2})$/.exec(t); if (m) { const l = layoutOf(cur.coach)!, bay = Math.min(l.bays, Math.max(1, +m[1])); return { ...cur, bay, berth: (bay - 1) * 8 + (cur.side === 'R' ? 7 : 1) }; }
  m = /^(?:SIDE[:= ]?)?([LR])$/.exec(t); if (m) return { ...cur, side: m[1] as Side, berth: (cur.bay - 1) * 8 + (m[1] === 'R' ? 7 : 1) };
  const l = layoutOf(t); return l ? { ...cur, coach: t, bay: Math.min(cur.bay, l.bays) } : cur;
}
/** Where a passenger's eyes are, in the vehicle frame. */
export const seatEye = (l: Layout, s: Seat) => (s.side === 'R' ? { x: bayX(l, s.bay) - 0.5, y: l.floor + 1.18, z: 1.13 } : { x: bayX(l, s.bay) - 0.52, y: l.floor + 1.18, z: -1.0 });
