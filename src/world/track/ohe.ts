/** 25 kV overhead line: masts or portals every 54 m, cantilevers with alternating stagger, sagging catenary, droppers, feeder and earth wire. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { bridgeAt, G, stationSpans, type Track, tracksIn, tunnelsOf } from './layout';
import { Builder, disposeTree, InstPool, placeAt, Solid } from './util';

const BEAM = 8.55, SPANS = 4;
interface Support { m: number; s: number; kind: 'mast' | 'portal' | 'tunnel'; dL: number; dR: number; tracks: Track[] }

/** Wires as camera-facing ribbons. Never thinner than about a pixel; what is lost in width is taken out of opacity, so they thin out instead of flickering. */
function wireMaterial(u: { uPx: { value: number }; uSun: { value: THREE.Color }; uAmb: { value: THREE.Color }; uSunV: { value: THREE.Vector3 } }) {
  return new THREE.ShaderMaterial({ name: 'TRK_wire', transparent: true, depthWrite: false, fog: true, side: THREE.DoubleSide, uniforms: { ...THREE.UniformsLib.fog, ...u } as never,
    vertexShader: `attribute vec3 aDir; attribute vec3 aW; uniform float uPx; varying float vA; varying float vX; varying vec3 vN; varying vec3 vB; varying vec3 vD; varying float vK;\n#include <fog_pars_vertex>
      void main(){ vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); vec3 t = normalize((modelViewMatrix * vec4(aDir, 0.0)).xyz), v = normalize(-mvPosition.xyz), b = cross(t, v); float l = length(b); b = l > 1e-4 ? b / l : vec3(0.0, 1.0, 0.0);
        float minR = 0.62 * uPx * -mvPosition.z, r = max(aW.y, minR); vA = min(1.0, aW.y / max(r, 1e-6)); vA = pow(vA, 0.8); vX = aW.x; vN = v; vB = b; vD = t; vK = aW.z; mvPosition.xyz += b * aW.x * r; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: `uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunV; varying float vA; varying float vX; varying vec3 vN; varying vec3 vB; varying vec3 vD; varying float vK;\n#include <common>\n#include <fog_pars_fragment>
      void main(){ vec3 n = normalize(vN * sqrt(max(0.0, 1.0 - vX * vX)) + vB * vX); vec3 alb = vK > 0.5 ? vec3(0.34, 0.35, 0.36) : vec3(0.17, 0.12, 0.085); vec3 H = normalize(uSunV + vN); float th = dot(vD, H); float sp = pow(sqrt(max(0.0, 1.0 - th * th)), 90.0);
        vec3 c = alb * (uAmb * 0.7 + uSun * max(dot(n, uSunV), 0.0) * 0.318) + uSun * sp * 0.05 * alb * 3.0; gl_FragColor = vec4(c, vA);
        #include <fog_fragment>
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
}
type P3 = [number, number, number];
function ribbon(B: Builder, pts: P3[], r: number, k: number) { const base = B.count, n = pts.length; for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], p = pts[i]; for (const s of [-1, 1]) { B.v(p[0], p[1], p[2], 0, 1, 0); B.a('aDir', b[0] - a[0], b[1] - a[1], b[2] - a[2]); B.a('aW', s, r, k); } } for (let i = 0; i < n - 1; i++) { const q = base + i * 2; B.quad(q, q + 1, q + 3, q + 2); } }

export class Overhead {
  readonly root = new THREE.Group(); private u = { uPx: { value: 0.001 }, uSun: { value: new THREE.Color() }, uAmb: { value: new THREE.Color() }, uSunV: { value: new THREE.Vector3() } }; private wire = wireMaterial(this.u); private cells = new Map<string, { group: THREE.Group; used: number }>(); private tick = 0; private anchor = { x: 0, y: 0, z: 0 }; private last = NaN; private m = new THREE.Matrix4(); private sup = new Map<number, Support>();
  private pools: Record<'mast' | 'lattice' | 'cant' | 'cantB' | 'upright' | 'beam' | 'end' | 'drop' | 'feeder' | 'bracket', InstPool>; private zone: [number, number, number, number, boolean][] = [];
  constructor(private ctx: Ctx) {
    this.root.userData.world = this.anchor; this.root.name = 'ohe'; ctx.scene.add(this.root); const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.5, name: 'TRK_ohe' }); const pool = (n: string, cap: number) => { const p = new InstPool(n, cap); this.root.add(p.group); return p; };
    this.pools = { mast: pool('mast', 160), lattice: pool('lattice', 60), cant: pool('cant', 220), cantB: pool('cantB', 220), upright: pool('upright', 80), beam: pool('beam', 420), end: pool('end', 80), drop: pool('drop', 160), feeder: pool('feeder', 200), bracket: pool('bracket', 60) };
    this.standIns(mat); const caps = [14, 40, 400];
    const kit: [keyof Overhead['pools'], string][] = [['mast', 'mast'], ['lattice', 'mast_lattice'], ['cant', 'cantilever'], ['cantB', 'cantilever_b'], ['upright', 'portal_upright'], ['beam', 'portal_beam'], ['end', 'portal_end'], ['drop', 'drop_arm']];
    for (const [k, part] of kit) ctx.assets.part('ohe_kit', part).then((h) => { this.pools[k].setHandle(h, caps); this.last = NaN; }).catch(() => {});
    // Where portals replace masts: station limits and turnout throats.
    for (const q of stationSpans(ctx.route)) { const dMin = Math.min(...q.platforms.map((p) => p.dMin), 0), dMax = Math.max(...q.platforms.map((p) => p.dMax), G.line); this.zone.push([q.s0 - 12, q.s1 + 12, dMin + 0.7, dMax - 0.7 < G.line + 4 ? G.line + G.mastD : dMax - 0.7, true]); }
  }
  /** Simple versions, used until the overhead kit has loaded. Same origins as the kit. */
  private standIns(mat: THREE.Material) {
    const st = '#8b8f92', P = this.pools; const mast = new Solid().color(st).box(0, 3.75, 0, 0.012, 9, 0.15).box(0, 3.75, 0.076, 0.15, 9, 0.011).box(0, 3.75, -0.076, 0.15, 9, 0.011).color('#9b958a').box(0, -0.75, 0, 0.7, 0.5, 0.7).color('#c79a12').box(0.0, 1.55, -0.09, 0.2, 0.25, 0.006); P.mast.set([mast.mesh(mat)]); P.lattice.set([mast.mesh(mat)]);
    const cant = (y: number) => new Solid().color(st).rod([0, 5.72, -0.6], [0, 7.1, -3.25], 0.024).rod([0, 7.45, -0.6], [0, 7.1, -3], 0.017).rod([0, 6.05, -0.9], [0, 6.12, -3.4], 0.017).color('#5a241a').insulator([0, 5.72, -0.12], [0, 6.02, -0.66], 9, 0.09).insulator([0, 7.45, -0.12], [0, 7.4, -0.66], 9, 0.08).color('#b9bcc0').rod([0, 5.93, y > 3.1 ? -2.3 : -3.8], [0, 5.62, -y], 0.014).mesh(mat); P.cant.set([cant(3.3)]); P.cantB.set([cant(2.9)]);
    const lat = (S: Solid, L: number, w: number, h: number, ax: (a: number, b: number, c: number) => P3) => { for (const a of [-1, 1]) for (const b of [-1, 1]) S.rod(ax(-L / 2, (a * w) / 2, (b * h) / 2), ax(L / 2, (a * w) / 2, (b * h) / 2), 0.03, 4); const n = Math.round(L / 0.45); for (let i = 0; i < n; i++) for (const b of [-1, 1]) { const s = i & 1 ? 1 : -1, x0 = -L / 2 + (i * L) / n, x1 = x0 + L / n; S.rod(ax(x0, (s * w) / 2, (b * h) / 2), ax(x1, (-s * w) / 2, (b * h) / 2), 0.014, 4).rod(ax(x0, (b * w) / 2, (s * h) / 2), ax(x1, (b * w) / 2, (-s * h) / 2), 0.014, 4); } return S; };
    P.upright.set([lat(new Solid().color(st), 9.4, 0.3, 0.45, (a, b, c) => [b, a + 4.05, c]).mesh(mat)]); P.beam.set([lat(new Solid().color(st), 2.65, 0.3, 0.45, (a, b, c) => [b, BEAM + c, a]).mesh(mat)]); P.end.set([lat(new Solid().color(st), 0.85, 0.3, 0.45, (a, b, c) => [b, BEAM + c, -0.62 + a]).mesh(mat)]);
    const thin = (S: Solid) => S.mesh(mat); for (const k of ['mast', 'lattice'] as const) P[k].set([mast.mesh(mat), mast.mesh(mat), thin(new Solid().color(st).box(0, 3.75, 0, 0.13, 9, 0.13))]);
    P.upright.set([lat(new Solid().color(st), 9.4, 0.3, 0.45, (a, b, c) => [b, a + 4.05, c]).mesh(mat), lat(new Solid().color(st), 9.4, 0.3, 0.45, (a, b, c) => [b, a + 4.05, c]).mesh(mat), thin(new Solid().color(st).box(0, 4.05, 0.2, 0.06, 9.4, 0.06).box(0, 4.05, -0.2, 0.06, 9.4, 0.06))]); P.beam.set([lat(new Solid().color(st), 2.65, 0.3, 0.45, (a, b, c) => [b, BEAM + c, a]).mesh(mat), lat(new Solid().color(st), 2.65, 0.3, 0.45, (a, b, c) => [b, BEAM + c, a]).mesh(mat), thin(new Solid().color(st).box(0, BEAM + 0.2, 0, 0.06, 0.06, 2.65).box(0, BEAM - 0.2, 0, 0.06, 0.06, 2.65))]);
    P.bracket.set([new Solid().color('#7d8487').box(0, -0.9, 0.05, 1, 0.12, 1.1).box(0, -0.62, 0.05, 1, 0.05, 1.1).box(-0.45, -0.76, -0.3, 0.05, 0.3, 1.9).box(0.45, -0.76, -0.3, 0.05, 0.3, 1.9).rod([-0.45, -0.95, 0.4], [-0.45, -1.9, -1.1], 0.05, 6).rod([0.45, -0.95, 0.4], [0.45, -1.9, -1.1], 0.05, 6).mesh(mat)]);
    P.drop.set([new Solid().color(st).box(0, 6.8, 0, 0.15, 3, 0.15).mesh(mat)]); P.feeder.set([new Solid().color(st).box(0, 8.2, 0.42, 0.07, 0.07, 0.9).color('#5a241a').insulator([0, 8.24, 0.8], [0, 8.66, 0.8], 6, 0.075).mesh(mat)]);
  }
  private support(m: number): Support {
    let q = this.sup.get(m); if (q) return q; const s = m * G.mast, r = this.ctx.route, tr = tracksIn(r, s, s + 0.01).sort((a, b) => a.d(s) - b.d(s)), z = this.zone.find((v) => s > v[0] && s < v[1]); const lo = tr.length ? tr[0].d(s) : 0, hi = tr.length ? tr[tr.length - 1].d(s) : G.line;
    const wide = tr.length > 2 || hi - lo > 6; const kind = tunnelsOf(r).some((t) => s > t.s0 - 4 && s < t.s1 + 4) || bridgeAt(r, s, 2)?.kind === 'truss' ? 'tunnel' : z || wide ? 'portal' : 'mast'; q = { m, s, kind, dL: Math.min(lo - G.mastD, z ? z[2] : 99), dR: Math.max(hi + G.mastD, z ? z[3] : -99), tracks: tr }; this.sup.set(m, q); if (this.sup.size > 400) this.sup.delete(this.sup.keys().next().value!); return q;
  }
  private stagger(m: number, t: Track, kind: Support['kind']) { const far = m % 2 === 0 ? 0.2 : -0.2; return kind === 'mast' && t.id === 1 ? -far : far; }
  private buildCell(k: number, lod: number) {
    const ctx = this.ctx, a = k * SPANS, f = ctx.track.frameAt((a + SPANS / 2) * G.mast), o = { x: f.x, y: f.y, z: f.z }, B = new Builder({ aDir: 3, aW: 3 }), q = { x: 0, y: 0, z: 0 }; const at = (s: number, d: number, h: number): P3 => { ctx.track.at(s, d, h, q); return [q.x - o.x, q.y - o.y, q.z - o.z]; }; const len = ctx.track.length;
    for (let m = a; m < a + SPANS; m++) { const A = this.support(m), C = this.support(m + 1); if (C.s < -300 || A.s > len + 300) continue; const s0 = A.s, s1 = C.s, eA = A.kind === 'tunnel' ? 0.7 : 1.4, eC = C.kind === 'tunnel' ? 0.7 : 1.4, nC = lod ? 5 : 12;
      for (const t of tracksIn(ctx.route, s0 + 0.1, s1 - 0.1)) { const e0 = Math.max(s0, t.s0), e1 = Math.min(s1, t.s1); if (e1 - e0 < 5) continue; const dA = t.d(e0) + this.stagger(m, t, A.kind), dC = t.d(e1) + this.stagger(m + 1, t, C.kind), PA = at(e0, dA, G.contact), PC = at(e1, dC, G.contact), QA = at(e0, t.d(e0), G.contact + eA), QC = at(e1, t.d(e1), G.contact + eC), L = e1 - e0;
        const mix = (p: P3, r: P3, u: number, dy: number): P3 => [p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u + dy, p[2] + (r[2] - p[2]) * u]; const sagC = 0.03 * (L / 54) ** 2, sagM = Math.min((eA + eC) / 2 - 0.25, 0.92 * (L / 54) ** 2);
        const con = (u: number) => mix(PA, PC, u, -4 * sagC * u * (1 - u)), cat = (u: number) => mix(QA, QC, u, -4 * sagM * u * (1 - u)); const cp: P3[] = [], mp: P3[] = []; for (let i = 0; i <= (lod ? 2 : 6); i++) cp.push(con(i / (lod ? 2 : 6))); for (let i = 0; i <= nC; i++) mp.push(cat(i / nC)); ribbon(B, cp, 0.0062, 0); ribbon(B, mp, 0.0055, 0);
        if (!lod) { const n = Math.round(L / 6.2); for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; ribbon(B, [con(u), cat(u)], 0.0026, 0); } } }
      // Feeder on the mast tops of both sides, earth wire below it.
      if (A.kind !== 'tunnel' && C.kind !== 'tunnel') for (const side of [-1, 1]) { const da = side < 0 ? A.dL : A.dR, dc = side < 0 ? C.dL : C.dR; const line = (h: number, off: number, sag: number, r: number) => { const p0 = at(s0, da + side * off, h), p1 = at(s1, dc + side * off, h), pts: P3[] = [], n = lod ? 4 : 10; for (let i = 0; i <= n; i++) { const u = i / n; pts.push([p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - 4 * sag * u * (1 - u), p0[2] + (p1[2] - p0[2]) * u]); } ribbon(B, pts, r, 1); }; line(8.7, 0.8, 0.85, 0.0085); line(7.99, 0.27, 0.6, 0.0055); } }
    const g = B.build(), group = new THREE.Group(); group.userData.world = o; if (g) { const mesh = new THREE.Mesh(g, this.wire); mesh.renderOrder = 5; group.add(mesh); } ctx.scene.add(group); return { group, used: this.tick };
  }
  update(camS: number, all: boolean) {
    const ctx = this.ctx, tier = ctx.quality.tier, R = tier === 'low' ? 420 : tier === 'medium' ? 750 : tier === 'high' ? 1200 : 1800, near = tier === 'low' ? 90 : tier === 'medium' ? 150 : 330; this.tick++; const e = ctx.env; this.u.uPx.value = (2 * Math.tan((ctx.camera.fov * Math.PI) / 360)) / Math.max(1, ctx.renderer.domElement.height); this.u.uSun.value.copy(e.sunColor).multiplyScalar(e.sunIntensity * Math.max(0, Math.min(1, e.sunDir.y * 8 + 0.4))); if (e.night > 0.5) this.u.uSun.value.setRGB(0.5, 0.6, 0.8).multiplyScalar(e.moonIntensity); this.u.uAmb.value.copy(e.horizon).lerp(e.zenith, 0.35).multiplyScalar(e.night > 0.5 ? 0.5 : 0.8); this.u.uSunV.value.copy(e.night > 0.5 ? e.moonDir : e.sunDir).transformDirection(ctx.camera.matrixWorldInverse);
    const L = SPANS * G.mast; let built = 0; for (let k = Math.floor((camS - R) / L); k <= Math.floor((camS + R) / L); k++) { const d = Math.max(0, k * L - camS, camS - (k + 1) * L), lod = d < near ? 0 : 1, key = `${k}:${lod}`, alt = this.cells.get(`${k}:${1 - lod}`); let c = this.cells.get(key); if (!c && (all || (built < 1 && !(built++)))) this.cells.set(key, (c = this.buildCell(k, lod))); if (c) c.used = this.tick; else if (alt) alt.used = this.tick; }
    for (const [k, c] of this.cells) { c.group.visible = c.used === this.tick; if (this.tick - c.used > 200) { ctx.scene.remove(c.group); disposeTree(c.group); this.cells.delete(k); } }
    if (Math.abs(camS - this.last) < 5) return; this.last = camS; const f = ctx.track.frameAt(camS); this.anchor.x = f.x; this.anchor.y = f.y; this.anchor.z = f.z; const P = this.pools, k = (ctx.quality.lod0Range / 40) * (InstPool.lean ? 0.5 : 1), m = this.m; for (const p of Object.values(P)) p.begin(); const put = (p: InstPool, s: number, d: number, flip = false, lod = 0) => { placeAt(ctx, this.anchor, s, d, 0, m, { flip, pitch: false }); p.add(lod, m); };
    for (let i = Math.ceil((camS - R) / G.mast); i <= Math.floor((camS + R) / G.mast); i++) { const q = this.support(i), D = Math.abs(q.s - camS), lod = D < 34 * k ? 0 : D < 130 * k ? 1 : 2; if (q.s < -200 || q.s > ctx.track.length + 200 || q.kind === 'tunnel') continue; const far = i % 2 === 0;
      if (q.kind === 'mast') { const mp = Math.floor(i / 40) % 3 === 1 ? P.lattice : P.mast; put(mp, q.s, q.dL, true, lod); put(mp, q.s, q.dR, false, lod); if (bridgeAt(ctx.route, q.s)) { put(P.bracket, q.s, q.dL, true); put(P.bracket, q.s, q.dR); } const c = far ? P.cant : P.cantB; put(c, q.s, q.dL, true, lod); put(c, q.s, q.dR, false, lod); put(P.feeder, q.s, q.dL, true); put(P.feeder, q.s, q.dR, false); }
      else { put(P.upright, q.s, q.dL, true, lod); put(P.upright, q.s, q.dR, false, lod); put(P.end, q.s, q.dL, true, lod); put(P.end, q.s, q.dR, false, lod); const a = q.dL + 1.05, W = q.dR - 1.05 - a, n = Math.max(1, Math.round(W / 2.65)); for (let j = 0; j < n; j++) { placeAt(ctx, this.anchor, q.s, a + ((j + 0.5) * W) / n, 0, m, { pitch: false, sz: W / n / 2.65 }); P.beam.add(lod, m); }
        for (const t of q.tracks) { const d = t.d(q.s); put(P.drop, q.s, d - G.mastD, true, lod); put(far ? P.cant : P.cantB, q.s, d - G.mastD, true, lod); } put(P.feeder, q.s, q.dL, true); put(P.feeder, q.s, q.dR, false); } }
    for (const p of Object.values(P)) p.end();
  }
  dispose() { for (const c of this.cells.values()) { this.ctx.scene.remove(c.group); disposeTree(c.group); } this.cells.clear(); this.ctx.scene.remove(this.root); for (const p of Object.values(this.pools)) p.dispose(); }
}
