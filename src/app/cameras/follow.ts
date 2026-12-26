import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { clamp, damp, lerp, smooth } from '../../core/rng';
import { backTo, clearHeight, clampS, featureAt, freeSide, ground, oppositeD, portalFor, solid, stationAt, trainLength, trussAt, vehicleFrame, type Pt } from './railway';
import { Look, RAD, Spring, lookAlong, smoother, wander, wrap } from './motion';
import type { Pose, Rig, RigFrame } from './types';

const T = new THREE.Vector3(), D = new THREE.Vector3(), A: Pt = { x: 0, y: 0, z: 0 }, B: Pt = { x: 0, y: 0, z: 0 }, C2: Pt = { x: 0, y: 0, z: 0 }, M = new THREE.Matrix4();
/** Seconds ahead at which the ground under a travelling camera is felt, so it climbs before a cliff instead of at it. */
const SOON = [0.4, 0.9, 1.5, 2.2, 3.0];
/** Height that rises quickly when the land comes up and settles slowly after, so the crane breathes instead of twitching. */
class Floor { private y = new Spring(NaN, 2); reset() { this.y.x = NaN; } over(need: number, dt: number) { const y = this.y; if (Number.isNaN(y.x)) { y.set(need); return need; } y.w = need > y.x ? 2.4 : 0.55; return y.to(need, dt); } }

/** Height needed at (metres ahead of the nose, sideways) to clear our own roof and wires; 0 away from the train. */
const overTrain = (ctx: Ctx, ahead: number, d: number) => 7.5 * (1 - smooth(2.3, 4.2, Math.abs(d))) * (1 - smooth(0, 5, ahead)) * smooth(-trainLength(ctx) - 5, -trainLength(ctx), ahead);

