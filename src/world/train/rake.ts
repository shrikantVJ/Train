import * as THREE from 'three';
import type { Coach, Consist, Ctx, TrackFrame } from '../../core/contracts';
import { clamp, damp, hash2, noise2, smooth } from '../../core/rng';
import { bogieOf, dimsOf, hasCab, hasPanto, isSet, isUnit, wheelRadius } from './consist';
import { TrainMotion, type VehicleDims } from './motion';
import type { RigState } from './pool';

const F: TrackFrame = {} as TrackFrame, G: TrackFrame = {} as TrackFrame, A = new THREE.Vector3(), B = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), L = new THREE.Matrix4(), R = new THREE.Matrix4(), E = new THREE.Euler(), MID = new THREE.Vector3();
const basis = (out: THREE.Matrix4, p: THREE.Vector3, dir: THREE.Vector3) => { X.copy(dir).normalize(); Z.set(-X.z, 0, X.x).normalize(); Y.crossVectors(Z, X); return out.makeBasis(X, Y, Z).setPosition(p); };
const WARM = new THREE.Color(1.0, 0.86, 0.66), COOL = new THREE.Color(0.86, 0.95, 1.0), BLUE = new THREE.Color(0.02, 0.045, 0.16);

export interface Vehicle {
  coach: Coach; dims: VehicleDims; /** the rear cab of a multiple unit looks back down the line */ turned: boolean; seed: number; offset: number; radius: number; bogie: string;
  /** on the rails, no suspension */ track: THREE.Matrix4; /** body with suspension */ body: THREE.Matrix4; b0: THREE.Matrix4; b1: THREE.Matrix4;
  lamp: THREE.Color; spill: THREE.Color; rig: RigState; s: number; dist: number; lod: number; visible: boolean; cell: number; doors: Float32Array; doorV: Float32Array; ends: number[]; lampLevel: number; lampOn: boolean;
}

