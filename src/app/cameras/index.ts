/**
 * Cameras. One rig per CameraMode produces a pose in world metres; this file blends between them and writes ctx.camera and ctx.cameraInside.
 *
 * Change view: set ctx.cameraMode (engine.setCamera). Everything else through bus 'interact':
 *   seat 'S5-33' | 'S5' | 33 | 'bay:6' | 'side:L' · coach 'S4' · bay 6 · side 'L' · stand (bool) · door-side ('left' | 'right') · orbit (vehicle index or label) · camera-reset
 *   auto-director (bool) · gyro (bool, call from a tap: iOS asks permission) · gyro-recentre · reduced-motion (bool)
 * Gestures: drag looks, pinch or wheel zooms, two-finger pan walks or climbs, double tap or two-finger tap: stand up (seat), other door (door),
 *   other side (cab), near/far (drone, orbit). Keys: arrows look, WASD move, Q/E down/up, +/- zoom, Space = double tap.
 */
import * as THREE from 'three';
import type { CameraMode, Ctx, System } from '../../core/contracts';
import { clamp, damp, lerp, smooth } from '../../core/rng';
import { Director } from './director'; import { Fade } from './fade'; import { ChaseRig, DroneRig, OrbitRig } from './follow'; import { Input } from './input'; import { PlatformRig, TracksideRig } from './lineside'; import { smoother } from './motion'; import { CabRig, DoorRig, SeatRig } from './onboard'; import { Gyro, bindOptions, cameraOptions } from './options'; import { LHB, bodyHalf, builtAt, featureAt, ground, vehicleFrame, type Pt } from './railway'; import type { Pose, Rig, RigFrame } from './types';
export { cameraOptions } from './options';

const pose = (): Pose => ({ pos: new THREE.Vector3(), quat: new THREE.Quaternion(), fov: 60, near: 0.1, far: 30000, exit: new THREE.Vector3(0, 1, 0) });
const copy = (a: Pose, b: Pose) => { a.pos.copy(b.pos); a.quat.copy(b.quat); a.exit.copy(b.exit); a.fov = b.fov; a.near = b.near; a.far = b.far; };
/** Beyond this the blend would be a blur: cut instead. */
const FAR = 150;

