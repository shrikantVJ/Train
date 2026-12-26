/**
 * Pictures: decoded and scaled off the main thread, and their pixels dropped once the graphics chip has its own copy.
 * A 1024 px picture is 4 MB of pixels; kept for every texture that was most of the app's memory. When someone asks for a texture
 * again after its pixels were dropped (the towns read colours out of them), it is decoded again from the browser's cache.
 */
import * as THREE from 'three';
import PictureWorker from './picture.worker?worker&inline';
import type { Blocks, Job } from './picture.worker'; import { encode, Kind, levelBytes } from './etc';

const OPT = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' } as const;
type Done = { m?: ImageBitmap; b?: Blocks };
/** Two helpers where the phone has the cores for it; work goes to the one with the shorter line. */
let crew: { w: Worker; busy: number }[] | null = null, seq = 0; const waiting = new Map<number, { ok(m: Done): void; no(e: Error): void; c: { busy: number } }>();
function getCrew() {
  if (crew) return crew; crew = []; if (typeof Worker === 'undefined') return crew; for (let i = 0; i < ((navigator.hardwareConcurrency ?? 4) > 5 ? 2 : 1); i++) try { const c = { w: new PictureWorker(), busy: 0 }; crew.push(c); c.w.onmessage = (e) => { const { n, m, b, x } = e.data as Done & { n: number; x?: string }, w = waiting.get(n); waiting.delete(n); c.busy--; if (m || b) w?.ok({ m, b }); else w?.no(new Error(x)); }; c.w.onerror = () => { crew = crew!.filter((q) => q !== c); for (const [n, w] of waiting) if (w.c === c) { waiting.delete(n); w.no(new Error('picture worker stopped')); } }; } catch { /* pictures are then decoded here */ } return crew;
}
const ask = (job: Omit<Job, 'n'>): Promise<Done> | null => { const l = getCrew(), c = l[1] && l[1].busy < l[0].busy ? l[1] : l[0]; if (!c) return null; c.busy++; return new Promise((ok, no) => { const n = ++seq; waiting.set(n, { ok, no, c }); c.w.postMessage({ n, ...job }, [(job.buf ?? job.bmp ?? job.rgba!.buffer) as Transferable]); }); };
const scaleHere = async (m: ImageBitmap, max: number) => { if (m.width <= max) return m; const k = await createImageBitmap(m, { ...OPT, resizeWidth: max, resizeHeight: Math.max(1, Math.round((m.height * max) / m.width)), resizeQuality: 'high' }); m.close(); return k; };
/** Decode a file. The buffer is handed over and must not be used afterwards. */
export async function decode(buf: ArrayBuffer, max: number): Promise<ImageBitmap> { const r = ask({ buf, max }); if (r) return (await r).m!; return scaleHere(await createImageBitmap(new Blob([buf]), OPT), max); }
/** Shrink a decoded picture; the original is closed. */
export async function shrink(bmp: ImageBitmap, max: number): Promise<ImageBitmap> { if (bmp.width <= max) return bmp; const r = ask({ bmp, max }); return r ? (await r).m! : scaleHere(bmp, max); }

