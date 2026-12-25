/**
 * Crushed-stone bed. The stone texture (albedo + height, normal + cavity) is drawn once on the GPU, 2.4 m per tile, about 50 mm per stone.
 * Close up the shader ray-marches the height field; far away it paints sleepers and rails with box-filtered lines, so the line stays clean to the horizon.
 */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';
import { fbm2, hash2 } from '../../core/rng';

/** Baked lamp light on the bed and rails only comes from tunnel lamps, which burn day and night. */
export const TUNNEL_LAMP = { value: 0.95 };
export interface StoneMaps { a: THREE.Texture; b: THREE.Texture; noise: THREE.DataTexture; dispose(): void }
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const STONES = /* glsl */`
vec3 h3(vec2 p){ p = mod(p, 512.0); vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yxz + 33.33); return fract((q.xxy + q.yzz) * q.zyx); }
// Polygonal stones: distance to the cell border gives broken edges, a random tilt gives each stone its own facet.
vec4 layer(vec2 uv, float N, float seed, float keep, out vec3 tone){
  vec2 p = uv * N, c = floor(p), f = p - c, mg, mr; float md = 9.0; vec3 id = vec3(0.0);
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)); vec3 o = h3(mod(c + g, N) + seed); vec2 r = g + 0.12 + o.xy * 0.76 - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mg = g; id = h3(mod(c + g, N) + seed + 71.0); } }
  float b = 9.0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { vec2 g = mg + vec2(float(i), float(j)); vec3 o = h3(mod(c + g, N) + seed); vec2 r = g + 0.12 + o.xy * 0.76 - f; if (dot(mr - r, mr - r) > 0.00001) b = min(b, dot(0.5 * (mr + r), normalize(r - mr))); }
  tone = id; vec2 tilt = (id.xy - 0.5) * 0.9; float face = 0.62 + dot(-mr, tilt); float a2 = id.z * 6.283; vec2 t2 = vec2(cos(a2), sin(a2)); float cut = 0.80 - dot(-mr, t2) * 0.95;
  float h = min(min(face, cut), b * 2.6); return vec4(h * step(id.z, keep), b, id.x, step(id.z, keep)); }
float hgt(vec2 uv, out vec3 tone, out float gap){ vec3 t1, t2, t3; vec4 a = layer(uv, 38.0, 3.0, 0.62, t1), b = layer(uv + 0.37, 46.0, 91.0, 1.0, t2), g = layer(uv + 0.11, 96.0, 211.0, 0.9, t3);
  float ha = a.x * 0.62 + 0.36, hb = b.x * 0.55 + 0.12, hg = g.x * 0.2; float h = hg; tone = t3; gap = 1.0; if (hb > h && b.y > 0.03) { h = hb; tone = t2; gap = smoothstep(0.16, 0.02, b.y); } if (a.w > 0.5 && ha > h && a.y > 0.05) { h = ha; tone = t1; gap = smoothstep(0.14, 0.05, a.y); } return h; }`;

