/**
 * Where every berth and seat of a coach is, as numbers only. The picker in seat.ts draws it.
 * Numbering: erail.in class pages for AC 2 tier, chair car and second sitting; sleeper and AC 3 tier follow the bays of eight in world/interior/layout.ts.
 * Sides are the train's left and right when you face the engine, with the coach coupled as it is in this ride. Real coaches run either way round.
 */
import type { Coach } from '../core/contracts';
import { layoutFor } from '../world/interior/layout';
import { isSeatInterior, seatCount, seatView } from '../world/interior/seats';
export type Kind = 'lower' | 'middle' | 'upper' | 'side lower' | 'side upper' | 'window' | 'middle seat' | 'aisle' | 'bench';
export interface PlanSeat { n: number; kind: Kind; side: 'L' | 'R'; /** has the window beside it */ window: boolean }
/** One stripe across the coach: seats left of the aisle from the wall inwards, then seats right of it from the aisle to the wall. */
export interface PlanRow { bay: number; left: PlanSeat[]; right: PlanSeat[] }
export interface CoachPlan { type: 'berths' | 'seats' | 'free'; total: number; bays: number; rows: PlanRow[]; note: string }
export type PlanId = 'sleeper' | 'ac3' | 'ac2' | 'ac1' | 'chair' | 'exec' | 'second' | 'general' | 'suburban';

/** D coaches are second sitting: general by body, but with numbered seats. */
export function planId(c: Coach): PlanId | null {
  if (c.kind === 'sleeper' || c.kind === 'ac3' || c.kind === 'ac2' || c.kind === 'ac1') return c.kind; if (c.kind === 'chair') return /^E\d/.test(c.label) ? 'exec' : 'chair';
  if (c.kind === 'emu' || (c.kind === 'general' && c.asset.startsWith('emu'))) return 'suburban'; return c.kind === 'general' ? (/^D\d/.test(c.label) ? 'second' : 'general') : null;
}
const MAIN: Kind[] = ['lower', 'middle', 'upper'], seat = (n: number, kind: Kind, side: 'L' | 'R', window = false): PlanSeat => ({ n, kind, side, window });
const eights = (bays: number): PlanRow[] => Array.from({ length: bays }, (_, b) => [0, 1].map((h) => ({ bay: b + 1, left: MAIN.map((k, i) => seat(b * 8 + h * 3 + i + 1, k, 'L', i === 0)), right: [seat(b * 8 + 7 + h, h ? 'side upper' : 'side lower', 'R', !h)] }))).flat();
const sixes = (bays: number): PlanRow[] => Array.from({ length: bays }, (_, b) => [0, 1].map((h) => ({ bay: b + 1, left: [seat(b * 6 + h * 2 + 1, 'lower', 'L', true), seat(b * 6 + h * 2 + 2, 'upper', 'L')], right: [seat(b * 6 + 5 + h, h ? 'side upper' : 'side lower', 'R', !h)] }))).flat();
/** First class: numbered berths in closed cabins on one side, the corridor on the other. */
const cabins = (total: number): PlanRow[] => Array.from({ length: total / 2 }, (_, i) => ({ bay: Math.floor(i / 2) + 1, left: [seat(i * 2 + 1, 'lower', 'L', true), seat(i * 2 + 2, 'upper', 'L')], right: [] }));
const place = (i: number, n: number): Kind => (i === 0 ? 'window' : i === n - 1 ? 'aisle' : 'middle seat');
function chairs(rows: [number, number][], snake = false): PlanRow[] {
  let n = 0; return rows.map(([a, b], r) => { const nums = Array.from({ length: a + b }, () => ++n); if (snake && r % 2) nums.reverse(); return { bay: r + 1, left: nums.slice(0, a).map((x, i) => seat(x, place(i, a), 'L', i === 0)), right: nums.slice(a).map((x, i) => seat(x, place(b - 1 - i, b), 'R', i === b - 1)) }; });
}
const benches = (bays: number): PlanRow[] => Array.from({ length: bays }, (_, b) => ({ bay: b + 1, left: [seat(b * 2 + 1, 'bench', 'L', true)], right: [seat(b * 2 + 2, 'bench', 'R', true)] }));

