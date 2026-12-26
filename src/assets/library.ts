import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import type { AssetHandle, AssetLibrary, Quality, Uniforms } from '../core/contracts';
import pack from '../../tools/pack.json';
import { getFile, getJson } from './files';
import { patchBaked } from './bakedLight';
import { blockTexture, decode, pack as blocks, packs, type Pic, PixelKeeper, shrink, type Use } from './pictures';
import { Shelf } from './shelf'; import { turn } from './turn';

interface Meta { id: string; lods: { file: string; tris: number; bytes: number; /** set in the single-file build, which carries only some levels */ level?: number; /** hosted build: stored gzipped as file + '.gz' */ gz?: boolean }[] }
/** Phones start at these detail levels; the same list the single-file build carries. Keeps a ride near 25 MB. */
const PHONE = pack as Record<string, number[]>;
/** Metres covered by one repeat of each tiling set; sizes come from public/textures/sets.json when present. */
type Sets = Record<string, { size: number; normalScale?: number }>;

/** Kits whose pictures are only read, never drawn: the towns copy them into one texture array of at most 512 px. */
const READ = /^(props_rural|props_urban|lm_tamil|lm_deccan)/;
/** Kits drawn as they are and also read by the crowd and the towns: their pictures stay plain pixels. */
const PLAIN = /^(props_life|stn_people)/;
export interface Library extends AssetLibrary { /** call now and then while riding: frees pictures and files nobody needs any more */ tend(): void }

