import * as THREE from 'three';
import type { RouteTrack } from '../../core/contracts';
import { encodeLamp, type LightField } from './light';

export interface World { x: number; y: number; z: number }
/** One strip of a cross-section, from (d0,h0) to (d1,h1), with its own flat normal. `div` splits it so baked light has samples. */
export interface Strip { d0: number; h0: number; d1: number; h1: number; div?: number; up?: number; v0?: number; /** +1 or -1: direction v runs */ vs?: number; /** darken where walls meet floors */ ao?: number }
const P = { x: 0, y: 0, z: 0 }, C = [0, 0, 0, 0];

/** Collects extruded strips that follow the real curve, then becomes one mesh per material. */
export class RibbonBuilder {
  private pos: number[] = []; private nor: number[] = []; private uv: number[] = []; private col: number[] = []; private roof: number[] = []; private idx: number[] = [];
  constructor(private track: RouteTrack, private world: World, private light: LightField, private sRef: number) {}
  strip(s0: number, s1: number, ds: number, t: Strip) {
    const n = Math.max(1, Math.round((s1 - s0) / ds)), m = t.div ?? 1, w = Math.hypot(t.d1 - t.d0, t.h1 - t.h0), base = this.pos.length / 3, nd = -(t.h1 - t.h0) / w, nh = (t.d1 - t.d0) / w, flip = nh < 0 && Math.abs(nh) > 0.2 ? -1 : 1, up = t.up ?? Math.max(0, nh * flip);
    for (let i = 0; i <= n; i++) { const s = s0 + ((s1 - s0) * i) / n, f = this.track.frameAt(s); for (let j = 0; j <= m; j++) { const q = j / m, d = t.d0 + (t.d1 - t.d0) * q, h = t.h0 + (t.h1 - t.h0) * q; this.track.at(s, d, h, P);
      this.pos.push(P.x - this.world.x, P.y - this.world.y, P.z - this.world.z); this.nor.push(f.rx * nd * flip, nh * flip, f.rz * nd * flip); this.uv.push(s - this.sRef, (t.v0 ?? 0) + (t.vs ?? 1) * w * q); this.light.at(s, d + nd * flip * 0.05, h + 0.02, up, C); const ao = t.ao ?? 1; this.col.push(encodeLamp(C[0] * ao), encodeLamp(C[1] * ao), encodeLamp(C[2] * ao), C[3] * ao); this.roof.push(this.light.roofed(s, d)); } }
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = base + i * (m + 1) + j, b = a + 1, c = a + m + 1, d = c + 1; if (flip > 0) this.idx.push(a, b, c, b, d, c); else this.idx.push(a, c, b, b, c, d); }
  }
  /** Vertical cap across the track, for slab ends. */
  cap(s: number, d0: number, d1: number, h0: number, h1: number, dir: number) { const f = this.track.frameAt(s), b = this.pos.length / 3; for (const [d, h] of [[d0, h0], [d1, h0], [d0, h1], [d1, h1]]) { this.track.at(s, d, h, P); this.pos.push(P.x - this.world.x, P.y - this.world.y, P.z - this.world.z); this.nor.push(f.tx * dir, 0, f.tz * dir); this.uv.push(d - d0, h - h0); this.light.at(s, d, h, 0.3, C); this.col.push(encodeLamp(C[0]), encodeLamp(C[1]), encodeLamp(C[2]), C[3]); this.roof.push(0); } if ((d1 > d0) === (dir < 0)) this.idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); else this.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); }
  get empty() { return !this.idx.length; }
  build(mat: THREE.Material): THREE.Mesh {
    const g = new THREE.BufferGeometry(), u8 = new Uint8Array(this.col.length); for (let i = 0; i < u8.length; i++) u8[i] = Math.round(this.col[i] * 255);
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(u8, 4, true)); g.setAttribute('aRoof', new THREE.Float32BufferAttribute(this.roof, 1)); g.setIndex(this.idx);
    g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false; return m;
  }
}
