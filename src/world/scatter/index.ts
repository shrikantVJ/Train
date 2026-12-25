import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, damp, smooth } from '../../core/rng';
import { BIOMES } from '../biomes';
import { DrawList } from './drawlist';
import { createShared } from './foliage';
import { loadAtlas, type Atlas } from './impostor';
import { VARIANTS, pick, treesOf } from './kinds';
import { loadModel, type PlantModel } from './models';
import { CELL, Planter, STRIDE, groundRange, treeRange, type Cell } from './planting';
import type { Layer } from './kinds';

/**
 * Vegetation along the line.
 *   planting.ts   decides where plants stand (cells of land, generated in small time slices ahead of the train)
 *   drawlist.ts   one instance buffer per plant and LOD, refilled when the eye has moved a little
 *   foliage.ts    shader: cross-fade, wind, slipstream, light through leaves
 *   (far pictures have their own slower list)
 *   impostor.ts   pictures of the finest models, for thousands of far trees in one draw
 * Fades use the true eye distance on the GPU, so refilling the lists never shows.
 */
const SLACK = 5; // metres the eye may move before lists are refilled, plus a margin
const FAR_SLACK = 18; // the same for the far pictures, which are many and change slowly

export function createScatterSystem(): System {
  const shared = createShared(), cells: Record<Layer, Map<string, Cell>> = { ground: new Map(), tree: new Map() }, queue: Cell[] = [], models = new Map<number, PlantModel>(), lists = new Map<number, DrawList[]>(); const root = new THREE.Group(); root.name = 'scatter';
  let planter: Planter, atlas: Atlas | null = null, far: DrawList | null = null, warm = 3; const scale: Record<Layer, number> = { ground: 1, tree: 1 }, reach: Record<Layer, number> = { ground: 1, tree: 1 }, tris: Record<Layer, number> = { ground: 0, tree: 0 };
  const centre = { x: 1e12, z: 1e12 }, eye = { x: 0, y: 0, z: 0 }, last: Record<Layer | 'far', { x: number; y: number; z: number; dir: THREE.Vector3; t: number; dirty: boolean }> = { far: { x: 1e12, y: 0, z: 0, dir: new THREE.Vector3(), t: 0, dirty: true }, ground: { x: 1e12, y: 0, z: 0, dir: new THREE.Vector3(), t: 0, dirty: true }, tree: { x: 1e12, y: 0, z: 0, dir: new THREE.Vector3(), t: 0, dirty: true } };
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(), wide = new THREE.PerspectiveCamera(), sphere = new THREE.Sphere(), fwd = new THREE.Vector3(), order: { c: Cell; d: number }[] = []; let slip = 0, seen = performance.now();

  /** Which plants the whole route can need, so nothing loads or compiles mid-ride. */
  function needed(ctx: Ctx): number[] {
    const out = new Set<number>(), all = (sp: string) => { for (const r of [0, 0.34, 0.67, 0.99]) { const v = pick(sp, r); if (v >= 0) out.add(v); } }; for (const sp of ['grass_dry', 'grass_green', 'weeds_track', 'scrub', 'reeds', 'lotus_patch', 'prosopis', 'babul', 'neem', 'banyan', 'peepal', 'gulmohar', 'bare']) all(sp);
    for (const s of ctx.route.biomes) { const b = BIOMES[s.id]; for (const l of [treesOf(s.id), b.crops, b.shrubs]) for (const k in l) { all(k); if (k === 'paddy') all('paddy_gold'); } } return [...out].filter((v) => v < VARIANTS.length);
  }
  /** Ground cover: where levels 0, 1, 2 end. */
  const ranges = (ctx: Ctx) => { const q = ctx.quality, k = scale.ground, a = Math.max(5, q.lod0Range * 0.32 * k), b = Math.max(18, q.lod1Range * 0.4 * k); return [a, b, 1e6]; };
  /** Trees: where each of n levels ends; after the last one the far picture takes over. The finest level exists only on high and ultra. */
  const NEAR: Record<string, number[]> = { low: [0, 18, 50], medium: [0, 30, 72], high: [26, 66, 150], ultra: [44, 100, 230] };
  const treeRanges = (ctx: Ctx, n: number, hasFar: boolean) => { const r = NEAR[ctx.quality.tier].map((x) => x * scale.tree).slice(3 - Math.min(3, n)); if (r.length === 1) r[0] *= 0.82; else if (r[0] === 0) r[0] = r[1] * 0.4; if (!hasFar) r[r.length - 1] = 1e6; return r; };
  const slotOf = (v: number) => atlas?.slot.get(VARIANTS[v].id);
  function applyFades(ctx: Ctx) {
    const w = 0.9, g = ranges(ctx); let end = 1e6;
    for (const [v, ls] of lists) { const V = VARIANTS[v], tree = V.layer === 'tree', r = tree ? treeRanges(ctx, ls.length, !!slotOf(v)) : g; ls.forEach((l, i) => { l.uniforms.uReach.value = reach[V.layer]; const from = i ? r[i - 1] : 0, to = r[i]; l.fade(i ? from * w : -2, i ? from : -1, to >= 1e6 ? 1e6 : to * w, to >= 1e6 ? 1e6 + 1 : to); }); if (tree && slotOf(v)) end = Math.min(end, r[r.length - 1]); }
    if (far) { far.fade(end * w, end, 1e6, 1e6 + 1); far.uniforms.uReach.value = reach.tree; }
  }

  // ---------- land cells ----------
  function want(ctx: Ctx, layer: Layer, x: number, z: number) {
    const C = CELL[layer], range = layer === 'tree' ? treeRange(ctx.quality) : groundRange(ctx.quality) * 1.12 + 26, map = cells[layer], i0 = Math.floor((x - range) / C), i1 = Math.floor((x + range) / C), j0 = Math.floor((z - range) / C), j1 = Math.floor((z + range) / C), f = ctx.track.frameAt(ctx.visualS);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const cx = (i + 0.5) * C, cz = (j + 0.5) * C; if (Math.hypot(cx - x, cz - z) > range + C * 0.7) continue; const key = `${layer[0]}${i},${j}`; if (map.has(key)) continue; const c = planter.makeCell(layer, i, j, ctx.visualS + (cx - f.x) * f.tx + (cz - f.z) * f.tz); map.set(key, c); queue.push(c); }
    for (const [key, c] of map) if (Math.hypot(c.x - x, c.z - z) > range + C * 2.2) { map.delete(key); c.job = null; }
  }
  function sortQueue(ctx: Ctx) { const f = ctx.track.frameAt(ctx.visualS), a = ctx.speed * 2.5, px = eye.x + f.tx * a, pz = eye.z + f.tz * a, rank = (c: Cell) => Math.hypot(c.x - px, c.z - pz) * (c.layer === 'tree' ? 0.35 : 1); for (let i = queue.length - 1; i >= 0; i--) if (!queue[i].job) queue.splice(i, 1); queue.sort((p, q) => rank(q) - rank(p)); }
  function work(ms: number) { const end = performance.now() + ms; while (queue.length) { const c = queue[queue.length - 1]; if (!c.job || c.job.next().done) { queue.pop(); if (c.ready) { c.job = null; last[c.layer].dirty = true; if (c.layer === 'tree') last.far.dirty = true; } } if (performance.now() > end) return; } }
  function stream(ctx: Ctx, ms: number) { if (Math.hypot(eye.x - centre.x, eye.z - centre.z) > 14) { centre.x = eye.x; centre.z = eye.z; want(ctx, 'ground', eye.x, eye.z); want(ctx, 'tree', eye.x, eye.z); sortQueue(ctx); } work(ms); }

  // ---------- draw lists ----------
  function fill(ctx: Ctx, layer: Layer) {
    const L = last[layer], tree = layer === 'tree', bounds = new Map<number, number[]>(), ground = ranges(ctx), shadowNear = ctx.quality.shadows ? (tree ? 55 : 14) : 0; L.x = eye.x; L.y = eye.y; L.z = eye.z; L.dir.copy(fwd); L.t = ctx.time; L.dirty = false; const slack = SLACK + 1;
    for (const [v, ls] of lists) if (VARIANTS[v].layer === layer) for (const l of ls) l.begin(eye.x, eye.y, eye.z);
    order.length = 0; for (const c of cells[layer].values()) if (c.ready && c.groups.length) { const d = Math.max(0, Math.hypot(c.x - eye.x, c.y - eye.y, c.z - eye.z) - c.radius); if (d > shadowNear) { sphere.center.set(c.x - ctx.origin.x, c.y - ctx.origin.y, c.z - ctx.origin.z); sphere.radius = c.radius + SLACK; if (!frustum.intersectsSphere(sphere)) continue; } order.push({ c, d }); } order.sort((a, b) => a.d - b.d);
    const R = reach[layer], nearEnd = Math.max(...NEAR[ctx.quality.tier]) * scale.tree + slack; let total = 0; for (const { c, d } of order) { const ox = c.x - eye.x, oy = c.y - eye.y, oz = c.z - eye.z; for (const g of c.groups) {
      if (g.reach * R + slack < d || (tree && slotOf(g.variant) && d > nearEnd)) continue; const ls = lists.get(g.variant); if (!ls) continue; const slot = tree ? slotOf(g.variant) : undefined, a = g.data, n = ls.length; let r = tree ? bounds.get(g.variant) : ground; if (!r) bounds.set(g.variant, (r = treeRanges(ctx, n, !!slot)));
      for (let i = 0, o = 0; i < g.count; i++, o += STRIDE) { const gone = a[o + 6] * R; if (gone + slack < d) break; const e = Math.sqrt((a[o] + ox) ** 2 + (a[o + 1] + oy) ** 2 + (a[o + 2] + oz) ** 2); if (e > gone + slack) continue;
        for (let k = 0; k < n; k++) if (e < r[k] + slack && (k === 0 || e > r[k - 1] * 0.82 - slack)) ls[k].push(a, o, ox, oy, oz); } } }
    for (const [v, ls] of lists) if (VARIANTS[v].layer === layer) for (const l of ls) { l.end(); total += l.count * l.tris; } if (tree && far) total += far.count * far.tris; tris[layer] = total;
    // Hold the triangle budget by moving LOD distances a little; only when that is not enough do far plants stop earlier.
    const max = ctx.quality.maxTris, over = total / (tree ? max * 0.17 : Math.max(max * 0.18, max * 0.42 - tris.tree)); if (over > 1) { const k = Math.max(0.93, 1 / over); if (scale[layer] > 0.4) scale[layer] = Math.max(0.4, scale[layer] * k); else reach[layer] = Math.max(0.35, reach[layer] * k); } else if (over < 0.78) { if (reach[layer] < 1) reach[layer] = Math.min(1, reach[layer] * 1.012); else scale[layer] = Math.min(1, scale[layer] * 1.012); } applyFades(ctx);
  }
  /** Far pictures: whole cells at a time, refilled every dozen metres. */
  function fillFar(ctx: Ctx) {
    if (!far) return; const L = last.far, R = reach.tree, starts = new Map<number, number>(); L.x = eye.x; L.y = eye.y; L.z = eye.z; L.dir.copy(fwd); L.t = ctx.time; L.dirty = false; far.begin(eye.x, eye.y, eye.z);
    order.length = 0; for (const c of cells.tree.values()) if (c.ready && c.groups.length) { const d = Math.max(0, Math.hypot(c.x - eye.x, c.y - eye.y, c.z - eye.z) - c.radius); sphere.center.set(c.x - ctx.origin.x, c.y - ctx.origin.y, c.z - ctx.origin.z); sphere.radius = c.radius + FAR_SLACK; if (frustum.intersectsSphere(sphere)) order.push({ c, d }); } order.sort((a, b) => a.d - b.d);
    for (const { c, d } of order) { const ox = c.x - eye.x, oy = c.y - eye.y, oz = c.z - eye.z; for (const g of c.groups) { const slot = slotOf(g.variant); if (!slot || g.reach * R + FAR_SLACK < d) continue; let from = starts.get(g.variant); if (from === undefined) { const n = lists.get(g.variant)?.length ?? 2; starts.set(g.variant, (from = treeRanges(ctx, n, true)[n - 1] * 0.82 - FAR_SLACK)); }
      const a = g.data, all = d > from; for (let i = 0, o = 0; i < g.count; i++, o += STRIDE) { if (a[o + 6] * R + FAR_SLACK < d) break; if (all || (a[o] + ox) ** 2 + (a[o + 1] + oy) ** 2 + (a[o + 2] + oz) ** 2 > from * from) far.push(a, o, ox, oy, oz, slot.index, slot.halfWidth, slot.height); } } }
    far.end();
  }
  function look(ctx: Ctx) {
    const c = ctx.camera, f = ctx.track.frameAt(ctx.visualS), camOk = Math.hypot(c.position.x, c.position.z) > 0 && Math.hypot(c.position.x + ctx.origin.x - f.x, c.position.z + ctx.origin.z - f.z) < 6000; if (camOk) { eye.x = c.position.x + ctx.origin.x; eye.y = c.position.y + ctx.origin.y; eye.z = c.position.z + ctx.origin.z; } else { eye.x = f.x; eye.y = f.y + 2; eye.z = f.z; }
    c.updateMatrixWorld(); c.getWorldDirection(fwd); wide.position.copy(c.position); wide.quaternion.copy(c.quaternion); wide.fov = Math.min(130, c.fov + 16); wide.aspect = c.aspect * 1.12; wide.near = 0.1; wide.far = 20000; wide.updateProjectionMatrix(); wide.updateMatrixWorld(); frustum.setFromProjectionMatrix(pv.multiplyMatrices(wide.projectionMatrix, wide.matrixWorldInverse));
    shared.uEye.value.copy(c.position);
  }
  function motion(ctx: Ctx) {
    const f = ctx.track.frameAt(ctx.visualS); shared.uT.value = ctx.time % 3600; shared.uWindV.value.copy(ctx.env.wind); shared.uTrain.value.set(f.x - ctx.origin.x, f.z - ctx.origin.z, f.tx, f.tz); slip += (clamp(ctx.speed / 30, 0, 1.2) - slip) * damp(3, ctx.dt); const len = Math.max(60, (ctx.route.consist?.coaches.length ?? 10) * 24); shared.uTrainB.value.set(len, slip, 0.32 * ctx.env.lamps * (1 - ctx.env.inTunnel), 0);
    const e = ctx.env, up = Math.max(0.12, e.sunDir.y); shared.uShade.value.set(0.5 * clamp(e.sunIntensity / 3, 0, 1) * smooth(0.02, 0.2, e.sunDir.y) * (1 - 0.7 * e.cloud), -e.sunDir.x / up, -e.sunDir.z / up);
  }
  function reset() { for (const l of ['ground', 'tree'] as const) { for (const c of cells[l].values()) c.job = null; cells[l].clear(); last[l].dirty = true; } last.far.dirty = true; queue.length = 0; centre.x = 1e12; }

  return {
    name: 'scatter',
    async init(ctx) {
      planter = new Planter(ctx); const ids = needed(ctx); await Promise.all(ids.map(async (v) => { models.set(v, await loadModel(ctx.assets, VARIANTS[v])); }));
      atlas = await loadAtlas(ctx.assets, ctx.quality.tier === 'low' ? 1440 : 4096);
      for (const v of ids) lists.set(v, models.get(v)!.lods.map((_, lod) => new DrawList(root, shared, models.get(v)!, lod, VARIANTS[v].layer === 'tree' ? 128 : [128, 1024, 2048][lod]))); if (atlas) far = new DrawList(root, shared, null, 3, 4096, atlas);
      ctx.scene.add(root); this.setQuality!(ctx); look(ctx); motion(ctx); stream(ctx, 900);
      const missing = [...models.values()].filter((m) => !m.real).map((m) => m.variant.id); if (missing.length) console.info('[scatter] stand-in models for', missing.join(', '));
    },
    update(ctx) {
      look(ctx); motion(ctx); if (Math.hypot(eye.x - centre.x, eye.z - centre.z) > 900 && !warm) warm = 2; // the ride jumped to another place: plant it now, not over the next minute
      const now = performance.now(), frame = Math.min(5000, now - seen); seen = now; stream(ctx, warm > 0 ? 450 : Math.max(queue.length > 60 ? 4 : 1.8, frame > 60 ? frame * 0.12 : 0));
      // One list set per frame at most, the staler one first, so uploads stay even.
      const due = (layer: Layer | 'far') => { const L = last[layer]; return Math.hypot(eye.x - L.x, eye.y - L.y, eye.z - L.z) > (layer === 'far' ? FAR_SLACK : SLACK) * 0.6 || L.dir.dot(fwd) < 0.9925 || (L.dirty && ctx.time - L.t > 0.25); }, cut = Math.hypot(eye.x - last.tree.x, eye.z - last.tree.z) > 40, a = due('tree'), b = due('ground');
      if (cut) { fillFar(ctx); fill(ctx, 'tree'); fill(ctx, 'ground'); } else if (due('far')) fillFar(ctx); else if (a && (!b || last.tree.t <= last.ground.t)) fill(ctx, 'tree'); else if (b) fill(ctx, 'ground');
      if (warm > 0) { for (let i = 0, t0 = performance.now(); i < 40 && performance.now() - t0 < 150; i++) { const before = scale.tree + scale.ground + reach.tree + reach.ground; fillFar(ctx); fill(ctx, 'tree'); fill(ctx, 'ground'); if (before === scale.tree + scale.ground + reach.tree + reach.ground) break; } warm--; root.traverse((o) => { if (warm > 0) o.visible = true; }); }
      for (const ls of lists.values()) for (const l of ls) l.place(ctx.origin); far?.place(ctx.origin); (window as unknown as Record<string, unknown>).__scatter = { tris, scale, reach, cells: [cells.ground.size, cells.tree.size], queue: queue.length, far: far?.count };
    },
    setQuality(ctx) { scale.ground = scale.tree = reach.ground = reach.tree = 1; for (const [v, ls] of lists) { const V = VARIANTS[v], s = ctx.quality.shadows, hi = ctx.quality.tier === 'high' || ctx.quality.tier === 'ultra'; ls[0].shadows(s); ls[1]?.shadows(s && (V.layer === 'tree' || (hi && V.height > 1))); } applyFades(ctx); reset(); },
    dispose() { for (const ls of lists.values()) ls.forEach((l) => l.dispose()); far?.dispose(); atlas?.dispose(); root.removeFromParent(); lists.clear(); reset(); },
  };
}
