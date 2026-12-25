import * as THREE from 'three';
import type { Uniforms } from '../../core/contracts';

/**
 * Foliage shading. One patch over MeshStandardMaterial that adds: compact instancing (8 floats per plant), dithered LOD cross-fade,
 * wind with travelling gusts, the train's slipstream, warm light from the coach windows, light through leaves and baked sky visibility.
 * iA = x, y, z (relative to the mesh), scale.  iB = yaw, hue -1..1, distance at which the plant is gone, packed ground slope.
 */
export interface SharedUniforms {
  uT: { value: number }; uEye: { value: THREE.Vector3 }; uWindV: { value: THREE.Vector2 };
  /** head position x,z and direction x,z in scene space */ uTrain: { value: THREE.Vector4 };
  /** length m, slipstream 0..1, window light, unused */ uTrainB: { value: THREE.Vector4 };
}
export const createShared = (): SharedUniforms => ({ uT: { value: 0 }, uEye: { value: new THREE.Vector3() }, uWindV: { value: new THREE.Vector2(2, 1) }, uTrain: { value: new THREE.Vector4(0, 0, 1, 0) }, uTrainB: { value: new THREE.Vector4(250, 0, 0, 0) } });

/** Per draw list: LOD fade distances (in start, in end, out start, out end) and plant shape numbers. */
export interface ListUniforms { uFade: { value: THREE.Vector4 }; uPlant: { value: THREE.Vector4 } /* height, flex, translucency, tree 1 / ground 0 */; /** shortens every plant's reach when the budget is tight */ uReach: { value: number }; /** centre of the leaf mass, metres */ uCrown: { value: number } }

