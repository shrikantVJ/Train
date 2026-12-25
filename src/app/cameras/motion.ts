import * as THREE from 'three';
import { clamp, damp } from '../../core/rng';
import type { Input } from './input';

export const RAD = Math.PI / 180;
export const smoother = (t: number) => { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
export const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
/** Smooth, endless wander in about [-1, 1]. A pure function of time, so it looks the same at 20 or 120 fps. */
export const wander = (t: number, seed: number) => 0.5 * Math.sin(t * 1.0 + seed * 12.9) + 0.31 * Math.sin(t * 2.17 + seed * 4.1) + 0.19 * Math.sin(t * 3.71 + seed * 7.7);

const UP = new THREE.Vector3(0, 1, 0), O = new THREE.Vector3(), M = new THREE.Matrix4(), QR = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1);
/** Orientation looking along `dir`, with optional roll (radians, clockwise). */
export function lookAlong(dir: THREE.Vector3, out: THREE.Quaternion, roll = 0): THREE.Quaternion { M.lookAt(O, dir, UP); out.setFromRotationMatrix(M); if (roll) out.multiply(QR.setFromAxisAngle(Z, -roll)); return out; }
/** Unit direction for yaw (right of forward) and pitch, in a frame with +X forward, +Y up, +Z right. */
export const yawPitch = (yaw: number, pitch: number, out: THREE.Vector3) => out.set(Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch), Math.sin(yaw) * Math.cos(pitch));

export interface Limits { yaw0: number; yaw1: number; pitch0: number; pitch1: number }
/** Finger-locked looking with throw, soft walls and zoom. */
export class Look {
  yaw = 0; pitch = 0; fov = 60; /** smoothed values to draw with */ y = 0; p = 0; f = 60; private vy = 0; private vp = 0; private tf = 60;
  constructor(public fovMin = 35, public fovMax = 75) {}
  set(yaw: number, pitch: number, fov = this.tf) { this.goal = null; this.yaw = this.y = yaw; this.pitch = this.p = pitch; this.tf = this.f = this.fov = fov; this.vy = this.vp = 0; }
  private goal: { yaw: number; pitch: number } | null = null;
  /** Turn the head there gently; any touch takes over. */
  glide(yaw: number, pitch: number) { this.goal = { yaw, pitch }; this.vy = this.vp = 0; }
  aim(yaw: number, pitch: number) { this.goal = null; this.yaw = yaw; this.pitch = pitch; this.vy = this.vp = 0; }
  update(dt: number, inp: Input, l: Limits, gy = 0, gp = 0) {
    this.tf = clamp(this.tf / inp.zoom, this.fovMin, this.fovMax); this.f += (this.tf - this.f) * damp(13, dt); this.fov = this.f; const k = (this.f * RAD) / inp.height * 1.2, d = Math.max(dt, 1e-3);
    const wall = (v: number, a: number, b: number, dv: number) => { const o = v < a ? a - v : v > b ? v - b : 0; return o > 0 && (v < a) === dv < 0 ? dv * Math.max(0, 1 - o / 0.35) * 0.55 : dv; };
    if (inp.dragging || inp.keyX || inp.keyY) this.goal = null; else if (this.goal) { const g = this.goal, m = damp(3.4, dt); this.yaw += (g.yaw - this.yaw) * m; this.pitch += (g.pitch - this.pitch) * m; if (Math.abs(g.yaw - this.yaw) + Math.abs(g.pitch - this.pitch) < 0.002) this.goal = null; }
    if (inp.dragging) { const ay = wall(this.yaw, l.yaw0, l.yaw1, -inp.dx * k), ap = wall(this.pitch, l.pitch0, l.pitch1, inp.dy * k); this.yaw += ay; this.pitch += ap; const m = damp(18, dt); this.vy += (ay / d - this.vy) * m; this.vp += (ap / d - this.vp) * m; }
    else {
      if (inp.keyX || inp.keyY) { const m = damp(6, dt); this.vy += (inp.keyX * 1.1 - this.vy) * m; this.vp += (inp.keyY * 0.8 - this.vp) * m; }
      // Exact integral of an exponentially decaying throw, so the glide is as long at any frame rate.
      const c = 4.2, e = Math.exp(-c * dt); this.yaw += (this.vy * (1 - e)) / c; this.pitch += (this.vp * (1 - e)) / c; this.vy *= e; this.vp *= e;
      const b = damp(7, dt), cy = clamp(this.yaw, l.yaw0, l.yaw1), cp = clamp(this.pitch, l.pitch0, l.pitch1); if (cy !== this.yaw) { this.yaw += (cy - this.yaw) * b; this.vy *= 1 - b; } if (cp !== this.pitch) { this.pitch += (cp - this.pitch) * b; this.vp *= 1 - b; }
    }
    const s = damp(26, dt); this.y += (clamp(this.yaw + gy, l.yaw0 - 0.35, l.yaw1 + 0.35) - this.y) * s; this.p += (clamp(this.pitch + gp, Math.max(-1.5, l.pitch0 - 0.35), Math.min(1.5, l.pitch1 + 0.35)) - this.p) * s;
  }
}
/** Critically damped spring for a scalar, stable at any step. */
export class Spring {
  v = 0; constructor(public x = 0, public w = 6) {}
  to(target: number, dt: number): number { const w = this.w, d = this.x - target, e = Math.exp(-w * dt), n = (this.v + w * d) * dt; this.v = (this.v - w * n) * e; this.x = target + (d + n) * e; return this.x; }
  set(x: number) { this.x = x; this.v = 0; }
}
