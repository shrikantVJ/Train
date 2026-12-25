/** Small modelling kit for the parts built in code: walls, slabs, roofs, tubes and cut-out cards, written straight into the shared vertex format. Front is +X, up is +Y. */
import * as THREE from 'three';
import { pack } from './kit';

export type V3 = [number, number, number];
/** A tiling surface (layer, metres per repeat) or a picture (layer, u0, v0, u1, v1). kind: see SURF. */
export interface Skin { layer: number; rep?: number; uv?: [number, number, number, number]; kind?: number; rough?: number; metal?: number }
/** aSurf.w below 30: 10 cut out by the array's alpha, 20 a facade whose lit twin is the next layer, 25 one opening, same twin. Above 30 are the lamps of the model kits. */
export const SURF = { cut: 10, facade: 20, open: 25, bulb: 60 } as const;
const u8 = (v: number) => Math.max(0, Math.min(255, Math.round(v * 255))), C = new THREE.Color();
export interface Look { c?: string; /** sky seen at the bottom and top edge, 0..1 */ ao?: [number, number]; seg?: number; dy?: number; n?: V3 }

export class Solid {
  private P: number[] = []; private N: number[] = []; private U: number[] = []; private T: number[] = []; private S: number[] = []; private L: number[] = []; private I: number[] = []; private lamps: { p: V3; c: THREE.Color; r: number }[] = [];
  /** Offset and quarter turns for whatever is drawn next. */
  ox = 0; oy = 0; oz = 0; turn = 0;
  get tris() { return this.I.length / 3; }
  private vert(p: V3, n: V3, u: number, v: number, s: Skin, ao: number) { const c = Math.cos(this.turn), q = Math.sin(this.turn), r = (a: V3): V3 => [a[0] * c + a[2] * q, a[1], -a[0] * q + a[2] * c], w = r(p), m = r(n); this.P.push(w[0] + this.ox, w[1] + this.oy, w[2] + this.oz); this.N.push(m[0] * 127, m[1] * 127, m[2] * 127, 0); this.U.push(u, v); this.T.push(u8(Math.sqrt(C.r)), u8(Math.sqrt(C.g)), u8(Math.sqrt(C.b)), 255); this.S.push(s.layer, u8(s.rough ?? 0.92), u8(s.metal ?? 0), s.kind ?? 0); this.L.push(0, 0, 0, u8(ao)); }
  /** Four corners: bottom left, bottom right, top right, top left as seen from outside. */
  quad(a: V3, b: V3, c: V3, d: V3, s: Skin, o: Look = {}, both = false) {
    C.set(o.c ?? '#ffffff'); const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], w = Math.hypot(...e1), h = Math.hypot(...e2); let n: V3 = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; const l = Math.hypot(...n) || 1; n = o.n ?? [n[0] / l, n[1] / l, n[2] / l];
    const uv = s.uv ?? [0, h / (s.rep ?? 1), w / (s.rep ?? 1), 0], ao = o.ao ?? [1, 1], seg = o.seg ?? 0, nx = seg ? Math.max(1, Math.round(w / seg)) : 1, ny = seg ? Math.max(1, Math.round(h / seg)) : 1, k = this.P.length / 3;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, v = j / ny, p = [0, 1, 2].map((q) => (a[q] * (1 - u) + b[q] * u) * (1 - v) + (d[q] * (1 - u) + c[q] * u) * v) as V3; this.vert(p, n, uv[0] + (uv[2] - uv[0]) * u, uv[1] + (uv[3] - uv[1]) * v, s, ao[0] + (ao[1] - ao[0]) * v); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const q = k + j * (nx + 1) + i, r = q + nx + 1; this.I.push(q, q + 1, r + 1, q, r + 1, r); if (both) this.I.push(q, r + 1, q + 1, q, r, r + 1); }
  }
  /** Upright panel: bottom centre, side it faces (0 +X, 1 +Z, 2 -X, 3 -Z), width, height. */
  panel(x: number, y: number, z: number, side: number, w: number, h: number, s: Skin, o: Look = {}, both = false) { const n = [[1, 0], [0, 1], [-1, 0], [0, -1]][side & 3], r = [n[1], -n[0]], q = w / 2; this.quad([x - r[0] * q, y, z - r[1] * q], [x + r[0] * q, y, z + r[1] * q], [x + r[0] * q, y + h, z + r[1] * q], [x - r[0] * q, y + h, z - r[1] * q], s, o, both); }
  /** Box by centre of its base. skip: letters of the sides left out (x X z Z b t). */
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, s: Skin, o: Look = {}, skip = 'b') { const a = sx / 2, b = sz / 2, k = { ...o, ao: o.ao ?? [0.82, 1] as [number, number] }, t = { ...o, ao: [1, 1] as [number, number] }; if (!skip.includes('X')) this.panel(x + a, y, z, 0, sz, sy, s, k); if (!skip.includes('x')) this.panel(x - a, y, z, 2, sz, sy, s, k); if (!skip.includes('Z')) this.panel(x, y, z + b, 1, sx, sy, s, k); if (!skip.includes('z')) this.panel(x, y, z - b, 3, sx, sy, s, k); if (!skip.includes('t')) this.quad([x + a, y + sy, z + b], [x + a, y + sy, z - b], [x - a, y + sy, z - b], [x - a, y + sy, z + b], s, t); if (!skip.includes('b')) this.quad([x - a, y, z + b], [x - a, y, z - b], [x + a, y, z - b], [x + a, y, z + b], s, { ...o, ao: [0.4, 0.4] }); }
  /** Straight bar between two points, square section. */
  bar(a: V3, b: V3, t: number, s: Skin, o: Look = {}, n = 4) { C.set(o.c ?? '#ffffff'); const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = new THREE.Vector3().crossVectors(d, Math.abs(d.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0)).normalize(), v = new THREE.Vector3().crossVectors(d, u), k = this.P.length / 3, len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / (s.rep ?? 1); for (let i = 0; i <= n; i++) { const q = (i / n) * Math.PI * 2 + 0.785, m: V3 = [u.x * Math.cos(q) + v.x * Math.sin(q), u.y * Math.cos(q) + v.y * Math.sin(q), u.z * Math.cos(q) + v.z * Math.sin(q)]; for (const [e, w] of [[a, 0], [b, len]] as [V3, number][]) this.vert([e[0] + m[0] * t, e[1] + m[1] * t, e[2] + m[2] * t], m, i / n, w, s, 1); } for (let i = 0; i < n; i++) { const q = k + i * 2; this.I.push(q, q + 1, q + 3, q, q + 3, q + 2); } }
  /** Turned body, base at y; profile of [radius, height]. */
  lathe(x: number, y: number, z: number, prof: [number, number][], s: Skin, o: Look = {}, n = 10) { C.set(o.c ?? '#ffffff'); const k = this.P.length / 3; prof.forEach(([r, h], j) => { const p = prof[Math.max(0, j - 1)], q = prof[Math.min(prof.length - 1, j + 1)], dr = q[0] - p[0], dh = q[1] - p[1], l = Math.hypot(dr, dh) || 1; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2; this.vert([x + Math.cos(a) * r, y + h, z + Math.sin(a) * r], [Math.cos(a) * dh / l, -dr / l, Math.sin(a) * dh / l], (i / n) * 3, h / (s.rep ?? 1), s, 0.8 + 0.2 * j / prof.length); } }); for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < n; i++) { const q = k + j * (n + 1) + i, r = q + n + 1; this.I.push(q, r + 1, q + 1, q, r, r + 1); } }
  /** Card with a cut-out picture, seen from both sides, lit like the ground it stands on. */
  card(x: number, y: number, z: number, yaw: number, w: number, h: number, s: Skin, o: Look = {}) { const a = Math.cos(yaw) * w / 2, b = Math.sin(yaw) * w / 2; this.quad([x - a, y, z - b], [x + a, y, z + b], [x + a, y + h, z + b], [x - a, y + h, z - b], s, { n: [0, 1, 0], ...o }, true); }
  /** A lamp that washes everything already built around it. */
  lamp(p: V3, color: string, r: number) { this.lamps.push({ p, c: new THREE.Color(color), r }); }
  done(): THREE.BufferGeometry { for (const q of this.lamps) for (let i = 0; i < this.P.length / 3; i++) { const dx = q.p[0] - this.P[i * 3], dy = q.p[1] - this.P[i * 3 + 1], dz = q.p[2] - this.P[i * 3 + 2], d = Math.hypot(dx, dy, dz) + 0.01; if (d > q.r * 3) continue; const k = Math.max(0.08, (dx * this.N[i * 4] + dy * this.N[i * 4 + 1] + dz * this.N[i * 4 + 2]) / d / 127 * 0.75 + 0.25) / (1 + (d * d * 5) / (q.r * q.r)) * Math.max(0, 1 - d / (q.r * 3)); this.L[i * 4] = Math.min(255, this.L[i * 4] + Math.sqrt(q.c.r * k) * 255); this.L[i * 4 + 1] = Math.min(255, this.L[i * 4 + 1] + Math.sqrt(q.c.g * k) * 255); this.L[i * 4 + 2] = Math.min(255, this.L[i * 4 + 2] + Math.sqrt(q.c.b * k) * 255); } return pack(this.P, this.N, this.U, this.T, this.S, this.L, this.I); }
}