// ---------- the graphics chip's own blocks ----------
export type Use = NonNullable<Job['as']>;
/** Phone chips read ETC2; most computers do not and keep plain pixels. ?etc=0 turns it off for comparison. */
let able = false;
export const packs = (r: THREE.WebGLRenderer) => (able = !!r.extensions?.has?.('WEBGL_compressed_texture_etc') && getCrew().length > 0 && new URLSearchParams(location.search).get('etc') !== '0');
/** A picture file, a decoded picture or plain pixels as blocks, with every smaller size. Null: no helper, use the picture as it is. */
export const pack = async (src: { buf: ArrayBuffer } | { bmp: ImageBitmap } | { rgba: Uint8ClampedArray; w: number; h: number; four?: boolean }, max: number, as: Use): Promise<Blocks | null> => { const r = ask({ ...src, max, as }); return r ? (await r).b! : null; };
const FORMAT = [THREE.RGB_ETC2_Format, THREE.RGBA_ETC2_EAC_Format, THREE.RG11_EAC_Format] as THREE.CompressedPixelFormat[];
/** A texture made of blocks, with the settings of `like`. */
export function blockTexture(b: Blocks, like?: THREE.Texture): THREE.CompressedTexture { const t = new THREE.CompressedTexture([], b.levels[0].width, b.levels[0].height, FORMAT[b.kind]); if (like) { t.copy(like as THREE.CompressedTexture); t.source = new THREE.TextureSource(null as never) as never; } t.format = FORMAT[b.kind]; t.type = THREE.UnsignedByteType; t.generateMipmaps = false; t.flipY = false; t.mipmaps = b.levels as never; t.image = { width: b.levels[0].width, height: b.levels[0].height } as never; t.needsUpdate = true; return t; }
/** A copy of a loaded picture as blocks, at most max wide; the original stays as it is. Null: not possible here. */
export async function blockCopy(t: THREE.Texture, max: number, as: Use): Promise<THREE.Texture | null> { const im = t.image as unknown; if (!able || !(im instanceof ImageBitmap)) return null; try { const b = await pack({ bmp: await createImageBitmap(im, OPT) }, max, as), x = b && blockTexture(b, t); if (x) x.onUpdate = () => { emptyLevels(b.levels); (x as unknown as { onUpdate: null }).onUpdate = null; }; return x; } catch { return null; } }
/** A picture drawn in code that will not change any more: swap it for blocks as soon as a helper is free, and give the canvas back. Lettering on coloured boards should stay as drawn. */
export function still<T extends THREE.Texture>(t: T, as: Use = 'colour'): T {
  const c = t.image as unknown as HTMLCanvasElement, w = c?.width, h = c?.height; if (!able || !(w * h >= 65536)) return t; let gone = false; const bye = () => { gone = true; }; t.addEventListener('dispose', bye);
  setTimeout(async () => { try { if (gone) return; const px = c.getContext('2d')!.getImageData(0, 0, w, h).data as Uint8ClampedArray; if (t.flipY) { const u = new Uint32Array(px.buffer), row = new Uint32Array(w); for (let y = 0; y < h >> 1; y++) { const a = y * w, b = (h - 1 - y) * w; row.set(u.subarray(a, a + w)); u.copyWithin(a, b, b + w); u.set(row, b); } }
    const b = await pack({ rgba: px, w, h }, w, as); t.removeEventListener('dispose', bye); if (!b || gone) return; Object.assign(t, { isCompressedTexture: true, format: FORMAT[b.kind], mipmaps: b.levels, generateMipmaps: false, flipY: false, image: { width: w, height: h }, onUpdate: () => { emptyLevels(b.levels); (t as unknown as { onUpdate: null }).onUpdate = null; } }); t.needsUpdate = true; c.width = c.height = 1; } catch { /* stays as drawn */ } }, 0); return t;
}
/**
 * A stack of equal pictures as blocks (the ground, the towns). Layers are handed in one by one and leave this side again as soon as the graphics chip has them:
 * three.js asks for one layer of one size at a time, and is given just that.
 */
export class BlockStack {
  readonly tex: THREE.CompressedArrayTexture; private have = new Map<number, Blocks['levels']>(); private v = new Map<number, number>();
  constructor(readonly size: number, readonly depth: number, srgb: boolean, aniso: number) {
    const lv: { data: unknown; width: number; height: number }[] = []; for (let s = size, i = 0; ; s >>= 1, i++) { const k = i, n = levelBytes(s, s, Kind.rgba); lv.push({ width: s, height: s, data: { BYTES_PER_ELEMENT: 1, byteLength: n * depth, subarray: (a: number) => this.have.get(Math.round(a / n))?.[k].data ?? new Uint8Array(n) } }); if (s === 1) break; }
    const t = (this.tex = new THREE.CompressedArrayTexture(lv as never, size, size, depth, THREE.RGBA_ETC2_EAC_Format, THREE.UnsignedByteType)); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = aniso; t.onUpdate = () => { this.have.clear(); };
  }
  private put(l: number, b: Blocks['levels']) { this.have.set(l, b); this.tex.addLayerUpdate(l); this.tex.needsUpdate = true; }
  /** One even colour, at once. */
  plain(l: number, r: number, g: number, b: number, a: number) { const px = new Uint8Array(64); for (let i = 0; i < 64; i += 4) px.set([r, g, b, a], i); const one = new Uint8Array(16); encode(px, 4, 4, Kind.rgba, one); this.put(l, this.tex.mipmaps!.map((m) => { const d = new Uint8Array(levelBytes(m.width, m.height, Kind.rgba)); for (let i = 0; i < d.length; i += 16) d.set(one, i); return { data: d, width: m.width, height: m.height }; })); }
  /** A picture: its average colour stands in for the moment it takes. The pixels are handed over. */
  async set(l: number, rgba: Uint8ClampedArray, as: Use, first = true): Promise<void> { const S = this.size, v = (this.v.get(l) ?? 0) + 1; this.v.set(l, v); const m = [0, 0, 0, 0]; let n = 0; for (let i = 0; i < rgba.length; i += 404) { for (let c = 0; c < 4; c++) m[c] += rgba[i + c]; n++; } const even = () => this.plain(l, m[0] / n, m[1] / n, m[2] / n, m[3] / n); if (first) even(); const b = await pack({ rgba, w: S, h: S, four: true }, S, as).catch(() => null); if (!b && !first) even(); if (b && this.v.get(l) === v) this.put(l, b.levels); }
}
/** Let go of the bytes. Should they be asked for once more, every size answers in the picture's average colour, never black. */
function emptyLevels(l: Blocks['levels']) { const one = l[l.length - 1].data.slice(); for (const q of l) { const n = q.data.byteLength; Object.defineProperty(q, 'data', { configurable: true, enumerable: true, get() { const a = new Uint8Array(n); for (let i = 0; i < n; i += one.length) a.set(one, i); return a; }, set(v) { Object.defineProperty(q, 'data', { configurable: true, enumerable: true, writable: true, value: v }); } }); } }

