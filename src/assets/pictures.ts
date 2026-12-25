/**
 * Pictures: decoded and scaled off the main thread, and their pixels dropped once the graphics chip has its own copy.
 * A 1024 px picture is 4 MB of pixels; kept for every texture that was most of the app's memory. When someone asks for a texture
 * again after its pixels were dropped (the towns read colours out of them), it is decoded again from the browser's cache.
 */
import * as THREE from 'three';

const OPT = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' } as const;
const WORK = `const O=${JSON.stringify(OPT)};onmessage=async(e)=>{const{n,buf,bmp,max}=e.data;try{let m=bmp||await createImageBitmap(new Blob([buf]),O);if(m.width>max){const k=await createImageBitmap(m,{...O,resizeWidth:max,resizeHeight:Math.max(1,Math.round(m.height*max/m.width)),resizeQuality:'high'});m.close();m=k}postMessage({n,m},[m])}catch(x){postMessage({n,x:String(x)})}}`;
let worker: Worker | null | undefined, seq = 0; const waiting = new Map<number, { ok(m: ImageBitmap): void; no(e: Error): void }>();
function getWorker(): Worker | null {
  if (worker !== undefined) return worker; try { worker = new Worker(URL.createObjectURL(new Blob([WORK], { type: 'text/javascript' }))); worker.onmessage = (e) => { const { n, m, x } = e.data as { n: number; m?: ImageBitmap; x?: string }, w = waiting.get(n); waiting.delete(n); if (m) w?.ok(m); else w?.no(new Error(x)); }; worker.onerror = () => { worker = null; for (const w of waiting.values()) w.no(new Error('picture worker stopped')); waiting.clear(); }; } catch { worker = null; } return worker ?? null;
}
const ask = (w: Worker, job: { buf?: ArrayBuffer; bmp?: ImageBitmap; max: number }) => new Promise<ImageBitmap>((ok, no) => { const n = ++seq; waiting.set(n, { ok, no }); w.postMessage({ n, ...job }, [(job.buf ?? job.bmp) as Transferable]); });
const scaleHere = async (m: ImageBitmap, max: number) => { if (m.width <= max) return m; const k = await createImageBitmap(m, { ...OPT, resizeWidth: max, resizeHeight: Math.max(1, Math.round((m.height * max) / m.width)), resizeQuality: 'high' }); m.close(); return k; };
/** Decode a file. The buffer is handed over and must not be used afterwards. */
export async function decode(buf: ArrayBuffer, max: number): Promise<ImageBitmap> { const w = getWorker(); if (w) return ask(w, { buf, max }); return scaleHere(await createImageBitmap(new Blob([buf]), OPT), max); }
/** Shrink a decoded picture; the original is closed. */
export async function shrink(bmp: ImageBitmap, max: number): Promise<ImageBitmap> { if (bmp.width <= max) return bmp; const w = getWorker(); return w ? ask(w, { bmp, max }) : scaleHere(bmp, max); }

/** The part of three's Source we use. */
export interface Pic { data: unknown; version: number }
interface Held { source: WeakRef<Pic>; since: number; onDrop?: () => void }
type Props = { get(o: unknown): { __currentVersion?: number } };
/** Watches pictures and lets go of their pixels some time after they were last asked for and drawn. */
export class PixelKeeper {
  private held: Held[] = []; private at = 0; dropped = 0; constructor(private renderer: THREE.WebGLRenderer, private keepMs = 15000) {}
  watch(t: THREE.Texture, onDrop?: () => void) { this.held.push({ source: new WeakRef(t.source), since: performance.now(), onDrop }); }
  touch(t: THREE.Texture) { for (const h of this.held) if (h.source.deref() === t.source) h.since = performance.now(); }
  /** A few per call, so closing pictures never costs a frame. */
  tend(now = performance.now()) {
    const p = (this.renderer as unknown as { properties: Props }).properties; for (let n = Math.min(12, this.held.length); n > 0; n--) { this.at = (this.at + 1) % this.held.length; const h = this.held[this.at], s = h.source.deref(); if (!s) { this.cut(this.at); continue; } if (now - h.since < this.keepMs) continue;
      const m = s.data as unknown; if (!(m instanceof ImageBitmap)) { this.cut(this.at); continue; } if (p.get(s).__currentVersion !== s.version) continue; // not on the graphics chip yet, or changed since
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