/** Loads models, tiling textures and data; applies the shared material rules once per material. */
export function createLibrary(renderer: THREE.WebGLRenderer, u: Uniforms, quality: () => Quality, onProgress?: (done: number, total: number, label: string) => void, /** big kits that can wait: resolves when the ride comes near a place that needs this file */ gate?: (id: string) => Promise<void> | null): Library {
  if (typeof Worker !== 'undefined') try { MeshoptDecoder.useWorkers?.(2); } catch { /* decoded here instead */ }
  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); const metas = new Map<string, Promise<Meta | null>>(), handles = new Shelf<AssetHandle>(), files = new Shelf<THREE.Object3D>(), parts = new Shelf<AssetHandle>(), have = new Set<string>(), pixels = new PixelKeeper(renderer);
  const tex = new Map<string, { p: Promise<THREE.Texture>; /** pixels dropped */ shut: boolean }>(), reps = new Map<string, Promise<THREE.Texture[]>>(), phone = () => quality().tier === 'low' || quality().tier === 'medium';
  packs(renderer); let sets: Promise<Sets> | null = null, done = 0, total = 0; const setsOf = (): Promise<Sets> => (sets ??= getJson<Sets>("textures/sets.json").catch((e): Sets => { sets = null; console.warn('sets.json', String(e)); return {}; }));
  const track = <T>(p: Promise<T>, label: string) => { total++; onProgress?.(done, total, label); return p.finally(() => { done++; onProgress?.(done, total, label); }); };
  const meta = (id: string) => { let m = metas.get(id); if (!m) metas.set(id, (m = getJson<Meta>(`assets/${id}.json`).then((x) => (have.add(id), x)).catch(() => null))); return m; };

  /** Roughness and shading masks carry little detail, so phones get them at half size. */
  const sizeOf = (id: string) => { const m = quality().textureMax; return phone() && /_orm$/.test(id) ? m / 2 : m; };
  const small = (id: string) => { const t = quality().tier; return /_(a|n|orm)$/.test(id) && (t === 'low' || (t === 'medium' && id.endsWith('_orm'))); };
  /** Phones download small copies (tools/texlow.mjs); the full file is the fallback, as in the single-file build. */
  const bytes = async (id: string) => (small(id) ? await getFile(`texlow/${id}.webp`).catch(() => getFile(`textures/${id}.webp`)) : getFile(`textures/${id}.webp`));
  const picture = async (id: string) => decode(await bytes(id), sizeOf(id)), squeeze = () => quality().tier !== 'ultra' && packs(renderer), looks = new Shelf<THREE.Texture>();
  const useOf = (id: string): Use | null => (/^(water|noise|ground)/.test(id) ? null : id.endsWith('_a') ? 'colour' : id.endsWith('_n') ? 'relief' : id.endsWith('_orm') ? 'numbers' : null);
  function texture(id: string, o: { srgb?: boolean; repeat?: boolean; read?: boolean } = {}): Promise<THREE.Texture> {
    // To be copied, never drawn: plain pixels that go when the copying is done.
    if (o.read) return looks.get(id, () => track(picture(id).then((b) => { const x = new THREE.Texture(b); x.name = id; x.flipY = false; if (o.srgb) x.colorSpace = THREE.SRGBColorSpace; return x; }), id));
    const use = squeeze() ? useOf(id) : null, blocksOf = async () => (await blocks({ buf: await bytes(id) }, sizeOf(id), use!))!; const key = `${id}|${o.srgb ?? false}`; let e = tex.get(key);
    if (!e) { const n = { shut: false, p: null as never as Promise<THREE.Texture> }; tex.set(key, (e = n)); n.p = track((async () => {
      const x = use ? blockTexture(await blocksOf()) : new THREE.Texture(await picture(id)); x.name = id; x.flipY = false; x.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; x.wrapS = x.wrapT = o.repeat === false ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; x.anisotropy = Math.min(quality().anisotropy, renderer.capabilities.getMaxAnisotropy()); x.needsUpdate = true; pixels.watch(x, () => { n.shut = true; }); return x;
    })(), id); return n.p; }
    // Asked for again after its pixels were let go: read them back first, since the caller may want to copy them.
    if (e.shut) { const n = e, old = e.p; n.shut = false; n.p = (async () => { const x = await old; try { if ((x as THREE.CompressedTexture).isCompressedTexture) { const b = await blocksOf(); b.levels.forEach((l, i) => { const q = (x as THREE.CompressedTexture).mipmaps![i]; if (q) q.data = l.data; }); } else x.source.data = (await picture(id)) as never; pixels.watch(x, () => { n.shut = true; }); return x; } catch (err) { n.shut = true; n.p = old; throw err; } })(); } else void e.p.then((x) => pixels.touch(x), () => { if (tex.get(key) === e) setTimeout(() => { tex.delete(key); reps.clear(); }, 30000); });
    return e.p;
  }
  /** The three maps of a tiling set at its real size, shared by every material that uses the set, so each goes to the graphics chip once. */
  const tiled = (k: string, size: number) => { let r = reps.get(k); if (!r) reps.set(k, (r = Promise.all([texture(`${k}_a`, { srgb: true }), texture(`${k}_n`), texture(`${k}_orm`)]).then((l) => l.map((t) => { const c = t.clone(); c.repeat.setScalar(1 / size); return c; })))); return r; };
  async function dress(m: THREE.MeshStandardMaterial, baked: boolean, read: boolean) {
    // Real transmission makes three.js draw the whole scene a second time. Glass here is plain alpha with reflections.
    const ph = m as THREE.MeshPhysicalMaterial; if (ph.transmission > 0) { ph.transmission = 0; ph.thickness = 0; m.transparent = true; m.opacity = Math.min(m.opacity, 0.35); m.depthWrite = false; }
    if (m.name.startsWith('GLASS')) { m.transparent = true; m.opacity = Math.min(m.opacity, 0.28); m.roughness = Math.min(m.roughness, 0.06); m.metalness = 0; m.depthWrite = false; m.envMapIntensity = 1.6; return; }
    const k = /^T_([a-z0-9_]+?)__/.exec(m.name)?.[1];
    if (k) { const s = (await setsOf())[k]; if (s) try {
      if (read) { const a = await texture(`${k}_a`, { srgb: true, read: true }); m.map = new THREE.Texture(); m.map.source = a.source; m.map.colorSpace = a.colorSpace; m.map.repeat.setScalar(1 / s.size); m.roughness = 1; m.metalness = 1; return; }
      const [a, n, r] = await tiled(k, s.size);
      m.map = a; m.normalMap = n; m.aoMap = m.roughnessMap = m.metalnessMap = r; m.roughness = 1; m.metalness = 1; m.normalScale.setScalar(s.normalScale ?? 1); m.needsUpdate = true;
    } catch (e) { console.warn('texture set', k, e); } }
    patchBaked(m, u, { baked });
  }
  /** Pictures inside a model file obey the same size limits as the tiling sets. */
  async function fit(mats: Set<THREE.Material>, read: boolean, plain: boolean, leafy: boolean) {
    const max = quality().textureMax, top = read ? Math.min(max, 512) : max, seen = new Map<Pic, { t: THREE.Texture; max: number; as: Use }>(); for (const q of mats) { const m = q as THREE.MeshStandardMaterial; for (const [t, k, as] of [[m.map, 1, 'colour'], [m.emissiveMap, 1, 'colour'], [m.normalMap, 1, leafy ? 'numbers' : 'relief'], [m.roughnessMap, 0.5, 'numbers'], [m.metalnessMap, 0.5, 'numbers'], [m.aoMap, 0.5, 'numbers']] as const) if (t?.source && !/^T_/.test(m.name)) { const w = phone() ? top * k : top, o = seen.get(t.source); if (!o) seen.set(t.source as Pic, { t, max: w, as }); else o.max = Math.max(o.max, w); } }
    const swap = new Map<unknown, THREE.CompressedTexture>(), pack = !read && !plain && squeeze(); await Promise.all([...seen].map(async ([s, { t, max: w, as }]) => { const b = s.data as unknown; if (!(b instanceof ImageBitmap)) return; const big = Math.max(b.width, b.height) > 2048;
      if (pack && !big && b.width * b.height > 4096) try { const l = await blocks({ bmp: b }, w, as); if (l) { const x = blockTexture(l, t); swap.set(s, x); pixels.watch(x); return; } } catch (e) { console.warn('picture blocks', e); return; }
      if (!big && b.width > w) s.data = (await shrink(b, w)) as never; /* atlases of far pictures are sized by their owner */ pixels.watch(t); }));
    if (swap.size) for (const m of mats) for (const k of ['map', 'emissiveMap', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'] as const) { const q = m as THREE.MeshStandardMaterial, t = q[k], x = t && swap.get(t.source); if (x) q[k] = x; }
  }
  const loadLod = (file: string, read: boolean, gz?: boolean): Promise<THREE.Object3D> => files.get(file, async () => {
    const raw = await getFile(file, gz); await turn(); const g = await gltf.parseAsync(raw, ''), jobs: Promise<void>[] = [], seen = new Map<THREE.Material, boolean>();
    g.scene.traverse((o) => { const mesh = o as THREE.Mesh; if (!mesh.isMesh) return; mesh.castShadow = mesh.receiveShadow = true; for (const a of [...Object.values(mesh.geometry.attributes), mesh.geometry.index]) if (a) (a as { lib?: boolean }).lib = true; const baked = !!mesh.geometry.getAttribute('color'); for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) if (!seen.has(m)) seen.set(m, baked); });
    await turn(); await fit(new Set(seen.keys()), read, PLAIN.test(file.split('/').pop()!), /(^|\/)veg_/.test(file)); for (const [m, baked] of seen) jobs.push(dress(m as THREE.MeshStandardMaterial, baked, read)); await Promise.all(jobs); await turn(); return g.scene;
  });
  const load = (id: string, maxLod = 0): Promise<AssetHandle> => {
    return handles.get(`${id}@${maxLod}`, async () => { const g = gate?.(id); if (g) await g; return track((async () => {
      const m = await meta(id); if (!m) throw new Error(`asset ${id} not built`); const budget = { low: 2.6e6, medium: 3.2e6, high: 7.5e6, ultra: Infinity }[quality().tier]; const light = phone() ? PHONE[id] : undefined; let from = Math.max(maxLod, light ? Math.max(0, m.lods.findIndex((l, i) => (l.level ?? i) >= light[0])) : 0); while (from < m.lods.length - 1 && m.lods[from].bytes > budget) from++; const use = m.lods.slice(Math.min(from, m.lods.length - 1)); const got = await Promise.allSettled(use.map((l) => loadLod(l.file, READ.test(id), l.gz))), lods: THREE.Object3D[] = [], tris: number[] = []; got.forEach((g, i) => { if (g.status === 'fulfilled') { /* absolute detail level, 0 = full */ g.value.userData.level = use[i].level ?? m.lods.indexOf(use[i]); lods.push(g.value); tris.push(use[i].tris); } }); if (!lods.length) throw (got[0] as PromiseRejectedResult).reason; return { id, lods, tris, bbox: new THREE.Box3().setFromObject(lods[0]) };
    })(), id); });
  };
  return {
    has: (id) => have.has(id), load, texture, json: (id) => (id === 'textures/sets.json' ? setsOf() : getJson(id)) as never,
    part(id, node) { const key = `${id}#${node}`; return parts.get(key, () => load(id).then((h) => {
      const lods = h.lods.map((l) => { const n = l.getObjectByName(node); if (!n) throw new Error(`${id} has no part ${node}`); const c = n.clone(true); c.position.set(0, 0, 0); if (!(n as THREE.Mesh).isMesh || n.scale.x === 1) c.rotation.set(0, 0, 0); return c; });
      // Quantized meshes carry a decode scale/offset on the node, so keep those when the node itself is the mesh.
      h.lods.forEach((l, i) => { const n = l.getObjectByName(node)!; if ((n as THREE.Mesh).isMesh) { lods[i].position.copy(n.position); lods[i].quaternion.copy(n.quaternion); lods[i].scale.copy(n.scale); } });
      const count = (o: THREE.Object3D) => { let t = 0; o.traverse((x) => { const g = (x as THREE.Mesh).geometry; if (g) t += (g.index?.count ?? g.attributes.position.count) / 3; }); return t; };
      return { id: key, lods, tris: lods.map(count), bbox: new THREE.Box3().setFromObject(lods[0]) }; })); },
    tend() { pixels.tend(); looks.tend(); handles.tend(); files.tend(); parts.tend(); },
  };
}
