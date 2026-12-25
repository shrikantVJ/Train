import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';

export type PuffKind = 0 | 1 | 2 | 3 | 4; // dust, leaf, brake dust, steam, water, (sparks use life < .4)
interface Spawn { x: number; y: number; z: number; vx: number; vy: number; vz: number; size: number; grow: number; life: number; kind: number; r: number; g: number; b: number; a: number }

/** One draw call of soft specks: dust, dry leaves, brake dust, water and pantograph sparks. */
export class Specks {
  readonly mesh: THREE.Mesh; private n: number; private p: Float32Array; private v: Float32Array; private q: Float32Array; private c: Float32Array; private head = 0; private iPos: THREE.InstancedBufferAttribute; private iCol: THREE.InstancedBufferAttribute; private iInf: THREE.InstancedBufferAttribute; private g = new THREE.InstancedBufferGeometry(); readonly u = { uFog: { value: 0.0002 }, uLight: { value: new THREE.Color(1, 1, 1) } };
  constructor(cap: number) {
    this.n = cap; this.p = new Float32Array(cap * 3); this.v = new Float32Array(cap * 3); this.q = new Float32Array(cap * 6); this.c = new Float32Array(cap * 4); // q: age, life, size, grow, kind, spin seed
    const pl = new THREE.PlaneGeometry(2, 2); this.g.index = pl.index; this.g.setAttribute('position', pl.attributes.position); const d = (k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(THREE.DynamicDrawUsage); return a; }; this.iPos = d(4); this.iCol = d(4); this.iInf = d(2); this.g.setAttribute('iPos', this.iPos); this.g.setAttribute('iCol', this.iCol); this.g.setAttribute('iInf', this.iInf);
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u,
      vertexShader: `attribute vec4 iPos; attribute vec4 iCol; attribute vec2 iInf; varying vec2 vP; varying vec4 vC; varying float vK; uniform float uFog; void main(){ vP = position.xy; vC = iCol; vK = iInf.x; vec4 c = viewMatrix * vec4(iPos.xyz, 1.0); float d = length(c.xyz), a = iInf.y; vec2 q = position.xy; if (vK > 0.5 && vK < 1.5) q.y *= 0.25 + 0.75 * abs(cos(a * 2.3)); q = mat2(cos(a), sin(a), -sin(a), cos(a)) * q; if (vK > 4.5) { q = position.xy * vec2(0.5, 0.5); } c.xy += q * iPos.w; vC.a *= exp(-uFog * uFog * d * d) * smoothstep(0.3, 1.4, d); gl_Position = projectionMatrix * c; }`,
      fragmentShader: `varying vec2 vP; varying vec4 vC; varying float vK; uniform vec3 uLight; void main(){ float r = length(vP), a; if (vK > 0.5 && vK < 1.5) { float leaf = abs(vP.y) - 0.42 * (1.0 - vP.x * vP.x); if (leaf > 0.0) discard; a = vC.a; gl_FragColor = vec4(vC.rgb * uLight * (0.75 + 0.35 * step(0.0, vP.y)) * a, a); return; }
        if (r > 1.0) discard; if (vK > 4.5) { gl_FragColor = vec4(vC.rgb * exp(-r * r * 5.0) * vC.a, 0.0); return; } a = pow(1.0 - r, 1.7) * vC.a; gl_FragColor = vec4(vC.rgb * uLight * a, a); }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.name = 'specks';
  }
  spawn(s: Spawn) { const i = this.head; this.head = (i + 1) % this.n; this.p.set([s.x, s.y, s.z], i * 3); this.v.set([s.vx, s.vy, s.vz], i * 3); this.q.set([0, s.life, s.size, s.grow, s.kind, Math.random() * 6.28], i * 6); this.c.set([s.r, s.g, s.b, s.a], i * 4); }
  shift(dx: number, dy: number, dz: number) { for (let i = 0; i < this.n; i++) { this.p[i * 3] += dx; this.p[i * 3 + 1] += dy; this.p[i * 3 + 2] += dz; } }
  update(ctx: Ctx, floorY: number) {
    const { dt, env } = ctx, e = env, L = this.u.uLight.value; this.u.uFog.value = e.fogDensity; const sun = e.sunIntensity * Math.max(0.12, e.sunDir.y) * 0.22, k = 0.5 * (1 - e.night) + 0.018 + e.moonIntensity * 0.25; L.setRGB(e.sunColor.r * sun + k * (0.6 + e.horizon.r), e.sunColor.g * sun + k * (0.6 + e.horizon.g), e.sunColor.b * sun + k * (0.6 + e.horizon.b)); let m = 0; const w = e.wind;
    for (let i = 0; i < this.n; i++) { const a = i * 6; if (this.q[a] >= this.q[a + 1]) continue; this.q[a] += dt; const t = this.q[a] / this.q[a + 1]; if (t >= 1) continue; const b = i * 3, kind = this.q[a + 4], dr = Math.exp(-dt * (kind === 4 || kind === 5 ? 0.4 : 1.5)), fall = kind === 1 ? 1.1 : kind === 4 ? 9.8 : kind === 5 ? 7 : 0.05; this.v[b] = (this.v[b] - w.x * 0.25) * dr + w.x * 0.25; this.v[b + 2] = (this.v[b + 2] - w.y * 0.25) * dr + w.y * 0.25; this.v[b + 1] = this.v[b + 1] * dr - fall * dt; for (let j = 0; j < 3; j++) this.p[b + j] += this.v[b + j] * dt; if (kind === 1) this.p[b + 1] = Math.max(this.p[b + 1], floorY);
      const c = i * 4, fade = kind === 5 ? 1 - t : Math.min(1, t * 6) * (1 - t) * (1 - t * 0.3); this.iPos.setXYZW(m, this.p[b], this.p[b + 1], this.p[b + 2], this.q[a + 2] + this.q[a + 3] * this.q[a]); this.iCol.setXYZW(m, this.c[c], this.c[c + 1], this.c[c + 2], this.c[c + 3] * fade); this.iInf.setXY(m, kind, this.q[a + 5] + this.q[a] * (kind === 1 ? 7 : 0.5)); m++; }
    this.g.instanceCount = m; this.mesh.visible = m > 0; this.iPos.needsUpdate = this.iCol.needsUpdate = this.iInf.needsUpdate = true;
  }
  dispose() { this.g.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