export function bakeStones(r: THREE.WebGLRenderer, size: number, aniso: number): StoneMaps {
  const rt = () => { const t = new THREE.WebGLRenderTarget(size, size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false }); t.texture.anisotropy = aniso; return t; };
  const A = rt(), B = rt(), cam = new THREE.Camera(), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), prev = r.getRenderTarget(), tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
  const pass = (t: THREE.WebGLRenderTarget, fs: string, u: Record<string, THREE.IUniform>) => { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: `varying vec2 vUv; ${fs}`, uniforms: u, depthTest: false, depthWrite: false }); quad.material = m; r.setRenderTarget(t); r.render(quad, cam); m.dispose(); };
  pass(A, `${STONES}
    float vn(vec2 p, float N){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h3(mod(i,N)).x, h3(mod(i+vec2(1,0),N)).x, f.x), mix(h3(mod(i+vec2(0,1),N)).x, h3(mod(i+vec2(1,1),N)).x, f.x), f.y); }
    void main(){ vec3 t; float gap; float h = hgt(vUv, t, gap); float gr = vn(vUv * 420.0, 420.0) * 0.6 + vn(vUv * 180.0, 180.0) * 0.4;
      vec3 grey = vec3(0.235, 0.222, 0.205), pink = vec3(0.30, 0.235, 0.195), dark = vec3(0.115, 0.108, 0.105), pale = vec3(0.40, 0.375, 0.33);
      vec3 c = mix(grey, pink, smoothstep(0.45, 0.9, t.y)); c = mix(c, dark, smoothstep(0.72, 0.8, t.x)); c = mix(c, pale, smoothstep(0.86, 0.93, t.z)); c *= 0.72 + 0.5 * t.y * t.x + 0.42 * (gr - 0.5) ; c *= mix(1.0, 1.22, gap * smoothstep(0.35, 0.8, h));
      vec3 fines = vec3(0.15, 0.115, 0.082); c = mix(fines * (0.7 + 0.5 * gr), c, smoothstep(0.1, 0.36, h)); gl_FragColor = vec4(sqrt(clamp(c, 0.0, 1.0)), h); }`, {});
  pass(B, `uniform sampler2D tA; uniform float px; float H(vec2 o){ return texture2D(tA, vUv + o * px).a; }
    void main(){ float h = H(vec2(0.0)); vec2 g = vec2(H(vec2(1,0)) - H(vec2(-1,0)), H(vec2(0,1)) - H(vec2(0,-1))); vec3 n = normalize(vec3(-g * 2.3, 1.0)); float occ = 0.0; for (int i = 0; i < 16; i++) { float a = float(i) * 0.3927 * 2.399, r = 2.0 + float(i) * 0.9; occ += clamp((H(vec2(cos(a), sin(a)) * r) - h) * 2.2, 0.0, 1.0); }
      gl_FragColor = vec4(n.xy * 0.5 + 0.5, clamp(1.0 - occ / 16.0 * 1.55, 0.0, 1.0), h); }`, { tA: { value: A.texture }, px: { value: 1 / size } });
  r.setRenderTarget(prev); r.toneMapping = tm; quad.geometry.dispose();
  const N = 128, d = new Uint8Array(N * N * 4), per = (x: number, y: number, o: number, f: number) => { let v = 0, a = 1, w = 0; for (let k = 0; k < 4; k++) { const P = f << k, X = (x / N) * P, Y = (y / N) * P, xi = Math.floor(X), yi = Math.floor(Y), u = X - xi, q = Y - yi, su = u * u * (3 - 2 * u), sq = q * q * (3 - 2 * q), hh = (i: number, j: number) => hash2(((i % P) + P) % P + o * 57 + k * 911, ((j % P) + P) % P + o * 131); v += a * ((hh(xi, yi) * (1 - su) + hh(xi + 1, yi) * su) * (1 - sq) + (hh(xi, yi + 1) * (1 - su) + hh(xi + 1, yi + 1) * su) * sq); w += a; a *= 0.55; } return v / w; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (let c = 0; c < 4; c++) d[(y * N + x) * 4 + c] = 255 * Math.min(1, Math.max(0, (per(x, y, c, 4 + c * 2) - 0.5) * 1.9 + 0.5));
  const noise = new THREE.DataTexture(d, N, N); noise.wrapS = noise.wrapT = THREE.RepeatWrapping; noise.magFilter = THREE.LinearFilter; noise.minFilter = THREE.LinearMipmapLinearFilter; noise.generateMipmaps = true; noise.needsUpdate = true;
  return { a: A.texture, b: B.texture, noise, dispose() { A.dispose(); B.dispose(); noise.dispose(); } };
}

/** Uniforms shared by the bed, rails and sleepers: our headlight, its power and the detail switch distances. */
export interface TrackU { uHead: { value: THREE.Vector3 }; uHeadDir: { value: THREE.Vector3 }; uHeadI: { value: number }; uPaint: { value: number }; uPom: { value: number } }

