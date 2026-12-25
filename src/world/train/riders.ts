import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { Ctx } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { baysOf } from './consist';
import type { Vehicle } from './rake';

/** Part of a figure: ellipsoid or limb, tagged 0 skin, 1 cloth, 2 hair, 3 second cloth. */
const tag = (g: THREE.BufferGeometry, k: number) => { const n = g.attributes.position.count; g.setAttribute('part', new THREE.BufferAttribute(new Float32Array(n).fill(k), 1)); g.deleteAttribute('uv'); return g; };
let FINE = 1; /* phones use rounder numbers of facets */
const ball = (x: number, y: number, z: number, a: number, b: number, c: number, k: number, seg = 10, tilt = 0) => tag(new THREE.SphereGeometry(1, Math.max(5, Math.round(seg * FINE)), Math.max(4, Math.round(seg * 0.75 * FINE))).scale(a, b, c).rotateZ(tilt).translate(x, y, z), k);
const limb = (a: number[], b: number[], r0: number, r1: number, k: number) => { const A = new THREE.Vector3(...(a as [number, number, number])), B = new THREE.Vector3(...(b as [number, number, number])), d = B.clone().sub(A), g = new THREE.CapsuleGeometry(1, d.length(), FINE < 1 ? 1 : 2, FINE < 1 ? 5 : 7); const p = g.attributes.position, L = d.length(); for (let i = 0; i < p.count; i++) { const y = p.getY(i), t = Math.min(1, Math.max(0, y / L + 0.5)), r = r0 + (r1 - r0) * t, over = Math.max(0, Math.abs(y) - L / 2) * Math.sign(y); p.setXYZ(i, p.getX(i) * r, Math.sign(y) * Math.min(Math.abs(y), L / 2) + over * r, p.getZ(i) * r); } g.computeVertexNormals(); return tag(g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())).translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2), k); };
/** Seated torso from the hips up. Faces +X, the window is on +Z. Origin on the seat. Meant for 5 m and beyond, through bars or glass. */
function bust(v: number, mirror: boolean): THREE.BufferGeometry {
  const P: THREE.BufferGeometry[] = [], lean = [0.05, -0.04, 0.09, 0][v], hz = [0.05, 0.02, 0.08, -0.02][v], hx = lean + [0.05, 0.02, 0.1, 0.03][v], hy = 0.76;
  P.push(ball(0, 0.16, 0, 0.13, 0.2, 0.17, 1), ball(lean * 0.5, 0.36, 0, 0.115, 0.22, 0.175, 1), ball(lean, 0.5, 0, 0.1, 0.1, 0.205, 1), limb([lean, 0.55, hz * 0.4], [hx - 0.01, 0.67, hz], 0.052, 0.046, 0)); // body and neck
  P.push(ball(hx + 0.012, hy, hz, 0.082, 0.112, 0.072, 0, 14), ball(hx + 0.078, hy - 0.015, hz, 0.02, 0.026, 0.014, 0, 10), ball(hx + 0.035, hy - 0.07, hz, 0.052, 0.04, 0.048, 0, 14)); for (const s of [-1, 1]) P.push(ball(hx - 0.005, hy - 0.01, hz + s * 0.071, 0.018, 0.028, 0.01, 0, 8)); // head, nose, jaw, ears
  P.push(ball(hx - 0.016, hy + 0.028, hz, 0.088, 0.1, 0.079, 2, 12)); if (v === 1) P.push(ball(hx - 0.105, hy - 0.02, hz, 0.042, 0.045, 0.045, 2, 12), limb([-0.07, 0.55, 0.13], [0.1, 0.22, -0.08], 0.05, 0.075, 3), limb([-0.1, 0.52, 0.13], [-0.12, 0.1, 0.13], 0.055, 0.07, 3)); if (v === 3) P.push(ball(hx - 0.02, hy + 0.01, hz, 0.094, 0.115, 0.086, 3, 12), limb([lean - 0.03, 0.56, -0.12], [lean - 0.03, 0.56, 0.14], 0.07, 0.07, 3));
  const sh = (s: number) => [lean, 0.51, s * 0.185], arm = (s: number, e: number[], h: number[]) => { P.push(limb(sh(s), e, 0.058, 0.044, 1), limb(e, h, 0.04, 0.03, 0), ball(h[0], h[1], h[2], 0.045, 0.022, 0.034, 0, 10)); };
  if (v === 0 || v === 2) arm(1, [lean + 0.1, 0.34, 0.34], [lean + 0.32, 0.36, 0.33]); else arm(1, [lean + 0.03, 0.26, 0.25], [lean + 0.25, 0.14, 0.14]); if (v === 2) arm(-1, [lean + 0.2, 0.3, -0.15], [hx + 0.09, hy - 0.12, hz - 0.03]); else arm(-1, [lean + 0.03, 0.26, -0.24], [lean + 0.26, 0.12, -0.12]);
  const out = mergeGeometries(P.map((g) => (g.index ? g.toNonIndexed() : g)))!; if (!mirror) return out;
  // Mirrored twin, winding swapped, so the leaning arm is always the one by the window.
  out.scale(1, 1, -1); for (const a of Object.values(out.attributes)) for (let i = 0; i < a.count; i += 3) for (let k = 0; k < a.itemSize; k++) { const t = a.getComponent(i + 1, k); a.setComponent(i + 1, k, a.getComponent(i + 2, k)); a.setComponent(i + 2, k, t); }
  return out;
}
const CLOTH = ['#b9c4cf', '#7d2f35', '#27486b', '#c79a3b', '#e0ddd2', '#3d6b52', '#8a4a78', '#1f2a37', '#b5562f', '#5d8aa0', '#d8b7a6', '#444b3a'], SKIN = ['#8a5a3c', '#7a4c31', '#9c6b48', '#6a4029', '#a87a56'];

