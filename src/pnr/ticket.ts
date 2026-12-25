/**
 * Reads a booking message or the text of a ticket, on the phone and nowhere else.
 *
 * Privacy: the PNR, the names, the phone number and the fare are never returned, kept, logged or sent. The first thing that happens is that every long
 * number is blanked out. What comes back is only what the ride needs: train, date, class, coach, berth and the two station codes.
 */
export interface TicketSeat { coach: string; berth: number; /** a shared side lower berth, not yet a full one */ rac: boolean }
export interface Ticket {
  train: string | null; /** YYYY-MM-DD, the day you board */ date: string | null; klass: TicketClass | null; from: string | null; to: string | null; /** minutes from midnight at your station */ dep: number | null;
  seats: TicketSeat[]; status: 'confirmed' | 'rac' | 'waiting' | 'unknown'; /** place in the RAC or waiting list */ queue: number | null;
}
export type TicketClass = '1A' | '2A' | '3A' | '3E' | 'SL' | 'CC' | 'EC' | '2S' | 'GEN';
export interface TicketOptions { nowMs?: number; /** true for a train in the timetable, used to choose between several five figure numbers */ knows?(no: string): boolean }

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], MON = `(${MONTHS.join('|')})[A-Z]*`;
const CLASSES: [RegExp, TicketClass][] = [
  [/\b(?:3E|3AC? ?ECONOMY|AC ?3 ?(?:TIER )?ECONOMY|THIRD AC ECONOMY)\b/, '3E'], [/\b(?:3A|3 ?AC|AC ?3(?: ?TIER)?|3 ?TIER AC|THIRD AC|AC THREE TIER)\b/, '3A'], [/\b(?:2A|2 ?AC|AC ?2(?: ?TIER)?|2 ?TIER AC|SECOND AC|AC TWO TIER)\b/, '2A'], [/\b(?:1A|1 ?AC|AC ?1|FIRST AC|AC FIRST(?: CLASS)?)\b/, '1A'],
  [/\b(?:EC|EA|EXEC(?:UTIVE)?(?: CHAIR CAR| CLASS)?)\b/, 'EC'], [/\b(?:CC|(?:AC )?CHAIR ?CAR)\b/, 'CC'], [/\b(?:2S|SECOND SITTING)\b/, '2S'], [/\b(?:SL|SLEEPER(?: CLASS)?)\b/, 'SL'], [/\b(?:UNRESERVED|GENERAL CLASS)\b/, 'GEN'],
];
/** Letters painted before a coach number, by class. */
export const CLASS_OF_COACH: Record<string, TicketClass> = { S: 'SL', SE: 'SL', B: '3A', BE: '3E', G: '3A', M: '3E', A: '2A', AB: '2A', H: '1A', HA: '1A', HB: '1A', C: 'CC', K: 'CC', E: 'EC', D: '2S' };
const COACH = '(?:HA|HB|AB|BE|SE|[SBAHMCEDGK])', two = (n: number) => String(n).padStart(2, '0');

