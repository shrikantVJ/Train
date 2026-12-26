import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';

export interface MatOpts { color?: string; rough?: number; metal?: number; baked?: boolean; floor?: { pitch: number; height: number; rows: [number, number, number]; warm: boolean }; ns?: number }
type Sets = Record<string, { size: number; normalScale?: number }>;
/** Station-owned materials on the shared texture sets. UVs are metres. Colours stand in until a set exists. */
export function createMats(ctx: Ctx) {
  const cache = new Map<string, THREE.MeshStandardMaterial>(); let sets: Promise<Sets> | null = null;
  return function tiled(set: string, o: MatOpts = {}): THREE.MeshStandardMaterial {
    const key = set + JSON.stringify(o); const hit = cache.get(key); if (hit) return hit;
    const m = new THREE.MeshStandardMaterial({ name: `stn_${set}`, color: o.color ?? '#ffffff', roughness: o.rough ?? 0.85, metalness: o.metal ?? 0 }); cache.set(key, m); patchBaked(m, ctx.uniforms, { baked: o.baked !== false }); if (o.baked !== false) ownLight(m); if (o.floor) patchFloor(m, o.floor, ctx);
    sets ??= ctx.assets.json<Sets>('textures/sets.json').catch((): Sets => ({}));
    void (async () => { const s = (await sets!)[set]; if (!s) return; try {
      const [a, n, r] = await Promise.all([ctx.assets.texture(`${set}_a`, { srgb: true }), ctx.assets.texture(`${set}_n`), ctx.assets.texture(`${set}_orm`)]); const rep = (t: THREE.Texture) => { const c = t.clone(); c.repeat.setScalar(1 / s.size); return c; };
      m.map = rep(a); m.normalMap = rep(n); m.aoMap = m.roughnessMap = m.metalnessMap = rep(r); m.roughness = 1; m.metalness = 1; m.normalScale.setScalar((o.ns ?? 1) * (s.normalScale ?? 1)); m.needsUpdate = true;
    } catch { /* set not built yet: flat colour stays */ } })();
    return m;
  };
}
/** Slabs carry their lamp light baked in, so the lamp rows of the sky (sky/lampLight.ts) must not light them twice. */
function ownLight(m: THREE.MeshStandardMaterial) { const prev = m.onBeforeCompile.bind(m), pk = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { prev(s, r); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n#define K_NO_ROWS'); }; m.customProgramCacheKey = () => pk + ':own'; }
/**
 * Platform floor: broad stains and foot polish so tiles do not repeat, rain wetness, and the tube lights of the roof mirrored in the polished
 * stone. The reflection is analytic: follow the mirrored view ray up to the lamp plane and test it against the lamp rows (uv is metres).
 */
function patchFloor(m: THREE.MeshStandardMaterial, tubes: NonNullable<MatOpts['floor']>, ctx: Ctx) {
  const prev = m.onBeforeCompile.bind(m), pk = m.customProgramCacheKey();
  m.onBeforeCompile = (s, r) => {
    prev(s, r); s.uniforms.uWetS = ctx.uniforms.uWet; s.uniforms.uTube = { value: new THREE.Vector2(tubes.pitch, tubes.height) }; s.uniforms.uRows = { value: new THREE.Vector3(...tubes.rows) }; s.uniforms.uTubeCol = { value: tubes.warm ? new THREE.Vector4(1.1, 0.78, 0.45, 0.0) : new THREE.Vector4(0.9, 0.97, 1.05, 0.55) };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aRoof; varying float vRoof; varying vec2 vM;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoof = aRoof; vM = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying float vRoof; varying vec2 vM; uniform float uWetS; uniform vec2 uTube; uniform vec3 uRows; uniform vec4 uTubeCol; float gPol = 0.0, gWash = 0.0;
      float sH(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float sN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(sH(i), sH(i+vec2(1,0)), f.x), mix(sH(i+vec2(0,1)), sH(i+vec2(1,1)), f.x), f.y); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      { float a = sN(vM*0.23), b = sN(vM*0.9+7.1), c = sN(vM*3.7+3.3); float dirt = smoothstep(0.35, 0.85, a*0.6+b*0.4); gPol = smoothstep(0.25,0.75, sN(vec2(vM.x*0.11, vM.y*0.55)+2.0));
        diffuseColor.rgb *= mix(vec3(0.80,0.755,0.69), vec3(1.04,1.03,1.0), dirt) * (0.92 + 0.14*c);
        float spot = smoothstep(0.86, 0.93, sN(vM*2.1+11.0)) * smoothstep(0.55,0.8,b); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.55,0.42,0.36), spot*0.55);
        float d = smoothstep(0.86,0.98,sN(vM*0.7+31.0)); diffuseColor.rgb *= 1.0-0.22*d;
        // Feet keep a paler lane open two to four metres from the edge; the back stays grey. Red-brown spit marks, dark drips, and floors still wet from the hose.
        float lane = smoothstep(1.2, 2.2, vM.y) * (1.0 - smoothstep(4.2, 6.0, vM.y)); diffuseColor.rgb *= mix(0.86, 1.05, lane * (0.7 + 0.3*b));
        vec2 g = floor(vM*0.62), q = fract(vM*0.62) - 0.5 - 0.32*vec2(sH(g)-0.5, sH(g+7.0)-0.5); float h = sH(g+3.7), rr = length(q*vec2(1.0,1.5+h)); float paan = smoothstep(0.16*h+0.03, 0.0, rr + 0.06*(sN(vM*9.0)-0.5)) * step(0.83, h); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.52,0.24,0.17), paan*0.75);
        float gum = smoothstep(0.035, 0.012, length(fract(vM*1.9+vec2(sH(floor(vM*1.9)),0.3))-0.5)) * step(0.72, sH(floor(vM*1.9)+1.3)); diffuseColor.rgb *= 1.0 - 0.35*gum;
        gWash = smoothstep(0.70, 0.78, sN(vM*vec2(0.17,0.42)+vec2(17.0,3.0)) + 0.10*(c-0.5)) * smoothstep(0.42,0.62,sN(vM*0.045+9.0)); diffuseColor.rgb *= 1.0 - 0.42*gWash; }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor*mix(1.0,0.72,gPol*(0.4+0.6*vRoof)), 0.16, 1.0); { float pud = smoothstep(0.5,0.62,sN(vM*0.35+5.0))*(1.0-vRoof); roughnessFactor = mix(roughnessFactor, mix(0.32,0.05,pud), uWetS*(1.0-vRoof*0.8)); diffuseColor.rgb *= 1.0-0.45*uWetS*(1.0-vRoof*0.8); } roughnessFactor = mix(roughnessFactor, 0.07, gWash);')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      #if defined(USE_NORMALMAP_TANGENTSPACE)
      if (vRoof > 0.01) { vec3 V = normalize(vViewPosition), N = normalize(mix(nonPerturbedNormal, normal, 0.35)), R = reflect(-V, N); vec3 T = normalize(tbn[0]), B = normalize(tbn[1]); float rz = dot(R, nonPerturbedNormal);
        if (rz > 0.03) { vec2 h = vM + vec2(dot(R,T), dot(R,B)) * (uTube.y / rz); float dist = uTube.y / rz, sp = 0.05 + roughnessFactor*roughnessFactor*dist*0.42; 
          float x = (fract(h.x/uTube.x + 0.5)-0.5)*uTube.x, ax = max(abs(x)-uTubeCol.w, 0.0); vec3 yy = h.y - uRows; yy *= yy;
          float g = exp(-ax*ax/(sp*sp*5.0)) * (exp(-yy.x/(sp*sp)) + exp(-yy.y/(sp*sp)) + exp(-yy.z/(sp*sp))) / (1.0 + sp*7.0);
          float fr = 0.045 + 0.95*pow(1.0-clamp(dot(N,V),0.0,1.0), 5.0); reflectedLight.indirectSpecular += uTubeCol.rgb * g * fr * vRoof * uBakeLamp * 26.0 * exp(-dist*0.03); } }
      #endif`);
  };
  m.customProgramCacheKey = () => pk + ':floor';
}
