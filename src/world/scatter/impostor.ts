import * as THREE from 'three';
import type { PlantModel } from './models';

/** Photographs every tree model from two sides at two heights into one atlas, so thousands of far trees are a single draw of quads. */
export interface Atlas { albedo: THREE.Texture; normal: THREE.Texture; cols: number; /** per column: capture radius and centre height, model metres */ frame: Float32Array; dispose(): void }
const VIEWS = [[0, 0.07], [1.35, 0.07], [0, 0.61], [1.35, 0.61]];
const SHOT_V = 'in vec3 position; in vec3 normal; in vec2 uv; in float skyVis; uniform mat4 projectionMatrix, viewMatrix; uniform float uH; uniform float uLeaf; out vec2 vU; out vec3 vN; out float vS; void main(){ vU = uv; vec3 b = normalize(vec3(position.x, (position.y - uH) * 1.1 + 0.1, position.z) + 0.001); vN = mat3(viewMatrix) * mix(normal, b, 0.55 * uLeaf); vS = skyVis; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }';
const SHOT_F = 'precision highp float; in vec2 vU; in vec3 vN; in float vS; uniform sampler2D map; uniform float uHasMap, uCut, uLeaf, uMode; uniform vec3 uColor; out vec4 o; void main(){ vec4 c = vec4(uColor, 1.0); if (uHasMap > 0.5) { vec4 t = texture(map, vU); c.rgb *= t.rgb; if (t.a < uCut) discard; } vec3 n = normalize(vN); if (uLeaf < 0.5 && !gl_FrontFacing) n = -n; o = uMode < 0.5 ? vec4(sqrt(c.rgb), 1.0) : vec4(n * 0.5 + 0.5, 1.0); if (uMode > 1.5) o = vec4(vec3(vS), 1.0); }';
/** Shrinks the big shot into its tile and bleeds leaf colour outward so mip-maps have no dark fringe. */
const BLIT_F = 'precision highp float; in vec2 vU; uniform sampler2D a; uniform sampler2D b; uniform float uTwo; out vec4 o; vec4 grab(sampler2D t){ vec4 c = vec4(0.0); for (int l = 2; l < 10; l++) { c = textureLod(t, vU, float(l)); if (c.a > 0.02) break; } return vec4(c.rgb / max(c.a, 0.001), textureLod(t, vU, 2.0).a); } void main(){ o = grab(a); if (uTwo > 0.5) o.a = grab(b).r; }';

export function bakeAtlas(renderer: THREE.WebGLRenderer, models: PlantModel[], tile: number): Atlas {
  const cols = Math.max(1, models.length), rt = () => new THREE.WebGLRenderTarget(cols * tile, VIEWS.length * tile, { generateMipmaps: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 2, depthBuffer: false }), albedo = rt(), normal = rt(), frame = new Float32Array(cols * 2);
  const big = () => new THREE.WebGLRenderTarget(tile * 4, tile * 4, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), shot = [big(), big()], scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 200), quadScene = new THREE.Scene();
  const blit = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'in vec3 position; out vec2 vU; void main(){ vU = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: BLIT_F, uniforms: { a: { value: null }, b: { value: null }, uTwo: { value: 0 } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending }), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), blit); quad.frustumCulled = false; quadScene.add(quad);
  const oldRT = renderer.getRenderTarget(), oldColor = renderer.getClearColor(new THREE.Color()), oldAlpha = renderer.getClearAlpha(), oldAuto = renderer.autoClear; renderer.autoClear = true; renderer.setClearColor(0x000000, 0); const trash: THREE.Material[] = [];
  models.forEach((m, c) => {
    const lod = m.lods[Math.min(1, m.lods.length - 1)], R = Math.hypot(m.height / 2, m.radius) * 1.02, mid = m.height / 2; frame[c * 2] = R; frame[c * 2 + 1] = mid; scene.clear(); const ms: THREE.RawShaderMaterial[] = [];
    for (const p of lod) { const s = p.material, mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: SHOT_V, fragmentShader: SHOT_F, side: THREE.DoubleSide, uniforms: { map: { value: s.map }, uHasMap: { value: s.map ? 1 : 0 }, uCut: { value: s.alphaTest || 0 }, uColor: { value: s.color }, uH: { value: m.crown }, uLeaf: { value: p.leaf ? 1 : 0 }, uMode: { value: 0 } } }), mesh = new THREE.Mesh(p.geometry, mat); mesh.frustumCulled = false; scene.add(mesh); ms.push(mat); trash.push(mat); }
    cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.updateProjectionMatrix();
    VIEWS.forEach(([az, el], row) => {
      cam.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(100).add(new THREE.Vector3(0, mid, 0)); cam.lookAt(0, mid, 0); cam.updateMatrixWorld();
      const put = (target: THREE.WebGLRenderTarget, two: number) => { blit.uniforms.a.value = shot[0].texture; blit.uniforms.b.value = shot[1].texture; blit.uniforms.uTwo.value = two; target.viewport.set(c * tile, row * tile, tile, tile); target.scissor.copy(target.viewport); target.scissorTest = true; target.texture.generateMipmaps = c === cols - 1 && row === VIEWS.length - 1; renderer.autoClear = false; renderer.setRenderTarget(target); renderer.render(quadScene, cam); renderer.autoClear = true; };
      const take = (t: number, mode: number) => { ms.forEach((x) => (x.uniforms.uMode.value = mode)); renderer.setRenderTarget(shot[t]); renderer.render(scene, cam); }; take(0, 0); put(albedo, 0); take(0, 1); take(1, 2); put(normal, 1);
    });
  });
  for (const t of [albedo, normal]) { t.scissorTest = false; t.viewport.set(0, 0, t.width, t.height); }
  renderer.setRenderTarget(oldRT); renderer.setClearColor(oldColor, oldAlpha); renderer.autoClear = oldAuto; shot.forEach((s) => s.dispose()); trash.forEach((t) => t.dispose()); blit.dispose(); quad.geometry.dispose();
  return { albedo: albedo.texture, normal: normal.texture, cols, frame, dispose() { albedo.dispose(); normal.dispose(); } };
}
