import { clamp, damp, hash2, noise2 } from '../../core/rng';

/** Rail joints every 13 m (three-rail panels are welded, so only some of them knock). Shared with anything that wants to be in step. */
export const JOINT_PITCH = 13;
/** How hard the joint at index j knocks, 0..1: most are welded and silent, a few are loose. */
export const jointStrength = (j: number): number => { const h = hash2(j, 771); return j % 3 === 0 ? 0.45 + 0.55 * h : h > 0.9 ? 0.7 : 0.08; };

const N = 7; // heave, pitch, roll, sway, yaw, surge, filtered acceleration
/** Natural frequency (rad/s) and damping ratio per mode. Soft secondary suspension: slow roll and sway, livelier heave. */
const W = [7.1, 8.4, 4.6, 5.4, 6.2, 8.2], Z = [0.2, 0.24, 0.2, 0.2, 0.26, 0.24];

/**
 * Suspension of every vehicle in one train. The rails have a fixed, repeatable unevenness (a function of chainage), so each coach
 * meets the same dip a moment after the one before it and the whole train ripples the way a real one does.
 */
export class TrainMotion {
  readonly x: Float64Array; /** side gust on each vehicle from a train going by, -1..1, positive pushes left */ readonly gust: Float64Array; private v: Float64Array; private j: Int32Array; private acc: Float64Array; private last = NaN;
  constructor(readonly count: number, private seed = 0) { this.x = new Float64Array(count * N); this.gust = new Float64Array(count); this.v = new Float64Array(count * N); this.j = new Int32Array(count * 4); this.acc = new Float64Array(count); }
  reset(): void { this.x.fill(0); this.v.fill(0); this.acc.fill(0); this.last = NaN; }

  /** sb: distance along the line of the front and rear bogie of vehicle i. */
  step(dt: number, head: number, dir: 1 | -1, speed: number, accel: number, bogies: Float64Array, axle: Float64Array, curv: Float64Array): void {
    const jump = Math.abs(head - this.last) > 60 || Number.isNaN(this.last); this.last = head; if (dt <= 0) return;
    const sub = Math.min(6, Math.max(1, Math.ceil(dt / 0.017))), h = dt / sub, k = clamp(speed / 30, 0, 1.25), rough = k * (0.55 + 0.45 * k), se = this.seed;
    let lead = accel;
    for (let i = 0; i < this.count; i++) {
      const o = i * N, sf = bogies[i * 2], sr = bogies[i * 2 + 1], x = this.x, v = this.v;
      // Couplers pass a jerk along the train one vehicle at a time.
      this.acc[i] += (lead - this.acc[i]) * damp(9, dt); lead = this.acc[i]; const a = lead;
      const vert = (s: number) => 0.0125 * noise2(s / 9.3, 11 + se) + 0.006 * noise2(s / 3.1, 23 + se), lat = (s: number) => 0.013 * noise2(s / 17, 41 + se) + 0.005 * noise2(s / 5.3, 57 + se), cross = (s: number) => 0.0075 * noise2(s / 12, 71 + se);
      // Hunting: a real wheelset weaves with a wavelength near 14 m; it wakes up above about 70 km/h.
      const hunt = clamp((speed - 17) / 14, 0, 1.2) * 0.0055 * (0.5 + 0.5 * noise2(sf / 260, 5 + i));
      const vf = vert(sf), vr = vert(sr), lf = lat(sf) + hunt * Math.sin(sf * 0.44 + i), lr = lat(sr) + hunt * Math.sin(sr * 0.44 + i + 0.9);
      const lean = clamp(curv[i] * dir * speed * speed / 9.81 * 0.5, -0.02, 0.02);
      const t0 = (vf + vr) * 0.5 * rough, t1 = ((vf - vr) / axle[i]) * rough * 0.9 + clamp(a, -1, 1) * 0.0018, t2 = lean + (cross(sf) + cross(sr)) * 0.75 * rough, t3 = (lf + lr) * 0.5 * rough - curv[i] * dir * speed * speed * 0.004, t4 = ((lf - lr) / axle[i]) * rough, t5 = clamp(-a, -1.2, 1.2) * 0.035;
      // Joint knocks: a sharp push when a bogie crosses a loose joint.
      for (let b = 0; b < 2; b++) { const c = Math.floor(bogies[i * 2 + b] / JOINT_PITCH), q = i * 4 + b; if (!jump && c !== this.j[q] && speed > 1) { const p = jointStrength(c) * Math.min(1, speed / 14) * 0.022; v[o] -= p; v[o + 1] -= (b ? -1 : 1) * p * 0.11; v[o + 2] += (hash2(c, 9) - 0.5) * p * 0.5; } this.j[q] = c; }
      const w0 = this.gust[i], T = [t0, t1, t2 - w0 * 0.007, t3 - w0 * 0.016, t4, t5]; if (jump) { for (let m = 0; m < 6; m++) { x[o + m] = m === 2 ? lean : 0; v[o + m] = 0; } continue; }
      for (let n = 0; n < sub; n++) for (let m = 0; m < 6; m++) { const w = W[m]; v[o + m] += ((T[m] - x[o + m]) * w * w - 2 * Z[m] * w * v[o + m]) * h; x[o + m] += v[o + m] * h; }
    }
  }
}

/** Geometry of one vehicle type along the track. */
export interface VehicleDims { length: number; pivot: number; height: number; width: number; floor: number }
