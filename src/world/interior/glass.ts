/** Window glass: the lit coach mirrored in it at night with real parallax, your own dark outline, dust film, wipe marks and rain. */
import * as THREE from 'three';
import type { CoachUniforms } from './coachMaterial';

export type GlassUniforms = ReturnType<typeof createGlassUniforms>;
export const createGlassUniforms = () => ({
  uReflect: { value: 1 }, uRain: { value: 0 }, uWetG: { value: 0 }, uFlow: { value: 0 }, uTimeG: { value: 0 }, uSpeed: { value: 0 }, uDust: { value: 0.55 }, uFilm: { value: new THREE.Color(0.2, 0.2, 0.2) }, uFilmSun: { value: new THREE.Color(0, 0, 0) }, uSunL: { value: new THREE.Vector3(0, 1, 0) },
  uSkyUp: { value: new THREE.Color() }, uSkyLow: { value: new THREE.Color() }, uHead: { value: new THREE.Vector3(0, -99, 0) }, uEyeL: { value: new THREE.Vector3() }, uDirt: { value: null as THREE.Texture | null },
});
const VERT = /* glsl */ `varying vec3 vL; varying vec3 vN; uniform mat4 uCoachInv; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vL = (uCoachInv * w).xyz; vN = mat3(uCoachInv) * mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FRAG = /* glsl */ `
varying vec3 vL; varying vec3 vN; uniform vec3 uCubePos, uCubeMin, uCubeMax, uFilm, uFilmSun, uSunL, uSkyUp, uSkyLow, uHead, uEyeL; uniform vec4 uWinA, uWinB; uniform float uReflect, uRain, uWetG, uFlow, uTimeG, uDust, uCubeMix, uSpeed; uniform samplerCube uCube; uniform sampler2D uDirt;
float h1(vec2 p){ p = fract(p * vec2(0.1031, 0.1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
vec3 mirror(vec3 p, vec3 r, float lod){ vec3 q = max((uCubeMax - p) / r, (uCubeMin - p) / r); float t = max(min(min(q.x, q.y), q.z), 0.0); return textureLod(uCube, p + r * t - uCubePos, lod).rgb; }
// one layer of drops: xy offset inside the drop, z coverage
vec3 drops(vec2 uv, float sc, float amt, float seed, float slide){ uv *= sc; vec2 id = floor(uv), f = fract(uv) - 0.5; float n = h1(id + seed), n2 = h1(id * 1.7 + seed + 9.1); float life = fract(n2 + uTimeG * 0.06 * slide); vec2 c = (vec2(n, n2) - 0.5) * 0.6; float r = (0.1 + 0.26 * n * n) * smoothstep(0.0, 0.1, life) * smoothstep(1.0, 0.8, life) * step(1.0 - amt, h1(id + seed + 3.3)); vec2 d = (f - c) * vec2(1.0, 0.86 + 0.3 * n2); float e = length(d) / max(r, 1e-3); return vec3(d / max(r, 1e-3), smoothstep(1.0, 0.82, e)); }
vec3 streak(vec2 uv, float seed){ // drops torn into diagonal runs by the wind of the moving train
  float a = clamp(uSpeed / 26.0, 0.0, 1.35); vec2 dir = normalize(vec2(-sin(a), -cos(a) - 0.04)), nrm = vec2(-dir.y, dir.x); float u = dot(uv, nrm) * 34.0, id = floor(u), k = h1(vec2(id, seed)); float v = dot(uv, dir) * 1.6 - uTimeG * (0.12 + 0.5 * k + uSpeed * 0.03) + k * 17.0; float cell = fract(v), on = step(0.55, h1(vec2(id, floor(v) + seed))); float x = fract(u) - 0.5 + 0.18 * sin(v * 9.0 + k * 30.0); float body = smoothstep(0.16, 0.05, abs(x)) * smoothstep(0.0, 0.7, cell) * smoothstep(1.0, 0.985, cell) * on; return vec3(x * 6.0, 0.0, body); }
void main(){
  vec3 V = normalize(vL - uEyeL), N = normalize(vN); if (dot(N, V) > 0.0) N = -N; float c = clamp(-dot(N, V), 0.0, 1.0); float bay = floor((vL.x - uWinA.x) / uWinA.y + 0.5); vec2 uv = vec2(vL.x - uWinA.x - bay * uWinA.y, vL.y - uWinB.x);
  vec3 col = vec3(0.0); float alpha = 0.0, F = 0.04 + 0.96 * pow(1.0 - c, 5.0), R = 2.0 * F / (1.0 + F);
  // dust film: thicker at the bottom and corners, wiped in the middle, lit by lamps and glowing against the sun
  vec4 d = texture2D(uDirt, uv * vec2(0.85, 0.85) + vec2(h1(vec2(bay, 3.0)), h1(vec2(bay, 7.0)))); vec2 e = 1.0 - smoothstep(vec2(0.0), vec2(0.16, 0.2), uWinA.zw - abs(uv)); float edge = max(e.x, e.y * (uv.y < 0.0 ? 1.3 : 0.6)); float film = (0.035 + 0.11 * d.r + 0.3 * edge * d.g + 0.10 * d.b) * uDust; film *= mix(1.0, 0.35, uWetG);
  float fwd = pow(max(dot(V, uSunL), 0.0), 7.0) * 2.4 + pow(max(dot(V, uSunL), 0.0), 60.0) * 6.0; col += film * (uFilm + uFilmSun * (0.07 + fwd * 0.5) * step(0.0, uSunL.z * sign(vL.z))); alpha += film * 0.8;
  // fingerprints: ridged ovals in clusters where people hold and wipe the pane, bright only against the light
  float pr = d.a * uDust * (1.0 - uWetG); col += pr * (uFilm * 0.10 + uFilmSun * (0.02 + fwd * 0.55) * step(0.0, uSunL.z * sign(vL.z))); alpha += pr * 0.05;
  // rain: beads of 1 to 4 mm, fewer once it has stopped
  float rain = clamp(uRain + uWetG * 0.2 * step(0.15, uWetG), 0.0, 1.0); vec3 rn = vec3(0.0);
  if (rain > 0.02) { vec3 a = drops(uv, 62.0, rain * 0.6, 1.0, 1.0), b = drops(uv + 0.37, 140.0, rain * 0.8, 5.0, 0.6), s = uRain > 0.02 ? streak(uv, bay) * vec3(1.0, 1.0, uRain) : vec3(0.0); rn = a.z > 0.01 ? a : b; if (s.z > rn.z) rn = s;
    // a drop is a tiny lens: the world upside down, sky at its foot, a dark upper rim and one spark
    float q = dot(rn.xy, rn.xy); vec3 lens = mix(uSkyLow * 0.5, uSkyLow * 1.05 + uSkyUp * 0.2, smoothstep(0.35, -0.75, rn.y)); lens *= 1.0 - 0.45 * smoothstep(0.45, 1.0, q); float hl = smoothstep(0.3, 0.0, length(rn.xy - vec2(-0.32, 0.42))); float k = rn.z * (0.1 + 0.4 * smoothstep(0.1, 0.95, q)); col = mix(col, lens + hl * (uSkyUp + uFilm) * 0.8, k); alpha = mix(alpha, 1.0, k * 0.8); N = normalize(N + vec3(rn.x, rn.y, 0.0) * rn.z * 0.35); }
  if (uCubeMix > 0.0) {
    N.xy += (d.rg - 0.5) * 0.006; vec3 r = reflect(V, N) + 1e-5; vec3 refl = mirror(vL, r, 1.2) * 0.62 + mirror(vL + vec3(0.0, 0.006, 0.0), r, 2.4) * 0.38;
    // your own outline: the reflected ray passes your head and shoulders
    vec3 toH = uHead - vL; float th = max(dot(toH, r), 0.0); vec3 q = vL + r * th - uHead; float head = length(q * vec3(1.0, 0.8, 1.0)), body = length(vec3(q.x, max(q.y + 0.34, 0.0), q.z) * vec3(0.55, 1.0, 1.0)); float who = max(1.0 - smoothstep(0.075, 0.125, head), 1.0 - smoothstep(0.1, 0.17, body)); who *= step(q.y, 0.2); refl = mix(refl, refl * 0.13 + uFilm * 0.012, who * 0.93);
    col += refl * R * uCubeMix * uReflect; alpha = max(alpha, R * 0.6); }
  gl_FragColor = vec4(col, alpha);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
/** Tileable dirt: R fine dust, G clumps and run marks, B finger smears, A fingerprints. */
function dirtTexture(): THREE.Texture {
  const n = 512, d = new Uint8Array(n * n * 4); const rnd = (x: number, y: number, p: number, s: number) => { x = ((x % p) + p) % p; y = ((y % p) + p) % p; let h = Math.imul(x + s * 131, 374761393) + Math.imul(y + s * 17, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const vn = (x: number, y: number, p: number, s: number) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return (rnd(i, j, p, s) * (1 - f) + rnd(i + 1, j, p, s) * f) * (1 - g) + (rnd(i, j + 1, p, s) * (1 - f) + rnd(i + 1, j + 1, p, s) * f) * g; };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n, v = y / n, k = (y * n + x) * 4; const big = vn(u * 5, v * 5, 5, 1) * 0.55 + vn(u * 13, v * 13, 13, 2) * 0.3 + vn(u * 41, v * 41, 41, 3) * 0.15, fine = rnd(x, y, n, 4); const run = Math.pow(vn(u * 60, v * 3, 60, 5) * 0.7 + vn(u * 23, v * 2, 23, 6) * 0.3, 2.2); const ang = u * 7 + v * 3 + vn(u * 3, v * 3, 3, 7) * 2; const wipe = Math.pow(0.5 + 0.5 * Math.sin(ang * 6.283 + vn(u * 90, v * 6, 90, 8) * 2.5), 3) * Math.max(0, vn(u * 4, v * 4, 4, 9) - 0.45) * 2;
    d[k] = 255 * Math.min(1, big * big * 1.3 + (fine > 0.985 ? 0.5 : 0)); d[k + 1] = 255 * Math.min(1, big * 0.6 + run * 0.9); d[k + 2] = 255 * Math.min(1, wipe); d[k + 3] = 0; }
  // fingerprints: 16 x 21 mm ovals of ridges; the sheet covers 1.18 m
  const px = n / 1.18; for (let c = 0; c < 9; c++) { const cx = rnd(c, 1, n, 21) * n, cy = rnd(c, 2, n, 21) * n, turn = rnd(c, 3, n, 21) * 1.4 - 0.7, fingers = 1 + Math.floor(rnd(c, 4, n, 21) * 4); for (let f = 0; f < fingers; f++) { const fx = cx + (f - 1.5) * 0.021 * px, fy = cy + Math.abs(f - 1.4) * 0.007 * px, w = 0.0075 * px, h = 0.0105 * px, g = 0.45 + 0.55 * rnd(c, f + 9, n, 21); for (let y = -h; y <= h; y++) for (let x = -w; x <= w; x++) { const u = (x * Math.cos(turn) + y * Math.sin(turn)) / w, v = (y * Math.cos(turn) - x * Math.sin(turn)) / h, q = u * u + v * v; if (q > 1) continue; const ridge = 0.55 + 0.45 * Math.sin(Math.hypot(u * w, (v - 0.25) * h) * 2.4), k = (((Math.round(fy + y) + n) % n) * n + ((Math.round(fx + x) + n) % n)) * 4 + 3; d[k] = Math.max(d[k], 255 * g * ridge * Math.sqrt(1 - q)); } } }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export function createGlassMaterial(c: CoachUniforms, g: GlassUniforms): THREE.ShaderMaterial {
  g.uDirt.value ??= dirtTexture();
  return new THREE.ShaderMaterial({ name: 'COACH_GLASS', uniforms: { ...c, ...g } as never, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
}
/** Takes a small picture of the lit coach around the seat for reflections. Uses the lowest LOD, only when lamps or seats change. */
export class ReflectionProbe {
  private rt: THREE.WebGLCubeRenderTarget; private cam: THREE.CubeCamera; private scene = new THREE.Scene();
  constructor(size: number) { this.rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cam = new THREE.CubeCamera(0.12, 30, this.rt); this.scene.add(this.cam); }
  capture(r: THREE.WebGLRenderer, proxy: THREE.Object3D, c: CoachUniforms, at: THREE.Vector3, env: THREE.Texture | null, envIntensity: number, outside: THREE.Color) {
    const tone = r.toneMapping, inv = c.uCoachInv.value.clone(), v2c = c.uV2C.value.clone(), mix = c.uCubeMix.value; r.toneMapping = THREE.NoToneMapping; c.uCube.value = null; c.uCubeMix.value = 0; c.uCoachInv.value.identity();
    this.scene.environment = env; this.scene.environmentIntensity = envIntensity; this.scene.background = outside; const parent = proxy.parent; this.scene.add(proxy); proxy.visible = true; this.cam.position.copy(at);
    proxy.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) m.onBeforeRender = (_r, _s, cam) => { c.uV2C.value.setFromMatrix4(cam.matrixWorld); }; });
    try { this.cam.update(r, this.scene); } finally { proxy.visible = false; if (parent) parent.add(proxy); else this.scene.remove(proxy); r.toneMapping = tone; c.uCoachInv.value.copy(inv); c.uV2C.value.copy(v2c); c.uCube.value = this.rt.texture; c.uCubeMix.value = mix || 1; }
  }
  dispose() { this.rt.dispose(); }
}