export function planFor(c: Coach): CoachPlan | null {
  const id = planId(c); if (!id) return null; const old = c.asset.startsWith('icf'), make = (type: CoachPlan['type'], rows: PlanRow[], note = ''): CoachPlan => ({ type, rows, note, bays: rows[rows.length - 1].bay, total: rows.reduce((s, r) => s + r.left.length + r.right.length, 0) });
  switch (id) {
    case 'sleeper': return make('berths', eights(old ? 9 : 10)); case 'ac3': return make('berths', eights(old ? 8 : 9)); case 'ac2': return make('berths', sixes(old ? 8 : 9).slice(0), 'Some coaches have a few berths fewer.');
    case 'ac1': return make('berths', cabins(24), 'Cabins and coupes are given out by letter when the chart is made.');
    case 'chair': return make('seats', chairs([[2, 2], ...Array.from({ length: 14 }, (): [number, number] => [3, 2]), [2, 2]]), 'Older coaches are numbered another way.'); case 'exec': return make('seats', chairs(Array.from({ length: 14 }, () => [2, 2])), '');
    case 'second': return make('seats', chairs(Array.from({ length: 18 }, () => [3, 3]), true), 'Numbers turn round in every second row. Some coaches are numbered another way.');
    case 'general': return make('free', benches(layoutFor(c).bays), 'Seats here have no numbers. Pick a window.'); case 'suburban': return make('free', benches(layoutFor(c).bays), 'Seats here have no numbers. Pick a window.');
  }
}
export function seatOf(p: CoachPlan, n: number): (PlanSeat & { bay: number }) | null { for (const r of p.rows) for (const s of [...r.left, ...r.right]) if (s.n === n) return { ...s, bay: r.bay }; return null; }
/** What the ride's interior understands. Berth coaches take the number itself where the counts agree. Anything else goes to the same spot along and across the coach. */
export function seatCommand(c: Coach, p: CoachPlan, n: number): string {
  const l = layoutFor(c), s = seatOf(p, n); if (!s) return c.label; const R = s.side === 'R', along = (s.bay - 0.5) / p.bays;
  if (isSeatInterior(l.asset)) { // its own table says which seat stands where
    const r = p.rows.find((x) => [...x.left, ...x.right].some((q) => q.n === n))!, wall = R ? r.right.length - 1 - r.right.findIndex((q) => q.n === n) : r.left.findIndex((q) => q.n === n), rows = seatView(l.asset, seatCount(l.asset)).row; let best = 1, bs = Infinity;
    for (let i = 1; i <= seatCount(l.asset); i++) { const v = seatView(l.asset, i), d = Math.abs((v.row - 0.5) / rows - along) * rows * 10 + (v.side > 0 === R ? 0 : 1000) + Math.abs(wallPlace(l.asset, v.z) - wall); if (d < bs) { bs = d; best = i; } } return `${c.label}-${best}`;
  }
  const seats = l.bays * l.berthsPerBay; if (p.type === 'berths' && (seats === p.total || ([80, 72, 64].includes(p.total) && seats >= p.total))) return `${c.label}-${n}`;
  const bay = Math.min(l.bays, Math.max(1, Math.round(along * l.bays + 0.5))); return `${c.label}-${(bay - 1) * l.berthsPerBay + (R ? 7 : 1)}`;
}
/** 0 at the window, 1 beside it, 2 at the aisle of three */
const wallPlace = (k: 'int_chair' | 'int_emu', z: number) => { const a = Math.abs(z); return k === 'int_chair' ? (a > 1.2 ? 0 : a > 0.6 ? 1 : 2) : a > 1.4 ? 0 : a > 1 ? 1 : 2; };
