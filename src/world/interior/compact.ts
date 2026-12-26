/**
 * Fewer draw calls for the parts that can move. Every moving part of the model brings two to five materials, in every bay; on a phone that is most of the coach's calls.
 * squeeze(): inside one part, all but its one important textured surface become a single plain-coloured mesh. Rest: parts of the bays you do not sit in stand still in one mesh,
 * posed as they are now, and made again when one of them has moved to a new place (shutters closed for the night, middle berths let down).
 */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { isPane, PLAIN } from './coachMaterial';
import type { Part } from './nodes';
import type { Means } from './zones';

/** Surfaces whose texture is worth a call of its own when it is close to the eye. */
const RICH = /^(T_(rexine|laminate|fabric)__|EMIT|GLASS|DECAL)/;
const I4 = new THREE.Matrix4();
/** One mesh as plain vertex colours, in the frame `to`. */
function plain(o: THREE.Mesh, to: THREE.Matrix4, means: Means): THREE.BufferGeometry {
  const m = o.material as THREE.MeshStandardMaterial, src = o.geometry, n = src.attributes.position.count, g = new THREE.BufferGeometry(), get = (k: string, w: number, d: number) => { const a = src.attributes[k], f = new Float32Array(n * w).fill(d); if (a) for (let i = 0; i < n; i++) for (let j = 0; j < Math.min(w, a.itemSize); j++) f[i * w + j] = a.getComponent(i, j); return new THREE.BufferAttribute(f, w); };
  g.setAttribute('position', get('position', 3, 0)); g.setAttribute('normal', get('normal', 3, 0)); g.applyMatrix4(I4.multiplyMatrices(to, o.matrixWorld)); g.setAttribute('color', get('color', 4, 0.3));
  if (src.attributes.aTint) g.setAttribute('aTint', get('aTint', 3, 1)); else { const c = m.color?.clone() ?? new THREE.Color(0.5, 0.5, 0.5), k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1], q = k ? means[k]?.mean : undefined; if (q) { c.r *= q[0] ** 2.2; c.g *= q[1] ** 2.2; c.b *= q[2] ** 2.2; } if (m.metalness > 0.5) c.multiplyScalar(0.7); const t = new Float32Array(n * 3); for (let i = 0; i < n; i++) t.set([c.r, c.g, c.b], i * 3); g.setAttribute('aTint', new THREE.BufferAttribute(t, 3)); }
  g.setIndex(src.index ? new THREE.BufferAttribute(new Uint32Array(src.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); return g;
}
/** Call before the materials are dressed. `keep`: parts that stay close to the eye keep their textured face. */
export function squeeze(parts: Part[], means: Means, keep: (p: Part) => boolean): void {
  for (const p of parts) { p.pivot.updateMatrixWorld(true); const ms: THREE.Mesh[] = [], near = keep(p); p.pivot.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !Array.isArray(m.material) && !/^(EMIT|GLASS|DECAL)/.test(m.material.name) && !(near && RICH.test(m.material.name) && (m.geometry.index?.count ?? 0) > 90)) ms.push(m); }); if (ms.length < 2) continue;
    const g = mergeGeometries(ms.map((m) => plain(m, p.pivot.matrixWorld.clone().invert(), means))); if (!g) continue; ms.forEach((m) => m.removeFromParent()); const q = new THREE.Mesh(g, PLAIN); q.name = `${p.name}_plain`; p.pivot.add(q); q.updateMatrixWorld(true); }
}
export class Rest {
  private body: THREE.Mesh; private panes: THREE.Mesh; private sig = NaN; private parts: Part[] = [];
  constructor(private root: THREE.Object3D, solid: THREE.Material, glass: THREE.Material, private means: Means) { const e = () => new THREE.BufferGeometry(); this.body = new THREE.Mesh(e(), solid); this.panes = new THREE.Mesh(e(), glass); this.body.name = 'rest'; this.panes.name = 'rest_panes'; this.body.renderOrder = -10; this.panes.renderOrder = 6; this.body.visible = this.panes.visible = false; root.add(this.body, this.panes); }
  /** Which parts stand still: all but your own bay's, and the lamps and switches everywhere, which never travel. */
  choose(all: Part[], bay: number) { for (const p of this.parts) p.pivot.visible = true; this.parts = all.filter((p) => p.kind !== 'door' && (p.bay !== bay ? p.kind !== 'fan_blades' || Math.abs(p.bay - bay) > 1 : p.kind === 'reading')); this.sig = NaN; }
  has(p: Part) { return this.parts.includes(p); }
  /** Cheap when nothing changed. */
  update(glassMat: THREE.Material) {
    let s = this.parts.length; for (const p of this.parts) s = (Math.imul(s, 31) + Math.round(p.spring.target * 9)) | 0; if (s === this.sig) return; this.sig = s; this.root.updateMatrixWorld(true); const inv = this.root.matrixWorld.clone().invert(), a: THREE.BufferGeometry[] = [], b: THREE.BufferGeometry[] = [];
    for (const p of this.parts) { if (p.kind !== 'table') { p.spring.x = p.spring.target; p.spring.v = 0; } p.pose(p.spring.x); p.pivot.visible = true; p.pivot.updateMatrixWorld(true); p.pivot.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || Array.isArray(m.material)) return; const pane = m.material === glassMat || isPane(m.material); if ((m.material as THREE.ShaderMaterial).isShaderMaterial && !pane) return; (pane ? b : a).push(plain(m, inv, this.means)); }); p.pivot.visible = false; }
    for (const [q, l] of [[this.body, a], [this.panes, b]] as const) { q.geometry.dispose(); const g = l.length ? mergeGeometries(l) : null; q.geometry = g ?? new THREE.BufferGeometry(); q.visible = !!g; if (g) g.computeBoundingSphere(); }
  }
  dispose() { for (const q of [this.body, this.panes]) { q.removeFromParent(); q.geometry.dispose(); } }
}
