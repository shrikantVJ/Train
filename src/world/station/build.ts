import * as THREE from 'three';
import type { Ctx, StationLayout, TrackFrame } from '../../core/contracts';
import { hash2, mulberry } from '../../core/rng';
import { patchBaked } from '../../assets/bakedLight';
import type { StationSpan } from '../track/layout';
import { LightField, type Lamp } from './light';
import type { createMats } from './mats';
import type { Parts } from './parts';
import { LOCO, PITCH, PLAT_H, planStation, type PlatformPlan, type StationPlan } from './plan';
import type { Placed, PoolGroup, ScreenQuad } from './pool';
import { RibbonBuilder } from './ribbon';
import { canvasTexture, drawNameAtlas, LED, LedAtlas, loadFonts, NAME_RECT, PF_RECT, QuadMesh, type Rect, WIDE_RECT } from './signs';

/** Underside of the kit's curved roof above the platform, q metres from the edge. */
const arcz = (q: number) => { const t = ((q + 0.35) / 10.35) * 2 - 1; return 4.55 + 1.45 * (1 - t * t); };
const fan = (i: number): NonNullable<Placed['move']> => (p, t) => { const a = t * (5.2 + (i % 5) * 0.35) + i, c = Math.cos(a), s = Math.sin(a); p.m[0] = c; p.m[2] = -s; p.m[8] = s; p.m[10] = c; return true; };
/** Lamp rows of each roof kind, matching the fittings modelled in stn_kit (distance from the platform edge, along-track pitch). */
const ROOFS = {
  peb: { part: 'roof_peb_12', len: 12, rows: [1.5, 5.4, 9.0] as [number, number, number], pitch: 3, h: 4.62, i: 2.5, c: [0.9, 0.97, 1.06], q: [-0.3, 10] },
  terminal: { part: 'roof_peb_12', len: 12, rows: [1.5, 5.4, 9.0] as [number, number, number], pitch: 3, h: 4.62, i: 2.5, c: [0.9, 0.97, 1.06], q: [-0.3, 10] },
  shelters: { part: 'roof_shelter_6', len: 6, rows: [3.1, 6.9, 99] as [number, number, number], pitch: 3, h: 3.65, i: 2.2, c: [0.92, 0.97, 1.02], q: [1.8, 8.2] },
  heritage: { part: 'roof_heritage_12', len: 12, rows: [2.6, 7.4, 99] as [number, number, number], pitch: 3, h: 3.4, i: 2.4, c: [1.12, 0.8, 0.48], q: [-0.15, 10] },
};
const F = {} as TrackFrame, V = new THREE.Vector3(), L4 = new Float32Array(4);
export interface Station { span: StationSpan; plan: StationPlan; layout: StationLayout; platformNo: string; group: THREE.Group; pool: PoolGroup; light: LightField; led: LedAtlas | null; ready: boolean; disposed: boolean; ourFace: PlatformPlan; dispose(): void }

export function createStation(ctx: Ctx, span: StationSpan, platformNo?: string): Station {
  const plan = planStation(span), f = ctx.track.frameAt(plan.mid), group = new THREE.Group(); group.name = `station_${span.code}`; group.userData.world = { x: f.x, y: f.y, z: f.z }; const ours = plan.platforms.find((p) => p.ours) ?? plan.platforms[0];
  const st: Station = { span, plan, layout: span.layout, platformNo: platformNo ?? String(ours.no), group, pool: { x: f.x, y: f.y, z: f.z, list: new Map() }, light: new LightField(), led: null, ready: false, disposed: false, ourFace: ours,
    dispose() { st.disposed = true; group.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh || (o as THREE.Points).isPoints) m.geometry.dispose(); }); for (const t of (group.userData.own ?? []) as { dispose(): void }[]) t.dispose(); group.removeFromParent(); } };
  return st;
}

