import { getMoonIllumination, getMoonPosition, getPosition } from 'suncalc';
import type * as THREE from 'three';
const D = Math.PI / 180;
/** azimuth clockwise from north, altitude, both degrees -> world axes (+X east, +Y up, -Z north) */
export function dirFrom(azDeg: number, altDeg: number, o: THREE.Vector3): THREE.Vector3 { const a = azDeg * D, e = altDeg * D, c = Math.cos(e); return o.set(Math.sin(a) * c, Math.sin(e), -Math.cos(a) * c); }
export interface Heavens { sunAlt: number; sunAz: number; moonAlt: number; moonAz: number; /** lit share 0..1 */ moonFraction: number; /** 0 new, .5 full */ moonPhase: number; moonDistKm: number }
export function heavens(ms: number, lat: number, lon: number): Heavens {
  const t = new Date(ms), s = getPosition(t, lat, lon), m = getMoonPosition(t, lat, lon), i = getMoonIllumination(t);
  return { sunAlt: s.altitude, sunAz: s.azimuth, moonAlt: m.altitude, moonAz: m.azimuth, moonFraction: i.fraction, moonPhase: i.phase, moonDistKm: m.distance };
}
/** Rotation from equatorial axes (x to RA 0, y to RA 6h, z to the pole) to world axes, for stars and the Milky Way. */
export function equatorialToWorld(ms: number, lat: number, lon: number, o: THREE.Matrix3): THREE.Matrix3 {
  const d = ms / 86400000 + 2440587.5 - 2451545, L = ((280.46061837 + 360.98564736629 * d + lon) % 360) * D, cl = Math.cos(L), sl = Math.sin(L), cp = Math.cos(lat * D), sp = Math.sin(lat * D);
  return o.set(-sl, cl, 0, cp * cl, cp * sl, sp, sp * cl, sp * sl, -cp);
}
