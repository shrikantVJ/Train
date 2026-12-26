import * as THREE from 'three';
import type { Coach, Ctx, RouteFeature, TrackFrame } from '../../core/contracts';
import { clamp, smooth } from '../../core/rng';
import { builtAt } from '../../world/settlement/occupied';
import { planStation, photoSpot } from '../../world/station/plan';
import { bridgesOf, oppositeD, stationSpans, tunnelsOf } from '../../world/track/layout';
import { dimsOf } from '../../world/train/consist';
export { oppositeD, builtAt };

/** Sizes from blender/lib/specs.py (metres). */
export const LHB = { pitch: 24, half: 11.77, side: 1.62, floor: 1.303, bay0: -8.1, bay: 1.8, sill: 0.78, doorX: 10.95, aisleZ: 0.69 };
/** Half a body length with its gangway, for telling inside from outside. */
export const bodyHalf = (ctx: Ctx, i: number) => { const c = ctx.route.consist.coaches[i]; return c ? dimsOf(c).length / 2 : 12; };
/** Middle of the vestibule door and the driver's eye differ by make. */
export const doorXOf = (c?: Coach) => (c?.asset.startsWith('icf_') ? 9.97 : LHB.doorX);
export const cabOf = (c?: Coach) => (c?.asset.startsWith('emu_') ? { x: 9.45, y: 2.62 } : c?.asset === 'wap5' ? { x: 6.75, y: LOCO.eyeY } : c?.asset === 'wdp4d' ? { x: 8.28, y: 3.06 } : { x: LOCO.cabX, y: LOCO.eyeY });
export const LOCO = { pitch: 20.562, cabX: 7.95, eyeY: 2.78, seatZ: 0.52 };
/** Coupler to coupler: LHB 24.0 m, ICF 22.3 m, suburban 21.3 m, engines their own. */
const len = (c: Coach) => dimsOf(c).length;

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

export interface StationSpot { code: string; name: string; s: number; side: -1 | 1; len: number; s0: number; s1: number; stop: number /* index in stops, -1 when passed */; /** platforms on both sides of our track */ walled: boolean; /** where a photographer finds room: chainage and metres in from the platform edge */ photo: { s: number; q: number } }
let spotsFor: unknown = null, spots: StationSpot[] = [];
/** Every station on the line with its chainage and platform ends, in order. Same plan the track and station builders use. */
export function stationSpots(ctx: Ctx): StationSpot[] {
  if (spotsFor !== ctx.route) { spotsFor = ctx.route; spots = stationSpans(ctx.route).map((q) => ({ code: q.code, name: q.name, s: q.s, side: q.layout.ourSide, len: q.s1 - q.s0, s0: q.s0, s1: q.s1, stop: q.stop, walled: q.platforms.some((p) => Math.abs(p.dMax + 1.68) < 0.1) && q.platforms.some((p) => Math.abs(p.dMin - 1.68) < 0.1), photo: photoSpot(planStation(q)) })); } return spots;
}
/** w: 1 beside a station's platforms, easing to 0 outside. */
export function stationAt(ctx: Ctx, s: number): { w: number; at: StationSpot | null } { let w = 0, at: StationSpot | null = null; for (const q of stationSpots(ctx)) { if (s < q.s0 - 120 || s > q.s1 + 120) continue; const v = smooth(q.s0 - 100, q.s0 - 15, s) * (1 - smooth(q.s1 + 15, q.s1 + 100, s)); if (v > w) { w = v; at = q; } } return { w, at }; }
/** 1 between the portals, easing in over `lead` metres before them. */
export function featureAt(ctx: Ctx, type: RouteFeature['type'], s: number, lead: number): number { let w = 0; for (const f of ctx.route.features) if (f.type === type && s > f.s0 - lead && s < f.s1 + lead) w = Math.max(w, Math.min(smooth(f.s0 - lead, f.s0 - lead * 0.15, s), 1 - smooth(f.s1 + lead * 0.15, f.s1 + lead, s))); return w; }
export const nextFeature = (ctx: Ctx, type: RouteFeature['type'], s: number, ahead: number) => ctx.route.features.find((f) => f.type === type && f.s1 > s && f.s0 < s + ahead) ?? null;