/** Builds a station in small steps; the caller runs as many steps per frame as its time budget allows. */
export function* buildStation(ctx: Ctx, st: Station, tiled: ReturnType<typeof createMats>, parts: Parts): Generator<void> {
  const { plan, light, group, layout: l } = st, bSide = plan.buildingSide, W = group.userData.world as { x: number; y: number; z: number }, T = ctx.track, seed = Math.round(plan.s) ^ (st.span.code.charCodeAt(0) * 7919), rnd = mulberry(seed), own: { dispose(): void }[] = (group.userData.own = []), sRef = plan.s0;
  const screens: { q: ScreenQuad; m: THREE.Matrix4; kind: string; arg: number; light: number[] }[] = [], glows: { x: number; y: number; z: number; r: number; g: number; b: number; size: number }[] = [];
  let tick = 0; const inRoof = (s: number, pad = 0) => plan.roofs.find((r) => s > r.a - pad && s < r.b + pad), noRoof = (a: number) => plan.fobs.some((q) => a + 0.1 < q + 6 && a + 11.9 > q - 18);

  /** Put a part at route coords. face: direction of the part's front (+Z), 0 = towards +d (right), PI = towards -d, PI/2 = ahead. */
  const place = (name: string, s: number, d: number, h: number, face = 0, o: { sx?: number; sy?: number; bend?: boolean; lit?: boolean; r?: number; arg?: number; scale?: number; up?: number; move?: Placed['move'] } = {}): Placed | null => {
    const src = parts.get(name); if (!src) return null; T.frameAt(s, F); const c = Math.cos(face), n = Math.sin(face), k = o.scale ?? 1, sx = (o.sx ?? 1) * k; const zx = F.rx * c + F.tx * n, zz = F.rz * c + F.tz * n, xx = F.tx * c - F.rx * n, xz = F.tz * c - F.rz * n; const x = F.x + F.rx * d - W.x, y = F.y + h - W.y, z = F.z + F.rz * d - W.z;
    const m = new Float32Array([xx * sx, 0, xz * sx, 0, 0, k * (o.sy ?? 1), 0, 0, zx * k, 0, zz * k, 0, x, y, z, 1]); if (o.lit === false) { L4[0] = L4[1] = L4[2] = 0; L4[3] = 1; } else light.at(s, d, h + 0.9, o.up ?? 0.62, L4);
    const sg = c >= 0 ? 1 : -1, p: Placed = { m, x, y, z, bk: o.bend ? F.curvature * sg : 0, bd: o.bend ? d * sg : 0, l0: L4[0], l1: L4[1], l2: L4[2], l3: L4[3], r: o.r ?? 0, move: o.move }; let a = st.pool.list.get(name); if (!a) st.pool.list.set(name, (a = [])); a.push(p);
    if (src.screens.length) { const mm = new THREE.Matrix4().fromArray(m); for (const q of src.screens) screens.push({ q, m: mm, kind: name, arg: o.arg ?? 0, light: name === 'name_board' ? [Math.max(L4[0], 0.75), Math.max(L4[1], 0.8), Math.max(L4[2], 0.82), L4[3]] : [L4[0], L4[1], L4[2], L4[3]] }); } return p;
  };
  const glow = (s: number, d: number, h: number, c: number[], size: number) => { T.at(s, d, h, V); glows.push({ x: V.x - W.x, y: V.y - W.y, z: V.z - W.z, r: c[0], g: c[1], b: c[2], size }); };
  const lamp = (q: Lamp) => light.add(q);
  // An edge-relative helper: q metres into the slab from the face `sgn` (+1: face on the +d side).
  const faces = (p: PlatformPlan) => [...(p.faceMax ? [{ d: p.dMax, sg: -1 }] : []), ...(p.faceMin ? [{ d: p.dMin, sg: 1 }] : [])];

  // The building stands a canopy's depth behind the slab; paving fills the gap.
  const bId = l.building ?? (plan.small ? (hash2(seed, 9) < 0.4 ? 'stn_small_colonial' : 'stn_small') : 'stn_modern'), bName = parts.kit.has(bId) ? bId : '_building', bHalf = Math.min(60, parts.get(bName)?.half ?? 21), bs = plan.mid - plan.len * 0.02, bGap = 4.3, bD = plan.buildingD + bSide * bGap;

  // 1. Lamps first: everything else is tinted by them.
  const warm = l.roof === 'heritage' || hash2(seed, 3) < 0.35;
  for (const p of plan.platforms) {
    const ref = p.faceMax ? { d: p.dMax, sg: -1 } : { d: p.dMin, sg: 1 };
    for (const r of plan.roofs) { const R = ROOFS[r.kind], step = 12; for (let a = r.a; a < r.b - 1; a += step) { if (noRoof(a) || a < p.s0 - 1 || a + step > p.s1 + 1) continue; const w = p.width / 10; const d0 = ref.d + ref.sg * R.q[0] * w, d1 = ref.d + ref.sg * R.q[1] * w; light.cover({ s0: a, s1: a + step, d0: Math.min(d0, d1), d1: Math.max(d0, d1), h: PLAT_H + R.h + 0.6 });
      for (let x = a + 1.5; x < a + step; x += R.pitch) for (const q of R.rows) if (q < 50) { const d = ref.d + ref.sg * q * w; lamp({ s: x, d, h: PLAT_H + R.h, i: R.i, r: R.c[0], g: R.c[1], b: R.c[2] }); glow(x, d, PLAT_H + R.h - 0.06, R.c, 0.5); } } }
    for (let s = p.s0 + 9; s < p.s1; s += 24) if (!inRoof(s, 5) && !plan.fobs.some((q) => Math.abs(s - q + 5) < 15)) { const c = warm ? [1.15, 0.74, 0.36] : [0.94, 0.98, 1.02], d = p.island ? (p.dMin + p.dMax) / 2 : ref.d + ref.sg * p.width * 0.72; for (const z of [-1.4, 1.4]) { lamp({ s, d: d + z, h: PLAT_H + 6.05, i: 20, r: c[0], g: c[1], b: c[2] }); glow(s, d + z, PLAT_H + 6.05, c, 1.5); } }
  }
  for (const s of plan.fobs) for (const p of plan.platforms) for (const [dx, h] of [[-13, 3.2], [-9.5, 4.6], [-6, 6.3], [0, 9.3]]) lamp({ s: s + dx, d: (p.dMin + p.dMax) / 2, h: PLAT_H + h, i: 2.4, r: 0.92, g: 0.98, b: 1.04 });
  for (let x = -bHalf + 3; x < bHalf; x += 6) lamp({ s: bs + x, d: bD - bSide * 2, h: PLAT_H + 3.4, i: 1.7, r: 1.1, g: 0.86, b: 0.6 });
  yield;

  // 2. Slabs: tiles follow the real curve; light is baked per vertex.
  const roofKind = plan.roofs[0]?.kind ?? 'shelters', RK = ROOFS[roofKind]; const floorM = tiled('platform_tile', { rough: 0.55, floor: { pitch: RK.pitch, height: RK.h, rows: RK.rows, warm: roofKind === 'heritage' } }), wallM = tiled('concrete', { color: '#c9c2b4' }), copM = tiled('granite', { color: '#d9d4ca', rough: 0.6 }), yelM = tiled('tactile_yellow', { color: '#ffffff', rough: 0.7 }), hasEdge = !!parts.get('plat_edge');
  for (let a = plan.s0; a < plan.s1 - 1; a += 96) { const fl = new RibbonBuilder(T, W, light, sRef + 1.5), wl = new RibbonBuilder(T, W, light, sRef), cp = new RibbonBuilder(T, W, light, sRef), ye = new RibbonBuilder(T, W, light, sRef);
  for (const p of plan.platforms) {
    const b = Math.min(p.s1, a + 96), fc = faces(p), ds = 1.5, H = PLAT_H;
    const inner = 1.15, d0 = p.faceMin ? p.dMin + inner : p.dMin, d1 = p.faceMax ? p.dMax - inner : p.dMax;
    fl.strip(a, b, ds, { d0, h0: H, d1, h1: H, div: Math.round((d1 - d0) / 1.1), v0: p.faceMax ? p.dMax - d0 : d0 - p.dMin, vs: p.faceMax ? -1 : 1, up: 1 });
    if (p.main) { const x0 = Math.max(a, bs - bHalf - 1), x1 = Math.min(b, bs + bHalf + 1), e0 = bSide < 0 ? p.dMin : p.dMax, e1 = e0 + bSide * (bGap + 0.4); if (x1 > x0 + 1) fl.strip(x0, x1, ds, { d0: Math.min(e0, e1), h0: H, d1: Math.max(e0, e1), h1: H, div: 5, v0: 10, up: 1 }); }
    for (const e of fc) { const q = (x: number) => e.d + e.sg * x, up = (x0: number, x1: number, h: number, bld: RibbonBuilder, v0 = 0) => { const A = q(x0), B = q(x1); bld.strip(a, b, ds, { d0: Math.min(A, B), h0: h, d1: Math.max(A, B), h1: h, v0, up: 1 }); };
      if (!hasEdge) { up(0, 0.6, H, cp); up(0.6, 0.9, H, cp, 0.6); up(0.9, 1.2, H + 0.004, ye); const s = e.sg; // face, then the coping nose
        const A = q(0.09), N = q(0); if (s < 0) { wl.strip(a, b, 3, { d0: A, h0: H - 0.1, d1: A - 1e-4, h1: -1.0, div: 3, up: 0.25, ao: 0.8 }); cp.strip(a, b, ds, { d0: N, h0: H, d1: N - 1e-4, h1: H - 0.1, up: 0.4 }); } else { wl.strip(a, b, 3, { d0: A - 1e-4, h0: -1.0, d1: A, h1: H - 0.1, div: 3, up: 0.25, ao: 0.8 }); cp.strip(a, b, ds, { d0: N - 1e-4, h0: H - 0.1, d1: N, h1: H, up: 0.4 }); } } }
    // Slab ends and the ramp down to the ground.
    for (const [end, dir] of [[p.s0, -1], [p.s1, 1]] as const) if ((dir < 0 && a === p.s0) || (dir > 0 && b === p.s1)) { const wd = p.width * 0.36, c = p.island ? (p.dMin + p.dMax) / 2 : p.faceMax ? p.dMin + wd / 2 + 0.3 : p.dMax - wd / 2 - 0.3; wl.cap(end, p.dMin, p.dMax, -1.0, H, dir); void c; }
    yield; }
    for (const [bd, m] of [[fl, floorM], [wl, wallM], [cp, copM], [ye, yelM]] as const) if (!bd.empty) { group.add(bd.build(m)); yield; }
  }

  // 3. Roofs, edges, walls, footbridges.
  for (const p of plan.platforms) {
    const natural = p.faceMax, eD = natural ? p.dMax : p.dMin, fA = natural ? 0 : Math.PI, w = p.width / 10;
    if (hasEdge) for (const e of faces(p)) for (let s = p.s0 + 6; s < p.s1; s += 12) { if (++tick % 12 === 0) yield; place('plat_edge', s, e.d, PLAT_H, e.sg < 0 ? 0 : Math.PI, { bend: true, up: 0.8 }); } yield;
    for (const r of plan.roofs) { const R = ROOFS[r.kind]; for (let a = r.a; a < r.b - 1; a += 12) { if (noRoof(a) || a < p.s0 - 1 || a + 12 > p.s1 + 1) continue; if (++tick % 6 === 0) yield; for (let k = 0; k < 12 / R.len; k++) { const q = place(R.part, a + R.len * (k + 0.5), eD, PLAT_H, fA, { bend: true, lit: false }); if (q && w !== 1) { q.m[8] *= w; q.m[10] *= w; } } } } yield;
    if (!p.island && !(p.main && st.plan.small)) { const wD = natural ? p.dMin : p.dMax; for (let s = p.s0 + 6; s < p.s1; s += 12) { if (p.main && Math.abs(s - bs) < bHalf + 5) continue; place('wall_12', s, wD, PLAT_H, natural ? 0 : Math.PI, { bend: true, up: 0.4 }); } } yield;
    const c = (p.dMin + p.dMax) / 2; for (const s of plan.fobs) { place('fob_tower', s, c, PLAT_H, 0, { lit: false }); place('fob_stairs', s - 2.25 - 14.1, c, PLAT_H, 0, { lit: false }); place('foot_over_sign', s - 15.6, c, PLAT_H + 3.1, Math.PI / 2); }
  }
  const mids = plan.platforms.map((p) => (p.dMin + p.dMax) / 2).sort((a, b) => a - b); for (const s of plan.fobs) for (let i = 1; i < mids.length; i++) { const a = mids[i - 1] + 2.25, b = mids[i] - 2.25, n = Math.max(1, Math.round((b - a) / 12)), w = (b - a) / n; for (let k = 0; k < n; k++) place('fob_span', s, a + w * (k + 0.5), PLAT_H, -Math.PI / 2, { sx: w / 12, lit: false }); } yield;

  // 4. Furniture. q = metres from our-side edge; `at` converts to d for either orientation.
  const coaches = ctx.route.consist.coaches, stairs: { s: number; p: PlatformPlan }[] = []; const anchors: { s: number; p: PlatformPlan; q: number; k: 'stall' | 'bench' | 'stairs' | 'col' }[] = [];
  const stallKinds = plan.small ? ['tea_stall'] : ['tea_stall', 'book_stall', 'snack_counter', 'vada_pav_stall', 'tea_stall', 'fruit_cart'];
  for (const p of plan.platforms) {
    const natural = p.faceMax, eD = natural ? p.dMax : p.dMin, sg = natural ? -1 : 1, w = p.width / 10, at = (q: number) => eD + sg * q * w, toEdge = natural ? 0 : Math.PI, away = natural ? Math.PI : 0, passing = st.span.stop < 0; let n = 0;
    for (const s of plan.fobs) { stairs.push({ s: s - 17.5, p }); anchors.push({ s: s - 18, p, q: 5, k: 'stairs' }); }
    for (const r of plan.roofs) for (let a = r.a; a < r.b - 1; a += 12) { if (noRoof(a) || a < p.s0 - 1 || a + 12 > p.s1 + 1) continue; const s = a + 6, g = Math.round((a - plan.s0) / 12), h = hash2(seed + g, p.no * 31), shelter = r.kind === 'shelters', kind = r.kind === 'heritage' ? 'bench_granite' : 'bench_steel';
      if (!passing && h < (p.ours ? 0.3 : 0.2) && !shelter) { const k = stallKinds[Math.floor(hash2(g, seed) * stallKinds.length)], q = p.island ? 5.4 : 8.35; place(k, s, at(q), PLAT_H, toEdge); anchors.push({ s, p, q: q - 2.2, k: 'stall' }); glow(s, at(q - 1), PLAT_H + 2.3, [1.1, 0.8, 0.45], 0.7); }
      else { const q = shelter ? 5 : 5.4; for (const x of shelter ? [-3, 3] : [-0.2, 0.2 + 2.6]) { const sx = s + (shelter ? x : x - 1.2); place(kind, sx, at(q - 0.42), PLAT_H, toEdge); anchors.push({ s: sx, p, q: q - 0.42, k: 'bench' }); if (p.island || shelter) { place(kind, sx, at(q + 0.42), PLAT_H, away); if (h > 0.5) anchors.push({ s: sx, p, q: q + 0.42, k: 'bench' }); } } }
      if (h > 0.55) place('bin_pair', s + 4.6, at(shelter ? 5 : 2.4 + 0.75), PLAT_H, toEdge); if (g % 5 === 2 && !shelter) place('water_tap', s + 5, at(p.island ? 5.4 : 9.45), PLAT_H, toEdge); if (!p.island && !shelter && !passing) { if (g % 3 === 1) place('ad_panel', s + 2, at(9.55), PLAT_H, toEdge); if (g % 8 === 6) place('weighing_machine', s + 3.6, at(9.3), PLAT_H, toEdge); if (g % 8 === 2) place('fire_buckets', s - 4, at(9.7), PLAT_H, toEdge); if (g % 8 === 5) place('exit_sign', a + 0.2, at(6.4), PLAT_H + (r.kind === 'heritage' ? 3.6 : 4.7), Math.PI / 2); } if (g % 6 === 4 && !shelter && !passing) place('charging_point', s - 4.4, at(8.4 - 0.4), PLAT_H, toEdge); if (g % 7 === 3 && !shelter && !passing) place('water_atm', s - 5, at(p.island ? 5.4 : 9.2), PLAT_H, toEdge);
      if (!shelter) { const hh = PLAT_H + (r.kind === 'heritage' ? 3.6 : 4.7); if (g % 4 === 1) place('name_board_lit', a + 0.2, at(4.6), hh, Math.PI / 2, { arg: 1 }); if (g % 4 === 3) place('clock_digital', a + 0.2, at(4.6), hh, Math.PI / 2); if (p.ours && g % 5 === 0) place('train_board', a + 0.4, at(5.0), hh, Math.PI / 2, { arg: 0 }); else if (!p.ours && g % 9 === 0) place('train_board', a + 0.4, at(5.0), hh, Math.PI / 2, { arg: p.no }); if (r.kind !== 'heritage') for (const [i, q] of [3.9, 7.0].entries()) { const h = PLAT_H + arcz(q) - 0.12; place('fan_ceiling', s, at(q), h, 0); if (parts.kit.has('fan_ceiling')) place('fan_blades', s, at(q), h, 0, { move: fan(g * 2 + i) }); } if (g % 3 === 0) { place('speaker', s - 3, at(2.17), PLAT_H + 3.5, toEdge); place('cctv', s + 3, at(2.17), PLAT_H + 3.7, toEdge); } }
      else if (g % 2 === 0) place('name_board_lit', s + 0.6, at(5), PLAT_H + 3.15, Math.PI / 2, { arg: 1 });
      n++; if (n % 3 === 0) yield; }
    for (let s = p.s0 + 9; s < p.s1; s += 24) if (!inRoof(s, 5) && !plan.fobs.some((q) => Math.abs(s - q + 5) < 15)) { const q = p.island ? 5 : 7.2; place('lamp_post', s, at(q), PLAT_H, 0, { up: 0.5 }); if (hash2(Math.round(s), 5) < 0.7) { place('bench_granite', s + 4, at(q), PLAT_H, toEdge); anchors.push({ s: s + 4, p, q, k: 'bench' }); } }
    // Coach position boards where each coach of this train will stop.
    if (p.ours && !passing) coaches.forEach((c, i) => { if (!i) return; const s = plan.s - (LOCO + PITCH * (i - 1) + 12); const r = inRoof(s); if (s < p.s0 + 3 || s > p.s1 - 3) return; if (r && r.kind !== 'shelters' && !plan.roofs.some((x) => noRoof(plan.s0 + Math.floor((s - plan.s0) / 12) * 12) && x)) place('cib_board', s, at(1.75), PLAT_H + (r.kind === 'heritage' ? 3.6 : 4.45), Math.PI / 2, { arg: i }); else { place('_pole', s, at(1.75), PLAT_H, Math.PI / 2); place('cib_board', s, at(1.75), PLAT_H + 3.4, Math.PI / 2, { arg: i }); } void c; });
    // Big yellow boards: both ends for the driver, and along the back for the people at the windows.
    const back = p.island ? 5 : 9.0, tilt = 0.42; place('name_board', p.s0 + 5, at(back - 1.2), PLAT_H, natural ? -Math.PI / 2 + tilt : -Math.PI / 2 - tilt); place('name_board', p.s1 - 5, at(back - 1.2), PLAT_H, natural ? Math.PI / 2 - tilt : Math.PI / 2 + tilt);
    if (p.ours || passing) for (let s = p.s0 + 45; s < p.s1 - 30; s += passing ? 90 : 84) { if (p.main && Math.abs(s - bs) < bHalf + 2 && !plan.small) continue; if (plan.fobs.some((q) => Math.abs(s - q + 4) < 14)) continue; place('name_board', inRoof(s) ? Math.round((s - plan.s0) / 12) * 12 + plan.s0 : s, at(p.island ? 5.4 : 8.95), PLAT_H, toEdge); }
    if (!passing) { place('trolley', p.s0 + plan.len * 0.31, at(6.9), PLAT_H, 0.3); place('parcel_stack', p.s0 + plan.len * 0.315, at(7.6), PLAT_H, toEdge + 0.1); place('luggage_pile', plan.mid + 21, at(3.9), PLAT_H, toEdge); place('trolley', p.s1 - plan.len * 0.2, at(7.4), PLAT_H, 1.3); }
    yield;
  }
  // 5. The building.
  { place(bName, bs, bD, PLAT_H, bSide < 0 ? 0 : Math.PI, { lit: false }); if (!plan.small) for (const x of [-140, 140]) place('highmast', bs + x, plan.buildingD + bSide * 14, -0.6, 0, { lit: false }); } yield;

  // 6. People: small groups around the places people wait, a few walking. `r` orders them so quieter hours simply show fewer.
  const passing = st.span.stop < 0, target = passing ? 10 : l.tier === 1 ? 330 : l.tier === 2 ? 170 : 60, stand = ['person_stand_a', 'person_stand_b', 'person_saree_a', 'person_stand_c', 'person_saree_b', 'person_stand_d'], floorSit = parts.kit.has('person_sit_b'); const taken: { s: number; d: number }[] = [];
  const free = (s: number, d: number, m = 0.55) => !taken.some((t) => (t.s - s) ** 2 + (t.d - d) ** 2 < m * m) && !plan.fobs.some((q) => s > q - 17 && s < q + 5 && plan.platforms.some((p) => Math.abs(d - (p.dMin + p.dMax) / 2) < 2.4));
  const who = (k: string, s: number, d: number, face: number, o: { h?: number; r?: number } = {}) => { taken.push({ s, d }); const p = place(k, s, d, PLAT_H + (o.h ?? 0), face - Math.PI / 2, { scale: 0.93 + rnd() * 0.12, r: o.r ?? rnd(), up: 0.62 }); if (p) p.bd = rnd(); };
  const total = plan.platforms.length; for (const p of plan.platforms) { const natural = p.faceMax, eD = natural ? p.dMax : p.dMin, sg = natural ? -1 : 1, w = p.width / 10, at = (q: number) => eD + sg * q * w, toEdge = natural ? 0 : Math.PI, mine = anchors.filter((a) => a.p === p), quota = Math.round(target * (p.ours ? 0.55 : 0.45 / Math.max(1, total - 1))); let k = 0, guard = 0; if (!mine.length) continue;
    while (k < quota && guard++ < quota * 6) { if (guard % 14 === 0) yield; const a = mine[Math.floor(rnd() * mine.length)];
      if (a.k === 'bench' && rnd() < 0.62) { const x = a.s + (Math.floor(rnd() * 3) - 1) * 0.58, d = at(a.q), t = a.q > 5 && (p.island || inRoof(a.s)?.kind === 'shelters') ? toEdge + Math.PI : toEdge; if (!free(x, d, 0.5)) continue; who(floorSit || rnd() < 0.5 ? 'person_sit_a' : 'person_sit_b', x, d, t, { r: rnd() * 0.8 }); k++; continue; }
      if (floorSit && rnd() < 0.07) { const x = a.s + 2 + rnd() * 2, d = at(p.island ? 5.2 : 8.6); if (free(x, d, 1)) { who('person_sit_b', x, d, toEdge + (rnd() - 0.5) * 0.6, { r: rnd() * 0.5 }); k++; if (rnd() < 0.6) place('luggage_pile', x + 1.1, d, PLAT_H, rnd() * 6, { r: 0.2 }); } continue; }
      const g = 1 + Math.floor(rnd() * rnd() * 4.2), wait = a.k !== 'stall' && rnd() < 0.6, cs = a.s + (rnd() - 0.5) * (a.k === 'stairs' ? 9 : 7), cq = wait ? 2.0 + rnd() * 1.5 : a.k === 'stall' ? a.q + (rnd() - 0.7) * 1.2 : 2.6 + rnd() * 4.5, cd = at(Math.min(p.island ? 8 : 8.8, cq)), r = rnd();
      for (let i = 0; i < g; i++) { const an = (i / g) * 6.283 + rnd(), rad = g > 1 ? 0.45 + rnd() * 0.3 : 0, s = cs + Math.cos(an) * rad, d = cd + Math.sin(an) * rad * 0.9; if (!free(s, d)) continue; const inward = Math.atan2(-Math.cos(an), -Math.sin(an)), face = g > 1 && rnd() < 0.75 ? inward + (rnd() - 0.5) * 0.7 : a.k === 'stall' ? toEdge + Math.PI + (rnd() - 0.5) : wait ? toEdge + (rnd() - 0.5) * 1.6 : rnd() * 6.28; who(stand[Math.floor(rnd() * stand.length)], s, d, face, { r: Math.min(1, r + i * 0.02) }); k++; }
      if (rnd() < 0.22 && free(cs + 0.8, cd, 0.4)) { place('luggage_pile', cs + 0.75, cd + 0.2, PLAT_H, rnd() * 6.28, { r, scale: 0.9 }); taken.push({ s: cs + 0.8, d: cd }); } }
    yield;
    // Walkers pace a lane of the platform; the vendor and porter work the length of our train.
    const lanes = passing ? 1 : Math.round((p.ours ? 14 : 5) * (l.tier === 1 ? 1 : 0.6)); for (let i = 0; i < lanes; i++) { const kind = p.ours && i === 0 && !passing ? 'person_vendor' : p.ours && i === 1 && !passing ? 'person_porter' : ['person_walk_a', 'person_walk_b', 'person_walk_a', 'person_saree_a'][i % 4], q = i === 0 ? 1.75 : 2.3 + rnd() * 1.5 + (i % 3) * 0.15, len = 40 + rnd() * 90, c = p.s0 + 30 + rnd() * Math.max(1, p.s1 - p.s0 - 60 - len), v = kind === 'person_vendor' ? 0.75 : 1.05 + rnd() * 0.45, ph = rnd() * len * 2, d = at(q); if (plan.fobs.length && i % 5 === 4) continue;
      const wp = place(kind, c, d, PLAT_H, 0, { r: rnd() * 0.9, scale: 0.94 + rnd() * 0.1, move: walker(ctx, st, W, c, Math.min(p.s1 - 4, c + len), d, v, ph) }); if (wp) wp.bd = rnd(); } yield; }
  if (!passing && rnd() < 0.8) { const p = st.ourFace; place('dog_sleeping', plan.mid - 33, p.dMax - 6.2, PLAT_H, 1.1); }

  // 7. Live signs.
  yield; yield* signs(ctx, st, l, screens, own, group); if (st.disposed) return;
  if (glows.length) group.add(glowPoints(ctx, glows, own)); st.ready = true;
}

