import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, smooth } from '../../core/rng';
import { riding, turn } from '../../assets/turn';
import { stationSpans, type StationSpan } from '../track/layout';
import { buildStation, createStation, type Station } from './build';
import { createMats } from './mats';
import { createParts, fileOf, KIT, PEOPLE, STALLS } from './parts';
import { createExtras, type Extras } from './extras';
import { sayLamps } from './lamps';
import { loadRakes } from './rakes';
import { Crowd } from './crowd';
import { Batches, PartPool, preparePools } from './pool';
import type { LedState } from './signs';

const AHEAD = 2600, BEHIND = 1300, KEEP = 700;
const hhmm = (m: number) => { const q = ((Math.round(m) % 1440) + 1440) % 1440; return `${String(Math.floor(q / 60)).padStart(2, '0')}:${String(q % 60).padStart(2, '0')}`; };
/** Share of the crowd on the platform by hour: busiest in the evening, a few sleepers at 3 am. */
const crowd = (h: number) => 0.16 + 0.84 * Math.max(smooth(4.5, 8, h) * (1 - 0.35 * smooth(11, 14, h) + 0.35 * smooth(15.5, 17.5, h)) * (1 - smooth(20.5, 24, h)), 0.35 * (1 - smooth(0, 2, h)));

export const stepMs: number[] = [];
/** Stations: streamed around the train, built in small time slices, drawn with shared instancing pools. */
export function createStationSystem(): System {
  const live = new Map<StationSpan, Station>(), jobs: { st: Station; it: Generator<void> }[] = [], pools = new Map<string, PartPool>(), root = new THREE.Group(); root.name = 'station_parts'; let spans: StationSpan[] = [], tiled: ReturnType<typeof createMats>, parts: ReturnType<typeof createParts>, kitReady = false, last = NaN, atStop = -1, approached = -1, frame = 0;
  const cam = new THREE.Vector3(), camQ = new THREE.Quaternion(), prevP = new THREE.Vector3(1e9, 0, 0), prevQ = new THREE.Quaternion(), fr = new THREE.Frustum(), pm = new THREE.Matrix4(), local = new THREE.Vector3(), anchor = { x: 0, y: 0, z: 0 }; let anchorKey: Station | null = null, dirty = true;
  let batches = new Batches(root), folk: Crowd | null = null, extras: Extras | null = null;

  function openSpan(ctx: Ctx, sp: StationSpan) { const stop = sp.stop >= 0 ? ctx.route.stops[sp.stop] : undefined, st = createStation(ctx, sp, stop?.platform); live.set(sp, st); ctx.scene.add(st.group); place(ctx, st.group); jobs.push({ st, it: buildStation(ctx, st, tiled, parts) }); }
  const place = (ctx: Ctx, g: THREE.Object3D) => { const w = g.userData.world as { x: number; y: number; z: number }, o = ctx.origin; g.position.set(w.x - o.x, w.y - o.y, w.z - o.z); };
  function stream(ctx: Ctx) {
    const s = ctx.visualS; for (const sp of spans) { const d = sp.s0 - s, e = s - sp.s1; if (!live.has(sp) && d < AHEAD && e < BEHIND) openSpan(ctx, sp); else if (live.has(sp) && (d > AHEAD + KEEP || e > BEHIND + KEEP)) { const st = live.get(sp)!; live.delete(sp); st.dispose(); const i = jobs.findIndex((j) => j.st === st); if (i >= 0) jobs.splice(i, 1); dirty = true; } }
    jobs.sort((a, b) => Math.abs(a.st.plan.mid - s) - Math.abs(b.st.plan.mid - s));
  }
  function work(ctx: Ctx, ms: number) { const t0 = performance.now(); while (jobs.length && performance.now() - t0 < ms) { const t1 = performance.now(), r = jobs[0].it.next(); dirty = true; stepMs.push(performance.now() - t1); if (r.done) { jobs.shift(); } else if (!jobs[0].st.led && jobs[0].st.pool.list.size && performance.now() - t0 > ms * 0.5) break; } }
  function pump(ctx: Ctx) {
    const q = ctx.quality, groups = [...live.values()]; if (!groups.length) { root.visible = false; sayLamps(ctx, null, 0); return; } root.visible = true; const near = groups.reduce((a, b) => (Math.abs(a.plan.mid - ctx.visualS) < Math.abs(b.plan.mid - ctx.visualS) ? a : b)); if (near !== anchorKey) { anchorKey = near; Object.assign(anchor, near.group.userData.world); root.userData.world = { ...anchor }; dirty = true; } place(ctx, root);
    ctx.camera.updateMatrixWorld(); ctx.camera.getWorldPosition(cam); ctx.camera.getWorldQuaternion(camQ); const moved = dirty || cam.distanceToSquared(prevP) > 1 || camQ.angleTo(prevQ) > 0.03 || frame % 40 === 0; local.copy(cam).sub(root.position); pm.multiplyMatrices(ctx.camera.projectionMatrix, ctx.camera.matrixWorldInverse).multiply(root.matrixWorld.makeTranslation(root.position)); fr.setFromProjectionMatrix(pm); const side = fr.planes.slice(0, 4);
    // A long lens brings far things close, so detail follows the size on screen, not the metres.
    const names = new Set<string>(); for (const g of groups) for (const k of g.pool.list.keys()) if (!parts.isFolk(k)) names.add(k); const low = q.tier === 'low', phone = low || q.tier === 'medium', lens = Math.min(2, Math.max(0.8, 0.6 / Math.tan((ctx.camera.fov * Math.PI) / 360))), T = low ? 0.55 : 1, people = Math.min(1, crowd(ctx.env.hourLocal) * T), far = low ? 420 : phone ? 560 : 1500, pg = groups.map((g) => g.pool), r0 = q.lod0Range * (phone ? 0.5 : 1) * lens, r1 = q.lod1Range * (phone ? 0.5 : 1) * lens;
    let fresh = 0, held = false; if (moved) batches.begin(); for (const k of names) { const anim = k === 'fan_blades'; if (!moved && !anim) continue; let p = pools.get(k); if (!p && riding() && ++fresh > 2) { held = true; continue; } /* new parts join a few a picture */ if (!p) { const src = parts.get(k); if (!src) continue; pools.set(k, (p = new PartPool(src, root, batches, q.shadows))); } const big = /^(roof|fob|plat)/.test(k), near = phone && big ? (/^plat_edge/.test(k) ? 3.2 : /^roof/.test(k) ? 1.35 : 2) : /^rake/.test(k) ? 2.6 : /stall|counter|cart|_atm/.test(k) ? 2.2 : 1; p.fill(pg, anchor, local, side, { lod0: r0 * (big ? 0.3 : 0.4) * near * (/^(stn_|_build)/.test(k) ? 3 : 1), lod1: r1 * (big ? 0.42 : 0.5) * (/^(stn_|_build)/.test(k) ? 4 : 1), far: (k === 'fan_blades' ? 45 : k.length > 9 || /roof|fob|stn|lamp|name|_build|rake/.test(k) ? far : Math.min(far, phone ? 150 : 420)) * (big ? 1 : Math.sqrt(lens)), keep: 1 }, ctx.time); }
    if (moved) batches.end(); for (const [k, p] of pools) if (p.instanced && !names.has(k)) p.fill([], anchor, local, side, { lod0: 1, lod1: 1, far: 1, keep: 0 }, 0);
    folk?.fill(pg, anchor, local, side, { near: (low ? 0 : phone ? 5.5 : 22) * lens, mid: (low ? 9 : phone ? 24 : 80) * lens, far: Math.min(330, far * 0.62), keep: people, maxNear: low ? 16 : phone ? 44 : 160 }, ctx.time); extras?.update(ctx, groups, anchor, near, local); if (moved) { prevP.copy(cam); prevQ.copy(camQ); dirty = held; }
  }
  function board(ctx: Ctx, st: Station) {
    if (!st.led) return; const R = ctx.route, sp = st.span, e = ctx.env, first = R.stops[0], end = R.stops[R.stops.length - 1], stop = sp.stop >= 0 ? R.stops[sp.stop] : null, page = Math.floor(e.timeMs / 4000), now = hhmm(((e.timeMs / 60000 + 330) % 1440)), nm = (c: string, hi: boolean) => (hi ? R.stations[c]?.names.hi : R.stations[c]?.names.en) ?? R.stops.find((x) => x.code === c)?.name.toUpperCase() ?? c; const hi = page % 2 === 1 && !!R.stations[first.code]?.names.hi && !!R.stations[end.code]?.names.hi;
    const s: LedState = { main: ['', ''], others: [], coaches: [], clock: now };
    if (stop) { const late = Math.round(ctx.train.delayMin), t = hhmm((stop.arr ?? stop.dep ?? 0) + Math.max(0, late)); s.main = [`${R.trainNo} ${nm(first.code, hi)}-${nm(end.code, hi)}`, page % 4 < 2 ? `${stop.arr === null ? 'DEP' : 'ARR'} ${t}   PF ${st.platformNo}` : late > 2 ? `LATE BY ${late} MIN   PF ${st.platformNo}` : `RIGHT TIME   PF ${st.platformNo}`, `${now}  ${st.layout.names.en}`]; if (hi) s.mainLang = 'hi'; }
    else s.main = [st.layout.names.en, now, 'HAPPY JOURNEY'];
    for (let i = 1; i <= 8; i++) s.others.push({ pf: String(i), lines: page % 2 ? [`PLATFORM ${i}`, now] : [`PLATFORM ${i}`, 'HAPPY JOURNEY'] });
    if (stop) ctx.route.consist.coaches.forEach((c, i) => { if (i) s.coaches.push(page % 3 === 2 ? R.trainNo : c.label); }); st.led.draw(s); const m = st.group.userData.ledMat as THREE.MeshBasicMaterial | undefined; if (m) m.color.setScalar(1.05 / Math.max(0.35, e.exposure) + 0.25 * (1 - e.night));
  }
  function events(ctx: Ctx) {
    const s = ctx.visualS, R = ctx.route, jump = !(Math.abs(s - last) < 600); if (jump) { atStop = -1; approached = -1; }
    const here = ctx.train.status === 'halted' || ctx.train.status === 'scheduled' || ctx.train.status === 'arrived' ? spans.find((q) => q.stop >= 0 && Math.abs(q.s - s) < 250) : undefined;
    if (here && atStop !== here.stop) { atStop = here.stop; ctx.bus.emit('station:arrive', { stop: here.stop }); } else if (!here && atStop >= 0) { ctx.bus.emit('station:depart', { stop: atStop }); approached = Math.max(approached, atStop); atStop = -1; }
    if (!jump) for (const q of spans) { if (q.stop >= 0 && q.stop > approached && q.stop !== atStop && s < q.s && q.s - s < 1500) { approached = q.stop; ctx.bus.emit('station:approach', { stop: q.stop, s: q.s }); } if (q.stop < 0 && last < q.s && s >= q.s) ctx.bus.emit('station:pass', { code: q.code, name: q.name }); }
    last = s;
  }
  /** triangles drawn per part, for tuning */
  const stats = { live: () => live.values(), get stats() { const m = new Map<string, number>(); root.traverse((o) => { const q = o as THREE.InstancedMesh; if (q.isInstancedMesh && q.visible && q.count) m.set(String(q.userData.key), (q.count * (q.geometry.index?.count ?? 0)) / 3); }); if (folk) m.set('people', folk.tris); return m; } };
  return Object.defineProperties({
    name: 'station',
    async init(ctx) {
      spans = stationSpans(ctx.route); tiled = createMats(ctx); parts = createParts(ctx, tiled); extras = createExtras(ctx, root); root.userData.world = { x: ctx.origin.x, y: ctx.origin.y, z: ctx.origin.z }; ctx.scene.add(root);
      const near = spans.some((q) => q.s0 - ctx.visualS < 1800 && ctx.visualS - q.s1 < 900), files = new Map<string, string[]>(); const blds = [...new Set([...Object.values(ctx.route.stations).map((l) => l.building).filter((b): b is string => !!b), 'stn_small', 'stn_small_colonial', 'stn_modern'])];
      for (const n of [...KIT, ...STALLS, ...PEOPLE, ...blds]) { const f = fileOf(n); (files.get(f) ?? files.set(f, []).get(f)!).push(n); }
      // Ask each file once: if the first part is missing because the file is missing, skip the rest quietly.
      const all = preparePools(ctx).then(() => Promise.allSettled([...files].map(async ([f, names]) => { try { await ctx.assets.load(f); } catch { if (f !== 'stn_people' || !(await ctx.assets.load('props_life').then(() => true, () => false))) return; } await Promise.all(names.map((n) => parts.resolve(n))); }))).then(async () => { for (const n of [...KIT, ...STALLS, '_pole', '_building']) { if (parts.warm(n)) await turn(); } folk = new Crowd(ctx, root); await folk.build(parts.folk); void loadRakes(ctx, parts.put).then(() => { dirty = true; }); kitReady = true; });
      if (near) { await all; stream(ctx); for (let i = 0; jobs.length && i < 4000; i++) { work(ctx, riding() ? 5 : 30); if (jobs.length) await turn(); } }
    },
    update(ctx) {
      frame++; if (kitReady) { if (frame % 15 === 0 || live.size === 0) stream(ctx); /* standing in a half-built station is worse than a few slower frames */ work(ctx, !jobs.length ? 0 : ctx.dt > 0.09 && !riding() ? 70 : Math.abs(jobs[0].st.plan.mid - ctx.visualS) < 700 ? 11 : 2.5); } events(ctx); pump(ctx); if (frame % 12 === 0) for (const st of live.values()) board(ctx, st); void clamp;
    },
    setQuality() { for (const [k, p] of pools) { p.dispose(); pools.delete(k); } batches.dispose(); batches = new Batches(root); dirty = true; },
    dispose() { for (const st of live.values()) st.dispose(); live.clear(); for (const p of pools.values()) p.dispose(); pools.clear(); batches.dispose(); folk?.dispose(); extras?.dispose(); root.removeFromParent(); },
  } as System, Object.getOwnPropertyDescriptors(stats)) as System;
}
