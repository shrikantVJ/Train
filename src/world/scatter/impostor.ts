import * as THREE from 'three';
import type { AssetLibrary } from '../../core/contracts';

/**
 * Far trees: thousands of plants in one draw. The pictures are made ahead of time from the finest models by blender/assets/veg_far_bake.mjs
 * (inside veg_trees level 2: one named card per plant, whose size is the plant's, plus colour+alpha and normal+sky textures).
 * Slot n of the atlas holds six pictures: four sides at eye level, two from 35 degrees above.
 */
export interface Atlas { albedo: THREE.Texture; normal: THREE.Texture; /** pictures across and down */ grid: THREE.Vector2; slot: Map<string, { index: number; halfWidth: number; height: number }>; dispose(): void }

async function shrink(t: THREE.Texture, max: number): Promise<THREE.Texture> {
  const im = t.image as ImageBitmap; if (im.width <= max) return t; const x = new THREE.Texture(await createImageBitmap(im, { resizeWidth: max, resizeHeight: Math.round((im.height * max) / im.width), resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); x.flipY = false; x.colorSpace = t.colorSpace; x.needsUpdate = true; return x;
}
export async function loadAtlas(assets: AssetLibrary, maxSize: number): Promise<Atlas | null> {
  try {
    const h = await assets.load('veg_trees'), last = h.lods[h.lods.length - 1], slot: Atlas['slot'] = new Map(); let src: THREE.MeshStandardMaterial | null = null; last.updateMatrixWorld(true);
    last.traverse((o) => { const m = o as THREE.Mesh, q = /^(\d+)__(.+?)$/.exec(m.name); if (!m.isMesh || !q) return; src = m.material as THREE.MeshStandardMaterial; const box = new THREE.Box3().setFromBufferAttribute(m.geometry.attributes.position as THREE.BufferAttribute).applyMatrix4(m.matrixWorld); slot.set(q[2], { index: +q[1], halfWidth: (box.max.x - box.min.x) / 2, height: box.max.y - box.min.y }); });
    if (!src) return null; const m = src as THREE.MeshStandardMaterial, albedo = await shrink(m.map!, maxSize), normal = await shrink(m.normalMap!, maxSize); normal.colorSpace = THREE.NoColorSpace;
    for (const t of [albedo, normal]) { t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 2; t.needsUpdate = true; }
    return { albedo, normal, grid: new THREE.Vector2(12, 14), slot, dispose() { albedo.dispose(); normal.dispose(); } };
  } catch (e) { console.warn('[scatter] far trees', String(e)); return null; }
}
