import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { PLAIN } from './coachMaterial';
import type { Layout } from './layout';

/** One mesh cut exactly at the bay lines, triangles sorted by bay, so any run of bays is one index range. */
interface Cut { mesh: THREE.Mesh; at: Uint32Array; box: THREE.Box3[] }
const inStatic = (o: THREE.Object3D | null): boolean => { for (; o; o = o.parent) if (/^static/.test(o.name)) return true; return false; };

function cut(mesh: THREE.Mesh, toBody: THREE.Matrix4, l: Layout): Cut {
  const src = mesh.geometry, n = src.attributes.position.count, names = Object.keys(src.attributes), W = names.map((k) => src.attributes[k].itemSize), data = names.map((k, a) => { const q = src.attributes[k], w = W[a], f: number[] = new Array(n * w); for (let i = 0; i < n; i++) for (let j = 0; j < w; j++) f[i * w + j] = q.getComponent(i, j); return f; });
  const m = toBody.clone().multiply(mesh.matrixWorld).elements, P = data[names.indexOf('position')], xs: number[] = []; const bx = (i: number) => m[0] * P[i * 3] + m[4] * P[i * 3 + 1] + m[8] * P[i * 3 + 2] + m[12]; for (let i = 0; i < n; i++) xs.push(bx(i));
  const x0 = l.firstX - l.pitch / 2, last = l.bays - 1, bayOf = (x: number) => Math.min(last, Math.max(0, Math.floor((x - x0) / l.pitch))), by: number[][] = Array.from({ length: l.bays }, () => []);
  const lerp = (a: number, b: number, x: number) => { const t = (x - xs[a]) / (xs[b] - xs[a]), k = xs.length; data.forEach((f, q) => { const w = W[q]; for (let j = 0; j < w; j++) f.push(f[a * w + j] + (f[b * w + j] - f[a * w + j]) * t); }); xs.push(x); return k; };
  const put = (a: number, b: number, c: number) => {
    const lo = Math.min(xs[a], xs[b], xs[c]), hi = Math.max(xs[a], xs[b], xs[c]), k = bayOf(lo + 1e-4), edge = x0 + (k + 1) * l.pitch; if (k >= last || hi <= edge + 1e-4) { by[k].push(a, b, c); return; }
    // turn the triangle so that one corner stands alone on its side of the line
    const s = [a, b, c].map((i) => xs[i] > edge), alone = s[0] === s[1] ? 2 : s[1] === s[2] ? 0 : 1, [p, q, r] = [[a, b, c], [b, c, a], [c, a, b]][alone], u = lerp(p, q, edge), v = lerp(p, r, edge); xs[u] = xs[v] = edge;
    if (s[alone]) { put(p, u, v); by[k].push(u, q, r, u, r, v); } else { by[k].push(p, u, v); put(u, q, r); put(u, r, v); }
  };
  const ix = src.index; for (let t = 0, e = ix ? ix.count : n; t < e; t += 3) ix ? put(ix.getX(t), ix.getX(t + 1), ix.getX(t + 2)) : put(t, t + 1, t + 2);
  const g = new THREE.BufferGeometry(), at = new Uint32Array(l.bays + 1), all = new Uint32Array(by.reduce((q, b) => q + b.length, 0)), v = new THREE.Vector3(); names.forEach((k, i) => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(data[i]), W[i])));
  const box = by.map((b, i) => { all.set(b, at[i]); at[i + 1] = at[i] + b.length; const B = new THREE.Box3(); for (const q of b) B.expandByPoint(v.set(P[q * 3], P[q * 3 + 1], P[q * 3 + 2])); return B; }); g.setIndex(new THREE.BufferAttribute(all, 1)); mesh.geometry = g; return { mesh, at, box };
}
function show(c: Cut, a: number, b: number) { const n = b > a ? c.at[b] - c.at[a] : 0; c.mesh.visible = n > 0; if (!n) return; c.mesh.geometry.setDrawRange(c.at[a], n); const B = new THREE.Box3(); for (let i = a; i < b; i++) B.union(c.box[i]); c.mesh.geometry.boundingSphere = B.getBoundingSphere(new THREE.Sphere()); }

