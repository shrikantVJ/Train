import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import type { Station } from './build';
import { sayLamps } from './lamps';

/** Things that are neither models nor people: steam over the tea, and word to the sky about where the platform lamps stand, which then light coaches, people and ballast. */
export interface Extras { update(ctx: Ctx, stations: Station[], anchor: { x: number; y: number; z: number }, near: Station, cam: THREE.Vector3): void; dispose(): void }
const N = 7, MAX = 24;
export function createExtras(ctx: Ctx, root: THREE.Object3D): Extras {
  // Steam: a few soft puffs per stall that swell, thin out and lean with the breeze. One draw call.
  const g = new THREE.PlaneGeometry(1, 1), at = new THREE.InstancedBufferAttribute(new Float32Array(N * MAX * 4), 4); g.setAttribute('aAt', at); at.setUsage(THREE.DynamicDrawUsage);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: ctx.uniforms.uTime, uLamp: ctx.uniforms.uLamp, uDay: { value: 1 } }, vertexShader: `attribute vec4 aAt; uniform float uT; varying vec2 vQ; varying float vA; void main(){ float k = fract(aAt.w + uT * 0.23), id = floor(aAt.w * 97.0); vQ = uv * 2.0 - 1.0; vA = smoothstep(0.0, 0.15, k) * (1.0 - k) * (1.0 - k); vec3 p = aAt.xyz + vec3(0.10 * sin(id + uT * 0.8) * k + 0.16 * k * k, 0.85 * k, 0.09 * cos(id * 1.7 + uT * 0.6) * k); vec4 q = modelViewMatrix * vec4(p, 1.0); float s = 0.07 + 0.36 * k, r = id + uT * 0.4; q.xy += mat2(cos(r), sin(r), -sin(r), cos(r)) * position.xy * s; gl_Position = projectionMatrix * q; }`, fragmentShader: `uniform float uLamp; uniform float uDay; varying vec2 vQ; varying float vA; void main(){ float r = dot(vQ, vQ); if (r > 1.0) discard; float a = (1.0 - r) * (1.0 - r) * (0.75 + 0.25 * sin(vQ.x * 5.0 + vQ.y * 3.0)); gl_FragColor = vec4(vec3(0.9, 0.88, 0.84) * (uDay + 0.75 * uLamp), a * vA * 0.42); }` });
  const steam = new THREE.InstancedMesh(g, m, N * MAX), I = new THREE.Matrix4(); for (let i = 0; i < N * MAX; i++) steam.setMatrixAt(i, I); steam.frustumCulled = false; steam.renderOrder = 6; steam.count = 0; steam.visible = false; steam.userData.key = 'steam'; root.add(steam);
  let last: Station | null = null, made = -1;
  return {
    update(c, stations, anchor, near, cam) {
      const e = c.env; m.uniforms.uDay.value = 1.5 * (1 - e.night) + 0.03; let n = 0; const tot = stations.reduce((a, s) => a + s.steam.length, 0); if (near !== last || tot !== made) { last = near; made = tot; const a = at.array as Float32Array; for (const s of stations) for (const p of s.steam) { if (n >= MAX) break; for (let i = 0; i < N; i++) { const o = (n * N + i) * 4; a[o] = p.x + s.pool.x - anchor.x; a[o + 1] = p.y + s.pool.y - anchor.y; a[o + 2] = p.z + s.pool.z - anchor.z; a[o + 3] = (i + 0.37 * (n % 3)) / N + n; } n++; } at.needsUpdate = true; steam.count = n * N; steam.visible = n > 0; }
      sayLamps(c, near, Math.min(near.plan.s1, Math.max(near.plan.s0, c.track.nearest(cam.x + anchor.x, cam.z + anchor.z, near.plan.mid, near.plan.len).s)));
    },
    dispose() { steam.removeFromParent(); steam.dispose(); g.dispose(); m.dispose(); sayLamps(ctx, null, 0); },
  };
}
