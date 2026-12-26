import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { clamp, damp, lerp, smooth } from '../../core/rng';
import { LHB, LOCO, cabOf, doorXOf, vehicleFrame } from './railway';
import { Look, RAD, Spring, lookAlong, wander, yawPitch } from './motion';
import type { Pose, Rig, RigFrame } from './types';
import { defaultSeat, doorView, isSeatInterior, seatAtBay, seatCount, seatView } from '../../world/interior/seats';

const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), QL = new THREE.Quaternion(), D = new THREE.Vector3(), P = new THREE.Vector3(), S1 = new THREE.Vector3();

/** What a passenger's body does with the ride: neck smooths the coach's roll, the torso gives way to braking and curves, lungs breathe. */
class Body {
  private low = new THREE.Quaternion(); private first = true; private ax = 0; private lastV = 0; private surge = new Spring(0, 5); private sway = new Spring(0, 4); private nod = new Spring(0, 5);
  reset() { this.first = true; }
  /** Adds to the local eye `p` (coach axes) and returns the steadied coach orientation. */
  apply(f: RigFrame, coach: THREE.Quaternion, p: THREE.Vector3, neck: number, loose: number): THREE.Quaternion {
    const { ctx, dt } = f, v = ctx.speed; if (this.first || this.low.angleTo(coach) > 0.5) { this.low.copy(coach); this.lastV = v; this.ax = 0; this.first = false; } else this.low.slerp(coach, damp(3.2, dt));
    if (dt > 1e-3) { this.ax += (clamp((v - this.lastV) / dt, -1.5, 1.5) - this.ax) * damp(3, dt); this.lastV = v; } const k = f.opt.reducedMotion ? 0 : loose;
    const lat = clamp(ctx.track.frameAt(ctx.visualS).curvature * v * v, -1, 1), go = clamp(v / 30, 0, 1.2), t = ctx.time;
    p.x += this.surge.to(-this.ax * 0.05 * k, dt) + wander(t * 1.7, 3) * 0.0035 * go * k; p.z += this.sway.to(-lat * 0.045 * k, dt) + wander(t * 2.3, 5) * 0.006 * go * k; p.y += (Math.sin(t * 1.55) * 0.0032 + wander(t * 6.1, 8) * 0.0022 * go) * k; this.nod.to(this.ax * 0.018 * k, dt);
    return Q.copy(coach).slerp(this.low, f.opt.reducedMotion ? 0.8 : neck);
  }
  /** Small head turns: breathing, attention, and coach shake left over by the neck. */
  tilt(f: RigFrame): { yaw: number; pitch: number; roll: number } { const k = f.opt.reducedMotion ? 0 : 1, go = clamp(f.ctx.speed / 30, 0, 1.2), t = f.ctx.time; return { yaw: wander(t * 0.33, 1) * 0.0045 * k + wander(t * 3.1, 2) * 0.0016 * go * k, pitch: (Math.sin(t * 1.55 + 0.6) * 0.0016 + wander(t * 0.41, 4) * 0.003 + wander(t * 5.3, 6) * 0.0014 * go) * k - this.nod.x, roll: wander(t * 1.3, 7) * 0.0035 * go * k }; }
}

abstract class Onboard implements Rig {
  abstract readonly mode: 'seat' | 'door' | 'cab'; readonly inside = true; readonly fixed = false; index = 0; protected look = new Look(35, 75); protected body = new Body(); private last = -1;
  /** Eye in coach axes and the local direction out of the vehicle. */
  protected abstract eye(f: RigFrame, out: THREE.Vector3): THREE.Vector3; abstract out: THREE.Vector3; protected neck = 0.5; protected loose = 1; protected near = 0.05;
  abstract enter(f: RigFrame, from: Pose | null): void; abstract aim(f: RigFrame): void;
  gyro = { yaw: 0, pitch: 0 }; snap() { this.body.reset(); } vehicle(_c: Ctx) { return this.index; }
  protected shake(_f: RigFrame, _t: { yaw: number; pitch: number; roll: number }, _p: THREE.Vector3) {}
  update(f: RigFrame, o: Pose) {
    if (this.last !== this.index) { this.body.reset(); this.last = this.index; } this.aim(f); vehicleFrame(f.ctx, this.index, M); QL.setFromRotationMatrix(M); this.eye(f, P); const t = this.body.tilt(f); this.shake(f, t, P); const q = this.body.apply(f, QL, P, this.neck, this.loose);
    o.pos.copy(P).applyMatrix4(M); lookAlong(yawPitch(this.look.y + t.yaw, this.look.p + t.pitch, D), o.quat, t.roll).premultiply(q); o.fov = this.look.f; o.near = this.near; o.far = 30000; o.exit.copy(this.out).applyQuaternion(QL);
  }
}