/** A crane setup: camera azimuth round the subject (0 ahead of the train, 90 right, -90 left), elevation, distance, and metres back from the nose. */
interface Setup { az: number; el: number; dist: number; back: number; fov: number; hold: number }
const SETUPS: Setup[] = [
  { az: -31, el: 5, dist: 23, back: 7, fov: 44, hold: 20 }, // low three-quarter on the nose, coaches running away behind it
  { az: -50, el: 17, dist: 46, back: 34, fov: 42, hold: 17 }, // crane up, the whole train on the land
  { az: -84, el: 3, dist: 17, back: 62, fov: 50, hold: 14 }, // level with the windows
  { az: -152, el: 9, dist: 30, back: 58, fov: 46, hold: 18 }, // behind the shoulder, looking where we are going
  { az: -14, el: 24, dist: 38, back: 14, fov: 42, hold: 15 }, // high and nearly head-on
];
export class ChaseRig implements Rig {
  readonly mode = 'chase'; readonly inside = false; readonly fixed = false; private i = 0; private t = 0; private az = 0; private el = 0; private dist = 1; private vaz = 0; private vel = 0; private zoom = 1; private tz = 1;
  private cur = { ...SETUPS[0] }; private a = { ...SETUPS[0] }; private move = 1; private rail: { x: Spring; d: Spring; h: Spring } = { x: new Spring(0, 2.4), d: new Spring(0, 2.4), h: new Spring(0, 2.4) }; private fresh = true; private floor = new Floor(); private from = -1; private aimY = new Spring(0, 3); private right = false; private lane = false; private room = 14; private want = false; /** seconds for which a train on the opposite line stands between the lens and ours */ passing = 0; private over = new Spring(0, 1.8); private wide = new Spring(14, 1.6); private look = 0;
  constructor(private startAt: () => number) {}
  enter(f: RigFrame, from: Pose | null) {
    this.fresh = true; this.want = false; this.floor.reset(); this.az = this.el = this.vaz = this.vel = 0; this.zoom = this.tz = 1; this.t = 0; this.i = 0; this.move = 1; this.right = false; this.cur = { ...SETUPS[0] };
    // Leaving a window: begin beside that coach, then glide forward along the train to the nose.
    this.from = from && !f.opt.reducedMotion ? this.startAt() : -1; if (this.from > 0) { const h = f.ctx.track.frameAt(f.ctx.visualS), side = from!.exit.x * h.rx + from!.exit.z * h.rz > 0.2 ? 1 : -1; /* same side as the window we left */ this.cur = { az: 78 * side, el: side > 0 ? 13 : 7, dist: 21, back: backTo(f.ctx, this.from) - 4, fov: 50, hold: 0 }; this.a = { ...this.cur }; this.move = -0.32; this.right = side > 0; }
  }
  snap() { this.fresh = true; this.floor.reset(); } wantsCut() { return this.want; } cut() { this.want = false; this.snap(); }
  update(f: RigFrame, o: Pose) {
    const { ctx, dt, input: n } = f, k = (this.cur.fov * RAD) / n.height * 1.7;
    this.tz = clamp(this.tz / n.zoom, 0.45, 4); this.zoom += (this.tz - this.zoom) * damp(8, dt);
    if (n.dragging) { this.az += n.dx * k; this.el = clamp(this.el + n.dy * k, -0.3, 1.2); this.vaz += (n.dx * k / Math.max(dt, 1e-3) - this.vaz) * damp(16, dt); this.vel += (n.dy * k / Math.max(dt, 1e-3) - this.vel) * damp(16, dt); }
    else { this.vaz -= (n.keyX + n.strafe) * 4 * dt; this.vel += (n.keyY + n.lift) * 3 * dt; const e = damp(3.4, dt); this.az += this.vaz * dt; this.el = clamp(this.el + this.vel * dt, -0.3, 1.2); this.vaz -= this.vaz * e; this.vel -= this.vel * e; }
    // Slow crane moves between setups while nobody is steering.
    if (this.move < 1) { this.move = Math.min(1, this.move + dt / (this.from > 0 ? Math.max(9, this.a.back / 24) : 11)); const g = smoother(Math.max(0, this.move)), s = SETUPS[this.i]; for (const q of ['az', 'el', 'dist', 'back', 'fov'] as const) this.cur[q] = lerp(this.a[q], q === 'az' && this.right ? -s[q] : s[q], g); if (this.move >= 1) { this.from = -1; this.t = 0; } }
    else if (n.idle > 12 && !f.opt.reducedMotion) { this.t += dt; if (this.t > SETUPS[this.i].hold) { this.a = { ...this.cur }; this.i = this.right ? SETUPS.length - 1 : (this.i + 1) % SETUPS.length; this.right = false; /* from the right, come round in front, high and well ahead */ this.move = 0; this.t = 0; } }
    const c = this.cur, up = Math.abs(c.az) > 90 ? Math.sign(c.az) * (180 - (180 - Math.abs(c.az)) * 0.6) : c.az * 0.62 /* upright screens look more along the train */, still = f.opt.reducedMotion ? 0 : 1, time = ctx.time, az = lerp(c.az, up, f.tall) * RAD + this.az + wander(time * 0.11, 2) * 0.05 * still, el = clamp(c.el * RAD + this.el + wander(time * 0.13, 5) * 0.018 * still, -0.05, 1.35), dist = c.dist * this.zoom * lerp(1, 0.94, f.tall), back = Math.min(c.back, trainLength(ctx) - 8), sS = ctx.visualS - back;
    // Work along the line (metres ahead, sideways, above rail): the camera then follows curves with the train.
    const wx = Math.cos(az) * Math.cos(el) * dist - back; let wd = Math.sin(az) * Math.cos(el) * dist, wh = 2.1 + Math.sin(el) * dist, ax = wx; const sC = clampS(ctx, ctx.visualS + wx);
    const st = stationAt(ctx, sC), tun = Math.max(featureAt(ctx, 'tunnel', sC, 120), featureAt(ctx, 'tunnel', ctx.visualS - back, 40)), br = featureAt(ctx, 'bridge', sC, 45), room = Math.max(tun, st.w), narrow = this.lane ? room > 0.12 : room > 0.4, own = tun < st.w && !!st.at && st.at.side > 0;
    // Changing lanes beside the train would mean flying through it: make it a cut. Ahead of the nose there is space to glide.
    if (this.fresh) this.lane = narrow; else if (narrow !== this.lane) { if (this.rail.x.x - back > 5 && (this.lane || own || back < 20)) this.lane = narrow; else this.want = true; }
    const lane = this.lane ? 1 : 0;
    if (lane) { // no room outside: slip between the two lines (or, between two platforms, run ahead of the nose) and look back along the train
      wd = own ? -0.35 : 2.66; wh = clamp(wh, 2.5, 3.3); ax = Math.max(wx, own ? 11.5 * clamp(this.zoom, 0.7, 2.5) : 16 * clamp(this.zoom, 0.7, 2.5) - back); }
    if (br > 0 && lane < 0.5 && Math.abs(wd) > 1.7 && wh < 11) wd = lerp(wd, wd < 0 ? Math.min(wd, -8) : Math.max(wd, 13), br); // stay out of the girders
    const op = oppositeD(ctx.route, sC); if (lane < 0.3 && wd > op - 2.4 && wd < op + 2.7 && wh < 6.6) wd = wd < op - 0.9 ? op - 2.64 : op + 2.9; // never on the opposite line
    // A train going by on the other line would fill the picture from the right-hand side: rise and look over its roof.
    const met = (ctx.scene.userData.train as { passing?: { k: number } } | undefined)?.passing?.k ?? 0; this.passing = met > 0.05 && this.passing > 0 ? Math.max(this.passing, 1.5) : Math.max(0, this.passing - dt); const over = this.over.to(this.passing > 0 && !lane && wd > op - 1 ? 1 : 0, dt); if (over > 0.01) wh = lerp(wh, Math.max(wh, 7.6), over);
    // Trees begin about 16 m out and houses soon after: stay on railway land, closer where a wall stands near, looking 3 s ahead so there is time to drift in.
    if (!lane) { const side = wd < 0 ? -1 : 1; if ((this.look -= dt) <= 0 || this.fresh) { this.look = 0.2; const f0 = freeSide(ctx, sC - 14, sC + Math.max(12, ctx.speed * 3), side, 14, wh); if (this.fresh) this.wide.set(f0); this.room = f0; } this.wide.w = this.room < this.wide.x ? 2.2 : 0.5; this.wide.to(this.room, dt); const lim = Math.max(wh > 11 ? 26 : 0, this.wide.x), tr = trussAt(ctx, sC, 60); if (Math.abs(wd) > lim) wd = side * lim; if (tr > 0 && wh < 10) wd = side * lerp(Math.abs(wd), Math.max(Math.abs(wd), side < 0 ? 9.5 : 14), tr); }
    if (!lane) wh = Math.max(wh, overTrain(ctx, ax, wd)); // never through our own train or the wires
    const r = this.rail; /* measured from the coach we look at: on the long glide to the nose a spring on the way itself fell 20 m behind and stared at a wall of coaches */ if (this.fresh) { r.x.set(ax + back); r.d.set(wd); r.h.set(wh); } else { r.x.to(ax + back, dt); r.d.to(wd, dt); r.h.to(wh, dt); }
    const sr = Math.max(5, ctx.visualS - back + r.x.x) /* may look back from beyond the buffers */, s = clampS(ctx, sr); ctx.track.at(sr, r.d.x, r.h.x, A); ctx.track.at(clampS(ctx, sS), 0, 2.2, B); if (this.fresh) this.aimY.set(B.y); T.set(B.x, this.aimY.to(B.y, dt), B.z);
    if (tun < 0.5) { let ahead = -Infinity; if (!lane) for (const k of SOON) { ctx.track.at(clampS(ctx, sr + ctx.speed * k), r.d.x, r.h.x, C2); ahead = Math.max(ahead, ground(ctx, C2.x, C2.z, s) + 1.1); } const need = Math.max(clearHeight(ctx, A, B, s, 1.25), ahead), y = this.floor.over(need, dt); if (y > A.y) A.y = Math.max(y, solid(ctx, A.x, A.z, s) + 0.7); } else this.floor.reset();
    this.fresh = false; o.pos.set(A.x, A.y, A.z);
    // Aim: nose sits off centre with room for the train behind it. Upright phones push the subject up a little to clear the controls.
    D.subVectors(T, o.pos); const near = D.length(), yaw = Math.atan2(D.z, D.x), pitch = Math.asin(clamp(D.y / near, -1, 1)), shake = still * (0.0022 + 0.004 * smooth(26, 6, near) * clamp(ctx.speed / 30, 0, 1)); const y2 = yaw + wander(time * 0.7, 9) * shake + wander(time * 5, 10) * shake * 0.25, p2 = pitch - lerp(0.01, 0.035, f.tall) + wander(time * 0.8, 11) * shake;
    D.set(Math.cos(y2) * Math.cos(p2), Math.sin(p2), Math.sin(y2) * Math.cos(p2)); lookAlong(D, o.quat, wander(time * 0.5, 12) * 0.004 * still); o.fov = lerp(c.fov, c.fov + 13, f.tall); o.near = 0.35; o.far = 40000; o.exit.set(0, 1, 0);
  }
}

