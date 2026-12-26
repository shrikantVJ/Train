import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { AssetLibrary } from '../../core/contracts';
import type { Variant } from './kinds';
import { standIn } from './standins';
import { turn } from '../../assets/turn';

/** One drawable piece of a plant: all triangles of one LOD that share a material. */
export interface Part { geometry: THREE.BufferGeometry; material: THREE.MeshStandardMaterial; leaf: boolean; /** whole-branch card */ spray: boolean }
export interface PlantModel { variant: Variant; lods: Part[][]; tris: number[]; height: number; radius: number; /** height of the middle of the leaves */ crown: number; real: boolean; /** another plant that takes its place because its own kit did not arrive, and at what size */ proxy?: [string, number] }
/** Nearest look in the common tree kit for the hill trees, for when their kit cannot be fetched. */
const PROXY: Record<string, [string, number]> = { deodar_a: ['pine_a', 1.4], deodar_b: ['pine_a', 0.95], bluepine_a: ['pine_a', 1.3], chir_a: ['pine_a', 1.25], chir_b: ['pine_a', 0.8], chinar_a: ['bare_a', 2.4], poplar_a: ['eucalyptus_b', 1.1], willow_a: ['bare_a', 1.1], apple_a: ['bare_a', 0.55], ever_a: ['tamarind_a', 1.6], ever_b: ['mango_a', 1.45], ever_c: ['mango_b', 1.1], sal_a: ['teak_a', 1.4], sal_b: ['teak_a', 0.9] };

/** Float copy with only what the foliage shader reads. The packed originals stay untouched in the library cache. */
function toFloat(src: THREE.BufferGeometry, m: THREE.Matrix4, height: number): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(), n = src.attributes.position.count, copy = (a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, k: number) => { const f = new Float32Array(n * k); for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) f[i * k + c] = a.getComponent(i, c); return new THREE.BufferAttribute(f, k); };
  g.setAttribute('position', copy(src.attributes.position as THREE.BufferAttribute, 3)); if (src.attributes.normal) g.setAttribute('normal', copy(src.attributes.normal as THREE.BufferAttribute, 3)); g.applyMatrix4(m); if (!src.attributes.normal) g.computeVertexNormals();
  g.setAttribute('uv', src.attributes.uv ? copy(src.attributes.uv as THREE.BufferAttribute, 2) : new THREE.BufferAttribute(new Float32Array(n * 2), 2));
  const pos = g.attributes.position; let sway: THREE.BufferAttribute; if (src.attributes.uv1) sway = copy(src.attributes.uv1 as THREE.BufferAttribute, 2); else { sway = new THREE.BufferAttribute(new Float32Array(n * 2), 2); for (let i = 0; i < n; i++) sway.setXY(i, Math.min(1, Math.max(0, pos.getY(i) / height)) ** 2, (Math.abs(Math.sin(pos.getX(i) * 12.9 + pos.getZ(i) * 7.3)) * 43.7) % 1); }
  g.setAttribute('sway', sway); const sky = new Float32Array(n), col = src.attributes.color; for (let i = 0; i < n; i++) sky[i] = col && col.itemSize === 4 ? 0.25 + 0.75 * col.getW(i) : 1; g.setAttribute('skyVis', new THREE.BufferAttribute(sky, 1));
  if (src.index) g.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(src.index.array) : new Uint16Array(src.index.array), 1)); return g;
}
const mats = new Map<THREE.Material, THREE.MeshStandardMaterial>();
function ownMaterial(src: THREE.MeshStandardMaterial): THREE.MeshStandardMaterial {
  let m = mats.get(src); if (m) return m; m = src.clone(); m.userData = {}; m.onBeforeCompile = () => {}; m.vertexColors = false; m.transparent = false; m.depthWrite = true; m.metalness = 0; m.metalnessMap = null; m.aoMap = null; m.emissive.set(0); if (m.map && (src.transparent || src.alphaTest > 0)) m.alphaTest = /spray/i.test(src.name) ? 0.5 : src.alphaTest > 0 ? Math.min(src.alphaTest, 0.45) : 0.4; mats.set(src, m); return m;
}
function split(root: THREE.Object3D, height: number): Part[] {
  root.updateMatrixWorld(true); const by = new Map<THREE.Material, THREE.BufferGeometry[]>();
  root.traverse((o) => { const mesh = o as THREE.Mesh; if (!mesh.isMesh) return; const m = (Array.isArray(mesh.material) ? mesh.material[0] : mesh.material); let l = by.get(m); if (!l) by.set(m, (l = [])); l.push(toFloat(mesh.geometry, mesh.matrixWorld, height)); });
  return [...by].map(([m, gs]) => { const material = ownMaterial(m as THREE.MeshStandardMaterial), leaf = !/^(BARK|TRUNK|WOOD|STEM|SOIL|T_)/i.test(m.name); if (leaf) material.side = THREE.DoubleSide; const same = gs.every((g) => !!g.index === !!gs[0].index); return { geometry: gs.length === 1 ? gs[0] : mergeGeometries(same ? gs : gs.map((g) => (g.index ? g.toNonIndexed() : g)))!, material, leaf, spray: /spray/i.test(m.name) }; });
}
const triCount = (parts: Part[]) => parts.reduce((t, p) => t + (p.geometry.index?.count ?? p.geometry.attributes.position.count) / 3, 0);

