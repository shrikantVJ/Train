/**
 * Light inside a coach, without shadow maps. Daylight, moonlight and passing lamps are traced per pixel through the real window
 * openings, bars, shutters and berths, so sun patches stay razor sharp up close and cost the same on every phone.
 * Baked lamp light is scaled per bay, so one bay can sleep while the next is still lit.
 */
import * as THREE from 'three';
import type { Uniforms } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';
import type { Layout } from './layout';

export const MAX_BAYS = 16, SWEEPS = 3;
export type CoachUniforms = ReturnType<typeof createCoachUniforms>;
export function createCoachUniforms(l: Layout) {
  return {
    uCoachInv: { value: new THREE.Matrix4() }, uV2C: { value: new THREE.Matrix3() }, uWinA: { value: new THREE.Vector4() }, uWinB: { value: new THREE.Vector4() }, uBerth: { value: new THREE.Vector4() }, uMidUp: { value: 0 }, /** seat backs: first x, pitch, top y, on; and the aisle they leave free */ uRows: { value: new THREE.Vector4() }, uAisle: { value: new THREE.Vector2() }, /** doorways on the window grid: first index, half width, top y, on */ uOpenDoor: { value: new THREE.Vector4() },
    /** per bay: x = right glass, y = left glass, z = right metal, w = left metal; 0 open, 1 closed */ uShut: { value: Array.from({ length: MAX_BAYS }, () => new THREE.Vector4()) },
    uBay: { value: new Float32Array(MAX_BAYS).fill(1) }, /** openness: front right, front left, rear right, rear left */ uDoorOpen: { value: new THREE.Vector4() },
    uNightLamp: { value: 0 }, uNightPos: { value: new THREE.Vector3(0, l.ceil - 0.06, 0.62) }, uSunIn: { value: 1 }, uDapple: { value: new THREE.Vector4() /* chainage, amount, mast x, mast strength */ },
    uBounce: { value: new THREE.Color(0, 0, 0) }, uSweepPos: { value: Array.from({ length: SWEEPS }, () => new THREE.Vector3(0, 4, 5)) }, uSweepCol: { value: Array.from({ length: SWEEPS }, () => new THREE.Color(0, 0, 0)) },
    uCube: { value: null as THREE.CubeTexture | null }, uCubeMix: { value: 0 }, uCubePos: { value: new THREE.Vector3() }, uCubeMin: { value: new THREE.Vector3() }, uCubeMax: { value: new THREE.Vector3() },
  };
}
export function setLayout(u: CoachUniforms, l: Layout) { u.uWinA.value.set(l.firstX, l.pitch, l.winW / 2, l.winH / 2); u.uWinB.value.set(l.winY, l.wallZ + 0.01, l.bars, l.bays); u.uBerth.value.set(l.floor, l.mainZ, l.sideZ, l.doorX); const r = l.rows, d = l.openDoors; u.uRows.value.set(r?.x0 ?? 0, r?.pitch ?? 1, l.floor + (r?.top ?? 0), r ? 1 : 0); u.uAisle.value.set(r?.aisle[0] ?? 0, r?.aisle[1] ?? 0); u.uOpenDoor.value.set(d?.first ?? 0, d?.half ?? 0, l.floor + (d?.top ?? 0), d ? 1 : 0); }

