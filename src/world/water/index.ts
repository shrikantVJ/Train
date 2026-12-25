/**
 * Water, weather and particles. Shapes and levels come from the terrain (waterShape), so shores always meet the ground.
 * Draw calls: one per river or lake in range (at most BODIES), one for ponds, one for borrow pits, up to four for the air (rain, mist, smoke, insects).
 */
import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, hash2 } from '../../core/rng';
import { bodies, type WaterBody } from '../terrain';
import { createAir, type Air } from './air';
import { coverBody, lineDistance, Sheet, type Look } from './mesh';
import { Mirror } from './mirror';
import { buildPits, buildPonds } from './small';
import { createWaterMaterial, feed, type WaterMaterial } from './surface';
export { waterLevelAt } from './levels';

const BODIES = { low: 4, medium: 5, high: 7, ultra: 9 } as const, DETAIL = { low: 0.6, medium: 1, high: 1.35, ultra: 1.8 } as const;
interface Slot { body: WaterBody; mesh: THREE.Mesh | null; job: Generator<void> | null; used: number }
interface Small { mesh: THREE.Mesh | null; job: Generator<void, Sheet> | null; at: number; next: number }

function lookOf(w: WaterBody): Look {
  const name = w.feature?.name ?? '', big = w.radius > 1500, river = w.kind === 'river', h = hash2(Math.round(w.s0), 3), o = { x: 0, z: 0, half: 0 }; let fx = 0, fz = 0;
  if (w.centre) { const p = w.centre(0, o), x = p.x, z = p.z, q = w.centre(12, o), l = Math.hypot(q.x - x, q.z - z) || 1, k = h > 0.5 ? 0.5 : -0.5; fx = ((q.x - x) / l) * k; fz = ((q.z - z) / l) * k; }
  const creek = /creek/i.test(name); return { tone: creek ? 0.1 : w.dry ? 0.62 : river ? 0.45 : big ? 0.8 : 0.4 + 0.3 * h, weed: river ? (/Mutha|Mula|Waldhuni/.test(name) ? 0.55 : 0) : big ? 0.12 : 0.3 + 0.5 * h, bank: w.dry ? 1.1 : river ? 7 : 8, flowX: fx, flowZ: fz };
}

class Water implements System {
  readonly name = 'water'; private mat!: WaterMaterial; private slots = new Map<WaterBody, Slot>(); private all: WaterBody[] = []; private ponds: Small = { mesh: null, job: null, at: NaN, next: NaN }; private pits: Small = { mesh: null, job: null, at: NaN, next: NaN }; private air!: Air; private mirror: Mirror | null = null; private frame = 0; private last = 0; private at = 1e12; private fallback = new THREE.CubeTexture();