/** Where a numbered berth puts your head. Bay order as in LHB coaches: 1-3 facing 4-6 on the left, 7 and 8 along the right. */
interface Berth { bay: number; side: -1 | 1; facing: -1 | 1; x: number; y: number; z: number; lying: boolean; /** first look from straight ahead, degrees */ look?: number; /** degrees more on an upright screen */ turn?: number }
function berth(n: number, bays: number, bay0: number): Berth {
  const i = clamp(Math.floor((n - 1) / 8), 0, bays - 1), k = ((n - 1) % 8) + 1, c = bay0 + i * LHB.bay, fl = LHB.floor;
  if (k === 7) return { bay: i, side: 1, facing: 1, x: c - 0.5, y: fl + 1.19, z: 1.0, lying: false };
  if (k === 8) return { bay: i, side: 1, facing: 1, x: c - 0.5, y: fl + 1.9, z: 1.22, lying: true };
  const back = k <= 3; if (k === 3 || k === 6) return { bay: i, side: -1, facing: back ? 1 : -1, x: c + (back ? -0.58 : 0.58), y: fl + 2.02, z: -1.05, lying: true };
  return { bay: i, side: -1, facing: back ? 1 : -1, x: c + (back ? -0.46 : 0.46), y: fl + 1.19, z: -1.12, lying: false };
}