/** GLSL: coachOpen(p, l) = share of light from direction l that reaches point p inside the coach. */
export const COACH_GLSL = /* glsl */ `
uniform vec4 uWinA, uWinB, uBerth, uRows, uOpenDoor; uniform vec2 uAisle; uniform float uMidUp; uniform vec4 uShut[${MAX_BAYS}]; uniform vec4 uDoorOpen; uniform vec4 uDapple;
float cHash(vec2 p){ p = fract(p * vec2(0.1031, 0.1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float cNoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(cHash(i), cHash(i+vec2(1,0)), f.x), mix(cHash(i+vec2(0,1)), cHash(i+vec2(1,1)), f.x), f.y); }
float cSlab(vec3 p, vec3 l, float y, float z0, float z1, float x0, float x1, float tw){ // horizontal berth, x range is distance from the bay centre
  float t = (y - p.y) / l.y; if (t < 0.012 || t > tw) return 1.0; vec3 h = p + l * t; float w = 0.003 + 0.012 * t; float dx = abs(h.x - uWinA.x - uWinA.y * floor((h.x - uWinA.x) / uWinA.y + 0.5));
  return 1.0 - smoothstep(-w, w, h.z - z0) * smoothstep(-w, w, z1 - h.z) * smoothstep(-w, w, dx - x0) * smoothstep(-w, w, x1 - dx); }
float coachOpen(vec3 p, vec3 l, float soft){
  float side = l.z > 0.0 ? 1.0 : -1.0, zw = uWinB.y; if (p.z * side > zw) return 1.0; if (abs(l.z) < 0.015) return 0.0;
  float t = (zw * side - p.z) / l.z; vec3 h = p + l * t; float w = 0.0025 + soft * t, m = 0.0;
  float bay = clamp(floor((h.x - uWinA.x) / uWinA.y + 0.5), 0.0, uWinB.w - 1.0), dx = h.x - uWinA.x - bay * uWinA.y, dy = h.y - uWinB.x;
  float inX = smoothstep(-w, w, uWinA.z - abs(dx)), inY = smoothstep(-w, w, uWinA.w - abs(dy)); m = inX * inY;
  bool way = uOpenDoor.w > 0.5 && mod(bay - uOpenDoor.x, 4.0) < 0.5;
  if (way) m = smoothstep(-w, w, uOpenDoor.y - abs(dx)) * smoothstep(-w, w, h.y - uBerth.x) * smoothstep(-w, w, uOpenDoor.z - h.y);
  else if (m > 0.0) {
    vec4 sh = uShut[int(bay)]; vec2 s2 = side > 0.0 ? sh.xz : sh.yw; float top = uWinA.w - dy, H = 2.0 * uWinA.w;
    m *= 1.0 - smoothstep(-w, w, s2.y * (H + 0.02) - top); m *= 1.0 - 0.16 * smoothstep(-w, w, s2.x * (H + 0.02) - top);
    if (uWinB.z > 0.5) { float sp = H / (uWinB.z + 1.0), q = abs(fract((dy + uWinA.w) / sp - 0.5) - 0.5) * sp, r = 0.0075; m *= 1.0 - (1.0 - smoothstep(max(r - w, 0.0), r + w, q)) * clamp(r / max(w * 0.6, r), 0.0, 1.0); }
  }
  vec2 d2 = h.x > 0.0 ? uDoorOpen.xy : uDoorOpen.zw; float dOpen = side > 0.0 ? d2.x : d2.y; if (dOpen > 0.0) m = max(m, dOpen * smoothstep(-w, w, 0.34 - abs(abs(h.x) - uBerth.w)) * smoothstep(-w, w, h.y - uBerth.x) * smoothstep(-w, w, uBerth.x + 1.92 - h.y));
  if (m <= 0.001) return 0.0;
  // partitions between bays on the main side
  float px = (p.x - uWinA.x) / uWinA.y - 0.5, hx = (h.x - uWinA.x) / uWinA.y - 0.5, k = l.x > 0.0 ? ceil(px + 0.004) : floor(px - 0.004);
  if ((l.x > 0.0 ? hx > k : hx < k) && abs(l.x) > 0.001) { float tp = (k - px) * uWinA.y / l.x, z = p.z + l.z * tp, y = p.y + l.y * tp - uBerth.x; m *= 1.0 - smoothstep(-0.01, 0.01, uBerth.y - z) * step(0.12, y) * smoothstep(2.08, 2.02, y); }
  // the nearest seat back in the way
  if (uRows.w > 0.5) { float a = (p.x - uRows.x) / uRows.y, b = (h.x - uRows.x) / uRows.y, q = l.x > 0.0 ? ceil(a + 0.06) : floor(a - 0.06); if ((l.x > 0.0 ? b > q : b < q) && abs(l.x) > 0.001) { float tp = (q - a) * uRows.y / l.x, y = p.y + l.y * tp, z = p.z + l.z * tp; m *= 1.0 - smoothstep(0.02, -0.02, y - uRows.z) * smoothstep(-0.02, 0.02, max(uAisle.x - z, z - uAisle.y)); } }
  if (abs(l.y) > 0.01 && uBerth.z < 9.0) { float f = uBerth.x, z1 = -uWinB.y;
    m *= cSlab(p, l, f + 0.42, z1, uBerth.y, 0.26, 0.9, t) * cSlab(p, l, f + 1.65, z1, uBerth.y, 0.28, 0.9, t) * cSlab(p, l, f + 0.42, uBerth.z, uWinB.y, -1.0, 0.86, t) * cSlab(p, l, f + 1.42, uBerth.z, uWinB.y, -1.0, 0.88, t);
    if (uMidUp > 0.5) m *= cSlab(p, l, f + 1.02, z1, uBerth.y, 0.28, 0.9, t); }
  return m; }
/** Things outside that break up the sun: trees and overhead-line masts sliding past. Only for sun and moon. */
float coachDapple(vec3 p, vec3 l){ float t = (6.0 - p.z * sign(l.z)) / max(abs(l.z), 0.05); vec3 h = p + l * t; float n = cNoise(vec2((h.x + uDapple.x) * 0.16, h.y * 0.22)), f = cNoise(vec2((h.x + uDapple.x) * 1.7, h.y * 1.9));
  float shade = smoothstep(0.5, 0.75, n + (f - 0.5) * 0.5); float mast = 1.0 - smoothstep(0.1, 0.24, abs(h.x - uDapple.z)); return (1.0 - uDapple.y * shade) * (1.0 - uDapple.w * mast); }
`;
const DECL = /* glsl */ `
varying vec3 vCoach; uniform mat3 uV2C; uniform float uBay[${MAX_BAYS}]; uniform float uNightLamp, uSunIn, uCubeMix, uHi; uniform vec3 uNightPos, uBounce, uCubePos, uCubeMin, uCubeMax; uniform vec3 uSweepPos[${SWEEPS}]; uniform vec3 uSweepCol[${SWEEPS}]; uniform samplerCube uCube;
${COACH_GLSL}
float bayLamp(float x){ float b = (x - uWinA.x) / uWinA.y, c = clamp(floor(b + 0.5), 0.0, uWinB.w - 1.0), f = b - c; float a = uBay[int(c)], n = uBay[int(clamp(c + sign(f), 0.0, uWinB.w - 1.0))]; return mix(a, n, 0.16 + 0.34 * smoothstep(0.38, 0.5, abs(f))); }
vec3 boxDir(vec3 p, vec3 r){ vec3 q = max((uCubeMax - p) / r, (uCubeMin - p) / r); return p + r * max(min(min(q.x, q.y), q.z), 0.0) - uCubePos; }
`;
/** Use shows where people touch: polish and creases on rexine, hand grease and drip marks on laminate and enamel, brushing on steel. One or two noise reads, no textures. */
const WEAR: Record<string, string> = {
  rexine: `{ float a = cNoise(vCoach.xz * vec2(7.0, 5.0) + vCoach.y * 3.0), b = cNoise(vec2(vCoach.x * 38.0 + a * 5.0, vCoach.z * 15.0 + vCoach.y * 9.0)); float crease = smoothstep(0.62, 0.5, abs(b - 0.5) * 2.0 + 0.45) * a; roughnessFactor = clamp(roughnessFactor * mix(1.25, 0.72, a), 0.22, 1.0); diffuseColor.rgb *= mix(vec3(0.86, 0.87, 0.9), vec3(1.1, 1.09, 1.06), a) * (1.0 - 0.3 * crease); }`,
  laminate: `{ vec2 q = vec2(vCoach.x * 1.3 + vCoach.z * 1.7, vCoach.y); float h = vCoach.y - uBerth.x, a = cNoise(q * vec2(3.1, 2.3)), run = cNoise(vec2(q.x * 34.0, q.y * 1.6)); float hand = smoothstep(0.45, 0.8, a) * smoothstep(0.5, 0.95, h) * smoothstep(1.75, 1.2, h), drip = smoothstep(0.66, 0.9, run) * smoothstep(1.3, 0.5, h); diffuseColor.rgb *= mix(vec3(1.0), vec3(0.8, 0.755, 0.68), clamp(0.55 * hand + 0.5 * drip, 0.0, 1.0)); roughnessFactor = clamp(roughnessFactor * mix(0.8, 1.2, a) - 0.12 * hand, 0.18, 1.0); }`,
  painted_metal: `{ float a = cNoise(vCoach.xz * 2.7 + vCoach.y * 1.9), b = cNoise(vCoach.xz * vec2(21.0, 17.0) + vCoach.y * 13.0); diffuseColor.rgb *= mix(vec3(0.88, 0.855, 0.8), vec3(1.03), smoothstep(0.1, 0.7, a)) * (1.0 - 0.09 * smoothstep(0.6, 0.9, b)); roughnessFactor = clamp(roughnessFactor * mix(0.85, 1.25, b), 0.2, 1.0); }`,
  steel_brushed: `{ float a = cNoise(vCoach.xz * 6.0 + vCoach.y * 5.0); roughnessFactor = clamp(roughnessFactor * mix(0.7, 1.6, a), 0.14, 0.9); diffuseColor.rgb *= mix(0.8, 1.04, a); }`,
  /** spun steel: fine rings round the pot, a few dull patches where hands hold it */
  tiffin: `{ float a = cNoise(vec2(vCoach.y * 1300.0, 3.0)), b = cNoise(vCoach.xz * 60.0 + vCoach.y * 40.0); roughnessFactor = 0.13 + 0.2 * a + 0.12 * b; diffuseColor.rgb *= 0.72 + 0.3 * a; }`,
  vinyl_floor: `{ float a = cNoise(vCoach.xz * 2.1), path = exp(-(vCoach.z - 0.69) * (vCoach.z - 0.69) / 0.068); diffuseColor.rgb *= mix(0.74, 1.05, a) * mix(0.86, 1.06, path); roughnessFactor = clamp(roughnessFactor * mix(1.2, 0.72, path * a), 0.2, 1.0); }`,
};
/** Smoothed normals can cancel to zero inside a thin simplified triangle. One such pixel is not a number, and bloom would spread it over the picture. */
const NORMAL_GUARD = '#include <normal_fragment_begin>\nif (!(dot(normal, normal) > 0.25)) { normal = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); nonPerturbedNormal = normal; }';
const wearOf = (name: string) => { const k = name === 'tiffin' ? name : /^T_([a-z_]+?)__/.exec(name)?.[1]; return (k && WEAR[k]) || ''; };
/** Green fields and red soil do tint a coach, but every bounce off ivory paint washes most of that out before it reaches the ceiling, and a camera's white balance takes half of the rest. */
const CALM = /* glsl */ `
#if defined( RE_IndirectDiffuse )
  irradiance = mix(vec3(dot(irradiance, vec3(0.2126, 0.7152, 0.0722))), irradiance, 0.3);
#if defined( RE_IndirectSpecular )
  radiance = mix(vec3(dot(radiance, vec3(0.2126, 0.7152, 0.0722))), radiance, 0.6);
#endif
#endif
`;
const LIGHTS = /* glsl */ `
  { vec3 cN = normalize(uV2C * normal); float skyA = 1.0;
#ifdef COACH_BAKED
    skyA = vBaked.a;
#endif
    reflectedLight.indirectDiffuse += uBounce * diffuseColor.rgb * (1.0 - metalnessFactor) * (0.25 + 0.75 * skyA);
    for (int i = 0; i < ${SWEEPS}; i++) { vec3 c = uSweepCol[i]; if (c.r + c.g + c.b < 0.0005) continue; vec3 L = uSweepPos[i] - vCoach; float d2 = dot(L, L); L *= inversesqrt(d2); float nl = dot(cN, L); if (nl <= 0.0) continue;
      IncidentLight sw; sw.color = c * coachOpen(vCoach, L, 0.05) * 16.0 / d2; sw.direction = normalize(L * uV2C); sw.visible = true; RE_Direct(sw, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight); }
    if (uNightLamp > 0.001) { float b = floor((vCoach.x - uWinA.x) / uWinA.y + 0.5); vec3 L = vec3(uWinA.x + b * uWinA.y + uNightPos.x, uNightPos.yz) - vCoach; float d2 = dot(L, L) + 0.02; L *= inversesqrt(d2);
      reflectedLight.indirectDiffuse += vec3(0.10, 0.175, 0.40) * uNightLamp * (max(dot(cN, L), 0.0) * 0.6 / (d2 + 0.12) + 0.17) * diffuseColor.rgb * (1.0 - 0.8 * metalnessFactor); }
    if (uCubeMix > 0.0) { vec3 r = uV2C * reflect(-geometryViewDir, normal); r = normalize(mix(r, cN, material.roughness * material.roughness * 0.6)); vec3 rad = textureLod(uCube, boxDir(vCoach, r + 1e-5), material.roughness * 6.5).rgb; rad = min(rad, vec3(6.0));
      reflectedLight.indirectSpecular += rad * uCubeMix * (material.specularColorBlended * material.dfg.x + material.dfg.y) * (1.0 - 0.45 * material.roughness); }
    if (uHi > 0.0) { float rim = 1.0 - abs(dot(normal, geometryViewDir)); totalEmissiveRadiance += vec3(1.0, 0.44, 0.1) * uHi * (0.05 + 0.55 * rim * rim); } }
`;
/** Vertex-coloured stand-in for every plain surface of the far bays. */
export const PLAIN = new THREE.MeshStandardMaterial({ name: 'COACH_plain', roughness: 0.55 });
export interface PatchOpts { u: Uniforms; c: CoachUniforms; lamp: { value: number }; night: { value: number }; sky: { value: number }; hi?: { value: number } }
/** Copy a shared library material and light it with the coach model. */
export function coachMaterial(src: THREE.Material, baked: boolean, o: PatchOpts): THREE.Material {
  const m = src.clone() as THREE.MeshStandardMaterial; m.userData = { ...src.userData, baked: false }; m.onBeforeCompile = () => {}; m.customProgramCacheKey = () => ''; if (!('roughness' in m)) return m;
  const isNight = /night|blue/i.test(m.name) && m.name.startsWith('EMIT'); patchBaked(m, o.u, { baked, lamp: isNight ? o.night : o.lamp, sky: o.sky });
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey(), hi = o.hi ?? { value: 0 }, wear = wearOf(m.name);
  m.onBeforeCompile = (s, r) => {
    prev.call(m, s, r); Object.assign(s.uniforms, o.c, { uHi: hi });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCoach; uniform mat4 uCoachInv;').replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 cp = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
        cp = instanceMatrix * cp;
      #endif
        vCoach = (uCoachInv * (modelMatrix * cp)).xyz; }`);
    const begin = THREE.ShaderChunk.lights_fragment_begin.replace(/RE_Direct\( directLight,/g, 'if (uSunIn > 0.0) { vec3 cL = uV2C * directLight.direction; directLight.color *= uSunIn * coachOpen(vCoach, cL, 0.006) * coachDapple(vCoach, cL); } else directLight.color = vec3(0.0);\n\t\tRE_Direct( directLight,');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n#define K_NO_ROWS\n${baked ? '#define COACH_BAKED\n' : ''}${DECL}`).replace('#include <normal_fragment_begin>', NORMAL_GUARD).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif (!(dot(normal, normal) > 0.25)) normal = nonPerturbedNormal;').replace('#include <opaque_fragment>', 'if (!(outgoingLight.r + outgoingLight.g + outgoingLight.b < 1e4)) { outgoingLight = totalDiffuse; if (!(outgoingLight.r + outgoingLight.g + outgoingLight.b < 1e4)) outgoingLight = diffuseColor.rgb * 0.12; }\n#include <opaque_fragment>').replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${wear}`).replace('#include <lights_fragment_begin>', begin).replace('4.0 * uBakeLamp', '4.0 * uBakeLamp * bayLamp(vCoach.x) * vec3(1.13, 1.05, 0.91)').replace('totalEmissiveRadiance *= uBakeLamp;', isNight ? 'totalEmissiveRadiance *= uBakeLamp;' : 'totalEmissiveRadiance *= uBakeLamp * uBay[int(clamp(floor((vCoach.x - uWinA.x) / uWinA.y + 0.5), 0.0, uWinB.w - 1.0))];').replace('#include <lights_fragment_end>', `${CALM}\n#include <lights_fragment_end>`).replace('#include <aomap_fragment>', `${LIGHTS}\n#include <aomap_fragment>`);
  };
  if (src.name === PLAIN.name) { const lit = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { lit.call(m, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aTint; varying vec3 vTint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint = aTint;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint;').replace('#include <map_fragment>', 'diffuseColor.rgb = vTint;'); }; }
  m.customProgramCacheKey = () => `${key}|coach|${baked}|${isNight}|${src.name === PLAIN.name}|${wear.length}`; return m;
}
/** Window panes get the coach glass shader; bottles and jars keep plain glass. */
export const isPane = (m: THREE.Material) => /^GLASS_(?!pet|jar|bottle|cup|lamp)/i.test(m.name) || m.name === 'GLASS';
/** Give every mesh under root its coach version; returns the materials so they can be disposed. */
export function dressCoach(root: THREE.Object3D, o: PatchOpts, glass: THREE.Material): Set<THREE.Material> {
  const cache = new Map<string, THREE.Material>(), made = new Set<THREE.Material>();
  root.traverse((x) => { const mesh = x as THREE.Mesh; if (!mesh.isMesh) return; mesh.castShadow = mesh.receiveShadow = false; const baked = !!mesh.geometry.getAttribute('color');
    const swap = (a: THREE.Material) => { if (isPane(a)) { mesh.renderOrder = 6; return glass; } const k = `${a.uuid}|${baked}`; let b = cache.get(k); if (!b) { b = coachMaterial(a, baked, o); cache.set(k, b); made.add(b); } return b; };
    mesh.material = Array.isArray(mesh.material) ? mesh.material.map(swap) : swap(mesh.material); if (mesh.renderOrder === 0) mesh.renderOrder = -10; });
  return made;
}