/** The light coach as one mesh in plain colours (average of each texture set); lamps stay separate so they can glow. */
function flatten(meshes: THREE.Mesh[], toRoot: THREE.Matrix4, means: Means): THREE.Mesh | null {
  const parts = meshes.map((o) => { const m = o.material as THREE.MeshStandardMaterial, src = o.geometry, n = src.attributes.position.count, g = new THREE.BufferGeometry(), get = (k: string, w: number) => { const a = src.attributes[k], f = new Float32Array(n * w).fill(k === 'color' ? 1 : 0); if (a) for (let i = 0; i < n; i++) for (let j = 0; j < Math.min(w, a.itemSize); j++) f[i * w + j] = a.getComponent(i, j); return new THREE.BufferAttribute(f, w); };
    g.setAttribute('position', get('position', 3)); g.setAttribute('normal', get('normal', 3)); g.applyMatrix4(toRoot.clone().multiply(o.matrixWorld)); g.setAttribute('color', get('color', 4)); const k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1], mean = k ? means[k]?.mean : undefined, c = m.color.clone(); if (/^(bag_|case_|blue_plastic|T_fabric__bag)/.test(m.name)) { const y = c.r * 0.21 + c.g * 0.72 + c.b * 0.07; c.lerp(new THREE.Color(y, y, y), 0.5).multiplyScalar(0.8); } /* luggage that has seen some stations */ if (mean) { c.r *= mean[0] ** 2.2; c.g *= mean[1] ** 2.2; c.b *= mean[2] ** 2.2; } const t = new Float32Array(n * 3); for (let i = 0; i < n; i++) { t[i * 3] = c.r; t[i * 3 + 1] = c.g; t[i * 3 + 2] = c.b; } g.setAttribute('aTint', new THREE.BufferAttribute(t, 3)); g.setIndex(src.index ? new THREE.BufferAttribute(new Uint32Array(src.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); return g; });
  const g = parts.length ? mergeGeometries(parts) : null; if (!g) return null; const out = new THREE.Mesh(g, PLAIN); out.name = 'static_far'; return out;
}
/** Pieces of one material that the model keeps in separate chunks, as one mesh: a third of the draw calls. */
function fuse(ms: THREE.Mesh[], toRoot: THREE.Matrix4): THREE.Mesh {
  if (ms.length === 1) return ms[0]; const names = ['position', 'normal', 'uv', 'color'].filter((k) => ms.every((m) => m.geometry.attributes[k])), parts = ms.map((m) => { const src = m.geometry, n = src.attributes.position.count, g = new THREE.BufferGeometry(); for (const k of names) { const a = src.attributes[k], w = a.itemSize, f = new Float32Array(n * w); for (let i = 0; i < n; i++) for (let j = 0; j < w; j++) f[i * w + j] = a.getComponent(i, j); g.setAttribute(k, new THREE.BufferAttribute(f, w)); } g.applyMatrix4(toRoot.clone().multiply(m.matrixWorld)); g.setIndex(src.index ? new THREE.BufferAttribute(new Uint32Array(src.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); return g; });
  const g = mergeGeometries(parts); if (!g) return ms[0]; const out = new THREE.Mesh(g, ms[0].material); out.name = 'static_near'; return out;
}
/** Bodies of the near bays: one mesh per textured material, one for everything that is only a plain colour. */
const DULL = /^T_(rubber|vinyl|painted_metal__(tray|frp_lower|yellow|frame|dado)|fabric__(carpet|bag|blind|towel|blanket)|laminate__(table|blue)|steel_brushed__(tread))/;
function gather(ms: THREE.Mesh[], body: THREE.Object3D, ib: THREE.Matrix4, means: Means, lean = false): THREE.Mesh[] {
  const by = new Map<string, THREE.Mesh[]>(); for (const m of ms) { const q = m.material as THREE.Material, k = !Array.isArray(m.material) && m.geometry.attributes.color && ((!/^(T_|EMIT|GLASS|DECAL)/.test(q.name) && !(q as THREE.MeshStandardMaterial).map) || (lean && DULL.test(q.name))) ? 'plain' : Array.isArray(m.material) ? m.uuid : `${q.uuid}|${!!m.geometry.attributes.color}`; (by.get(k) ?? by.set(k, []).get(k)!).push(m); }
  const out: THREE.Mesh[] = [], holder = new THREE.Group(); holder.name = 'static_fused'; for (const [k, g] of by) { const one = k === 'plain' ? (flatten(g, ib, means) ?? g[0]) : fuse(g, ib); if (one !== g[0]) { if (k === 'plain') one.name = 'static_near'; g.forEach((m) => m.removeFromParent()); holder.add(one); } out.push(one); } body.add(holder); holder.updateMatrixWorld(true); return out;
}
export type Means = Record<string, { mean?: number[] }>;
/** Lamps and panes of the light model come in three chunks; one mesh for each material is enough. */
function by(ms: THREE.Mesh[], root: THREE.Object3D, il: THREE.Matrix4): THREE.Mesh[] { const k = new Map<string, THREE.Mesh[]>(); for (const m of ms) { const n = Array.isArray(m.material) ? m.uuid : `${m.material.name}|${!!m.geometry.attributes.color}`; (k.get(n) ?? k.set(n, []).get(n)!).push(m); } return [...k.values()].map((g) => { if (g.length < 2) return g[0]; const one = fuse(g, il); if (one === g[0]) return one; g.forEach((m) => m.removeFromParent()); root.add(one); one.updateMatrixWorld(true); return one; }); }
/** Full detail for the bays around the eye, the light model for the rest of the coach: the aisle still runs its whole length. */
export class Zones {
  private near: Cut[] = []; private low: Cut[] = []; private high: Cut[] = []; private bay = -1;
  constructor(body: THREE.Object3D, light: THREE.Object3D, private l: Layout, private reach: number, means: Means = {}, lean = false) {
    body.updateMatrixWorld(true); light.updateMatrixWorld(true); const pick = (root: THREE.Object3D) => { const out: THREE.Mesh[] = []; root.traverse((o) => { if ((o as THREE.Mesh).isMesh && inStatic(o)) out.push(o as THREE.Mesh); }); return out; };
    const ib = body.matrixWorld.clone().invert(), il = light.matrixWorld.clone().invert(); this.near = gather(pick(body), body, ib, means, lean).map((m) => cut(m, ib, l)); const all = pick(light), glow = (m: THREE.Mesh) => /^(EMIT|GLASS)/.test((m.material as THREE.Material).name), far = flatten(all.filter((m) => !glow(m)), il, means), low = by(all.filter((m) => glow(m) || !far), light, il); if (far) { light.add(far); far.updateMatrixWorld(true); low.push(far); }
    this.low = low.map((m) => cut(m, il, l)); this.high = this.low.map((c) => { const m = c.mesh.clone(); m.geometry = c.mesh.geometry.clone(); c.mesh.parent!.add(m); return { ...c, mesh: m }; });
    const keep = new Set([...this.low, ...this.high].map((c) => c.mesh)), drop: THREE.Object3D[] = []; light.traverse((o) => { if ((o as THREE.Mesh).isMesh && !keep.has(o as THREE.Mesh)) drop.push(o); }); drop.forEach((o) => o.removeFromParent()); body.add(light);
  }
  /** bay counts from 1 */
  focus(bay: number) { if (bay === this.bay) return; this.bay = bay; const a = Math.max(0, bay - 1 - this.reach), b = Math.min(this.l.bays, bay + this.reach); for (const c of this.near) show(c, a, b); for (const c of this.low) show(c, 0, a); for (const c of this.high) show(c, b, this.l.bays); }
}