/** The window seat. */
export class SeatRig extends Onboard {
  readonly mode = 'seat'; label = 'S5'; number = 39; private b: Berth = berth(39, 10, LHB.bay0); out = new THREE.Vector3(0, 0, 1); private standing = false; private up = new Spring(0, 5.5); private walkX = 0; private vx = 0; private lean = new Spring(0, 4.5); private pos = new THREE.Vector3(); private placed = false; private chosen = false; /** a berth or seat was named, not only a coach */ private numbered = false;
  enter(f: RigFrame) { this.resolve(f.ctx); this.snap(); this.standing = false; this.up.set(0); this.walkX = this.vx = 0; this.lean.set(0); this.placed = false; this.frameUp(f); }
  /** "S5-33", "S5", 33, "bay:6" or "side:L", as the interior system reads them. */
  choose(ctx: Ctx, v: string | number | boolean | undefined): boolean {
    const w = /^\s*(bay|side)?[:= ]?\s*(\d+|[LR])\s*$/i.exec(String(v ?? '')); if (w && (w[1] || /[LR]/i.test(w[2]))) { const right = this.b.side > 0, bay = this.b.bay; const own = ctx.route.consist.coaches[this.index]?.interior; if (isSeatInterior(own)) this.number = seatAtBay(own, w[1]?.toLowerCase() === 'bay' ? +w[2] : bay + 1, w[1]?.toLowerCase() === 'bay' ? this.b.side : /R/i.test(w[2]) ? 1 : -1); else this.number = w[1]?.toLowerCase() === 'bay' ? (clamp(+w[2], 1, 10) - 1) * 8 + (right ? 7 : 1) : bay * 8 + (/R/i.test(w[2]) ? 7 : 1); this.chosen = this.numbered = true; this.resolve(ctx); return true; }
    const m = /^\s*([A-Za-z]+\d*)?\s*[-\s/]?\s*(\d+)?\s*$/.exec(String(v ?? '')); if (!m || (!m[1] && !m[2])) return false; if (m[1] && /[A-Za-z]/.test(m[1])) { const l = m[1].toUpperCase(); if (!ctx.route.consist.coaches.some((c) => c.label.toUpperCase() === l)) return false; this.label = l; } if (m[2]) { this.number = clamp(+m[2], 1, 90); this.numbered = true; } this.chosen = true; this.resolve(ctx); return true;
  }
  resolve(ctx: Ctx) {
    const c = ctx.route.consist.coaches; let i = c.findIndex((q) => q.label.toUpperCase() === this.label); if (i < 0 || (!this.chosen && c[i].kind === 'loco')) { const s = c.map((q, k) => [q, k] as const).filter(([q]) => q.interior || q.kind === 'sleeper'); i = (s[Math.floor(s.length / 2)] ?? [null, Math.min(1, c.length - 1)])[1]; if (c[i]) this.label = c[i].label.toUpperCase(); }
    this.index = Math.max(0, i); const own = c[this.index]?.interior, ac = own === 'int_ac3'; if (!this.numbered) this.number = 39; if (isSeatInterior(own)) { if (!this.numbered || this.number > seatCount(own)) this.number = defaultSeat(own); const v = seatView(own, this.number); this.b = { bay: v.bay - 1, side: v.side, facing: v.facing, x: v.x, y: v.y, z: v.z - (own === 'int_emu' ? v.side * 0.13 : 0), lying: false, look: v.look, turn: own === 'int_chair' ? -4 : -5 /* the pane is a hand's breadth away: looking out squarely would show no coach at all */ }; } else this.b = ac ? berth(Math.min(this.number, 72), 9, -7.2) : berth(this.number, 10, LHB.bay0); this.out.set(0, 0.06, this.b.side);
  }
  /** First look: past the window frame, the land running toward you. */
  frameUp(f: RigFrame) { const v = this.view(f.tall); this.look.set(v.yaw, v.pitch, lerp(60, 72, f.tall)); }
  /** Upper berths have no window of their own: from up there you look down across the bay to the far windows. */
  private view(tall: number) { const { side, facing, lying, look, turn } = this.b, off = (lying ? -34 : look !== undefined ? look + (turn ?? 24) * tall : lerp(48, 39, tall)) * RAD; return { yaw: facing > 0 ? side * off : side * (Math.PI - off), pitch: lying ? -0.42 : -0.045 }; }
  toggleStand() { this.standing = !this.standing; if (!this.standing) { this.vx = 0; const v = this.view(this.tall); this.look.glide(v.yaw, v.pitch); } else this.look.glide(this.b.facing > 0 ? this.b.side * 0.07 : this.b.side * (Math.PI - 0.07), -0.1); }
  private tall = 0;
  get stands() { return this.standing; }
  aim(f: RigFrame) {
    this.tall = f.tall; const { side, facing } = this.b, i = f.input, st = this.up.x; if (i.doubleTap) this.toggleStand(); this.up.to(this.standing ? 1 : 0, f.dt);
    // Seated: from over the shoulder on the aisle side round to the wall behind. Standing: all the way round.
    const mid = facing > 0 ? side * 0.42 : side * (Math.PI - 0.42), reach = lerp(1.95, 3.3, st); this.look.update(f.dt, i, { yaw0: mid - reach, yaw1: mid + reach, pitch0: -1.05, pitch1: 0.85 }, this.gyro.yaw, this.gyro.pitch);
    if (this.standing) { const go = i.walk + clamp(-i.panY / Math.max(f.dt, 1e-3) / 420, -1.6, 1.6); this.vx += (go * 1.15 * Math.sign(Math.cos(this.look.y) || 1) - this.vx) * damp(6, f.dt); this.walkX += this.vx * f.dt; const lim = 8.9; this.walkX = clamp(this.walkX, -lim - this.b.x, lim - this.b.x); } else this.walkX *= 1 - damp(3, f.dt);
  }
  protected eye(f: RigFrame, o: THREE.Vector3) {
    const b = this.b, y = this.look.y, w = b.side * Math.sin(y); /* 1 looking straight out */ const L = this.lean.to(b.lying ? 0.15 * smooth(0.5, 1, w) : smooth(0.55, 0.98, w), f.dt), a = Math.cos(y) * smooth(0.2, 0.7, w);
    // Leaning to the bars also slides the head along the pane, away from where you look, to see further up the line.
    o.set(b.x + L * (0.16 * b.facing) - a * 0.05 * L, b.y - 0.035 * L, b.z + b.side * 0.17 * L); const st = this.up.x; if (st > 0.001) { S1.set(b.x + this.walkX, LHB.floor + 1.58 + Math.abs(Math.sin(this.walkX * 4.1)) * 0.018 * (f.opt.reducedMotion ? 0 : 1), LHB.aisleZ * 1); o.lerp(S1, st); o.y += Math.sin(st * Math.PI) * 0.05; }
    if (!this.placed) { this.pos.copy(o); this.placed = true; } else this.pos.lerp(o, damp(9, f.dt)); this.near = lerp(0.06, 0.035, L); return o.copy(this.pos);
  }
}

