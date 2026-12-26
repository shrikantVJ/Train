import { stopS } from '../../core/stations';
import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, damp, lerp, smooth, fbm2 } from '../../core/rng';
import { BIOMES } from '../biomes';
import { ATMO, installFog } from './fog';
import { LAMPS, ROWS, writeLamps, type TrainGlow } from './lampLight';
import { dimsOf } from '../train/consist';
import { AZ, Atmosphere, EL, luma, meanSky, run } from './atmosphere';
import { dirFrom, equatorialToWorld, heavens } from './astro';
import { SkyEnv, createDome, skyUniforms, type SkyUniforms } from './dome';
import { CloudMap } from './clouds';
import { GAL_N, createStars } from './stars';
import { moonTexture, noiseTexture } from './textures';
import { KeyLight } from './light';
import { weatherAt, type Weather } from './weather';
export { setWeather } from './weather';

/** Look-up by altitude in degrees, interpolated in log space. */
const curve = (p: readonly (readonly [number, number])[]) => (x: number) => { if (x <= p[0][0]) return p[0][1]; for (let i = 1; i < p.length; i++) if (x < p[i][0]) { const t = (x - p[i - 1][0]) / (p[i][0] - p[i - 1][0]); return Math.exp(lerp(Math.log(p[i - 1][1]), Math.log(p[i][1]), t)); } return p[p.length - 1][1]; };
/** Mean sky radiance by sun altitude: the real curve falls a million-fold after sunset, this one is what an adapted eye reports. Colour stays physical. */
const SKY = curve([[-18, 0.0008], [-12, 0.0045], [-8, 0.018], [-5, 0.054], [-2, 0.115], [0, 0.16], [3, 0.18], [10, 0.235], [25, 0.3], [55, 0.35]]);
const EXPO = curve([[-14, 3.0], [-9, 3.0], [-5, 2.95], [-2, 2.75], [0, 2.5], [3, 1.8], [10, 1.42], [30, 1.24], [55, 1.12]]);
const MOON_SKY = 0.055, MOON_LIGHT = 0.52;
type V3 = [number, number, number];

class Sky implements System {
  readonly name = 'sky';
  private atm = new Atmosphere(); private rawS = new Float32Array(AZ * EL * 4); private rawM = new Float32Array(AZ * EL * 4); private half = new Uint16Array(AZ * EL * 8).fill(0); private out = new Float32Array(AZ * EL * 8); private lut!: THREE.DataTexture;
  private u!: SkyUniforms; private dome!: ReturnType<typeof createDome>; private stars!: ReturnType<typeof createStars>; private env!: SkyEnv; private clouds!: CloudMap; private cl = { t: -99, c: -9, ci: -9, d: new THREE.Vector3(), x: 0, z: 0 }; private key!: KeyLight; private job: Generator<void> | null = null;
  private done = { sun: 99, moon: 99, haze: -9, oc: -9, frac: -1 }; private lit = { sun: 99, moon: 99, luma: -1, t: -99, oc: 0, tint: '' }; private w: Weather = { cloud: 0.3, cirrus: 0.5, rain: 0, fog: 0 }; private lastMs = 0; private fresh = true; private haze = 0.4; private wet = 0; private mean: V3 = [0.4, 0.4, 0.4]; private scale = 8; private gapT = 0;
  private A = { base: new THREE.Color(), wide: new THREE.Color(), tight: new THREE.Color(), moon: new THREE.Color(), up: new THREE.Color() }; private keyDir = new THREE.Vector3(0, 1, 0); private keyCol = new THREE.Color(); private tint = new THREE.Color(); private tmp = new THREE.Color(); private v = new THREE.Vector3(); private t3: V3 = [0, 0, 0];
  private towns: { x: number; z: number; w: number }[] = []; private slots = [0, 1, 2].map(() => ({ i: -1, a: 0 })); private tunnels: { s0: number; s1: number }[] = []; private pick = -9; private h = { sunAlt: 0, sunAz: 0, moonAlt: 0, moonAz: 0, moonFraction: 0, moonPhase: 0, moonDistKm: 0 };

