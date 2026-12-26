import * as THREE from 'three';
import { compact, letGo, shed, wake } from '../../assets/lean';

/** What a batch needs to know about one copy: matrix, curve bend, lamp light. Same fields as Placed. */
export interface Copy { m: Float32Array; bk: number; bd: number; l0: number; l1: number; l2: number; l3: number }
type Guts = { _matricesTexture: THREE.DataTexture; _colorsTexture: THREE.DataTexture; _instanceInfo: { visible: boolean; geometryIndex: number }[]; _visibilityChanged: boolean };

/**
 * Many different shapes that share a material, drawn with one call. Copies are rewritten in order every time the view moves.
 * The bottom row of each matrix is free in an affine matrix, so it carries the bend; the colour slot carries lamp light and sky.
 * The shader half of that agreement is BATCH_GLSL.
 */
export class Batch {
  readonly mesh: THREE.BatchedMesh; private ids = new Map<THREE.BufferGeometry, number>(); private verts = 0; private idx = 0; private capV = 8000; private capI = 16000; private cap = 64; private made = 0; private n = 0; tris = 0; private size: number[] = []; /** out of sight for so many rounds */ private idle = 0; /** the numbers were let go unsent */ private stale = false;
  constructor(readonly name: string, mat: THREE.Material, root: THREE.Object3D, shadow: boolean) {
    const m = (this.mesh = new THREE.BatchedMesh(this.cap, this.capV, this.capI, mat)); m.perObjectFrustumCulled = false; m.sortObjects = false; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; m.visible = false; m.name = `batch:${name}`; m.userData.key = name; if (shadow) m.customDepthMaterial = depthMat(); root.add(m);
  }
  /** Register a shape once; returns its number. All shapes need the same attributes. */
  shape(g: THREE.BufferGeometry): number {
    let id = this.ids.get(g); if (id !== undefined) return id; compact(g); const m = this.mesh, gone = wake(m), again = () => { for (const [q, k] of this.ids) m.setGeometryAt(k, q); this.stale = false; }, v = g.getAttribute('position').count, i = g.index!.count; if (this.verts + v > this.capV || this.idx + i > this.capI) { if (gone) again(); while (this.verts + v > this.capV) this.capV = Math.round(this.capV * 1.6); while (this.idx + i > this.capI) this.capI = Math.round(this.capI * 1.6); m.setGeometrySize(this.capV, this.capI); }
    if (this.stale) again(); this.idle = 0; id = m.addGeometry(g); letGo(m); this.verts += v; this.idx += i; this.ids.set(g, id); this.size[id] = i / 3; return id;
  }
  begin() { this.n = 0; this.tris = 0; }
  add(id: number, p: Copy, x: number, y: number, z: number) {
    const m = this.mesh, k = this.n++; if (k >= this.made) { if (k >= this.cap) { this.cap *= 2; m.setInstanceCount(this.cap); } m.addInstance(id); if (!k) m.setColorAt(0, W4); this.made++; } const q = m as never as Guts, info = q._instanceInfo[k]; if (info.geometryIndex !== id) m.setGeometryIdAt(k, id); if (!info.visible) m.setVisibleAt(k, true);
    const a = q._matricesTexture.image.data as Float32Array, o = k * 16, s = p.m; a[o] = s[0]; a[o + 1] = s[1]; a[o + 2] = s[2]; a[o + 3] = p.bk; a[o + 4] = s[4]; a[o + 5] = s[5]; a[o + 6] = s[6]; a[o + 7] = p.bd; a[o + 8] = s[8]; a[o + 9] = s[9]; a[o + 10] = s[10]; a[o + 11] = 0; a[o + 12] = x; a[o + 13] = y; a[o + 14] = z; a[o + 15] = 1;
    const c = q._colorsTexture.image.data as Float32Array, e = k * 4; c[e] = p.l0; c[e + 1] = p.l1; c[e + 2] = p.l2; c[e + 3] = p.l3; this.tris += this.size[id];
  }
  end() { const m = this.mesh, q = m as never as Guts; for (let k = this.n; k < this.made && q._instanceInfo[k].visible; k++) m.setVisibleAt(k, false); m.visible = this.n > 0; if (this.n) { this.idle = 0; if (this.stale) { wake(m); for (const [g, k] of this.ids) m.setGeometryAt(k, g); this.stale = false; letGo(m); } } else if (!this.stale && ++this.idle > 60 && m.geometry.index && shed(m)) this.stale = true; if (this.n) { q._matricesTexture.needsUpdate = true; q._colorsTexture.needsUpdate = true; } }
  get count() { return this.n; }
  dispose() { this.mesh.removeFromParent(); this.mesh.dispose(); }
}
const W4 = new THREE.Vector4(0, 0, 0, 1);

/** Turns the free matrix row back into iBend and the colour into iLight, then makes the matrix affine again. */
export const BATCH_GLSL = '#include <batching_vertex>\nvec2 iBend = vec2(batchingMatrix[0][3], batchingMatrix[1][3]); batchingMatrix[0][3] = 0.0; batchingMatrix[1][3] = 0.0; vec4 iLight = getBatchingColor(getIndirectIndex(gl_DrawID));';
let depth: THREE.MeshDepthMaterial | null = null;
function depthMat() { if (depth) return depth; const m = (depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <batching_vertex>', '#include <batching_vertex>\nbatchingMatrix[0][3] = 0.0; batchingMatrix[1][3] = 0.0;'); }; return m; }