function tidy(raw: string): string {
  return raw.normalize('NFKC').replace(/[\u0966-\u096f]/g, (c) => String(c.charCodeAt(0) - 0x966)).toUpperCase().replace(/[\u2010-\u2015\u2212]/g, '-').replace(/[\u200b-\u200f\ufeff*_]/g, '').replace(/\r/g, '\n')
    .replace(/\b(PNR(?: ?(?:NO|NUMBER))?[^0-9\n]{0,6})\d{3}[- ]\d{3,7}(?:[- ]\d{4})?\b/g, '$1 # ').replace(/\+?\b\d{7,}\b/g, ' # ') // PNR, phone, transaction and ticket numbers go first
    .replace(/\b(?:TOTAL |TICKET )?(?:FARE|AMOUNT|AMT|TOTAL|CHARGES?|SC|PG|RS\.?|INR|₹)(?:\s*[:=\-]?\s*(?:RS\.?|INR|₹)?\s*[\d,]+(?:\.\d+)?)/g, ' # ');
}
const valid = (y: number, m: number, d: number) => { const t = new Date(Date.UTC(y, m - 1, d)); return y >= 2015 && y <= 2099 && t.getUTCMonth() === m - 1 && t.getUTCDate() === d ? `${y}-${two(m)}-${two(d)}` : null; };
function dates(t: string, now: number): { at: number; end: number; iso: string }[] {
  const out: { at: number; end: number; iso: string }[] = [], y0 = new Date(now + 19800000).getUTCFullYear(), year = (s: string | undefined, m: number, d: number) => {
    if (s) return s.length === 2 ? 2000 + +s : +s; // no year on the ticket: the one that brings the day closest to today
    return [y0 - 1, y0, y0 + 1].reduce((a, b) => (Math.abs(Date.UTC(b, m - 1, d) - now) < Math.abs(Date.UTC(a, m - 1, d) - now) ? b : a));
  }, put = (m: RegExpMatchArray, y: number, mo: number, d: number) => { const iso = valid(y, mo, d); if (iso && !out.some((o) => m.index! < o.end && m.index! + m[0].length > o.at)) out.push({ at: m.index!, end: m.index! + m[0].length, iso }); };
  for (const m of t.matchAll(/\b(20\d\d)-(\d{1,2})-(\d{1,2})\b/g)) put(m, +m[1], +m[2], +m[3]);
  for (const m of t.matchAll(/\b(\d{1,2})[-/.](\d{1,2})[-/.](20\d\d|\d\d)\b/g)) put(m, year(m[3], 0, 0), +m[2], +m[1]);
  for (const m of t.matchAll(new RegExp(`\\b(\\d{1,2})(?:ST|ND|RD|TH)?[-/ ,.]*${MON}[-/ ,.']*(20\\d\\d|\\d\\d(?![:\\d]))?`, 'g'))) { const mo = MONTHS.indexOf(m[2]) + 1; put(m, year(m[3], mo, +m[1]), mo, +m[1]); }
  for (const m of t.matchAll(new RegExp(`\\b${MON} (\\d{1,2})(?:ST|ND|RD|TH)?,? ?(20\\d\\d)?\\b`, 'g'))) { const mo = MONTHS.indexOf(m[1]) + 1; put(m, year(m[3], mo, +m[2]), mo, +m[2]); }
  return out.sort((a, b) => a.at - b.at);
}
function pickDate(t: string, now: number): string | null {
  const all = dates(t, now); if (!all.length) return null; const before = (at: number, n: number) => t.slice(Math.max(0, at - n), at), good = /(?:DOJ|JOURNEY|\bDT|START|BOARDING|DEPART\w*|DEP|TRAVEL)[^0-9]{0,24}$/, bad = /(?:BOOK\w*|TRANSACTION|ISSUED?|PRINTED?|GENERATED)[^0-9]{0,24}$/;
  return (all.find((d) => good.test(before(d.at, 36)) && !/BOOK|TRANSACTION/.test(before(d.at, 14))) ?? all.find((d) => !bad.test(before(d.at, 36))) ?? null)?.iso ?? null;
}
function pickTrain(t: string, knows?: (no: string) => boolean): string | null {
  const named = [...t.matchAll(/\b(?:TRN|TRAIN|TR|T\.?NO)\b[^0-9]{0,44}?(?<![\d.])(\d{5})(?![\d.])/g)].map((m) => m[1]), loose = [...t.matchAll(/(?<![\d.,#:-])\b(\d{5})\b(?![\d.])/g)].map((m) => m[1]).filter((n) => !/^[2-9]\d0{3}$/.test(n));
  const all = [...named, ...loose]; if (knows) { const k = all.find(knows); if (k) return k; } return named[0] ?? (loose.length ? loose[0] : null);
}
function seatsIn(t: string): TicketSeat[] {
  const out: TicketSeat[] = [], put = (coach: string, berth: number, rac: boolean) => { if (berth >= 1 && berth <= 120 && !out.some((s) => s.coach === coach && s.berth === berth)) out.push({ coach, berth, rac }); };
  const word = '(?:(?:SEAT|BERTH|BTH|ST|NO|NUMBER|NOS|SEATS|BERTHS|\\([A-Z0-9 ]+\\))[\\s./:#-]*)*', tail = '(?!\\d|[:.]\\d|\\s?[-/]\\s?\\d)';
  const list = new RegExp(`(?<![A-Z0-9])(?:COACH[\\s./:NO-]*)?(${COACH})-?(\\d{1,2})(?!\\d)[\\s,/:;|-]+${word}(\\d{1,3})${tail}((?:\\s*(?:,|&|AND|\\+)\\s*\\d{1,3}${tail}(?!\\s?(?:YRS|YEARS|[AP]M)))*)`, 'g');
  for (const m of t.matchAll(list)) { const coach = m[1] + +m[2], lead = t.slice(Math.max(0, m.index! - 14), m.index!), rac = /\bRAC[\s/:,-]*(?:COACH\s*)?$/.test(lead); put(coach, +m[3], rac); for (const n of (m[4] ?? '').match(/\d+/g) ?? []) put(coach, +n, rac); }
  for (const m of t.matchAll(new RegExp(`\\b(?:SEAT|BERTH)[\\s./:#NO-]*(\\d{1,3})\\b[^A-Z0-9]{1,4}(?:(?:LOWER|MIDDLE|UPPER|SIDE LOWER|SIDE UPPER|LB|MB|UB|SL|SU|WS|AISLE|IN|OF)[\\s,/()-]*)*COACH[\\s./:NO-]*(${COACH})-?(\\d{1,2})\\b`, 'g'))) put(m[2] + +m[3], +m[1], false);
  return out;
}

/** Never throws. Fields that the text does not give are null. */
export function parseTicket(raw: string, o: TicketOptions = {}): Ticket {
  const now = o.nowMs ?? Date.now(), t = tidy(raw.slice(0, 20000)), current = t.search(/CURRENT\s+STATUS/); let part = current >= 0 ? t.slice(current) : t, seats = seatsIn(part);
  const wait = (x: string) => /\b(?:GN|RL|PQ|TQ|CK|RS|RQ|NOSB|P)?W\/?L\b[\s/#:,-]*(\d{1,3})?|\bWAIT(?:ING)?[ -]?LIST(?:ED)?\b[^0-9]{0,6}(\d{1,3})?/.exec(x), rac = (x: string) => /\bRAC\b[\s/#:,-]*(\d{1,3})?/.exec(x);
  if (!seats.length && current >= 0 && !wait(part) && !rac(part)) { part = t; seats = seatsIn(t); }
  // the last figure in "GNWL/23/WL 10" is where the queue stands now
  const w = seats.length ? null : wait([...part.split(/(?=\b(?:GN|RL|PQ|TQ|CK|RS|RQ)?W\/?L\b)/)].pop()!) ?? wait(part), r = rac(part), sure = seats.filter((s) => !s.rac), status: Ticket['status'] = sure.length ? 'confirmed' : seats.length || (r && !w) ? 'rac' : w ? 'waiting' : 'unknown';
  const klass = CLASSES.find(([re]) => re.test(t.replace(/\bSL\b(?=[\s,/)]*(?:\n|$|P\d))/g, seats.length ? ' ' : 'SL')))?.[1] ?? CLASS_OF_COACH[seats[0]?.coach.replace(/\d+/, '') ?? ''] ?? null;
  const pair = /(?:^|[\s,;:(])([A-Z]{2,5})\s?-\s?([A-Z]{2,5})(?=[\s,;)]|$)/.exec(t.replace(/\b(?:SMS|E|DM|VM|AD|JD|BZ)-[A-Z]+/g, ' ')) ?? /\b(?:FRM|FROM)\b[\s:.-]*([A-Z]{2,5})[\s,;]+TO\b[\s:.-]*([A-Z]{2,5})\b/.exec(t), codes = [...t.matchAll(/\(([A-Z]{2,5})\)/g)].map((m) => m[1]).filter((c) => !['SL', 'CC', 'EC', 'GN', 'TQ', 'PQ', 'AC', 'CNF', 'RAC', 'WL', 'INR', 'IRCTC', 'LB', 'MB', 'UB', 'SU', 'ERS', 'UTS', 'VRM'].includes(c));
  const d = /\b(?:DP|DEP|DEPARTURE|DEPARTS?|SCHEDULED DEPARTURE)\b[^0-9]{0,8}(?:[\d-]{8,10}\s+)?([01]?\d|2[0-3]):([0-5]\d)/.exec(t);
  return { train: pickTrain(t, o.knows), date: pickDate(t, now), klass, from: pair?.[1] ?? codes[0] ?? null, to: pair?.[2] ?? codes[1] ?? null, dep: d ? +d[1] * 60 + +d[2] : null, seats, status, queue: status === 'waiting' && w ? +(w[1] ?? w[2] ?? 0) || null : status === 'rac' && !seats.length && r?.[1] ? +r[1] : null };
}
