import * as THREE from 'three';
import type { Uniforms } from '../../core/contracts';

/**
 * Foliage shading. One patch over MeshStandardMaterial that adds: compact instancing (8 floats per plant), leaf-by-leaf LOD cross-fade,
 * wind with travelling gusts, the train's slipstream, warm light from the coach windows, light through leaves and baked sky visibility.
 * iA = x, y, z (relative to the mesh), scale.  iB = yaw, hue -1..1, distance at which the plant is gone, packed ground slope.
 */
export interface SharedUniforms {
  uT: { value: number }; uEye: { value: THREE.Vector3 }; uWindV: { value: THREE.Vector2 };
  /** head position x,z and direction x,z in scene space */ uTrain: { value: THREE.Vector4 };
  /** length m, slipstream 0..1, window light, unused */ uTrainB: { value: THREE.Vector4 };
  /** soft ground shade of far trees: strength, then where the shadow of a point 1 m up falls (x, z) */ uShade: { value: THREE.Vector3 };
}
export const createShared = (): SharedUniforms => ({ uT: { value: 0 }, uEye: { value: new THREE.Vector3() }, uWindV: { value: new THREE.Vector2(2, 1) }, uTrain: { value: new THREE.Vector4(0, 0, 1, 0) }, uTrainB: { value: new THREE.Vector4(250, 0, 0, 0) }, uShade: { value: new THREE.Vector3(0.4, 0.5, 0.5) } });

/** Per draw list: LOD fade distances (in start, in end, out start, out end) and plant shape numbers. */
export interface ListUniforms { uFade: { value: THREE.Vector4 }; uPlant: { value: THREE.Vector4 } /* height, flex, translucency, tree 1 / ground 0 */; /** shortens every plant's reach when the budget is tight */ uReach: { value: number }; /** x: centre of the leaf mass, metres. y: how far normals follow a plain ball (models with baked crown normals need little) */ uCrown: { value: THREE.Vector2 } }