const VERT_PARS = /* glsl */ `
attribute vec4 iA; attribute vec4 iB;
uniform float uT; uniform vec3 uEye; uniform vec2 uWindV; uniform vec4 uTrain; uniform vec4 uTrainB; uniform vec4 uFade; uniform vec4 uPlant; uniform float uReach; uniform float uCrown;
varying vec2 vLod; varying vec3 vTint; varying float vSpill;
float fNoise(vec2 p) { return sin(p.x * 1.7 + sin(p.y * 1.3)) * sin(p.y * 1.9 + sin(p.x * 0.7)); }
/** Shared by colour and shadow passes: fade, tint, train-relative position. Returns false when this LOD does not show the plant. */
bool fLod(vec3 root) {
  float dist = distance(root, uEye), end = iB.z * uReach; float grow = 1.0 - smoothstep(end * 0.8, end, dist);
  vLod = vec2(smoothstep(uFade.x, uFade.y, dist) * mix(1.0, grow, uPlant.w), smoothstep(uFade.z, uFade.w, dist));
  return vLod.x > 0.004 && vLod.y < 0.996 && grow > 0.0;
}
float fGrow(vec3 root) { float end = iB.z * uReach; return mix(1.0 - smoothstep(end * 0.72, end, distance(root, uEye)), 1.0, uPlant.w); }
vec2 fTrain(vec3 root) { vec2 r = root.xz - uTrain.xy; return vec2(dot(r, uTrain.zw), dot(r, vec2(-uTrain.w, uTrain.z))); }
#ifndef IMPOSTOR
attribute vec2 sway; attribute float skyVis; varying float vSky;
vec3 fPlace() {
  vec3 root = (modelMatrix * vec4(iA.xyz, 1.0)).xyz; if (!fLod(root)) { vSky = 1.0; vTint = vec3(1.0); vSpill = 0.0; return vec3(0.0, -1e4, 0.0); }
  float c = cos(iB.x), s = sin(iB.x), grow = fGrow(root); vec3 p = position * iA.w; p.xz = vec2(c * p.x + s * p.z, c * p.z - s * p.x); float wide = mix(mix(0.6, 1.0, grow) * mix(1.0, 1.55, smoothstep(24.0, 95.0, distance(root, uEye))), 1.0, uPlant.w); p *= vec3(wide, grow, wide);
  float h = clamp(position.y / uPlant.x, 0.0, 1.2), bend = sway.x, ph = sway.y * 6.2832 + iB.x * 3.0; vec2 wdir = normalize(uWindV + vec2(1e-4)); float wind = clamp(length(uWindV) * 0.16, 0.05, 1.6);
  // Gust fronts roll over the land; plants lean with them, then recover.
  float gust = 0.5 + 0.5 * sin(dot(root.xz, wdir) * 0.075 - uT * 1.35 + 2.0 * fNoise(root.xz * 0.021)); gust = gust * gust * (0.6 + 0.4 * sin(uT * 0.31 + root.x * 0.013));
  float stem = h * h * uPlant.x * iA.w * uPlant.y * mix(0.22, 0.03, uPlant.w); float leanAmt = wind * (0.25 + gust) * (1.0 + 0.25 * sin(uT * 1.9 + iB.x * 7.0));
  vec2 push = wdir * leanAmt * stem; vec3 flut = vec3(sin(uT * 3.1 + ph), sin(uT * 4.3 + ph * 1.7) * 0.7, cos(uT * 3.7 + ph * 1.3)) * bend * wind * (0.35 + gust) * mix(0.035, 0.09, uPlant.w) * uPlant.y;
  // Slipstream: a wall of air along the train, strongest at the head and tail.
  vec2 tr = fTrain(root); float along = smoothstep(-uTrainB.x - 25.0, -uTrainB.x + 5.0, tr.x) * (1.0 - smoothstep(2.0, 14.0, tr.x)); float ends = 1.0 + 1.2 * exp(-abs(tr.x) * 0.12) + 0.8 * exp(-abs(tr.x + uTrainB.x) * 0.08);
  float slip = uTrainB.y * along * ends * exp(-max(abs(tr.y) - 3.0, 0.0) * 0.17); vec2 away = vec2(-uTrain.w, uTrain.z) * sign(tr.y);
  float shiver = 0.6 + 0.4 * sin(uT * 19.0 + ph + tr.x * 0.8); push += (uTrain.zw * 0.8 + away * 0.6) * slip * stem * 2.6 * shiver / mix(1.0, 0.35, uPlant.w); flut += vec3(sin(uT * 27.0 + ph), 0.4 * sin(uT * 31.0 + ph * 2.0), cos(uT * 24.0 + ph)) * slip * bend * 0.05;
  float maxPush = max(p.y, 0.0) * 0.8; float pl = length(push); push *= pl > maxPush ? maxPush / max(pl, 1e-4) : 1.0; float down = p.y - sqrt(max(p.y * p.y - dot(push, push), 0.0));
  p.xz += push; p.y -= down * 0.8; p += flut;
  vec2 g = (vec2(floor(iB.w / 1024.0), mod(iB.w, 1024.0)) / 1023.0 * 2.0 - 1.0) * 1.5; p.y += dot(g, p.xz);
  vSky = skyVis * mix(0.55 + 0.45 * smoothstep(0.0, 0.5, h), 1.0, uPlant.w); float lit = 1.0 + (gust - 0.35) * 0.16 * h * (1.0 - uPlant.w);
  vTint = (vec3(1.0) + iB.y * vec3(0.17, 0.06, -0.10)) * (1.0 + 0.10 * sin(iB.x * 11.0)) * lit;
  vSpill = uTrainB.z * smoothstep(-uTrainB.x, -uTrainB.x + 3.0, tr.x) * (1.0 - smoothstep(-26.0, -22.0, tr.x)) * (0.45 + 0.55 * smoothstep(0.1, 0.5, abs(fract(tr.x / 1.9) - 0.5) * 2.0)) / (1.0 + 0.035 * tr.y * tr.y);
  return p + iA.xyz;
}
vec3 fNormal(vec3 n) {
  #ifdef LEAF
    vec3 ball = normalize(vec3(position.x, (position.y - uCrown) * 1.1 + 0.1, position.z) + vec3(0.0, 0.001, 0.0)); n = normalize(mix(n, mix(vec3(0.0, 1.0, 0.0), ball, uPlant.w), mix(0.72, 0.55, uPlant.w)));
  #endif
  float c = cos(iB.x), s = sin(iB.x); return vec3(c * n.x + s * n.z, n.y, c * n.z - s * n.x);
}
#endif
`;
const FRAG_PARS = /* glsl */ `
varying vec2 vLod; varying vec3 vTint; varying float vSpill; uniform vec4 uPlant;
#ifndef IMPOSTOR
varying float vSky;
#endif
/** Two LODs share one noise value, so together they always cover the plant exactly once. */
void fDither() { float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); if (n >= vLod.x || n < vLod.y) discard; }
/** Alpha maps thin out in small mips; add coverage back so distant crowns keep their volume. */
float fMip(vec2 uv, vec2 size) { vec2 dx = dFdx(uv * size), dy = dFdy(uv * size); return max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)))); }
`;
const LIGHT = /* glsl */ `
void RE_Direct_Leaf(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  float back = saturate(-dot(geometryNormal, directLight.direction) * 0.7 + 0.3), through = saturate(dot(geometryViewDir, -directLight.direction)); through *= through * through;
  reflectedLight.directDiffuse += directLight.color * material.diffuseColor * vec3(1.15, 1.2, 0.55) * RECIPROCAL_PI * uPlant.z * (0.45 * back + 1.5 * through);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`;
