import { fbm2, smooth, clamp } from '../../core/rng';
/** Weather is artistic unless someone sets it: slow, repeatable drift of thin winter cloud, and early-morning ground mist where there is water. */
export interface Weather { cloud: number; cirrus: number; rain: number; fog: number }
let forced: Partial<Weather> = {};
/** Override any part (0..1); pass null to return to the automatic weather. Other modules, photo mode and the UI may call this. */
export function setWeather(w: Partial<Weather> | null): void { forced = w ? { ...forced, ...w } : {}; }
export function weatherAt(ms: number, lat: number, lon: number, hour: number, water: number, o: Weather): Weather {
  const t = ms / 3600e3, m = new Date(ms).getUTCMonth(), winter = m >= 10 || m <= 1 ? 1 : m === 2 || m === 9 ? 0.4 : 0;
  o.cloud = forced.cloud ?? clamp(0.33 + 0.42 * fbm2(t * 0.21 + lon * 0.7, lat * 0.9 + 3.3, 3), 0.04, 0.75); o.cirrus = forced.cirrus ?? clamp(0.4 + 0.7 * fbm2(t * 0.13 - 7, lat * 0.6 + lon * 0.4, 2), 0.1, 1); o.rain = forced.rain ?? 0;
  o.fog = forced.fog ?? winter * smooth(2.5, 5.4, hour) * (1 - smooth(7.2, 9.2, hour)) * clamp(0.35 + water * 0.9 + 0.5 * fbm2(lat * 9, lon * 9, 2), 0, 1); return o;
}