export function createCameraSystem(): System {
  const seat = new SeatRig(), door = new DoorRig(seat), cab = new CabRig(), home = () => (active && active.inside ? active.vehicle!(null as never) : -1);
  let active: Rig | null = null; const chase = new ChaseRig(home), drone = new DroneRig(home), orbit = new OrbitRig(), rigs: Record<CameraMode, Rig> = { seat, door, cab, chase, drone, trackside: new TracksideRig(), platform: new PlatformRig(() => seat.index), orbit };
  const now = pose(), target = pose(), start = pose(), gyro = new Gyro(), director = new Director(), offs: (() => void)[] = []; let rest = 0, streak = 0, calm = 0; let input: Input, fade: Fade, self = false, lastS = NaN, seen: CameraMode | null = null;
  // Blend state. The starting pose is remembered relative to the train, so it keeps travelling with it while we leave.
  let t = 1, dur = 1.2, anchor = 0, fromInside = false, fromIndex = 0, walk = false, over = false; const M = new THREE.Matrix4(), I = new THREE.Matrix4(), Q = new THREE.Quaternion(), qa = new THREE.Quaternion(), P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), P2 = new THREE.Vector3(), E0 = new THREE.Vector3(), L = new THREE.Vector3(), pt: Pt = { x: 0, y: 0, z: 0 };
  const lineFrame = (ctx: Ctx, s: number, m: THREE.Matrix4) => { const f = ctx.track.frameAt(s); return m.makeBasis(P1.set(f.tx, 0, f.tz), P2.set(0, 1, 0), L.set(f.rx, 0, f.rz)).setPosition(f.x, f.y, f.z); };
  const basis = (ctx: Ctx, m: THREE.Matrix4) => (fromInside ? vehicleFrame(ctx, fromIndex, m) : lineFrame(ctx, ctx.visualS + anchor, m));

  function depart(ctx: Ctx, rig: Rig) { // remember where we are
    fromInside = !!active?.inside; if (fromInside) fromIndex = active!.vehicle!(ctx); else anchor = ctx.track.nearest(now.pos.x, now.pos.z, ctx.visualS, 700).s - ctx.visualS; basis(ctx, M); I.copy(M).invert(); copy(start, now); start.pos.applyMatrix4(I); Q.setFromRotationMatrix(M).invert(); start.quat.premultiply(Q); start.exit.applyQuaternion(Q); walk = fromInside && rig.inside && rig.vehicle!(ctx) === fromIndex;
  }
  /** The outside end of the flight is on the other side of the train from the window: go over the roof. */
  function opposed(ctx: Ctx, rig: Rig) { const h = ctx.track.frameAt(ctx.visualS), out = rig.inside ? target : now, far = rig.inside ? now : target, d = ctx.track.nearest(far.pos.x, far.pos.z, ctx.visualS, 700).d; return (out.exit.x * h.rx + out.exit.z * h.rz) * d < 0; }
  function change(f: RigFrame, mode: CameraMode) {
    const { ctx } = f, rig = rigs[mode], prev = active; seen = mode; const go = (from: Pose | null) => { rig.enter(f, from); active = rig; rig.update({ ...f, dt: 0 }, target); };
    if (!prev || !Number.isFinite(lastS)) { go(null); copy(now, target); t = 1; return; }
    const cutTo = () => fade.run(() => { go(now); copy(now, target); t = 1; }, 0.13, 0.32); if (rig.fixed || prev.fixed || fade.busy) return cutTo();
    // Try the new view first: near enough to fly, or cut.
    depart(ctx, rig); go(now); const d = target.pos.distanceTo(now.pos), here = ctx.track.nearest(now.pos.x, now.pos.z, ctx.visualS, 900).s, rock = !(rig.inside && fromInside) && featureAt(ctx, 'tunnel', here, 25) + featureAt(ctx, 'tunnel', ctx.visualS, 25) > 0.3; /* never fly through a hill */ if (d > FAR || rock || (rig.inside && fromInside && !(walk = rig.vehicle!(ctx) === fromIndex)) || f.opt.reducedMotion) { active = prev; t = 1; return cutTo(); } t = 0; over = !walk && (rig.inside || fromInside) && opposed(ctx, rig); dur = walk ? clamp(d / 4.2, 0.9, 2) : lerp(1.15, 1.9, smooth(20, FAR, d));
  }
  function blend(f: RigFrame) {
    const { ctx, dt } = f; t = Math.min(1, t + dt / dur); const g = smoother(t); basis(ctx, M); P0.copy(start.pos).applyMatrix4(M); Q.setFromRotationMatrix(M); qa.copy(start.quat).premultiply(Q); E0.copy(start.exit).applyQuaternion(Q); const d = P0.distanceTo(target.pos), rig = active!;
    if (walk) { // along the aisle, not through the berths
      vehicleFrame(ctx, fromIndex, M); I.copy(M).invert(); P1.copy(P0).applyMatrix4(I); P1.z = lerp(P1.z, LHB.aisleZ, 0.9); P1.y = LHB.floor + 1.55; P2.copy(target.pos).applyMatrix4(I); P1.x = lerp(P1.x, P2.x, 0.2); P2.z = lerp(P2.z, LHB.aisleZ * 0.8, 0.8); P2.y = LHB.floor + 1.56; P2.x = lerp(P2.x, P1.x, 0.12); P1.applyMatrix4(M); P2.applyMatrix4(M);
    } else { P1.copy(P0).addScaledVector(E0, fromInside ? Math.min(6, d * 0.45) : d * 0.16); P2.copy(target.pos).addScaledVector(target.exit, rig.inside ? Math.min(6, d * 0.45) : d * 0.16); if (over) { const h = Math.min(8, 3 + d * 0.25); P1.y += h; P2.y += h * 0.6; } }
    now.exit.copy(target.exit); const a = 1 - g, b0 = a * a * a, b1 = 3 * a * a * g, b2 = 3 * a * g * g, b3 = g * g * g; now.pos.set(0, 0, 0).addScaledVector(P0, b0).addScaledVector(P1, b1).addScaledVector(P2, b2).addScaledVector(target.pos, b3);
    now.quat.copy(qa).slerp(target.quat, smoother(clamp(rig.inside ? t * 1.12 - 0.02 : t * 1.05, 0, 1))); now.fov = lerp(start.fov, target.fov, g) + (walk ? 0 : Math.sin(Math.PI * g) * 4); now.near = t < 1 ? Math.min(start.near, target.near) : target.near; now.far = Math.max(start.far, target.far);
    if (!walk && !fromInside && !rig.inside) { const b = builtAt(now.pos.x, now.pos.z, 1.5), y = ground(ctx, now.pos.x, now.pos.z, ctx.visualS) + (b ? b + 1.2 : 1); if (now.pos.y < y) now.pos.y = y; }
  }
  /** Which side of the coach wall is the lens on? Decides interior or exterior drawing during a flight through the window. */
  function insideNow(ctx: Ctx): boolean { const rig = active!; if (t >= 1 || walk) return rig.inside; if (!rig.inside && !fromInside) return false; const i = rig.inside ? rig.vehicle!(ctx) : fromIndex; vehicleFrame(ctx, i, M); L.copy(now.pos).applyMatrix4(I.copy(M).invert()); return Math.abs(L.z) < LHB.side + 0.1 && Math.abs(L.x) < bodyHalf(ctx, i) && L.y < 4.05; }

  return {
    name: 'cameras',
    init(ctx) {
      input = new Input(ctx.renderer.domElement); fade = new Fade(ctx.renderer.domElement); offs.push(bindOptions(ctx.bus, gyro));
      offs.push(ctx.bus.on('camera', () => { if (!self) director.pause(45); }), ctx.bus.on('passing:train', () => { director.notePassing(); orbit.passing = 9; chase.passing = 12; }), ctx.bus.on('interact', ({ id, value }) => {
        if (id === 'seat' || id === 'coach' || id === 'bay' || id === 'side') { const was = seat.index, no = seat.number; if (!seat.choose(ctx, id === 'bay' || id === 'side' ? `${id}:${value}` : value) || (was === seat.index && no === seat.number)) return; if (active !== seat && active !== door) return; const f = frame(ctx, 0); if (was !== seat.index) fade.run(() => { active!.enter(f, null); active!.update(f, target); copy(now, target); t = 1; }, 0.16, 0.36); else if (active === seat) { depart(ctx, seat); seat.enter(f); walk = true; t = 0; dur = 1.3; } }
        else if (id === 'stand') { if (value === undefined || seat.stands !== !!value) seat.toggleStand(); } else if (id === 'door-side') { if (value === undefined || (value === 'right') !== door.side > 0) door.swap(); }
        else if (id === 'orbit') orbit.choose(ctx, value); else if (id === 'gyro-recentre') gyro.recentre(); else if (id === 'camera-reset' && active) { const f = frame(ctx, 0); if (active.fixed) fade.run(() => { active!.enter(f, null); active!.update(f, target); copy(now, target); t = 1; }); else { depart(ctx, active); active.enter(f, null); walk = active.inside; t = 0; dur = 0.9; } }
      }));
    },
    update(ctx) {
      const { dt } = ctx; input.begin(dt); gyro.update(dt); for (const r of [seat, door, cab]) { r.gyro.yaw = gyro.yaw; r.gyro.pitch = gyro.pitch; } const f = frame(ctx, dt);
      // Scrubbing the ribbon or a big correction moves the whole world: restart smoothing instead of flying across a district.
      if (Number.isFinite(lastS) && Math.abs(ctx.visualS - lastS) > 60 + ctx.speed * dt * 3) { t = 1; for (const r of Object.values(rigs)) r.snap?.(); if (active?.fixed && !fade.busy) { const r = active; fade.run(() => { r.enter(f, null); r.update(f, target); copy(now, target); }, 0.01, 0.35); } }
      if (ctx.cameraMode !== seen) change(f, ctx.cameraMode); lastS = ctx.visualS; fade.update(dt); const rig = active!;
      rest = Math.max(0, rest - dt); if ((calm += dt) > 25) streak = 0; if (rig.wantsCut?.() && !fade.busy && rest <= 0 && ctx.cameraMode === rig.mode) { rest = Math.min(20, 2.5 * 2 ** streak++); calm = 0; /* never one cut on top of another, and ever rarer where nothing helps, such as inside a long bridge */ fade.run(() => { rig.cut!(f); rig.update(f, target); copy(now, target); }, 0.09, 0.2); }
      rig.update(f, target); if (t < 1) blend(f); else copy(now, target); ctx.cameraInside = insideNow(ctx);
      const c = ctx.camera; c.position.set(now.pos.x - ctx.origin.x, now.pos.y - ctx.origin.y, now.pos.z - ctx.origin.z); c.quaternion.copy(now.quat); if (Math.abs(c.fov - now.fov) > 1e-3 || c.near !== now.near || c.far !== now.far) { c.fov = now.fov; c.near = now.near; c.far = now.far; c.updateProjectionMatrix(); } c.updateMatrixWorld();
      const next = director.update(dt, cameraOptions.director, { ctx, seatSide: seat.out.z < 0 ? -1 : 1, sinceTouch: input.idle, inside: rig.inside }); if (next && next !== ctx.cameraMode) { self = true; ctx.cameraMode = next; ctx.bus.emit('camera', { mode: next }); self = false; }
    },
    dispose() { offs.forEach((o) => o()); input.dispose(); fade.dispose(); gyro.disable(); },
  };
  function frame(ctx: Ctx, dt: number): RigFrame { return { ctx, dt, input, opt: cameraOptions, tall: 1 - smooth(0.6, 1.25, ctx.camera.aspect) }; }
}
