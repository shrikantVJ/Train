/** Map space: Web Mercator kilometres around 80E 22N. +x east, +y north, +z up. Float32 stays good to about 10 cm across India. */
const R = 6378.137, D = Math.PI / 180, LON0 = 80, M0 = Math.log(Math.tan(Math.PI / 4 + 11 * D));
export const mx = (lon: number) => R * (lon - LON0) * D;
export const my = (lat: number) => R * (Math.log(Math.tan(Math.PI / 4 + (lat * D) / 2)) - M0);
export const lonOf = (x: number) => x / R / D + LON0;
export const latOf = (y: number) => (2 * Math.atan(Math.exp(y / R + M0)) - Math.PI / 2) / D;
/** Mercator stretches the ground by this much at a latitude. */
export const stretch = (y: number) => 1 / Math.cos(latOf(y) * D);
/** Window covered by the raster assets; must match dev/map.build.py. */
export const WIN = { x0: mx(48), x1: mx(112), y0: my(1), y1: my(41) };
/** India inside its margins, used to frame the first view. */
export const INDIA = { x0: mx(68.1), x1: mx(97.4), y0: my(8), y1: my(37.1) };

/** Unit vector to the sun in earth-fixed axes (x: lon 0, y: lon 90E, z: north). Good to about 0.02 degrees. */
export function sunVector(ms: number, out: { set(x: number, y: number, z: number): unknown }): void {
  const d = ms / 86400000 + 2440587.5 - 2451545, g = (357.529 + 0.98560028 * d) * D, q = 280.459 + 0.98564736 * d;
  const L = (q + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * D, e = (23.439 - 3.6e-7 * d) * D;
  const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L)), gmst = (18.697374558 + 24.06570982441908 * d) * 15 * D, lon = ra - gmst;
  out.set(Math.cos(dec) * Math.cos(lon), Math.cos(dec) * Math.sin(lon), Math.sin(dec));
}
