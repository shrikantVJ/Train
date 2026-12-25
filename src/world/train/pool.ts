import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { Ctx, Uniforms } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';
import { smooth } from '../../core/rng';
import type { Livery } from './consist';

/** What can move on one vehicle this frame. Angles in radians. */
export interface RigState { spin: number; /** front-left, front-right, rear-left, rear-right, 0 shut to 1 folded back */ doors: number[]; panto: number; pantoY: number; /** last vehicle: shows the LV board and tail lamps the model may have */ last: boolean }
export const REST: RigState = { last: false, spin: 0, doors: [0, 0, 0, 0], panto: 0, pantoY: 0 };
interface Rig { kind: 'wheel' | 'door' | 'panto' | 'last'; pivot: THREE.Vector3; sign: number; door: number; stage: 'lower' | 'upper' | 'head' | ''; end: string; /** plug door: metres it slides along the car, else it swings */ slide?: number }
interface Part { im: THREE.InstancedMesh; local: THREE.Matrix4; rig: number }
interface Lod { parts: Part[]; rigs: Rig[]; count: number; lamp: THREE.InstancedBufferAttribute; ends: THREE.InstancedBufferAttribute; cell: THREE.InstancedBufferAttribute; tris: number }

/** Pantograph linkage found in the model: angles are solved, not authored. */
export interface PantoLinkage { hinge: THREE.Vector3; knee: THREE.Vector3; head: THREE.Vector3; /** contact strip above the head pivot */ top: number }

const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), T1 = new THREE.Matrix4(), T2 = new THREE.Matrix4(), V = new THREE.Vector3();
const about = (out: THREE.Matrix4, p: THREE.Vector3, axis: 'y' | 'z', a: number) => { if (axis === 'y') out.makeRotationY(a); else out.makeRotationZ(a); T1.makeTranslation(p.x, p.y, p.z); T2.makeTranslation(-p.x, -p.y, -p.z); return out.premultiply(T1).multiply(T2); };

/**
 * Every copy of one vehicle model, drawn with one instanced call per material and detail level. The baked lamp light is scaled
 * by a per-instance colour, so each coach has its own lights although all share a program and a draw call.
 */
export class VehiclePool {
  readonly group = new THREE.Group(); private lods: Lod[] = []; private mats: THREE.Material[] = []; private shadowOnly: Lod | null = null; link: PantoLinkage | null = null; private base = 0; lodCount = 0; /** model brings its own last-vehicle board */ hasTail = false; /** model brings its own coupler heads */ hasCoupler = false;
  readonly emit = new Map<string, THREE.Box3>();
  constructor(private ctx: Ctx, readonly id: string, private cap: number, private livery: Livery | null, private boards: THREE.Texture | null, private means: Record<string, { mean?: number[] }> = {}) { this.group.name = `pool:${id}`; }

