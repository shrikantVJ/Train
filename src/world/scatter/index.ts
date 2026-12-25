import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { clamp, damp } from '../../core/rng';
import { BIOMES } from '../biomes';
import { DrawList } from './drawlist';
import { createShared } from './foliage';
import { bakeAtlas, type Atlas } from './impostor';
import { INDEX, VARIANTS, pick } from './kinds';
import { loadModel, type PlantModel } from './models';
import { CELL, Planter, STRIDE, groundRange, treeRange, type Cell } from './planting';
import type { Layer } from './kinds';

/**
 * Vegetation along the line.
 *   planting.ts   decides where plants stand (cells of land, generated in small time slices ahead of the train)
 *   drawlist.ts   one instance buffer per plant and LOD, refilled when the eye has moved a little
 *   foliage.ts    shader: cross-fade, wind, slipstream, light through leaves
 *   impostor.ts   atlas for thousands of far trees in one draw
 * Fades use the true eye distance on the GPU, so refilling the lists never shows.
 */
const SLACK = 5; // metres the eye may move before lists are refilled, plus a margin

export function createScatterSystem(): System {
  const shared = createShared(), cells: Record<Layer, Map<string, Cell>> = { ground: new Map(), tree: new Map() }, queue: Cell[] = [], models = new Map<number, PlantModel>(), lists = new Map<number, DrawList[]>(), column = new Map<number, number>(); const root = new THREE.Group(); root.name = 'scatter';
  let planter: Planter, atlas: Atlas | null = null, far: DrawList | null = null, warm = 3; const scale: Record<Layer, number> = { ground: 1, tree: 1 }, reach: Record<Layer, number> = { ground: 1, tree: 1 }, tris: Record<Layer, number> = { ground: 0, tree: 0 };
  const centre = { x: 1e12, z: 1e12 }, eye = { x: 0, y: 0, z: 0 }, last: Record<Layer, { x: number; y: number; z: number; dir: THREE.Vector3; t: number; dirty: boolean }> = { ground: { x: 1e12, y: 0, z: 0, dir: new THREE.Vector3(), t: 0, dirty: true }, tree: { x: 1e12, y: 0, z: 0, dir: new THREE.Vector3(), t: 0, dirty: true } };
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(), wide = new THREE.PerspectiveCamera(), sphere = new THREE.Sphere(), fwd = new THREE.Vector3(), order: { c: Cell; d: number }[] = []; let slip = 0;

  /** Which plants the whole route can need, so nothing loads or compiles mid-ride. */
  function needed(ctx: Ctx): number[] {
    const out = new Set<number>(), all = (sp: string) => { for (const r of [0, 0.34, 0.67, 0.99]) { const v = pick(sp, r); if (v >= 0) out.add(v); } }; for (const sp of ['grass_dry', 'grass_green', 'weeds_track', 'scrub', 'reeds', 'lotus_patch', 'prosopis', 'neem', 'banyan', 'gulmohar']) all(sp);
    for (const s of ctx.route.biomes) { const b = BIOMES[s.id]; for (const l of [b.trees, b.crops, b.shrubs]) for (const k in l) { all(k); if (k === 'paddy') all('paddy_gold'); } if (b.treeDensity > 0.6) all('teak'); } return [...out].filter((v) => v < VARIANTS.length);
  }
  const ranges = (ctx: Ctx, layer: Layer) => {
    const q = ctx.quality, k = scale[layer]; if (layer === 'tree') { const a = Math.max(12, q.lod0Range * 0.9 * k), b = Math.max(38, q.lod1Range * 0.85 * k); return [a, b, Math.max(110, b * 2.1), treeRange(q)]; }
    const a = Math.max(5, q.lod0Range * 0.32 * k), b = Math.max(18, q.lod1Range * 0.4 * k); return [a, b, 1e6, groundRange(q) * 1.8];
  };
  function applyFades(ctx: Ctx) {
    for (const [v, ls] of lists) { const r = ranges(ctx, VARIANTS[v].layer), tree = VARIANTS[v].layer === 'tree', w = 0.82; for (const l of ls) l.uniforms.uReach.value = reach[VARIANTS[v].layer]; ls[0].fade(-2, -1, r[0] * w, r[0]); ls[1].fade(r[0] * w, r[0], r[1] * w, r[1]); ls[2].fade(r[1] * w, r[1], tree ? r[2] * w : 1e6, tree ? r[2] : 1e6 + 1); }
    const r = ranges(ctx, 'tree'); if (far) { far.fade(r[2] * 0.82, r[2], 1e6, 1e6 + 1); far.uniforms.uReach.value = reach.tree; }
  }

  // ---------- land cells ----------
  function want(ctx: Ctx, layer: Layer, x: number, z: number) {
    const C = CELL[layer], range = layer === 'tree' ? treeRange(ctx.quality) : groundRange(ctx.quality) * 1.12 + 26, map = cells[layer], i0 = Math.floor((x - range) / C), i1 = Math.floor((x + range) / C), j0 = Math.floor((z - range) / C), j1 = Math.floor((z + range) / C), f = ctx.track.frameAt(ctx.visualS);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const cx = (i + 0.5) * C, cz = (j + 0.5) * C; if (Math.hypot(cx - x, cz - z) > range + C * 0.7) continue; const key = `${layer[0]}${i},${j}`; if (map.has(key)) continue; const c = planter.makeCell(layer, i, j, ctx.visualS + (cx - f.x) * f.tx + (cz - f.z) * f.tz); map.set(key, c); queue.push(c); }
    for (const [key, c] of map) if (Math.hypot(c.x - x, c.z - z) > range + C * 2.2) { map.delete(key); c.job = null; }
  }
  function sortQueue(ctx: Ctx) { const f = ctx.track.frameAt(ctx.visualS), a = ctx.speed * 2.5, px = eye.x + f.tx * a, pz = eye.z + f.tz * a, rank = (c: Cell) => Math.hypot(c.x - px, c.z - pz) * (c.layer === 'tree' ? 0.35 : 1); for (let i = queue.length - 1; i >= 0; i--) if (!queue[i].job) queue.splice(i, 1); queue.sort((p, q) => rank(q) - rank(p)); }
  function work(ms: number) { const end = performance.now() + ms; while (queue.length) { const c = queue[queue.length - 1]; if (!c.job || c.job.next().done) { queue.pop(); if (c.ready) { c.job = null; last[c.layer].dirty = true; } } if (performance.now() > end) return; } }
  function stream(ctx: Ctx, ms: number) { if (Math.hypot(eye.x - centre.x, eye.z - centre.z) > 14) { centre.x = eye.x; centre.z = eye.z; want(ctx, 'ground', eye.x, eye.z); want(ctx, 'tree', eye.x, eye.z); sortQueue(ctx); } work(ms); }

  // ---------- draw lists ----------
  function fill(ctx: Ctx, layer: Layer) {
    const L = last[layer], r = ranges(ctx, layer), tree = layer === 'tree', shadowNear = ctx.quality.shadows ? (tree ? 55 : 14) : 0; L.x = eye.x; L.y = eye.y; L.z = eye.z; L.dir.copy(fwd); L.t = ctx.time; L.dirty = false; const slack = SLACK + 1;
    for (const [v, ls] of lists) if (VARIANTS[v].layer === layer) for (const l of ls) l.begin(eye.x, eye.y, eye.z); if (tree) far?.begin(eye.x, eye.y, eye.z);
    order.length = 0; for (const c of cells[layer].values()) if (c.ready && c.groups.length) { const d = Math.max(0, Math.hypot(c.x - eye.x, c.y - eye.y, c.z - eye.z) - c.radius); if (d > shadowNear) { sphere.center.set(c.x - ctx.origin.x, c.y - ctx.origin.y, c.z - ctx.origin.z); sphere.radius = c.radius + SLACK; if (!frustum.intersectsSphere(sphere)) continue; } order.push({ c, d }); } order.sort((a, b) => a.d - b.d);
    const R = reach[layer]; let total = 0; for (const { c, d } of order) { const ox = c.x - eye.x, oy = c.y - eye.y, oz = c.z - eye.z; for (const g of c.groups) {
      if (g.reach * R + slack < d) continue; const ls = lists.get(g.variant); if (!ls) continue; const col = column.get(g.variant) ?? -1, a = g.data;
      for (let i = 0, o = 0; i < g.count; i++, o += STRIDE) { const gone = a[o + 6] * R; if (gone + slack < d) break; const e = Math.sqrt((a[o] + ox) ** 2 + (a[o + 1] + oy) ** 2 + (a[o + 2] + oz) ** 2); if (e > gone + slack) continue;
        if (e < r[0] + slack) ls[0].push(a, o, ox, oy, oz); if (e > r[0] * 0.82 - slack && e < r[1] + slack) ls[1].push(a, o, ox, oy, oz); if (e > r[1] * 0.82 - slack && e < r[2] + slack) ls[2].push(a, o, ox, oy, oz); if (tree && far && col >= 0 && e > r[2] * 0.82 - slack) far.push(a, o, ox, oy, oz, col); } } }
    for (const [v, ls] of lists) if (VARIANTS[v].layer === layer) for (const l of ls) { l.end(); total += l.count * l.tris; } if (tree && far) { far.end(); total += far.count * 2; } tris[layer] = total;
    // Hold the triangle budget by moving LOD distances a little; only when that is not enough do far plants stop earlier.
    const max = ctx.quality.maxTris, over = total / (tree ? max * 0.26 : Math.max(max * 0.18, max * 0.42 - tris.tree)); if (over > 1) { const k = Math.max(0.93, 1 / over); if (scale[layer] > 0.4) scale[layer] = Math.max(0.4, scale[layer] * k); else reach[layer] = Math.max(0.35, reach[layer] * k); } else if (over < 0.78) { if (reach[layer] < 1) reach[layer] = Math.min(1, reach[layer] * 1.012); else scale[layer] = Math.min(1, scale[layer] * 1.012); } applyFades(ctx);
  }
  function look(ctx: Ctx) {
    const c = ctx.camera, f = ctx.track.frameAt(ctx.visualS), camOk = Math.hypot(c.position.x, c.position.z) > 0 && Math.hypot(c.position.x + ctx.origin.x - f.x, c.position.z + ctx.origin.z - f.z) < 6000; if (camOk) { eye.x = c.position.x + ctx.origin.x; eye.y = c.position.y + ctx.origin.y; eye.z = c.position.z + ctx.origin.z; } else { eye.x = f.x; eye.y = f.y + 2; eye.z = f.z; }
    c.updateMatrixWorld(); c.getWorldDirection(fwd); wide.position.copy(c.position); wide.quaternion.copy(c.quaternion); wide.fov = Math.min(130, c.fov + 16); wide.aspect = c.aspect * 1.12; wide.near = 0.1; wide.far = 20000; wide.updateProjectionMatrix(); wide.updateMatrixWorld(); frustum.setFromProjectionMatrix(pv.multiplyMatrices(wide.projectionMatrix, wide.matrixWorldInverse));
    shared.uEye.value.copy(c.position);
  }
  function motion(ctx: Ctx) {
    const f = ctx.track.frameAt(ctx.visualS); shared.uT.value = ctx.time % 3600; shared.uWindV.value.copy(ctx.env.wind); shared.uTrain.value.set(f.x - ctx.origin.x, f.z - ctx.origin.z, f.tx, f.tz); slip += (clamp(ctx.speed / 30, 0, 1.2) - slip) * damp(3, ctx.dt); const len = Math.max(60, (ctx.route.consist?.coaches.length ?? 10) * 24); shared.uTrainB.value.set(len, slip, 0.32 * ctx.env.lamps * (1 - ctx.env.inTunnel), 0);
  }
  function reset() { for (const l of ['ground', 'tree'] as const) { for (const c of cells[l].values()) c.job = null; cells[l].clear(); last[l].dirty = true; } queue.length = 0; centre.x = 1e12; }

  return {
    name: 'scatter',
    async init(ctx) {
      planter = new Planter(ctx); const ids = needed(ctx); await Promise.all(ids.map(async (v) => { models.set(v, await loadModel(ctx.assets, VARIANTS[v])); }));
      const trees = ids.filter((v) => VARIANTS[v].layer === 'tree').map((v) => models.get(v)!); trees.forEach((m, i) => column.set(INDEX.get(m.variant.id)!, i)); atlas = bakeAtlas(ctx.renderer, trees, ctx.quality.tier === 'low' || ctx.quality.tier === 'medium' ? 176 : 224);
      for (const v of ids) lists.set(v, [0, 1, 2].map((lod) => new DrawList(root, shared, models.get(v)!, lod, VARIANTS[v].layer === 'tree' ? 256 : [128, 1024, 2048][lod]))); far = new DrawList(root, shared, null, 3, 4096, atlas);
      ctx.scene.add(root); this.setQuality!(ctx); look(ctx); motion(ctx); stream(ctx, 900);
      const missing = [...models.values()].filter((m) => !m.real).map((m) => m.variant.id); if (missing.length) console.info('[scatter] stand-in models for', missing.join(', '));
    },
    update(ctx) {
      look(ctx); motion(ctx); const lag = queue.length > 60 ? 4 : 1.8; stream(ctx, warm > 0 ? 500 : lag);
      // One list set per frame at most, the staler one first, so uploads stay even.
      const due = (layer: Layer) => { const L = last[layer]; return Math.hypot(eye.x - L.x, eye.y - L.y, eye.z - L.z) > SLACK * 0.6 || L.dir.dot(fwd) < 0.9925 || (L.dirty && ctx.time - L.t > 0.25); }, cut = Math.hypot(eye.x - last.tree.x, eye.z - last.tree.z) > 40, a = due('tree'), b = due('ground');
      if (cut) { fill(ctx, 'tree'); fill(ctx, 'ground'); } else if (a && (!b || last.tree.t <= last.ground.t)) fill(ctx, 'tree'); else if (b) fill(ctx, 'ground');
      if (warm > 0) { for (let i = 0; i < 40; i++) { const before = scale.tree + scale.ground + reach.tree + reach.ground; fill(ctx, 'tree'); fill(ctx, 'ground'); if (before === scale.tree + scale.ground + reach.tree + reach.ground) break; } warm--; root.traverse((o) => { if (warm > 0) o.visible = true; }); }
      for (const ls of lists.values()) for (const l of ls) l.place(ctx.origin); far?.place(ctx.origin); (window as unknown as Record<string, unknown>).__scatter = { tris, scale, reach, cells: [cells.ground.size, cells.tree.size], queue: queue.length, far: far?.count };
    },
    setQuality(ctx) { scale.ground = scale.tree = reach.ground = reach.tree = 1; for (const [v, ls] of lists) { const V = VARIANTS[v], s = ctx.quality.shadows, hi = ctx.quality.tier === 'high' || ctx.quality.tier === 'ultra'; ls[0].shadows(s); ls[1].shadows(s && (V.layer === 'tree' || (hi && V.height > 1))); } applyFades(ctx); reset(); },
    dispose() { for (const ls of lists.values()) ls.forEach((l) => l.dispose()); far?.dispose(); atlas?.dispose(); root.removeFromParent(); lists.clear(); reset(); },
  };
}