  async init(ctx: Ctx) {
    this.all = bodies(ctx.route, ctx.track); this.mat = createWaterMaterial(ctx); const u = this.mat.u; u.tEnv.value = ctx.env.envMap ?? this.fallback;
    const load = async (id: string) => ctx.assets.texture(id, { repeat: true }).catch(() => flat(id === 'water_n')); [u.tWave.value, u.tNoise.value] = await Promise.all([load('water_n'), load('noise_rgba')]); for (const t of [u.tWave.value, u.tNoise.value]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = ctx.quality.anisotropy; t.needsUpdate = true; }
    this.air = createAir(ctx, u.tNoise.value); this.mirror = new Mirror(); this.pick(ctx); for (const s of this.slots.values()) if (s.job) while (!s.job.next().done); this.small(ctx, 1e9); feed(this.mat, ctx);
  }
  private make(ctx: Ctx, g: THREE.BufferGeometry, x: number, y: number, z: number) { const m = new THREE.Mesh(g, this.mat); m.name = 'water'; m.renderOrder = -5; m.userData.world = { x, y, z }; m.position.set(x - ctx.origin.x, y - ctx.origin.y, z - ctx.origin.z); ctx.scene.add(m); return m; }
  private *build(ctx: Ctx, s: Slot): Generator<void> { const w = s.body, sheet = new Sheet(w.x, w.level, w.z), far = ctx.quality.terrainRange * 1.7 + 400; yield* coverBody(w, sheet, lookOf(w), lineDistance(ctx.track, w.s0, w.s1, Math.min(w.radius, 5200)), DETAIL[ctx.quality.tier], far); const g = sheet.geometry(); if (g) s.mesh = this.make(ctx, g, w.x, w.level, w.z); }
  /** Rivers and lakes worth having now: nearest first. */
  private pick(ctx: Ctx) {
    const s = ctx.visualS, reach = Math.min(ctx.quality.terrainRange * 1.5, 7000), near = this.all.map((w) => ({ w, d: Math.max(w.s0 - s, 0, s - w.s1) })).filter((q) => q.d < reach).sort((a, b) => a.d - b.d).slice(0, BODIES[ctx.quality.tier]);
    for (const { w } of near) { let q = this.slots.get(w); if (!q) { q = { body: w, mesh: null, job: null, used: 0 }; q.job = this.build(ctx, q); this.slots.set(w, q); } q.used = this.frame; }
    for (const [w, q] of this.slots) { const on = near.some((n) => n.w === w); if (q.mesh) q.mesh.visible = on; if (!on && this.frame - q.used > 900) { q.mesh?.removeFromParent(); q.mesh?.geometry.dispose(); this.slots.delete(w); } }
  }
  private step(ctx: Ctx, q: Small, end: number) { if (!q.job) return; let r = q.job.next(); while (!r.done && performance.now() < end) r = q.job.next(); if (!r.done) return; q.job = null; q.at = q.next; const old = q.mesh, g = r.value.geometry(); q.mesh = g ? this.make(ctx, g, r.value.x, r.value.y, r.value.z) : null; old?.removeFromParent(); old?.geometry.dispose(); }
  private small(ctx: Ctx, budget: number) {
    const s = ctx.visualS, end = performance.now() + budget, R = Math.min(ctx.quality.terrainRange, 4000), a = Math.round(s / 800) * 800, b = Math.round(s / 400) * 400, half = ctx.quality.tier === 'low' ? 500 : 900;
    if (a !== this.ponds.next) { this.ponds.next = a; this.ponds.job = buildPonds(ctx, Math.min(a, ctx.track.length), R + 500); } if (b !== this.pits.next) { this.pits.next = b; this.pits.job = buildPits(ctx, b - half, b + half); } this.step(ctx, this.pits, end); if (performance.now() < end) this.step(ctx, this.ponds, end);
  }
  update(ctx: Ctx) {
    this.frame++; if (this.frame % 20 === 1 || Math.abs(ctx.visualS - this.at) > 300) { this.at = ctx.visualS; this.pick(ctx); } /* building time follows the clock, so slow phones are not left with an empty river bed; water beside the train may take more */ const now = performance.now(), gap = Math.min(900, now - this.last), by = [...this.slots.values()].some((q) => q.job && !q.mesh && q.body.s0 - 900 < ctx.visualS && q.body.s1 + 900 > ctx.visualS); this.last = now; const end = now + clamp(gap * (by ? 0.35 : 0.1), by ? 6 : 1.6, by ? 200 : 60); for (const q of this.slots.values()) if (q.job) { while (performance.now() < end) if (q.job.next().done) { q.job = null; break; } if (performance.now() >= end) break; } this.small(ctx, Math.max(0.2, end - performance.now()));
    const hide = ctx.env.inTunnel > 0.97 && ctx.cameraInside; for (const m of [this.ponds.mesh, this.pits.mesh]) if (m) m.visible = !hide; feed(this.mat, ctx); this.air.update(ctx); this.mirror?.update(ctx, this.mat, this.slots.values());
  }
  setQuality(ctx: Ctx) { this.mat.defines.TIER = { low: 0, medium: 1, high: 2, ultra: 3 }[ctx.quality.tier]; this.mat.needsUpdate = true; for (const q of this.slots.values()) { q.mesh?.removeFromParent(); q.mesh?.geometry.dispose(); } this.slots.clear(); this.pick(ctx); this.air.setQuality(ctx); }
  dispose() { for (const q of this.slots.values()) q.mesh?.geometry.dispose(); this.ponds.mesh?.geometry.dispose(); this.pits.mesh?.geometry.dispose(); this.mat?.dispose(); this.air?.dispose(); this.mirror?.dispose(); }
}
const flat = (normal: boolean) => { const t = new THREE.DataTexture(new Uint8Array(normal ? [128, 128, 255, 255] : [128, 128, 128, 128]), 1, 1); t.needsUpdate = true; return t; };
export function createWaterSystem(): System { return new Water(); }
