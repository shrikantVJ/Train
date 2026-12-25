import * as THREE from 'three';
import type { Uniforms } from '../core/contracts';

/**
 * Baked light. COLOR_0 from Blender holds sqrt(lamp irradiance / 4) in RGB and sky visibility in A (see blender/lib/kit.py).
 * The patch darkens ambient light by sky visibility and adds lamp light scaled by a lamp uniform, so night interiors and
 * platforms are richly lit with no real-time lights. That is what keeps low-end phones fast.
 */
export function patchBaked(mat: THREE.Material, u: Uniforms, opts: { baked: boolean; lamp?: { value: number }; sky?: { value: number } }): THREE.Material {
  const m = mat as THREE.MeshStandardMaterial; if (!('roughness' in m) || m.userData.baked) return m;
  m.vertexColors = false; m.userData.baked = true; const emissive = m.name.startsWith('EMIT'); const lamp = opts.lamp ?? u.uLamp, sky = opts.sky ?? { value: 1 };
  if (emissive) m.userData.lamp = lamp; if (!opts.baked && !emissive) return m;
  const prev = m.onBeforeCompile.bind(m), key = `baked:${opts.baked}:${emissive}`;
  m.onBeforeCompile = (s, r) => {
    prev(s, r); s.uniforms.uBakeLamp = lamp; s.uniforms.uBakeSky = sky;
    if (opts.baked) {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 color; varying vec4 vBaked;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvBaked = color;');
      s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { vec3 lampI = vBaked.rgb * vBaked.rgb * 4.0 * uBakeLamp; float skyV = vBaked.a * uBakeSky;
          reflectedLight.indirectDiffuse *= skyV; reflectedLight.indirectSpecular *= mix(skyV, 1.0, 0.08);
          reflectedLight.indirectDiffuse += lampI * (diffuseColor.rgb * (1.0 - 0.8 * metalnessFactor)); reflectedLight.indirectSpecular += lampI * material.specularColor * 0.35 * (1.0 - roughnessFactor); }`);
    }
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uBakeLamp; uniform float uBakeSky;${opts.baked ? ' varying vec4 vBaked;' : ''}`);
    if (emissive) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= uBakeLamp;');
  };
  m.customProgramCacheKey = () => key; return m;
}
/** Clone an object's materials so its lamps follow their own switch (one coach, one platform) instead of the global street-lamp level. */
export function withLamp(root: THREE.Object3D, u: Uniforms, lamp: { value: number }, sky?: { value: number }): THREE.Object3D {
  const cache = new Map<THREE.Material, THREE.Material>();
  root.traverse((o) => { const mesh = o as THREE.Mesh; if (!mesh.isMesh) return; const swap = (a: THREE.Material) => { let b = cache.get(a); if (!b) { b = a.clone(); b.userData = { ...a.userData, baked: false }; b.onBeforeCompile = () => {}; patchBaked(b, u, { baked: !!mesh.geometry.getAttribute('color'), lamp, sky }); cache.set(a, b); } return b; }; mesh.material = Array.isArray(mesh.material) ? mesh.material.map(swap) : swap(mesh.material); });
  return root;
}