function walker(ctx: Ctx, st: Station, W: { x: number; y: number; z: number }, a: number, b: number, d: number, v: number, ph: number): NonNullable<Placed['move']> {
  const f = {} as TrackFrame, L = b - a, l4 = new Float32Array(4); let n = 0; return (p, t) => { let u = (ph + t * v) % (2 * L), dir = 1; if (u > L) { u = 2 * L - u; dir = -1; } const s = a + u, turn = Math.min(1, Math.min(u, L - u) / 0.5), k = p.m[5]; ctx.track.frameAt(s, f); const dd = d + 0.25 * Math.sin(u * 0.21 + ph); p.x = f.x + f.rx * dd - W.x; p.z = f.z + f.rz * dd - W.z; const cyc = (u / 0.74) * Math.PI, bob = Math.abs(Math.sin(cyc)) * 0.03 * turn; p.y = f.y + PLAT_H + bob - W.y;
    const yaw = (1 - turn) * 1.5 + 0.03 * Math.sin(cyc), c = Math.cos(yaw) * dir, q = Math.sin(yaw) * dir, X = f.tx * c + f.rx * q, Z = f.tz * c + f.rz * q; p.m[0] = X * k; p.m[2] = Z * k; p.m[8] = -Z * k; p.m[10] = X * k; p.bk = cyc; if ((n++ & 7) === 0) { st.light.at(s, dd, PLAT_H + 0.9, 0.62, l4); p.l0 = l4[0]; p.l1 = l4[1]; p.l2 = l4[2]; p.l3 = l4[3]; } return true; };
}