/** One whole train on the line: where every vehicle and bogie is, how it moves on its springs, which lights and doors are on. */
export class Rake {
  readonly v: Vehicle[] = []; readonly motion: TrainMotion; readonly length: number; head = 0; speed = 0; private bog: Float64Array; private axle: Float64Array; private curv: Float64Array; private odo = 0; private lastHead = NaN;
  constructor(readonly consist: Consist, readonly d: number, readonly dir: 1 | -1, seed: number, cell: (label: string) => number) {
    let off = 0; consist.coaches.forEach((coach, i) => { const dims = dimsOf(coach); this.v.push({ coach, dims, turned: i > 0 && i === consist.coaches.length - 1 && hasCab(coach.asset), seed: hash2(i * 7 + 3, seed), offset: off + dims.length / 2, radius: wheelRadius(coach), bogie: bogieOf(coach), track: new THREE.Matrix4(), body: new THREE.Matrix4(), b0: new THREE.Matrix4(), b1: new THREE.Matrix4(), lamp: new THREE.Color(0, 0, 0), spill: new THREE.Color(0, 0, 0), rig: { last: i === consist.coaches.length - 1, spin: 0, doors: [0, 0, 0, 0], panto: hasPanto(coach.asset) ? 1 : 0, pantoY: 5.6 }, s: 0, dist: 1e9, lod: 2, visible: false, cell: cell(coach.label), doors: new Float32Array(4), doorV: new Float32Array(4), ends: [0, 0, 0, 0], lampLevel: 0, lampOn: true }); off += dims.length; });
    this.length = off; const n = this.v.length; this.motion = new TrainMotion(n, seed * 13); this.bog = new Float64Array(n * 2); this.axle = Float64Array.from(this.v, (q) => q.dims.pivot * 2); this.curv = new Float64Array(n);
  }
  /** Place everything for a head position. Exact on curves: each body hangs between its two bogie pivots. */
  place(ctx: Ctx, head: number, speed: number, accel: number): void {
    const { track, origin: o, dt } = ctx, dir = this.dir, d = this.d; if (!Number.isNaN(this.lastHead)) { const m = (head - this.lastHead) * dir; if (Math.abs(m) < 60) this.odo += m; } this.lastHead = this.head = head; this.speed = speed;
    for (let i = 0; i < this.v.length; i++) { const v = this.v[i], sc = head - dir * v.offset; v.s = sc; this.bog[i * 2] = sc + dir * v.dims.pivot; this.bog[i * 2 + 1] = sc - dir * v.dims.pivot; this.curv[i] = track.frameAt(sc, F).curvature; }
    this.motion.step(dt, head, dir, speed, accel, this.bog, this.axle, this.curv); const x = this.motion.x;
    for (let i = 0; i < this.v.length; i++) {
      const v = this.v[i], q = i * 7; track.frameAt(this.bog[i * 2], F); track.frameAt(this.bog[i * 2 + 1], G); A.set(F.x + F.rx * d - o.x, F.y - o.y, F.z + F.rz * d - o.z); B.set(G.x + G.rx * d - o.x, G.y - o.y, G.z + G.rz * d - o.z);
      X.subVectors(A, B); MID.addVectors(A, B).multiplyScalar(0.5); basis(v.track, MID, X);
      const wob = clamp(speed / 30, 0, 1.2), b0 = this.bog[i * 2], b1 = this.bog[i * 2 + 1], knock = 0.0035 * wob, hunt = 0.0022 * clamp((speed - 15) / 14, 0, 1.2);
      A.y += knock * noise2(b0 / 2.7, 11); B.y += knock * noise2(b1 / 2.7, 11); basis(v.b0, A, X.set(F.tx * dir, F.grade * dir, F.tz * dir)); basis(v.b1, B, X.set(G.tx * dir, G.grade * dir, G.tz * dir));
      const surge = x[q + 5]; v.b0.multiply(L.makeRotationY(hunt * Math.sin(b0 * 0.44 + i)).setPosition(surge, 0, 0)); v.b1.multiply(L.makeRotationY(hunt * Math.sin(b1 * 0.44 + i + 1)).setPosition(surge, 0, 0));
      E.set(x[q + 2], -x[q + 4], x[q + 1], 'YXZ'); L.makeRotationFromEuler(E).setPosition(surge, x[q] + 0.62, x[q + 3]); R.makeTranslation(0, -0.62, 0); v.body.copy(v.track).multiply(L).multiply(R); v.rig.spin = -((this.odo / v.radius) % (Math.PI * 2));
    }
  }
  /** Coach lights, night lamps after 22:00, doors. dark: how much the lamps matter now, 0..1. */
  service(ctx: Ctx, dark: number, doorsOpen: boolean, platformSide: number): void {
    const { dt, env, time } = ctx, h = env.hourLocal, sleep = smooth(21.6, 22.6, h) + (1 - smooth(4.6, 5.6, h)), k = damp(3.5, dt || 1);
    for (let i = 0; i < this.v.length; i++) {
      const v = this.v[i], unit = isUnit(v.coach.asset), c = unit ? 'emu' : v.coach.kind, berths = c === 'sleeper' || c === 'ac3' || c === 'ac2' || c === 'ac1'; const asleep = berths ? clamp(sleep - v.seed * 0.12, 0, 1) * (v.seed > 0.86 ? 0.45 : 1) : 0; let lit = c === 'loco' ? 0.03 : c === 'eog' ? 0.4 : v.coach.asset.startsWith('wagon') ? 0 : 0.86 + 0.1 * v.seed; if (!v.lampOn) lit = 0.02;
      v.lampLevel += (lit * dark - v.lampLevel) * k; const f = v.lampLevel * (v.seed > 0.93 ? 0.96 + 0.04 * Math.sin(time * 41) : 1), base = c === 'sleeper' || c === 'general' ? WARM : COOL; v.lamp.copy(base).multiplyScalar(f * (1 - 0.94 * asleep)); if (asleep > 0.01) v.lamp.add(COL.copy(BLUE).multiplyScalar(asleep * v.lampLevel * 1.4)); v.spill.copy(v.lamp).multiplyScalar(c === 'ac3' || c === 'ac2' || c === 'chair' ? 0.4 : c === 'eog' || c === 'loco' || v.coach.asset.startsWith('wagon') ? 0 : 1);
      // Doors: AC and power cars open only at a halt; people ride with sleeper and general doors hooked back on warm runs.
      const free = (c === 'sleeper' || c === 'general') && !v.coach.asset.startsWith('wagon'); for (let j = 0; j < 4; j++) { const side = j % 2 === 0 ? -1 : 1, r = hash2(i * 4 + j, 991); let t = 0; if (c !== 'loco' && c !== 'eog') { if (doorsOpen && (platformSide === 0 || side === platformSide) && (free || r > 0.3 || isSet(v.coach.asset))) t = 1; else if (free && r > 0.66) t = 0.9 + 0.08 * Math.sin(time * 1.7 + i) * clamp(this.speed / 25, 0, 1); }
        v.doorV[j] += ((t - v.doors[j]) * 22 - 7.5 * v.doorV[j]) * Math.min(dt, 0.04); v.doors[j] = clamp(v.doors[j] + v.doorV[j] * Math.min(dt, 0.04), 0, 1.03); if (dt === 0) v.doors[j] = t; v.rig.doors[j] = v.doors[j]; }
    }
  }
}
const COL = new THREE.Color();
