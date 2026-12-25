import * as THREE from 'three';
import type { AssetHandle, Ctx } from '../../core/contracts';
import { MeshoptSimplifier } from 'meshoptimizer';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { patchBaked } from '../../assets/bakedLight';

/** A placed copy of a part. Matrix is station-local; bend = [curvature, lateral offset] in the part's own direction; light = lamp rgb + sky. */
export interface Placed { m: Float32Array; x: number; y: number; z: number; bk: number; bd: number; l0: number; l1: number; l2: number; l3: number; /** 0..1 stable value for thinning by quality */ r: number; /** moving copies are refreshed every frame */ move?: (p: Placed, time: number) => boolean }
export interface PartLod { geo: THREE.BufferGeometry; mat: THREE.Material; shadow: boolean }
export interface PartSource { key: string; lods: PartLod[][]; radius: number; /** half length along X */ half: number; screens: ScreenQuad[] }
/** Corner positions (part space) of a node named "screen*": the system draws live content there. Order: bl, br, tl, tr as seen from the front. */
export interface ScreenQuad { p: THREE.Vector3[]; n: THREE.Vector3 }
export interface PoolGroup { x: number; y: number; z: number; list: Map<string, Placed[]> }

/** Per-copy bend along the curve and per-copy light, on top of the shared baked-light patch. */
export function patchPlaced(src: THREE.Material, baked: boolean, ctx: Ctx, relight = 0, swing = false): THREE.Material {
  const m = src.clone() as THREE.MeshStandardMaterial; m.userData = { ...src.userData, baked: false }; m.onBeforeCompile = () => {}; m.customProgramCacheKey = () => 'x'; const isFlat = m.name === 'stn_flat', std = 'roughness' in m, cloth = /^cloth_(?!news)/.test(m.name);
  if (!m.name.startsWith('GLASS')) patchBaked(m, ctx.uniforms, { baked }); const prev = m.onBeforeCompile.bind(m), pk = m.customProgramCacheKey();
  m.onBeforeCompile = (s, r) => {
    prev(s, r); s.uniforms.uStnLamp = ctx.uniforms.uLamp; s.uniforms.uRelight = { value: relight };
    // Walking people: legs and arms are swung by moving each limb's own axis; iBend.x carries the stride phase.
    if (swing) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 iBend; attribute vec4 iLight; attribute float aSwing; varying vec4 vIL;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvIL = iLight; transformed.x += aSwing * (cos(iBend.x) - 1.0); transformed.y += abs(aSwing) * 0.22 * max(0.0, sin(iBend.x) * sign(aSwing));');
    else s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 iBend; attribute vec4 iLight; varying vec4 vIL;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvIL = iLight; { float bx = transformed.x; transformed.x = bx * (1.0 + iBend.x * (iBend.y + transformed.z)); transformed.z -= 0.5 * iBend.x * bx * bx; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vIL; uniform float uStnLamp; uniform float uRelight;');
    // Relit parts keep the shape of their baked lamp light but take its level and colour from where they stand.
    if (relight > 0) s.fragmentShader = s.fragmentShader.replace('* 4.0 * uBakeLamp;', '* 4.0 * uBakeLamp * vIL.rgb * uRelight;');
    // Printed cloth gets its own hue on every person, so a crowd is not six people repeated.
    if (cloth) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vHue;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHue = iBend.y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vHue;').replace('#include <map_fragment>', `#include <map_fragment>
      { float a = vHue * 6.2832, c = cos(a); vec3 k = vec3(0.57735), r = diffuseColor.rgb; r = r * c + cross(k, r) * sin(a) + k * dot(k, r) * (1.0 - c); diffuseColor.rgb = clamp(r, 0.01, 1.0) * mix(0.62, 1.1, fract(vHue * 7.3)); }`); }
    if (isFlat) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aTint; attribute vec3 aSurf; varying vec3 vTint; varying vec3 vSurf;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint = aTint; vSurf = aSurf;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint; varying vec3 vSurf;').replace('#include <map_fragment>', 'diffuseColor.rgb = vTint;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vSurf.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vSurf.y;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vTint * vSurf.z * uStnLamp;'); }
    if (std) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      { vec3 wn = inverseTransformDirection(normal, viewMatrix); float w = 0.34 + 0.66 * smoothstep(-0.9, 0.9, wn.y + 0.25 * dot(normal, normalize(vViewPosition))); reflectedLight.indirectDiffuse *= vIL.a; reflectedLight.indirectSpecular *= mix(vIL.a, 1.0, 0.25);
        vec3 li = vIL.rgb * uStnLamp * (uRelight > 0.0 ? 0.22 : 1.0); reflectedLight.indirectDiffuse += li * w * diffuseColor.rgb * (1.0 - 0.8 * metalnessFactor); reflectedLight.indirectSpecular += li * material.specularColor * (0.5 * (1.0 - roughnessFactor)); }`);
  };
  m.customProgramCacheKey = () => `${pk}:placed:${baked}:${relight > 0}:${swing}:${cloth}:${isFlat}`; return m;
}
const mats = new WeakMap<Ctx, Map<string, THREE.Material>>();
function placedMat(ctx: Ctx, m: THREE.Material, baked: boolean, relight: number, swing: boolean) { let c = mats.get(ctx); if (!c) mats.set(ctx, (c = new Map())); const k = `${m.uuid}${baked}${relight.toFixed(2)}${swing}`; let o = c.get(k); if (!o) c.set(k, (o = patchPlaced(m, baked, ctx, relight, swing))); return o; }

