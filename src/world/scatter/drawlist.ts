import * as THREE from 'three';
import { createImpostorMaterial, createShadeMaterial, patchFoliage, type ListUniforms, type SharedUniforms } from './foliage';
import type { Atlas } from './impostor';
import type { PlantModel } from './models';
import { STRIDE } from './planting';

/** One LOD of one plant: a growing instance buffer shared by its bark and leaf meshes. Refilled on the CPU, faded on the GPU. */
export class DrawList {
  readonly meshes: THREE.Mesh[] = []; readonly uniforms: ListUniforms; count = 0; data: Float32Array; private ib: THREE.InstancedInterleavedBuffer; private extra: THREE.InstancedBufferAttribute | null = null; readonly anchor = { x: 0, y: 0, z: 0 }; readonly tris: number;
  constructor(scene: THREE.Object3D, shared: SharedUniforms, model: PlantModel | null, readonly lod: number, capacity: number, private atlas: Atlas | null = null) {
    const v = model?.variant; this.uniforms = { uFade: { value: new THREE.Vector4(-2, -1, 1e6, 1e6 + 1) }, uPlant: { value: new THREE.Vector4(model?.height ?? 10, v?.flex ?? 0.3, (v?.translucency ?? 0.45), !v || v.layer === 'tree' ? 1 : 0) }, uReach: { value: 1 }, uCrown: { value: new THREE.Vector2(model?.crown ?? 6, !v || v.layer === 'ground' ? 0.72 : v.asset === 'veg_palms' ? 0.4 : 0) } };
    this.data = new Float32Array(capacity * STRIDE); this.ib = this.makeBuffer(); this.tris = atlas ? 4 : model!.tris[lod];
    const add = (g: THREE.BufferGeometry, m: THREE.Material, depth: THREE.Material | null, name: string) => { const mesh = new THREE.Mesh(g, m); mesh.name = name; mesh.frustumCulled = false; mesh.receiveShadow = !atlas; mesh.matrixAutoUpdate = true; if (depth) mesh.customDepthMaterial = depth; scene.add(mesh); this.meshes.push(mesh); };
    if (atlas) { const quad = new THREE.PlaneGeometry(2, 2), g = new THREE.InstancedBufferGeometry(); g.setIndex(quad.index); g.setAttribute('position', quad.attributes.position); g.setAttribute('normal', quad.attributes.normal); g.setAttribute('uv', quad.attributes.uv); this.extra = this.makeExtra(); this.bind(g); add(g, createImpostorMaterial(shared, this.uniforms, atlas), null, 'scatter:far'); add(g, createShadeMaterial(shared, this.uniforms), null, 'scatter:shade'); this.meshes[1].renderOrder = 1; }
    else for (const p of model!.lods[lod]) {
      const g = new THREE.InstancedBufferGeometry(); g.setIndex(p.geometry.index); for (const k in p.geometry.attributes) g.setAttribute(k, p.geometry.attributes[k]); this.bind(g);
      const m = p.material.clone(), blades = v!.layer === 'ground' && lod > 0 && (v!.shape === 'blades' || v!.id === 'reeds'), tuft = /^(grass|weeds|reeds)/.test(v!.id); m.userData = {}; if (v!.gain && (p.leaf || v!.asset === 'veg_clutter')) m.color.multiply(new THREE.Color(...v!.gain)); patchFoliage(m, shared, this.uniforms, { leaf: p.leaf, spray: p.spray, blades, tuft }); const d = new THREE.MeshDepthMaterial(); patchFoliage(d, shared, this.uniforms, { leaf: p.leaf, spray: p.spray, blades, tuft }); add(g, m, d, `scatter:${v!.id}:${lod}`);
    }
  }
  private makeBuffer() { const b = new THREE.InstancedInterleavedBuffer(this.data, STRIDE, 1); b.setUsage(THREE.DynamicDrawUsage); return b; }
  private makeExtra() { const b = new THREE.InstancedBufferAttribute(new Float32Array((this.data.length / STRIDE) * 2), 2); b.setUsage(THREE.DynamicDrawUsage); return b; }
  private bind(g: THREE.InstancedBufferGeometry) { g.setAttribute('iA', new THREE.InterleavedBufferAttribute(this.ib, 4, 0)); g.setAttribute('iB', new THREE.InterleavedBufferAttribute(this.ib, 4, 4)); if (this.extra) g.setAttribute('iC', this.extra); (g as unknown as { _maxInstanceCount?: number })._maxInstanceCount = undefined; g.instanceCount = 0; }
  begin(x: number, y: number, z: number) { this.count = 0; this.anchor.x = x; this.anchor.y = y; this.anchor.z = z; }
  /** Copies one plant from a cell; ox/oy/oz is the cell origin relative to the anchor. */
  push(src: Float32Array, o: number, ox: number, oy: number, oz: number, column = -1, halfWidth = 1, height = 1) {
    let k = this.count * STRIDE; if (k >= this.data.length) this.grow(); const d = this.data; d[k] = src[o] + ox; d[k + 1] = src[o + 1] + oy; d[k + 2] = src[o + 2] + oz; d[k + 3] = src[o + 3]; d[k + 4] = src[o + 4]; d[k + 5] = src[o + 5]; d[k + 6] = src[o + 6]; d[k + 7] = column < 0 ? src[o + 7] : column + 64 * (Math.floor(src[o + 7] / 4096) * 256 + Math.floor((src[o + 7] % 1024) / 4)); // far pictures: atlas slot and the lie of the ground in one number
    if (this.extra) { const e = this.extra.array as Float32Array; k = this.count * 2; e[k] = halfWidth; e[k + 1] = height; } this.count++;
  }
  private grow() { const old = this.data, oldExtra = this.extra; this.data = new Float32Array(old.length * 2); this.data.set(old); this.ib = this.makeBuffer(); if (oldExtra) { this.extra = this.makeExtra(); (this.extra.array as Float32Array).set(oldExtra.array as Float32Array); } for (const m of this.meshes) this.bind(m.geometry as THREE.InstancedBufferGeometry); }
  end() {
    this.ib.clearUpdateRanges(); if (this.count) { this.ib.addUpdateRange(0, this.count * STRIDE); this.ib.needsUpdate = true; if (this.extra) { this.extra.clearUpdateRanges(); this.extra.addUpdateRange(0, this.count * 2); this.extra.needsUpdate = true; } }
    for (const m of this.meshes) { (m.geometry as THREE.InstancedBufferGeometry).instanceCount = this.count; m.visible = this.count > 0; }
  }
  fade(inA: number, inB: number, outA: number, outB: number) { this.uniforms.uFade.value.set(inA, inB, outA, outB); }
  place(o: { x: number; y: number; z: number }) { for (const m of this.meshes) m.position.set(this.anchor.x - o.x, this.anchor.y - o.y, this.anchor.z - o.z); }
  casts = false;
  shadows(on: boolean) { this.casts = on; for (const m of this.meshes) m.castShadow = on; }
  dispose() { for (const m of this.meshes) { m.removeFromParent(); m.geometry.dispose(); (m.material as THREE.Material).dispose(); m.customDepthMaterial?.dispose(); } }
}