function* signs(ctx: Ctx, st: Station, l: StationLayout, list: { q: ScreenQuad; m: THREE.Matrix4; kind: string; arg: number; light: number[] }[], own: { dispose(): void }[], group: THREE.Group): Generator<void> {
  let ok = false; void loadFonts(l).then(() => { ok = true; }); while (!ok && !st.disposed) yield; if (st.disposed) return; const wide = list.find((s) => s.kind === 'name_board_lit')?.q, asp = wide ? wide.p[0].distanceTo(wide.p[1]) / Math.max(0.01, wide.p[0].distanceTo(wide.p[2])) : 5.4;
  const tex = canvasTexture(drawNameAtlas(l, asp), ctx); own.push(tex); yield; const led = (st.led = new LedAtlas(ctx)); own.push(led.tex); const name = new QuadMesh(), lit = new QuadMesh(), leds = new QuadMesh();
  for (const s of list) { const p = s.q.p.map((v) => v.clone().applyMatrix4(s.m)), n = s.q.n.clone().transformDirection(s.m); let r: Rect, to = leds; switch (s.kind) { case 'name_board': r = NAME_RECT; to = name; break; case 'name_board_lit': r = WIDE_RECT; to = lit; break; case 'clock_digital': r = LED.clock; break; case 'cib_board': r = LED.coach(Math.max(0, s.arg - 1) % 30); break; case 'train_board': r = s.arg ? LED.other(Math.min(7, s.arg - 1)) : LED.main; break; default: r = PF_RECT(1); } to.add(p, n, r, s.light); }
  const nm = new THREE.MeshStandardMaterial({ name: 'stn_name', map: tex, roughness: 0.42, metalness: 0 }), lm = new THREE.MeshStandardMaterial({ name: 'EMIT_sign', map: tex, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.9, roughness: 0.4 }), dm = new THREE.MeshBasicMaterial({ map: led.tex }); st.group.userData.ledMat = dm; own.push(nm, lm, dm);
  patchBaked(nm, ctx.uniforms, { baked: true }); patchBaked(lm, ctx.uniforms, { baked: true }); for (const m of [name.build(nm), lit.build(lm), leds.build(dm)]) if (m) { m.receiveShadow = true; group.add(m); }
}

