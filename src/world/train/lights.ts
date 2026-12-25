import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';

const FOG = 'uniform float uFog; float haze(float d){ return exp(-uFog*uFog*d*d); }';
const dyn = (n: number, k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * k), k); a.setUsage(THREE.DynamicDrawUsage); return a; };

/** Round lamp glows that always face the camera and swell when the lamp points at it. */
export class Glows {
  readonly mesh: THREE.Mesh; private pos: THREE.InstancedBufferAttribute; private col: THREE.InstancedBufferAttribute; private dir: THREE.InstancedBufferAttribute; private n = 0; private g = new THREE.InstancedBufferGeometry(); readonly fog = { value: 0.0002 };
  constructor(private cap = 64) {
    const q = new THREE.PlaneGeometry(2, 2); this.g.index = q.index; this.g.setAttribute('position', q.attributes.position); this.pos = dyn(cap, 4); this.col = dyn(cap, 3); this.dir = dyn(cap, 4); this.g.setAttribute('iPos', this.pos); this.g.setAttribute('iCol', this.col); this.g.setAttribute('iDir', this.dir);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uFog: this.fog },
      vertexShader: `attribute vec4 iPos; attribute vec3 iCol; attribute vec4 iDir; varying vec2 vP; varying vec3 vC; varying float vCore; ${FOG}
        void main(){ vP = position.xy; vec4 c = viewMatrix * vec4(iPos.xyz, 1.0); float d = length(c.xyz); vec3 toCam = normalize(cameraPosition - iPos.xyz); float f = iDir.w <= 0.0 ? 1.0 : pow(max(dot(toCam, iDir.xyz), 0.0), iDir.w);
          float r = iPos.w * (0.6 + 0.4 * f) + d * 0.006 * (0.35 + f); c.xyz += normalize(-c.xyz) * 0.25; c.xy += position.xy * r; vC = iCol * (0.12 + 0.88 * f) * haze(d); vCore = iPos.w / r; gl_Position = projectionMatrix * c; }`,
      fragmentShader: `varying vec2 vP; varying vec3 vC; varying float vCore; void main(){ float r = length(vP); if (r > 1.0) discard; float g = pow(1.0 - r, 3.0) * 0.22 + exp(-r * r * 60.0) * 1.6; gl_FragColor = vec4(vC * g, 1.0); }` });
    this.mesh = new THREE.Mesh(this.g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.name = 'glows';
  }
  begin() { this.n = 0; }
  /** power: how tightly the lamp is aimed (0 = same from everywhere). */
  add(x: number, y: number, z: number, size: number, c: THREE.Color, k: number, dx = 0, dy = 0, dz = 0, power = 0) { if (this.n >= this.cap || k <= 0.002) return; const i = this.n++; this.pos.setXYZW(i, x, y, z, size); this.col.setXYZ(i, c.r * k, c.g * k, c.b * k); this.dir.setXYZW(i, dx, dy, dz, power); }
  end() { this.g.instanceCount = this.n; this.mesh.visible = this.n > 0; this.pos.needsUpdate = this.col.needsUpdate = this.dir.needsUpdate = true; }
  dispose() { this.g.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}