/** Bed vertex attributes. aT: chainage within 768 m, lateral d, lateral from own track, paint strength. aS: soil tint and how far the soil has taken over. color: baked light. */
export function bedMaterial(ctx: Ctx, maps: StoneMaps, tu: TrackU): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0, name: 'TRK_bed' });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { tSa: { value: maps.a }, tSb: { value: maps.b }, tNz: { value: maps.noise }, uWet: ctx.uniforms.uWet, ...tu });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aT; attribute vec4 aS; varying vec4 vT; varying vec4 vS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvT = aT; vS = aS;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', /* glsl */`#include <common>
      varying vec4 vT; varying vec4 vS; uniform sampler2D tSa; uniform sampler2D tSb; uniform sampler2D tNz; uniform float uWet; uniform float uPaint; uniform float uPom; uniform vec3 uHead; uniform vec3 uHeadDir; uniform float uHeadI;
      vec3 gN; float gR; float gM; float gAo; float gRail; vec3 gTan;
      float band(float x, float hw, float w){ return clamp((min(x + hw, w * 0.5 + x) - max(x - hw, x - w * 0.5)) / w, 0.0, 1.0); }
      float cover(float x, float hw, float w){ float a = max(-hw, x - w * 0.5), b = min(hw, x + w * 0.5); return clamp((b - a) / w, 0.0, 1.0); }`)
      .replace('#include <map_fragment>', /* glsl */`
      { vec3 N = normalize(vNormal), V = normalize(vViewPosition); float dist = length(vViewPosition);
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); vec2 dux = dFdx(vT.xy), duy = dFdy(vT.xy); vec3 r1 = cross(dpy, N), r2 = cross(N, dpx); float det = dot(dpx, r1);
        vec3 T = normalize((dux.x * r1 + duy.x * r2) * sign(det)), B = normalize((dux.y * r1 + duy.y * r2) * sign(det)); gTan = T;
        vec2 p = vT.xy / 2.4, gx = dux / 2.4, gy = duy / 2.4; vec4 nA = texture2D(tNz, vT.xy / 12.0), nB = texture2D(tNz, vT.xy / 48.0 + 0.3), nC = texture2D(tNz, vT.xy / 3.0);
        float near = smoothstep(uPom, uPom * 0.5, dist); 
        if (near > 0.01) { vec3 v = vec3(dot(V, T), dot(V, B), max(0.22, dot(V, N))); vec2 st = v.xy / v.z * (0.042 / 2.4) / 9.0 * near; float lay = 1.0; vec2 q = p; float h = textureGrad(tSa, q, gx, gy).a, ph = h; for (int i = 0; i < 9; i++) { if (h >= lay) break; lay -= 1.0 / 9.0; q -= st; ph = h; h = textureGrad(tSa, q, gx, gy).a; } float a1 = h - lay, a0 = lay + 1.0 / 9.0 - ph; p = q + st * clamp(a1 / max(a1 + a0, 1e-4), 0.0, 1.0); }
        vec4 A = textureGrad(tSa, p, gx, gy), C = textureGrad(tSb, p, gx, gy); vec3 alb = A.rgb * A.rgb;
        // Weathering: brown brake and rail dust by the rails, oil and shade in the middle, pale dust and soil toward the toe.
        float dr = abs(vT.w > 0.0 ? vT.z : 9.0), railD = abs(dr - 0.874); float lum = dot(alb, vec3(0.33)); 
        alb = mix(alb, vec3(0.30, 0.165, 0.095) * (0.35 + lum * 2.6), 0.55 * exp(-railD * railD * 9.0) * (0.55 + 0.7 * nA.x)); alb *= mix(1.0, 0.66, smoothstep(0.55, 0.0, dr) * (0.35 + 0.65 * nB.y)); alb *= 0.74 + 0.5 * nA.y; alb *= 0.86 + 0.28 * nB.x;
        vec3 soil = vS.rgb; float take = clamp(vS.a * 1.25 + (nC.x - 0.5) * 0.9 + (nA.z - 0.5) * 0.8 - A.a * 0.45, 0.0, 1.0); take = smoothstep(0.25, 0.8, take); alb = mix(alb, soil * (0.75 + 0.5 * nC.y), take); float dust = (0.10 + 0.24 * nA.w) * smoothstep(0.7, 0.2, A.a); alb = mix(alb, soil, dust * 0.7);
        float weed = smoothstep(0.60, 0.98, nC.z * 0.55 + nA.x * 0.5) * smoothstep(1.35, 2.1, dr) * (1.0 - take * 0.5); alb = mix(alb, mix(vec3(0.17, 0.16, 0.055), vec3(0.26, 0.21, 0.09), nC.w) * (0.6 + lum), weed * 0.6);
        vec2 nx = (C.xy * 2.0 - 1.0) * (1.0 - take * 0.7) * smoothstep(120.0, 20.0, dist); float ao = mix(C.z, 1.0, take * 0.7); gR = 0.93; gM = 0.0; gRail = 0.0;
        // Far detail, area filtered so it never shimmers.
        float paint = max(vT.w, 0.0) * smoothstep(uPaint * 0.7, uPaint, dist);
        if (paint > 0.001) { float ws = max(fwidth(vT.x), 1e-4), wd = max(fwidth(vT.z), 1e-4); float x = mod(vT.x, 0.6) - 0.3; float sl = ws > 0.6 ? 0.36 : clamp(cover(x, 0.11, ws) + cover(x - 0.6, 0.11, ws) + cover(x + 0.6, 0.11, ws), 0.0, 1.0); sl *= cover(vT.z, 1.375, wd); 
          vec3 conc = vec3(0.34, 0.31, 0.27) * (0.8 + 0.35 * nA.y); conc = mix(conc, vec3(0.24, 0.15, 0.10), 0.5 * exp(-railD * railD * 30.0)); alb = mix(alb, conc, sl * paint * 0.9); ao = mix(ao, 1.0, sl * paint); nx *= 1.0 - sl * paint;
          float foot = cover(dr - 0.874, 0.075, wd), head = cover(dr - 0.874, 0.03, wd); alb = mix(alb, vec3(0.13, 0.075, 0.05), foot * paint * 0.9); gRail = head * paint; alb = mix(alb, vec3(0.62, 0.61, 0.60), gRail); gM = gRail; gR = mix(gR, 0.24, gRail); ao = mix(ao, 1.0, foot * paint); nx *= 1.0 - foot * paint; }
        alb = mix(alb, alb * 0.45, uWet * (1.0 - gRail)); gR = mix(gR, 0.42, uWet * (1.0 - gRail));
        gN = normalize(N + T * nx.x * 1.15 + B * nx.y * 1.15); gAo = ao; diffuseColor.rgb = alb; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gM;').replace('#include <normal_fragment_maps>', 'normal = gN;')
      .replace('#include <lights_fragment_end>', /* glsl */`#include <lights_fragment_end>
        { reflectedLight.indirectDiffuse *= gAo * gAo; reflectedLight.directDiffuse *= mix(0.55, 1.0, gAo); reflectedLight.directDiffuse *= smoothstep(0.0, 0.25, vBaked.a); ${HEAD_GLSL.replace('RAIL', 'gRail')} }`);
  };
  patchBaked(m, ctx.uniforms, { baked: true, lamp: TUNNEL_LAMP }); m.customProgramCacheKey = () => 'trk-bed'; return m;
}
/** Headlight streak: light grazing a long polished cylinder spreads along the view plane, so highlights stretch toward the eye. */
export const HEAD_GLSL = /* glsl */`if (uHeadI > 0.001) { vec3 P = -vViewPosition, L = uHead - P; float dl = length(L); L /= dl; float cone = pow(max(dot(-L, uHeadDir), 0.0), 60.0) * 1.0 + 0.03 * max(dot(-L, uHeadDir), 0.0); vec3 H = normalize(L + normalize(vViewPosition)); float th = dot(gTan, H), up = max(dot(normal, H), 0.0); float st = pow(sqrt(max(0.0, 1.0 - th * th)), 260.0) * pow(up, 6.0); reflectedLight.directSpecular += vec3(1.0, 0.9, 0.74) * uHeadI * (RAIL) * st * (cone * 60.0 + 0.5) / (1.0 + dl * 0.04); }`;

