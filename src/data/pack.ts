/** Reader for the packed files written by tools/data/build.py: u32 header length, JSON header, then little-endian typed arrays. */
import { getFile } from '../assets/files';
export async function getBytes(path: string): Promise<ArrayBuffer> {
  const b = await getFile(path), h = new Uint8Array(b, 0, 2);
  return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
}
const T = { i4: Int32Array, u4: Uint32Array, i2: Int16Array, u2: Uint16Array, u1: Uint8Array } as const;
type Sec = Int32Array | Uint32Array | Int16Array | Uint16Array | Uint8Array;
export interface Head { types: string[]; sections: Record<string, [number, number, keyof typeof T]>; stCode: string; stName: string; stState: string; stZone: string; trNo: string; trName: string }
export function unpack(buf: ArrayBuffer): { head: Head; sec: (n: string) => Sec } {
  const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))) as Head;
  return { head, sec: (k) => { const [o, l, t] = head.sections[k]; return new T[t](buf, 4 + n + o, l); } };
}

/** Coarse ground height for all India (about 9 km cells), bilinear. */
export interface Dem { at(lat: number, lon: number): number }
export function unpackDem(buf: ArrayBuffer): Dem {
  const n = new DataView(buf).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))) as { lat0: number; lon0: number; step: number; rows: number; cols: number };
  const d = new Int16Array(buf, 4 + n, h.rows * h.cols), g = new Int16Array(d.length); for (let r = 0; r < h.rows; r++) { let v = 0; for (let c = 0; c < h.cols; c++) g[r * h.cols + c] = v += d[r * h.cols + c]; }
  return { at(lat, lon) { const y = Math.min(h.rows - 1.001, Math.max(0, (lat - h.lat0) / h.step)), x = Math.min(h.cols - 1.001, Math.max(0, (lon - h.lon0) / h.step)), i = Math.floor(y), j = Math.floor(x), t = y - i, u = x - j, k = i * h.cols + j; return (g[k] * (1 - u) + g[k + 1] * u) * (1 - t) + (g[k + h.cols] * (1 - u) + g[k + h.cols + 1] * u) * t; } };
}
