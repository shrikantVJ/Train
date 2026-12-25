import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import type { AssetHandle, AssetLibrary, Quality, Uniforms } from '../core/contracts';
import pack from '../../tools/pack.json';
import { getFile, getJson } from './files';
import { patchBaked } from './bakedLight';

interface Meta { id: string; lods: { file: string; tris: number; bytes: number; /** set in the single-file build, which carries only some levels */ level?: number; /** hosted build: stored gzipped as file + '.gz' */ gz?: boolean }[] }
/** Phones start at these detail levels; the same list the single-file build carries. Keeps a ride near 25 MB. */
const PHONE = pack as Record<string, number[]>;
/** Metres covered by one repeat of each tiling set; sizes come from public/textures/sets.json when present. */
type Sets = Record<string, { size: number; normalScale?: number }>;

/** Loads models, tiling textures and data; applies the shared material rules once per material. */
export function createLibrary(renderer: THREE.WebGLRenderer, u: Uniforms, quality: () => Quality, onProgress?: (done: number, total: number, label: string) => void): AssetLibrary {
  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); const metas = new Map<string, Promise<Meta | null>>(), handles = new Map<string, Promise<AssetHandle>>(), parts = new Map<string, Promise<AssetHandle>>(), tex = new Map<string, Promise<THREE.Texture>>(); const have = new Set<string>();
  let sets: Promise<Sets> | null = null, done = 0, total = 0; const setsOf = (): Promise<Sets> => (sets ??= getJson<Sets>("textures/sets.json").catch((): Sets => ({})));
  const track = <T>(p: Promise<T>, label: string) => { total++; onProgress?.(done, total, label); return p.finally(() => { done++; onProgress?.(done, total, label); }); };
  const meta = (id: string) => { let m = metas.get(id); if (!m) metas.set(id, (m = getJson<Meta>(`assets/${id}.json`).then((x) => (have.add(id), x)).catch(() => null))); return m; };

  function texture(id: string, o: { srgb?: boolean; repeat?: boolean } = {}): Promise<THREE.Texture> {
    const key = `${id}|${o.srgb ?? false}`; let t = tex.get(key);
    if (!t) tex.set(key, (t = track((async () => {
      const buf = await getFile(`textures/${id}.webp`), max = quality().textureMax; let bmp = await createImageBitmap(new Blob([buf], { type: 'image/webp' }), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      if (bmp.width > max) bmp = await createImageBitmap(bmp, { resizeWidth: max, resizeHeight: Math.round((bmp.height * max) / bmp.width), resizeQuality: 'high' });
      const x = new THREE.Texture(bmp); x.flipY = false; x.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; x.wrapS = x.wrapT = o.repeat === false ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; x.anisotropy = Math.min(quality().anisotropy, renderer.capabilities.getMaxAnisotropy()); x.needsUpdate = true; return x;
    })(), id)));
    return t;
  }
  async function dress(m: THREE.MeshStandardMaterial, baked: boolean) {
    // Real transmission makes three.js draw the whole scene a second time. Glass here is plain alpha with reflections.
    const ph = m as THREE.MeshPhysicalMaterial; if (ph.transmission > 0) { ph.transmission = 0; ph.thickness = 0; m.transparent = true; m.opacity = Math.min(m.opacity, 0.35); m.depthWrite = false; }
    if (m.name.startsWith('GLASS')) { m.transparent = true; m.opacity = Math.min(m.opacity, 0.28); m.roughness = Math.min(m.roughness, 0.06); m.metalness = 0; m.depthWrite = false; m.envMapIntensity = 1.6; return; }
    const k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1];
    if (k) { const s = (await setsOf())[k]; if (s) try {
      const [a, n, r] = await Promise.all([texture(`${k}_a`, { srgb: true }), texture(`${k}_n`), texture(`${k}_orm`)]); const rep = (t: THREE.Texture) => { const c = t.clone(); c.repeat.setScalar(1 / s.size); return c; };
      m.map = rep(a); m.normalMap = rep(n); m.aoMap = m.roughnessMap = m.metalnessMap = rep(r); m.roughness = 1; m.metalness = 1; m.normalScale.setScalar(s.normalScale ?? 1); m.needsUpdate = true;
    } catch (e) { console.warn('texture set', k, e); } }
    patchBaked(m, u, { baked });
  }
  async function loadLod(file: string, gz?: boolean): Promise<THREE.Object3D> {
    const g = await gltf.parseAsync(await getFile(file, gz), ''); const jobs: Promise<void>[] = [], seen = new Set<THREE.Material>();
    g.scene.traverse((o) => { const mesh = o as THREE.Mesh; if (!mesh.isMesh) return; mesh.castShadow = mesh.receiveShadow = true; const baked = !!mesh.geometry.getAttribute('color'); for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) if (!seen.has(m)) { seen.add(m); jobs.push(dress(m as THREE.MeshStandardMaterial, baked)); } });
    await Promise.all(jobs); return g.scene;
  }
  const load = (id: string, maxLod = 0): Promise<AssetHandle> => {
    const key = `${id}@${maxLod}`; let h = handles.get(key);
    if (!h) handles.set(key, (h = track((async () => {
      const m = await meta(id); if (!m) throw new Error(`asset ${id} not built`); const budget = { low: 2.6e6, medium: 3.2e6, high: 7.5e6, ultra: Infinity }[quality().tier]; const phone = ['low', 'medium'].includes(quality().tier) ? PHONE[id] : undefined; let from = Math.max(maxLod, phone ? Math.max(0, m.lods.findIndex((l, i) => (l.level ?? i) >= phone[0])) : 0); while (from < m.lods.length - 1 && m.lods[from].bytes > budget) from++; const use = m.lods.slice(Math.min(from, m.lods.length - 1)); const got = await Promise.allSettled(use.map((l) => loadLod(l.file, l.gz))), lods: THREE.Object3D[] = [], tris: number[] = []; got.forEach((g, i) => { if (g.status === 'fulfilled') { /* absolute detail level, 0 = full */ g.value.userData.level = use[i].level ?? m.lods.indexOf(use[i]); lods.push(g.value); tris.push(use[i].tris); } }); if (!lods.length) throw (got[0] as PromiseRejectedResult).reason; return { id, lods, tris, bbox: new THREE.Box3().setFromObject(lods[0]) };
    })(), id)));
    return h;
  };
  return {
    has: (id) => have.has(id), load, texture, json: (id) => getJson(id),
    part(id, node) { const key = `${id}#${node}`; let p = parts.get(key); if (!p) parts.set(key, (p = load(id).then((h) => {
      const lods = h.lods.map((l) => { const n = l.getObjectByName(node); if (!n) throw new Error(`${id} has no part ${node}`); const c = n.clone(true); c.position.set(0, 0, 0); if (!(n as THREE.Mesh).isMesh || n.scale.x === 1) c.rotation.set(0, 0, 0); return c; });
      // Quantized meshes carry a decode scale/offset on the node, so keep those when the node itself is the mesh.
      h.lods.forEach((l, i) => { const n = l.getObjectByName(node)!; if ((n as THREE.Mesh).isMesh) { lods[i].position.copy(n.position); lods[i].quaternion.copy(n.quaternion); lods[i].scale.copy(n.scale); } });
      const count = (o: THREE.Object3D) => { let t = 0; o.traverse((x) => { const g = (x as THREE.Mesh).geometry; if (g) t += (g.index?.count ?? g.attributes.position.count) / 3; }); return t; };
      return { id: key, lods, tris: lods.map(count), bbox: new THREE.Box3().setFromObject(lods[0]) }; }))); return p; },
  };
}
