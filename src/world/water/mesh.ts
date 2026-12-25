/** Flat water sheets as adaptive quads: small cells along the shore near the line, large ones in open water. Work is a generator so it never hitches. */
import * as THREE from 'three';
import type { RouteTrack } from '../../core/contracts';
import { clamp } from '../../core/rng';
import type { WaterBody } from '../terrain';

/** What a body looks like: tone 0 muddy .. 1 clear, weed cover 0..1, bank height in metres (trees and reeds mirrored at the edge). */
export interface Look { tone: number; weed: number; bank: number; flowX: number; flowZ: number }

/** Growing vertex store. Positions are relative to a world centre so floats stay exact. */
export class Sheet {
  private p: number[] = []; private w: number[] = []; private e: number[] = []; private f: number[] = []; private ix: number[] = [];
  constructor(readonly x: number, readonly y: number, readonly z: number) {}
  get size() { return this.p.length / 3; }
  vert(x: number, y: number, z: number, inside: number, gx: number, gz: number, l: Look): number {
    this.p.push(x - this.x, y - this.y, z - this.z); this.w.push(inside, l.tone, l.weed, l.bank); this.e.push(gx, gz); this.f.push(l.flowX, l.flowZ); return this.p.length / 3 - 1;
  }
  quad(a: number, b: number, c: number, d: number) { this.ix.push(a, c, b, b, c, d); }
  geometry(): THREE.BufferGeometry | null {
    if (!this.ix.length) return null; const g = new THREE.BufferGeometry(), n = this.size;
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(this.w, 4)); g.setAttribute('aEdge', new THREE.Float32BufferAttribute(this.e, 2)); g.setAttribute('aFlow', new THREE.Float32BufferAttribute(this.f, 2));
    g.setIndex(n > 65535 ? new THREE.Uint32BufferAttribute(this.ix, 1) : new THREE.Uint16BufferAttribute(this.ix, 1)); g.computeBoundingSphere(); return g;
  }
}

/** Distance from a point to the railway near a body, from a few dozen samples. */
export function lineDistance(track: RouteTrack, s0: number, s1: number, reach: number): (x: number, z: number) => number {
  const a = Math.max(0, s0 - reach), b = Math.min(track.length, s1 + reach), n = clamp(Math.ceil((b - a) / 90), 8, 160), P = new Float64Array((n + 1) * 2);
  for (let i = 0; i <= n; i++) { const f = track.frameAt(a + ((b - a) * i) / n); P[i * 2] = f.x; P[i * 2 + 1] = f.z; } const slack = (b - a) / n / 2;
  return (x, z) => { let m = Infinity; for (let i = 0; i <= n; i++) { const q = (P[i * 2] - x) ** 2 + (P[i * 2 + 1] - z) ** 2; if (q < m) m = q; } return Math.max(0, Math.sqrt(m) - slack); };
}

/** Cover one body. `detail` scales cell size (1 = medium), `far` drops cells further than that from the line. */
export function* coverBody(W: WaterBody, out: Sheet, look: Look, dist: (x: number, z: number) => number, detail: number, far: number): Generator<void> {
  const f = W.dry ? (x: number, z: number) => Math.min(W.channel(x, z), W.sd(x, z) + 1) : (x: number, z: number) => W.sd(x, z), R = W.radius + 30, root = Math.max(24, Math.min(640, R / 2)), n = Math.ceil((2 * R) / root), unit = root / 512, cache = new Map<number, number>(); let work = 0;
  const vert = (i: number, j: number) => { const k = i * 1048576 + j; let v = cache.get(k); if (v === undefined) { const x = W.x - R + i * unit, z = W.z - R + j * unit, q = f(x, z), e = 1.5; let gx = f(x + e, z) - q, gz = f(x, z + e) - q; const l = Math.hypot(gx, gz) || 1; gx /= l; gz /= l; v = out.vert(x, W.level, z, clamp(q, -40, 400), gx, gz, look); cache.set(k, v); work += 3; } return v; };
  const stack: [number, number, number][] = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) stack.push([i * 512, j * 512, 512]);
  while (stack.length) {
    const [i, j, k] = stack.pop()!, size = k * unit, x = W.x - R + (i + k / 2) * unit, z = W.z - R + (j + k / 2) * unit, v = f(x, z); if (++work > 60) { work = 0; yield; }
    // -999 means "far outside" and can jump, so only trust it for cells smaller than the margin the shapes keep
    if (v < -size * 0.85 - 3 && (v > -900 || size < 330)) continue; const d = dist(x, z); if (d - size * 0.71 > far) continue;
    const small = clamp((d - 60) * 0.032, W.kind === 'pond' ? 4 : 3.2, 55) / detail; if (k > 1 && size > small && (v < size * 0.85 + 4 || size > 340)) { const h = k / 2; stack.push([i, j, h], [i + h, j, h], [i, j + h, h], [i + h, j + h, h]); continue; }
    out.quad(vert(i, j), vert(i + k, j), vert(i, j + k), vert(i + k, j + k));
  }
}
