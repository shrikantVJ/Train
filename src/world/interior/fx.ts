/** Air inside the coach: sun and moon shafts through the bars, drifting dust, and the blur disc of a running fan. */
import * as THREE from 'three';
import { COACH_GLSL, type CoachUniforms } from './coachMaterial';
import { mulberry } from '../../core/rng';

export const createAirUniforms = () => ({ uSunDirL: { value: new THREE.Vector3(0, 1, 0) }, uSunColL: { value: new THREE.Color(0, 0, 0) }, uAirT: { value: 0 }, uAirBox: { value: new THREE.Vector4(0, 1.6, 1.3, 3.65) }, uDust: { value: 1 }, uLampCol: { value: new THREE.Color(0, 0, 0) }, uDraft: { value: 0 } });
export type AirUniforms = ReturnType<typeof createAirUniforms>;
/** Light shafts as a few camera-facing slices, so furniture hides them correctly with no depth texture. */
export function createShafts(c: CoachUniforms, a: AirUniforms, slices: number): THREE.Mesh {
  const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(2, 2); g.index = q.index; g.setAttribute('position', q.attributes.position); g.instanceCount = slices; const idx = new Float32Array(slices); for (let i = 0; i < slices; i++) idx[i] = (i + 0.5) / slices; g.setAttribute('aSlice', new THREE.InstancedBufferAttribute(idx, 1));
  const m = new THREE.ShaderMaterial({ uniforms: { ...c, ...a, uStep: { value: 1 / slices } } as never, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `attribute float aSlice; varying vec3 vL; varying vec3 vE; varying float vD; uniform mat4 uCoachInv; void main(){ float d = 0.28 + 2.9 * pow(aSlice, 1.35); vD = d; vec4 v = vec4(position.xy * d * vec2(1.0 / projectionMatrix[0][0], 1.0 / projectionMatrix[1][1]), -d, 1.0); vec4 w = inverse(viewMatrix) * v; vL = (uCoachInv * w).xyz; vE = (uCoachInv * vec4(cameraPosition, 1.0)).xyz; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `varying vec3 vL; varying vec3 vE; varying float vD; uniform vec3 uSunDirL, uSunColL; uniform float uAirT, uStep, uDust; uniform vec4 uAirBox; ${COACH_GLSL}
    void main(){ vec3 V = normalize(vL - vE); float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy + floor(vD * 61.0), vec2(0.06711056, 0.00583715))) ) - 0.5; vec3 p = vL + V * j * uStep * 1.2; /* a wide penumbra hides the slices; a stronger jitter showed as a screen of dots on dark walls */ if (abs(p.z) > 1.5 || p.y < uAirBox.z || p.y > uAirBox.w || abs(p.x - uAirBox.x) > uAirBox.y) discard; float o = coachOpen(p, uSunDirL, 0.05); if (o < 0.004) discard; o *= coachDapple(p, uSunDirL);
      float n = cNoise(p.xy * 5.0 + vec2(uAirT * 0.11, p.z * 4.0 - uAirT * 0.05)) * 0.6 + cNoise(p.zy * 13.0 - vec2(uAirT * 0.16, 0.0)) * 0.4; float ph = 0.35 + 1.5 * pow(max(dot(V, uSunDirL), 0.0), 5.0); gl_FragColor = vec4(uSunColL * o * (0.55 + 0.9 * n) * ph * uDust * uStep * 0.075, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.renderOrder = 5; return x;
}
export function createMotes(c: CoachUniforms, a: AirUniforms, count: number): THREE.Points {
  const r = mulberry(7), p = new Float32Array(count * 3), s = new Float32Array(count); for (let i = 0; i < count; i++) { p.set([r() * 2.4, r() * 2.1, r() * 3], i * 3); s[i] = r(); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ uniforms: { ...c, ...a, uPx: { value: 900 } } as never, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute float aS; varying vec3 vC; uniform vec3 uSunDirL, uSunColL, uLampCol; uniform float uAirT, uPx, uDraft; uniform vec4 uAirBox; uniform mat4 uCoachInv; ${COACH_GLSL}
    void main(){ vec3 q = position; float t = uAirT; q.x += -uDraft * t * (0.4 + aS) + 0.05 * sin(t * 0.31 + aS * 40.0); q.y += -0.012 * t * (0.5 + aS) + 0.05 * sin(t * 0.23 + aS * 90.0); q.z += 0.03 * t * (aS - 0.5) + 0.06 * sin(t * 0.27 + aS * 61.0); q = mod(q, vec3(2.4, 2.1, 3.0)) + vec3(uAirBox.x - 1.2, 1.42, -1.5); vec4 v = modelViewMatrix * vec4(q, 1.0); float o = coachOpen(q, uSunDirL, 0.01) * coachDapple(q, uSunDirL);
      vec3 V = normalize(-v.xyz); float tw = 0.6 + 0.4 * sin(t * (1.0 + 2.0 * aS) + aS * 80.0); vC = (uSunColL * o * 0.5 + uLampCol * 0.05) * tw; float sz = (0.0009 + 0.0016 * aS * aS) * uPx * projectionMatrix[1][1] / max(-v.z, 0.15); vC *= min(1.0, sz * sz * 0.7) * smoothstep(0.12, 0.4, -v.z); gl_PointSize = clamp(sz, 1.2, 9.0); gl_Position = projectionMatrix * v; }`,
    fragmentShader: `varying vec3 vC; void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(vC * pow(max(1.0 - r, 0.0), 1.4), 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const x = new THREE.Points(g, m); x.frustumCulled = false; x.renderOrder = 7; return x;
}
export function createFanDisc(r: number, lamp: { value: THREE.Color }): { mesh: THREE.Mesh; amount: { value: number }; angle: { value: number } } {
  const amount = { value: 0 }, angle = { value: 0 }; const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { k: amount, a: angle, L: lamp }, vertexShader: 'varying vec2 v; void main(){ v = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 v; uniform float k, a; uniform vec3 L; void main(){ float r = length(v); if (r > 1.0) discard; float t = atan(v.y, v.x) + a; float b = 0.5 + 0.5 * sin(t * 3.0); float ring = smoothstep(0.16, 0.24, r) * smoothstep(1.0, 0.93, r); float s = 0.72 + 0.28 * sin(r * 60.0) * sin(r * 23.0); gl_FragColor = vec4(L * (0.10 + 0.07 * b) * s, k * ring * (0.3 + 0.24 * b));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }); const mesh = new THREE.Mesh(new THREE.CircleGeometry(r, 64), m); mesh.renderOrder = 5; return { mesh, amount, angle };
}
