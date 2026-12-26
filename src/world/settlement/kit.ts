/**
 * Turns the prop kits into something a phone can draw by the thousand: every part becomes one geometry with one shared material, so a
 * whole town is a single multi-draw call. Tiling sets and atlases live as layers of one texture array; colour, roughness, baked lamp
 * light and lamp strength live in the vertices. Two coarser LODs are made here from the kit's last LOD.
 */
import * as THREE from 'three';
import { MeshoptSimplifier } from 'meshoptimizer';
import type { Ctx } from '../../core/contracts'; import { BlockStack, packs } from '../../assets/pictures'; import { letGo } from '../../assets/lean';

export interface PartLods { ids: number[]; tris: number[]; box: THREE.Box3; radius: number; height: number }
const ATTR: [string, number, 'f' | 'u' | 'i'][] = [['position', 3, 'f'], ['normal', 4, 'i'], ['aUv', 2, 'f'], ['aTint', 4, 'u'], ['aSurf', 4, 'u'], ['aLamp', 4, 'u']];
const LAYERS_PHONE = 40, LAYERS_FULL = 64;
/** Sets that read as one colour on parts this small; they would only fill the texture array. */
const FLAT = new Set(['aluminium', 'steel_worn', 'painted_metal', 'granite', 'bark_tree', 'paddy_mud']), means = new WeakMap<object, THREE.Color>();
function mean(img: ImageBitmap): THREE.Color { let c = means.get(img); if (!c) { const d = reader(img).d; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 16) { r += lin(d[i] / 255); g += lin(d[i + 1] / 255); b += lin(d[i + 2] / 255); } const n = d.length / 16; c = new THREE.Color(r / n, g / n, b / n); means.set(img, c); } return c; }

/** Texture array shared by all batches of this system. */
export class Layers {
  private readonly max: number;
  readonly tex: THREE.DataArrayTexture | THREE.CompressedArrayTexture; private stack: BlockStack | null = null; private map = new Map<string, number>(); private n = 1; private cv: OffscreenCanvas; private g: OffscreenCanvasRenderingContext2D;
  constructor(readonly size: number, aniso: number, /** phones: keep the pictures as the graphics chip's own blocks, a quarter of the memory and none on this side */ blocks?: THREE.WebGLRenderer, /** high and ultra bring more kits */ roomy = false) {
    const LAYERS = (this.max = roomy ? LAYERS_FULL : LAYERS_PHONE); this.cv = new OffscreenCanvas(size, size); this.g = this.cv.getContext('2d', { willReadFrequently: true })!; if (blocks && packs(blocks)) { this.stack = new BlockStack(size, LAYERS, true, aniso); this.tex = this.stack.tex; this.stack.plain(0, 255, 255, 255, 255); return; }
    const d = new Uint8Array(size * size * 4 * LAYERS); d.fill(255, 0, size * size * 4); const t = (this.tex = new THREE.DataArrayTexture(d, size, size, LAYERS)); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.addLayerUpdate(0); t.needsUpdate = true;
  }
  /** Layer for an image; 0 (plain white) when the array is full or the image is missing. */
  of(key: string, img: CanvasImageSource | null | undefined, mask?: CanvasImageSource, cut = false): number {
    const had = this.map.get(key); if (had !== undefined) return had; if (!img || this.n >= this.max) { if (img) console.warn('[settlement] texture array full', key); return 0; } const S = this.size, l = this.n++; this.g.globalCompositeOperation = 'copy'; this.g.drawImage(img, 0, 0, S, S); const p = this.g.getImageData(0, 0, S, S).data;
    if (mask) { this.g.drawImage(mask, 0, 0, S, S); const q = this.g.getImageData(0, 0, S, S).data; for (let i = 0; i < p.length; i += 4) p[i + 3] = q[i]; } else if (!cut) for (let i = 3; i < p.length; i += 4) p[i] = 255;
    else { const m = [0, 0, 0, 1]; for (let i = 0; i < p.length; i += 4) if (p[i + 3] > 128) { m[0] += p[i]; m[1] += p[i + 1]; m[2] += p[i + 2]; m[3]++; } for (let i = 0; i < p.length; i += 4) if (p[i + 3] < 24) for (let j = 0; j < 3; j++) p[i + j] = m[j] / m[3]; }
    this.map.set(key, l); if (this.stack) { void this.stack.set(l, p as Uint8ClampedArray, cut || mask ? 'numbers' : 'colour').catch(() => {}); return l; } ((this.tex.image as { data: Uint8Array }).data).set(p, l * S * S * 4); this.tex.addLayerUpdate(l); this.tex.needsUpdate = true; return l;
  }
}
/** Small readable copy of an image, to turn a texture into vertex colours. */
const readers = new WeakMap<object, { w: number; h: number; d: Uint8ClampedArray }>();
function reader(img: ImageBitmap) { let r = readers.get(img); if (!r) { const w = Math.min(128, img.width), h = Math.min(128, img.height), c = new OffscreenCanvas(w, h), g = c.getContext('2d', { willReadFrequently: true })!; // kept on the CPU: a read-back from the GPU stalls the ride
    g.drawImage(img, 0, 0, w, h); r = { w, h, d: g.getImageData(0, 0, w, h).data }; readers.set(img, r); } return r; }