let setMeans: Record<string, { mean?: number[] }> = {};
/** Average colours of the texture sets (for merged far materials) and the simplifier; call once before building sources. */
export async function preparePools(ctx: Ctx) { await MeshoptSimplifier.ready; setMeans = await ctx.assets.json<typeof setMeans>('textures/sets.json').catch(() => ({})); }
/** One material for everything plain: colour, roughness, metal and lamp strength live in the vertices, so a part is one draw call. */
const flat = new THREE.MeshStandardMaterial({ name: 'stn_flat' });
function toFlat(g: THREE.BufferGeometry, m: THREE.MeshStandardMaterial) {
  const n = g.getAttribute('position').count, t = new Float32Array(n * 3), q = new Float32Array(n * 3), em = m.name.startsWith('EMIT'), c = (em ? m.emissive : m.color).clone(), k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1], mean = k ? setMeans[k]?.mean : undefined; if (mean) { c.r *= mean[0] ** 2.2; c.g *= mean[1] ** 2.2; c.b *= mean[2] ** 2.2; } const metal = m.map ? (/steel|alu|cast|corr/.test(k ?? '') ? 0.7 : 0) : m.metalness, rough = m.map ? (metal ? 0.45 : 0.7) : m.roughness, e = em ? Math.min(8, m.emissiveIntensity) : 0;
  for (let i = 0; i < n; i++) { t[i * 3] = c.r; t[i * 3 + 1] = c.g; t[i * 3 + 2] = c.b; q[i * 3] = rough; q[i * 3 + 1] = metal; q[i * 3 + 2] = e; } g.setAttribute('aTint', new THREE.BufferAttribute(t, 3)); g.setAttribute('aSurf', new THREE.BufferAttribute(q, 3));
}
/** Cut a merged part down to `target` triangles for the far distance; keeps existing vertices so baked light stays valid. */
function decimate(g: THREE.BufferGeometry, target: number, sloppy: boolean): THREE.BufferGeometry {
  const ix = new Uint32Array(g.index!.array), p = g.getAttribute('position').array as Float32Array; if (ix.length / 3 <= target) return g; const r = sloppy ? MeshoptSimplifier.simplifySloppy(ix, p, 3, null, target * 3, 0.2)[0] : MeshoptSimplifier.simplify(ix, p, 3, target * 3, 0.05, ['Prune'])[0]; if (!sloppy && r.length > target * 4.2) return decimate(g, target, true); if (!r.length) return g;
  // compact: far copies are drawn often, so do not carry unused vertices
  const map = new Int32Array(p.length / 3).fill(-1), out = new Uint32Array(r.length), used: number[] = []; r.forEach((v, i) => { if (map[v] < 0) { map[v] = used.length; used.push(v); } out[i] = map[v]; }); const o = new THREE.BufferGeometry(); for (const k of Object.keys(g.attributes)) { const a = g.getAttribute(k), w = a.itemSize, f = new Float32Array(used.length * w); used.forEach((v, i) => { for (let j = 0; j < w; j++) f[i * w + j] = (a.array as Float32Array)[v * w + j]; }); o.setAttribute(k, new THREE.BufferAttribute(f, w)); } o.setIndex(new THREE.BufferAttribute(out, 1)); return o;
}
/** Clean light-weight roof for the distance (automatic reduction tears thin sheets): sheets, fascia, frames and columns to the kit's own dimensions. */
export function farRoof(ctx: Ctx, kind: 'peb' | 'shelter' | 'heritage'): PartLod {
  const P: number[] = [], N: number[] = [], C: number[] = [], T: number[] = [], S: number[] = [], I: number[] = [], len = kind === 'shelter' ? 6 : 12, q0 = kind === 'shelter' ? 1.8 : -0.3, q1 = kind === 'shelter' ? 8.2 : 10; const Z = (q: number) => { const t = ((q + 0.35) / 10.35) * 2 - 1; return kind === 'peb' ? 4.65 + 1.45 * (1 - t * t) : kind === 'shelter' ? 3.65 + Math.abs(q - 5) * 0.2 : 5.6 - Math.abs(q - 5) * 0.28; };
  const quad = (a: number[], b: number[], c: number[], d: number[], col: string, light: number, sky: number) => { const k = P.length / 3, A = new THREE.Vector3(...a), n = new THREE.Vector3(...b).sub(A).cross(new THREE.Vector3(...d).sub(A)).normalize(), t = new THREE.Color(col); for (const v of [a, b, c, d]) { P.push(...v); N.push(n.x, n.y, n.z); C.push(light, light, light * 1.02, sky); T.push(t.r, t.g, t.b); S.push(0.55, 0, 0); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); };
  const x = len / 2, n = 10, frame = kind === 'heritage' ? '#2f6b4f' : '#8b979c', top = '#a9b4b3'; for (let i = 0; i < n; i++) { const a = q0 + ((q1 - q0) * i) / n, b = q0 + ((q1 - q0) * (i + 1)) / n, ya = Z(a), yb = Z(b); const bands = kind === 'peb' ? [[-x, -0.5, top], [-0.5, 0.5, '#dfe8ea'], [0.5, x, top]] as const : [[-x, x, top]] as const; for (const [u, v, c] of bands) { quad([u, ya, -a], [v, ya, -a], [v, yb, -b], [u, yb, -b], c, 0, 1); quad([u, yb - 0.03, -b], [v, yb - 0.03, -b], [v, ya - 0.03, -a], [u, ya - 0.03, -a], '#b9beb9', 0.34, 0.3); } for (const f of len > 8 ? [-3, 3] : [-2.4, 0, 2.4]) { const h = 0.32; quad([f + 0.1, ya - h, -a], [f + 0.1, yb - h, -b], [f + 0.1, yb, -b], [f + 0.1, ya, -a], frame, 0.36, 0.3); quad([f - 0.1, yb - h, -b], [f - 0.1, ya - h, -a], [f - 0.1, ya, -a], [f - 0.1, yb, -b], frame, 0.36, 0.3); } }
  const box = (cx: number, y0: number, y1: number, cz: number, w: number, c: string) => { const a = cx - w, b = cx + w, f = cz + w, g = cz - w; quad([a, y0, f], [b, y0, f], [b, y1, f], [a, y1, f], c, 0.4, 0.4); quad([b, y0, g], [a, y0, g], [a, y1, g], [b, y1, g], c, 0.4, 0.4); quad([b, y0, f], [b, y0, g], [b, y1, g], [b, y1, f], c, 0.4, 0.4); quad([a, y0, g], [a, y0, f], [a, y1, f], [a, y1, g], c, 0.4, 0.4); };
  const cols: [number, number][] = kind === 'peb' ? [[-3, 2.4], [3, 2.4], [-3, 8.4], [3, 8.4]] : kind === 'shelter' ? [[0, 5]] : [[-3, 2.6], [3, 2.6], [-3, 7.4], [3, 7.4]]; for (const [cx, q] of cols) { box(cx, 0, 1.35, -q, 0.15, kind === 'heritage' ? '#2f6b4f' : '#6d2a22'); box(cx, 1.35, kind === 'heritage' ? 3.7 : Z(q) - 0.3, -q, kind === 'heritage' ? 0.09 : 0.14, frame); box(cx, 0, 0.32, -q, 0.3, '#a9a39a'); }
  for (const [q, dir] of [[q0 - 0.05, 1], [q1 + 0.02, -1]] as const) { const y = Z(q0), c = kind === 'heritage' ? '#d9cfae' : '#1f4f8f', z = -q, u = -x * dir, v = x * dir, h = kind === 'heritage' ? 0.4 : 0.26; quad([u, y - h, z], [v, y - h, z], [v, y + 0.06, z], [u, y + 0.06, z], c, 0.15, 0.9); quad([v, y - h, z], [u, y - h, z], [u, y + 0.06, z], [v, y + 0.06, z], c, 0.3, 0.4); }
  if (kind === 'heritage') for (const q of [2.6, 7.4]) for (const d of [1, -1]) quad([-x * d, 3.73, -q], [x * d, 3.73, -q], [x * d, 4.17, -q], [-x * d, 4.17, -q], frame, 0.36, 0.3);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array((P.length / 3) * 2), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(C), 4)); g.setAttribute('aTint', new THREE.BufferAttribute(new Float32Array(T), 3)); g.setAttribute('aSurf', new THREE.BufferAttribute(new Float32Array(S), 3)); g.setIndex(I); return { geo: g, mat: placedMat(ctx, flat, true, 0, false), shadow: true };
}
/** Flatten an asset node to plain float geometry in part space (quantised files carry a decode matrix on the node), merge what can share a material, and add a far level. */
export function sourceFrom(ctx: Ctx, key: string, h: AssetHandle, o: { pick?: (n: THREE.Object3D) => boolean; relight?: boolean; swing?: boolean; people?: boolean; cut?: (g: THREE.BufferGeometry) => THREE.BufferGeometry | null } = {}): PartSource {
  const avg = o.relight ? lampLevel(h.lods[0]) : 0, relight = avg > 0.02 ? 1 / avg : 0, pick = o.pick, screens: ScreenQuad[] = []; let last: THREE.BufferGeometry | null = null, lastBaked = false;
  const lods = h.lods.map((root, li) => { root.updateMatrixWorld(true); const out: PartLod[] = [], plain: THREE.BufferGeometry[] = []; let anyBaked = false;
    root.traverse((n) => { const me = n as THREE.Mesh; if (!me.isMesh || (pick && !pick(me))) return; let scr = false; for (let q: THREE.Object3D | null = me; q; q = q.parent) if (/^screen/i.test(q.name)) scr = true; if (scr) { if (li === 0) screens.push(quadOf(me)); return; }
      let g: THREE.BufferGeometry | null = new THREE.BufferGeometry(); const src = me.geometry, count = src.getAttribute('position').count; for (const n of ['position', 'normal', 'uv', 'color']) { const a = src.getAttribute(n); if (!a) continue; const k = a.itemSize, f = new Float32Array(count * k); for (let i = 0; i < count; i++) for (let j = 0; j < k; j++) f[i * k + j] = a.getComponent(i, j); g.setAttribute(n, new THREE.BufferAttribute(f, k)); }
      if (!g.getAttribute('uv')) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(count * 2), 2)); g.setIndex(src.index ? new THREE.BufferAttribute(new Uint32Array(src.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: count }, (_, i) => i), 1)); g.applyMatrix4(me.matrixWorld); if (o.cut) { g = o.cut(g); if (!g) return; }
      const m = me.material as THREE.MeshStandardMaterial, baked = !!src.getAttribute('color'); if (o.swing) addSwing(g);
      const keep = o.people || m.name.startsWith('GLASS') || /atlas|cloth|life|sign|poster|label/.test(m.name) || (m.map && li === 0) || m.transparent; if (keep) { out.push({ geo: g, mat: placedMat(ctx, m, baked, relight, !!o.swing), shadow: !/^(GLASS|EMIT)/.test(m.name) }); return; }
      if (!baked) { const c = new Float32Array(count * 4); for (let i = 0; i < count; i++) c[i * 4 + 3] = 1; g.setAttribute('color', new THREE.BufferAttribute(c, 4)); } else if (g.getAttribute('color').itemSize === 3) { const a = g.getAttribute('color'), c = new Float32Array(count * 4); for (let i = 0; i < count; i++) c.set([a.getX(i), a.getY(i), a.getZ(i), 1], i * 4); g.setAttribute('color', new THREE.BufferAttribute(c, 4)); } anyBaked ||= baked; toFlat(g, m); plain.push(g); });
    if (plain.length) { const g = plain.length > 1 ? mergeGeometries(plain)! : plain[0]; last = g; lastBaked = anyBaked; const tris = g.index!.count / 3, small = h.bbox.getSize(new THREE.Vector3()).length() < 4, cap = li === 2 ? (small ? 900 : 2600) : li === 1 ? (small ? 3600 : 13000) : 1e9; out.push({ geo: tris > cap ? (last = decimate(g, cap, false)) : g, mat: placedMat(ctx, flat, true, relight, !!o.swing), shadow: true }); } else if (li === h.lods.length - 1) last = null; return out; });
  void lastBaked; const L = last as THREE.BufferGeometry | null; if (L && lods.length === 3 && L.index!.count / 3 > 420) lods.push([{ geo: decimate(L, Math.min(420, Math.round(L.index!.count / 3 / 5)), true), mat: placedMat(ctx, flat, true, relight, false), shadow: false }]);
  return { key, lods, radius: h.bbox.getSize(new THREE.Vector3()).length() / 2, half: (h.bbox.max.x - h.bbox.min.x) / 2, screens };
}
/** Mean baked lamp level on upward faces, so a part can be re-lit relative to it. */
function lampLevel(root: THREE.Object3D): number { let t = 0, n = 0; root.updateMatrixWorld(true); const v = new THREE.Vector3(); root.traverse((o) => { const me = o as THREE.Mesh, c = me.isMesh && me.geometry.getAttribute('color'), nr = me.isMesh && me.geometry.getAttribute('normal'); if (!c || !nr) return; for (let i = 0; i < c.count; i += 3) { v.fromBufferAttribute(nr, i).transformDirection(me.matrixWorld); if (v.y < 0.5) continue; t += (c.getX(i) ** 2 + c.getY(i) ** 2 + c.getZ(i) ** 2) * (4 / 3); n++; } }); return n ? t / n : 0; }
/** Find where the feet and hands of a mid-stride pose are, and give every limb vertex its share of that offset. */
function addSwing(g: THREE.BufferGeometry) {
  const p = g.getAttribute('position'), a = new Float32Array(p.count), HIP = 0.92, SH = 1.38; const mean = (y0: number, y1: number, z0: number, sg: number) => { let x = 0, n = 0; for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = p.getZ(i) * sg; if (y > y0 && y < y1 && z > z0) { x += p.getX(i); n++; } } return n ? x / n : 0; };
  const fl = mean(-0.05, 0.12, 0.0, 1) - 0.04, fr = mean(-0.05, 0.12, 0.0, -1) - 0.04, hl = mean(0.68, 0.95, 0.17, 1), hr = mean(0.68, 0.95, 0.17, -1);
  for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = p.getZ(i), s = Math.min(1, Math.abs(z) / 0.05); if (y < HIP && Math.abs(z) < 0.21) a[i] = (z > 0 ? fl : fr) * s * Math.min(1, (HIP - y) / HIP); if (y > 0.62 && y < SH && Math.abs(z) > 0.18 && Math.abs(z) < 0.32) a[i] = 0.5 * (z > 0 ? hl : hr) * Math.min(1, (SH - y) / (SH - 0.8)) * Math.min(1, (Math.abs(z) - 0.18) / 0.05); }
  g.setAttribute('aSwing', new THREE.BufferAttribute(a, 1));
}
function quadOf(me: THREE.Mesh): ScreenQuad {
  me.updateWorldMatrix(true, false); const p = me.geometry.getAttribute('position'), uv = me.geometry.getAttribute('uv'), v = (i: number) => new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(me.matrixWorld); const n = new THREE.Vector3().fromBufferAttribute(me.geometry.getAttribute('normal'), 0).transformDirection(me.matrixWorld);
  const pts = Array.from({ length: p.count }, (_, i) => v(i)), c = pts.reduce((a, b) => a.add(b), new THREE.Vector3()).divideScalar(pts.length); void uv;
  // Derive corners from the facing direction rather than UVs: up is +Y, right is up x normal.
  const right = new THREE.Vector3(0, 1, 0).cross(n).normalize(), up = n.clone().cross(right).normalize(); let a = 0, b = 0; for (const q of pts) { const e = q.clone().sub(c); a = Math.max(a, Math.abs(e.dot(right))); b = Math.max(b, Math.abs(e.dot(up))); }
  const k = (i: number, j: number) => c.clone().addScaledVector(right, i * a).addScaledVector(up, j * b).addScaledVector(n, 0.004); return { p: [k(-1, -1), k(1, -1), k(-1, 1), k(1, 1)], n };
}