export interface FoliageOptions { leaf: boolean; impostor?: { albedo: THREE.Texture; normal: THREE.Texture; cols: number } }

/** Patches a material you own (clone library materials first). */
export function patchFoliage(m: THREE.MeshStandardMaterial | THREE.MeshDepthMaterial, shared: SharedUniforms, list: ListUniforms, o: FoliageOptions): void {
  const depth = (m as THREE.MeshDepthMaterial).isMeshDepthMaterial === true, defs = `${o.leaf ? '#define LEAF\n' : ''}${o.impostor ? '#define IMPOSTOR\n' : ''}`;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, list); if (o.impostor) Object.assign(s.uniforms, { uAtlas: { value: o.impostor.albedo }, uAtlasN: { value: o.impostor.normal }, uCols: { value: o.impostor.cols } });
    const v = s.vertexShader.replace('#include <common>', `#include <common>\n${defs}${VERT_PARS}${o.impostor ? IMP_VERT : ''}`);
    s.vertexShader = v.replace('#include <beginnormal_vertex>', o.impostor ? 'vec3 objectNormal = vec3(0.0, 1.0, 0.0);' : '#include <beginnormal_vertex>\nobjectNormal = fNormal(objectNormal);').replace('#include <begin_vertex>', `vec3 transformed = ${o.impostor ? 'fCard()' : 'fPlace()'};`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\n${defs}${FRAG_PARS}${o.impostor ? IMP_FRAG : ''}`).replace('#include <map_fragment>', o.impostor ? IMP_MAP : `fDither();\n#include <map_fragment>${depth ? '' : '\ndiffuseColor.rgb *= vTint;'}`);
    f = f.replace('#include <alphatest_fragment>', `#ifdef USE_ALPHATEST\n#if defined(USE_MAP) && !defined(IMPOSTOR)\ndiffuseColor.a *= 1.0 + 0.3 * fMip(vMapUv, vec2(textureSize(map, 0)));\n#endif\nif (diffuseColor.a < alphaTest) discard;\n#endif`);
    if (!depth) {
      f = f.replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>${o.leaf ? LIGHT : ''}`);
      if (o.leaf) f = f.replace('#include <normal_fragment_begin>', o.impostor ? 'float faceDirection = 1.0; vec3 normal = normalize(vCardR * cardN.x + vCardU * cardN.y + vCardF * cardN.z); vec3 nonPerturbedNormal = normal;' : THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', '').replace(/tbn\[([01])\] \*= faceDirection;/g, ''));
      f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{ float occ = ${o.impostor ? 'cardSky' : 'vSky'}; reflectedLight.indirectDiffuse *= occ; reflectedLight.indirectSpecular *= occ * 0.55; reflectedLight.directDiffuse *= mix(1.0, occ, 0.45); reflectedLight.directSpecular *= occ; reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1.0, 0.72, 0.42) * vSpill; }`);
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `foliage:${depth}:${o.leaf}:${!!o.impostor}`;
}