/** The visible shaft of a headlamp in dusty air. Closed-form glow around the beam axis, one draw call, no ray march. */
export class Beam {
  readonly mesh: THREE.Mesh; readonly u = { uTip: { value: new THREE.Vector3() }, uAxis: { value: new THREE.Vector3(1, 0, 0) }, uCol: { value: new THREE.Color('#ffe9c4') }, uK: { value: 0 }, uTime: { value: 0 }, uFog: { value: 0.0002 } };
  constructor(private len = 110, private spread = 0.085) {
    const g = new THREE.CylinderGeometry(len * spread * 1.6, 0.35, len, 28, 10, true).rotateZ(-Math.PI / 2).translate(len / 2, 0, 0);
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, uniforms: this.u, vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `varying vec3 vW; uniform vec3 uTip, uAxis, uCol; uniform float uK, uTime; ${FOG}
        float n3(vec3 p){ return 0.5 + 0.5 * sin(p.x * 0.9 + sin(p.y * 1.7 + p.z)) * sin(p.z * 1.1 + sin(p.x * 0.7)); }
        void main(){ vec3 ro = cameraPosition, rd = normalize(vW - ro), w0 = ro - uTip; float b = dot(rd, uAxis), d = dot(rd, w0), e = dot(uAxis, w0), den = max(1.0 - b * b, 0.02);
          float t = (e - b * d) / den, s = clamp((b * e - d) / den, 0.0, 9999.0); vec3 pc = ro + rd * s, pa = uTip + uAxis * max(t, 0.0); float rad = 0.3 + max(t, 0.0) * ${spread.toFixed(3)}, q = length(pc - pa) / rad;
          float along = exp(-max(t, 0.0) * 0.028) * (1.0 - smoothstep(${(len * 0.35).toFixed(1)}, ${len.toFixed(1)}, t)) * step(0.0, t + 0.4); float path = min(rad / sqrt(den), 14.0);
          float g = exp(-q * q * 2.2) * along * path / (0.6 + rad * rad * 1.4); g *= 0.75 + 0.5 * n3(pc * 0.55 + vec3(uTime * 0.35, 0.0, uTime * 0.2)); gl_FragColor = vec4(uCol * g * uK * haze(length(vW - ro)), 1.0); }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.name = 'beam';
  }
  place(tip: THREE.Vector3, axis: THREE.Vector3, k: number) { this.u.uTip.value.copy(tip); this.u.uAxis.value.copy(axis); this.u.uK.value = k; this.mesh.visible = k > 0.003; this.mesh.position.copy(tip); this.mesh.quaternion.setFromUnitVectors(X, axis); }
  dispose() { this.mesh.geometry.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
const X = new THREE.Vector3(1, 0, 0);

/** Light patches from the coach windows on the ballast, and the soft dark under every vehicle. */
export class GroundFx {
  readonly group = new THREE.Group(); private n = 0; private m: THREE.InstancedMesh; private ao: THREE.InstancedMesh; private col: THREE.InstancedBufferAttribute; private info: THREE.InstancedBufferAttribute; readonly fog = { value: 0.0002 };
  constructor(private cap: number, profile: (side: number, d: number) => number) {
    // Cross-section follows the ballast: flat top, shoulder, cess on the left; the six-foot between the lines on the right.
    const P: number[] = [], U: number[] = [], I: number[] = [], nx = 26, rows = [1.35, 1.75, 2.1, 2.6, 3.1, 3.8, 4.8, 6.2]; for (const s of [-1, 1]) { const o = P.length / 3; for (const d of rows) for (let i = 0; i <= nx; i++) { const x = -12.6 + (25.2 * i) / nx; P.push(x, profile(s, d) + 0.03 + 0.035 * Math.max(0, d - 1.9), s * d); U.push(x, d * s); } for (let r = 0; r < rows.length - 1; r++) for (let i = 0; i < nx; i++) { const a = o + r * (nx + 1) + i, b = a + 1, c = a + nx + 1, e = c + 1; if (s > 0) I.push(a, c, b, b, c, e); else I.push(a, b, c, b, e, c); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); this.col = dyn(cap, 3); this.info = dyn(cap, 2); g.setAttribute('iCol', this.col); g.setAttribute('iInfo', this.info);
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40, uniforms: { uFog: this.fog },
      vertexShader: `attribute vec3 iCol; attribute vec2 iInfo; varying vec2 vUv2; varying vec3 vC; varying vec2 vI; varying float vD; void main(){ vUv2 = uv; vC = iCol; vI = iInfo; vec4 p = viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.0); vD = length(p.xyz); gl_Position = projectionMatrix * p; }`,
      fragmentShader: `varying vec2 vUv2; varying vec3 vC; varying vec2 vI; varying float vD; ${FOG}
        float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
        void main(){ float d = abs(vUv2.y) - 1.62, x = vUv2.x; if (vC.r + vC.g + vC.b < 0.004) discard; float blur = 0.10 + max(d, 0.0) * 0.17, hw = 0.56 + max(d, 0.0) * 0.12; float acc = 0.0;
          float bay = (x + 8.1) / 1.8, c = floor(bay + 0.5); for (float k = -1.0; k <= 1.0; k += 1.0) { float i = c + k; if (i < -0.5 || i > 9.5) continue; if (vI.y > 0.5 && h(vec2(i, vI.y)) < 0.22) continue; float q = abs(x + 8.1 - i * 1.8); acc += 1.0 - smoothstep(hw - blur, hw + blur, q); }
          float near = smoothstep(-0.15, 1.15, d), fall = near * exp(-max(d - 0.9, 0.0) * 0.62) * (1.0 - smoothstep(3.0, 4.6, d)); vec2 g = vec2(vI.x + x, vUv2.y); float stone = 0.35 + 0.9 * vn(g * 19.0) * (0.55 + 0.7 * vn(g * 43.0));
          gl_FragColor = vec4(vC * acc * fall * stone * 0.1 * haze(vD), 1.0); }` });
    this.m = new THREE.InstancedMesh(g, mat, cap); this.m.frustumCulled = false; this.m.renderOrder = 2; this.m.name = 'window-spill';
    const a = new THREE.PlaneGeometry(1, 1, 1, 1).rotateX(-Math.PI / 2); this.ao = new THREE.InstancedMesh(a, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4, uniforms: { uFog: this.fog }, vertexShader: `varying vec2 vP; varying float vD; void main(){ vP = uv * 2.0 - 1.0; vec4 p = viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.0); vD = length(p.xyz); gl_Position = projectionMatrix * p; }`, fragmentShader: `varying vec2 vP; varying float vD; ${FOG} void main(){ float a = (1.0 - smoothstep(0.45, 1.0, abs(vP.y))) * (1.0 - smoothstep(0.93, 1.0, abs(vP.x))); gl_FragColor = vec4(0.012, 0.011, 0.010, a * 0.62 * haze(vD)); }` }), cap);
    this.ao.frustumCulled = false; this.ao.renderOrder = 1; this.ao.name = 'under-train-shade'; for (const q of [this.m, this.ao]) q.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(this.ao, this.m);
  }
  begin() { this.n = 0; }
  /** track: vehicle frame on the rails, without suspension motion. */
  add(track: THREE.Matrix4, len: number, light: THREE.Color, k: number, s: number, seed: number) { if (this.n >= this.cap) return; const i = this.n++; this.m.setMatrixAt(i, track); this.col.setXYZ(i, light.r * k, light.g * k, light.b * k); this.info.setXY(i, ((s % 512) + 512) % 512, seed); MM.copy(track).multiply(MS.makeScale(len + 0.6, 1, 4.6).setPosition(0, -0.135, 0)); this.ao.setMatrixAt(i, MM); }
  end(lit: boolean) { this.m.count = this.ao.count = this.n; this.m.visible = lit && this.n > 0; this.m.instanceMatrix.needsUpdate = this.ao.instanceMatrix.needsUpdate = true; this.col.needsUpdate = this.info.needsUpdate = true; }
  dispose() { for (const q of [this.m, this.ao]) { q.geometry.dispose(); (q.material as THREE.Material).dispose(); q.dispose(); } }
}
const MM = new THREE.Matrix4(), MS = new THREE.Matrix4();

/** Real spotlight on the track ahead. Its cookie gives a hot centre and a wide faint skirt. Added once so shaders never recompile. */
export class HeadSpot {
  readonly light: THREE.SpotLight | null = null;
  constructor(ctx: Ctx) { if (ctx.quality.tier === 'low') return; const l = new THREE.SpotLight('#ffedd0', 0, 420, 0.2, 1, 1); l.castShadow = false; l.name = 'headlight'; this.light = l; }
  place(tip: THREE.Vector3, axis: THREE.Vector3, k: number) { const l = this.light; if (!l) return; l.position.copy(tip); l.target.position.copy(tip).addScaledVector(axis, 90); l.target.position.y -= 3.2; l.target.updateMatrixWorld(); l.updateMatrixWorld(); l.intensity = k * 190; }
}