class InstSet {
  mesh: THREE.InstancedMesh; bend: THREE.InstancedBufferAttribute; light: THREE.InstancedBufferAttribute; cap: number; n = 0;
  constructor(private p: PartLod, private root: THREE.Object3D, cap: number) { this.cap = cap; const g = new THREE.BufferGeometry(); g.setIndex(p.geo.index); for (const k of Object.keys(p.geo.attributes)) g.setAttribute(k, p.geo.attributes[k]); this.bend = new THREE.InstancedBufferAttribute(new Float32Array(cap * 2), 2); this.light = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); for (const a of [this.bend, this.light]) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('iBend', this.bend); g.setAttribute('iLight', this.light); const m = (this.mesh = new THREE.InstancedMesh(g, p.mat, cap)); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.castShadow = p.shadow; m.receiveShadow = true; m.count = 0; m.visible = false; root.add(m); }
  grow(): InstSet { this.root.remove(this.mesh); this.mesh.dispose(); return new InstSet(this.p, this.root, this.cap * 2); }
}
/** Draws every placed part of all nearby stations with one instanced call per part, detail level and material. */
export class PartPool {
  private sets: InstSet[][] = []; private heavy = 1;
  constructor(readonly src: PartSource, private root: THREE.Object3D, private maxShadowLod: number) { this.heavy = Math.min(1, Math.sqrt(26000 / Math.max(1, src.lods[0].reduce((a, p) => a + p.geo.index!.count / 3, 0)))); this.sets = src.lods.map((l) => l.map((p) => new InstSet(p, root, 16))); }
  count(k: string, m: Map<string, number>) { this.sets.forEach((l, i) => { for (const s of l) if (s.n) m.set(`${k}/${i}`, (m.get(`${k}/${i}`) ?? 0) + (s.n * s.mesh.geometry.index!.count) / 3); }); }
  dispose() { for (const l of this.sets) for (const s of l) { this.root.remove(s.mesh); s.mesh.dispose(); } }
  fill(groups: PoolGroup[], anchor: { x: number; y: number; z: number }, cam: THREE.Vector3, planes: THREE.Plane[], q: { lod0: number; lod1: number; far: number; keep: number }, time: number) {
    const R = this.src.radius, nl = this.src.lods.length, k = Math.max(0.35, Math.min(1.3, R / 2.2)) * this.heavy, d0 = q.lod0 * k + R * 0.5, d1 = q.lod1 * k * 0.5 + R * 0.6, far = Math.min(q.far, 60 + R * 260); for (const l of this.sets) for (const s of l) s.n = 0;
    for (const g of groups) { const list = g.list.get(this.src.key); if (!list) continue; const ox = g.x - anchor.x, oy = g.y - anchor.y, oz = g.z - anchor.z;
      for (const p of list) { if (p.r > q.keep) continue; if (p.move && !p.move(p, time)) continue; const x = p.x + ox, y = p.y + oy, z = p.z + oz, dist = Math.hypot(x - cam.x, y - cam.y, z - cam.z); if (dist - R > far) continue; let ok = true; if (dist > R + 24) for (const f of planes) if (f.normal.x * x + f.normal.y * y + f.normal.z * z + f.constant < -R - 9) { ok = false; break; } if (!ok) continue;
        const li = Math.min(nl - 1, dist < d0 ? 0 : dist < d1 ? 1 : dist < d1 * 2 ? 2 : 3), sets = this.sets[li]; for (let i = 0; i < sets.length; i++) { let s = sets[i]; if (s.n >= s.cap) { const a = s.mesh.instanceMatrix.array, b = s.bend.array, c = s.light.array, n = s.n; s = sets[i] = s.grow(); s.mesh.instanceMatrix.array.set(a); s.bend.array.set(b); s.light.array.set(c); s.n = n; }
          const o = s.n * 16, a = s.mesh.instanceMatrix.array; for (let j = 0; j < 12; j++) a[o + j] = p.m[j]; a[o + 12] = x; a[o + 13] = y; a[o + 14] = z; a[o + 15] = 1; const b = s.bend.array; b[s.n * 2] = p.bk; b[s.n * 2 + 1] = p.bd; const l = s.light.array, e = s.n * 4; l[e] = p.l0; l[e + 1] = p.l1; l[e + 2] = p.l2; l[e + 3] = p.l3; s.n++; } } }
    this.sets.forEach((l, li) => { for (const s of l) { s.mesh.visible = s.n > 0; s.mesh.count = s.n; s.mesh.castShadow = li <= this.maxShadowLod && s.mesh.castShadow; if (s.n) { for (const a of [s.mesh.instanceMatrix, s.bend, s.light]) { a.clearUpdateRanges(); a.addUpdateRange(0, s.n * a.itemSize); a.needsUpdate = true; } } } });
  }
}
