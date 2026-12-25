import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, smooth } from '../../core/rng';
import { stationSpans, type StationSpan } from '../track/layout';
import { buildStation, createStation, type Station } from './build';
import { createMats } from './mats';
import { createParts, fileOf, KIT, PEOPLE, STALLS } from './parts';
import { PartPool, preparePools } from './pool';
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
  const crowdParts = new Set<string>(PEOPLE);

  function openSpan(ctx: Ctx, sp: StationSpan) { const stop = sp.stop >= 0 ? ctx.route.stops[sp.stop] : undefined, st = createStation(ctx, sp, stop?.platform); live.set(sp, st); ctx.scene.add(st.group); place(ctx, st.group); jobs.push({ st, it: buildStation(ctx, st, tiled, parts) }); }
  const place = (ctx: Ctx, g: THREE.Object3D) => { const w = g.userData.world as { x: number; y: number; z: number }, o = ctx.origin; g.position.set(w.x - o.x, w.y - o.y, w.z - o.z); };
  function stream(ctx: Ctx) {
    const s = ctx.visualS; for (const sp of spans) { const d = sp.s0 - s, e = s - sp.s1; if (!live.has(sp) && d < AHEAD && e < BEHIND) openSpan(ctx, sp); else if (live.has(sp) && (d > AHEAD + KEEP || e > BEHIND + KEEP)) { const st = live.get(sp)!; live.delete(sp); st.dispose(); const i = jobs.findIndex((j) => j.st === st); if (i >= 0) jobs.splice(i, 1); dirty = true; } }
    jobs.sort((a, b) => Math.abs(a.st.plan.mid - s) - Math.abs(b.st.plan.mid - s));
  }
  function work(ctx: Ctx, ms: number) { const t0 = performance.now(); while (jobs.length && performance.now() - t0 < ms) { const t1 = performance.now(), r = jobs[0].it.next(); dirty = true; stepMs.push(performance.now() - t1); if (r.done) { jobs.shift(); } else if (!jobs[0].st.led && jobs[0].st.pool.list.size && performance.now() - t0 > ms * 0.5) break; } }
  function pump(ctx: Ctx) {
    const q = ctx.quality, groups = [...live.values()]; if (!groups.length) { root.visible = false; return; } root.visible = true; const near = groups.reduce((a, b) => (Math.abs(a.plan.mid - ctx.visualS) < Math.abs(b.plan.mid - ctx.visualS) ? a : b)); if (near !== anchorKey) { anchorKey = near; Object.assign(anchor, near.group.userData.world); root.userData.world = { ...anchor }; dirty = true; } place(ctx, root);
    ctx.camera.updateMatrixWorld(); ctx.camera.getWorldPosition(cam); ctx.camera.getWorldQuaternion(camQ); const moved = dirty || cam.distanceToSquared(prevP) > 1 || camQ.angleTo(prevQ) > 0.03 || frame % 40 === 0; local.copy(cam).sub(root.position); pm.multiplyMatrices(ctx.camera.projectionMatrix, ctx.camera.matrixWorldInverse).multiply(root.matrixWorld.makeTranslation(root.position)); fr.setFromProjectionMatrix(pm); const side = fr.planes.slice(0, 4);
    const names = new Set<string>(); for (const g of groups) for (const k of g.pool.list.keys()) names.add(k); const T = q.tier === 'low' ? 0.5 : q.tier === 'medium' ? 0.75 : 1, people = crowd(ctx.env.hourLocal) * T, far = q.tier === 'low' ? 420 : q.tier === 'medium' ? 520 : 1500, pg = groups.map((g) => g.pool);
    for (const k of names) { const isP = crowdParts.has(k), anim = isP || k === 'fan_blades'; if (!moved && !anim) continue; let p = pools.get(k); if (!p) { const src = parts.get(k); if (!src) continue; pools.set(k, (p = new PartPool(src, root, q.tier === 'low' ? -1 : q.tier === 'medium' ? (/^(roof|fob|person|stn_|tea|wall)/.test(k) ? 0 : -1) : 1))); } const big = /^(roof|fob|plat)/.test(k); p.fill(pg, anchor, local, side, { lod0: q.lod0Range * (q.tier === 'low' || q.tier === 'medium' ? 0.5 : 1) * (isP ? 0.45 : big ? 0.3 : 0.36), lod1: q.lod1Range * (q.tier === 'low' || q.tier === 'medium' ? 0.5 : 1) * (isP ? 0.4 : big ? 0.42 : 0.6), far: isP ? Math.min(far, 260) : k === 'fan_blades' ? 60 : k.length > 9 || /roof|fob|stn|lamp|name|_build/.test(k) ? far : Math.min(far, q.tier === 'low' || q.tier === 'medium' ? 170 : 420), keep: isP ? people : 1 }, ctx.time); }
    for (const [k, p] of pools) if (!names.has(k)) p.fill([], anchor, local, side, { lod0: 1, lod1: 1, far: 1, keep: 0 }, 0); if (moved) { prevP.copy(cam); prevQ.copy(camQ); dirty = false; }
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
  const stats = { get stats() { const m = new Map<string, number>(); for (const [k, p] of pools) p.count(k, m); return m; } };
  return Object.defineProperties({
    name: 'station',
    async init(ctx) {
      spans = stationSpans(ctx.route); tiled = createMats(ctx); parts = createParts(ctx, tiled); root.userData.world = { x: ctx.origin.x, y: ctx.origin.y, z: ctx.origin.z }; ctx.scene.add(root);
      const near = spans.some((q) => q.s0 - ctx.visualS < 1800 && ctx.visualS - q.s1 < 900), files = new Map<string, string[]>(); const blds = [...new Set([...Object.values(ctx.route.stations).map((l) => l.building).filter((b): b is string => !!b), 'stn_small', 'stn_small_colonial', 'stn_modern'])];
      for (const n of [...KIT, ...STALLS, ...PEOPLE, ...blds]) { const f = fileOf(n); (files.get(f) ?? files.set(f, []).get(f)!).push(n); }
      // Ask each file once: if the first part is missing because the file is missing, skip the rest quietly.
      const all = preparePools(ctx).then(() => Promise.allSettled([...files].map(async ([f, names]) => { try { await ctx.assets.load(f); } catch { return; } await Promise.all(names.map((n) => parts.resolve(n))); }))).then(async () => { for (const n of [...KIT, ...STALLS, ...PEOPLE, '_pole', '_building']) { if (parts.warm(n)) await new Promise((r) => setTimeout(r, 0)); } kitReady = true; });
      if (near) { await all; stream(ctx); for (let i = 0; jobs.length && i < 4000; i++) { work(ctx, 30); if (jobs.length) await new Promise((r) => setTimeout(r, 0)); } }
    },
    update(ctx) {
      frame++; if (kitReady) { if (frame % 15 === 0 || live.size === 0) stream(ctx); work(ctx, 2.5); } events(ctx); pump(ctx); if (frame % 12 === 0) for (const st of live.values()) board(ctx, st); void clamp;
    },
    setQuality() { for (const [k, p] of pools) { p.dispose(); pools.delete(k); } dirty = true; },
    dispose() { for (const st of live.values()) st.dispose(); live.clear(); for (const p of pools.values()) p.dispose(); pools.clear(); root.removeFromParent(); },
  } as System, Object.getOwnPropertyDescriptors(stats)) as System;
}
