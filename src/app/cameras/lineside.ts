import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { clamp, damp, hash2, lerp, smooth } from '../../core/rng';
import { builtAt, clampS, featureAt, ground, stationAt, stationSpots, trainLength, type Pt, type StationSpot } from './railway';
import { Look, RAD, Spring, lookAlong, smoother, wander } from './motion';
import type { Pose, Rig, RigFrame } from './types';

const A: Pt = { x: 0, y: 0, z: 0 }, B: Pt = { x: 0, y: 0, z: 0 }, C: Pt = { x: 0, y: 0, z: 0 }, D = new THREE.Vector3();
interface Spot { s: number; d: number; x: number; y: number; z: number; score: number; still: boolean; /** still shots: where along the train to look, metres from nose */ look: number; fov: number; over: boolean }

/** How far short of a mast to stand so that no mast crosses the picture: the last one is then 30 m or more up the line and looks thin, the next stays outside the view while we watch the coaches run away. */
export const shortOfMast = (d: number) => clamp((d < 0 ? -d - 3.1 : d - 8.4) * 4.7, 7, 24);
/** A photographer by the line: finds a place ahead, lets the train thunder past, moves on. */
export class TracksideRig implements Rig {
  readonly mode = 'trackside'; readonly inside = false; readonly fixed = true; private spot: Spot | null = null; private lastSide = 1; private n = 0; private t = 0; private passed = 0; private want = false; private look = new Look(16, 70); private zoom = 1; private tz = 1; private yaw = new Spring(0, 7); private pitch = new Spring(0, 5); private fov = new Spring(50, 3); private fresh = true; private slow = 0;
  enter(f: RigFrame) { this.pick(f); }
  snap() { this.want = true; }
  wantsCut() { return this.want; } cut(f: RigFrame) { this.pick(f); }
  private place(ctx: Ctx, s: number, d: number, up: number, o: Pt) { ctx.track.at(s, d, 0, o); const rail = o.y, g = ground(ctx, o.x, o.z, s); o.y = Math.max(g + up, rail + 0.1); return g - rail; }
  private score(ctx: Ctx, s: number, side: -1 | 1, d: number, up: number): number {
    if (s < 20 || s > ctx.track.length - 20 || featureAt(ctx, 'tunnel', s, 70) > 0) return -99; const st = stationAt(ctx, s).w; if (st > 0.02) return -20; const f = ctx.track.frameAt(s), curv = f.curvature, rx = f.rx, rz = f.rz; let v = hash2(Math.round(s / 20), side + 7) * 0.5;
    const rel = this.place(ctx, s, d, up, A); if (builtAt(A.x, A.z, 2.5) > 0) return -40; const bridge = featureAt(ctx, 'bridge', s, 60); if (bridge > 0) v += 1.6 + (bridge < 1 ? 0.6 : 0); else { if (rel < -4) v += (rel + 4) * 0.25; if (rel > 1.5) v -= (rel - 1.5) * 0.35; }
    v += clamp(curv * side * 700, -0.5, 1.4); // inside of a curve shows every coach
    for (const q of ctx.route.features) if ((q.type === 'lake' || q.type === 'river' || q.type === 'hill') && s > q.s0 - 100 && s < q.s1 + 100) v += q.side === 0 ? 0.4 : q.side === -side ? 1.3 : 0.1; // water or hills behind the train
    const e = ctx.env, l = e.night < 0.7 ? e.sunDir : e.moonDir, lit = (l.x * rx + l.z * rz) * side; v += e.night < 0.7 && e.sunDir.y < 0.2 ? Math.abs(lit) * 0.9 + (lit < 0 ? 0.35 : 0) : lit * 0.5; if (side > 0) v -= 0.55; if (side === this.lastSide) v -= 0.35;
    for (const b of [70, 150]) { if (s - b < 0) continue; ctx.track.at(s - b, 0, 3, B); for (const k of [0.25, 0.5, 0.75]) { const x = lerp(A.x, B.x, k), z = lerp(A.z, B.z, k); const h = builtAt(x, z, 0.5); if (ground(ctx, x, z, s - b * k) + h > lerp(A.y, B.y, k) - 0.2) v -= h ? 3 : 0.7; } } return v;
  }
  private pick(f: RigFrame) {
    const { ctx } = f, v = ctx.speed, head = ctx.visualS, L = trainLength(ctx); this.n++; this.want = false; this.t = this.passed = this.slow = 0; this.fresh = true; this.zoom = this.tz = 1; this.look.set(0, 0, 50); let best: Spot | null = null; const r = (k: number) => hash2(this.n * 31 + k, Math.round(head / 50));
    if (v > 2.5) for (let i = 0; i < 16; i++) { const s0 = head + v * lerp(3, 7.5, i / 15) + 25, m = Math.round(s0 / 54) * 54; for (const side of [-1, 1] as const) { const over = featureAt(ctx, 'bridge', m - 8, 0) > 0.99, d = side < 0 ? -(over ? lerp(11, 20, r(i)) : lerp(4.9, 7.6, r(i) ** 1.5)) : over ? lerp(16, 24, r(i)) : lerp(10.2, 12.5, r(i + 40)), up = lerp(0.75, 1.75, r(i + 9)), s = m - shortOfMast(d) - r(i + 70) * 3, q = this.score(ctx, s, side, d, up); if (!best || q > best.score) { this.place(ctx, s, d, up, C); if (over) ctx.track.at(s, d, lerp(-1.2, 3, r(i + 3)), C); best = { s, d, ...C, score: q, still: false, look: 0, fov: 50, over }; } } }
    if (!best || best.score < -10) best = v > 4 ? this.between(f) : this.standing(f, L); this.lastSide = Math.sign(best.d); this.spot = best;
  }
  /** Fast, but walls or platforms on both sides: crouch between the two lines and let it come past at arm's length. */
  private between(f: RigFrame): Spot { const { ctx } = f, s = clampS(ctx, ctx.visualS + ctx.speed * 3.6 + 20), st = stationAt(ctx, s), right = !(st.w > 0.1 && st.at && st.at.side > 0), d = right ? 2.7 : -4.3; ctx.track.at(s, d, st.w > 0.1 && !right ? 2.3 : 1.35, C); return { s, d, ...C, score: 0, still: false, look: 0, fov: 50, over: true }; }
  /** Train at rest, crawling, or nowhere good ahead: walk along it and look closely. */
  private standing(f: RigFrame, L: number): Spot {
    const { ctx } = f, head = ctx.visualS, st = stationAt(ctx, head - 12), side = st.w > 0.3 ? -(st.at?.side ?? -1) : featureAt(ctx, 'tunnel', head, 30) > 0 ? 1 : -1, free = side < 0, tight = st.w > 0.3 || featureAt(ctx, 'tunnel', head, 30) > 0 || featureAt(ctx, 'bridge', head, 40) > 0;
    const shots = [{ a: 12, d: 4.6, up: 1.0, look: 5, fov: 46 }, { a: -42, d: 5.2, up: 1.5, look: 12, fov: 48 }, { a: -Math.min(150, L * 0.4), d: 4.4, up: 1.25, look: Math.min(110, L * 0.3), fov: 40 }, { a: 34, d: 3.4, up: 2.2, look: 4, fov: 26 }], q = shots[this.n % shots.length], s = clampS(ctx, head + q.a), d = free ? -q.d - 0.6 : tight ? 2.68 : 9.6; this.place(ctx, s, d, q.up, C); if (tight) ctx.track.at(s, free ? -4.2 : 2.68, 1.6, C); return { s, d, ...C, score: 0, still: true, look: q.look, fov: q.fov, over: false };
  }
  update(f: RigFrame, o: Pose) {
    const { ctx, dt, input: n } = f, p = this.spot!, v = ctx.speed, head = ctx.visualS, L = trainLength(ctx), q = f.opt.reducedMotion ? 0 : 1; this.t += dt; const h = ctx.track.frameAt(p.s), side = Math.sign(p.d) || -1, tan = Math.atan2(h.tz, h.tx); let ds = head - p.s, x = p.x, y = p.y, z = p.z, yaw: number, pitch: number, fov: number;
    if (p.still) { ctx.track.at(clampS(ctx, head - p.look), 0, 2.1, B); const push = Math.min(this.t, 16) * 0.05 * q; D.set(B.x - x, B.y - y, B.z - z); const l = D.length(); x += (D.x / l) * push * 1.4; z += (D.z / l) * push * 1.4; yaw = Math.atan2(D.z, D.x); pitch = Math.asin(D.y / l); fov = p.fov + 12 * f.tall; if (this.t > 14 || (v > 3 && this.t > 1)) this.want = true; }
    else {
      // psi: bearing of the nose from here, -90 far up the line .. +90 far down it. Follow it in, hold a raking angle while the coaches hammer past, then swing to watch it go.
      const dist = Math.hypot(ds - 4, p.d), psi = Math.atan2(ds - 4, Math.abs(p.d)), hold = -lerp(40, 52, f.tall) * RAD, held = Math.max(0, this.passed - 1.5), swing = smoother(held / 4.2); if (ds > -2) this.passed += dt; const away = Math.max(lerp(52, 60, f.tall) * RAD, Math.atan2(ds - L - 4, Math.abs(p.d))) /* down the line, then after the tail lamp */, a = lerp(Math.min(psi, hold), away, swing);
      yaw = tan - side * (Math.PI / 2 - 0) - side * -a * 1; /* a = 0 looks square at the line, positive looks down it */ const far = ds < 0 ? dist : Math.max(dist * (1 - Math.min(1, this.passed)), Math.abs(p.d) / Math.max(0.2, Math.cos(a))), aimH = h.y + lerp(1.7, 2.6, smooth(20, 90, dist)) - y; pitch = Math.atan2(aimH, Math.max(far, 5)); fov = clamp((2 * Math.atan(lerp(4.6, 7, f.tall) / Math.max(dist, 6))) / RAD, lerp(15, 17, f.tall), lerp(56, 68, f.tall)); if (ds > -8) fov = lerp(56, 68, f.tall) - 14 * swing - 16 * smooth(5, 60, ds - L);
      const tail = ds - L; if (this.passed > 12.5 || tail > v * 1.3 + 8) this.want = true; if (v < 1.2) { this.slow += dt; if (this.slow > 2.5) this.want = true; } else this.slow = 0; if (ds < -900 || ds > L + 700) this.want = true; if (n.dragging || n.idle < 2.5) this.want = this.want && ds > L + 60;
    }
    this.tz = clamp(this.tz / n.zoom, 0.4, 1.7); this.zoom += (this.tz - this.zoom) * damp(8, dt); this.look.update(dt, { ...pick(n), zoom: 1 } as never, { yaw0: -3, yaw1: 3, pitch0: -0.9, pitch1: 0.9 }); if (n.idle > 4) { const b = damp(1.2, dt); this.look.yaw -= this.look.yaw * b; this.look.pitch -= this.look.pitch * b; }
    if (this.fresh) { this.yaw.set(yaw); this.pitch.set(pitch); this.fov.set(fov); this.fresh = false; } else { yaw = this.yaw.x + Math.atan2(Math.sin(yaw - this.yaw.x), Math.cos(yaw - this.yaw.x)); this.yaw.to(yaw, dt); this.pitch.to(pitch, dt); this.fov.to(fov, dt); }
    // Ground tremor from the nearest wheel, strongest under the loco.
    const gap = ds < 0 ? Math.hypot(ds, p.d) : ds > L ? Math.hypot(ds - L, p.d) : Math.abs(p.d), rum = q * clamp(v / 28, 0, 1.2) ** 1.5 * Math.exp(-Math.max(0, gap - 4) / 11) * (ds > 0 && ds < 24 ? 1.5 : 1), T = ctx.time, tele = this.fov.x / 50, Y = this.yaw.x + this.look.y + (wander(T * 0.6, 1) * 0.004 * q + wander(T * 23, 2) * 0.0035 * rum) * tele, P = clamp(this.pitch.x + this.look.p + (wander(T * 0.7, 3) * 0.003 * q + wander(T * 29, 4) * 0.0045 * rum) * tele, -1.4, 1.4);
    o.pos.set(x + wander(T * 19, 5) * 0.006 * rum, y + wander(T * 26, 6) * 0.009 * rum, z); D.set(Math.cos(Y) * Math.cos(P), Math.sin(P), Math.sin(Y) * Math.cos(P)); lookAlong(D, o.quat, wander(T * 17, 7) * 0.004 * rum); o.fov = clamp(this.fov.x * this.zoom, 12, 78); o.near = 0.2; o.far = 40000; o.exit.set(0, 1, 0);
  }
}
const pick = (n: RigFrame['input']) => ({ dx: n.dx, dy: n.dy, dragging: n.dragging, height: n.height, keyX: n.keyX, keyY: n.keyY });

