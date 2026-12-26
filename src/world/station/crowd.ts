import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { AssetHandle, Ctx } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';
import { turn } from '../../assets/turn';
import { Batch, BATCH_GLSL } from './batch';
import type { Placed, PoolGroup } from './pool';

/** Views round the body kept for the far copies, and the size of one picture. */
const VIEWS = 4, CW = 64, CH = 128, COLS = 16;
interface Kind { name: string; near: number; mid: number; row: number; /** world height and half width one far picture covers */ h: number; w: number; ground: boolean }

/**
 * People, dogs and birds. Everyone near is one draw call: cloth prints and the colour palette sit in one array texture. Everyone far is another:
 * upright cards with a picture of the same model from the nearest of four sides, lit like the rest. A third puts soft shade under their feet.
 */
export class Crowd {
  private kinds = new Map<string, Kind>(); private body: Batch | null = null; private cards: THREE.InstancedMesh | null = null; private feet: THREE.InstancedMesh; private atlas: THREE.WebGLRenderTarget | null = null; private cloth: THREE.DataArrayTexture | null = null; private aInfo!: THREE.InstancedBufferAttribute; private aLight!: THREE.InstancedBufferAttribute;
  private mats: THREE.Material[] = []; private lastGeo: { k: Kind; g: THREE.BufferGeometry }[] = []; tris = 0; private readonly cap = 700;
  constructor(private ctx: Ctx, private root: THREE.Object3D) { this.feet = this.shade(); }
  has(n: string) { return this.kinds.has(n); }
  /** Build from the loaded models. Call once, when all of them are here. */
  async build(list: Map<string, AssetHandle>): Promise<void> {
    if (this.body || !list.size) return; const layers = new Map<string, number>(), pics: { img: CanvasImageSource; paint: boolean }[] = [], layerOf = (m: THREE.MeshStandardMaterial) => { const key = m.name; let l = layers.get(key); if (l === undefined) { l = pics.length; layers.set(key, l); pics.push({ img: (m.map?.image ?? blank(m.color)) as CanvasImageSource, paint: m.name === 'life_paint' }); } return l; };
    // The palette must be layer 0: the shader reads it without filtering.
    for (const h of list.values()) h.lods[0].traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.name === 'life_paint') layerOf(m); });
    const flat = (root: THREE.Object3D, name: string): THREE.BufferGeometry | null => { const l: THREE.BufferGeometry[] = []; root.updateMatrixWorld(true); root.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; const s = me.geometry, n = s.getAttribute('position').count, g = new THREE.BufferGeometry(), m = me.material as THREE.MeshStandardMaterial; for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2], ['color', 4]] as const) { const a = s.getAttribute(k), f = new Float32Array(n * w); for (let i = 0; i < n; i++) for (let j = 0; j < w; j++) f[i * w + j] = a && j < a.itemSize ? a.getComponent(i, j) : k === 'color' && j === 3 ? 1 : 0; g.setAttribute(k, new THREE.BufferAttribute(f, w)); } g.setIndex(s.index ? new THREE.BufferAttribute(new Uint32Array(s.index.array), 1) : new THREE.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); g.applyMatrix4(me.matrixWorld);
        const L = layerOf(m), fixed = /news|^hide|^crow|^pigeon/.test(m.name) ? 1 : 0, y = new Float32Array(n * 2).map((_, i) => (i % 2 ? fixed : L)); g.setAttribute('aLayer', new THREE.BufferAttribute(y, 2)); l.push(g); }); if (!l.length) return null; const g = l.length > 1 ? mergeGeometries(l)! : l[0]; limbs(g, name); return g; };
    const near: [string, THREE.BufferGeometry, THREE.BufferGeometry][] = []; for (const [n, h] of list) { await turn(); const a = flat(h.lods[0], n), b = h.lods.length > 1 ? flat(h.lods[h.lods.length - 1], n) : a; if (a && b) near.push([n, a, b]); }
    await turn(); if (this.gone) return; this.cloth = arrayOf(pics); this.root.userData.cloth = this.cloth.image.data; { const t = this.cloth; t.onUpdate = () => { delete this.root.userData.cloth; (t.image as { data: unknown }).data = null; (t as unknown as { onUpdate: null }).onUpdate = null; }; } /* 5 MB that nobody reads again */ const mat = this.material(); this.mats.push(mat); const body = (this.body = new Batch('people', mat, this.root, this.ctx.quality.shadows)); let row = 0;
    for (const [name, a, b] of near) { b.computeBoundingBox(); const q = b.boundingBox!, w = Math.max(Math.hypot(q.max.x, q.max.z), Math.hypot(q.min.x, q.min.z), Math.hypot(q.max.x, q.min.z), Math.hypot(q.min.x, q.max.z)) + 0.02, h = Math.max(q.max.y + 0.03, w * 4), k: Kind = { name, near: body.shape(a), mid: body.shape(b), row: row++, h, w: h / 4, ground: q.max.y < 0.5 }; this.kinds.set(name, k); this.lastGeo.push({ k, g: b }); }
    this.bakeCards(); this.makeCards();
  }
  private material(): THREE.Material {
    const m = new THREE.MeshStandardMaterial({ name: 'stn_people', roughness: 0.82, metalness: 0 }), u = this.ctx.uniforms, cloth = this.cloth; patchBaked(m, u, { baked: true }); const prev = m.onBeforeCompile.bind(m), pk = m.customProgramCacheKey();
    m.onBeforeCompile = (s, r) => { prev(s, r); s.uniforms.uCloth = { value: cloth }; s.uniforms.uStnLamp = u.uLamp; s.uniforms.uT = u.uTime;
      s.vertexShader = s.vertexShader.replace('#include <batching_vertex>', BATCH_GLSL).replace('#include <color_vertex>', '').replace('#include <common>', '#include <common>\nattribute vec2 aLayer; attribute float aSwing; uniform float uT; varying vec4 vIL; varying vec3 vU; varying vec2 vWho;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
        vIL = iLight; vU = vec3(uv, aLayer.x); vWho = vec2(iBend.y, aLayer.y); float ph = iBend.y * 43.0;
        if (aSwing > 5.0) { float w = aSwing - 10.0, a = sin(uT * 5.2 + ph) * 0.42 * smoothstep(-0.2, 0.3, sin(uT * 0.7 + ph)); transformed.z += a * w * 0.42; transformed.y -= a * a * w * 0.12; }
        else if (iBend.x != 0.0) { transformed.x += aSwing * (cos(iBend.x) - 1.0); transformed.y += abs(aSwing) * 0.22 * max(0.0, sin(iBend.x) * sign(aSwing)); }
        { float y = max(0.0, transformed.y - 0.25), b = 0.006 * sin(uT * 0.9 + ph) + 0.004 * sin(uT * 0.53 + ph * 1.7); transformed.z += b * y * y; transformed.x += 0.7 * b * y * y * sin(ph); transformed.y += 0.0025 * sin(uT * 1.9 + ph) * step(1.0, transformed.y); }`);
      s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <common>', `#include <common>\nuniform mediump sampler2DArray uCloth; uniform float uStnLamp; varying vec4 vIL; varying vec3 vU; varying vec2 vWho;\n${HUE}`)
        .replace('#include <map_fragment>', `{ bool pal = vU.z < 0.5; vec4 c = pal ? textureLod(uCloth, vU, 0.0) : texture(uCloth, vU); diffuseColor.rgb = c.rgb; if (vWho.y < 0.5 && (!pal || vU.y < 0.5)) diffuseColor.rgb = dye(diffuseColor.rgb, vWho.x); }`)
        .replace('* 4.0 * uBakeLamp;', '* 4.0 * uBakeLamp * vIL.rgb * 0.5;').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LAMP}`); };
    m.customProgramCacheKey = () => pk + ':crowd2'; return m;
  }
  /** Photograph every model from four sides into one picture sheet: colour in rgb, cloth flag in alpha. */
  private bakeCards() {
    const r = this.ctx.renderer, rows = Math.ceil((this.lastGeo.length * VIEWS) / COLS), W = COLS * CW, H = rows * CH, rt = (this.atlas = new THREE.WebGLRenderTarget(W, H, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true })); rt.texture.anisotropy = 2;
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, glslVersion: THREE.GLSL3, uniforms: { uCloth: { value: this.cloth } }, vertexShader: 'in vec2 aLayer; out vec3 vU; out vec3 vN; out float vF; out float vY; out float vA; void main(){ vU = vec3(uv, aLayer.x); vF = aLayer.y; vN = normalMatrix * normal; vA = color.a; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }', fragmentShader: 'precision highp float; precision mediump sampler2DArray; uniform sampler2DArray uCloth; in vec3 vU; in vec3 vN; in float vF; in float vA; out vec4 o; void main(){ bool pal = vU.z < 0.5; vec3 c = (pal ? textureLod(uCloth, vU, 0.0) : texture(uCloth, vU)).rgb; vec3 n = normalize(vN); if (n.z < 0.0) n = -n; c *= (0.55 + 0.45 * n.z) * (0.72 + 0.28 * n.y) * mix(0.75, 1.0, vA) * 1.18; o = vec4(pow(c, vec3(1.0/2.2)), (vF < 0.5 && (!pal || vU.y < 0.5)) ? 1.0 : 0.7); }', vertexColors: true });
    const cam = new THREE.OrthographicCamera(-1, 1, 1, 0, 0.1, 20), sc = new THREE.Scene(), me = new THREE.Mesh(this.lastGeo[0].g, m), old = r.getRenderTarget(), cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), ac = r.autoClear, vp = new THREE.Vector4(); r.getViewport(vp); me.frustumCulled = false; sc.add(me); sc.matrixWorldAutoUpdate = true; r.setRenderTarget(rt); r.setClearColor(0x5a4a40, 0); r.clear(); r.autoClear = false; const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    this.lastGeo.forEach(({ k, g }) => { me.geometry = g; for (let v = 0; v < VIEWS; v++) { const i = k.row * VIEWS + v, a = (v / VIEWS) * Math.PI * 2; cam.left = -k.w; cam.right = k.w; cam.top = k.h; cam.bottom = 0; cam.position.set(Math.cos(a) * 8, 0, Math.sin(a) * 8); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); rt.viewport.set((i % COLS) * CW + 1, Math.floor(i / COLS) * CH + 1, CW - 2, CH - 2); r.setRenderTarget(rt); r.render(sc, cam); } });
    rt.viewport.set(0, 0, W, H); r.setRenderTarget(old); r.setViewport(vp); r.setClearColor(cc, ca); r.autoClear = ac; r.shadowMap.autoUpdate = sh; m.dispose(); this.lastGeo.length = 0;
  }
  private makeCards() {
    const g = new THREE.PlaneGeometry(2, 1).translate(0, 0.5, 0), n = this.cap; g.setAttribute('aInfo', (this.aInfo = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4))); g.setAttribute('aLight', (this.aLight = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4))); const at = this.atlas!, m = new THREE.MeshStandardMaterial({ name: 'stn_people_far', roughness: 0.9, metalness: 0, map: at.texture, alphaTest: 0.36 }), u = this.ctx.uniforms, size = new THREE.Vector4(1 / COLS, CH / at.height, CW / at.width, 0);
    m.onBeforeCompile = (s) => { s.uniforms.uStnLamp = u.uLamp; s.uniforms.uCell = { value: size };
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aInfo; attribute vec4 aLight; uniform vec4 uCell; varying vec4 vIL; varying vec2 vC; varying float vHue; vec3 gN;')
        .replace('#include <beginnormal_vertex>', `vec3 at = instanceMatrix[3].xyz, fwd = normalize(instanceMatrix[0].xyz); vec3 cp = (inverse(modelMatrix) * vec4(cameraPosition, 1.0)).xyz; vec3 to = cp - at; to.y = 0.0; to = normalize(to + vec3(1e-4)); vec3 side = vec3(to.z, 0.0, -to.x);
          float an = atan(dot(normalize(instanceMatrix[2].xyz), to), dot(fwd, to)) / 6.2831853 * ${VIEWS}.0; float v = mod(floor(an + 0.5), ${VIEWS}.0); vec3 objectNormal = normalize(to * 0.8 + side * position.x * 0.75 + vec3(0.0, 0.35, 0.0)); vec3 objectTangent = side;`)
        .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * objectNormal;')
        .replace('#include <begin_vertex>', `vec3 transformed = at + side * position.x * aInfo.y + vec3(0.0, position.y * aInfo.z, 0.0); float id = aInfo.x * ${VIEWS}.0 + v; vec2 cell = vec2(mod(id, ${COLS}.0), floor(id / ${COLS}.0)); vC = (cell + vec2(position.x * 0.484 + 0.5, position.y * 0.984 + 0.008)) * uCell.xy; vIL = aLight; vHue = aInfo.w;`)
        .replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0); gl_Position = projectionMatrix * mvPosition;').replace('#include <worldpos_vertex>', '#if defined(USE_ENVMAP) || defined(DISTANCE) || defined(USE_SHADOWMAP) || defined(USE_TRANSMISSION) || NUM_SPOT_LIGHT_COORDS > 0\nvec4 worldPosition = modelMatrix * vec4(transformed, 1.0);\n#endif');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vIL; varying vec2 vC; varying float vHue; uniform float uStnLamp;\n${HUE}`).replace('#include <map_fragment>', '{ vec4 c = texture2D(map, vC); diffuseColor.a = c.a; vec3 q = pow(c.rgb / 1.0, vec3(2.2)); diffuseColor.rgb = c.a > 0.86 ? dye(q, vHue) : q; }').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LAMP}`); };
    const me = (this.cards = new THREE.InstancedMesh(g, m, n)); me.instanceMatrix.setUsage(THREE.DynamicDrawUsage); me.frustumCulled = false; me.castShadow = false; me.receiveShadow = true; me.count = 0; me.visible = false; me.userData.key = 'people far'; this.mats.push(m); this.root.add(me);
  }
  private shade(): THREE.InstancedMesh {
    const g = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, vertexShader: 'varying vec2 vQ; void main(){ vQ = uv*2.0-1.0; gl_Position = projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 vQ; void main(){ float r = dot(vQ,vQ); if (r>1.0) discard; float a = (1.0-r); gl_FragColor = vec4(0.015,0.013,0.012, a*a*0.62); }' }); this.mats.push(m);
    const me = new THREE.InstancedMesh(g, m, this.cap); me.instanceMatrix.setUsage(THREE.DynamicDrawUsage); me.frustumCulled = false; me.count = 0; me.visible = false; me.renderOrder = 1; me.userData.key = 'people shade'; this.root.add(me); return me;
  }
  /** near, mid: metres to which the full and the light model are drawn; far: to where the pictures go. */
  fill(groups: PoolGroup[], anchor: { x: number; y: number; z: number }, cam: THREE.Vector3, planes: THREE.Plane[], q: { near: number; mid: number; far: number; keep: number; maxNear: number }, time: number) {
    const B = this.body, C = this.cards; if (!B || !C) return; B.begin(); let n = 0, f = 0, close = 0; const cm = C.instanceMatrix.array as Float32Array, ci = this.aInfo.array as Float32Array, cl = this.aLight.array as Float32Array, fm = this.feet.instanceMatrix.array as Float32Array;
    for (const g of groups) { const ox = g.x - anchor.x, oy = g.y - anchor.y, oz = g.z - anchor.z; for (const [name, list] of g.list) { const k = this.kinds.get(name); if (!k) continue;
      for (const p of list) { if (p.r > q.keep) continue; const x0 = p.x + ox - cam.x, z0 = p.z + oz - cam.z; if (x0 * x0 + z0 * z0 > (q.far + 60) ** 2) continue; if (p.move && !p.move(p, time)) continue; const x = p.x + ox, y = p.y + oy, z = p.z + oz, dist = Math.hypot(x - cam.x, y - cam.y, z - cam.z); if (dist > q.far) continue; let ok = true; for (const e of planes) if (e.normal.x * x + e.normal.y * (y + 0.8) + e.normal.z * z + e.constant < -1.6) { ok = false; break; } if (!ok) continue;
        const s = p.m[5]; if (dist < q.mid && close < q.maxNear) { B.add(dist < q.near ? k.near : k.mid, p, x, y, z); close++; } else if (n < this.cap) { const o = n * 16; for (let j = 0; j < 12; j++) cm[o + j] = p.m[j]; cm[o + 12] = x; cm[o + 13] = y; cm[o + 14] = z; cm[o + 15] = 1; const i = n * 4; ci[i] = k.row; ci[i + 1] = k.w * s; ci[i + 2] = k.h * s; ci[i + 3] = p.bd; cl[i] = p.l0; cl[i + 1] = p.l1; cl[i + 2] = p.l2; cl[i + 3] = p.l3; n++; }
        if (dist < 70 && !k.ground && f < this.cap) { const o = f * 16, w = /family|floor|squat|sit_b/.test(name) ? 1.15 : /crow|pigeon/.test(name) ? 0.22 : /dog/.test(name) ? 0.8 : 0.74; fm.fill(0, o, o + 16); fm[o] = w * s; fm[o + 5] = 1; fm[o + 10] = w * s; fm[o + 12] = x; fm[o + 13] = y - (p.lift ?? 0) + 0.012; fm[o + 14] = z; fm[o + 15] = 1; f++; } } } }
    B.end(); C.count = n; C.visible = n > 0; this.feet.count = f; this.feet.visible = f > 0; for (const [a, c] of [[C.instanceMatrix, n], [this.aInfo, n], [this.aLight, n], [this.feet.instanceMatrix, f]] as const) if (c) { a.clearUpdateRanges(); a.addUpdateRange(0, c * a.itemSize); a.needsUpdate = true; } this.tris = B.tris + n * 2 + f * 2;
  }
  private gone = false;
  dispose() { this.gone = true; this.body?.dispose(); this.cards?.removeFromParent(); this.cards?.dispose(); this.feet.removeFromParent(); this.feet.dispose(); this.atlas?.dispose(); this.cloth?.dispose(); for (const m of this.mats) m.dispose(); this.body = this.cards = null; this.kinds.clear(); }
}

/** Every person's clothes take their own hue and depth; greys and whites stay as they are because turning them changes nothing. */
const HUE = 'vec3 dye(vec3 r, float h) { float a = h * 6.2832, c = cos(a); vec3 k = vec3(0.57735); r = r * c + cross(k, r) * sin(a) + k * dot(k, r) * (1.0 - c); float g = dot(r, vec3(0.3,0.6,0.1)); return clamp(mix(vec3(g), r, 0.62 + 0.4 * fract(h * 5.7)), 0.012, 0.86) * mix(0.55, 1.18, fract(h * 7.3)); }';
const LAMP = '{ vec3 wn = inverseTransformDirection(normal, viewMatrix); float w = 0.30 + 0.70 * smoothstep(-0.9, 0.9, wn.y + 0.3 * dot(normal, normalize(vViewPosition))); reflectedLight.indirectDiffuse *= vIL.a; reflectedLight.indirectSpecular *= mix(vIL.a, 1.0, 0.2); reflectedLight.indirectDiffuse += vIL.rgb * uStnLamp * w * 0.42 * diffuseColor.rgb; }';
function blank(c: THREE.Color): HTMLCanvasElement { const q = document.createElement('canvas'); q.width = q.height = 4; const g = q.getContext('2d')!; g.fillStyle = `#${c.getHexString()}`; g.fillRect(0, 0, 4, 4); return q; }
/** All prints in one array texture. The palette comes first and is never filtered between its cells. */
function arrayOf(pics: { img: CanvasImageSource; paint: boolean }[]): THREE.DataArrayTexture {
  const N = 256, d = new Uint8Array(N * N * 4 * pics.length), c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d', { willReadFrequently: true })!; g.imageSmoothingQuality = 'high'; pics.forEach((p, i) => { g.clearRect(0, 0, N, N); g.drawImage(p.img, 0, 0, N, N); d.set(g.getImageData(0, 0, N, N).data, i * N * N * 4); });
  const t = new THREE.DataArrayTexture(d, N, N, pics.length); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t;
}
/** Find where the feet and hands of a mid-stride pose are, and give every limb vertex its share of that offset. A waving arm gets its own mark. */
function limbs(g: THREE.BufferGeometry, name: string) {
  const p = g.getAttribute('position'), a = new Float32Array(p.count); g.setAttribute('aSwing', new THREE.BufferAttribute(a, 1));
  if (name === 'person_wave') { for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = Math.abs(p.getZ(i)); if (y > 1.38 && z > 0.19) a[i] = 10 + Math.min(1, ((y - 1.38) / 0.5) * Math.min(1, (z - 0.19) / 0.08)); } return; } if (!/_(walk|vendor|porter$)/.test(name)) return;
  const HIP = 0.92, SH = 1.38, mean = (y0: number, y1: number, z0: number, sg: number) => { let x = 0, n = 0; for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = p.getZ(i) * sg; if (y > y0 && y < y1 && z > z0 && z < 0.45) { x += p.getX(i); n++; } } return n ? x / n : 0; };
  const fl = mean(-0.05, 0.12, 0.0, 1) - 0.04, fr = mean(-0.05, 0.12, 0.0, -1) - 0.04, hl = mean(0.68, 0.95, 0.17, 1), hr = mean(0.68, 0.95, 0.17, -1);
  for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = p.getZ(i), s = Math.min(1, Math.abs(z) / 0.05); if (y < HIP && Math.abs(z) < 0.21 && p.getX(i) > -0.5) a[i] = (z > 0 ? fl : fr) * s * Math.min(1, (HIP - y) / HIP); if (y > 0.62 && y < SH && Math.abs(z) > 0.18 && Math.abs(z) < 0.32) a[i] = 0.5 * (z > 0 ? hl : hr) * Math.min(1, (SH - y) / (SH - 0.8)) * Math.min(1, (Math.abs(z) - 0.18) / 0.05); }
}