/** People at the windows of sleeper and general coaches. Pure scene dressing. */
export class Riders {
  readonly group = new THREE.Group(); private m: THREE.InstancedMesh[] = []; private lamp: THREE.InstancedBufferAttribute[] = []; private tint: THREE.InstancedBufferAttribute[] = []; private tint2: THREE.InstancedBufferAttribute[] = []; private n = [0, 0, 0, 0, 0, 0, 0, 0]; private M = new THREE.Matrix4(); private L = new THREE.Matrix4(); private c = CLOTH.map((h) => new THREE.Color(h)); private s = SKIN.map((h) => new THREE.Color(h));
  constructor(private cap: number, phone = false) { FINE = phone ? 0.6 : 1;
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.82, name: 'riders' }); mat.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float part; attribute vec3 aLamp, aTint, aSkin; varying vec3 vLampR, vCol; varying float vUp;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvUp = objectNormal.y;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLampR = aLamp; vCol = part < 0.5 ? aSkin : part < 1.5 ? aTint : part < 2.5 ? vec3(0.012, 0.010, 0.009) : aTint.bgr * 0.8 + 0.06;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLampR, vCol; varying float vUp;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = vCol;').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse *= 0.32; reflectedLight.indirectSpecular *= 0.3; reflectedLight.indirectDiffuse += diffuseColor.rgb * vLampR * (0.42 + 0.34 * vUp);'); };
    for (let v = 0; v < 8; v++) { const g = bust(v % 4, v > 3), at = (k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(THREE.DynamicDrawUsage); return a; }; const a = at(3), b = at(3), c = at(3); g.setAttribute('aLamp', a); g.setAttribute('aTint', b); g.setAttribute('aSkin', c); this.lamp.push(a); this.tint.push(b); this.tint2.push(c); const im = new THREE.InstancedMesh(g, mat, cap); im.frustumCulled = false; im.receiveShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; this.m.push(im); this.group.add(im); } this.group.name = 'riders';
  }
  begin() { this.n.fill(0); }
  add(ctx: Ctx, v: Vehicle, key: number) {
    const k = v.coach.kind, bays = baysOf(v.coach.asset), n = bays.x.length; if ((k !== 'sleeper' && k !== 'general') || v.coach.asset.startsWith('wagon')) return; const h = ctx.env.hourLocal, awake = h > 22.2 || h < 5.4 ? 0.12 : k === 'general' ? 0.92 : 0.62;
    for (let b = 0; b < n; b++) for (const side of [-1, 1]) for (const face of [-1, 1]) { const id = b * 4 + (side + 1) + (face + 1) / 2, r = hash2(id, key); if (r > awake) continue; const t = Math.floor(hash2(id, key + 9) * 4) + (side * face < 0 ? 4 : 0), i = this.n[t]; if (i >= this.cap) continue; this.n[t]++;
      const q = hash2(id, key + 21), rock = Math.sin(ctx.time * (0.5 + q) + id) * 0.02; this.L.makeRotationY((face > 0 ? 0 : Math.PI) + (q - 0.5) * 0.5 + rock); this.L.setPosition(bays.x[b] - face * (bays.half + 0.08 * q), v.dims.floor + 0.47, side * (bays.side + 0.05 * q)); this.M.multiplyMatrices(v.body, this.L); this.M.toArray(this.m[t].instanceMatrix.array, i * 16); const c = this.c[Math.floor(hash2(id, key + 33) * this.c.length)], s = this.s[Math.floor(q * this.s.length)]; this.tint[t].setXYZ(i, c.r, c.g, c.b); this.tint2[t].setXYZ(i, s.r, s.g, s.b); this.lamp[t].setXYZ(i, v.lamp.r, v.lamp.g, v.lamp.b); }
  }
  end() { this.m.forEach((m, t) => { m.count = this.n[t]; m.visible = m.count > 0; if (m.count) m.instanceMatrix.needsUpdate = this.lamp[t].needsUpdate = this.tint[t].needsUpdate = this.tint2[t].needsUpdate = true; }); }
  dispose() { this.m.forEach((m) => { m.geometry.dispose(); m.dispose(); }); (this.m[0].material as THREE.Material).dispose(); }
}
