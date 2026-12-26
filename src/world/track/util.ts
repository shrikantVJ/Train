import * as THREE from 'three';
import type { AssetHandle, Ctx } from '../../core/contracts';

/** Growing vertex buffers with named attributes; every mesh of this system is written through it. */
export class Builder {
  pos: number[] = []; nrm: number[] = []; idx: number[] = []; extra: Record<string, { size: number; data: number[] }> = {};
  constructor(attrs: Record<string, number> = {}) { for (const k in attrs) this.extra[k] = { size: attrs[k], data: [] }; }
  get count() { return this.pos.length / 3; }
  v(x: number, y: number, z: number, nx: number, ny: number, nz: number): number { this.pos.push(x, y, z); this.nrm.push(nx, ny, nz); return this.pos.length / 3 - 1; }
  a(k: string, ...v: number[]) { const d = this.extra[k].data; for (const q of v) d.push(q); }
  tri(a: number, b: number, c: number) { this.idx.push(a, b, c); }
  quad(a: number, b: number, c: number, d: number) { this.idx.push(a, b, c, a, c, d); }
  build(): THREE.BufferGeometry | null {
    if (!this.idx.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nrm, 3));
    for (const k in this.extra) { const { size, data } = this.extra[k]; /* light and tint are 0..1: a byte each is enough */ g.setAttribute(k, size === 4 && (k === 'color' || k === 'aS') ? new THREE.BufferAttribute(Uint8Array.from(data, (v) => (v <= 0 ? 0 : v >= 1 ? 255 : Math.round(v * 255))), 4, true) : new THREE.Float32BufferAttribute(data, size)); } g.setIndex(this.count > 65535 ? new THREE.Uint32BufferAttribute(this.idx, 1) : new THREE.Uint16BufferAttribute(this.idx, 1)); g.computeBoundingSphere(); return g;
  }
}

