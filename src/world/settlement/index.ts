/**
 * Villages, towns, cities, landmarks, wires and lights along the line. The planner says what stands where; kit parts are flattened into
 * batches (one draw call per batch); this file streams 500 m chunks over frames, picks LODs and keeps the lamps on their schedule.
 */
import * as THREE from 'three';
import { MeshoptSimplifier } from 'meshoptimizer';
import type { Ctx, System } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { riding, turn } from '../../assets/turn';
import { pondsNear } from '../terrain';
import { Batch, boxes, flatten, Layers, reduce, townMaterial } from './kit';
import { Glow } from './glow';
import { clearOccupied } from './occupied';
import { FOOT, KITS } from './parts';
import { Shade } from './shade';
import { loadSkins } from './skins';
import { FAR, farBuilding, levels, make, THIN, TOWN, type Skins } from './town';
import { CHUNK, Planner, type Chunk, type Item, type Lamp } from './plan';

interface Rec { it: Item; y: number; pitch: number; inst: number; lod: number; batch: Batch | null }
interface Live { c: Chunk; recs: Rec[]; lamps: { l: Lamp; y: number }[]; wires: number[]; job: Generator<void> | null; done: boolean }
const RANGE = { low: 1100, medium: 1700, high: 2500, ultra: 3200 }, ROWS = { low: 3, medium: 5, high: 8, ultra: 11 }, LODK = { low: 0.6, medium: 0.85, high: 1.3, ultra: 2 }, SIZE = { low: 256, medium: 512, high: 512, ultra: 512 };
const SKIP = /^(rock_|boulder|bund_|fence_|road_seg|metro_pier|dukes|person_vendor|person_porter|auto_rickshaw_mh)/, RIDES = ['car_hatch', 'motorbike', 'bus_state', 'auto_rickshaw', 'truck_lorry', 'scooter'];
/** Share of homes with a lamp on, by hour: supper time bright, a few after eleven, early risers before dawn. */
const LIT: [number, number][] = [[0, 0.12], [3.5, 0.07], [4.5, 0.12], [5.5, 0.4], [6.5, 0.5], [16.5, 0.35], [18, 0.8], [19, 0.95], [21, 0.9], [22, 0.62], [23, 0.28], [24, 0.12]];
const litAt = (h: number) => { for (let i = 1; i < LIT.length; i++) if (h <= LIT[i][0]) { const [a, p] = LIT[i - 1], [b, q] = LIT[i]; return p + ((q - p) * (h - a)) / (b - a); } return 0.12; };
const nextTick = turn;

class Settlement implements System {
  readonly name = 'settlement'; private ctx!: Ctx; private root = new THREE.Group(); private anchor = { x: 0, y: 0, z: 0 }; private planner!: Planner; private live = new Map<number, Live>(); private layers!: Layers; private mat!: THREE.MeshStandardMaterial; private tu = { uLit: { value: 0.5 }, uHour: { value: 12 } };
  private main: Batch | null = null; private marks = new Map<string, Batch>(); private wheels: Batch | null = null; private rides: { inst: number; part: string; h: number }[] = []; private near!: Glow; private far!: Glow; private beams!: Glow; private wires!: THREE.LineSegments; private hub = new THREE.Vector3(); private pools!: THREE.InstancedMesh; private poolAt = NaN; private shade: Shade | null = null; private dirty = false; private sweep = 0; private farAt = NaN; private farJob: Generator<void> | null = null; private gone = false; private loading = new Set<string>(); private order: Rec[] = [];
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private p = new THREE.Vector3(); private sv = new THREE.Vector3(); private v4 = new THREE.Vector4(); private w = { x: 0, y: 0, z: 0 };

