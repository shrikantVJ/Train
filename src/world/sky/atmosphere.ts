/**
 * Earth-like atmosphere solved on the CPU: Rayleigh + aerosol + ozone single scattering with an isotropic multiple-scattering
 * term (after Hillaire 2020). It fills a small "sky view" table that the dome, the environment map and the fog all read, so a
 * phone pays one texture lookup per pixel for real twilight colours. Work is a generator, so it can be spread over frames.
 */
const RG = 6360e3, RT = 6440e3, HR = 8000, HM = 1250;
/** scattering per metre at about 615, 545 and 455 nm, where screen primaries sit; ozone's orange band is what keeps twilight blue */
const BR = [8.4e-6, 13.7e-6, 30.5e-6], BO = [2.1e-6, 1.85e-6, 0.14e-6], ALB = [0.95, 0.925, 0.885];
const NH = 24, NM = 64, SH = 12, SM = 20;
export const AZ = 32, EL = 32;
const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);
type V3 = [number, number, number];

export class Atmosphere {
  private T = new Float32Array(NH * NM * 3); private M = new Float32Array(SH * SM * 3); private haze = -1; private bm = 0; private t: V3 = [0, 0, 0]; private m: V3 = [0, 0, 0];
  /** haze 0..1.2: aerosol optical depth from clean winter air to a smoggy plain */
  *setHaze(haze: number): Generator<void> {
    if (Math.abs(haze - this.haze) < 0.025) return; this.haze = haze; this.bm = (0.035 + 0.17 * haze * haze + 0.06 * haze) / HM;
    for (let i = 0; i < NH; i++) { const h = (i / (NH - 1)) ** 2 * 79e3; for (let j = 0; j < NM; j++) { const u = j / (NM - 1), mu = -0.2 + 1.2 * u * u; this.depth(h, mu, this.t); this.T.set(this.t, (i * NM + j) * 3); } if (i % 6 === 5) yield; }
    // multiple scattering: average light a parcel of air receives from all other air, summed as a geometric series
    const dirs = 14, L: V3 = [0, 0, 0], F: V3 = [0, 0, 0];
    for (let i = 0; i < SH; i++) { const h0 = (i / (SH - 1)) ** 2 * 60e3 + 10; for (let j = 0; j < SM; j++) { const ms = -0.35 + (1.35 * j) / (SM - 1), ss = Math.sqrt(Math.max(0, 1 - ms * ms)); L.fill(0); F.fill(0);
      for (let d = 0; d < dirs; d++) { const mv = 1 - (2 * (d + 0.5)) / dirs, ph = d * 2.39996, sv = Math.sqrt(1 - mv * mv), cs = mv * ms + sv * ss * Math.cos(ph); this.march(h0, mv, ms, cs, 9, true, L, F); }
      const k = (i * SM + j) * 3; for (let c = 0; c < 3; c++) this.M[k + c] = L[c] / dirs / (1 - Math.min(0.94, F[c] / dirs)); } yield; }
  }
  private depth(h: number, mu: number, o: V3) {
    const r = RG + h, b = r * mu, s1 = -b + Math.sqrt(b * b + RT * RT - r * r), n = 22; let dr = 0, dm = 0, dz = 0; let p = 0;
    for (let i = 1; i <= n; i++) { const e = (i / n) ** 2 * s1, s = (p + e) / 2, ds = e - p; p = e; const y = Math.max(0, Math.sqrt(r * r + s * s + 2 * s * b) - RG); dr += Math.exp(-y / HR) * ds; dm += Math.exp(-y / HM) * ds; dz += Math.max(0, 1 - Math.abs(y - 25e3) / 15e3) * ds; }
    for (let c = 0; c < 3; c++) o[c] = Math.exp(-(BR[c] * dr + (this.bm / ALB[c]) * dm + BO[c] * dz));
  }
  /** colour of direct light reaching height h from a source at sine-elevation mu, with the Earth's own shadow */
  trans(h: number, mu: number, o: V3): V3 {
    const r = RG + h, mh = -Math.sqrt(Math.max(0, 1 - (RG / r) ** 2)), vis = clamp((mu - mh) / 0.011 + 0.5, 0, 1); if (vis <= 0) { o[0] = o[1] = o[2] = 0; return o; }
    const y = Math.sqrt(clamp(h / 79e3, 0, 1)) * (NH - 1), x = Math.sqrt(clamp((mu + 0.2) / 1.2, 0, 1)) * (NM - 1), i = Math.min(NH - 2, y | 0), j = Math.min(NM - 2, x | 0), fy = y - i, fx = x - j, k = (i * NM + j) * 3, T = this.T;
    for (let c = 0; c < 3; c++) o[c] = vis * ((T[k + c] * (1 - fx) + T[k + 3 + c] * fx) * (1 - fy) + (T[k + NM * 3 + c] * (1 - fx) + T[k + NM * 3 + 3 + c] * fx) * fy); return o;
  }
  private multi(h: number, mu: number, o: V3) { const y = Math.sqrt(clamp(h / 60e3, 0, 1)) * (SH - 1), x = clamp((mu + 0.35) / 1.35, 0, 1) * (SM - 1), i = Math.min(SH - 2, y | 0), j = Math.min(SM - 2, x | 0), fy = y - i, fx = x - j, k = (i * SM + j) * 3, M = this.M; for (let c = 0; c < 3; c++) o[c] = (M[k + c] * (1 - fx) + M[k + 3 + c] * fx) * (1 - fy) + (M[k + SM * 3 + c] * (1 - fx) + M[k + SM * 3 + 3 + c] * fx) * fy; }
  /** in-scattered light along a view ray; ms/cs are the source's sine elevation and the cosine between view and source */
  private march(h0: number, mv: number, ms: number, cs: number, n: number, iso: boolean, L: V3, F: V3 | null) {
    const r = RG + h0, b = r * mv, dg = b * b - r * r + RG * RG, hit = mv < 0 && dg > 0, s1 = hit ? -b - Math.sqrt(dg) : -b + Math.sqrt(b * b + RT * RT - r * r), g = 0.77, pr = iso ? 0.0796 : 0.0597 * (1 + cs * cs), pm = iso ? 0.0796 : ((0.1194 * (1 - g * g)) / (2 + g * g)) * (1 + cs * cs) * Math.pow(Math.max(1e-4, 1 + g * g - 2 * g * cs), -1.5), sv = Math.sqrt(Math.max(0, 1 - mv * mv)), smv = Math.sqrt(Math.max(0, 1 - ms * ms)), ct = sv * smv > 1e-5 ? (cs - mv * ms) / (sv * smv) : 0;
    let p = 0, t0 = 1, t1 = 1, t2 = 1; const t = this.t, m = this.m, V = [t0, t1, t2];
    for (let i = 1; i <= n; i++) { const e = (i / n) ** 2 * s1, s = (p + e) / 2, ds = e - p; p = e; const rr = Math.sqrt(r * r + s * s + 2 * s * b), y = Math.max(0, rr - RG), er = Math.exp(-y / HR), em = Math.exp(-y / HM) * this.bm, oz = Math.max(0, 1 - Math.abs(y - 25e3) / 15e3), mu = (r * ms + s * (mv * ms + sv * smv * ct)) / rr;
      this.trans(y, mu, t); if (!iso) this.multi(y, mu, m);
      for (let c = 0; c < 3; c++) { const sr = BR[c] * er, a = Math.exp(-(sr + em / ALB[c] + BO[c] * oz) * ds), I = (V[c] * (1 - a)) / Math.max(1e-12, sr + em / ALB[c] + BO[c] * oz); L[c] += I * ((sr * pr + em * pm) * t[c] + (iso ? 0 : (sr + em) * m[c])); if (F) F[c] += I * (sr + em); V[c] *= a; } }
    if (hit) { this.trans(0, ms, t); const e = Math.max(0, ms) * 0.0796 * 0.8; for (let c = 0; c < 3; c++) L[c] += V[c] * t[c] * e; }
  }
  /**
   * Sky radiance for unit illuminance, RGBA rows from the horizon up (elevation = v^2 * 90 deg), columns away from the source (azimuth = u^2 * 180 deg).
   */
  *sky(ms: number, out: Float32Array, rowsPerSlice = 2): Generator<void> {
    const L: V3 = [0, 0, 0], ss = Math.sqrt(Math.max(0, 1 - ms * ms));
    for (let j = 0; j < EL; j++) { const el = Math.max(0.006, ((j + 0.5) / EL) ** 2 * Math.PI * 0.5), mv = Math.sin(el), sv = Math.cos(el); for (let i = 0; i < AZ; i++) { const az = (i / (AZ - 1)) ** 2 * Math.PI; L.fill(0); this.march(60, mv, ms, mv * ms + sv * ss * Math.cos(az), 18, false, L, null); const k = (j * AZ + i) * 4; out[k] = L[0]; out[k + 1] = L[1]; out[k + 2] = L[2]; out[k + 3] = 1; } if (j % rowsPerSlice === rowsPerSlice - 1) yield; }
  }
}
/** cosine-weighted mean radiance of a table, i.e. what a flat field receives divided by pi */
export function meanSky(t: Float32Array, o: V3 = [0, 0, 0], off = 0): V3 {
  o[0] = o[1] = o[2] = 0; let W = 0; for (let j = 0; j < EL; j++) { const v = (j + 0.5) / EL, el = v * v * Math.PI * 0.5, w0 = v * Math.sin(el) * Math.cos(el); for (let i = 0; i < AZ; i++) { const w = w0 * ((i + 0.25) / AZ), k = off + (j * AZ + i) * 4; W += w; o[0] += t[k] * w; o[1] += t[k + 1] * w; o[2] += t[k + 2] * w; } } o[0] /= W; o[1] /= W; o[2] /= W; return o;
}
export const luma = (r: number, g: number, b: number) => r * 0.2126 + g * 0.7152 + b * 0.0722;
/** toHalfFloat without table lookups being needed elsewhere */
export const run = (g: Generator<void>) => { while (!g.next().done); };