/** The part of three's Source we use. */
export interface Pic { data: unknown; version: number }
interface Held { source: WeakRef<Pic>; since: number; onDrop?: () => void; levels?: Blocks['levels'] }
type Props = { get(o: unknown): { __version?: number } };
/** Watches pictures and lets go of their pixels some time after they were last asked for and drawn. */
export class PixelKeeper {
  private held: Held[] = []; private at = 0; dropped = 0; constructor(private renderer: THREE.WebGLRenderer, private keepMs = 15000) {}
  watch(t: THREE.Texture, onDrop?: () => void) { this.held.push({ source: new WeakRef(t.source), since: performance.now(), onDrop, levels: (t as THREE.CompressedTexture).isCompressedTexture ? (t.mipmaps as unknown as Blocks['levels']) : undefined }); }
  touch(t: THREE.Texture) { for (const h of this.held) if (h.source.deref() === t.source) h.since = performance.now(); }
  /** A few per call, so closing pictures never costs a frame. */
  tend(now = performance.now()) {
    const p = (this.renderer as unknown as { properties: Props }).properties; for (let n = Math.min(12, this.held.length); n > 0; n--) { this.at = (this.at + 1) % this.held.length; const h = this.held[this.at], s = h.source.deref(); if (!s) { this.cut(this.at); continue; } if (now - h.since < this.keepMs) continue;
      if (h.levels) { if (p.get(s).__version !== s.version) continue; this.cut(this.at); h.onDrop?.(); this.dropped++; emptyLevels(h.levels); continue; }
      const m = s.data as unknown; if (!(m instanceof ImageBitmap)) { this.cut(this.at); continue; } if (p.get(s).__version !== s.version) continue; // not on the graphics chip yet, or changed since
      this.cut(this.at); h.onDrop?.(); this.dropped++; const v = s.version;
      // A small copy stays, so a late second upload shows a blurred picture and never a black one.
      void shrinkCopy(m).then((k) => { if (s.data === m && s.version === v) { s.data = k as never; m.close(); } else k.close(); }).catch(() => {}); }
  }
  private cut(i: number) { this.held[i] = this.held[this.held.length - 1]; this.held.pop(); if (this.at >= this.held.length) this.at = 0; }
}
const shrinkCopy = (m: ImageBitmap) => createImageBitmap(m, { ...OPT, resizeWidth: 16, resizeHeight: 16, resizeQuality: 'low' });
type Uni = { uniforms?: Record<string, { value: unknown }>; __version?: number }; interface LazyImage { data: Uint8Array | null; __buf?: Uint8Array | null; __since?: number }
/**
 * Stacks of pictures made in code (the ground, the towns) stay on this side as plain bytes, 67 MB of them on medium. Once drawn they are let go;
 * whoever writes one more layer gets a fresh buffer, and only the layers it marks go to the graphics chip.
 */
export function dropStacks(renderer: THREE.WebGLRenderer, scene: THREE.Object3D, now = performance.now()) {
  const p = (renderer as unknown as { properties: { get(o: unknown): Uni } }).properties, seen = new Set<unknown>(); scene.traverse((o) => {
    const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (!m || Array.isArray(m) || seen.has(m)) return; seen.add(m); const u = p.get(m).uniforms; if (!u) return; for (const k in u) {
      const t = u[k]?.value as THREE.DataArrayTexture | null; if (!t || !t.isDataArrayTexture || seen.has(t)) continue; seen.add(t); const img = t.image as unknown as LazyImage; if (p.get(t).__version !== t.version || (t as unknown as { layerUpdates?: Set<number> }).layerUpdates?.size) { img.__since = now; continue; } if (!img.__since) img.__since = now; if (now - img.__since < 8000) continue;
      if (img.__buf !== undefined) { img.__buf = null; continue; } const n = img.data?.byteLength ?? 0; if (n < 1e6) continue; img.__buf = null; Object.defineProperty(img, 'data', { configurable: true, get() { if (!img.__buf) { img.__buf = new Uint8Array(n); img.__since = performance.now(); } return img.__buf; } });
    }
  });
}
