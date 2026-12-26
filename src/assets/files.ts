/** File access. In the single-file build every asset is embedded as a base64 script tag; otherwise it is fetched. */
const BASE = import.meta.env.BASE_URL;
/** Files taken out of the page once read: bytes need far less memory than their text. */
/** Read once already in this visit: a second read comes from the browser's cache, also without a signal. */
const got = new Set<string>();
const keep = new Map<string, Uint8Array>(), packed = new Set<string>();
/** Base 91 text (printable, no < & or backslash), 23% overhead instead of base64's 33%. Written by tools/pack.mjs. */
const D91 = new Uint8Array(128).fill(255); { let n = 0; for (let c = 33; c < 127; c++) if (c !== 38 && c !== 60 && c !== 92) D91[c] = n++; }
function from91(t: string): Uint8Array {
  const out = new Uint8Array(Math.ceil((t.length * 7) / 8) + 2); let v = -1, b = 0, n = 0, o = 0;
  for (let i = 0; i < t.length; i++) { const c = D91[t.charCodeAt(i)]; if (c === 255) continue; if (v < 0) { v = c; continue; } v += c * 91; b |= v << n; n += (v & 8191) > 88 ? 13 : 14; do { out[o++] = b & 255; b >>= 8; n -= 8; } while (n > 7); v = -1; }
  if (v >= 0) out[o++] = (b | (v << n)) & 255; return out.slice(0, o);
}
/** One download. Gives up when nothing has arrived for `quiet` ms, however slow the line is as long as it moves. */
async function pull(url: string, cache: RequestCache | undefined, quiet: number): Promise<Blob> {
  const stop = new AbortController(); let t = 0 as unknown as ReturnType<typeof setTimeout>; const wait = () => { clearTimeout(t); t = setTimeout(() => stop.abort(), quiet); }; wait();
  try { const r = await fetch(url, { signal: stop.signal, ...(cache ? { cache } : {}) }); if (r.status === 404 || r.status === 410 || (r.ok && (r.headers.get('content-type') ?? '').includes('text/html'))) throw new Missing(url); if (!r.ok) throw new Error(`${r.status} ${url}`); if (!r.body) return await r.blob(); const got: BlobPart[] = [], q = r.body.getReader(); for (;;) { const { done, value } = await q.read(); if (done) return new Blob(got); got.push(value as BlobPart); wait(); } } finally { clearTimeout(t); }
}
class Missing extends Error { constructor(url: string) { super(`missing file ${url}`); } }
const inflate = (b: Blob) => new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
/** A broken or silent download is tried twice more, past the cache; then the caller goes on with its stand-in. */
export async function getFile(path: string, gz = false): Promise<ArrayBuffer> {
  const tag = document.getElementById(`f:${path}`);
  if (tag) { const t = tag.textContent!.trim(), u = tag.dataset.e === '91' ? from91(t) : Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); tag.remove(); keep.set(path, u); }
  const k = keep.get(path); if (k) return tag?.dataset.z || packed.has(path) ? (packed.add(path), new Response(new Blob([k as BlobPart]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : (k.buffer.slice(0) as ArrayBuffer);
  const again = got.has(path); got.add(path); for (let n = 0; ; n++) try { const b = await pull(BASE + path + (gz ? '.gz' : ''), n ? 'reload' : again ? 'force-cache' : undefined, n ? 12000 : 15000); return await (gz ? inflate(b) : b.arrayBuffer()); } catch (e) { if (e instanceof Missing || n >= 2) throw e; await new Promise((r) => setTimeout(r, n ? 2000 : 500)); }
}
/** Gzip JSON: `x.json.gz` is inflated in the browser. */
export async function getJson<T>(path: string): Promise<T> {
  const buf = await getFile(path); const head = new Uint8Array(buf, 0, 2);
  if (head[0] === 0x1f && head[1] === 0x8b) return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).json() as Promise<T>;
  return JSON.parse(new TextDecoder().decode(buf)) as T;
}