/** Small coloured solids for stand-in models: one vertex-coloured geometry per part. Axes are the asset axes: +X along track, +Y up, +Z right. */
export class Solid {
  private b = new Builder({ color: 3 }); private c = new THREE.Color(); private m = new THREE.Matrix4(); private q = new THREE.Vector3();
  color(hex: string) { this.c.set(hex); return this; }
  geo(g: THREE.BufferGeometry, m?: THREE.Matrix4) {
    const h = g.index ? g : g, p = h.getAttribute('position'), n = h.getAttribute('normal'), base = this.b.count, nm = new THREE.Matrix3(); if (m) nm.getNormalMatrix(m);
    for (let i = 0; i < p.count; i++) { this.q.fromBufferAttribute(p, i); if (m) this.q.applyMatrix4(m); const x = this.q.x, y = this.q.y, z = this.q.z; this.q.fromBufferAttribute(n, i); if (m) this.q.applyMatrix3(nm).normalize(); this.b.v(x, y, z, this.q.x, this.q.y, this.q.z); this.b.a('color', this.c.r, this.c.g, this.c.b); }
    if (h.index) for (let i = 0; i < h.index.count; i++) this.b.idx.push(base + h.index.getX(i)); else for (let i = 0; i < p.count; i++) this.b.idx.push(base + i); return this;
  }
  /** Box with a small chamfer so edges catch light; bevel 0 leaves the chamfer out, for things seen from afar. */
  box(cx: number, cy: number, cz: number, sx: number, sy: number, sz: number, rx = 0, ry = 0, rz = 0, bevel = 0.006) {
    const e = Math.min(bevel, sx / 4, sy / 4, sz / 4), hx = sx / 2, hy = sy / 2, hz = sz / 2; const P: number[] = [], N: number[] = []; const face = (o: number[], u: number[], v: number[], n: number[]) => { const c = (a: number, b: number) => [0, 1, 2].map((i) => o[i] + u[i] * a + v[i] * b); const [a, b, c2, d] = [c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)]; P.push(...a, ...b, ...c2, ...a, ...c2, ...d); for (let i = 0; i < 6; i++) N.push(...n); };
    for (const s of [1, -1]) { face([hx * s, 0, 0], [0, (hy - e) * s, 0], [0, 0, hz - e], [s, 0, 0]); face([0, hy * s, 0], [0, 0, (hz - e) * s], [hx - e, 0, 0], [0, s, 0]); face([0, 0, hz * s], [(hx - e) * s, 0, 0], [0, hy - e, 0], [0, 0, s]); }
    const r = Math.SQRT1_2, ed = (o: number[], u: number[], v: number[], n: number[]) => { const cr = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const f = cr[0] * n[0] + cr[1] * n[1] + cr[2] * n[2]; face(o, f > 0 ? u : u.map((q) => -q), v, n); };
    if (e > 0) for (const s of [1, -1]) for (const t of [1, -1]) { ed([0, (hy - e / 2) * s, (hz - e / 2) * t], [hx - e, 0, 0], [0, (e / 2) * s, (-e / 2) * t], [0, r * s, r * t]); ed([(hx - e / 2) * s, 0, (hz - e / 2) * t], [0, hy - e, 0], [(e / 2) * s, 0, (-e / 2) * t], [r * s, 0, r * t]); ed([(hx - e / 2) * s, (hy - e / 2) * t, 0], [0, 0, hz - e], [(e / 2) * s, (-e / 2) * t, 0], [r * s, r * t, 0]); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); return this.geo(g, this.m.makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(cx, cy, cz));
  }
  rod(a: [number, number, number], b: [number, number, number], r: number, seg = 8, r2 = r) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(); const g = new THREE.CylinderGeometry(r2, r, l, InstPool.lean ? Math.min(seg, 6) : seg, 1); return this.geo(g, new THREE.Matrix4().compose(A.add(B).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1))); }
  tube(pts: [number, number, number][], r: number, seg = 24, rad = 6) { return this.geo(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, 'catmullrom', 0.5), seg, r, rad)); }
  /** String insulator: a rod with n sheds between two points. */
  insulator(a: [number, number, number], b: [number, number, number], n = 6, r = 0.075) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(); const pts: THREE.Vector2[] = [new THREE.Vector2(0.001, 0)]; for (let i = 0; i < n; i++) { const y = ((i + 0.5) / n) * l, h = (l / n) * 0.5; pts.push(new THREE.Vector2(r * 0.42, y - h), new THREE.Vector2(r, y - h * 0.15), new THREE.Vector2(r * 0.97, y + h * 0.05), new THREE.Vector2(r * 0.42, y + h * 0.7)); } pts.push(new THREE.Vector2(0.001, l)); return this.geo(new THREE.LatheGeometry(pts, InstPool.lean ? 7 : 12), new THREE.Matrix4().compose(A, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1))); }
  mesh(mat: THREE.Material): THREE.Mesh { const m = new THREE.Mesh(this.b.build()!, mat); m.castShadow = m.receiveShadow = true; return m; }
}

