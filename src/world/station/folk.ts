import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { AssetHandle } from '../../core/contracts';

/**
 * Scripted stand-ins for a few of the platform's regulars, used when blender/assets/stn_people.py has not been built: people asleep under a sheet, crows and pigeons.
 * Same space as the models: front +X, feet at y = 0. Materials carry only a colour or a small print; the crowd turns them into layers of its cloth texture.
 */
const noise = (x: number, y: number) => Math.sin(x * 3.1 + y * 1.7) * 0.5 + Math.sin(x * 7.3 - y * 5.1 + 1.3) * 0.3 + Math.sin(x * 13.7 + y * 11.3 + 0.4) * 0.2;
function handle(id: string, parts: [THREE.BufferGeometry, THREE.Material][]): AssetHandle { const g = new THREE.Group(); let t = 0; for (const [q, m] of parts) { q.computeVertexNormals(); t += (q.index?.count ?? 0) / 3; g.add(new THREE.Mesh(q, m)); } return { id, lods: [g], tris: [t], bbox: new THREE.Box3().setFromObject(g) }; }
const plain = (name: string, c: string) => new THREE.MeshStandardMaterial({ name, color: c, roughness: 0.9 });
function print(name: string, draw: (g: CanvasRenderingContext2D) => void) { const c = document.createElement('canvas'); c.width = c.height = 256; draw(c.getContext('2d')!); const m = new THREE.MeshStandardMaterial({ name, roughness: 0.9 }); m.map = new THREE.CanvasTexture(c); return m; }

/** A body under a bedsheet is a landscape: head, shoulders, hip, knees and feet are hills, the cloth drapes between them to the floor. */
function sleeper(side: number): THREE.BufferGeometry {
  const nx = 40, nz = 15, L = 1.9, W = 0.98, hills: [number, number, number, number, number][] = [[-0.76, 0, 0.21, 0.13, 0.12], [-0.5, 0, 0.26, 0.2, 0.24], [-0.22, 0.01, 0.23, 0.26, 0.21], [0.08, 0.02 * side, 0.25, 0.22, 0.2], [0.42, 0.1 * side, 0.27, 0.2, 0.15], [0.66, 0.04 * side, 0.18, 0.2, 0.12], [0.86, 0.02, 0.2, 0.1, 0.11]], g = new THREE.PlaneGeometry(L, W, nx, nz), p = g.getAttribute('position');
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getY(i); let h = 0; for (const [cx, cz, top, rx, rz] of hills) { const d = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2; h = Math.max(h, top * Math.exp(-0.62 * d ** 1.25)); } const edge = Math.min(1, (0.5 - Math.abs(z / W)) * 7, (0.5 - Math.abs(x / L)) * 14), fold = (0.007 * Math.abs(Math.sin(x * 19 + z * 8 + noise(x, z) * 2.4)) + 0.008 * noise(x * 1.7, z * 2.1)) * edge; p.setXYZ(i, x + 0.012 * noise(z * 4, x), Math.max(0.012, h * edge + fold + 0.018), z + 0.05 * noise(x * 2.2, 1)); }
  const ix = g.index!.array as Uint16Array; for (let i = 0; i < ix.length; i += 3) { const a = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = a; } return g;
}
function bird(L: number, body: string, neck: string, beak: string, wing: string, id: string): AssetHandle {
  const b = new THREE.SphereGeometry(1, 12, 8); b.scale(0.4 * L, 0.17 * L, 0.17 * L); b.rotateZ(0.32); b.translate(-0.08 * L, 0.42 * L, 0); const t = new THREE.SphereGeometry(1, 6, 4); t.scale(0.24 * L, 0.02 * L, 0.08 * L); t.rotateZ(0.25); t.translate(-0.58 * L, 0.27 * L, 0); const h = new THREE.SphereGeometry(0.1 * L, 9, 7); h.translate(0.36 * L, 0.84 * L, 0); const n = new THREE.CylinderGeometry(0.075 * L, 0.13 * L, 0.36 * L, 8, 1, true); n.rotateZ(-0.5); n.translate(0.25 * L, 0.67 * L, 0); const k = new THREE.ConeGeometry(0.03 * L, 0.2 * L, 5); k.rotateZ(-Math.PI / 2 - 0.12); k.translate(0.53 * L, 0.82 * L, 0); const w: THREE.BufferGeometry[] = [], l: THREE.BufferGeometry[] = []; for (const s of [-1, 1]) { const q = new THREE.SphereGeometry(1, 8, 5); q.scale(0.36 * L, 0.12 * L, 0.035 * L); q.rotateZ(0.36); q.translate(-0.17 * L, 0.42 * L, s * 0.15 * L); w.push(q); const c = new THREE.CylinderGeometry(0.013 * L, 0.013 * L, 0.3 * L, 4, 1, true); c.translate(0, 0.14 * L, s * 0.07 * L); l.push(c); }
  return handle(id, [[b, plain(`${id}_body`, body)], [mergeGeometries([h, n])!, plain(`${id}_neck`, neck)], [mergeGeometries([k, ...l])!, plain(`${id}_beak`, beak)], [mergeGeometries([t, ...w])!, plain(`${id}_wing`, wing)]]);
}
export function scriptedFolk(name: string): AssetHandle | null {
  if (name === 'person_sleep_sheet' || name === 'person_sleep_back') { const second = name.endsWith('back'), mat = new THREE.BoxGeometry(2.02, 0.012, 1.02, 1, 1, 1); mat.translate(0, 0.007, 0); const bag = new THREE.SphereGeometry(1, 10, 7); bag.scale(0.17, 0.09, 0.24); bag.translate(-0.98, 0.08, 0.02);
    const cloth = print(second ? 'cloth_sheet_b' : 'cloth_sheet_a', (g) => { g.fillStyle = second ? '#6f7f98' : '#a5483f'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 8; i++) { g.fillStyle = second ? 'rgba(225,220,205,.55)' : 'rgba(230,205,150,.6)'; g.fillRect(i * 32 + 4, 0, second ? 6 : 10, 256); g.fillRect(0, i * 32 + 4, 256, second ? 3 : 10); g.fillStyle = 'rgba(30,36,70,.5)'; g.fillRect(i * 32 + 20, 0, 3, 256); } });
    return handle(name, [[sleeper(second ? -1 : 1), cloth], [mat, plain('cloth_mat', '#5a7a5c')], [bag, plain('cloth_bag', '#38424f')]]); }
  if (name === 'crow') return bird(0.3, '#121215', '#4a474c', '#0c0c0d', '#0d0e12', 'crow'); if (name === 'pigeon') return bird(0.22, '#5d656f', '#2f4d4a', '#7a3a34', '#7b838b', 'pigeon'); return null;
}