  /** far: a very light model for the far end of the train, picked with detail level 3 */
  setModel(lods: THREE.Object3D[]): void {
    this.clear(); const cache = new Map<string, THREE.Material>(); this.base = (lods[0].userData.level as number | undefined) ?? 0; this.lodCount = lods.length; this.link = this.findLink(lods[0], (lods[0].updateMatrixWorld(true), lods[0].matrixWorld.clone().invert()));
    this.lods = lods.map((o, i) => this.build(o, cache, i + this.base)); if (this.ctx.quality.shadows) this.shadowOnly = this.shadowOf(lods[Math.max(0, Math.min(lods.length - 1, 2 - this.base))], cache); this.end();
  }
  /** Which level a caller's absolute number means here: light files may start at level 1 or 2. */
  private at(level: number) { return Math.min(this.lodCount - 1, Math.max(0, level - this.base)); }
  private build(root: THREE.Object3D, cache: Map<string, THREE.Material>, li: number): Lod {
    root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), n = this.cap, thrifty = li === 1 && (this.ctx.quality.tier === 'medium' || this.ctx.quality.tier === 'low'), plain = new Map<number, THREE.BufferGeometry[]>();
    const lamp = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3), ends = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), cell = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); for (const a of [lamp, ends, cell]) a.setUsage(THREE.DynamicDrawUsage);
    const lod: Lod = { parts: [], rigs: [], count: 0, lamp, ends, cell, tris: 0 }, rigOf = new Map<THREE.Object3D, number>();
    root.traverse((o) => {
      const mesh = o as THREE.Mesh; if (!mesh.isMesh) return; const mat = (Array.isArray(mesh.material) ? mesh.material[0] : mesh.material) as THREE.MeshStandardMaterial; const glass = mat.name.startsWith('GLASS'), emit = mat.name.startsWith('EMIT');
      const local = inv.clone().multiply(mesh.matrixWorld); let rig = -1;
      for (let p: THREE.Object3D | null = mesh; p && p !== root; p = p.parent) { const k = this.classify(p, root, inv); if (k) { if (!rigOf.has(p)) { rigOf.set(p, lod.rigs.length); lod.rigs.push(k); } rig = rigOf.get(p)!; break; } }
      // Far copies are one draw call in plain colours. Phones also get that for the small stuff (frames, pipes, doors) of the near copy.
      const skin = /livery_[ab]|roof|__cab$/.test(mat.name) || (!!mat.map && !mat.name.startsWith('T_')) || /DECAL|BOARD/i.test(mat.name);
      if (li >= 2 || (thrifty && !emit && !skin && !(glass && rig < 0))) { const st = li >= 2 && rig >= 0 ? lod.rigs[rig] : null; if (st?.kind === 'last') return; if (st) { this.pose(st, RAISED, M2); local.premultiply(M2); } const k = li >= 2 ? -1 : rig; let l = plain.get(k); if (!l) plain.set(k, (l = [])); l.push(this.plain(mesh.geometry, mat, local, k < 0 ? null : lod.rigs[k])); return; }
      const g = new THREE.BufferGeometry(); g.index = mesh.geometry.index; for (const [k, a] of Object.entries(mesh.geometry.attributes)) g.setAttribute(k, a); g.setAttribute('aLamp', lamp); g.setAttribute('aEnds', ends); g.setAttribute('aCell', cell);
      const board = this.nameUp(mesh, root, /^coachboard/); const m = this.material(mat, !!mesh.geometry.getAttribute('color'), board, cache, emit ? local : null);
      if (emit && !this.emit.has(mat.name + li)) { if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox(); const b = mesh.geometry.boundingBox!.clone().applyMatrix4(local), q = this.emit.get(mat.name); if (q) q.union(b); else this.emit.set(mat.name, b); }
      this.part(lod, g, m, local, rig, n, glass);
    });
    for (const [rig, l] of plain) { const g = l.length > 1 ? mergeGeometries(l)! : l[0]; g.setAttribute('aLamp', lamp); g.setAttribute('aEnds', ends); g.setAttribute('aCell', cell); this.part(lod, g, this.material(PLAIN, true, false, cache, null), new THREE.Matrix4(), rig, n, false); }
    root.traverse((o) => { if (/^cbc_head/.test(o.name)) this.hasCoupler = true; });
    return lod;
  }
  private part(lod: Lod, g: THREE.BufferGeometry, m: THREE.Material, local: THREE.Matrix4, rig: number, n: number, glass: boolean) { const im = new THREE.InstancedMesh(g, m, n); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.frustumCulled = false; im.castShadow = false; im.receiveShadow = true; im.matrixAutoUpdate = false; im.renderOrder = glass ? 3 : 0; lod.tris += (g.index ? g.index.count : g.attributes.position.count) / 3; lod.parts.push({ im, local, rig }); this.group.add(im); }
  /** Geometry in vehicle space with colour, roughness and metal in the vertices. Glass becomes a dark pane that glows with the coach lights. */
  private plain(src: THREE.BufferGeometry, m: THREE.MeshStandardMaterial, local: THREE.Matrix4, rig: Rig | null): THREE.BufferGeometry {
    void rig; const n = src.getAttribute('position').count, g = new THREE.BufferGeometry(), get = (k: string, w: number) => { const a = src.getAttribute(k), f = new Float32Array(n * w); if (a) for (let i = 0; i < n; i++) for (let j = 0; j < w; j++) f[i * w + j] = j < a.itemSize ? a.getComponent(i, j) : 1; return new THREE.BufferAttribute(f, w); };
    g.setAttribute('position', get('position', 3)); g.setAttribute('normal', get('normal', 3)); g.applyMatrix4(local); const col = get('color', 4); if (!src.getAttribute('color')) for (let i = 0; i < n; i++) col.setXYZW(i, 0, 0, 0, 1); g.setAttribute('color', col);
    const c = m.color.clone(), pane = /^(GLASS|FROST|TINT)/.test(m.name), k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1], mean = k ? this.means[k]?.mean : undefined; if (this.livery) { if (/__livery_a/.test(m.name)) c.set(this.livery.a); else if (/__livery_b/.test(m.name)) c.set(this.livery.b); else if (/__livery_c/.test(m.name) && this.livery.c) c.set(this.livery.c); else if (/__livery_d/.test(m.name) && this.livery.d) c.set(this.livery.d); } if (mean) { c.r *= mean[0] ** 2.2; c.g *= mean[1] ** 2.2; c.b *= mean[2] ** 2.2; } if (pane) c.setRGB(0.012, 0.015, 0.018);
    const metal = pane ? 0 : k ? (/steel|alu|cast|corr/.test(k) ? 0.6 : 0) : m.metalness, rough = pane ? 0.12 : k ? (metal ? 0.5 : /livery/.test(m.name) ? 0.42 : 0.7) : m.roughness, glow = pane && /^(lhb|icf|emu|vande)_/.test(this.id) && !/eog/.test(this.id) ? 0.5 : 0, t = new Float32Array(n * 3), q = new Float32Array(n * 3); for (let i = 0; i < n; i++) { t[i * 3] = c.r; t[i * 3 + 1] = c.g; t[i * 3 + 2] = c.b; q[i * 3] = rough; q[i * 3 + 1] = metal; q[i * 3 + 2] = glow; }
    g.setAttribute('aTint', new THREE.BufferAttribute(t, 3)); g.setAttribute('aSurf', new THREE.BufferAttribute(q, 3)); g.setIndex(src.index ? new THREE.BufferAttribute(new Uint32Array(src.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); return g;
  }
  /** One light closed shape per vehicle throws the shadow for every detail level. It is skipped when the camera itself draws. */
  private shadowOf(root: THREE.Object3D, cache: Map<string, THREE.Material>): Lod {
    const l = this.build(root, cache, 9); for (const p of l.parts) { const im = p.im; im.castShadow = true; im.receiveShadow = false; im.material = this.shadowMat(cache); im.onBeforeRender = () => { im.count = 0; }; im.onAfterRender = () => { im.count = l.count; }; im.onBeforeShadow = () => { im.count = l.count; }; } return l;
  }
  private nameUp(o: THREE.Object3D, root: THREE.Object3D, re: RegExp): boolean { for (let p: THREE.Object3D | null = o; p && p !== root; p = p.parent) if (re.test(p.name)) return true; return false; }
  private box(o: THREE.Object3D, inv: THREE.Matrix4) { return new THREE.Box3().setFromObject(o).applyMatrix4(inv); }
  private pivotOf(o: THREE.Object3D, inv: THREE.Matrix4, fallback: THREE.Vector3): THREE.Vector3 {
    const u = o.userData.pivot as number[] | undefined; if (u && u.length === 3) return new THREE.Vector3(u[0], u[1], u[2]);
    // A node that still has children kept its own origin; a lone quantized mesh had its origin moved to its centre.
    return !(o as THREE.Mesh).isMesh && Math.abs(o.scale.x - 1) < 1e-4 ? o.getWorldPosition(new THREE.Vector3()).applyMatrix4(inv) : fallback;
  }
  private classify(o: THREE.Object3D, _root: THREE.Object3D, inv: THREE.Matrix4): Rig | null {
    const base = { sign: 1, door: 0, stage: '' as const, end: '' };
    if (/^wheelset_?\d+$/.test(o.name)) return { ...base, kind: 'wheel', pivot: this.box(o, inv).getCenter(new THREE.Vector3()) };
    if (/^door_[fr][lr]$/.test(o.name)) { const b = this.box(o, inv), c = b.getCenter(new THREE.Vector3()), f = c.x > 0; return { ...base, kind: 'door', pivot: this.pivotOf(o, inv, new THREE.Vector3(f ? b.max.x : b.min.x, c.y, c.z)), sign: (f ? 1 : -1) * (c.z < 0 ? 1 : -1), door: (f ? 0 : 2) + (c.z < 0 ? 0 : 1), slide: o.userData.slide as number | undefined }; }
    if (/^(lv_board|tail_lamps)$/.test(o.name)) { this.hasTail = true; return { ...base, kind: 'last', pivot: new THREE.Vector3() }; }
    const p = /^panto_(front|rear)_(lower|upper|head)$/.exec(o.name); if (p) return { ...base, kind: 'panto', pivot: new THREE.Vector3(), stage: p[2] as 'lower', end: p[1] };
    return null;
  }
  /** Reads hinge, knee and head positions of the raised (rear) pantograph from the model. */
  private findLink(root: THREE.Object3D, inv: THREE.Matrix4): PantoLinkage | null {
    const g = (k: string) => root.getObjectByName(`panto_rear_${k}`), lo = g('lower'), up = g('upper'), he = g('head'); if (!lo || !up || !he) return null;
    const bl = this.box(lo, inv), bh = this.box(he, inv), headC = bh.getCenter(new THREE.Vector3()), far = Math.abs(bl.max.x - headC.x) > Math.abs(bl.min.x - headC.x); // The knee is at the end of the lower arm away from the head; its foot is under the head.
    const foot = new THREE.Vector3(far ? bl.min.x : bl.max.x, bl.min.y + 0.06, headC.z), knee = new THREE.Vector3(far ? bl.max.x : bl.min.x, bl.max.y - 0.05, headC.z);
    return { hinge: this.pivotOf(lo, inv, foot), knee: this.pivotOf(up, inv, knee), head: this.pivotOf(he, inv, headC), top: Math.max(0, bh.max.y - this.pivotOf(he, inv, headC).y) };
  }
  private shadowMat(cache: Map<string, THREE.Material>): THREE.Material { let m = cache.get('shadow'); if (!m) { m = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide }); m.shadowSide = THREE.DoubleSide; cache.set('shadow', m); this.mats.push(m); } return m; }
  private material(src: THREE.MeshStandardMaterial, baked: boolean, board: boolean, cache: Map<string, THREE.Material>, emitLocal: THREE.Matrix4 | null): THREE.Material {
    const key = `${src.uuid}|${board}|${emitLocal ? emitLocal.elements.map((e) => e.toFixed(3)).join() : ''}`; const old = cache.get(key); if (old) return old;
    const m = src.clone(), u: Uniforms = this.ctx.uniforms; m.name = src.name; m.userData = { baked: false }; m.onBeforeCompile = () => {}; if (this.livery) { if (/__livery_a/.test(m.name)) m.color.set(this.livery.a); else if (/__livery_b/.test(m.name)) m.color.set(this.livery.b); else if (/__livery_c/.test(m.name) && this.livery.c) m.color.set(this.livery.c); else if (/__livery_d/.test(m.name) && this.livery.d) m.color.set(this.livery.d); }
    if (board && this.boards) { m.map = this.boards; m.color.set(1, 1, 1); m.roughness = 0.55; m.metalness = 0; m.normalMap = m.roughnessMap = m.metalnessMap = m.aoMap = null; }
    if (!m.name.startsWith('GLASS')) patchBaked(m, u, { baked }); else m.envMapIntensity = 1.6;
    // Lights that only burn at one end of the vehicle: x weights for front and rear come from aEnds (head front, head rear, tail front, tail rear).
    const gate = /head/i.test(m.name) ? 'aEnds.xy' : /marker/i.test(m.name) ? 'aEnds.xy' : /tail/i.test(m.name) ? 'aEnds.zw' : '';
    const prev = m.onBeforeCompile.bind(m), pk = m.customProgramCacheKey.call(m), row = { value: new THREE.Vector4() }; if (emitLocal) { const e = emitLocal.elements; row.value.set(e[0], e[4], e[8], e[12]); }
    m.onBeforeCompile = (s, r) => {
      prev(s, r); s.uniforms.uRowX = row;
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec3 aLamp; varying vec3 vTrLamp;${board ? ' attribute vec2 aCell;' : ''}${gate ? ' attribute vec4 aEnds; uniform vec4 uRowX;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvTrLamp = aLamp;${gate ? ` { float lx = dot(uRowX, vec4(position, 1.0)); vTrLamp = vec3(lx > 0.0 ? (${gate}).x : (${gate}).y); }` : ''}`);
      if (board) s.vertexShader = s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = (clamp(uv, 0.01, 0.99) + aCell) * vec2(0.125, 0.125);');
      s.fragmentShader = s.fragmentShader.includes('uniform float uBakeLamp;') ? s.fragmentShader.replace('uniform float uBakeLamp;', 'varying vec3 vTrLamp;\n#define uBakeLamp vTrLamp\n') : s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTrLamp;');
      if (src === PLAIN) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aTint, aSurf; varying vec3 vTint, vSurf;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint = aTint; vSurf = aSurf;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint, vSurf;').replace('#include <map_fragment>', 'diffuseColor.rgb = vTint;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vSurf.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vSurf.y;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vTrLamp * vSurf.z;'); }
      if (board) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * 0.16 * min(vTrLamp, vec3(1.0));');
    };
    m.customProgramCacheKey = () => `tr:${pk}:${gate}:${board}:${src === PLAIN}`; cache.set(key, m); this.mats.push(m); return m;
  }
  begin(): void { for (const l of this.lods) l.count = 0; if (this.shadowOnly) this.shadowOnly.count = 0; }
  add(world: THREE.Matrix4, lodIndex: number, lamp: THREE.Color, st: RigState, ends: readonly number[], cell: number): void { const l = this.lods[this.at(lodIndex)]; if (l) this.put(l, this.cap, world, lamp, st, ends, cell); }
  /** The only thing that throws a shadow; also used alone while the camera sits inside the coach. */
  addShadow(world: THREE.Matrix4, st: RigState): void { if (this.shadowOnly) this.put(this.shadowOnly, this.cap, world, BLACK, st, ZERO, 0); }
  private put(l: Lod, cap: number, world: THREE.Matrix4, lamp: THREE.Color, st: RigState, ends: readonly number[], cell: number) {
    if (l.count >= cap) return; const i = l.count++; l.lamp.setXYZ(i, lamp.r, lamp.g, lamp.b); l.ends.setXYZW(i, ends[0], ends[1], ends[2], ends[3]); l.cell.setXY(i, cell % 8, Math.floor(cell / 8));
    for (const p of l.parts) { if (p.rig < 0) M.multiplyMatrices(world, p.local); else { this.pose(l.rigs[p.rig], st, M2); M.multiplyMatrices(world, M2).multiply(p.local); } M.toArray(p.im.instanceMatrix.array, i * 16); }
  }
  private pose(r: Rig, st: RigState, out: THREE.Matrix4) {
    if (r.kind === 'last') return st.last ? out.identity() : out.makeScale(0, 0, 0);
    if (r.kind === 'wheel') return about(out, r.pivot, 'z', st.spin);
    if (r.kind === 'door' && r.slide) { const t = st.doors[r.door]; /* out of its frame first, then along the side */ return out.makeTranslation(r.slide * smooth(0.22, 1, t), 0, (r.door % 2 ? 1 : -1) * 0.078 * smooth(0, 0.25, t)); }
    if (r.kind === 'door') return about(out, r.pivot, 'y', r.sign * st.doors[r.door] * 1.5);
    const k = this.link; if (!k || r.end !== 'rear' || st.panto <= 0.001) return out.identity(); const sol = solvePanto(k, k.head.y + (st.pantoY - k.top - k.head.y) * st.panto);
    about(out, k.hinge, 'z', sol.lower); if (r.stage === 'lower') return out; V.copy(k.knee); M.copy(out); about(T3, V, 'z', sol.upper); out.copy(M).multiply(T3); if (r.stage === 'upper') return out; about(T3, k.head, 'z', -sol.lower - sol.upper); return out.multiply(T3);
  }
  end(): void { for (const l of this.shadowOnly ? [...this.lods, this.shadowOnly] : this.lods) { for (const p of l.parts) { p.im.count = l.count; p.im.visible = l.count > 0; if (l.count) { p.im.instanceMatrix.clearUpdateRanges(); p.im.instanceMatrix.addUpdateRange(0, l.count * 16); p.im.instanceMatrix.needsUpdate = true; } } if (l.count) l.lamp.needsUpdate = l.ends.needsUpdate = l.cell.needsUpdate = true; } }
  trisOf(i: number): number { return this.lods[this.at(i)]?.tris ?? 0; }
  private clear() { for (const l of this.shadowOnly ? [...this.lods, this.shadowOnly] : this.lods) for (const p of l.parts) { this.group.remove(p.im); p.im.dispose(); } this.mats.forEach((m) => m.dispose()); this.mats = []; this.lods = []; this.shadowOnly = null; this.emit.clear(); }
  dispose(): void { this.clear(); this.group.removeFromParent(); }
}
const PLAIN = new THREE.MeshStandardMaterial({ name: 'veh_plain' }), RAISED: RigState = { last: false, spin: 0, doors: [0, 0, 0, 0], panto: 1, pantoY: 5.6 };
const T3 = new THREE.Matrix4(), BLACK = new THREE.Color(0, 0, 0), ZERO = [0, 0, 0, 0];
const SOL = { lower: 0, upper: 0 };
/** Two-bar linkage in the XY plane: rotate the lower arm about the hinge and the upper arm about the knee until the head reaches y, straight above where it rests. */
export function solvePanto(k: PantoLinkage, y: number): { lower: number; upper: number } {
  const ax = k.knee.x - k.hinge.x, ay = k.knee.y - k.hinge.y, bx = k.head.x - k.knee.x, by = k.head.y - k.knee.y, L1 = Math.hypot(ax, ay), L2 = Math.hypot(bx, by), tx = k.head.x - k.hinge.x, ty = y - k.hinge.y, d = Math.min(Math.hypot(tx, ty), (L1 + L2) * 0.999), base = Math.atan2(ty, tx), c = Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))), side = ax * (k.head.y - k.hinge.y) - ay * (k.head.x - k.hinge.x) > 0 ? -1 : 1;
  const a1 = base + side * c, kx = k.hinge.x + L1 * Math.cos(a1), ky = k.hinge.y + L1 * Math.sin(a1), hx = k.hinge.x + d * Math.cos(base), hy = k.hinge.y + d * Math.sin(base), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
  SOL.lower = wrap(a1 - Math.atan2(ay, ax)); SOL.upper = wrap(Math.atan2(hy - ky, hx - kx) - Math.atan2(by, bx) - SOL.lower); return SOL;
}
