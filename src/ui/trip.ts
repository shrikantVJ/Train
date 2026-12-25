/** From the words on a ticket to a place in the ride: which coach, which berth, which minute. Pure, so it can be tested. */
import type { Coach, CoachKind, Stop } from '../core/contracts';
import type { TicketClass } from '../pnr/ticket';
import { CLASS_OF_COACH } from '../pnr/ticket';
import { istMidnight, istWeekday } from '../sim/runs';
import { planFor, seatOf } from './seatplan';

/** Codes printed on tickets today, where the 2016 timetable has the old one. */
export const OLD_CODE: Record<string, string> = { MMCT: 'BCT', CSMT: 'CSTM', DDU: 'MGS', PRYJ: 'ALD', VGLJ: 'JHS', KLBG: 'GR', SSS: 'UBL', RKMP: 'HBJ', NDPM: 'HBD', AYC: 'FD', SBIB: 'SBI' };
export const stopIndex = (stops: readonly Stop[], code: string | null): number => (code ? stops.findIndex((s) => s.code === code || s.code === OLD_CODE[code] || OLD_CODE[s.code] === code) : -1);
export interface When { /** the day the train left its first station */ runDate: string; /** when it leaves the station on the ticket */ boardMs: number; endMs: number; stop: number; live: boolean; runs: boolean }
export function whenFor(stops: readonly Stop[], days: number, date: string, from: string | null, nowMs: number): When {
  const i = Math.max(0, stopIndex(stops, from)), k = i === stops.length - 1 ? 0 : i, dep = stops[k].dep ?? stops[k].arr ?? 0, zero = istMidnight(date) - Math.floor(dep / 1440) * 864e5, runDate = new Date(zero + 198e5).toISOString().slice(0, 10), boardMs = zero + dep * 60000, endMs = zero + (stops[stops.length - 1].arr ?? dep) * 60000;
  return { runDate, boardMs, endMs, stop: k, live: nowMs >= boardMs - 30 * 60000 && nowMs <= endMs, runs: !days || !!(days & (1 << istWeekday(runDate))) };
}
const KINDS: Record<TicketClass, CoachKind[]> = { '1A': ['ac1', 'ac2'], '2A': ['ac2', 'ac1', 'ac3'], '3A': ['ac3'], '3E': ['ac3'], SL: ['sleeper'], CC: ['chair'], EC: ['chair'], '2S': ['general', 'chair'], GEN: ['general', 'emu'] };
export interface Seated { coach: string; berth: number; /** the coach on the ticket is not in the order used here */ moved: boolean; /** the berth number does not exist in our plan of the coach */ other: boolean }
/** The coach on the ticket when the ride has it, else the nearest number of the same class. Null when the train has no such class. */
export function seatFor(coaches: readonly Coach[], want: { coach?: string | null; berth?: number | null; klass?: TicketClass | null }): Seated | null {
  const sit = coaches.filter((c) => c.interior && planFor(c)), label = (want.coach ?? '').toUpperCase().replace(/[\s-]/g, '').replace(/^([A-Z]+)0+(?=\d)/, '$1'), [, letters = '', num = ''] = /^([A-Z]+)(\d*)$/.exec(label) ?? [], klass = want.klass ?? CLASS_OF_COACH[letters] ?? null; let c = sit.find((x) => x.label === label), moved = false;
  if (!c) { moved = !!label; const kinds = klass ? KINDS[klass] : [], n = +num || 1, pool = sit.filter((x) => x.label.replace(/\d+$/, '') === letters), same = pool.length ? pool : kinds.map((k) => sit.filter((x) => x.kind === k)).find((l) => l.length) ?? []; c = same.reduce<Coach | undefined>((a, b) => (!a || Math.abs(+b.label.replace(/\D/g, '') - n) < Math.abs(+a.label.replace(/\D/g, '') - n) ? b : a), undefined); }
  if (!c) return null; const p = planFor(c)!, b = want.berth ?? 0, ok = !!seatOf(p, b); return { coach: c.label, berth: ok ? b : p.rows[Math.floor(p.rows.length / 2)].left[0].n, moved, other: !ok && !!want.berth };
}