const CASTER = new THREE.MeshBasicMaterial({ name: 'TRK_caster', colorWrite: false, depthWrite: false });
interface Sub { mesh: THREE.InstancedMesh; local: THREE.Matrix4 | null }
const _m = new THREE.Matrix4();
const LEAN = /mast|lattice|upright|mouth|gate|signal|hut|cabin/i;
/** Instances of one model with LODs, refilled in place. begin(), add(lod, matrix)..., end(). */
export class InstPool {
  /** phones: only big things throw shadows */ static lean = false;
  readonly group = new THREE.Group(); private lods: Sub[][] = []; private n: number[] = []; private caster: { mesh: THREE.InstancedMesh; n: number } | null = null; cap: number; lodCount = 0; private caps: number[] = [];
  constructor(name: string, cap: number, private shadow = true) { this.group.name = name; this.cap = cap; }
  get ready() { return this.lodCount > 0; }
  /** caps: per-LOD capacity, so detailed LODs need little memory. caster: one plain mesh that throws the shadow for the two nearest levels, in one call. */
  set(lods: THREE.Object3D[], caps?: number[], mapMat?: (m: THREE.Material) => THREE.Material, caster?: THREE.Mesh | null) {
    this.clearMeshes(); this.lodCount = lods.length; this.caps = lods.map((_, i) => caps?.[i] ?? this.cap);
    this.lods = lods.map((o, i) => { const subs: Sub[] = []; o.updateMatrixWorld(true); const inv = o.matrixWorld.clone(); if (o.parent) inv.copy(o.parent.matrixWorld).invert().multiply(o.matrixWorld); void inv;
      o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; const mat = mapMat ? (Array.isArray(m.material) ? m.material.map(mapMat) : mapMat(m.material)) : m.material; const im = new THREE.InstancedMesh(m.geometry, mat as THREE.Material, this.caps[i]); im.count = 0; im.frustumCulled = false; im.castShadow = !caster && this.shadow && i < 2 && (!InstPool.lean || LEAN.test(this.group.name)); im.receiveShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); const local = m.matrixWorld.clone(); subs.push({ mesh: im, local: local.equals(new THREE.Matrix4()) ? null : local }); this.group.add(im); }); return subs; });
    this.n = lods.map(() => 0);
    if (caster && this.shadow && (!InstPool.lean || LEAN.test(this.group.name))) { const c = { mesh: new THREE.InstancedMesh(caster.geometry, CASTER, this.caps[0] + (this.caps[1] ?? 0)), n: 0 }, im = c.mesh; im.frustumCulled = false; im.castShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.onBeforeRender = () => { im.count = 0; }; im.onAfterRender = im.onBeforeShadow = () => { im.count = c.n; }; this.caster = c; this.group.add(im); }
  }
  setHandle(h: AssetHandle, caps?: number[], mapMat?: (m: THREE.Material) => THREE.Material) { this.set(h.lods, caps, mapMat); }
  begin() { this.n.fill(0); if (this.caster) this.caster.n = 0; }
  add(lod: number, m: THREE.Matrix4) { if (!this.lodCount) return; const l = lod >= this.lodCount ? this.lodCount - 1 : lod, i = this.n[l]; if (i >= this.caps[l]) return; this.n[l]++; if (l < 2 && this.caster) m.toArray(this.caster.mesh.instanceMatrix.array as Float32Array, this.caster.n++ * 16); for (const s of this.lods[l]) { if (s.local) { _m.multiplyMatrices(m, s.local); _m.toArray(s.mesh.instanceMatrix.array as Float32Array, i * 16); } else m.toArray(s.mesh.instanceMatrix.array as Float32Array, i * 16); } }
  end() { const c = this.caster; if (c) { c.mesh.count = c.n; c.mesh.visible = c.n > 0; if (c.n) { c.mesh.instanceMatrix.clearUpdateRanges(); c.mesh.instanceMatrix.addUpdateRange(0, c.n * 16); c.mesh.instanceMatrix.needsUpdate = true; } } this.lods.forEach((subs, l) => { for (const s of subs) { s.mesh.count = this.n[l]; s.mesh.visible = this.n[l] > 0; if (this.n[l]) { s.mesh.instanceMatrix.clearUpdateRanges(); s.mesh.instanceMatrix.addUpdateRange(0, this.n[l] * 16); s.mesh.instanceMatrix.needsUpdate = true; } } }); }
  private clearMeshes() { if (this.caster) { this.group.remove(this.caster.mesh); this.caster.mesh.dispose(); this.caster = null; } for (const l of this.lods) for (const s of l) { this.group.remove(s.mesh); s.mesh.dispose(); } this.lods = []; this.lodCount = 0; }
  dispose() { this.clearMeshes(); }
}

