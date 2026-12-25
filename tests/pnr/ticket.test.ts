import fs from 'node:fs'; import { describe, expect, it, vi } from 'vitest'; import { parseTicket, type Ticket } from '../../src/pnr/ticket';
/** Every number, name and phone here is invented. PNRs begin with 0, which no real one does. */
const P = '0' + '123456789', now = Date.parse('2026-12-20T10:00:00+05:30'), read = (s: string) => parseTicket(s, { nowMs: now, knows: (n) => ['22102', '12951', '12009', '16345', '12137', '12301', '12123'].includes(n) });
type Want = Partial<Omit<Ticket, 'seats'>> & { seats?: string[] };
const CASES: [string, string, Want][] = [
  ['IRCTC, one passenger', `PNR:${P},TRN:22102,DOJ:25-12-26,3A,MDU-LTT,DP:16:00,TEST NAME,B3 33,Fare:1845.0,SC:17.7+PG CHGS`, { train: '22102', date: '2026-12-25', klass: '3A', from: 'MDU', to: 'LTT', dep: 960, seats: ['B3-33'], status: 'confirmed' }],
  ['four digit year', `PNR:${P},TRN:22102,DOJ:25-12-2026,SL,MDU-LTT,DP:16:00,TEST NAME,S5 39,Fare:805,SC:11.8+PG`, { date: '2026-12-25', klass: 'SL', seats: ['S5-39'] }],
  ['three passengers', `PNR:${P},TRN:12137,DOJ:02-01-27,SL,CSTM-NDLS,DP:19:35,A TEST+2,S5 12,S5 13,S5 14,Fare:2190.0`, { train: '12137', date: '2027-01-02', seats: ['S5-12', 'S5-13', 'S5-14'] }],
  ['one coach, a list of berths', `PNR-${P} Trn:12951 Dt:28-12-26 Frm BCT to NDLS Cls:2A P1-A1,23,25,26 Chart Prepared`, { train: '12951', date: '2026-12-28', klass: '2A', from: 'BCT', to: 'NDLS', seats: ['A1-23', 'A1-25', 'A1-26'] }],
  ['new lines, slashes', `PNR: ${P}\nTrain: 12951\nDOJ: 28/12/2026\nClass: 3A\nCNF/B4/17/LOWER`, { train: '12951', date: '2026-12-28', seats: ['B4-17'], status: 'confirmed' }],
  ['RAC with a berth', `PNR:${P},TRN:22102,DOJ:25-12-26,SL,MDU-LTT,DP:16:00,TEST NAME,RAC S7 39,Fare:805`, { seats: ['S7-39'], status: 'rac', queue: null }],
  ['RAC without a berth', `PNR:${P},TRN:22102,DOJ:25-12-26,SL,MDU-LTT,DP:16:00,TEST NAME,RAC 12,Fare:805`, { seats: [], status: 'rac', queue: 12 }],
  ['RAC with slashes', `Train No 12137 dated 26-Dec-2026 Class SL. Passenger 1: RAC/S3/7`, { train: '12137', date: '2026-12-26', seats: ['S3-7'], status: 'rac' }],
  ['waiting list', `PNR:${P},TRN:12301,DOJ:30-12-26,2A,HWH-NDLS,DP:16:50,TEST NAME,WL 14,Fare:2905.0`, { train: '12301', seats: [], status: 'waiting', queue: 14 }],
  ['general waiting list with two figures', `PNR ${P} TRN 12301 DOJ 30-12-26 3A HWH-NDLS TEST NAME GNWL/23/WL 10`, { status: 'waiting', queue: 10, seats: [] }],
  ['W/L written with a slash', `PNR:${P},TRN:22102,DOJ:25-12-26,SL,MDU-LTT,DP:16:00,TEST NAME,W/L 5,Fare:805`, { status: 'waiting', queue: 5 }],
  ['e-ticket text', `IRCTC Electronic Reservation Slip (ERS)\nBooked From MADURAI JN (MDU) To LOKMANYATILAK T (LTT)\nStart Date* 25-Dec-2026  Departure* 16:00 25-Dec-2026\nPNR ${P}\nTrain No./Name 22102 / MDU LTT SF EXP\nClass SLEEPER CLASS (SL)\nQuota GENERAL (GN)\nBooking Date 01-Dec-2026 11:23:10 HRS\n# Name Age Gender Booking Status Current Status\n1. TEST PERSON 34 M CNF/S5/39/SIDE LOWER CNF/S5/39/SIDE LOWER`, { train: '22102', date: '2026-12-25', klass: 'SL', from: 'MDU', to: 'LTT', seats: ['S5-39'], status: 'confirmed' }],
  ['waiting when booked, confirmed now', `Train 12951 Date of Journey 28-12-2026 Class 3A\nBooking Status: WL/12\nCurrent Status: CNF/B2/45/LB`, { seats: ['B2-45'], status: 'confirmed' }],
  ['confirmed coach, still waiting now', `Train 12951 Journey Date 28-12-2026 3A Booking Status GNWL/40 Current Status GNWL/8`, { seats: [], status: 'waiting', queue: 8 }],
  ['words for coach and berth', `Your ticket is confirmed. Train number 22102, boarding 25 Dec 2026, coach B3, berth 33. Happy journey`, { train: '22102', date: '2026-12-25', klass: '3A', seats: ['B3-33'] }],
  ['berth before coach', `Train 22102 on 25 December. Seat no 33 (LOWER) in coach B3.`, { date: '2026-12-25', seats: ['B3-33'] }],
  ['Coach No and Seat/Berth labels', `Train No: 12123\nDate Of Journey: 27.12.2026\nCoach No: D5\nSeat/Berth No: 84`, { train: '12123', date: '2026-12-27', klass: '2S', seats: ['D5-84'] }],
  ['chair car', `PNR:${P},TRN:12009,DOJ:26-12-26,CC,MMCT-ADI,DP:06:20,TEST NAME,C7 53,Fare:1190.0`, { train: '12009', klass: 'CC', seats: ['C7-53'], dep: 380 }],
  ['executive class', `PNR:${P},TRN:12009,DOJ:26-12-26,EC,MMCT-ADI,DP:06:20,TEST NAME,E1 4`, { klass: 'EC', seats: ['E1-4'] }],
  ['first class cabin letters', `PNR:${P} TRN:12951 DOJ:28-12-26 1A BCT-NDLS TEST NAME HA1,5 `, { klass: '1A', seats: ['HA1-5'] }],
  ['AC 3 economy', `PNR:${P},TRN:22102,DOJ:25-12-26,3E,MDU-LTT,DP:16:00,TEST NAME,M2 61`, { klass: '3E', seats: ['M2-61'] }],
  ['chart prepared alert', `Chart prepared for PNR ${P}, Train 16345, DOJ 24-12-2026. P1: S9,72 P2: S9,71. Have a safe journey.`, { train: '16345', seats: ['S9-72', 'S9-71'] }],
  ['no year', `Trn 12951 28-Dec 3A B4 17 LB BCT-NDLS`, { date: '2026-12-28', seats: ['B4-17'] }],
  ['no year, just after new year', `Trn 12951 DOJ 03-Jan 3A B4 17`, { date: '2027-01-03' }],
  ['ISO date, lower case, extra spaces', `train   12951   on 2026-12-28   coach  b4   berth  17`, { train: '12951', date: '2026-12-28', seats: ['B4-17'] }],
  ['hyphen between coach and berth', `12951/28-12-26/3A/B4-17/CNF`, { train: '12951', date: '2026-12-28', seats: ['B4-17'] }],
  ['PNR with gaps and a phone number', `PNR 012-3456789 Mobile +910000000000 Train 22102 DOJ 25-12-26 S2 1`, { train: '22102', seats: ['S2-1'] }],
  ['fare that looks like a train', `Total fare Rs. 12951.00 Train No 22102 25-12-2026 A1 7`, { train: '22102', seats: ['A1-7'] }],
  ['Devanagari figures', `PNR:०१२३४५६७८९ TRN:२२१०२ DOJ:२५-१२-२६ SL S5 ३९`, { train: '22102', date: '2026-12-25', seats: ['S5-39'] }],
  ['long dashes and hidden characters', `TRN:22102 DOJ:25–12–26 SL MDU–LTT S5\u200b 39`, { date: '2026-12-25', from: 'MDU', seats: ['S5-39'] }],
  ['age and gender beside the name', `Train 22102 / 25-12-2026 / SL\n1 TEST PERSON M 34 S5 39 LB\n2 TEST OTHER F 31 S5 40 SU`, { seats: ['S5-39', 'S5-40'], klass: 'SL' }],
  ['general ticket', `UTS ticket. MADURAI to TRICHY. Unreserved. 25-12-2026`, { train: null, klass: 'GEN', seats: [], status: 'unknown' }],
  ['nothing useful', `Your OTP is 0000 and never share it`, { train: null, date: null, klass: null, seats: [], status: 'unknown' }],
];
describe('reading a ticket', () => {
  it('covers at least 25 shapes', () => expect(CASES.length).toBeGreaterThanOrEqual(25));
  for (const [name, text, want] of CASES) it(name, () => { const r = read(text), { seats, ...rest } = want; expect(r).toMatchObject(rest); if (seats) expect(r.seats.map((s) => `${s.coach}-${s.berth}`)).toEqual(seats); });
  it('gives back no PNR, name, phone or fare', () => { for (const [, text] of CASES) { const o = JSON.stringify(read(text)); expect(o).not.toContain(P); expect(o).not.toMatch(/\d{10}|TEST|PERSON|1845|MOBILE/i); } });
  it('sends, stores and logs nothing', () => { const net = vi.fn(), log = vi.spyOn(console, 'log'); vi.stubGlobal('fetch', net); CASES.forEach(([, t]) => read(t)); expect(net).not.toHaveBeenCalled(); expect(log).not.toHaveBeenCalled(); vi.unstubAllGlobals(); expect(fs.readFileSync('src/pnr/ticket.ts', 'utf8')).not.toMatch(/fetch\(|XMLHttp|sendBeacon|console\.|localStorage|sessionStorage|location\./); });
  it('survives odd input quickly', () => { const t = Date.now(); for (const s of ['', ' ', '\n'.repeat(9000), 'S5 '.repeat(6000), '1'.repeat(20000), 'COACH '.repeat(3000), 'TRAIN '.repeat(3000), '9,'.repeat(9000), 'WL'.repeat(9000)]) read(s); expect(Date.now() - t).toBeLessThan(1500); });
});
