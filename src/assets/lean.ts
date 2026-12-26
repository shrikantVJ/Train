/**
 * Shared batches without a second copy of their shapes. Once the graphics chip has the numbers, this side lets them go; a shape added later is written
 * into a fresh buffer and only its own stretch is sent. Used by the stations and the towns.
 */
import * as THREE from 'three';
type Num = THREE.TypedArray; type Attr = THREE.BufferAttribute & { full?: number };
const none = new Map<Function, Num>();
function drop(this: Attr) { const C = this.array.constructor as new (n: number) => Num; if (!this.array.length) return; let e = none.get(C); if (!e) none.set(C, (e = new C(0))); this.full = this.array.length; this.array = e as never; this.clearUpdateRanges(); /* a first upload sends everything and leaves the list of stretches as it was */ }
const all = (m: THREE.BatchedMesh) => [...Object.values(m.geometry.attributes), m.geometry.index].filter(Boolean) as Attr[];
/** Have the numbers go after the next upload. */
export function letGo(m: THREE.BatchedMesh) { for (const a of all(m)) { if (!a.array.length) continue; a.onUpload(drop); /* a word is enough to pass by the upload once more */ if (!a.updateRanges.length) a.addUpdateRange(0, 1); a.needsUpdate = true; } }
/** Let the numbers go at once, sent or not: for a batch that is out of sight. Every shape must be written once more before it is drawn again. */
export function shed(m: THREE.BatchedMesh): boolean { let had = false; for (const a of all(m)) if (a.array.length) { drop.call(a); had = true; } return had; }
/** Room to write in again. Returns true when the old numbers are gone, so before the batch may grow every shape has to be written once more. */
export function wake(m: THREE.BatchedMesh): boolean { let gone = false; for (const a of all(m)) if (!a.array.length && a.full) { a.array = new (a.array.constructor as new (n: number) => Num)(a.full) as never; gone = true; } return gone; }

/** Chrome 135 and later; older phones keep full floats. */
const Half = (globalThis as unknown as { Float16Array?: new (a: ArrayLike<number>) => Float32Array }).Float16Array;
/** Half the size: directions as bytes, colours and light as half floats, short index lists as 16 bit. Places and picture coordinates stay exact. */
export function compact(g: THREE.BufferGeometry): THREE.BufferGeometry {
  if (g.userData.compact) return g; g.userData.compact = true; for (const k of Object.keys(g.attributes)) { const a = g.getAttribute(k) as THREE.BufferAttribute; if (!(a.array instanceof Float32Array)) continue;
    if (k === 'normal') { const o = new Int8Array(a.count * 4); for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), l = 127 / (Math.hypot(x, y, z) || 1); o[i * 4] = Math.round(x * l); o[i * 4 + 1] = Math.round(y * l); o[i * 4 + 2] = Math.round(z * l); } g.setAttribute(k, new THREE.BufferAttribute(o, 4, true)); }
    else if (Half && (k === 'color' || k === 'aTint' || k === 'aSurf')) g.setAttribute(k, new THREE.BufferAttribute(new Half(a.array), a.itemSize)); }
  const ix = g.index; if (ix && ix.array instanceof Uint32Array && g.getAttribute('position').count < 65535) g.setIndex(new THREE.BufferAttribute(new Uint16Array(ix.array), 1)); return g;
}