/** Ground height in world metres; the track bed where terrain has no answer yet. */
export function ground(ctx: Ctx, x: number, z: number, s: number): number { const h = ctx.terrain.heightAt(x, z, s); return Number.isFinite(h) ? h : ctx.track.frameAt(s, frame).y - 1.2; }
/** Top of whatever stands here, land or roof. */
export const solid = (ctx: Ctx, x: number, z: number, s: number) => ground(ctx, x, z, s) + builtAt(x, z, 1);
const S_FAR = [0.12, 0.24, 0.36, 0.48, 0.6, 0.72, 0.84, 0.94];
/** The drawn land is a mesh that grows coarser away from the line, so a sight line keeps more air above it out there. */
const air = (d: number) => 0.9 + 3.4 * smooth(60, 420, d);
/** Lowest camera height at (x,z) that clears ground and houses and still sees `t` over the land and roofs between them. */
export function clearHeight(ctx: Ctx, p: Pt, t: Pt, s: number, margin: number): number {
  const D = Math.hypot(p.x - t.x, p.z - t.z), b = builtAt(p.x, p.z, 2), g0 = ground(ctx, p.x, p.z, s); let need = g0 + Math.max(margin, b ? b + 1.6 : 0) + (air(D) - 0.9); const buried = ground(ctx, t.x, t.z, s) > t.y + 1; if (buried) return need;
  for (const k of S_FAR) { const x = t.x + (p.x - t.x) * k, z = t.z + (p.z - t.z) * k, d = D * k, h = d > 7 ? builtAt(x, z, 0.5) : 0, g = ground(ctx, x, z, s) + (h ? h + 0.6 : air(d)); if (g > t.y) need = Math.max(need, t.y + (g - t.y) / k); } return need;
}
/** How far out from the line (metres, on one side, at height h over the rail) a camera may stand between s0 and s1 before a wall is in the way. */
export function freeSide(ctx: Ctx, s0: number, s1: number, side: -1 | 1, want: number, h: number): number {
  let free = want; for (let s = s0; s <= s1; s += 4) for (let d = 7; d < free + 2; d += 2) { ctx.track.at(clampS(ctx, s), side * d, 0, Q); const b = builtAt(Q.x, Q.z, 1.2); if (b && ground(ctx, Q.x, Q.z, s) + b > Q.y + h - 0.8) { free = Math.max(6, d - 2.6); break; } } return free;
}
const Q: Pt = { x: 0, y: 0, z: 0 };
/** Where to look while the train is inside a hill: the mouth it is still entering, else the one it will come out of. null in the open. */
export function portalFor(ctx: Ctx, s: number, L: number): number | null { for (const f of tunnelsOf(ctx.route)) if (s > f.s0 - 2 && s < f.s1 + 2) return ctx.visualS > f.s1 + 25 ? f.s1 + 12 : ctx.visualS - L < f.s0 - 25 ? f.s0 - 12 : f.s1 + 12; return null; }
/** 1 beside a through truss, whose steel stands 7 m over the rails right next to the train. */
export function trussAt(ctx: Ctx, s: number, lead: number): number { let w = 0; for (const b of bridgesOf(ctx.route)) if (b.kind === 'truss' && s > b.s0 - lead && s < b.s1 + lead) w = Math.max(w, Math.min(smooth(b.s0 - lead, b.s0 - lead * 0.1, s), 1 - smooth(b.s1 + lead * 0.1, b.s1 + lead, s))); return w; }
export const clampS = (ctx: Ctx, s: number) => clamp(s, 5, ctx.track.length - 5);