/** Matrix that puts an asset (front +X, up +Y, right +Z) at route coordinates, relative to a world anchor. */
export function placeAt(ctx: Ctx, a: { x: number; y: number; z: number }, s: number, d: number, h: number, out: THREE.Matrix4, o: { flip?: boolean; pitch?: boolean; sx?: number; sy?: number; sz?: number; slope?: number } = {}): THREE.Matrix4 {
  const f = ctx.track.frameAt(s, FR), c = o.flip ? -1 : 1, g = o.pitch === false ? 0 : f.grade, k = o.slope ?? 0; let tx = f.tx + f.rx * k, tz = f.tz + f.rz * k; const l = Math.hypot(tx, tz); tx /= l; tz /= l; const L = 1 / Math.hypot(1, g), sx = o.sx ?? 1, sy = o.sy ?? 1, sz = o.sz ?? 1;
  const X = [tx * L * c, g * L * c, tz * L * c], Z = [-tz * c, 0, tx * c], Y = [Z[1] * X[2] - Z[2] * X[1], Z[2] * X[0] - Z[0] * X[2], Z[0] * X[1] - Z[1] * X[0]];
  return out.set(X[0] * sx, Y[0] * sy, Z[0] * sz, f.x + f.rx * d - a.x, X[1] * sx, Y[1] * sy, Z[1] * sz, f.y + h - a.y, X[2] * sx, Y[2] * sy, Z[2] * sz, f.z + f.rz * d - a.z, 0, 0, 0, 1);
}
const FR = {} as import('../../core/contracts').TrackFrame;

/** Additive light halos drawn in one call: signals, tunnel lamps, gate lamps, waiting headlights. */
export class Glows {
  readonly mesh: THREE.InstancedMesh; private n = 0; private pos: THREE.InstancedBufferAttribute; private col: THREE.InstancedBufferAttribute;
  constructor(private cap: number, u: Ctx['uniforms']) {
    const g = new THREE.PlaneGeometry(2, 2); this.pos = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.col = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); g.setAttribute('aP', this.pos); g.setAttribute('aC', this.col);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNight: u.uNight, uFogD: { value: 0 } },
      vertexShader: `attribute vec4 aP; attribute vec4 aC; varying vec2 vQ; varying vec3 vC; uniform float uNight; uniform float uFogD;
      void main(){ vQ = uv * 2.0 - 1.0; vec4 v = viewMatrix * modelMatrix * vec4(aP.xyz, 1.0); float dist = length(v.xyz); float r = aP.w * (1.0 + dist * 0.006) * mix(0.55, 1.0, uNight); v.xyz *= 1.0 - min(0.35, r * 0.4) / max(dist, 1.0); v.xy += position.xy * r;
        vC = aC.rgb * aC.a * mix(0.35, 1.0, uNight) * exp(-dist * uFogD * 0.8); gl_Position = projectionMatrix * v; }`,
      fragmentShader: `varying vec2 vQ; varying vec3 vC; void main(){ float r = length(vQ); if (r > 1.0) discard; float k = pow(1.0 - r, 3.0) * 0.55 + exp(-r * r * 60.0) * 1.6; gl_FragColor = vec4(vC * k, 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.mesh = new THREE.InstancedMesh(g, m, cap); this.mesh.frustumCulled = false; this.mesh.renderOrder = 20; const id = new THREE.Matrix4(); for (let i = 0; i < cap; i++) this.mesh.setMatrixAt(i, id); this.mesh.count = 0;
  }
  begin(fogDensity: number) { this.n = 0; (this.mesh.material as THREE.ShaderMaterial).uniforms.uFogD.value = fogDensity; }
  add(x: number, y: number, z: number, r: number, c: THREE.Color, i: number) { if (this.n >= this.cap || i <= 0.003) return; const k = this.n++ * 4; (this.pos.array as Float32Array).set([x, y, z, r], k); (this.col.array as Float32Array).set([c.r, c.g, c.b, i], k); }
  end() { this.mesh.count = this.n; this.mesh.visible = this.n > 0; this.pos.needsUpdate = this.col.needsUpdate = true; }
}
export const disposeTree = (o: THREE.Object3D, mats = false) => o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { m.geometry.dispose(); if (mats) (Array.isArray(m.material) ? m.material : [m.material]).forEach((q) => q.dispose()); } });
