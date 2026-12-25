import * as THREE from 'three';
import type { Coach, Ctx, RouteFeature, TrackFrame } from '../../core/contracts';
import { clamp, smooth } from '../../core/rng';
import { oppositeD, stationSpans } from '../../world/track/layout';
export { oppositeD };

/** Sizes from blender/lib/specs.py (metres). */
export const LHB = { pitch: 24, half: 11.77, side: 1.62, floor: 1.303, bay0: -8.1, bay: 1.8, sill: 0.78, doorX: 10.95, aisleZ: 0.69 };
export const LOCO = { pitch: 20.562, cabX: 7.95, eyeY: 2.78, seatZ: 0.52 };
const len = (c: Coach) => (c.kind === 'loco' ? LOCO.pitch : LHB.pitch);

const frame = {} as TrackFrame, vx = new THREE.Vector3(), vy = new THREE.Vector3(), vz = new THREE.Vector3();
export interface Pt { x: number; y: number; z: number }
/** Metres from the head of the train back to the centre of vehicle i. */
export function backTo(ctx: Ctx, i: number): number { const c = ctx.route.consist.coaches; let s = 0; for (let k = 0; k < i && k < c.length; k++) s += len(c[k]); return s + (c[i] ? len(c[i]) / 2 : 0); }
export const trainLength = (ctx: Ctx) => { let s = 0; for (const c of ctx.route.consist.coaches) s += len(c); return s; };
/** Body matrix of vehicle i in WORLD space. Uses the train system's moving body, or the bare track when that is not there yet. */
export function vehicleFrame(ctx: Ctx, i: number, out: THREE.Matrix4): THREE.Matrix4 {
  if (i < ctx.pose.coachCount) { ctx.pose.getCoachFrame(i, out); out.elements[12] += ctx.origin.x; out.elements[13] += ctx.origin.y; out.elements[14] += ctx.origin.z; return out; }
  const f = ctx.track.frameAt(ctx.visualS - backTo(ctx, i), frame), l = Math.hypot(1, f.grade); vx.set(f.tx / l, f.grade / l, f.tz / l); vz.set(f.rx, 0, f.rz); vy.crossVectors(vz, vx).normalize(); return out.makeBasis(vx, vy, vz).setPosition(f.x, f.y, f.z);
}

export interface StationSpot { code: string; name: string; s: number; side: -1 | 1; len: number; s0: number; s1: number; stop: number /* index in stops, -1 when passed */; /** platforms on both sides of our track */ walled: boolean }
let spotsFor: unknown = null, spots: StationSpot[] = [];
/** Every station on the line with its chainage and platform ends, in order. Same plan the track and station builders use. */
export function stationSpots(ctx: Ctx): StationSpot[] {
  if (spotsFor !== ctx.route) { spotsFor = ctx.route; spots = stationSpans(ctx.route).map((q) => ({ code: q.code, name: q.name, s: q.s, side: q.layout.ourSide, len: q.s1 - q.s0, s0: q.s0, s1: q.s1, stop: q.stop, walled: q.platforms.some((p) => Math.abs(p.dMax + 1.68) < 0.1) && q.platforms.some((p) => Math.abs(p.dMin - 1.68) < 0.1) })); } return spots;
}
/** w: 1 beside a station's platforms, easing to 0 outside. */
export function stationAt(ctx: Ctx, s: number): { w: number; at: StationSpot | null } { let w = 0, at: StationSpot | null = null; for (const q of stationSpots(ctx)) { if (s < q.s0 - 120 || s > q.s1 + 120) continue; const v = smooth(q.s0 - 100, q.s0 - 15, s) * (1 - smooth(q.s1 + 15, q.s1 + 100, s)); if (v > w) { w = v; at = q; } } return { w, at }; }
/** 1 between the portals, easing in over `lead` metres before them. */
export function featureAt(ctx: Ctx, type: RouteFeature['type'], s: number, lead: number): number { let w = 0; for (const f of ctx.route.features) if (f.type === type && s > f.s0 - lead && s < f.s1 + lead) w = Math.max(w, Math.min(smooth(f.s0 - lead, f.s0 - lead * 0.15, s), 1 - smooth(f.s1 + lead * 0.15, f.s1 + lead, s))); return w; }
export const nextFeature = (ctx: Ctx, type: RouteFeature['type'], s: number, ahead: number) => ctx.route.features.find((f) => f.type === type && f.s1 > s && f.s0 < s + ahead) ?? null;

/** Ground height in world metres; the track bed where terrain has no answer yet. */
export function ground(ctx: Ctx, x: number, z: number, s: number): number { const h = ctx.terrain.heightAt(x, z, s); return Number.isFinite(h) ? h : ctx.track.frameAt(s, frame).y - 1.2; }
/** Lowest camera height at (x,z) that clears the ground and still sees `t` over the terrain between them. */
export function clearHeight(ctx: Ctx, p: Pt, t: Pt, s: number, margin: number): number {
  let need = ground(ctx, p.x, p.z, s) + margin; const buried = ground(ctx, t.x, t.z, s) > t.y + 1; if (buried) return need;
  for (const k of [0.3, 0.5, 0.7, 0.86]) { const g = ground(ctx, t.x + (p.x - t.x) * k, t.z + (p.z - t.z) * k, s) + 0.9; if (g > t.y) need = Math.max(need, t.y + (g - t.y) / k); } return need;
}
export const clampS = (ctx: Ctx, s: number) => clamp(s, 5, ctx.track.length - 5);