  init(ctx: Ctx) {
    this.ctx = ctx; const t = ctx.quality.tier; clearOccupied(); this.planner = new Planner(ctx, ROWS[t]); this.layers = new Layers(SIZE[t], Math.min(4, ctx.quality.anisotropy), t === 'ultra' ? undefined : ctx.renderer, t === 'high' || t === 'ultra'); this.mat = townMaterial(ctx, this.layers, this.tu);
    this.root.name = 'settlement'; this.root.userData.world = this.anchor; ctx.scene.add(this.root); const f = ctx.track.frameAt(ctx.visualS); Object.assign(this.anchor, { x: f.x, y: f.y, z: f.z });
    this.near = new Glow(ctx, this.tu.uLit, 1.6); this.far = new Glow(ctx, this.tu.uLit, 1.5); this.beams = new Glow(ctx, this.tu.uLit, 1.6); this.wires = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ name: 'settlement_wire', color: '#1d1e20', transparent: true, opacity: 0.5, depthWrite: false })); this.wires.frustumCulled = false; this.wires.visible = false; this.pools = makePools(ctx); if (t === 'low' || t === 'medium') { this.shade = new Shade(t === 'low' ? 200 : 480); this.root.add(this.shade.mesh); } this.root.add(this.pools, this.near.points, this.far.points, this.beams.points, this.wires);
    // Plan first, so that planting knows about houses before it starts; models follow in the background.
    this.stream(true); const t0 = performance.now(); for (const l of this.live.values()) { while (l.job && performance.now() - t0 < (riding() ? 6 : 350)) if (l.job.next().done) l.job = null; } void this.kits().catch((e) => console.error('[settlement] kits', e));
  }
  // ---------- models ----------
  private async kits() {
    await MeshoptSimplifier.ready; const main = new Batch('settlement', 7000, 420000, 1300000, this.mat, this.ctx.quality.tier === 'high' || this.ctx.quality.tier === 'ultra'), asphalt = await this.layer('asphalt'), gravel = await this.layer('gravel'); if (this.gone) return; this.main = main; this.root.add(main.mesh);
    const road = boxes([[0, -0.32, 0, 12.4, 0.72, 5.8, '#b9b4ac', asphalt, 2], [0, -0.36, 0, 12.4, 0.7, 7.6, '#c9b9a0', gravel, 2], [-3, 0.045, 0, 3, 0.012, 0.12, '#d9d4c4', 0, 1], [3, 0.045, 0, 3, 0.012, 0.12, '#d9d4c4', 0, 1], [0, 0.044, 2.72, 12.4, 0.01, 0.1, '#c4bfae', 0, 1], [0, 0.044, -2.72, 12.4, 0.01, 0.1, '#c4bfae', 0, 1]]), plain = boxes([[0, -0.32, 0, 12.4, 0.72, 5.8, '#b9b4ac', asphalt, 2], [0, -0.36, 0, 12.4, 0.7, 7.6, '#c9b9a0', gravel, 2]]); main.add('road12', [road, plain, plain]); main.add('lane12', Array(3).fill(boxes([[0, -0.31, 0, 12.6, 0.68, 3, '#d9d0c2', gravel, 3], [0, -0.33, 0, 12.6, 0.68, 4.2, '#c4b9a8', gravel, 3]])));
    this.skins = await loadSkins(this.ctx, this.layers); let t0 = performance.now(); for (const name in TOWN) { if (this.gone) return; main.add(name, levels(this.skins, name)); if (performance.now() - t0 > 5) { await nextTick(); t0 = performance.now(); } }
    await this.kit('props_rural', main); await this.kit('props_urban', main); await this.kit('props_life', main); main.close(); (this.wheels as Batch | null)?.close();
  }
  private async layer(set: string) { try { const t = await this.ctx.assets.texture(`${set}_a`, { srgb: true, read: true }); return this.layers.of(set, t.image as ImageBitmap); } catch { return 0; } }
  private async kit(id: string, batch: Batch) {
    if (this.loading.has(id)) return; this.loading.add(id); const h = await this.ctx.assets.load(id), landmark = id.startsWith('lm_'); let t0 = performance.now();
    for (const node of KITS[id]) {
      if (this.gone) return; if (SKIP.test(node)) continue; if (performance.now() - t0 > 5) { await nextTick(); t0 = performance.now(); }
      const rotor = node === 'wind_turbine' ? h.lods[h.lods.length - 1].getObjectByName('rotor') : null, skip = rotor ? (o: THREE.Object3D) => { for (let q: THREE.Object3D | null = o; q; q = q.parent) if (q.name === 'rotor') return true; return false; } : undefined; const src = h.lods.map((l) => flatten(l, node, this.layers, skip, id === 'props_life')).filter((g): g is THREE.BufferGeometry => !!g); if (!src.length) { console.warn('[settlement] no part', id, node); continue; }
      if (performance.now() - t0 > 5) { await nextTick(); t0 = performance.now(); }
      const low = src[src.length - 1], n = low.index!.count / 3, cut = (a: number, lo: number, hi: number) => reduce(low, Math.max(lo, Math.min(hi, Math.round(n * a)))); const k = this.skins, thin = k && THIN[node]; batch.add(node, landmark ? [src[0], low, cut(0.22, 500, 4000)] : thin ? [src[0], make(k, thin[0], 1), make(k, thin[1], 2)] : k && FAR[node] ? [src[0], n < 1000 ? low : reduce(low, 900, true), farBuilding(k, FAR[node]), farBuilding(k, FAR[node], true)] : [src[0], cut(0.26, 90, 1100), cut(0.06, 60, 170)]);
      if (rotor) { const top = h.lods[h.lods.length - 1].getObjectByName('wind_turbine')!, inv = new THREE.Matrix4(); top.updateMatrixWorld(true); this.hub.setFromMatrixPosition(rotor.matrixWorld).sub(top.position); void inv; const g = flatten(h.lods[h.lods.length - 1], 'rotor', this.layers); if (g) { const b = rotor.getWorldPosition(new THREE.Vector3()); if ((rotor as THREE.Mesh).isMesh) g.translate(-b.x, -b.y, -b.z); else g.translate(-(b.x - rotor.position.x), -(b.y - rotor.position.y), -(b.z - rotor.position.z)); g.computeBoundingBox(); g.computeBoundingSphere(); batch.add('rotor', [g, g, reduce(g, 200)]); } }
      if (id === 'props_life' && RIDES.includes(node)) { const w = (this.wheels ??= this.makeWheels()); w.add(node, [cut(0.7, 500, 3500), cut(0.2, 90, 700), cut(0.045, 24, 170)]); }
    }
    if (id === 'props_life' && this.wheels) { const w = this.wheels; for (let i = 0; i < { low: 8, medium: 16, high: 26, ultra: 36 }[this.ctx.quality.tier]; i++) { const part = RIDES[Math.floor(hash2(i, 3) * RIDES.length)]; if (w.parts.has(part)) this.rides.push({ inst: w.mesh.addInstance(w.parts.get(part)!.ids[2]), part, h: hash2(i, 9) }); } }
  }
  private makeWheels() { const b = new Batch('settlement_traffic', 40, 30000, 90000, this.mat, false); this.root.add(b.mesh); return b; }
  /** Landmark kits are big, so each comes only when one of its models is within reach. */
  private batchFor(part: string): Batch | null { for (const id of ['lm_tamil', 'lm_deccan']) if (KITS[id].includes(part)) { let b = this.marks.get(id); if (!b) { b = new Batch(id, 80, 60000, 200000, this.mat, false); this.marks.set(id, b); this.root.add(b.mesh); void MeshoptSimplifier.ready.then(() => this.kit(id, b!)).then(() => b!.close()).catch((e) => console.error('[settlement]', id, e)); } return b; } return this.main; }

  // ---------- streaming ----------
  private stream(all: boolean) {
    const s = this.ctx.visualS, R = RANGE[this.ctx.quality.tier], a = Math.floor((s - R) / CHUNK), b = Math.floor((s + R) / CHUNK), pre = Math.ceil(700 / CHUNK), far = Math.ceil(5200 / CHUNK); for (const [i, l] of this.live) if (i < a - 2 - pre || i > b + 2 + pre) if (!l.c.items.some((q) => q.far > 4000) || i < a - far || i > b + far) this.drop(i, l);
    const c = Math.floor(s / CHUNK); let made = 0; for (let k = 0; k <= Math.max(c - a, b - c) + pre; k++) for (const i of k ? [c + k, c - k] : [c]) { if (this.live.has(i) || i < a - pre || i > b + pre) continue; if (!all && made >= 1) return; made++; const ch = this.planner.plan(i), l: Live = { c: ch, recs: [], lamps: [], wires: [], job: null, done: false }; l.job = this.settle(l); this.live.set(i, l); }
    // Far landmarks: look further ahead for chunks that hold one.
    for (let k = b + pre + 1; k <= c + far; k++) for (const i of [k, 2 * c - k]) { if (this.live.has(i) || !this.hasMark(i)) continue; if (!all && made >= 1) return; made++; const ch = this.planner.plan(i), l: Live = { c: ch, recs: [], lamps: [], wires: [], job: null, done: false }; l.job = this.settle(l); this.live.set(i, l); }
  }
  private skins: Skins | null = null; private markSet: Set<number> | null = null;
  private hasMark(i: number) { this.markSet ??= new Set(this.ctx.route.features.filter((f) => f.type === 'landmark' && f.params?.node).map((f) => Math.floor((f.s0 + f.s1) / 2 / CHUNK))); return this.markSet.has(i); }
  private drop(i: number, l: Live) { for (const r of l.recs) this.free(r); l.c.undo.forEach((f) => f()); this.live.delete(i); this.order.length = 0; this.dirty = true; }
  private free(r: Rec) { if (r.inst >= 0 && r.batch) r.batch.mesh.deleteInstance(r.inst); r.inst = -1; r.batch = null; }
  /** Finds the ground under everything in a chunk, a few pieces per step. */
  private *settle(l: Live): Generator<void> {
    const T = this.ctx.terrain, rail = this.ctx.track; let n = 0; const mid = rail.frameAt(Math.max(0, (l.c.i + 0.5) * CHUNK)), ponds = l.c.items.length ? pondsNear(mid.x, mid.z, 800, mid.s) : [];
    for (const it of l.c.items) {
      if ((++n & 3) === 0) yield; if (it.y === undefined && ponds.some((q) => q.sd(it.x, it.z) > (it.part === 'egret_stand' ? 0 : -5))) continue; const f = FOOT[it.part], c = Math.cos(it.yaw), s = Math.sin(it.yaw), at = (u: number, v: number) => T.heightAt(it.x + u * c + v * s, it.z - u * s + v * c, it.s); let y = 0, pitch = 0;
      if (it.y !== undefined) y = it.y; else if (it.pitch) { const a = at(-6, 0), b = at(6, 0); y = (a + b) / 2 + it.dy + 0.12; pitch = Math.atan2(b - a, 12); if (Math.abs(pitch) > 0.24) continue; }
      else if (f[4] < 3 || f[2] - f[0] < 3) y = at(0, 0) + it.dy; else { const big = f[4] > 60 || it.far > 4000, a = at(f[0], f[1]), b = at(f[2], f[1]), d = at(f[0], f[3]), e = at(f[2], f[3]), m = at(0, 0), lo = Math.min(a, b, d, e, m), hi = Math.max(a, b, d, e, m); if (!big && hi - lo > 0.16 * Math.max(f[2] - f[0], f[3] - f[1]) + 0.35) continue; y = (lo * 2 + m) / 3 + it.dy; if (big) { y = Math.min(m, (a + b + d + e) / 4 + 6); if (it.part === 'fort_hill' && m > rail.frameAt(it.s).y + 25) y = m - 30; } }
      l.recs.push({ it, y, pitch, inst: -1, lod: -1, batch: null });
    }
    for (const q of l.c.lamps) { if ((++n & 7) === 0) yield; l.lamps.push({ l: q, y: q.y ?? T.heightAt(q.x, q.z, q.s) + q.h }); }
    for (const w of l.c.wires) { yield; const ya = T.heightAt(w.ax, w.az, w.s), yb = T.heightAt(w.bx, w.bz, w.s + 100), c = Math.cos(w.yaw), s = Math.sin(w.yaw), set = w.pole === 'ht' ? [[-4.3, 20.2], [4.3, 20.2], [-3.6, 24.2], [3.6, 24.2], [-3, 28], [3, 28], [0, 30.2]] : [[-0.65, 7.9], [0, 7.95], [0.65, 7.9]], N = w.pole === 'ht' ? 9 : 4, sag = w.pole === 'ht' ? 6 : 0.5; for (const [z, h] of set) for (let k = 0; k < N; k++) for (const e of [k, k + 1]) { const u = e / N; l.wires.push(w.ax + (w.bx - w.ax) * u + z * s, ya + (yb - ya) * u + h - sag * 4 * u * (1 - u), w.az + (w.bz - w.az) * u + z * c); } }
    l.done = true; this.order.length = 0; this.dirty = true;
  }
  /** Instance matrix of a record relative to the anchor. */
  private place(r: Rec) { const i = r.it, a = this.anchor; this.q.setFromEuler(this.e.set(0, i.yaw, r.pitch, 'YXZ')); return this.m.compose(this.p.set(i.x - a.x, r.y - a.y, i.z - a.z), this.q, this.sv.setScalar(i.scale)); }
  private lod(r: Rec, cx: number, cy: number, cz: number, k: number) {
    const i = r.it, D = Math.hypot(i.x - cx, r.y - cy, i.z - cz), reach = Math.min(i.far * (i.far > 4000 ? 1 : Math.min(1.5, 0.45 + 0.6 * k)), i.far > 4000 ? 9e9 : RANGE[this.ctx.quality.tier] * 1.7); if (D > reach * (r.inst >= 0 ? 1.06 : 1)) { if (r.inst >= 0) this.free(r); return; }
    const b = r.batch ?? this.batchFor(i.part), P = b?.parts.get(i.part); if (!b || !P) return; const q = D / Math.max(0.8, P.radius * i.scale), big = i.far > 4000, small = P.radius < 1.6, n = q < (big ? 7 : P.tris[0] > 2500 ? 5.5 : 8.5) * k && (big || D < 85 * k) ? 0 : q < (big ? 22 : small ? 46 : 18) * k && (big || D < 280 * k) ? 1 : P.ids.length > 3 && D > 330 * k ? 3 : 2;
    if (r.inst < 0) { try { r.inst = b.mesh.addInstance(P.ids[n]); } catch { return; } r.batch = b; b.mesh.setMatrixAt(r.inst, this.place(r)); const t = i.tint; b.mesh.setColorAt(r.inst, this.v4.set(((t >> 16) & 255) / 255, ((t >> 8) & 255) / 255, (t & 255) / 255, i.lit)); r.lod = n; }
    else if (n !== r.lod) { b.mesh.setGeometryIdAt(r.inst, P.ids[n]); r.lod = n; }
  }
  private rebuild() {
    const a = this.anchor; this.near.begin(); let nw = 0; for (const l of this.live.values()) if (l.done) { for (const { l: q, y } of l.lamps) this.near.add(q.x - a.x, y - a.y, q.z - a.z, q.size, q.kind, q.seed, q.color); nw += l.wires.length; } this.near.end();
    const p = new Float32Array(nw); let k = 0; for (const l of this.live.values()) if (l.done) for (let i = 0; i < l.wires.length; i += 3) { p[k++] = l.wires[i] - a.x; p[k++] = l.wires[i + 1] - a.y; p[k++] = l.wires[i + 2] - a.z; } this.wires.geometry.dispose(); this.wires.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)); this.wires.visible = nw > 0;
  }
  /** Towns and hamlets beyond the built world: only their lamps, out to the horizon. */
  private *horizon(s: number): Generator<void> {
    const { ctx } = this, t = ctx.quality.tier, reach = { low: 7000, medium: 11000, high: 15000, ultra: 20000 }[t], many = { low: 0.4, medium: 0.8, high: 1.2, ultra: 1.6 }[t], built = RANGE[t] * 0.75, tr = ctx.quality.terrainRange * 0.8, out: number[] = [], w = this.w; const L = ctx.track.length; let n = 0;
    const add = (q: number, d: number, h: number, size: number, kind: number, seed: number, color: number) => { if (q < 0 || q > L) return; ctx.track.at(q, d, 0, w); const x = w.x, z = w.z, y = Math.hypot(q - s, d) < tr ? ctx.terrain.heightAt(x, z, q) : w.y + 3 + 9 * hash2(q, d) + Math.abs(d) * 0.002; out.push(x, y + h, z, size, kind, seed, color); };
    const hue = (u: number) => (u < 0.5 ? 0xffa552 : u < 0.72 ? 0xffd2a0 : u < 0.97 ? 0xe6efff : 0x9fffc0);
    for (const T of this.planner.lights(s, reach)) { const N = Math.min(520, 26 + Math.sqrt(T.pop) * 1.1) * many; for (let i = 0; i < N; i++) { if ((++n & 7) === 0) yield; const h = (k: number) => hash2(i * 13 + k, Math.round(T.mid)), a = h(1) * 6.283, r = Math.sqrt(-Math.log(1 - 0.95 * h(2))) * 0.62, q = T.mid + Math.cos(a) * r * T.half * 1.2, d = T.dc + Math.sin(a) * r * T.R * 1.7; if (Math.abs(q - s) < built && Math.abs(d) < 330) continue; if (Math.abs(d) < 30) continue; add(q, d, 4 + 14 * h(3) ** 3 * (T.core + 0.4), 1.1 + 1.2 * h(4), h(5) < 0.55 ? 0 : 1, h(6), hue(h(7))); } }
    const R = Math.min(reach, 8000); for (let k = Math.floor((s - R) / 700); k <= (s + R) / 700; k++) for (const e of [-1, 1]) for (let j = 0; j < 3; j++) { const h = (q: number) => hash2(k * 19 + q + j * 7, e * 5 + j); if (h(1) > 0.6) continue; const q = (k + h(2)) * 700, d = e * (420 + 4600 * h(3) ** 1.6), N = 1 + Math.floor(h(4) ** 2 * 15 * many); for (let i = 0; i < N; i++) { if ((++n & 7) === 0) yield; const g = (u: number) => hash2(k * 101 + i * 17 + u, e + j * 3); add(q + (g(1) - 0.5) * 190, d + (g(2) - 0.5) * 150, 3 + 4 * g(3), 0.9 + 0.8 * g(4), g(5) < 0.4 ? 0 : 1, g(6), hue(g(7))); } }
    const a = this.anchor; this.far.begin(); for (let i = 0; i < out.length; i += 7) this.far.add(out[i] - a.x, out[i + 1] - a.y, out[i + 2] - a.z, out[i + 3], out[i + 4], out[i + 5], out[i + 6]); this.far.end();
  }
  /** Vehicles on the main street beside the line, keeping left, lamps lit after dusk. */
  private traffic(camS: number) {
    this.beams.begin(); const w = this.wheels, ctx = this.ctx; if (w) { const a = this.anchor, W = 1300; this.rides.forEach((r, i) => {
      const side = hash2(i, 1) < 0.5 ? -1 : 1, dir = hash2(i, 2) < 0.5 ? -1 : 1, v = (r.part === 'bus_state' || r.part === 'truck_lorry' ? 8.5 : 10.5) * (0.8 + 0.4 * hash2(i, 4)), u = (r.h * W + dir * v * ctx.time - camS) % W, s = camS + (((u % W) + W) % W) - W / 2, D = this.planner.street(s, side) * side, on = s > 0 && s < ctx.track.length && this.planner.density(s, D) > 0.3; w.mesh.setVisibleAt(r.inst, on); if (!on) return;
      const f = ctx.track.frameAt(s), d = D + dir * -1.45, x = f.x + f.rx * d, z = f.z + f.rz * d, y = ctx.terrain.heightAt(x, z, s) + 0.12, d2 = (this.planner.street(s + 4, side) - this.planner.street(s - 4, side)) * side / 8, hx = (f.tx + f.rx * d2) * dir, hz = (f.tz + f.rz * d2) * dir, yaw = Math.atan2(-hz, hx); this.q.setFromEuler(this.e.set(0, yaw, 0)); this.m.compose(this.p.set(x - a.x, y - a.y, z - a.z), this.q, this.sv.setScalar(1)); w.mesh.setMatrixAt(r.inst, this.m); const c = ctx.camera.position, o = ctx.origin, L = Math.hypot(x - o.x - c.x, z - o.z - c.z), P = w.parts.get(r.part)!; w.mesh.setGeometryIdAt(r.inst, P.ids[L < 45 ? 0 : L < 150 ? 1 : 2]);
      const h = P.box.max.x, two = P.box.max.z > 0.55 ? [-0.55, 0.55] : [0], cx = c.x - (x - o.x), cz = c.z - (z - o.z), towards = (cx * hx + cz * hz) / Math.max(1, L); for (const e of two) { if (towards > -0.1) this.beams.add(x + hx * h - hz * e - a.x, y + 0.85 - a.y, z + hz * h + hx * e - a.z, 0.5 + 0.9 * Math.max(0, towards), 0, 0, 0xfff0d2); else this.beams.add(x + hx * P.box.min.x - hz * e - a.x, y + 0.8 - a.y, z + hz * P.box.min.x + hx * e - a.z, 0.4, 0, 0, 0xff2614); } }); } this.beams.end();
  }

  update(ctx: Ctx) {
    const s = ctx.visualS, o = ctx.origin, cam = ctx.camera.position, cx = cam.x + o.x, cy = cam.y + o.y, cz = cam.z + o.z, a = this.anchor, jump = ctx.dt === 0 || !isFinite(this.farAt) || Math.abs(s - this.farAt) > 6000; this.tu.uLit.value = litAt(ctx.env.hourLocal);
    if (Math.hypot(cx - a.x, cz - a.z) > 2500) { const f = ctx.track.frameAt(s), dx = a.x - f.x, dy = a.y - f.y, dz = a.z - f.z; a.x = f.x; a.y = f.y; a.z = f.z; for (const l of this.live.values()) for (const r of l.recs) if (r.inst >= 0) r.batch!.mesh.setMatrixAt(r.inst, this.place(r)); this.dirty = true; this.far.points.position.x += dx; this.far.points.position.y += dy; this.far.points.position.z += dz; }
    this.stream(jump); const t0 = performance.now(), slice = jump ? 60 : ctx.dt > 0.06 || ctx.time < 3 ? 9 : 1.6; // more per frame while loading or when frames are long anyway
    for (const l of this.live.values()) { while (l.job && performance.now() - t0 < slice) if (l.job.next().done) l.job = null; if (performance.now() - t0 >= slice) break; }
    if (!this.order.length) for (const l of this.live.values()) for (const r of l.recs) this.order.push(r); const N = this.order.length, k = LODK[ctx.quality.tier], step = jump || ctx.time < 4 ? N : Math.min(N, 260); for (let i = 0; i < step; i++) { this.sweep = (this.sweep + 1) % N; this.lod(this.order[this.sweep], cx, cy, cz, k); }
    if (this.dirty && (jump || ![...this.live.values()].some((l) => l.job))) { this.dirty = false; this.rebuild(); this.poolAt = NaN; }
    if (!isFinite(this.farAt) || Math.abs(s - this.farAt) > 1800) { this.farAt = s; this.farJob = this.horizon(s); } if (this.farJob && performance.now() - t0 < 2.5) for (let i = 0; i < 6 && this.farJob; i++) if (this.farJob.next().done) { this.farJob = null; this.far.points.position.set(0, 0, 0); }
    if (!(Math.abs(s - this.poolAt) < 45) || this.poolAt !== this.poolAt) this.puddles(cx, cz, s); this.pools.visible = this.pools.count > 0 && ctx.uniforms.uLamp.value > 0.02;
    this.shade?.update(ctx); this.traffic(s); this.turn(ctx); this.near.update(ctx); this.far.update(ctx); this.beams.update(ctx);
  }
  /** Soft circles of lamp light on the ground under the nearest street lamps. */
  private puddles(cx: number, cz: number, s: number) {
    this.poolAt = s; const a = this.anchor, M = this.pools.instanceMatrix.array as Float32Array, C = this.pools.instanceColor!.array as Float32Array; let n = 0; const cap = this.pools.instanceMatrix.count; for (const l of this.live.values()) if (l.done) for (const { l: q, y } of l.lamps) { if (n >= cap) break; if (q.kind === 2 || q.h > 12 || Math.hypot(q.x - cx, q.z - cz) > 330 || (q.kind === 1 && q.seed > 0.6)) continue; const street = q.h > 5, r = street ? 11 : 5, k = (street ? 0.2 : 0.13) / 255; this.m.makeScale(r, 1, r).setPosition(q.x - a.x, y - q.h - a.y + 0.22, q.z - a.z).toArray(M, n * 16); C[n * 3] = (q.color >> 16) * k; C[n * 3 + 1] = ((q.color >> 8) & 255) * k * 0.8; C[n * 3 + 2] = (q.color & 255) * k * 0.6; n++; }
    if (this.shade) { const g = this.shade; g.begin(); for (const l of this.live.values()) if (l.done) for (const r of l.recs) { const i = r.it, f = FOOT[i.part]; if (f[4] < 1.7 || f[3] - f[1] < 1.4 || i.y !== undefined || i.far > 4000 || i.part === 'power_pole' || i.part === 'washing' || i.part === 'wire_6' || i.part.startsWith('street') || Math.hypot(i.x - cx, i.z - cz) > 340) continue; g.add(i.x - a.x, r.y - a.y - i.dy, i.z - a.z, i.yaw, f, i.scale); } g.end(); }
    this.pools.count = n; this.pools.instanceMatrix.needsUpdate = this.pools.instanceColor!.needsUpdate = true;
  }
  private spin: { r: Rec; inst: number }[] = [];
  /** Rotors of the wind farm. */
  private turn(ctx: Ctx) {
    const b = this.marks.get('lm_deccan'), P = b?.parts.get('rotor'); if (!b || !P) return; const want = this.order.filter((r) => r.it.rotor !== undefined && r.inst >= 0); for (const q of this.spin) if (q.r.inst < 0) b.mesh.deleteInstance(q.inst); this.spin = this.spin.filter((q) => q.r.inst >= 0); for (const r of want) if (!this.spin.some((q) => q.r === r)) { const inst = b.mesh.addInstance(P.ids[1]); b.mesh.setColorAt(inst, this.v4.set(1, 1, 1, 0)); this.spin.push({ r, inst }); }
    for (const { r, inst } of this.spin) { const i = r.it, a = this.anchor, c = Math.cos(i.yaw), s = Math.sin(i.yaw), h = this.hub; this.q.setFromEuler(this.e.set(ctx.time * 1.3 + i.rotor!, i.yaw, 0, 'YXZ')); this.m.compose(this.p.set(i.x - a.x + h.x * c + h.z * s, r.y - a.y + h.y, i.z - a.z - h.x * s + h.z * c), this.q, this.sv.setScalar(i.scale)); b.mesh.setMatrixAt(inst, this.m); }
  }
  setQuality(ctx: Ctx) { this.dispose(); this.gone = false; this.root = new THREE.Group(); this.main = this.wheels = null; this.marks.clear(); this.rides = []; this.spin = []; this.loading.clear(); this.order = []; this.farAt = NaN; this.markSet = null; this.init(ctx); }
  dispose() { this.gone = true; for (const [i, l] of [...this.live]) this.drop(i, l); clearOccupied(); this.main?.dispose(); this.wheels?.dispose(); for (const b of this.marks.values()) b.dispose(); this.near?.dispose(); this.far?.dispose(); this.beams?.dispose(); this.wires?.geometry.dispose(); this.pools?.dispose(); this.shade?.dispose(); this.shade = null; this.layers?.tex.dispose(); this.mat?.dispose(); this.root.removeFromParent(); }
}
function makePools(ctx: Ctx): THREE.InstancedMesh {
  const mat = new THREE.MeshBasicMaterial({ name: 'settlement_pool', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 }); mat.onBeforeCompile = (s) => { s.uniforms.uTownLamp = ctx.uniforms.uLamp; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position.xz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vP; uniform float uTownLamp;').replace('#include <color_fragment>', '#include <color_fragment>\n{ float r = clamp( 1.0 - length( vP ), 0.0, 1.0 ); diffuseColor.rgb *= r * r * uTownLamp; }').replace('#include <fog_fragment>', ''); }; mat.fog = false;
  const m = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 20).rotateX(-Math.PI / 2), mat, 160); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(480), 3); m.count = 0; m.frustumCulled = false; m.renderOrder = 4; m.castShadow = m.receiveShadow = false; return m;
}
export function createSettlementSystem(): System { return new Settlement(); }