const VERT_PARS = /* glsl */ `
attribute vec4 iA; attribute vec4 iB;
uniform float uT; uniform vec3 uEye; uniform vec2 uWindV; uniform vec4 uTrain; uniform vec4 uTrainB; uniform vec4 uFade; uniform vec4 uPlant; uniform float uReach; uniform vec2 uCrown;
varying vec2 vLod; varying vec3 vTint; varying float vSpill;
#if defined(SPRAY) || defined(BLADES)
varying vec3 vEye;
#endif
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
#ifdef BLADES
varying vec2 vBlade;
#ifdef TUFT
varying vec3 vTuft;
#endif
#endif
vec3 fPlace() {
  vec3 root = (modelMatrix * vec4(iA.xyz, 1.0)).xyz; float card = fract(sway.y * 41.37 + 0.173 + iB.x); /* levels change over leaf by leaf: each card has its own moment, the same in both levels, so nothing is ever half drawn */ if (!fLod(root) || card >= vLod.x || card < vLod.y) { vSky = 1.0; vTint = vec3(1.0); vSpill = 0.0;
  #if defined(SPRAY) || defined(BLADES)
    vEye = vec3(1.0);
  #endif
  return vec3(0.0, -1e4, 0.0); }
  float c = cos(iB.x), s = sin(iB.x), grow = fGrow(root); vec3 p = position * iA.w;
  #ifdef TUFT /* a wild tuft is round and ragged; only sown patches are square. Cards are a metre or two wide, so far ones are cut per pixel and only near ones bend their corners down. */
    #ifdef BLADES
      vTuft = vec3(position.xz, iB.x);
    #else
      { float a = atan(position.z, position.x) + iB.x, rr = length(position.xz) * (1.0 + 0.34 * sin(a * 2.0 + iB.x * 5.0) + 0.24 * sin(a * 5.0 - iB.x * 9.0)); p.y *= 0.42 + 0.68 * (1.0 - smoothstep(0.45, 1.35, rr)); }
    #endif
  #endif
  p.xz = vec2(c * p.x + s * p.z, c * p.z - s * p.x); float wide = mix(mix(0.6, 1.0, grow) * mix(1.0, 1.35, smoothstep(24.0, 95.0, distance(root, uEye))), 1.0, uPlant.w); p *= vec3(wide, grow, wide);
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
  vec2 g = (vec2(floor(iB.w / 1024.0), mod(iB.w, 1024.0)) / 1023.0 * 2.0 - 1.0) * 1.5 * (1.0 - uPlant.w); p.y += dot(g, p.xz); /* ground cover lies on the slope, trees stand upright */
  vSky = skyVis * mix(0.55 + 0.45 * smoothstep(0.0, 0.5, h), 1.0, uPlant.w); float lit = 1.0 + (gust - 0.35) * 0.16 * h * (1.0 - uPlant.w);
  vTint = (vec3(1.0) + iB.y * vec3(0.17, 0.06, -0.10)) * (1.0 + 0.10 * sin(iB.x * 11.0)) * lit;
  vSpill = uTrainB.z * smoothstep(-uTrainB.x, -uTrainB.x + 3.0, tr.x) * (1.0 - smoothstep(-26.0, -22.0, tr.x)) * (0.45 + 0.55 * smoothstep(0.1, 0.5, abs(fract(tr.x / 1.9) - 0.5) * 2.0)) / (1.0 + 0.035 * tr.y * tr.y);
  #ifdef BLADES
    vBlade = vec2(h, iB.x * 57.0);
  #endif
  #if defined(SPRAY) || defined(BLADES)
    vEye = (modelMatrix * vec4(p + iA.xyz, 1.0)).xyz - uEye;
  #endif
  return p + iA.xyz;
}
vec3 fNormal(vec3 n) {
  #ifdef LEAF
    vec3 ball = normalize(vec3(position.x, (position.y - uCrown.x) * 1.1 + 0.1, position.z) + vec3(0.0, 0.001, 0.0)); n = normalize(mix(n, mix(vec3(0.0, 1.0, 0.0), ball, uPlant.w), uCrown.y));
  #endif
  float c = cos(iB.x), s = sin(iB.x); return vec3(c * n.x + s * n.z, n.y, c * n.z - s * n.x);
}
#endif
`;
/** Measured on the spray atlas by blender/assets/veg_spray.py --cover: alpha gain per mip level that keeps coverage constant. */
const COVER = '1.0 + 0.02 * mip';
const FRAG_PARS = /* glsl */ `
varying vec2 vLod; varying vec3 vTint; varying float vSpill; uniform vec4 uPlant;
#ifndef IMPOSTOR
varying float vSky;
#endif
#if defined(SPRAY) || defined(BLADES)
varying vec3 vEye;
#endif
float leafThin = 1.0;
#ifdef BLADES
varying vec2 vBlade;
#ifdef TUFT
varying vec3 vTuft;
#endif
/** Blades about 2 cm wide near by; further off neighbours join, so one is never thinner than a pixel and tufts keep their strokes. x: how much shows, y: this blade's own random number. */
vec3 fBlade(float u) { float k = u * 640.0, f = fwidth(k), join = exp2(clamp(ceil(log2(max(f * 0.75, 0.001))), 0.0, 4.0)); k = k / join + 0.35 * sin(vBlade.x * 5.0 + floor(k / join) * 1.7); return vec3(1.0 - smoothstep(12.0, 24.0, f), fract(sin(floor(k) * 12.9898 + floor(vBlade.y)) * 43758.5453), abs(fract(k) - 0.5) * 2.0); }
#endif
/** Soft blobs the size of a bough, 0..1, spread evenly: far pictures come and go in these, never in a screen of dots. */
float fBough(vec2 q) { q += 0.11 * sin(q.yx * 17.0 + vec2(0.0, 1.7)); float n = sin(q.x * 23.0 + 1.3 * sin(q.y * 11.0)) + sin(q.y * 27.0 + 1.1 * sin(q.x * 13.0 + 2.0)) + 0.7 * sin((q.x + q.y) * 47.0); return clamp(0.5 + 0.27 * n, 0.002, 0.998); }
float fMip(vec2 uv, vec2 size) { vec2 dx = dFdx(uv * size), dy = dFdy(uv * size); return max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)))); }
/** Small mips blur gaps and leaves into one grey: this keeps the covered share of the picture the same at every size, so gaps stay open and crowns neither fill up nor thin out. */
float fCover(float mip) { return ALPHA_COVER; }
`;
const LIGHT = /* glsl */ `
void RE_Direct_Leaf(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  float back = saturate(-dot(geometryNormal, directLight.direction) * 0.7 + 0.3), through = saturate(dot(geometryViewDir, -directLight.direction)); through *= through * through;
  reflectedLight.directDiffuse += directLight.color * material.diffuseColor * vec3(1.15, 1.2, 0.55) * RECIPROCAL_PI * uPlant.z * leafThin * (0.45 * back + 1.5 * through);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`;