/** Standing in the open doorway, one hand on the rail. */
export class DoorRig extends Onboard {
  readonly mode = 'door'; side: -1 | 1 = -1; private cross = new Spring(-1, 3.2); out = new THREE.Vector3(0, 0, -1); protected neck = 0.35; protected loose = 1.6; private lean = new Spring(0, 4); private seat: SeatRig;
  constructor(seat: SeatRig) { super(); this.seat = seat; this.look.fovMin = 32; }
  enter(f: RigFrame) { this.seat.resolve(f.ctx); this.index = this.seat.index; this.snap(); this.cross.set(this.side); this.lean.set(0.6); this.look.set(this.side * lerp(20, 7.5, f.tall) * RAD, -0.09, lerp(62, 72, f.tall)); }
  swap() { this.side = this.side > 0 ? -1 : 1; this.look.glide(-this.look.yaw, this.look.pitch); }
  aim(f: RigFrame) { if (f.input.doubleTap) this.swap(); this.cross.to(this.side, f.dt); this.out.set(0, 0.08, this.side); const a = -0.75, b = 3.35; this.look.update(f.dt, f.input, this.side > 0 ? { yaw0: a, yaw1: b, pitch0: -1.2, pitch1: 0.9 } : { yaw0: -b, yaw1: -a, pitch0: -1.2, pitch1: 0.9 }, this.gyro.yaw, this.gyro.pitch); }
  protected eye(f: RigFrame, o: THREE.Vector3) {
    const y = this.look.y * this.side, out = Math.sin(y); // lean out to see along the train, step back in when looking inside
    const L = this.lean.to(smooth(-0.45, 0.1, out) * (0.62 + 0.38 * Math.abs(Math.cos(y))), f.dt), c = this.cross.x; o.set(doorXOf(f.ctx.route.consist.coaches[this.index]) - 0.02 - 0.1 * Math.cos(y) * L, LHB.floor + 1.5, c * lerp(1.12, 1.76, L)); const own = f.ctx.route.consist.coaches[this.index]?.interior; if (own === 'int_emu') { const d = doorView(own, this.side); o.x = d.x - 0.1 * Math.cos(y) * L; o.y = d.y; o.z = c * lerp(1.4, d.wall + 0.215, L); } this.near = 0.04; return o;
  }
  protected shake(f: RigFrame, t: { yaw: number; pitch: number; roll: number }, p: THREE.Vector3) {
    const v = clamp(f.ctx.speed / 30, 0, 1.2), T = f.ctx.time, gust = (0.55 + 0.45 * wander(T * 0.9, 21)) * v * v * this.lean.x * (f.opt.reducedMotion ? 0.12 : 1); // wind in the face: quick flutter that comes in gusts
    t.yaw += wander(T * 17, 11) * 0.0042 * gust; t.pitch += wander(T * 21, 12) * 0.0036 * gust; t.roll += wander(T * 13, 13) * 0.005 * gust; p.x += wander(T * 11, 14) * 0.004 * gust; p.y += wander(T * 14, 15) * 0.004 * gust;
  }
}

/** Beside the driver, behind the windscreen. Double tap changes to the assistant's side. */
export class CabRig extends Onboard {
  readonly mode = 'cab'; out = new THREE.Vector3(0.6, 0.5, -0.8); protected neck = 0.45; protected loose = 0.7; private side = -1; private cross = new Spring(-LOCO.seatZ, 4);
  enter(f: RigFrame) { this.index = Math.max(0, f.ctx.route.consist.coaches.findIndex((c) => c.kind === 'loco')); this.snap(); this.cross.set(this.side * LOCO.seatZ); this.look.set(0.015 * -this.side, -0.07, lerp(56, 68, f.tall)); }
  aim(f: RigFrame) { if (f.input.doubleTap) this.side = -this.side; this.look.update(f.dt, f.input, { yaw0: -2.0, yaw1: 2.0, pitch0: -0.8, pitch1: 0.6 }, this.gyro.yaw, this.gyro.pitch); }
  protected eye(f: RigFrame, o: THREE.Vector3) { this.near = 0.05; const c = cabOf(f.ctx.route.consist.coaches[this.index]); return o.set(c.x, c.y, this.cross.to(this.side * LOCO.seatZ, f.dt)); }
}