/** Soft halos on lamps after dark: one draw call per station. */
function glowPoints(ctx: Ctx, list: { x: number; y: number; z: number; r: number; g: number; b: number; size: number }[], own: { dispose(): void }[]): THREE.Points {
  const g = new THREE.BufferGeometry(), P = new Float32Array(list.length * 3), C = new Float32Array(list.length * 4); list.forEach((q, i) => { P.set([q.x, q.y, q.z], i * 3); C.set([q.r, q.g, q.b, q.size], i * 4); }); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aC', new THREE.BufferAttribute(C, 4)); g.computeBoundingSphere();
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uLamp: ctx.uniforms.uLamp, uH: { value: 900 } }, vertexShader: 'attribute vec4 aC; uniform float uH; varying vec3 vC; varying float vF; void main(){ vec4 p = modelViewMatrix*vec4(position,1.0); float d = max(0.1,-p.z); p.xyz *= 1.0 - min(0.35/d,0.5); gl_Position = projectionMatrix*p; float s = aC.w*projectionMatrix[1][1]*uH/d; gl_PointSize = clamp(s*1.6, 2.5, 220.0); vF = min(1.0, s*1.6/2.5)*smoothstep(0.8,4.0,d); vC = aC.rgb; }', fragmentShader: 'uniform float uLamp; varying vec3 vC; varying float vF; void main(){ vec2 q = gl_PointCoord*2.0-1.0; float r = dot(q,q); if (r>1.0) discard; float a = pow(1.0-r,3.0)*0.10 + exp(-r*26.0)*0.55; gl_FragColor = vec4(vC*a*uLamp*vF, 1.0); }' }); own.push(m); const p = new THREE.Points(g, m); p.renderOrder = 5; p.onBeforeRender = (r) => { m.uniforms.uH.value = r.domElement.height * 0.5; }; return p;
}
