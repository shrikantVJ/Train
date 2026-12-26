/** Published distances against our drawn line. They run apart (the Konkan line's published figures are a third longer than the rails), so both are tied together at every station. */
export interface Scale { /** published km at a chainage */ km(s: number): number; /** chainage at a published km */ s(km: number): number }
export function kmScale(stops: readonly { km: number }[], at: ArrayLike<number>): Scale {
  const n = stops.length, walk = (x: number, X: (i: number) => number, Y: (i: number) => number) => { if (x <= X(0)) return Y(0); for (let i = 1; i < n; i++) if (x <= X(i)) return Y(i - 1) + ((Y(i) - Y(i - 1)) * (x - X(i - 1))) / Math.max(1e-6, X(i) - X(i - 1)); return Y(n - 1); }, K = (i: number) => stops[i].km, S = (i: number) => at[i];
  return { km: (s) => walk(s, S, K), s: (km) => walk(km, K, S) };
}
/** Notes for the two trains measured by hand carry published km. In all other files km is a plain share of the line, so station by station would put them in the wrong place. */
const PUBLISHED = new Set(['22102', '22101']);
export const factPlace = (no: string, scale: Scale, endKm: number, length: number) => (km: number): number => (PUBLISHED.has(no) ? scale.s(km) : (km / endKm) * length);