const lin = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const u8 = (v: number) => Math.max(0, Math.min(255, Math.round(v * 255)));
/** aSurf.w: what kind of lamp a face is. */
const EMIT = { none: 0, bulb: 60, window: 120, always: 180, beacon: 230 } as const;

export function flatten(root: THREE.Object3D, node: string, layers: Layers, skip?: (o: THREE.Object3D) => boolean, sample = false): THREE.BufferGeometry | null {
  const top = root.getObjectByName(node); if (!top) return null; root.updateMatrixWorld(true); const shift = new THREE.Matrix4().makeTranslation(-(top.position.x), -(top.position.y), -(top.position.z)); if ((top as THREE.Mesh).isMesh) shift.identity();
  const P: number[] = [], N: number[] = [], U: number[] = [], T: number[] = [], S: number[] = [], L: number[] = [], I: number[] = [], v = new THREE.Vector3(), nm = new THREE.Matrix3(), m = new THREE.Matrix4();
  top.traverse((o) => {
    const mesh = o as THREE.Mesh; if (!mesh.isMesh || skip?.(o)) return; const mat = (Array.isArray(mesh.material) ? mesh.material[0] : mesh.material) as THREE.MeshStandardMaterial, name = mat.name; if (/DECAL|WATERFALL|GLASS/.test(name)) return;
    m.multiplyMatrices(shift, mesh.matrixWorld); nm.getNormalMatrix(m); const g = mesh.geometry, p = g.getAttribute('position'), n = g.getAttribute('normal'), uv = g.getAttribute('uv'), c = g.getAttribute('color'), base = P.length / 3; if (!g.index) return;
    const set = /^T_([a-z0-9_]+?)__/.exec(name)?.[1], emit = name.startsWith('EMIT'), win = /window/i.test(name), kind = !emit ? EMIT.none : win ? EMIT.window : /beacon|aviation/i.test(name) ? EMIT.beacon : /tail|head/.test(name) ? EMIT.always : EMIT.bulb;
    const map = (emit && !win ? null : mat.map) as THREE.Texture | null, img = map?.image as ImageBitmap | undefined, vert = sample && !/life_paint|life_art/.test(name) && !!img; const cut = name === 'URB_K', flat = !!set && FLAT.has(set) && !!img, layer = img && !vert && !flat ? layers.of(set ?? `${mat.map!.source.uuid}`, img, undefined, cut) : 0, rd = vert ? reader(img!) : null;
    const col = emit && !win ? mat.emissive.clone() : mat.color.clone(); if (flat) col.multiply(mean(img!)); if (emit && !win) { const k = Math.max(col.r, col.g, col.b, 0.001); col.multiplyScalar(1 / k); } const k = map && set ? map.repeat.x : 1; const metal = map && set ? (/steel|alu|corr|rust/.test(set) ? 0.5 : 0) : mat.metalness, rough = map && set ? (metal ? 0.5 : 0.85) : mat.roughness;
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).applyMatrix4(m); P.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); N.push(Math.round(v.x * 127), Math.round(v.y * 127), Math.round(v.z * 127), 0);
      let tu = uv ? uv.getX(i) : 0, tv = uv ? uv.getY(i) : 0, r = col.r, gg = col.g, b = col.b; if (rd) { const q = (Math.min(rd.h - 1, Math.floor((tv - Math.floor(tv)) * rd.h)) * rd.w + Math.min(rd.w - 1, Math.floor((tu - Math.floor(tu)) * rd.w))) * 4; r *= lin(rd.d[q] / 255); gg *= lin(rd.d[q + 1] / 255); b *= lin(rd.d[q + 2] / 255); }
      U.push(tu * k, tv * k); T.push(u8(Math.sqrt(r)), u8(Math.sqrt(gg)), u8(Math.sqrt(b)), 255); S.push(layer, u8(rough), u8(metal), cut ? 10 : kind); if (c) L.push(u8(c.getX(i)), u8(c.getY(i)), u8(c.getZ(i)), u8(c.itemSize > 3 ? c.getW(i) : 1)); else L.push(0, 0, 0, 255);
    }
    const ix = g.index; for (let i = 0; i < ix.count; i++) I.push(base + ix.getX(i));
  });
  return I.length ? pack(P, N, U, T, S, L, I) : null;
}
export function pack(P: number[], N: number[], U: number[], T: number[], S: number[], L: number[], I: number[] | Uint32Array): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(N), 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(new Float32Array(U), 2)); g.setAttribute('aTint', new THREE.BufferAttribute(new Uint8Array(T), 4, true)); g.setAttribute('aSurf', new THREE.BufferAttribute(new Uint8Array(S), 4, true)); g.setAttribute('aLamp', new THREE.BufferAttribute(new Uint8Array(L), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}
/** Fewer triangles for the distance, keeping original vertices so colour and light stay right. */
export function reduce(g: THREE.BufferGeometry, tris: number, clean = false): THREE.BufferGeometry {
  const ix = g.index!.array as Uint32Array, p = g.getAttribute('position').array as Float32Array; if (ix.length / 3 <= tris * 1.25) return g; let r = MeshoptSimplifier.simplify(ix, p, 3, tris * 3, 0.08, ['Prune'])[0]; if (!clean && r.length > tris * 4.5) r = MeshoptSimplifier.simplifySloppy(ix, p, 3, null, tris * 3, 0.3)[0]; if (r.length < 12) return g;
  const map = new Map<number, number>(), used: number[] = [], out = new Uint32Array(r.length); for (let i = 0; i < r.length; i++) { let k = map.get(r[i]); if (k === undefined) { map.set(r[i], (k = used.length)); used.push(r[i]); } out[i] = k; }
  const o = new THREE.BufferGeometry(); for (const [k, w] of ATTR) { const a = g.getAttribute(k) as THREE.BufferAttribute, src = a.array, d = new (src.constructor as Float32ArrayConstructor)(used.length * w); for (let i = 0; i < used.length; i++) for (let j = 0; j < w; j++) d[i * w + j] = src[used[i] * w + j]; o.setAttribute(k, new THREE.BufferAttribute(d, w, a.normalized)); } o.setIndex(new THREE.BufferAttribute(out, 1)); o.computeBoundingBox(); o.computeBoundingSphere(); return o;
}

/** Simple solids of our own: roads, lanes, courtyard walls. Boxes given as [cx, cy, cz, sx, sy, sz, colour, layer, metres per repeat]. */
export function boxes(list: [number, number, number, number, number, number, string, number, number][]): THREE.BufferGeometry {
  const P: number[] = [], N: number[] = [], U: number[] = [], T: number[] = [], S: number[] = [], L: number[] = [], I: number[] = [], c = new THREE.Color();
  for (const [cx, cy, cz, sx, sy, sz, hex, layer, rep] of list) { c.set(hex); const f = (n: number[], a: number[], b: number[], w: number, h: number) => { const k = P.length / 3; for (const [u, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(cx + n[0] * sx / 2 + a[0] * u * sx / 2 + b[0] * q * sx / 2, cy + n[1] * sy / 2 + a[1] * u * sy / 2 + b[1] * q * sy / 2, cz + n[2] * sz / 2 + a[2] * u * sz / 2 + b[2] * q * sz / 2); N.push(n[0] * 127, n[1] * 127, n[2] * 127, 0); U.push((u * w) / 2 / rep, (q * h) / 2 / rep); T.push(u8(Math.sqrt(c.r)), u8(Math.sqrt(c.g)), u8(Math.sqrt(c.b)), 255); S.push(layer, 235, 0, 0); L.push(0, 0, 0, 255); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); };
    f([0, 1, 0], [1, 0, 0], [0, 0, -1], sx, sz); f([1, 0, 0], [0, 0, -1], [0, 1, 0], sz, sy); f([-1, 0, 0], [0, 0, 1], [0, 1, 0], sz, sy); f([0, 0, 1], [1, 0, 0], [0, 1, 0], sx, sy); f([0, 0, -1], [-1, 0, 0], [0, 1, 0], sx, sy); }
  return pack(P, N, U, T, S, L, I);
}

/** One batch: parts in, instances out. */
export class Batch {
  readonly mesh: THREE.BatchedMesh; readonly parts = new Map<string, PartLods>(); private box = new THREE.Box3();
  constructor(name: string, instances: number, private verts: number, private idx: number, mat: THREE.Material, shadow: boolean) { const m = (this.mesh = new THREE.BatchedMesh(instances, verts, idx, mat)); m.name = name; m.castShadow = shadow; m.receiveShadow = true; m.sortObjects = false; m.perObjectFrustumCulled = true; m.frustumCulled = false; }
  /** Geometry arrays grow by half when they run out, which happens only while kits are loading. */
  add(key: string, lods: THREE.BufferGeometry[]) {
    const ids: number[] = []; let last: THREE.BufferGeometry | null = null; for (const g of lods) { if (g === last) { ids.push(ids[ids.length - 1]); continue; } last = g; const nv = g.getAttribute('position').count, ni = g.index!.count; if (this.mesh.unusedVertexCount < nv || this.mesh.unusedIndexCount < ni) { this.verts = Math.ceil(this.verts * 1.5 + nv); this.idx = Math.ceil(this.idx * 1.5 + ni); this.mesh.setGeometrySize(this.verts, this.idx); } ids.push(this.mesh.addGeometry(g)); }
    const b = lods[0].boundingBox!.clone(); this.parts.set(key, { ids, tris: lods.map((g) => g.index!.count / 3), box: b, radius: lods[0].boundingSphere!.radius, height: b.max.y }); void this.box;
  }
  /** All parts are in: keep them on the graphics chip only. */
  close() { letGo(this.mesh); }
  dispose() { this.mesh.removeFromParent(); this.mesh.dispose(); }
}

export interface TownUniforms { uLit: { value: number }; uHour: { value: number } }
/** The one material. Lamps follow the hour: every house has its own bedtime, every pane of a tower its own. */
export function townMaterial(ctx: Ctx, layers: Layers, tu: TownUniforms): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ name: 'settlement', roughness: 1, metalness: 0 }); const u = ctx.uniforms;
  m.onBeforeCompile = (s) => {
    s.uniforms.uTownTex = { value: layers.tex }; s.uniforms.uTownLamp = u.uLamp; s.uniforms.uTownTime = u.uTime; s.uniforms.uLit = tu.uLit; s.uniforms.uTownNight = u.uNight;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aUv; attribute vec4 aTint; attribute vec4 aSurf; attribute vec4 aLamp; varying vec2 vTUv; varying vec3 vTint; flat varying vec4 vSurf; varying vec4 vLamp; varying vec3 vLocal; flat varying vec2 vSeed;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      vTUv = aUv; vTint = aTint.rgb * aTint.rgb; vSurf = vec4( floor( aSurf.x * 255.0 + 0.5 ), aSurf.yz, aSurf.w * 255.0 ); vLamp = aLamp; vLocal = position; float tid = getIndirectIndex( gl_DrawID ); vSeed = vec2( fract( tid * 0.61803 + 0.137 ), fract( tid * 0.75487 + 0.371 ) );`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uTownTex; uniform float uTownLamp, uTownTime, uLit, uTownNight; varying vec2 vTUv; varying vec3 vTint; flat varying vec4 vSurf; varying vec4 vLamp; varying vec3 vLocal; flat varying vec2 vSeed;
      float tHash( vec3 p ) { p = fract( p * 0.3183099 + vec3( 0.71, 0.113, 0.419 ) ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }`)
      .replace('#include <map_fragment>', `vec4 tTex = texture( uTownTex, vec3( vTUv, vSurf.x ) ); diffuseColor.rgb = vTint * tTex.rgb;
        if ( vSurf.w > 5.0 && vSurf.w < 15.0 && tTex.a < 0.4 ) discard;
        #ifdef USE_COLOR_ALPHA
          diffuseColor.rgb *= vColor.rgb; float tKeep = vColor.a;
        #else
          float tKeep = 0.0;
        #endif
        // dust: walls are browner near the ground, as everywhere beside a railway
        diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 0.80, 0.68, 0.54 ), 0.45 * ( 1.0 - smoothstep( 0.0, 1.6, vLocal.y ) ) );
        float tHouse = max( step( tKeep > 0.003 ? tKeep / 0.45 : vSeed.x, uLit ), step( 0.5, tKeep ) ); // a house keeps its own bedtime; shops and shrines stay lit`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vSurf.y;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vSurf.z;')
      .replace('#include <emissivemap_fragment>', `{ float k = vSurf.w; vec2 tDx = dFdx( vTUv ), tDy = dFdy( vTUv ); if ( k > 15.0 && k < 30.0 && uTownLamp > 0.01 ) {
        // painted windows: the next layer holds the same wall by lamplight; every pane keeps its own hours
        vec2 cell = floor( vTUv * 4.0 ); float w = tHash( vec3( cell, floor( vSeed.y * 40.0 ) + floor( vLocal.y / 3.1 ) * ( k > 22.0 ? 1.0 : 0.0 ) ) ), v = tHash( vec3( cell.yx + 3.0, floor( vSeed.x * 50.0 ) + 7.0 ) ), on = k < 22.0 ? step( w, uLit * 0.8 + 0.03 ) : tHouse * step( w, 0.86 );
        vec3 lit = textureGrad( uTownTex, vec3( vTUv, vSurf.x + 1.0 ), tDx, tDy ).rgb; totalEmissiveRadiance += lit * mix( vec3( 1.1, 0.86, 0.66 ), vec3( 0.9, 0.98, 1.05 ), v ) * ( 0.55 + 1.3 * v * v ) * on * uTownLamp; }
      else if ( k > 30.0 ) {
        if ( k < 90.0 ) totalEmissiveRadiance += vTint * 5.0 * uTownLamp * tHouse;
        else if ( k < 150.0 ) { float w = tHash( floor( vLocal / vec3( 3.4, 3.1, 3.4 ) + 0.01 ) + floor( vSeed.y * 40.0 ) ); float on = step( w, uLit * 0.85 ); vec3 warm = mix( vec3( 1.0, 0.72, 0.4 ), vec3( 0.86, 0.95, 1.0 ), step( 0.55, fract( w * 7.7 ) ) ); totalEmissiveRadiance += warm * tTex.rgb * ( 0.5 + fract( w * 13.0 ) ) * 1.5 * on * uTownLamp; }
        else if ( k < 200.0 ) totalEmissiveRadiance += vTint * 4.0 * uTownLamp;
        else totalEmissiveRadiance += vTint * 7.0 * uTownLamp * ( 0.12 + 0.88 * step( 0.55, fract( uTownTime * 0.62 + vSeed.x ) ) ); diffuseColor.rgb *= 0.4; } }`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { reflectedLight.indirectDiffuse *= vLamp.a; reflectedLight.indirectSpecular *= mix( vLamp.a, 1.0, 0.1 ); vec3 li = vLamp.rgb * vLamp.rgb * 4.0 * uTownLamp * tHouse; reflectedLight.indirectDiffuse += li * diffuseColor.rgb * ( 1.0 - 0.8 * metalnessFactor ); }`);
  };
  m.customProgramCacheKey = () => 'settlement3'; return m;
}