  init(ctx: Ctx) {
    installFog(); this.lut = new THREE.DataTexture(this.half, AZ, EL * 2, THREE.RGBAFormat, THREE.HalfFloatType); this.lut.minFilter = this.lut.magFilter = THREE.LinearFilter; this.lut.colorSpace = THREE.LinearSRGBColorSpace; this.lut.needsUpdate = true;
    const noise = noiseTexture(); this.clouds = new CloudMap(ctx.renderer, noise, this.cloudSize(ctx)); this.u = skyUniforms(this.lut, noise, ctx.uniforms.uTime, this.clouds.u); this.dome = createDome(this.u, moonTexture(ctx.quality.tier === 'low' ? 128 : 256)); this.stars = createStars(this.u, ctx.quality.tier === 'low' ? 1600 : 3000); ctx.scene.add(this.dome.mesh, this.stars);
    ctx.scene.fog = new THREE.FogExp2(0xffffff, ctx.env.fogDensity); ctx.scene.background = null; this.key = new KeyLight(ctx); this.env = new SkyEnv(ctx.renderer, this.u, this.envSize(ctx)); this.places(ctx); this.update(ctx);
  }
  private cloudSize(ctx: Ctx) { return ctx.quality.tier === 'low' ? 1280 : ctx.quality.tier === 'medium' ? 2048 : 3072; }
  private envSize(ctx: Ctx) { return ctx.quality.tier === 'low' ? 64 : ctx.quality.tier === 'ultra' ? 256 : 128; }
  setQuality(ctx: Ctx) { this.key.build(); if (this.env.size !== this.envSize(ctx)) { this.env.dispose(); this.env = new SkyEnv(ctx.renderer, this.u, this.envSize(ctx)); this.fresh = true; } }
  /** Towns that light the night sky, and tunnels that take it away. */
  private places(ctx: Ctx) {
    const seen = new Set<string>(), p = { x: 0, y: 0, z: 0 }, add = (name: string, s: number, d: number, w: number) => { const k = name.toLowerCase().slice(0, 7); if (seen.has(k)) return; seen.add(k); ctx.track.at(clamp(s, 0, ctx.track.length), d, 0, p); this.towns.push({ x: p.x, z: p.z, w }); };
    for (const f of ctx.route.features) { if (f.type === 'tunnel') this.tunnels.push({ s0: f.s0, s1: f.s1 }); if (f.type === 'town') add(f.name ?? `${f.s0}`, (f.s0 + f.s1) / 2, f.d ?? 0, clamp(Math.sqrt(Number(f.params?.pop ?? 40000) / 1e5), 0.25, 5)); }
    for (const s of ctx.route.stops) add(s.name, stopS(ctx.route, s), 0, [0, 2.2, 1.1, 0.55][ctx.route.stations[s.code]?.tier ?? 3]);
  }

