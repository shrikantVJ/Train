/** Track in one-dimensional tiles: 48 m near, 192 m further, 768 m to the horizon. A coarse tile stays until its finer children are built, so nothing pops or gaps. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { bedForCell } from './bed';
import { detail } from '../../app/budget';
import { tracksIn } from './layout';
import { railsForCell } from './rails';
import { Builder, disposeTree } from './util';

const SIZE = [48, 192, 768];
interface Cell { key: string; lod: number; i: number; group: THREE.Group; used: number }
export class TrackCells {
  private cells = new Map<string, Cell>(); private tick = 0; private want: { lod: number; i: number; d: number }[] = [];
  constructor(private ctx: Ctx, private bed: THREE.Material, private rail: THREE.Material) {}
  private near() { const t = this.ctx.quality.tier; return t === 'low' ? [12, 120, 1300] : t === 'medium' ? [20, 190, 2200] : t === 'high' ? [60, 380, 3600] : [90, 560, 5000]; }
  private job: { key: string; run: Generator<void, Cell> } | null = null;
  private *make(lod: number, i: number): Generator<void, Cell> {
    const ctx = this.ctx, L = SIZE[lod], a = i * L, b = a + L, f = ctx.track.frameAt(a + L / 2), o = { x: f.x, y: f.y, z: f.z }, group = new THREE.Group(); group.userData.world = o; group.name = `track${lod}:${i}`;
    const tr = tracksIn(ctx.route, a, b), sBase = Math.floor(a / 768) * 768; const B = new Builder({ aT: 4, aS: 4, color: 4 }); yield* bedForCell(ctx, B, o, tr, a, b, sBase, lod); const g = B.build(); yield; if (g) { if (lod === 0) g.computeVertexNormals(); const m = new THREE.Mesh(g, this.bed); m.receiveShadow = true; m.userData.track = 'bed'; group.add(m); } yield;
    if (lod < 2) { const R = new Builder({ aT: 4, color: 4 }); yield* railsForCell(ctx, R, o, tr, a, b, sBase, lod); const r = R.build(); if (r) { const m = new THREE.Mesh(r, this.rail); m.castShadow = lod === 0 && ctx.quality.shadowCascades > 1; m.receiveShadow = true; group.add(m); } }
    ctx.scene.add(group); const c = { key: `${lod}:${i}`, lod, i, group, used: this.tick }; this.cells.set(c.key, c); return c;
  }
  private build(lod: number, i: number): Cell { const r = this.make(lod, i); for (;;) { const q = r.next(); if (q.done) return q.value; } }
  /** Work on the most urgent missing tile for about 2 ms. */
  private step(lod: number, i: number): Cell | null { const key = `${lod}:${i}`; if (!this.job) this.job = { key, run: this.make(lod, i) }; const t = performance.now(); do { const q = this.job.run.next(); if (q.done) { this.job = null; return q.value; } } while (performance.now() - t < 2); return null; }
  /** camS: chainage under the camera; h: how far the camera is from the line */
  update(camS: number, h: number, all: boolean) {
    this.tick++; const [n0, n1, r2] = this.near(), q = Math.sqrt(detail.value), r0 = n0 * q, r1 = n1 * q, len = this.ctx.track.length + 400; this.want.length = 0; const show: Cell[] = [];
    const dist = (lod: number, i: number) => Math.hypot(Math.max(0, i * SIZE[lod] - camS, camS - (i + 1) * SIZE[lod]), h), have = (lod: number, i: number) => this.cells.get(`${lod}:${i}`);
    const visit = (lod: number, i: number): boolean => { // true when this tile's area is fully covered by built cells
      if ((i + 1) * SIZE[lod] < -400 || i * SIZE[lod] > len) return true; const d = dist(lod, i), split = lod > 0 && d < (lod === 2 ? r1 : r0), c = have(lod, i);
      if (split) { const mark = show.length; let ok = true; for (let k = 0; k < 4; k++) ok = visit(lod - 1, i * 4 + k) && ok; if (ok) return true; if (c) { show.length = mark; show.push(c); return true; } return false; }
      if (c) { show.push(c); return true; } if (all) { show.push(this.build(lod, i)); return true; } this.want.push({ lod, i, d }); const kids: Cell[] = []; if (lod > 0) for (let k = 0; k < 4; k++) { const q = have(lod - 1, i * 4 + k); if (q) kids.push(q); } show.push(...kids); return kids.length === 4; };
    for (let i = Math.floor((camS - r2) / 768); i <= Math.floor((camS + r2) / 768); i++) visit(2, i);
    if (this.want.length) { let best = this.want[0]; for (const w of this.want) if (w.d - w.lod < best.d - best.lod) best = w; const c = this.step(best.lod, best.i); if (c) show.push(c); }
    for (const c of show) c.used = this.tick; for (const c of this.cells.values()) { c.group.visible = c.used === this.tick; if (this.tick - c.used > 240) { this.ctx.scene.remove(c.group); disposeTree(c.group); this.cells.delete(c.key); } }
  }
  clear() { this.job = null; for (const c of this.cells.values()) { this.ctx.scene.remove(c.group); disposeTree(c.group); } this.cells.clear(); }
}