export interface FoliageOptions { leaf: boolean; /** whole-branch cards: normal map with light transmission in blue, no edge-on cards */ spray?: boolean; /** wild grass: patches rounded into tufts */ tuft?: boolean; /** grass and cereal cards: break the picture into separate blades with uneven tips */ blades?: boolean; impostor?: { albedo: THREE.Texture; normal: THREE.Texture; grid: THREE.Vector2 } }

/** Patches a material you own (clone library materials first). */
export function patchFoliage(m: THREE.MeshStandardMaterial | THREE.MeshDepthMaterial, shared: SharedUniforms, list: ListUniforms, o: FoliageOptions): void {
  const depth = (m as THREE.MeshDepthMaterial).isMeshDepthMaterial === true, defs = `${o.leaf ? '#define LEAF\n' : ''}${o.spray ? '#define SPRAY\n' : ''}${o.blades ? '#define BLADES\n' : ''}${o.tuft ? '#define TUFT\n' : ''}${o.impostor ? '#define IMPOSTOR\n' : ''}`;
  const BLADE = o.blades ? `
{ vec3 gn = normalize(cross(dFdx(vEye), dFdy(vEye))); if (abs(gn.y) > 0.7 && abs(normalize(vEye).y) < 0.35) discard; /* the lying top picture is only for eyes above */ vec3 b = fBlade(vMapUv.x); float tip = mix(1.0, 0.45 + 0.75 * b.y, 0.35 + 0.65 * b.x) * (1.0 - 0.3 * b.z * b.x);
#ifdef TUFT
{ float a = atan(vTuft.y, vTuft.x + 1e-4) + vTuft.z, rr = length(vTuft.xy) * (1.0 + 0.30 * sin(a * 2.0 + vTuft.z * 5.0) + 0.22 * sin(a * 5.0 - vTuft.z * 9.0)); tip *= (1.08 - 1.12 * smoothstep(0.30, 1.0, rr)) * (0.72 + 0.4 * b.y); }
#endif
if (vBlade.x > tip) discard; ${depth ? '' : 'diffuseColor.rgb *= mix(1.0, 0.62 + 0.66 * fract(b.y * 7.3), b.x) * mix(0.42, 1.08, smoothstep(0.0, 0.7, vBlade.x));'} if (b.x > 0.2 && fract(b.y * 13.7) > mix(1.0, 0.86, b.x)) discard; }` : '';
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, list); if (o.impostor) Object.assign(s.uniforms, { uAtlas: { value: o.impostor.albedo }, uAtlasN: { value: o.impostor.normal }, uGrid: { value: o.impostor.grid } });
    const v = s.vertexShader.replace('#include <common>', `#include <common>\n${defs}${VERT_PARS}${o.impostor ? 'uniform vec2 uGrid;' + IMP_VERT : ''}`);
    s.vertexShader = v.replace('#include <beginnormal_vertex>', o.impostor ? 'vec3 objectNormal = vec3(0.0, 1.0, 0.0);' : '#include <beginnormal_vertex>\nobjectNormal = fNormal(objectNormal);').replace('#include <begin_vertex>', `vec3 transformed = ${o.impostor ? 'fCard()' : 'fPlace()'};`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\n${defs}${FRAG_PARS.replace('ALPHA_COVER', COVER)}${o.impostor ? IMP_FRAG : ''}`).replace('#include <map_fragment>', o.impostor ? IMP_MAP : `${o.spray ? '#ifdef USE_MAP\ndiffuseColor *= texture2D(map, vMapUv, -0.7);\n#endif' : '#include <map_fragment>'}${depth ? '' : '\ndiffuseColor.rgb *= vTint;'}${BLADE}`);
    const ALPHA = o.spray ? 'diffuseColor.a *= fCover(fMip(vMapUv, vec2(textureSize(map, 0)))); { vec3 gn = normalize(cross(dFdx(vEye), dFdy(vEye))); diffuseColor.a *= smoothstep(0.02, 0.3, abs(dot(gn, normalize(vEye)))) * 0.9 + 0.1; }' : 'diffuseColor.a *= mix(0.85, 1.0, uPlant.w) + 0.04 * fMip(vMapUv, vec2(textureSize(map, 0)));';
    f = f.replace('#include <alphatest_fragment>', `#ifdef USE_ALPHATEST\n#if defined(USE_MAP) && !defined(IMPOSTOR)\n${ALPHA}\n#endif\nif (diffuseColor.a < alphaTest) discard;\n#endif`);
    if (!depth) {
      if (o.spray) f = f.replace('#include <normal_fragment_maps>', '#ifdef USE_NORMALMAP_TANGENTSPACE\nvec3 texN = texture2D(normalMap, vNormalMapUv).xyz; leafThin = 0.25 + 1.1 * texN.z; vec3 mapN = vec3(texN.xy * 2.0 - 1.0, 0.0); mapN.z = sqrt(max(0.05, 1.0 - dot(mapN.xy, mapN.xy))); mapN.xy *= normalScale; normal = normalize(tbn * mapN);\n#endif');
      f = f.replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>${o.leaf ? LIGHT : ''}`);
      if (o.leaf) f = f.replace('#include <normal_fragment_begin>', o.impostor ? 'float faceDirection = 1.0; vec3 normal = normalize(vCardR * cardN.x + vCardU * cardN.y + vCardF * cardN.z); vec3 nonPerturbedNormal = normal;' : THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', '').replace(/tbn\[([01])\] \*= faceDirection;/g, ''));
      f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{ float occ = ${o.impostor ? 'cardSky' : 'vSky'}; reflectedLight.indirectDiffuse *= occ; reflectedLight.indirectSpecular *= occ * 0.55; reflectedLight.directDiffuse *= mix(1.0, occ, ${o.impostor ? '0.6' : '0.5'}); reflectedLight.directSpecular *= occ; reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1.0, 0.72, 0.42) * vSpill; }`);
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `foliage:${depth}:${o.leaf}:${!!o.spray}:${!!o.blades}:${!!o.tuft}:${!!o.impostor}`;
}

