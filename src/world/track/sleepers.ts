/** Concrete sleepers with clips, long turnout sleepers, and loose stones, all instanced around the camera. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { mulberry } from '../../core/rng';
import { bumps, stoneMaterial, type StoneMaps, stonePatch } from './ballast';
import { bedHeight } from './bed';
import { bridgeAt, bridgesOf, G, openSky, type Track, tracksIn } from './layout';
import { InstPool, placeAt, Solid } from './util';
import { detail } from '../../app/budget';

/** Mono-block body lofted along its length: [z, top y, half width top, half width base]. */
function body(hi: boolean): THREE.BufferGeometry {
  if (!hi) { // only what shows above the stones: top and two slopes, 18 triangles
    const P: number[] = [], z = 1.375, q = (a: number[], b: number[], c: number[], d: number[]) => P.push(...a, ...b, ...c, ...a, ...c, ...d); for (const [z0, z1, y0, y1] of [[-z, -0.7, -0.205, -0.182], [-0.7, 0.7, -0.182, -0.182], [0.7, z, -0.182, -0.205]]) { q([0.08, y0, z0], [-0.08, y0, z0], [-0.08, y1, z1], [0.08, y1, z1]); q([0.125, -0.3, z0], [0.08, y0, z0], [0.08, y1, z1], [0.125, -0.3, z1]); q([-0.08, y0, z0], [-0.125, -0.3, z0], [-0.125, -0.3, z1], [-0.08, y1, z1]); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; }
  const st = hi ? [[1.375, -0.216, 0.078, 0.118], [1.33, -0.199, 0.084, 0.125], [1.05, -0.18, 0.078, 0.125], [0.7, -0.18, 0.078, 0.125], [0.42, -0.206, 0.086, 0.115], [0.15, -0.211, 0.088, 0.11]] : [[1.375, -0.205, 0.08, 0.12], [0.7, -0.182, 0.08, 0.125]]; const rows = [...st, ...st.slice().reverse().map(([z, y, a, b]) => [-z, y, a, b])]; const P: number[] = [], I: number[] = [];
  for (const [z, y, a, b] of rows) for (const [x, h] of [[b, -0.36], [a, y - 0.012], [a - 0.014, y], [-a + 0.014, y], [-a, y - 0.012], [-b, -0.36]]) P.push(x, h, z); const n = 6; for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < n - 1; k++) { const A = i * n + k; I.push(A, A + n, A + n + 1, A, A + n + 1, A + 1); } for (const e of [0, rows.length - 1]) for (let k = 1; k < n - 1; k++) e ? I.push(e * n, e * n + k + 1, e * n + k) : I.push(0, k, k + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const u = g.toNonIndexed(); u.computeVertexNormals(); return u;
}
function clips(S: Solid) { for (const r of [-1, 1]) for (const s of [-1, 1]) for (const o of [-1, 1]) { void s; const z = r * G.railD + o * 0.118, y = -0.15; if (s > 0) continue; S.color('#3a2a22').tube([[-0.05, y, z], [0.04, y, z], [0.078, y + 0.008, z + o * 0.02], [0.05, y + 0.02, z + o * 0.052], [-0.018, y + 0.034, z + o * 0.012], [-0.055, y + 0.022, z - o * 0.04], [-0.01, y + 0.002, z - o * 0.058], [0.036, y, z - o * 0.055]], 0.0102, 26, 6); S.color('#4a3a30').box(0, -0.168, z, 0.09, 0.03, 0.03); } for (const r of [-1, 1]) S.color('#1c1c1e').box(0, -0.175, r * G.railD, 0.14, 0.008, 0.16); }

export class Sleepers {
  readonly root = new THREE.Group(); private pool = new InstPool('sleepers', 1400); private long = new InstPool('sleepersLong', 240); private stones: InstPool | null = null; private last = NaN; private lastH = 0; private lastD = 0; private anchor = { x: 0, y: 0, z: 0 }; private uRange = { value: 8 }; private uOcc = { value: 1 }; private m = new THREE.Matrix4(); private far!: THREE.Mesh; private mat: THREE.MeshStandardMaterial;
  constructor(private ctx: Ctx, maps: StoneMaps) {
    this.root.userData.world = this.anchor; this.root.name = 'trackInst'; ctx.scene.add(this.root); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, name: 'TRK_sleeper' });
    const mat = this.mat, mk = (hi: boolean, c: boolean) => { const S = new Solid().color(hi ? '#a39a8b' : '#8f887b').geo(body(hi)); if (c) clips(S); return S.mesh(mat); }; this.far = mk(false, false); this.far.castShadow = false; this.pool.set([mk(true, true), mk(true, false), this.far], [60, 200, 1200]); this.long.set([mk(true, false)], [240]); this.root.add(this.pool.group, this.long.group);
    if (ctx.quality.tier !== 'low') { const n = ctx.quality.tier === 'ultra' ? 1100 : ctx.quality.tier === 'high' ? 760 : 300, sm = stoneMaterial(ctx, maps, this.uRange, this.uOcc); this.stones = new InstPool('stones', 26, ctx.quality.tier === 'ultra'); const g = [1, 2].map((k) => stonePatch(mulberry(k * 77), n, (d) => bedHeight(d))); this.stones.set(g.map((q) => new THREE.Mesh(q, sm)), [13, 13]); this.root.add(this.stones.group); }
    // The track kit's sleeper replaces the stand-in for the three nearer steps.
    ctx.assets.part('track_kit', 'sleeper').then((h) => { this.pool.set([...h.lods, this.far], [...h.lods.map((_, i) => [60, 110, 260][i]), 1200]); this.kit = true; this.last = NaN; }).catch(() => {});
  }
  private kit = false; /** set when the bridge kit is in: its open decks bring their own sleepers */ openDecks = false;
  /** h: camera above the rails. Beyond the distance where two sleepers fall on the same picture line, modelled ones only flicker, so the bed's own painted ones take over there. */
  ranges(h = 3) { const q = this.ctx.quality, clear = Math.max(15, Math.sqrt(178 * q.pixelRatio * Math.max(0.8, h))), k = (q.lod0Range / 40) * (q.tier === 'medium' ? 0.75 : 1); return { r0: 5.5 * k, r1: 16 * k, r2: 42 * k, far: Math.min(clear, q.tier === 'low' ? 26 + 14 * detail.value : q.tier === 'medium' ? 30 + 25 * detail.value : q.tier === 'high' ? 170 : 240), stone: q.tier === 'medium' ? 4 : q.tier === 'high' ? 7 : 12 }; }
  update(camS: number, camD: number, camH: number) {
    const ctx = this.ctx, R = this.ranges(camH), cam = ctx.camera; cam.getWorldDirection(this.look); const turn0 = InstPool.lean && camH < R.stone && this.look.dot(this.turned) < 0.97; if (!turn0 && Math.abs(camS - this.last) < 1.2 && Math.abs(camH - this.lastH) < 0.5 && Math.abs(camD - this.lastD) < 1) return; this.lastD = camD; this.turned.copy(this.look); cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); this.last = camS; this.lastH = camH; const f = ctx.track.frameAt(camS); if (Math.hypot(f.x - this.anchor.x, f.z - this.anchor.z) > 400) { this.anchor.x = f.x; this.anchor.y = f.y; this.anchor.z = f.z; }
    const tr = tracksIn(ctx.route, camS - R.far, camS + R.far), P = this.pool, m = this.m; P.begin(); this.long.begin(); this.stones?.begin(); this.uRange.value = R.stone; this.uOcc.value = openSky(ctx.route, camS);
    const turn = tr.filter((t) => t.lead); const joined = (t: Track, s: number): number => { for (const l of turn) if (l !== t && s > l.s0 && s < l.s1 && Math.abs(t.d(s) - l.dFrom) < 0.05) { const o = l.d(s) - t.d(s); if (Math.abs(o) > 0.03 && Math.abs(o) < 2.95) return o; } return 0; };
    const decks = bridgesOf(ctx.route).filter((b) => !b.ballasted && b.s1 > camS - R.far && b.s0 < camS + R.far); for (const t of tr) { const i0 = Math.ceil((Math.max(t.s0, camS - R.far) - 0.3) / 0.6), i1 = Math.floor((Math.min(t.s1, camS + R.far) - 0.3) / 0.6);
      for (let i = i0; i <= i1; i++) { const s = 0.3 + i * 0.6, d = t.d(s); if (InstPool.lean && Math.abs(d - camD) > (t.id < 2 ? 30 : 16)) continue; /* a camera in the field sees both main lines */ if (this.openDecks && decks.some((b) => s > b.s0 && s < b.s1)) continue; if (t.lead && Math.abs(d - t.dFrom) < 2.95) continue; const o = joined(t, s), D = Math.hypot(s - camS, Math.max(0, Math.abs(d - camD) - 1.4), camH); if (o) { placeAt(ctx, this.anchor, s, d + o / 2, -0.004, m, { sz: (2.75 + Math.abs(o)) / 2.75 }); this.long.add(0, m); continue; }
        placeAt(ctx, this.anchor, s, d, 0, m, { slope: t.lead ? (t.d(s + 0.5) - t.d(s - 0.5)) : 0 }); if (this.kit) P.add(D < R.r0 ? 0 : D < R.r1 ? 1 : D < R.r2 ? 2 : 3, m); else P.add(D < R.r0 * 1.5 ? 0 : D < R.r2 ? 1 : 2, m); }
      if (this.stones && camH < R.stone && !t.lead && Math.abs(t.d(camS) - camD) < R.stone * 0.75 + 1) for (let i = Math.floor((camS - R.stone) / 2.4); i <= Math.floor((camS + R.stone) / 2.4); i++) { const s = i * 2.4; const br = bridgeAt(ctx.route, s + 1.2, 1.5); if (br && !br.ballasted) continue; placeAt(ctx, this.anchor, s, t.d(s), bumps(s, 0) * 0, m); if (InstPool.lean && !this.seen(m)) continue; this.stones.add(i & 1, m); } }
    P.end(); this.long.end(); this.stones?.end();
  }
  private fr = new THREE.Frustum(); private pm = new THREE.Matrix4(); private ball = new THREE.Sphere(); private turned = new THREE.Vector3(); private look = new THREE.Vector3();
  /** Loose stones are 2,800 triangles a patch, so phones place only the patches in view. */
  private seen(m: THREE.Matrix4) { const o = this.ctx.origin; this.ball.center.set(m.elements[12] + this.anchor.x - o.x, m.elements[13] + this.anchor.y - o.y, m.elements[14] + this.anchor.z - o.z); this.ball.radius = 3.2; return this.fr.intersectsSphere(this.ball); }
  dispose() { this.pool.dispose(); this.long.dispose(); this.stones?.dispose(); this.ctx.scene.remove(this.root); }
}