  // ---------- slow part: solve the sky ----------
  private *solve(sun: number, moon: number, haze: number, oc: number, frac: number): Generator<void> {
    yield* this.atm.setHaze(haze); if (sun > -19) yield* this.atm.sky(Math.sin((Math.max(sun, -10) * Math.PI) / 180), this.rawS); else this.rawS.fill(0); if (moon > -8) yield* this.atm.sky(Math.sin((moon * Math.PI) / 180), this.rawM); else this.rawM.fill(0);
    const O = this.out, blue = smooth(3, -3, sun), n = AZ * EL * 4, m = meanSky(this.rawS), lm = luma(...m), ms = lm > 1e-12 ? SKY(sun) / lm : 0; this.scale = Math.min(ms, 400); const mm = meanSky(this.rawM), lmm = luma(...mm), bright = Math.pow(frac, 1.7) * MOON_SKY * smooth(-1, -9, sun), k = lmm > 1e-12 ? (SKY(moon) / lmm) * bright : 0;
    this.tame(this.rawS, lm, 0.12 + 0.55 * smooth(-7, -16, sun)); this.tame(this.rawM, lmm, 0.1, 1.3); const dusk = (1 - smooth(1, 10, sun)) * smooth(-13, -5, sun), belt = smooth(-0.5, 2.5, -sun) * (1 - smooth(4, 7.5, -sun)), sk = SKY(sun);
    for (let i = 0; i < n; i += 4) { O[i] = this.rawS[i] * ms * (0.93 - 0.06 * blue); O[i + 1] = this.rawS[i + 1] * ms; O[i + 2] = this.rawS[i + 2] * ms * (1.1 + 0.14 * blue); O[n + i] = this.rawM[i] * k * 0.7; O[n + i + 1] = this.rawM[i + 1] * k * 0.9; O[n + i + 2] = this.rawM[i + 2] * k * 1.22; }
    // dust-laden dusk: a broad ember band, rose above it, and the pink belt opposite the sun. Artistic, on top of the solved sky.
    if (dusk > 0.01) for (let j = 0; j < EL; j++) { const el = ((j + 0.5) / EL) ** 2 * 90, band = Math.exp(-el / 7), rose = Math.exp(-(((el - 13) / 10) ** 2)), be = belt * 0.42 * Math.exp(-(((el - 10) / 6) ** 2)); for (let i = 0; i < AZ; i++) { const a = (i / (AZ - 1)) ** 2 * Math.PI, az = Math.exp((-a * a) / 1.3), o = dusk * sk * band * (az * 4.4 + 0.22), r = dusk * sk * rose * Math.exp((-a * a) / 0.8) * 0.75, v = sk * be * ((1 - Math.cos(a)) / 2) ** 2, k = (j * AZ + i) * 4, cut = 1 - 0.55 * dusk * band * (0.3 + 0.7 * az); O[k] += o + r + v; O[k + 1] = O[k + 1] * (1 - (1 - cut) * 0.4) + o * 0.43 + r * 0.5 + v * 0.5; O[k + 2] = O[k + 2] * cut + o * 0.1 + r * 0.42 + v * 0.62; } }
    if (oc > 0) for (const off of [0, n]) { const q = meanSky(O, [0, 0, 0], off), g = luma(...q) * 0.62; for (let j = 0; j < EL; j++) { const e = Math.sin(((j + 0.5) / EL) ** 2 * Math.PI * 0.5), f = g * (0.62 + 0.75 * e); for (let i = 0; i < AZ; i++) { const p = off + (j * AZ + i) * 4; O[p] = lerp(O[p], f * 0.97, oc); O[p + 1] = lerp(O[p + 1], f, oc); O[p + 2] = lerp(O[p + 2], f * 1.05, oc); } } }
    for (let i = 0; i < n * 2; i++) this.half[i] = THREE.DataUtils.toHalfFloat(Math.min(O[i], 60000)); this.lut.needsUpdate = true; this.done = { sun, moon, haze, oc, frac };
    const a = meanSky(O), b = meanSky(O, [0, 0, 0], n); for (let c = 0; c < 3; c++) this.mean[c] = a[c] + b[c];
    // horizon colour as a base plus lobes toward sun and moon: this is what distance fades to, and what the dome shows at eye level
    const at = (off: number, row: number, col: number, o: THREE.Color) => { const p = off + (row * AZ + col) * 4; return o.setRGB(O[p], O[p + 1], O[p + 2]); }, A = this.A, c0 = at(0, 4, 7, new THREE.Color()), c9 = at(0, 4, 22, new THREE.Color()), c18 = at(0, 4, 31, new THREE.Color()), m0 = at(n, 4, 6, new THREE.Color()), m9 = at(n, 4, 22, new THREE.Color()), u0 = at(0, 15, 22, new THREE.Color()), u1 = at(n, 15, 22, new THREE.Color());
    for (const q of ['r', 'g', 'b'] as const) { const lo = Math.min(c9[q], c18[q]); A.base[q] = lo + m9[q] * 0.92; A.wide[q] = Math.min(Math.max(0, (c9[q] - lo) * 4), Math.max(0, c0[q] - lo)); A.tight[q] = Math.max(0, c0[q] - lo - A.wide[q]); A.moon[q] = Math.max(0, m0[q] - m9[q] * 0.92); A.up[q] = u0[q] + u1[q]; }
  }

  /** Transmitted light as a unit-luminance colour, with the reddening eased the way an eye or a camera's white balance does. */
  private warm(T: V3, o: THREE.Color, p: number) { const r = Math.pow(T[0] + 1e-4, p), g = Math.pow(T[1] + 1e-4, p), b = Math.pow(T[2] + 1e-4, p), l = luma(r, g, b); return o.setRGB(r / l, g / l, b / l); }
  /** Keep the glare round a low sun inside what a screen can show, and ease colour a little toward neutral blue. */
  private tame(t: Float32Array, m: number, grey: number, knee = 2.5) { if (m <= 0) return; for (let i = 0; i < t.length; i += 4) { const l = luma(t[i], t[i + 1], t[i + 2]), r = l / m, k = r > knee ? (knee + knee * 1.5 * (1 - Math.exp(-(r - knee) / (knee * 4)))) / r : 1; t[i] = lerp(t[i], l * 0.86, grey) * k; t[i + 1] = lerp(t[i + 1], l, grey) * k; t[i + 2] = lerp(t[i + 2], l * 1.4, grey) * k; } }

