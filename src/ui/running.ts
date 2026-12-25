/** Where a train should be by its timetable, for the train sheet. An estimate, and labelled so wherever it is shown. */
import type { Stop } from '../core/contracts';
export interface Running {
  state: 'running' | 'waiting'; /** last stop reached and the one ahead */ prev: number; next: number; halted: boolean; /** 0..1 of the whole trip, by km */ frac: number; km: number;
  /** average between the two stops */ kmh: number; /** minutes until the next stop, or until departure while waiting */ inMin: number;
}
const DAY = 1440, weekday = (day: number) => (((day + 4) % 7) + 7) % 7;
export function whereNow(stops: readonly Stop[], days: number, nowMs: number): Running | null {
  if (stops.length < 2) return null;
  const M = nowMs / 60000 + 330, D = stops[0].dep ?? 0, last = stops.length - 1, total = stops[last].km || 1, end = stops[last].arr ?? D, runs = (d: number) => !days || !!(days & (1 << weekday(d))), today = Math.floor((M - D) / DAY);
  for (let day = today; M - day * DAY <= end; day--) {
    if (!runs(day)) continue;
    const m = M - day * DAY; let i = 0; while (i < last - 1 && (stops[i + 1].arr ?? Infinity) <= m) i++;
    const a = stops[i], b = stops[i + 1], t0 = a.dep ?? a.arr ?? D, t1 = Math.max(t0 + 1, b.arr ?? t0 + 1), halted = m < t0, f = Math.min(1, Math.max(0, (m - t0) / (t1 - t0))), km = a.km + (b.km - a.km) * f;
    return { state: 'running', prev: i, next: i + 1, halted, frac: km / total, km, kmh: halted ? 0 : ((b.km - a.km) / (t1 - t0)) * 60, inMin: halted ? t0 - m : t1 - m };
  }
  for (let day = today + 1; day < today + 9; day++) if (runs(day)) return { state: 'waiting', prev: 0, next: 0, halted: true, frac: 0, km: 0, kmh: 0, inMin: day * DAY + D - M };
  return null;
}
/** Height and compass direction (clockwise from north) of the sun in radians, good to about a degree: enough to shade the ribbon and to name the sunny side. */
export function sunPlace(ms: number, lat: number, lon: number): { alt: number; az: number } {
  const d = ms / 864e5 - 10957.5, R = Math.PI / 180, g = (357.53 + 0.9856 * d) * R, l = (280.46 + 0.98565 * d + 1.915 * Math.sin(g)) * R, dec = Math.asin(0.3978 * Math.sin(l)), ra = Math.atan2(0.9175 * Math.sin(l), Math.cos(l)), h = (280.46 + 360.98565 * d + lon) * R - ra, p = lat * R;
  return { alt: Math.asin(Math.sin(p) * Math.sin(dec) + Math.cos(p) * Math.cos(dec) * Math.cos(h)), az: Math.atan2(-Math.sin(h) * Math.cos(dec), Math.sin(dec) * Math.cos(p) - Math.cos(dec) * Math.sin(p) * Math.cos(h)) };
}
export const sunHeight = (ms: number, lat: number, lon: number): number => sunPlace(ms, lat, lon).alt;
