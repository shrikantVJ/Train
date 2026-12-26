/** Decodes, scales and (when asked) turns pictures into the graphics chip's own blocks, all off the main thread. See pictures.ts. */
import { Kind, levelBytes, encode, smaller } from './etc';
const O: ImageBitmapOptions = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
export interface Job { n: number; buf?: ArrayBuffer; bmp?: ImageBitmap; max: number; /** make blocks: colour, relief (x and y only) or numbers (masks) */ as?: 'colour' | 'relief' | 'numbers'; /** always with a fourth channel, for stacks whose layers must match */ four?: boolean; /** pixels instead of a picture */ rgba?: Uint8ClampedArray; w?: number; h?: number }
export interface Blocks { kind: Kind; levels: { data: Uint8Array; width: number; height: number }[] }
/** Colour of invisible pixels comes from their surroundings, so edges never get a dark rim. */
function bleed(px: Uint8ClampedArray, w: number, h: number, up: Uint8ClampedArray, W: number, H: number) { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (px[i + 3] > 6) continue; const j = (Math.min(H - 1, y >> 1) * W + Math.min(W - 1, x >> 1)) * 4; px[i] = up[j]; px[i + 1] = up[j + 1]; px[i + 2] = up[j + 2]; } }
function blocks(d: Uint8ClampedArray, w: number, h: number, as: Job['as'], four = false): Blocks {
  let solid = true; for (let i = 3; i < d.length; i += 4) if (d[i] < 250) { solid = false; break; } const kind = !solid || four ? Kind.rgba : as === 'relief' ? Kind.rg : Kind.rgb, S: { d: Uint8ClampedArray; w: number; h: number }[] = [{ d, w, h }]; let bytes = levelBytes(w, h, kind);
  while (w > 1 || h > 1) { d = smaller(d, w, h, as === 'colour', !solid && as === 'colour'); w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); S.push({ d, w, h }); bytes += levelBytes(w, h, kind); }
  if (!solid && as === 'colour') for (let i = S.length - 2; i >= 0; i--) bleed(S[i].d, S[i].w, S[i].h, S[i + 1].d, S[i + 1].w, S[i + 1].h);
  const all = new Uint8Array(bytes), levels: Blocks['levels'] = []; let at = 0; for (const l of S) { encode(l.d, l.w, l.h, kind, all, at); const n = levelBytes(l.w, l.h, kind); levels.push({ data: all.subarray(at, at + n), width: l.w, height: l.h }); at += n; } return { kind, levels };
}
let cv: OffscreenCanvas | null = null, g: OffscreenCanvasRenderingContext2D | null = null;
function pixels(m: ImageBitmap): Uint8ClampedArray { if (!cv || !g) { cv = new OffscreenCanvas(m.width, m.height); g = cv.getContext('2d', { willReadFrequently: true })!; } cv.width = m.width; cv.height = m.height; g.globalCompositeOperation = 'copy'; g.drawImage(m, 0, 0); const d = g.getImageData(0, 0, m.width, m.height).data; cv.width = cv.height = 1; return d as Uint8ClampedArray; }
const post = postMessage as (m: unknown, t: Transferable[]) => void;
onmessage = async (e: MessageEvent<Job>) => {
  const { n, buf, bmp, max, as, rgba } = e.data; try {
    if (rgba) { const b = blocks(rgba, e.data.w!, e.data.h!, as, e.data.four); post({ n, b }, [b.levels[0].data.buffer as ArrayBuffer]); return; }
    let m = bmp ?? (await createImageBitmap(new Blob([buf!]), O)); if (m.width > max) { const k = await createImageBitmap(m, { ...O, resizeWidth: max, resizeHeight: Math.max(1, Math.round((m.height * max) / m.width)), resizeQuality: 'high' }); m.close(); m = k; }
    if (!as) { post({ n, m }, [m]); return; } const w = m.width, h = m.height, d = pixels(m); m.close(); const b = blocks(d, w, h, as); post({ n, b }, [b.levels[0].data.buffer as ArrayBuffer]);
  } catch (x) { post({ n, x: String(x) }, []); }
};