  // ---------- every frame ----------
  update(ctx: Ctx) {
    const e = ctx.env, u = this.u, dt = ctx.dt, cam = ctx.camera, jump = this.fresh || Math.abs(e.timeMs - this.lastMs) > 90e3; this.lastMs = e.timeMs;
    const h = (this.h = heavens(e.timeMs, e.lat, e.lon)); dirFrom(h.sunAz, h.sunAlt, e.sunDir); dirFrom(h.moonAz, h.moonAlt, e.moonDir); e.moonPhase = h.moonPhase;
    const b = ctx.track.biomeAt(ctx.visualS), B0 = BIOMES[b.a], B1 = BIOMES[b.b], water = lerp(B0.water, B1.water, b.mix); this.tint.set(B0.tint).lerp(this.tmp.set(B1.tint), b.mix);
    const w = weatherAt(e.timeMs, e.lat, e.lon, e.hourLocal, water, this.w), ease = jump ? 1 : damp(0.15, dt); e.cloud = lerp(e.cloud, w.cloud, ease); e.rain = lerp(e.rain, w.rain, ease); this.wet = jump ? smooth(0, 0.2, w.rain) : clamp(this.wet + (e.rain > 0.05 ? e.rain * dt * 0.03 : -dt * 0.002), 0, 1); e.wet = Math.max(this.wet, w.fog * 0.25); const fog = w.fog, oc = clamp(Math.max(smooth(0.6, 1, e.cloud), smooth(0, 0.35, e.rain)), 0, 1) * 0.94;
    this.haze = lerp(this.haze, lerp(B0.haze, B1.haze, b.mix) + e.rain * 0.3, jump ? 1 : damp(0.05, dt)); e.haze = clamp(this.haze + fog * 0.5, 0, 1.4); const tm = e.timeMs / 60000; e.wind.set(2.6 + 2 * fbm2(tm * 0.11, 3.1, 2) + e.rain * 4, 1.2 + 1.8 * fbm2(tm * 0.09, 8.7, 2)); ctx.uniforms.uWind.value.copy(e.wind);

    // solve the sky again only when light has really moved, a slice per frame
    const d = this.done, need = Math.abs(d.sun - h.sunAlt) > (h.sunAlt > 12 ? 0.35 : 0.1) || (Math.abs(d.moon - h.moonAlt) > 0.5 && h.moonAlt > -9 && h.sunAlt < 0) || Math.abs(d.haze - this.haze) > 0.03 || Math.abs(d.oc - oc) > 0.03;
    if (jump || Math.abs(d.sun - h.sunAlt) > 1.2) { this.job = null; if (need || this.fresh) run(this.solve(h.sunAlt, h.moonAlt, this.haze, oc, h.moonFraction)); } else if (this.job) { if (this.job.next().done) this.job = null; } else if (need) this.job = this.solve(h.sunAlt, h.moonAlt, this.haze, oc, h.moonFraction);

    // tunnel: where the camera is, not where the train is
    const F = ctx.track.frameAt(ctx.visualS); let tun = 0; const groundY = F.y - ctx.origin.y - 1.2; if (this.tunnels.some((t) => ctx.visualS > t.s0 - 1500 && ctx.visualS < t.s1 + 1500)) { const q = ctx.track.nearest(cam.position.x + ctx.origin.x, cam.position.z + ctx.origin.z, ctx.visualS, 1500); if (Math.abs(q.d) < 8 && cam.position.y < groundY + 11) for (const t of this.tunnels) tun = Math.max(tun, Math.min(smooth(-6, 34, q.s - t.s0), smooth(-6, 34, t.s1 - q.s))); } e.inTunnel = jump ? tun : lerp(e.inTunnel, tun, damp(9, dt)); const open = 1 - e.inTunnel;

    // key light
    const clear = 1 - 0.93 * oc, T = this.t3, sunUp = smooth(-0.75, 1.2, h.sunAlt); this.atm.trans(80, Math.max(0.012, e.sunDir.y), T); let L = luma(...T); this.warm(T, e.sunColor, 0.62); e.sunIntensity = 5.6 * Math.pow(clamp(L / 0.66, 0, 1.1), 0.52) * sunUp * clear * (1 - fog * 0.55);
    this.atm.trans(80, Math.max(0.02, e.moonDir.y), T); L = luma(...T); const mUp = smooth(-0.5, 4, h.moonAlt), dark = smooth(-5.4, -9, h.sunAlt), mb = Math.pow(h.moonFraction, 1.7); e.moonIntensity = MOON_LIGHT * Math.pow(clamp(L / 0.66, 0, 1.1), 0.6) * mUp * dark * mb * (1 - 0.8 * oc);
    const mc = this.warm(T, this.tmp, 0.7); // afterglow: the bright western (or eastern) sky keeps modelling land and train for twenty minutes without a sun
    const after = 0.34 * smooth(-5.6, -1.2, h.sunAlt) * (1 - smooth(-0.5, 2.5, h.sunAlt)) * clear * (1 - fog * 0.5), useSun = e.sunIntensity > 0.0008 || after > 0.002; if (useSun) { this.keyDir.copy(e.sunDir); if (this.keyDir.y < 0.13) { this.keyDir.y = lerp(0.13, this.keyDir.y, smooth(-1.5, 3, h.sunAlt)); this.keyDir.normalize(); } const k = e.sunIntensity / (e.sunIntensity + after + 1e-6); this.keyCol.setRGB(1.35, 0.86, 0.62).lerp(e.sunColor, k); } else { this.keyDir.copy(e.moonDir); this.keyCol.setRGB(0.74 * mc.r + 0.02, 0.84 * mc.g, 1.04 * Math.sqrt(mc.b)); }
    this.key.update(this.keyDir, this.keyCol, (useSun ? e.sunIntensity + after : e.moonIntensity) * open, groundY); ctx.uniforms.uSunDir.value.copy(this.keyDir);

    // dome
    this.glow(ctx, F.x, F.z, jump);
    u.uSunDir.value.copy(e.sunDir); u.uMoonDir.value.copy(e.moonDir); const D = this.dome.own; this.atm.trans(80, e.sunDir.y, T); L = luma(...T); this.warm(T, D.uSunDisc.value, 0.75).multiplyScalar(Math.max(5, 80 * L) * smooth(-0.9, -0.3, h.sunAlt) * (1 - 0.985 * oc) * (1 - fog * 0.8));
    this.atm.trans(80, e.moonDir.y, T); L = luma(...T); const moonI = lerp(0.34, 1.5, smooth(0, -7, h.sunAlt)) * (1 - 0.95 * oc) * (1 - fog * 0.6); this.warm(T, D.uMoonDisc.value, 0.55).multiplyScalar(moonI * smooth(-0.9, 0, h.moonAlt) * lerp(0.35, 1, smooth(0, 12, h.moonAlt))); D.uMoonSun.value.copy(e.sunDir);
    equatorialToWorld(e.timeMs, e.lat, e.lon, u.uEq.value); const up = D.uMoonUp.value.set(0, 0, 1).applyMatrix3(u.uEq.value); up.addScaledVector(e.moonDir, -up.dot(e.moonDir)).normalize();
    const night = (e.night = smooth(1.5, -9, h.sunAlt)), deep = smooth(-6, -15, h.sunAlt), glare = 1 - 0.55 * mb * mUp; u.uMilky.value = 0.011 * deep * glare * (1 - oc); u.uAir.value.setRGB(0.0021, 0.0029, 0.0044).multiplyScalar(deep * (1 - 0.6 * oc)); { const c = 0.0045 * deep * Math.min(3, this.town); u.uAir.value.r += c; u.uAir.value.g += c * 0.76; u.uAir.value.b += c * 0.62; /* a city's lamps light its own haze, and the haze lights the streets */ } const S = this.stars.material.uniforms; S.uStar.value = smooth(-3.5, -13, h.sunAlt) * (0.45 + 0.55 * glare) * (1 - oc) * (1 - 0.7 * smooth(0.3, 2, this.town)) /* a city drowns all but the brightest */; S.uPx.value = ctx.renderer.getPixelRatio() * clamp(innerHeight / 800, 0.8, 1.6); this.stars.visible = S.uStar.value > 0.01;
    // cloud light comes from cloud height, so high wisps stay pink after the ground has lost the sun
    this.atm.trans(8000, e.sunDir.y, T); const lift = Math.sqrt(clamp(this.scale / 8, 1, 14)) * (1 - 0.8 * oc); let g = 2.1 * lift * smooth(-7, -1, h.sunAlt); if (h.sunAlt < 1) g *= lerp(0.8, 1, smooth(-6, 1, h.sunAlt)); u.uCloudHigh.value.setRGB(T[0] * g, T[1] * g, T[2] * g);
    this.atm.trans(1800, e.sunDir.y, T); g = 2.0 * lift * smooth(-2.6, 0.8, h.sunAlt); if (useSun) u.uCloudKey.value.setRGB(T[0] * g, T[1] * g, T[2] * g); this.atm.trans(8000, e.moonDir.y, T); g = 0.05 * mb * dark * (1 - 0.8 * oc); u.uCloudMoon.value.setRGB(T[0] * g * 0.8, T[1] * g * 0.92, T[2] * g * 1.1); u.uMoonKey.value = useSun ? 0 : 1; if (!useSun) u.uCloudKey.value.copy(u.uCloudMoon.value); const M = this.mean; u.uCloudAmb.value.setRGB(M[0] * 1.2 + 0.0012 * night, M[1] * 1.2 + 0.0016 * night, M[2] * 1.2 + 0.0024 * night);
    this.cloudWork(ctx, jump, w.cirrus);
    const kd = (Math.max(0, this.keyDir.y) * (useSun ? e.sunIntensity + after : e.moonIntensity)) / Math.PI; for (const q of ['r', 'g', 'b'] as const) u.uGround.value[q] = this.tint[q] * (kd * this.keyCol[q] + M[q === 'r' ? 0 : q === 'g' ? 1 : 2] * 0.9 + 0.001 * night);

    // haze
    const A = this.A, vis = lerp(1.0e-4, 3.5e-4, clamp(this.haze, 0, 1)), edge = 2.0 / 12000, rho = Math.max(vis, edge) * (1 + e.rain * 1.5) + fog * fog * 0.9e-3; const f3 = (i: number, c: THREE.Color, k: number, w1: number) => { ATMO[i * 4] = c.r * k; ATMO[i * 4 + 1] = c.g * k; ATMO[i * 4 + 2] = c.b * k; ATMO[i * 4 + 3] = w1; };
    const sunny = smooth(4, 22, h.sunAlt) * (1 - oc); f3(0, A.base, 1, rho * open * open); ATMO[0] *= 1 + 0.6 * sunny; ATMO[1] *= 1 + 0.52 * sunny; ATMO[2] *= 1 + 0.38 * sunny; /* dust in full sun is paler than clean air */ ATMO[0] += u.uAir.value.r * 1.25; ATMO[1] += u.uAir.value.g * 1.25; ATMO[2] += u.uAir.value.b * 1.25; f3(1, A.wide, 1, 1 / lerp(420, 160, fog)); f3(2, A.tight, 1, groundY); f3(3, A.moon, 1, 0); f3(6, A.up, 1, fog * fog * 0.013 * open * open); ATMO[24] += u.uAir.value.r; ATMO[25] += u.uAir.value.g; ATMO[26] += u.uAir.value.b;
    { const L = 3600, wrap = (v: number) => (((v % L) + L) % L) / L, ts = e.timeMs / 1000; ATMO[28] = wrap(ctx.origin.x - ts * 5.5); ATMO[29] = wrap(ctx.origin.z - ts * 2.4); ATMO[30] = ctx.quality.tier === 'low' ? 0 : 0.62 * smooth(0.05, 0.3, e.cloud) * (1 - smooth(0.55, 0.9, e.cloud)) * smooth(2, 9, h.sunAlt) * open; ATMO[31] = lerp(0.55, -0.1, e.cloud); }
    let q = Math.hypot(e.sunDir.x, e.sunDir.z) || 1; ATMO[16] = e.sunDir.x / q; ATMO[17] = e.sunDir.z / q; q = Math.hypot(e.moonDir.x, e.moonDir.z) || 1; ATMO[18] = e.moonDir.x / q; ATMO[19] = e.moonDir.z / q; ATMO[20] = lerp(0.7, 1, fog); ATMO[21] = 1; ATMO[22] = lerp(1.42, 1, fog); ATMO[23] = groundY;
    e.horizon.setRGB(A.base.r + A.wide.r * 0.3, A.base.g + A.wide.g * 0.3, A.base.b + A.wide.b * 0.3); e.fogColor.copy(e.horizon).multiplyScalar(open * 0.98 + 0.02); e.fogDensity = rho * open; const Z = ((EL - 1) * AZ + 16) * 4, n = AZ * EL * 4; e.zenith.setRGB(this.out[Z] + this.out[n + Z], this.out[Z + 1] + this.out[n + Z + 1], this.out[Z + 2] + this.out[n + Z + 2]); e.ambient.setRGB(M[0], M[1], M[2]); const fg = ctx.scene.fog as THREE.FogExp2 | null; if (fg?.isFogExp2) { fg.color.copy(e.fogColor); fg.density = e.fogDensity; } else ctx.scene.fog = new THREE.FogExp2(e.fogColor.getHex(), e.fogDensity);

    // lamps, town glow
    e.lamps = Math.max(1 - smooth(-3.2, 1.4, h.sunAlt), e.rain > 0.5 ? smooth(0.5, 0.9, e.rain) * 0.8 : 0, fog > 0.6 ? 0.5 : 0); ctx.uniforms.uNight.value = night; ctx.uniforms.uLamp.value = e.lamps * 0.9; ctx.uniforms.uWet.value = e.wet; const la = Math.max(1e-4, luma(M[0], M[1], M[2])); ctx.uniforms.uSkyTint.value.setRGB(M[0] / la, M[1] / la, M[2] / la);
    u.uGlowCol.value.setRGB(1, 0.66, 0.4).multiplyScalar(0.016 * smooth(-3, -11, h.sunAlt) * (1 + oc * 1.4 + fog));

    // exposure: eyes adapt, faster to light than to dark
    let X = EXPO(h.sunAlt) * (1 + 0.35 * oc * (1 - night)) * (1 + 0.18 * night * (1 - mb * mUp)); /* what decides indoors is whether the coach's own lamps burn, not the street lamps outside: with only the blue lamp on, eyes (and phone cameras) open right up */ if (ctx.cameraInside) { const cl = ctx.scene.userData.coachLit as number | undefined, lit = smooth(0.02, 0.7, e.lamps) * (ctx.cameraMode === 'cab' ? 0 : ctx.cameraMode === 'door' ? 0.5 : cl ?? 1); X = lerp(X * (ctx.cameraMode === 'door' ? 1.02 : ctx.cameraMode === 'cab' ? 1.12 : 1.2), lerp(1.55, 1.25, night), lit); } else X *= 1 - 0.42 * this.lampRows(ctx, F.s) * smooth(26, 5, cam.position.y - groundY); if (ctx.cameraInside) this.lampRows(ctx, F.s); X = lerp(X, ctx.cameraInside ? 1.45 : 1.8, e.inTunnel * 0.85); if (jump) e.exposure = X; else { const r = Math.log(X / e.exposure); e.exposure *= Math.exp(r * damp(r < 0 ? 1.7 : 0.8, dt)); }

    this.light(ctx, jump, e.sunIntensity * 0.12 + luma(M[0], M[1], M[2]), oc); ctx.scene.environmentIntensity = (0.045 + 0.955 * open) * clamp(luma(M[0], M[1], M[2]) / Math.max(1e-6, this.lit.luma), 0.7, 1.4); e.envMap = this.env.texture; this.fresh = false;
  }
  private glowOf: TrainGlow = { tail: 0, head: 0, r: 0, g: 0, b: 0 }; private len = 0; private camS = NaN;
  /** Fill the table of lamps beside the line. Returns how much platform light there is round the camera, 0..1. */
  private lampRows(ctx: Ctx, vs: number): number {
    const e = ctx.env, G = this.glowOf, C = ctx.route.consist.coaches, p = ctx.camera.position; if (!this.len) this.len = C.reduce((a, c) => a + dimsOf(c).length, 0); this.camS = ctx.cameraInside ? vs - this.len * 0.4 : ctx.track.nearest(p.x + ctx.origin.x, p.z + ctx.origin.z, Number.isFinite(this.camS) && Math.abs(this.camS - vs) < 1600 ? this.camS : vs, 700).s; if (ctx.cameraInside) this.camS = ctx.track.nearest(p.x + ctx.origin.x, p.z + ctx.origin.z, this.camS, this.len).s;
    G.head = vs - 21; G.tail = vs - this.len; const x = vs - this.camS; let i = 0, off = 0; for (; i < C.length - 1 && off + dimsOf(C[i]).length < x; i++) off += dimsOf(C[i]).length; const c = C[Math.max(1, i)] ?? C[0], lamps = (ctx.scene.userData.train as { lamps?: Float32Array } | undefined)?.lamps, berths = /sleeper|ac/.test(c.kind), asleep = berths ? clamp(smooth(21.6, 22.6, e.hourLocal) + 1 - smooth(4.6, 5.6, e.hourLocal), 0, 1) : 0, k = (lamps?.[Math.max(1, i)] ?? 0) * (1 - 0.93 * asleep) * (/ac|chair/.test(c.kind) ? 0.5 : c.kind === 'eog' || c.kind === 'loco' ? 0 : 1) * 1.5, warm = !/ac|chair|emu/.test(c.kind); G.r = k * (warm ? 1.0 : 0.96); G.g = k * (warm ? 0.8 : 0.9); G.b = k * (warm ? 0.52 : 0.78);
    writeLamps(ATMO, (s, o) => ctx.track.frameAt(s, o), this.camS, ctx.origin, G, ctx.uniforms.uLamp.value * (0.3 + 0.7 * e.night), ctx.quality.tier === 'low' ? 2 : ROWS); return LAMPS.on * e.night * smooth(LAMPS.s0 - 40, LAMPS.s0 + 20, this.camS) * smooth(LAMPS.s1 + 40, LAMPS.s1 - 20, this.camS);
  }
  /** Clouds: march a new panorama when wind, light or weather has moved on, one tile a frame. */
  private cloudWork(ctx: Ctx, jump: boolean, cirrus: number) {
    const e = ctx.env, c = this.cl, t = e.timeMs / 1000, x = t * 5.5, z = t * 2.4, m = this.clouds, moved = Math.hypot(x - c.x, z - c.z), light = this.keyDir;
    const stale = moved > 160 || Math.abs(c.c - e.cloud) > 0.02 || Math.abs(c.ci - cirrus) > 0.03 || c.d.angleTo(light) > 0.04, start = () => { m.begin(e.cloud, cirrus, x, z, light); c.t = ctx.time; c.c = e.cloud; c.ci = cirrus; c.d.copy(light); c.x = x; c.z = z; };
    if (jump) { if (stale || !m.ready) { while (m.busy) { m.advance(999, 1); m.settle(); } start(); m.advance(999, 1); m.settle(); } } else if (!m.busy && stale && ctx.time - c.t > 8) start(); else m.advance(1, ctx.dt); m.drift(x, z);
  }
  /** Rebuild the reflection and ambient map when light changed enough; six or fewer tiny draws a frame. */
  private light(ctx: Ctx, jump: boolean, _k: number, oc: number) {
    const m = luma(...this.mean), l = this.lit, y = ctx.camera.position.y, now = ctx.time; if (this.env.busy && !jump) { if (this.env.advance(1, y)) ctx.scene.environment = this.env.texture; return; }
    const changed = Math.abs(l.sun - this.done.sun) > (this.done.sun > 12 ? 0.7 : 0.25) || (this.done.sun < 0 && Math.abs(l.moon - this.done.moon) > 1.4) || Math.abs(m / Math.max(1e-6, l.luma) - 1) > 0.08 || Math.abs(l.oc - oc) > 0.05 || now - l.t > 45;
    if (!jump && (!changed || now - l.t < 3)) return; this.lit = { sun: this.done.sun, moon: this.done.moon, luma: m, t: now, oc, tint: '' }; this.env.begin(); if (jump || !this.env.ready) { this.env.advance(999, y); ctx.scene.environment = this.env.texture; }
  }
  private glow(ctx: Ctx, x: number, z: number, jump: boolean) {
    if (jump || ctx.time - this.pick > 2) { this.pick = ctx.time; const s = this.towns.map((t, i) => ({ i, p: t.w / (1 + (Math.hypot(t.x - x, t.z - z) / 6000) ** 2) })).sort((a, b) => b.p - a.p).slice(0, 3).map((o) => o.i); for (const k of this.slots) if (k.i >= 0 && !s.includes(k.i) && (k.a < 0.03 || jump)) k.i = -1; for (const i of s) if (!this.slots.some((k) => k.i === i)) { const f = this.slots.find((k) => k.i < 0); if (f) { f.i = i; f.a = jump ? 1 : 0; } } this.keep = s; }
    this.town = 0; this.slots.forEach((k, j) => { const g = this.u.uGlow.value[j]; if (k.i < 0) { g.z = 0; return; } k.a = clamp(k.a + (this.keep.includes(k.i) ? 1 : -1) * ctx.dt * 0.5, 0, 1); const t = this.towns[k.i], dx = t.x - x, dz = t.z - z, d = Math.hypot(dx, dz) || 1, th = clamp((1400 * (1 + t.w)) / d, 0.13, 1.6); g.set(dx / d, dz / d, (k.a * t.w) / (0.75 + (d / 9000) ** 1.7), clamp(1.4 / (th * th), 0.5, 90)); if (d < 14000) this.town += g.z; });
  }
  private keep: number[] = []; private town = 0;
  dispose() { this.env.dispose(); this.clouds.dispose(); this.key.dispose(); this.dome.mesh.geometry.dispose(); this.dome.mesh.material.dispose(); this.stars.geometry.dispose(); this.stars.material.dispose(); this.lut.dispose(); }
}
export function createSkySystem(): System { return new Sky(); }
void GAL_N;
