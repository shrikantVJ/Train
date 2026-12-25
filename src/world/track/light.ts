/**
 * Light versions of lineside models. flat(): a kit part as one mesh in plain colours, one draw call instead of four to nine.
 * Sticks: hand-built far masts and posts made of three-sided bars that never get thinner than about a pixel, so an overhead line
 * looks whole to the horizon instead of breaking into dots.
 */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { MeshoptSimplifier } from 'meshoptimizer';
import type { Ctx } from '../../core/contracts';

type P3 = [number, number, number];
export type Means = Record<string, { mean?: number[] }>;
/** Let a frame pass between two pieces of work. */
export const rest = () => new Promise<void>((r) => setTimeout(r, 0));
let means: Promise<Means> | null = null;
export const loadMeans = (ctx: Ctx) => (means ??= Promise.all([ctx.assets.json<Means>('textures/sets.json').catch((): Means => ({})), MeshoptSimplifier.ready]).then(([m]) => m));
const FLAT = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.25, name: 'TRK_flat' });

/** tris: reduce to about this many (keeps vertices, so colours stay put). */
export function flat(root: THREE.Object3D, sets: Means, tris = 0): THREE.Mesh | null {
  root.updateMatrixWorld(true); const out: THREE.BufferGeometry[] = [], c = new THREE.Color();
  root.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return; const mat = (Array.isArray(m.material) ? m.material[0] : m.material) as THREE.MeshStandardMaterial; if (/^GLASS|DECAL/.test(mat.name)) return; const src = m.geometry, n = src.getAttribute('position').count, pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3), col = new Uint8Array(n * 3), P = src.getAttribute('position'), N = src.getAttribute('normal'), B = src.getAttribute('color'); if (!P || !N) return;
    c.copy(mat.color); const k = /^T_([a-z0-9_]+?)__/.exec(mat.name)?.[1], a = k ? sets[k]?.mean : undefined; if (a) { c.r *= a[0] ** 2.2; c.g *= a[1] ** 2.2; c.b *= a[2] ** 2.2; } if (mat.name.startsWith('EMIT')) c.multiplyScalar(0.12);
    for (let i = 0; i < n; i++) { pos[i * 3] = P.getX(i); pos[i * 3 + 1] = P.getY(i); pos[i * 3 + 2] = P.getZ(i); nrm[i * 3] = N.getX(i); nrm[i * 3 + 1] = N.getY(i); nrm[i * 3 + 2] = N.getZ(i); const ao = B && B.itemSize === 4 ? 0.45 + 0.55 * B.getW(i) : 1; col[i * 3] = Math.min(255, c.r * ao * 255); col[i * 3 + 1] = Math.min(255, c.g * ao * 255); col[i * 3 + 2] = Math.min(255, c.b * ao * 255); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nrm, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3, true)); g.setIndex(new THREE.BufferAttribute(src.index ? Uint32Array.from({ length: src.index.count }, (_, i) => src.index!.getX(i)) : Uint32Array.from({ length: n }, (_, i) => i), 1)); g.applyMatrix4(m.matrixWorld); out.push(g);
  });
  if (!out.length) return null; const g = out.length > 1 ? mergeGeometries(out)! : out[0], ix = g.index!.array as Uint32Array;
  if (tris && ix.length / 3 > tris * 1.2) { const r = MeshoptSimplifier.simplify(ix, g.getAttribute('position').array as Float32Array, 3, tris * 3, 0.06, ['Prune'])[0]; if (r.length) g.setIndex(new THREE.BufferAttribute(r, 1)); }
  if (g.getAttribute('position').count < 65536) g.setIndex(new THREE.BufferAttribute(new Uint16Array(g.index!.array), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); const mesh = new THREE.Mesh(g, FLAT); mesh.castShadow = mesh.receiveShadow = true; return mesh;
}

/** One pixel at one metre, in metres; set every frame by the overhead line. */
export const pixel = { value: 0.001 };
let stickMat: THREE.MeshStandardMaterial | null = null;
function stickMaterial() {
  if (stickMat) return stickMat; const m = (stickMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.25, name: 'TRK_stick' }));
  m.onBeforeCompile = (s) => { s.uniforms.uStickPx = pixel; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aOut; uniform float uStickPx;').replace('#include <begin_vertex>', `vec3 transformed = position; { vec4 stC = vec4(position - aOut, 1.0);
    #ifdef USE_INSTANCING
      stC = instanceMatrix * stC;
    #endif
    float stR = length(aOut), stD = -(modelViewMatrix * stC).z; transformed += aOut * (min(4.0, max(1.0, 0.55 * uStickPx * stD / max(stR, 1e-4))) - 1.0); }`); };
  m.customProgramCacheKey = () => 'trk-stick'; return m;
}
export class Sticks {
  private p: number[] = []; private n: number[] = []; private o: number[] = []; private c: number[] = []; private i: number[] = []; private col = new THREE.Color();
  color(hex: string) { this.col.set(hex); return this; }
  /** Bar from a to b, half width r; sides 3 or 4. */
  bar(a: P3, b: P3, r: number, sides = 3) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1, D = d.map((v) => v / l), h = Math.abs(D[1]) > 0.8 ? [1, 0, 0] : [0, 1, 0], u = [D[1] * h[2] - D[2] * h[1], D[2] * h[0] - D[0] * h[2], D[0] * h[1] - D[1] * h[0]], ul = Math.hypot(...u), U = u.map((v) => v / ul), V = [D[1] * U[2] - D[2] * U[1], D[2] * U[0] - D[0] * U[2], D[0] * U[1] - D[1] * U[0]], base = this.p.length / 3;
    for (const e of [a, b]) for (let k = 0; k < sides; k++) { const t = ((k + 0.5) / sides) * Math.PI * 2, x = Math.cos(t), y = Math.sin(t), q = [0, 1, 2].map((j) => U[j] * x + V[j] * y); for (let j = 0; j < 3; j++) { this.p.push(e[j] + q[j] * r); this.n.push(q[j]); this.o.push(q[j] * r); } this.c.push(this.col.r, this.col.g, this.col.b); }
    for (let k = 0; k < sides; k++) { const k2 = (k + 1) % sides; this.i.push(base + k, base + k2, base + sides + k2, base + k, base + sides + k2, base + sides + k); } return this;
  }
  mesh(): THREE.Mesh { const g = new THREE.BufferGeometry(), f = (a: number[], w = 3) => new THREE.BufferAttribute(new Float32Array(a), w); g.setAttribute('position', f(this.p)); g.setAttribute('normal', f(this.n)); g.setAttribute('aOut', f(this.o)); g.setAttribute('color', f(this.c)); g.setIndex(this.i); g.computeBoundingSphere(); g.computeBoundingBox(); const m = new THREE.Mesh(g, stickMaterial()); m.castShadow = false; m.receiveShadow = false; return m; }
}