// ---------- modelled stones near the camera ----------
/** Broken-stone shapes: convex hulls of a few jittered points, flat shaded, 16 to 28 triangles each. */
function hull(rnd: () => number): Float32Array {
  const n = 11, P: THREE.Vector3[] = []; for (let i = 0; i < n; i++) { const y = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996 + rnd() * 1.1; P.push(new THREE.Vector3(Math.cos(a) * r, y * (0.7 + rnd() * 0.25), Math.sin(a) * r).multiplyScalar(0.8 + rnd() * 0.34)); }
  const out: number[] = [], e = new THREE.Vector3(), g = new THREE.Vector3(), nn = new THREE.Vector3(); for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) for (let k = j + 1; k < n; k++) { nn.crossVectors(e.subVectors(P[j], P[i]), g.subVectors(P[k], P[i])); const c = nn.dot(P[i]); let pos = 0, neg = 0; for (let q = 0; q < n; q++) if (q !== i && q !== j && q !== k) { if (nn.dot(P[q]) - c > 1e-7) pos++; else neg++; } if (pos && neg) continue; const [b2, c2] = pos ? [k, j] : [j, k]; for (const q of [i, b2, c2]) out.push(P[q].x, P[q].y, P[q].z); } return new Float32Array(out);
}
/** One 2.4 m bay of loose stones for a single track, resting on the bed between the sleepers and down the shoulders. */
export function stonePatch(rnd: () => number, count: number, heightAt: (d: number) => number): THREE.BufferGeometry {
  const shapes = Array.from({ length: 10 }, () => hull(rnd)); const pos: number[] = [], nrm: number[] = [], cen: number[] = [], tone: number[] = []; const e = new THREE.Euler(), q = new THREE.Matrix4(), v = [0, 1, 2].map(() => new THREE.Vector3()), n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  for (let i = 0; i < count; i++) {
    const x = rnd() * 2.4, d = (rnd() + rnd() * 0.25 - 0.125) * 5.1 - 2.55; const xs = (x % 0.6) - 0.3; if (Math.abs(d) < 1.42 && Math.abs(xs) < 0.15) continue; if (Math.abs(Math.abs(d) - 0.874) < 0.12 && rnd() > 0.35) continue;
    const r = 0.017 + rnd() * rnd() * 0.022, y = heightAt(d) + r * (0.05 + rnd() * 0.5); const S = shapes[Math.floor(rnd() * shapes.length)]; q.makeRotationFromEuler(e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3)); const t = rnd(), t2 = rnd();
    for (let k = 0; k < S.length; k += 9) { for (let j = 0; j < 3; j++) v[j].fromArray(S, k + j * 3).multiplyScalar(r * (1 + (j === 9 ? 1 : 0))).applyMatrix4(q); n.crossVectors(a.subVectors(v[1], v[0]), b.subVectors(v[2], v[0])).normalize(); for (let j = 0; j < 3; j++) { pos.push(x + v[j].x, y + v[j].y, d + v[j].z); nrm.push(n.x, n.y, n.z); cen.push(x, y - r, d); tone.push(t, t2, d); } }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(cen, 3)); g.setAttribute('aQ', new THREE.Float32BufferAttribute(tone, 3)); return g;
}
export function stoneMaterial(ctx: Ctx, maps: StoneMaps, uRange: { value: number }, uOcc: { value: number }): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.92, name: 'TRK_stones' });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uRange, uOcc, tNz: { value: maps.noise }, uWet: ctx.uniforms.uWet });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aC; attribute vec3 aQ; varying vec3 vQ; varying vec3 vO; uniform float uRange;')
      .replace('#include <begin_vertex>', `vec3 transformed = position; { vec4 w = instanceMatrix * vec4(aC, 1.0); w = modelMatrix * w; float k = smoothstep(uRange, uRange * 0.55, distance(w.xyz, cameraPosition)); transformed = aC + (position - aC) * k - vec3(0.0, 0.012 * (1.0 - k), 0.0); } vQ = aQ; vO = position * 9.0;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vQ; varying vec3 vO; uniform sampler2D tNz; uniform float uWet; uniform float uOcc;')
      .replace('#include <map_fragment>', `{ vec3 grey = vec3(0.235, 0.222, 0.205), pink = vec3(0.30, 0.235, 0.195), dark = vec3(0.115, 0.108, 0.105), pale = vec3(0.40, 0.375, 0.33); vec3 c = mix(grey, pink, smoothstep(0.35, 0.9, vQ.x)); c = mix(c, dark, step(0.82, vQ.y)); c = mix(c, pale, step(vQ.y, 0.09)); vec4 n = texture2D(tNz, vO.xz * 0.35 + vO.y * 0.2); c *= 0.62 + 0.75 * n.x; float rd = abs(abs(vQ.z) - 0.874); c = mix(c, vec3(0.30, 0.165, 0.095) * (0.35 + c.g * 2.6), 0.5 * exp(-rd * rd * 9.0)); c *= mix(1.0, 0.45, uWet); diffuseColor.rgb = c; }`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse *= uOcc; reflectedLight.indirectSpecular *= uOcc; reflectedLight.directDiffuse *= smoothstep(0.0, 0.25, uOcc);');
  };
  m.customProgramCacheKey = () => 'trk-stones'; return m;
}
export const bumps = (s: number, d: number) => fbm2(s * 1.9, d * 2.3, 3) * 0.028 + fbm2(s * 0.31, d * 0.6 + 40, 2) * 0.03;