/** Waiting on the platform with everyone else. With no station near it hands over to the photographer until one is. */
export class PlatformRig implements Rig {
  readonly mode = 'platform'; readonly inside = false; readonly fixed = true; private st: StationSpot | null = null; private alt = new TracksideRig(); private s = 0; private look = new Look(20, 72); private yaw = new Spring(0, 0.9); private fresh = true; private want = false; private walk = 0; private vw = 0; private told = ''; private turn = new Spring(0, 0.85); private fov = new Spring(50, 0.9); private t = 0;
  constructor(private coachAt: () => number) {}
  /** The station whose platform makes sense now, or null. */
  static near(ctx: Ctx): StationSpot | null { let best: StationSpot | null = null, bw = Infinity; const L = trainLength(ctx), h = ctx.visualS; for (const q of stationSpots(ctx)) { const d = q.s - h; if (d < -(L + 260) || d > (q.stop >= 0 ? 1450 : 900)) continue; const w = d >= -30 ? d - (q.stop >= 0 ? 900 : 0) : -d * 2 + 400; if (w < bw) { bw = w; best = q; } } return best; }
  enter(f: RigFrame, from: Pose | null) {
    this.want = false; this.st = PlatformRig.near(f.ctx); this.fresh = true; this.walk = this.vw = this.t = 0; this.look.set(0, 0, 50); void this.coachAt;
    if (!this.st) { this.alt.enter(f); if (from) { const n = stationSpots(f.ctx).find((q) => q.s > f.ctx.visualS); if (n && this.told !== n.code) { this.told = n.code; f.ctx.bus.emit('toast', { text: `Next platform: ${n.name}, in ${Math.max(1, Math.round((n.s - f.ctx.visualS) / 1000))} km. Watching from the lineside until then.` }); } } return; }
    this.s = clampS(f.ctx, this.st.photo.s);
  }
  snap() { this.want = true; } wantsCut() { return this.want || (!this.st && this.alt.wantsCut()); }
  cut(f: RigFrame) { if (this.want || PlatformRig.near(f.ctx)) this.enter(f, null); else this.alt.cut(f); }
  update(f: RigFrame, o: Pose) {
    const { ctx, dt, input: n } = f, q = this.st; if (!q) { const nx = PlatformRig.near(ctx); if (nx && nx.s - ctx.visualS > 0) this.want = true; this.alt.update(f, o); return; } const L = trainLength(ctx), still = f.opt.reducedMotion ? 0 : 1, t = ctx.time; this.t += dt;
    // Strolling along the platform with two fingers or W and S; otherwise a very slow drift, as if shifting weight.
    this.vw += (clamp(n.walk - n.panY / Math.max(dt, 1e-3) / 380, -1.6, 1.6) * 1.5 * (Math.cos(this.look.y + this.yaw.x) < 0 ? -1 : 1) - this.vw) * damp(5, dt); this.walk = clamp(this.walk + this.vw * dt, q.s0 + 4 - this.s, q.s1 - 4 - this.s); const drift = still * Math.sin(this.t * 0.045) * 0.9, s = clampS(ctx, this.s + this.walk + drift), h = ctx.track.frameAt(s), tan = Math.atan2(h.tz, h.tx), side = q.side, eye = lerp(1.5, 1.42, f.tall), d = side * (1.68 + q.photo.q + still * 0.12 * Math.sin(this.t * 0.031)), ds = ctx.visualS - s, v = ctx.speed;
    ctx.track.at(s, d, 0.76 + eye + Math.sin(t * 1.5) * 0.003 * still + Math.abs(Math.sin(this.walk * 4.2)) * 0.02 * still, A);
    // Look along the platform, vanishing point a little to the platform side of the middle, so the train runs in through one half of the picture and the crowd stands in the other.
    // Local yaw: 0 = the way the train runs, pi = up the line where it comes from. Seen from the platform the train is on the -side.
    const wide = lerp(46, 55, f.tall), gone = smooth(L + 6, L + 200, ds), far = Math.max(smooth(70, 460, -ds), 0.62 * gone), fovT = lerp(wide, lerp(24, 29, f.tall), far), hf = Math.atan(Math.tan((this.fov.x * RAD) / 2) * ctx.camera.aspect), off = hf * lerp(0.42, 0.3, f.tall), moved = ds > L * 0.55 && v > 1 && !(q.stop >= 0 && ctx.train.status === 'halted');
    // Hold the frame while it arrives and while it stands; once most of it has left, turn round with the last coaches and watch the tail lamp.
    const w = this.turn.to(moved && ds > L - Math.max(30, v * 2.4) ? 1 : 0, dt), e = smoother(clamp(w, 0, 1)), a = -side * lerp(Math.PI - off, off * 0.9, e); if (ds > L + 420 || ds < -2700) this.want = true;
    if (this.fresh) { const away = ds > L - 30 && v > 1; this.turn.set(away ? 1 : 0); this.yaw.set(-side * (away ? off * 0.9 : Math.PI - off)); this.fov.set(fovT); this.fresh = false; } else { this.yaw.w = 2.4; this.yaw.to(a, dt); this.fov.to(fovT, dt); }
    const lim = 3.4; this.look.update(dt, n, { yaw0: -lim, yaw1: lim, pitch0: -0.9, pitch1: 0.9 }); if (n.idle > 14 && v > 1) { const b = damp(0.5, dt); this.look.yaw -= this.look.yaw * b; this.look.pitch -= this.look.pitch * b; }
    const quake = still * clamp(v / 26, 0, 1.2) ** 1.6 * (ds > -10 && ds < L ? 1 : 0), tele = this.fov.x / 50, Y = tan + this.yaw.x + this.look.y + (wander(t * 0.4, 1) * 0.0045 * still + wander(t * 21, 2) * 0.0012 * quake) * tele, P = this.look.p - lerp(0.0, 0.055, f.tall) * tele + (wander(t * 0.45, 3) * 0.003 * still + wander(t * 25, 4) * 0.0014 * quake) * tele;
    o.pos.set(A.x, A.y, A.z); D.set(Math.cos(Y) * Math.cos(P), Math.sin(P), Math.sin(Y) * Math.cos(P)); lookAlong(D, o.quat, wander(t * 0.3, 5) * 0.0025 * still); o.fov = clamp(this.fov.x * (50 / this.look.f), 14, 76); o.near = 0.08; o.far = 30000; o.exit.set(0, 1, 0);
  }
}