/** Helicopter view: circle, climb, slide along the train. */
export class DroneRig implements Rig {
  readonly mode = 'drone'; readonly inside = false; readonly fixed = false; private look = new Look(1, 2); private az = -2.45; private el = 0.36; private dist = 120; private td = 120; private vaz = 0; private vel = 0; private back = 90; private vb = 0; private head = 0; private fresh = true; private floor = new Floor(); private ty = new Spring(0, 2); private saz = 0; private sel = 0; private sback = 0; private off = new Spring(0, 0.9); private want = false; private goal: { az: number; k: number } | null = null; private scan = 0; private best = { v: Infinity, az: 0, k: 1 }; private near = 1; private roofs = new Spring(0, 1.2);
  constructor(private startAt: () => number) {}
  enter(f: RigFrame, from: Pose | null) { this.fresh = true; this.az = lerp(-2.45, -2.82, f.tall); this.el = lerp(0.3, 0.34, f.tall); const i = from ? this.startAt() : -1; this.back = i > 0 ? backTo(f.ctx, i) : Math.min(75, trainLength(f.ctx) * 0.4); this.td = lerp(120, 125, f.tall); this.dist = this.td * (f.opt.reducedMotion ? 1 : 0.55); this.vaz = this.vel = this.vb = 0; this.floor.reset(); this.home = this.az; this.want = false; this.near = 1; this.goal = null; this.off.set(0); }
  snap() { this.fresh = true; this.floor.reset(); this.goal = null; } wantsCut() { return this.want; } cut() { this.want = false; this.snap(); }
  /** Look round the compass for the side with open air: valley rather than cliff, field rather than tower block. Lower is better. */
  private trial(ctx: Ctx, T0: Pt, s: number, i: number): void {
    const az = this.home + ((i % 12) / 12) * Math.PI * 2, k = i < 12 ? 1 : 0.55, R = this.td * k, a = this.head + az, ce = Math.cos(this.el); A.x = T0.x + Math.cos(a) * ce * R; A.z = T0.z + Math.sin(a) * ce * R; A.y = T0.y + Math.sin(this.el) * R; const lift = Math.max(0, clearHeight(ctx, A, T0, s, 3.5) - A.y) / R;
    const v = lift * 2.4 + Math.abs(wrap(az - this.home)) * 0.1 + Math.abs(wrap(az - this.az)) * 0.05 + (Math.abs(Math.sin(az)) < 0.2 ? 0.35 : 0) + (k < 1 ? 0.16 : 0); if (v < this.best.v) this.best = { v, az, k };
  }
  private home = -2.45;
  update(f: RigFrame, o: Pose) {
    const { ctx, dt, input: n } = f, k = 3.1 / n.height, d = Math.max(dt, 1e-3), L = trainLength(ctx), h = ctx.track.frameAt(clampS(ctx, ctx.visualS - this.back)); this.td = clamp(this.td / n.zoom, 16, 1400); this.dist *= Math.pow(this.td / this.dist, damp(4, dt));
    const heading = Math.atan2(h.tz, h.tx); if (this.fresh) { this.head = heading; this.saz = this.az; this.sel = this.el; this.sback = this.back; } else this.head += wrap(heading - this.head) * damp(0.5, dt);
    if (n.dragging) { const x = n.dx * k, y = n.dy * k; this.az += x; this.el += y; const m = damp(16, dt); this.vaz += (x / d - this.vaz) * m; this.vel += (y / d - this.vel) * m; }
    else { this.vaz -= (n.keyX + n.strafe) * 3 * dt; this.vel += (n.keyY + n.lift) * 2.4 * dt; const c = 2.6, e = Math.exp(-c * dt); this.az += (this.vaz * (1 - e)) / c; this.el += (this.vel * (1 - e)) / c; this.vaz *= e; this.vel *= e; if (n.idle > 6 && !f.opt.reducedMotion && !this.goal) this.az += 0.012 * dt; }
    const lo = 0.05, hi = 1.45; if (this.el < lo || this.el > hi) { this.el += (clamp(this.el, lo, hi) - this.el) * damp(9, dt); this.vel *= 1 - damp(9, dt); }
    this.vb += ((n.walk * 40 + (n.panX / d) * -0.12 * (this.dist / 120)) * Math.sign(Math.cos(this.az) || 1) * -1 - this.vb) * damp(5, dt); this.back = clamp(this.back + this.vb * dt, 0, L); this.el = clamp(this.el + n.panY * k * 0.7, lo - 0.1, hi + 0.05);
    const m = damp(9, dt); this.saz += (this.az - this.saz) * m; this.sel += (this.el - this.sel) * m; this.sback += (this.back - this.sback) * m; if (n.doubleTap) this.td = this.td > 60 ? 38 : 150;
    const s1 = clampS(ctx, ctx.visualS - this.sback), port = portalFor(ctx, s1, L), offT = port === null ? 0 : port - s1; // inside a hill: watch the tunnel mouth instead
    if (this.fresh) this.off.set(offT); else if (Math.abs(offT - this.off.x) > 260) this.want = true; else this.off.to(offT, dt); const s = clampS(ctx, s1 + this.off.x); ctx.track.at(s, 0, 2, B);
    // In stations look down between the roofs, elsewhere from wherever the view is open. The person's own hand always wins.
    if (this.fresh) { this.best = { v: Infinity, az: this.az, k: 1 }; for (let i = 0; i < 24; i++) this.trial(ctx, B, s, i); this.az = this.saz = this.best.az; this.near = this.best.k; this.scan = 0; this.best.v = Infinity; } else if (n.idle > 10) { if (this.scan < 24) this.trial(ctx, B, s, this.scan); this.scan++; if (this.scan === 24) { const g = this.best; if (Math.abs(wrap(g.az - this.az)) > 0.3 || g.k !== this.near) this.goal = { az: g.az, k: g.k }; } if (this.scan > 24 + 90) { this.scan = 0; this.best = { v: Infinity, az: this.az, k: 1 }; } } else { this.goal = null; this.scan = 0; this.best.v = Infinity; }
    if (this.goal) { const w = wrap(this.goal.az - this.az); this.az += clamp(w * 0.5, -0.16, 0.16) * dt; this.near += (this.goal.k - this.near) * damp(0.35, dt); if (Math.abs(w) < 0.03 && Math.abs(this.goal.k - this.near) < 0.03) this.goal = null; }
    const stn = stationAt(ctx, s).w * (n.idle > 4 ? 1 : 0); this.roofs.to(stn, dt); const el2 = Math.max(this.sel, lerp(this.sel, 0.62, this.roofs.x)), R0 = this.dist * this.near; if (this.fresh) this.ty.set(B.y); T.set(B.x, this.ty.to(B.y, dt), B.z); const a = this.head + this.saz, ce = Math.cos(el2), t = ctx.time, q = f.opt.reducedMotion ? 0 : 1;
    A.x = T.x + Math.cos(a) * ce * R0 + wander(t * 0.4, 1) * 0.35 * q; A.z = T.z + Math.sin(a) * ce * R0 + wander(t * 0.37, 2) * 0.35 * q; A.y = T.y + Math.sin(el2) * R0 + wander(t * 0.5, 3) * 0.25 * q;
    const f2 = ctx.track.frameAt(s); let soon = -Infinity; for (const k of SOON) { const v2 = ctx.speed * k; soon = Math.max(soon, solid(ctx, A.x + f2.tx * v2, A.z + f2.tz * v2, s) + 3.5); } const y = this.floor.over(Math.max(clearHeight(ctx, A, B, s, 3.5), soon), dt); if (y > A.y) A.y = Math.max(y, solid(ctx, A.x, A.z, s) + 2); this.fresh = false; o.pos.set(A.x, A.y, A.z);
    D.subVectors(T, o.pos); D.y -= D.length() * lerp(0.02, 0.05, f.tall); lookAlong(D.normalize(), o.quat, wander(t * 0.6, 4) * 0.006 * q); o.fov = lerp(48, 60, f.tall); o.near = clamp(this.dist * 0.01, 0.4, 4); o.far = 60000; o.exit.set(0, 1, 0);
  }
}