/** Far trees: one quad each from the atlas baked by blender/assets/veg_far_bake.mjs: four sides at eye level and two from above, per model.
 * iB = yaw, hue, gone distance, atlas slot. iC = half width and height of the model. */
const IMP_VERT = /* glsl */ `
varying vec2 vCard; varying vec2 vCardB; varying float vCardMix; varying vec3 vCardR; varying vec3 vCardU; varying vec3 vCardF; attribute vec2 iC;
vec2 fTile(float i, vec2 q) { float k = mod(iB.w, 64.0) * 6.0 + i; return vec2((mod(k, uGrid.x) + q.x) / uGrid.x, (floor(k / uGrid.x) + q.y) / uGrid.y); }
vec3 fCard() {
  vec3 root = (modelMatrix * vec4(iA.xyz, 1.0)).xyz; vSpill = 0.0; vTint = (vec3(1.0) + iB.y * vec3(0.17, 0.06, -0.10)) * (1.0 + 0.10 * sin(iB.x * 11.0)); if (!fLod(root)) return vec3(0.0, -1e4, 0.0);
  float W = iC.x * iA.w, H = iC.y * iA.w; vec3 to = normalize(uEye - root - vec3(0.0, H * 0.5, 0.0)); vec2 flat2 = normalize(to.xz + vec2(1e-5)); float high = step(0.3, to.y), el = high * 0.61;
  vec3 r = vec3(flat2.y, 0.0, -flat2.x), f = vec3(flat2.x * cos(el), sin(el), flat2.y * cos(el)), u = cross(f, r); float c = cos(iB.x), s = sin(iB.x); vec2 m = vec2(c * flat2.x - s * flat2.y, s * flat2.x + c * flat2.y); // eye direction as the model sees it
  float v = mod(atan(m.x, m.y) / 1.5707963 + 4.0, 4.0), near4 = floor(v + 0.5), off = v - near4, next = near4 + (off > 0.0 ? 1.0 : -1.0); vCardMix = high > 0.5 ? 0.0 : smoothstep(0.34, 0.66, abs(off)); 
  float swayTop = sin(uT * 0.9 + iB.x * 6.0) * 0.012 * length(uWindV) * (position.y + 1.0) * 0.5; vec2 q = (position.xy * 0.98 + 1.0) * 0.5; float half2 = high > 0.5 ? (H * cos(el) + 2.0 * W * sin(el)) * 0.5 : H * 0.5;
  vCard = fTile(high > 0.5 ? 4.0 + mod(floor(v * 0.5 + 0.5), 2.0) : mod(near4, 4.0), q); vCardB = fTile(mod(next + 4.0, 4.0), q); vCardR = (viewMatrix * vec4(r, 0.0)).xyz; vCardU = (viewMatrix * vec4(u, 0.0)).xyz; vCardF = (viewMatrix * vec4(f, 0.0)).xyz;
  return root + vec3(0.0, H * 0.5, 0.0) + r * (position.x + swayTop) * W + u * position.y * half2 + f * W * 0.15 - modelMatrix[3].xyz;
}
`;
const IMP_FRAG = /* glsl */ `uniform sampler2D uAtlas; uniform sampler2D uAtlasN; uniform vec2 uGrid; varying vec2 vCard; varying vec2 vCardB; varying float vCardMix; varying vec3 vCardR; varying vec3 vCardU; varying vec3 vCardF;`;
const IMP_MAP = /* glsl */ `vec2 bq = fract(vCard * uGrid); if (vLod.x < 0.999 && fBough(bq) >= vLod.x) discard; vec2 gx = dFdx(vCard), gy = dFdy(vCard); float pickB = fBough(bq.yx * 1.31 + 0.4); vec2 at = pickB < vCardMix ? vCardB : vCard; vec4 card = textureGrad(uAtlas, at, gx, gy); card.a *= 1.0 + 0.12 * fMip(vCard, vec2(textureSize(uAtlas, 0))); if (card.a < 0.45) discard; vec4 cardT = textureGrad(uAtlasN, at, gx, gy); vec3 cardN = cardT.xyz * 2.0 - 1.0; float cardSky = cardT.a; leafThin = 0.16; /* a whole crown lets little light through */ diffuseColor = vec4(card.rgb * vTint, 1.0);`;
export function createImpostorMaterial(shared: SharedUniforms, list: ListUniforms, atlas: { albedo: THREE.Texture; normal: THREE.Texture; grid: THREE.Vector2 }): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, side: THREE.DoubleSide }); m.name = 'LEAF_far'; patchFoliage(m, shared, list, { leaf: true, impostor: atlas }); return m;
}
/** Beyond the shadow map every tree still needs a dark patch under it, or it floats. One soft ellipse per far tree, stretched away from the sun; shares the instance buffers of the far pictures. */
export function createShadeMaterial(shared: SharedUniforms, list: ListUniforms): THREE.MeshBasicMaterial {
  const m = new THREE.MeshBasicMaterial({ color: 0x0a0806, transparent: true, depthWrite: false, side: THREE.DoubleSide }); m.name = 'SHADE_far';
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, list); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n#define IMPOSTOR\n${VERT_PARS}uniform vec3 uShade; attribute vec2 iC; varying vec3 vShade;
vec3 fShade() {
  vec3 root = (modelMatrix * vec4(iA.xyz, 1.0)).xyz; vShade = vec3(0.0); vSpill = 0.0; vTint = vec3(1.0); if (!fLod(root) || uShade.x < 0.01) return vec3(0.0, -1e4, 0.0); vec2 k = uShade.yz; float l = length(k), W = iC.x * iA.w, H = iC.y * iA.w; k /= max(l, 1e-3); l = min(l, 2.6);
  vec2 q = (k * (position.x * (W + l * H * 0.32) + l * H * 0.38) + vec2(-k.y, k.x) * position.y * W * 0.95); vShade = vec3(position.xy, uShade.x * vLod.x); float sl = floor(iB.w / 64.0); vec2 gs = (vec2(floor(sl / 256.0), mod(sl, 256.0)) / 255.0 * 2.0 - 1.0) * 1.5; vec3 p = root + vec3(q.x, 0.2 + dot(gs, q), q.y); return mix(p, uEye, 0.012) - modelMatrix[3].xyz; // pulled a little towards the eye so rough ground does not cut it
}`).replace('#include <begin_vertex>', 'vec3 transformed = fShade();');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vShade;').replace('#include <map_fragment>', 'float sr = dot(vShade.xy, vShade.xy); diffuseColor.a = vShade.z * (1.0 - smoothstep(0.1, 1.0, sr));');
  };
  m.customProgramCacheKey = () => 'foliage:shade'; return m;
}
export type { Uniforms };
