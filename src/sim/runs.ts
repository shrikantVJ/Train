/** Which departure are we looking at? All dates are Indian dates, 'YYYY-MM-DD'. India has one time zone and no clock changes. */
const IST = 5.5 * 3600000, DAY = 86400000;
export const istDate = (ms: number) => new Date(ms + IST).toISOString().slice(0, 10);
export const istMidnight = (date: string) => Date.parse(`${date}T00:00:00Z`) - IST;
export const istWeekday = (date: string) => new Date(`${date}T00:00:00Z`).getUTCDay();
export const EVERY_DAY = 127;
/** Days of departure for trains we checked by hand; bit 0 is Sunday. 22102 leaves Madurai on Fridays. */
export const KNOWN_DAYS: Record<string, number> = { '22102': 1 << 5 };

export interface RunPick { runDate: string; phase: 'active' | 'upcoming' | 'finished' }
/** Active run first (the latest to leave when two are out at once), else one leaving within `soonH` hours, else the most recent, else the next. */
export function pickRun(nowMs: number, days: number, depMin: number, arrMin: number, soonH = 6): RunPick {
  const mask = days & 127 || EVERY_DAY, today = istMidnight(istDate(nowMs)); let last: string | null = null, next: string | null = null, nextAt = 0;
  for (let k = 8; k >= -8 - Math.ceil(arrMin / 1440); k--) { const m = today + k * DAY, date = istDate(m); if (!(mask & (1 << istWeekday(date)))) continue; const dep = m + depMin * 60000, arr = m + arrMin * 60000; if (nowMs < dep) { next = date; nextAt = dep; continue; } if (nowMs <= arr) return { runDate: date, phase: 'active' }; last = date; break; }
  if (next && nextAt - nowMs <= soonH * 3600000) return { runDate: next, phase: 'upcoming' }; return last ? { runDate: last, phase: 'finished' } : { runDate: next ?? istDate(nowMs), phase: 'upcoming' };
}
/** Every run that is out on the line now, newest first. Long daily trains have two. */
export function activeRuns(nowMs: number, days: number, depMin: number, arrMin: number): string[] { const mask = days & 127 || EVERY_DAY, today = istMidnight(istDate(nowMs)), out: string[] = []; for (let k = 0; k <= Math.ceil(arrMin / 1440); k++) { const m = today - k * DAY, date = istDate(m); if (mask & (1 << istWeekday(date)) && nowMs >= m + depMin * 60000 && nowMs <= m + arrMin * 60000) out.push(date); } return out; }