export async function loadModel(assets: AssetLibrary, v: Variant): Promise<PlantModel> {
  let lods: Part[][] | null = null, proxy: [string, number] | undefined; if (PROXY[v.id] && !(await Promise.resolve().then(() => assets.load(v.asset)).then(() => true, () => false))) { proxy = PROXY[v.id]; v = { ...v, from: { asset: 'veg_trees', node: proxy[0], size: proxy[1] } }; }
  try { const h = await assets.part(v.from?.asset ?? v.asset, v.from?.node ?? v.id); const height = Math.max(0.1, h.bbox.max.y); lods = []; for (const l of h.lods) { await turn(); const p = split(l, height); if (p.length) lods.push(p); } if (v.from) for (const l of lods) for (const p of l) p.geometry.scale(v.from.size, v.from.size, v.from.size); } catch (e) { lods = null; if (assets.has(v.asset)) console.warn('[scatter]', v.id, String(e)); }
  // The mid level carries no picture of its own: it reads the spray atlas of the level above.
  if (lods) { let shared: THREE.MeshStandardMaterial | null = null; for (const l of lods) for (const p of l) if (p.spray && p.material.map) shared = p.material; if (shared) for (const l of lods) for (const p of l) if (p.spray) p.material = shared; for (let i = 1; i < lods.length; i++) for (const p of lods[i]) if (!p.material.map && p.material.name) { const q = lods[i - 1].find((x) => x.material.name === p.material.name && x.material.map); if (q) p.material = q.material; } }
  const real = !!lods?.length; if (!real) lods = standIn(v); if (v.layer === 'ground' || !real) while (lods!.length < 3) lods!.push(lods![lods!.length - 1]);
  const box = new THREE.Box3(); for (const p of lods![0]) { p.geometry.computeBoundingBox(); box.union(p.geometry.boundingBox!); }
  // Kits lay their patches out on a grid; a node that is itself the mesh keeps that offset, so bring it home.
  const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2; if (v.layer === 'ground' && !v.from && Math.hypot(cx, cz) > 0.6) { for (const l of new Set(lods!)) for (const p of l) p.geometry.translate(-cx, 0, -cz); box.translate(new THREE.Vector3(-cx, 0, -cz)); }
  let sum = 0, n = 0; for (const p of lods![Math.min(1, lods!.length - 1)]) if (p.leaf) { const a = p.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) { sum += a.getY(i); n++; } }
  return { variant: v, lods: lods!, tris: lods!.map(triCount), height: Math.max(0.1, box.max.y), crown: n ? sum / n : box.max.y * 0.6, radius: Math.max(-box.min.x, box.max.x, -box.min.z, box.max.z), real, proxy };
}