/** Showroom: walk round one vehicle. */
export class OrbitRig implements Rig {
  readonly mode = 'orbit'; readonly inside = false; readonly fixed = false; index = 0; private az = -0.6; private el = 0.1; private z = 1; private tz = 1; private vaz = 0; private vel = 0; private p = new THREE.Vector3(); private fresh = true; private floor = new Floor(); private slide = new Spring(0, 3.2); private saz = 0; private sel = 0;
  enter(f: RigFrame) { this.fresh = true; this.az = lerp(-0.62, -0.4, f.tall); this.el = 0.07; this.z = this.tz = 1; this.vaz = this.vel = 0; this.index = clamp(this.index, 0, f.ctx.route.consist.coaches.length - 1); this.slide.set(this.index); this.floor.reset(); }
  snap() { this.fresh = true; } /** a train is on the opposite line: keep the lens above it */ passing = 0; private lift = new Spring(0, 2.5); vehicle() { return this.index; }
  choose(ctx: Ctx, v: unknown) { const c = ctx.route.consist.coaches, i = typeof v === 'number' ? v : c.findIndex((q) => q.label.toUpperCase() === String(v).toUpperCase()); if (c[i]) this.index = i; return !!c[i]; }
  update(f: RigFrame, o: Pose) {
    const { ctx, dt, input: n } = f, k = 3.6 / n.height, d = Math.max(dt, 1e-3); this.tz = clamp(this.tz / n.zoom, 0.22, 2.6); this.z += (this.tz - this.z) * damp(7, dt); if (n.doubleTap) this.tz = this.tz < 0.7 ? 1 : 0.42;
    if (n.dragging) { const x = n.dx * k, y = n.dy * k; this.az += x; this.el += y; const m = damp(16, dt); this.vaz += (x / d - this.vaz) * m; this.vel += (y / d - this.vel) * m; } else { this.vaz -= (n.keyX + n.strafe) * 3 * dt; this.vel += (n.keyY + n.lift) * 2 * dt; const c = 2.2, e = Math.exp(-c * dt); this.az += (this.vaz * (1 - e)) / c; this.el += (this.vel * (1 - e)) / c; this.vaz *= e; this.vel *= e; if (n.idle > 3 && !f.opt.reducedMotion) this.az += 0.045 * smooth(3, 6, n.idle) * dt; }
    if (this.el < -0.03 || this.el > 1.3) { this.el += (clamp(this.el, -0.03, 1.3) - this.el) * damp(9, dt); this.vel *= 1 - damp(9, dt); } const m = damp(12, dt); if (this.fresh) { this.saz = this.az; this.sel = this.el; } else { this.saz += (this.az - this.saz) * m; this.sel += (this.el - this.sel) * m; }
    // Moving to another vehicle slides along the train rather than jumping.
    const at = this.slide.to(this.index, dt), i0 = Math.floor(at), w = at - i0, c = ctx.route.consist.coaches, i = clamp(i0, 0, c.length - 1), j = clamp(i0 + 1, 0, c.length - 1); vehicleFrame(ctx, i, M); T.setFromMatrixPosition(M); D.set(M.elements[0], 0, M.elements[2]); if (w > 0.001) { vehicleFrame(ctx, j, M); this.p.setFromMatrixPosition(M); T.lerp(this.p, w); D.x = lerp(D.x, M.elements[0], w); D.z = lerp(D.z, M.elements[2], w); }
    const head = Math.atan2(D.z, D.x), fov = lerp(38, 52, f.tall), half = Math.tan((fov * RAD) / 2), asp = ctx.camera.aspect, long = c[this.index]?.kind === 'loco' ? 10.4 : 12, ca = Math.cos(this.saz), sa = Math.sin(this.saz);
    // Distance that frames the vehicle from this angle on this screen, zoom on top; close up, the aim drifts toward the end you face.
    const fit = Math.min(28, Math.max((Math.abs(sa) * long + 1.9) / (half * asp) * 0.96 + Math.abs(ca) * long * 0.86, 3.2 / half + Math.abs(ca) * long * 0.7)), dist = Math.max(3.4 + Math.abs(ca) * long * 0.92, fit * this.z), ce = Math.cos(this.sel), a = head + this.saz, near = smooth(1, 0.3, this.z) * long * 0.62 * ca;
    T.x += Math.cos(head) * near; T.z += Math.sin(head) * near; T.y += 1.95; A.x = T.x + Math.cos(a) * ce * (dist - Math.abs(near)); A.z = T.z + Math.sin(a) * ce * (dist - Math.abs(near)); A.y = T.y + Math.sin(this.sel) * dist; const s = ctx.visualS - backTo(ctx, this.index), y = this.floor.over(clearHeight(ctx, A, T, s, 0.75), dt); if (y > A.y) A.y = Math.max(y, solid(ctx, A.x, A.z, s) + 0.5);
    { const q = ctx.track.nearest(A.x, A.z, s, 300), fr = ctx.track.frameAt(q.s), tun = featureAt(ctx, 'tunnel', q.s, 60), op = oppositeD(ctx.route, q.s), met = (ctx.scene.userData.train as { passing?: { k: number } } | undefined)?.passing?.k ?? 0; /* a slow or long train is still there after nine seconds */ this.passing = met > 0.05 ? Math.max(this.passing, 1.5) : Math.max(0, this.passing - dt); const over = this.lift.to(this.passing > 0 ? 1 : 0, dt) * 5.1 * (1 - smooth(1.9, 3.6, Math.abs(q.d - op))); let h = Math.max(A.y - fr.y, over, overTrain(ctx, q.s - ctx.visualS, q.d) * 0.78), d2 = q.d; if (tun > 0) { d2 = lerp(d2, clamp(d2, -2.7, 7.6), tun); h = lerp(h, Math.min(h, 5.2), tun); ctx.track.at(q.s, d2, 0, A); } A.y = fr.y + h; }
    this.fresh = false; o.pos.set(A.x, A.y, A.z); D.subVectors(T, o.pos); D.y -= D.length() * 0.02; lookAlong(D.normalize(), o.quat); o.fov = fov; o.near = 0.25; o.far = 30000; o.exit.set(0, 1, 0);
  }
}