/** Far trees: one quad each, textured from the atlas baked in impostor.ts. iB = flip/seed, hue, gone distance, column. */
const IMP_VERT = /* glsl */ `
uniform float uCols; varying vec2 vCard; varying vec3 vCardR; varying vec3 vCardU; varying vec3 vCardF; attribute vec2 iC;
vec3 fCard() {
  vec3 root = (modelMatrix * vec4(iA.xyz, 1.0)).xyz; vSpill = 0.0; vTint = (vec3(1.0) + iB.y * vec3(0.17, 0.06, -0.10)) * (1.0 + 0.10 * sin(iB.x * 11.0)); if (!fLod(root)) return vec3(0.0, -1e4, 0.0);
  float R = iC.x * iA.w; vec3 mid = root + vec3(0.0, iC.y * iA.w, 0.0), to = normalize(uEye - mid); vec2 flat2 = normalize(to.xz + vec2(1e-5)); float high = step(0.32 + 0.08 * sin(iB.x * 9.0), to.y), el = mix(0.07, 0.61, high);
  vec3 r = vec3(flat2.y, 0.0, -flat2.x), f = vec3(flat2.x * cos(el), sin(el), flat2.y * cos(el)), u = cross(f, r); float side = step(0.5, fract(iB.x * 5.3)), flip = fract(iB.x * 3.1) < 0.5 ? -1.0 : 1.0;
  float swayTop = sin(uT * 0.9 + iB.x * 6.0) * 0.012 * length(uWindV) * (position.y + 1.0) * 0.5;
  vCard = vec2((iB.w + (position.x * flip * 0.97 + 1.0) * 0.5) / uCols, (high * 2.0 + side + (position.y * 0.97 + 1.0) * 0.5) * 0.25); vCardR = (viewMatrix * vec4(r * flip, 0.0)).xyz; vCardU = (viewMatrix * vec4(u, 0.0)).xyz; vCardF = (viewMatrix * vec4(f, 0.0)).xyz;
  return mid + (r * (position.x + swayTop) + u * position.y) * R + f * R * 0.15 - modelMatrix[3].xyz;
}
`;
const IMP_FRAG = /* glsl */ `uniform sampler2D uAtlas; uniform sampler2D uAtlasN; varying vec2 vCard; varying vec3 vCardR; varying vec3 vCardU; varying vec3 vCardF;`;
const IMP_MAP = /* glsl */ `fDither(); vec4 card = texture2D(uAtlas, vCard); card.a *= 1.0 + 0.35 * fMip(vCard, vec2(textureSize(uAtlas, 0))); if (card.a < 0.42) discard; vec4 cardT = texture2D(uAtlasN, vCard); vec3 cardN = cardT.xyz * 2.0 - 1.0; float cardSky = cardT.a; diffuseColor = vec4(card.rgb * card.rgb * vTint, 1.0);`;
export function createImpostorMaterial(shared: SharedUniforms, list: ListUniforms, atlas: { albedo: THREE.Texture; normal: THREE.Texture; cols: number }): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, side: THREE.DoubleSide }); m.name = 'LEAF_far'; patchFoliage(m, shared, list, { leaf: true, impostor: atlas }); return m;
}
export type { Uniforms };
