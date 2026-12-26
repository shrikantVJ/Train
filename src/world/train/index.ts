/**
 * The train: our own rake, the trains it meets, and everything that belongs to them (lamps, beam, window light on the ballast, dust).
 *
 * For other systems, read-only, on scene.userData.train (type TrainInfo):
 *   inside     index in route.consist.coaches of the coach whose body is hidden because the camera sits in it, or -1
 *   lamps      brightness of each coach's lights now, 0..1
 *   passing    k 0..1 how close an opposing train is to the camera, flicker 0..1 light from its windows sweeping by, side 1
 * Body matrices with all suspension motion come from ctx.pose.getCoachFrame(i), i = index in route.consist.coaches (0 is the loco).
 * Bus: 'interact' { id: 'coach-light', value: 'S5:0' } switches a coach's lights off (1 = on).
 */
import { stopS } from '../../core/stations';
import * as THREE from 'three';
import type { Consist, Ctx, System } from '../../core/contracts';
import { getSeatEye } from '../interior';
import { clamp, damp, hash2, smooth } from '../../core/rng';
import { BIOMES } from '../biomes';
import { bogieOf, DEFAULT_LIVERY, hasCab, hasPanto, isBogie, isSet, isUnit, liveryOf, ownPaint, simulatedConsist } from './consist';
import { Beam, Glows, GroundFx, HeadSpot } from './lights';
import { BoardSheet, lastVehicleBoard, placeholder, wagonBogie, wagonBoxn } from './models';
import { Specks } from './particles';
import { REST, TUNNEL, VehiclePool } from './pool';
import { Rake, type Vehicle } from './rake';
import { Panel } from './dash';
import { Riders } from './riders';
import { createFallbackTraffic, simTraffic, type TrafficSource } from './traffic';

export interface TrainInfo { inside: number; lamps: Float32Array; passing: { k: number; flicker: number; side: number; speed: number } }
export interface TrainOptions { traffic?: TrafficSource | null; /** keep the coach shell even when the camera is in it (showroom) */ keepShell?: boolean }

const RED = new THREE.Color(1, 0.06, 0.03), HEAD = new THREE.Color(1, 0.9, 0.72), WHITE = new THREE.Color(1, 0.96, 0.88), SPARK = new THREE.Color(0.55, 0.75, 1), NONE = [0, 0, 0, 0], P = new THREE.Vector3(), Q = new THREE.Vector3(), D = new THREE.Vector3(), M = new THREE.Matrix4(), N = new THREE.Matrix4(), FR = new THREE.Frustum(), S = new THREE.Sphere(), TIP = new THREE.Vector3(), DUST = new THREE.Color();
const TURN = new THREE.Matrix4().makeRotationY(Math.PI);
const NOSE = [new THREE.Vector3(9.75, 2.2, 0)];

class TrainSystem implements System {
  readonly name = 'train'; private root = new THREE.Group(); private own!: Rake; private met = new Map<number, Rake>(); private pools = new Map<string, VehiclePool>(); private boards = new BoardSheet(); private glows = new Glows(72); private beam = new Beam(); private beam2 = new Beam(90); private ground!: GroundFx; private spot!: HeadSpot; private specks!: Specks; private riders!: Riders; private traffic: TrafficSource | null = null; private tail = new THREE.Group(); private lastOrigin = { x: 0, y: 0, z: 0 }; private info!: TrainInfo; private spots = new Map<string, THREE.Vector3[]>(); private dark = 0; private flash = 0; private nextFlash = 3; private puff = 0; private announced = new Set<number>(); private off: (() => void)[] = []; private accel = 0; private lastSpeed = 0; private near: { v: Vehicle; r: Rake }[] = []; private couplerY = 0; private lodBias = 1; private means: Record<string, { mean?: number[] }> = {}; private dead = false; private seated = false;
  constructor(private opt: TrainOptions) {}

  async init(ctx: Ctx) {
    this.root.name = 'train'; ctx.scene.add(this.root); const c = ctx.route.consist; this.own = new Rake(c, 0, 1, 1, (l) => this.boards.cell(l)); this.info = { inside: -1, lamps: new Float32Array(c.coaches.length), passing: { k: 0, flicker: 0, side: 1, speed: 0 } }; ctx.scene.userData.train = this.info; Object.assign(this.lastOrigin, ctx.origin);
    ctx.pose = { coachCount: c.coaches.length, getCoachFrame: (i, out) => out.copy(this.own.v[clamp(i, 0, this.own.v.length - 1)].body) };
    this.traffic = this.opt.traffic === undefined ? loadTraffic(ctx) : this.opt.traffic; this.ground = new GroundFx(90, (side, d) => (side < 0 ? (d < 1.95 ? -0.2 : d < 3.3 ? -0.2 - (d - 1.95) * 0.5 : -0.88 - (d - 3.3) * 0.08) : d < 1.95 ? -0.2 : d < 2.6 ? -0.2 - (d - 1.95) * 0.35 : d < 3.2 ? -0.43 : d < 3.6 ? -0.36 : -0.2)); this.spot = new HeadSpot(ctx); this.specks = new Specks({ low: 70, medium: 150, high: 260, ultra: 420 }[ctx.quality.tier]);
    this.riders = new Riders(ctx.quality.tier === 'low' ? 14 : 40, ctx.quality.tier === 'low' || ctx.quality.tier === 'medium'); this.root.add(this.riders.group, this.ground.group, this.beam.mesh, this.beam2.mesh, this.glows.mesh, this.specks.mesh, this.tail); if (this.spot.light) this.root.add(this.spot.light, this.spot.light.target); this.buildTail();
    this.off.push(ctx.bus.on('interact', ({ id, value }) => { if (id !== 'coach-light' || typeof value !== 'string') return; const [l, on] = value.split(':'), v = this.own.v.find((q) => q.coach.label === l); if (v) v.lampOn = on !== '0'; }));
    this.means = await ctx.assets.json<typeof this.means>('textures/sets.json').catch(() => ({})); this.own.place(ctx, ctx.visualS, ctx.speed, 0); await this.prepare(ctx, c, 1);
  }
  // ---------- models ----------
  private key(asset: string, livery: string) { return isBogie(asset) || asset === 'coupler' ? asset : `${asset}|${livery}`; }
  /** Make sure every model of a consist has a pool. First the light version, then the full one streams in behind. */
  private async prepare(ctx: Ctx, c: Consist, share: number) {
    const count = new Map<string, number>(); for (const v of c.coaches) count.set(v.asset, (count.get(v.asset) ?? 0) + 1); for (const b of new Set(['coupler', ...c.coaches.map(bogieOf)])) count.set(b, b === 'bogie_wap7' || b === 'wap5_bogie' ? 8 : b === 'coupler' ? 150 : 130);
    await Promise.all([...count].map(async ([asset, n]) => { const key = this.key(asset, c.livery); if (this.pools.has(key)) return; const cap = isBogie(asset) || asset === 'coupler' ? n : Math.ceil(Math.max(n * 1.5, 4)) + 14 * share; const p = new VehiclePool(ctx, asset, Math.min(cap, 160), (c.livery === DEFAULT_LIVERY && !/^(icf|emu|vande)_/.test(asset)) || ownPaint(asset) ? null : liveryOf(c.livery), this.boards.texture, this.means); this.pools.set(key, p); this.root.add(p.group); await this.fill(ctx, p, asset, c.livery); }));
  }
  private async fill(ctx: Ctx, p: VehiclePool, asset: string, livery: string) {
    if (asset === 'wagon_boxn') { p.setModel([wagonBoxn(0), wagonBoxn(1), wagonBoxn(2)]); return; } if (asset === 'bogie_wagon') { p.setModel([wagonBogie(0), wagonBogie(1), wagonBogie(2)]); return; }
    const use = (l: THREE.Object3D[]) => { if (this.dead) return; p.setModel(l); if (ownPaint(asset) || hasCab(asset)) this.findLamps(p, asset); if (asset === 'coupler') { const b = new THREE.Box3().setFromObject(l[0]); this.couplerY = (b.min.y + b.max.y) / 2 < 0.55 ? 1.105 : 0; } };
    try { const h = await ctx.assets.load(asset, 2); use(h.lods.length ? h.lods : [placeholder(asset)]); void ctx.assets.load(asset, ctx.quality.tier === 'low' ? 1 : 0).then((f) => use(f.lods)).catch((e) => console.warn(`[train] ${asset} detail`, e)); }
    catch { const o = placeholder(asset); if (livery === DEFAULT_LIVERY || asset === 'wap7') o.traverse((x) => { x.castShadow = true; }); use([o]); }
  }
  /** Lamp positions come from the model, so glows sit exactly on the lenses. */
  private findLamps(p: VehiclePool, asset: string) {
    for (const [name, b] of p.emit) { const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); if (/head/i.test(name)) this.spots.set(asset, s.z > 0.9 ? [new THREE.Vector3(b.max.x + 0.05, c.y, c.z - s.z / 2 + 0.12), new THREE.Vector3(b.max.x + 0.05, c.y, c.z + s.z / 2 - 0.12)] : [new THREE.Vector3(b.max.x + 0.05, c.y, c.z)]); }
  }
  private buildTail() {
    const board = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42).rotateY(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: lastVehicleBoard(), roughness: 0.6 })); board.position.set(-0.13, 1.52, -0.62); board.castShadow = true; const back = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.44, 0.44), new THREE.MeshStandardMaterial({ color: '#4d4a44', roughness: 0.6, metalness: 0.5 })); back.position.set(-0.12, 1.52, -0.62);
    const box = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.095, 0.2, 20).translate(-0.16, 1.5, 0.62), new THREE.MeshStandardMaterial({ color: '#7d1512', roughness: 0.45, metalness: 0.2 })); const lens = new THREE.Mesh(new THREE.SphereGeometry(0.06, 18, 12).scale(0.5, 1, 1).translate(-0.245, 1.52, 0.62), new THREE.MeshStandardMaterial({ color: '#3a0503', emissive: '#ff1c08', emissiveIntensity: 0, roughness: 0.15 })); lens.name = 'lens'; this.tail.add(board, back, box, lens); this.tail.matrixAutoUpdate = false;
  }

  // ---------- frame ----------
  update(ctx: Ctx) {
    const { env, dt, camera } = ctx, own = this.own, o = ctx.origin, l = this.lastOrigin; if (o.x !== l.x || o.z !== l.z || o.y !== l.y) { this.specks.shift(l.x - o.x, l.y - o.y, l.z - o.z); Object.assign(l, o); }
    const a = dt > 0 ? (ctx.speed - this.lastSpeed) / dt : 0; this.lastSpeed = ctx.speed; if (Math.abs(a) < 3) this.accel += (a - this.accel) * damp(5, dt); TUNNEL.value = env.inTunnel; this.dark = Math.max(env.lamps, smooth(0.1, 0.7, env.night), env.inTunnel); const fogs = env.fogDensity; this.glows.fog.value = this.ground.fog.value = this.beam.u.uFog.value = this.beam2.u.uFog.value = fogs; this.beam.u.uTime.value = this.beam2.u.uTime.value = ctx.time;
    if (!this.seated) this.agreeOnSeat(ctx); own.place(ctx, ctx.visualS, ctx.speed, this.accel); own.service(ctx, this.dark, ctx.train.doorsOpen && ctx.speed < 0.3, this.platformSide(ctx)); this.meet(ctx);
    camera.updateMatrixWorld(); FR.setFromProjectionMatrix(M.multiplyMatrices(camera.projectionMatrix, N.copy(camera.matrixWorld).invert())); this.info.inside = this.findInside(ctx);
    for (const p of this.pools.values()) p.begin(); this.ground.begin(); this.glows.begin(); this.riders.begin(); this.pick(ctx); for (const { v, r } of this.near) this.draw(ctx, r, v, r === own && r.v.indexOf(v) === this.info.inside);
    { const p = this.pool(own.v[0].coach.asset, own), cab = ctx.cameraMode === 'cab'; p?.lookThrough(cab && ctx.cameraInside); if (cab) p?.dash?.set(ctx.speed * 3.6, this.accel, dt); const a = own.v[0].coach.asset; if (cab && !this.panel && Panel.wanted(a)) { this.panel = new Panel(a, ctx.quality.tier === 'low'); this.root.add(this.panel.mesh); } if (this.panel) { this.panel.mesh.visible = cab; if (cab) { this.panel.dash.set(ctx.speed * 3.6, this.accel, dt); this.panel.place(own.v[0].body); } } } this.couplers(own); for (const r of this.met.values()) this.couplers(r); this.lights(ctx); for (const p of this.pools.values()) p.end(); this.ground.end(this.dark > 0.02); this.glows.end(); this.riders.end(); this.particles(ctx); for (let i = 0; i < own.v.length; i++) this.info.lamps[i] = own.v[i].lampLevel;
  }
  /** Without a coach S5 the camera starts in the middle coach but the interior in the first one, and we would sit in an unfurnished shell. Name one coach for both, once. */
  private agreeOnSeat(ctx: Ctx) {
    this.seated = true; const c = ctx.route.consist.coaches; if (c.some((q) => q.label === 'S5')) return; const s = c.map((_, i) => i).filter((i) => c[i].interior || c[i].kind === 'sleeper'), i = s[Math.floor(s.length / 2)], e = getSeatEye(); if (i !== undefined && e && e.coachIndex !== i) ctx.bus.emit('interact', { id: 'coach', value: c[i].label });
  }
  private platformSide(ctx: Ctx): number { const t = ctx.route.stops[ctx.train.next], u = ctx.route.stops[ctx.train.prev]; const f = ctx.track.frameAt(ctx.visualS); let best = 0, bd = Infinity; for (const q of [t, u]) if (q) { const n = ctx.track.nearest(f.x, f.z, ctx.visualS, 50); const d = Math.abs(stopS(ctx.route, q) - n.s); if (d < bd) { bd = d; best = ctx.route.stations[q.code]?.ourSide ?? -1; } } return best || -1; }
  /** At very low frame rates the train can move past last frame's camera; stay in the coach we were in. */
  private lastIn = -1; private pickedS = NaN; private panel: Panel | null = null;
  private findInside(ctx: Ctx): number { if (ctx.cameraMode === 'cab') return (this.lastIn = -1); /* in the leading vehicle, never in a coach we may have flown through on the way */ if (ctx.cameraInside && ctx.cameraMode === 'seat' && !this.opt.keepShell) { const e = getSeatEye(); if (e) return e.coachIndex; } const i = this.seekInside(ctx); if (i >= 0) this.lastIn = i; else if (!ctx.cameraInside) this.lastIn = -1; return i >= 0 ? i : this.lastIn; }
  private seekInside(ctx: Ctx): number { if (!ctx.cameraInside || this.opt.keepShell) return -1; for (let i = 1; i < this.own.v.length; i++) { const v = this.own.v[i]; P.copy(ctx.camera.position).applyMatrix4(M.copy(v.body).invert()); if (Math.abs(P.x) < v.dims.length / 2 && Math.abs(P.z) < (ctx.cameraMode === 'door' ? 1.52 : 2.1) && P.y > 0.6 && P.y < 4.3) return i; } return -1; }
  /** Visible vehicles, nearest first, with detail level by distance and a hard cap on full-detail ones. */
  private pick(ctx: Ctx) {
    // The camera is placed after the train, so right after a jump along the line it still stands at the old place: show the whole train for that frame instead of none of it.
    const jumped = Math.abs(ctx.visualS - this.pickedS) > 60; this.pickedS = ctx.visualS;
    const q = ctx.quality, cam = ctx.camera.position, near = this.near, inside = this.info.inside >= 0, phone = q.tier === 'low' || q.tier === 'medium', r0 = q.lod0Range * (phone ? 0.25 : inside ? 0.35 : 0.8) * this.lodBias, r1 = q.lod1Range * (phone ? 0.42 : 0.6) * (inside ? 0.7 : 1) * this.lodBias, zoom = clamp(50 / ctx.camera.fov, 0.7, 2.2); const far = { low: 80, medium: 140, high: 260, ultra: 450 }[q.tier]; let full = { low: 0, medium: 1, high: 2, ultra: 4 }[q.tier]; near.length = 0;
    for (const r of [this.own, ...this.met.values()]) for (const v of r.v) { P.copy(cam).applyMatrix4(M.copy(v.track).invert()); v.dist = Math.hypot(Math.max(0, Math.abs(P.x) - v.dims.length / 2), Math.max(0, Math.abs(P.y - 2.2) - 1.8), Math.max(0, Math.abs(P.z) - 1.6)) / zoom; S.center.setFromMatrixPosition(v.track); S.center.y += 2; S.radius = v.dims.length / 2 + (q.shadows && v.dist < 90 ? 16 : 3); v.visible = v.dist < q.terrainRange && FR.intersectsSphere(S); if (jumped && r === this.own) { v.visible = true; v.dist = 60; } if (v.visible) near.push({ v, r }); }
    near.sort((x, y) => x.v.dist - y.v.dist); for (const { v } of near) { const h = v.lod === 0 ? 1.12 : 1, g = v.lod <= 1 ? 1.1 : 1; if (full > 0 && v.dist < r0 * h) { v.lod = 0; full--; } else v.lod = v.dist < r1 * g ? 1 : v.dist < far ? 2 : 3; }
  }
  private pool(asset: string, r: Rake) { return this.pools.get(this.key(asset, r.consist.livery)); }
  private draw(ctx: Ctx, r: Rake, v: Vehicle, inside: boolean) {
    const lead = v === r.v[0], last = v === r.v[r.v.length - 1], low = ctx.quality.tier === 'low', phone = low || ctx.quality.tier === 'medium', lod = v.lod, dark = this.dark, p = this.pool(v.coach.asset, r); const e = v.ends; e[0] = lead ? 0.4 + 0.6 * dark : 0; e[1] = 0; e[2] = 0; e[3] = last ? 0.3 + 0.7 * dark : 0;
    if (hasPanto(v.coach.asset)) v.rig.pantoY = 5.6 - 0.035 * (0.5 - 0.5 * Math.cos((v.s / 54) * Math.PI * 2)); if (ownPaint(v.coach.asset)) v.lamp.setScalar(0.05 * dark); if (lead && r === this.own && ctx.cameraMode === 'cab') v.lamp.addScalar(0.3 * (1 - dark)); /* daylight that bounces about in the cab, so it is not a black hole round the windscreen */ if (v.turned) { e[2] = e[3]; e[3] = 0; }
    const at = this.bodyFor(r, v, inside);
    const casts = ctx.quality.shadows && v.dist < 70; if (p) { if (casts) p.addShadow(at, v.rig); if (!inside) p.add(at, lod, v.lamp, v.rig, e, v.cell); } const b = this.pool(v.bogie, r), bl = inside ? 2 : v.dist < 9 && !phone ? v.lod : v.lod <= 1 ? (v.dist < (phone ? 14 : 45) ? 1 : 2) : v.lod; if (b && v.dist < (phone ? 320 : 700)) { if (casts && !inside) { b.addShadow(v.b0, v.rig); b.addShadow(N.copy(v.b1).multiply(TURN), v.rig); } b.add(v.b0, bl, v.lamp, v.rig, NONE, 0); b.add(N.copy(v.b1).multiply(TURN), bl, v.lamp, v.rig.spin === 0 ? v.rig : flip(v), NONE, 0); }
    if (!inside && v.dist > 2.2 && v.dist < (low ? 16 : phone ? 26 : 48)) this.riders.add(ctx, v, Math.floor(v.seed * 9999));
    if (v.dist < 260) this.ground.add(v.track, v.dims.length, v.spill, inside ? 0.8 : 1, v.s, v.seed > 0.15 && v.coach.kind !== 'general' ? 0 : 1 + v.seed * 9);
  }
  /**
   * Where the shell is drawn. The rear cab is the front one turned round. The sleeper and AC interiors are as long as an LHB coach, longer than
   * these older coaches, so while we sit in one the rest of the train moves away by the difference and no end wall pokes into our vestibule.
   */
  private bodyFor(r: Rake, v: Vehicle, inside: boolean): THREE.Matrix4 {
    const seat = r === this.own && !inside ? this.own.v[this.info.inside] : undefined, gap = seat ? Math.max(0, (24 - seat.dims.length) / 2) : 0; if (!v.turned && gap < 0.01) return v.body;
    AT.copy(v.body); if (gap && seat) AT.multiply(N.makeTranslation(v.offset < seat.offset ? gap : -gap, 0, 0)); return v.turned ? AT.multiply(TURN) : AT;
  }
  private couplers(r: Rake) {
    const p = this.pool('coupler', r); if (!p) return; const own = (v: Vehicle) => this.pool(v.coach.asset, r)?.hasCoupler ?? false; for (let i = 0; i < r.v.length; i++) { const v = r.v[i], w = r.v[i + 1]; if (!v.visible || v.dist > 60) continue; const h = v.dims.length / 2, y = this.couplerY, yc = 1.105 - y; const lod = v.lod < 2 ? 1 : 2; if (i === 0 && !own(v)) p.add(M.copy(v.body).multiply(N.makeTranslation(h, y, 0)), 1, v.lamp, REST, NONE, 0); if (!w) { if (!own(v)) p.add(M.copy(v.body).multiply(TURN).multiply(N.makeTranslation(h, y, 0)), 1, v.lamp, REST, NONE, 0); continue; }
      // Both halves meet at one point and swing to line up across the gap.
      P.set(-h + 1.4, 1.105, 0).applyMatrix4(v.body); Q.set(w.dims.length / 2 - 1.4, 1.105, 0).applyMatrix4(w.body); D.subVectors(P, Q).normalize(); P.add(Q).multiplyScalar(0.5); X.copy(D); Z.set(-X.z, 0, X.x).normalize(); Y.crossVectors(Z, X); M.makeBasis(X, Y, Z).setPosition(P.x - Y.x * yc, P.y - Y.y * yc, P.z - Y.z * yc); if (!own(w)) p.add(M, lod, v.lamp, REST, NONE, 0); M.multiply(TURN); if (!own(v)) p.add(M, lod, v.lamp, REST, NONE, 0); }
  }

  // ---------- light ----------
  private lights(ctx: Ctx) {
    const own = this.own, eng = own.v[0], dark = this.dark, cab = ctx.cameraMode === 'cab', g = this.glows; this.headlamp(ctx, eng, cab ? 0.35 : 1, this.beam, true); let first = true;
    for (const r of this.met.values()) { if (r.v[0].dist > 1800) continue; this.headlamp(ctx, r.v[0], 1, this.beam2, first); first = false; this.tailLamps(ctx, r, 0); } if (first) this.beam2.mesh.visible = false; this.tailLamps(ctx, own, dark);
    // Pantograph arcs: rare small blue-white snaps, easy to see only after dark.
    const v = this.own.v.find((q) => hasPanto(q.coach.asset)), head = v ? Math.max(0, ctx.speed - 4) / 30 : 0; this.nextFlash -= ctx.dt * (0.4 + head); if (v && head > 0 && this.nextFlash <= 0) { this.flash = 1; this.nextFlash = 2 + 9 * Math.random(); const n = ctx.quality.tier === 'low' ? 2 : 6; for (let i = 0; i < n; i++) { this.pantoPoint(v, P); D.setFromMatrixColumn(v.track, 0); this.specks.spawn({ x: P.x, y: P.y, z: P.z, vx: D.x * ctx.speed * 0.55 + (Math.random() - 0.5) * 3, vy: Math.random() * 2, vz: D.z * ctx.speed * 0.55 + (Math.random() - 0.5) * 3, size: 0.02, grow: 0, life: 0.35 + Math.random() * 0.4, kind: 5, r: 1.6, g: 1.2, b: 0.8, a: 0.4 + dark * 1.6 }); } }
    if (v && this.flash > 0.01) { this.pantoPoint(v, P); const k = this.flash * (Math.random() > 0.4 ? 1 : 0.2); g.add(P.x, P.y, P.z, 0.5, SPARK, k * (0.5 + 5 * dark)); this.flash *= Math.exp(-ctx.dt * 16); }
  }
  private pantoPoint(v: Vehicle, out: THREE.Vector3) { const k = this.pools.get(this.key(v.coach.asset, this.own.consist.livery))?.link; return out.set(k ? k.head.x : -5.9, v.rig.pantoY + 0.02, (hash2(Math.floor(v.s / 7), 3) - 0.5) * 0.4).applyMatrix4(v.body); }
  private headlamp(ctx: Ctx, v: Vehicle, k: number, beam: Beam, main: boolean) {
    if (v.coach.kind !== 'loco') { if (main) beam.mesh.visible = false; return; } const dark = this.dark; D.setFromMatrixColumn(v.body, 0).normalize(); D.y -= 0.018; D.normalize(); const lens = this.spots.get(v.coach.asset) ?? NOSE; for (const s of lens) { P.copy(s).applyMatrix4(v.body); if (k > 0.5) this.glows.add(P.x, P.y, P.z, 0.5, HEAD, (0.6 + 7 * dark) * k / Math.sqrt(lens.length), D.x, D.y, D.z, 5); }
    TIP.set(0, 0, 0); for (const s of lens) TIP.add(s); TIP.divideScalar(lens.length).applyMatrix4(v.body); if (main) beam.place(TIP, D, dark * (0.05 + 0.10 * ctx.env.haze + 0.1 * ctx.env.rain) * k); if (v === this.own.v[0]) this.spot.place(TIP, D, dark);
  }
  private tailLamps(ctx: Ctx, r: Rake, _k: number) {
    const v = r.v[r.v.length - 1], h = v.dims.length / 2, dark = this.dark; D.setFromMatrixColumn(v.body, 0).negate(); const blink = ctx.time % 1.15 < 0.2 ? 1 : 0.02; const unit = isUnit(v.coach.asset), set = isSet(v.coach.asset); /* lamps in the raked nose of a trainset sit a little inboard */ for (const z of set ? [-1.12, 1.12] : unit ? [-1.265, 1.265] : [-1.28, 1.28]) { P.set(-h + (set ? 0.5 : unit ? 0.1 : 0.12), set ? 1.74 : unit ? 1.56 : 1.72, z).applyMatrix4(v.body); this.glows.add(P.x, P.y, P.z, 0.16, RED, 0.25 + 2 * dark, D.x, D.y, D.z, 1.5); } if (!unit) { P.set(-h - 0.02, 1.52, 0.62).applyMatrix4(v.body); this.glows.add(P.x, P.y, P.z, 0.2, RED, (0.4 + 3.4 * dark) * blink, D.x, D.y, D.z, 1); }
    if (r === this.own) { this.tail.matrix.copy(v.body).multiply(M.makeTranslation(-h + 0.23, 0, 0)); this.tail.visible = !unit && v.visible && v.dist < 150 && !this.pool(v.coach.asset, r)?.hasTail; ((this.tail.getObjectByName('lens') as THREE.Mesh).material as THREE.MeshStandardMaterial).emissiveIntensity = blink * (0.8 + 2.5 * dark); }
  }

  // ---------- trains we meet ----------
  private meet(ctx: Ctx) {
    const pass = this.info.passing; pass.k = pass.flicker = 0; if (!this.traffic) return; const range = Math.min(ctx.quality.terrainRange, 2600), list = this.traffic.near(ctx, range), cap = ctx.quality.tier === 'low' ? 1 : 2; const f = ctx.track.nearest(ctx.camera.position.x + ctx.origin.x, ctx.camera.position.z + ctx.origin.z, ctx.visualS, 2500); let n = 0; const gust = this.own.motion.gust; gust.fill(0);
    for (const t of list) { if (n++ >= cap) break; let r = this.met.get(t.id); if (!r) { const c = t.consist ?? simulatedConsist(t.type, hash2(t.id, 17)); r = new Rake(c, 5.3, -1, t.id % 97, (l) => this.boards.cell(l)); this.met.set(t.id, r); void this.prepare(ctx, c, 1); } r.place(ctx, t.s, t.speed, t.accel); r.service(ctx, this.dark, false, 0);
      if (!this.announced.has(t.id) && t.s < ctx.visualS && t.s > ctx.visualS - 400) { this.announced.add(t.id); ctx.bus.emit('passing:train', { side: 1 }); }
      // The bow wave shoves each coach away, the tail sucks it back.
      const rel = clamp((t.speed + ctx.speed) / 55, 0, 1.2); for (let i = 0; i < this.own.v.length; i++) { const s = this.own.v[i].s; gust[i] += rel * rel * (Math.exp(-(((t.s - s) / 9) ** 2)) - 0.6 * Math.exp(-(((t.s + r.length - s) / 11) ** 2))); }
      const u = f.s - t.s, gap = u < 0 ? -u : u > r.length ? u - r.length : 0, k = Math.exp(-gap / 14) * smooth(40, 6, Math.abs(f.d - 5.3)); if (k > pass.k) { pass.k = k; pass.speed = t.speed + ctx.speed; const v = r.v.find((q) => Math.abs(q.offset - u) <= q.dims.length / 2); if (v) { const x = v.offset - u + 9, bay = x / 1.8, w = Math.abs(bay - Math.round(bay)) * 1.8, lit = bay > -0.5 && bay < 9.5 ? smooth(0.85, 0.35, w) : 0; pass.flicker = lit * v.lampLevel; } } }
    for (const id of this.met.keys()) if (!list.some((t) => t.id === id)) { this.met.delete(id); this.announced.delete(id); }
  }

  // ---------- dust ----------
  private particles(ctx: Ctx) {
    const { dt, speed, camera, env } = ctx, tier = { low: 0.3, medium: 0.6, high: 1, ultra: 1.5 }[ctx.quality.tier], sp = this.specks; const fy = ctx.track.frameAt(ctx.visualS).y - ctx.origin.y - 0.3;
    if (dt > 0 && env.wet < 0.4 && env.inTunnel < 0.5) for (const r of [this.own, ...this.met.values()]) {
      const v2 = clamp(r.speed / 28, 0, 1.2); if (v2 < 0.12) continue; const close = r.v.filter((v) => v.dist < 55); if (!close.length) continue; this.puff += dt * 34 * tier * v2 * v2; let guard = 0; const bi = ctx.track.biomeAt(ctx.visualS); DUST.set(BIOMES[bi.mix > 0.5 ? bi.b : bi.a].tint).lerp(WHITE, 0.25);
      while (this.puff > 1 && guard++ < 12) { this.puff--; const v = close[Math.floor(Math.random() * close.length)], last = v === r.v[r.v.length - 1], side = Math.random() < 0.5 ? -1 : 1, leaf = Math.random() < 0.09, wake = last && Math.random() < 0.6; P.set(wake ? -v.dims.length / 2 - Math.random() * 3 : (Math.random() - 0.5) * v.dims.length, -0.12 + Math.random() * 0.25, side * (wake ? Math.random() * 1.6 : 1.72 + Math.random() * 0.5)).applyMatrix4(v.track); D.setFromMatrixColumn(v.track, 0); Q.setFromMatrixColumn(v.track, 2).multiplyScalar(side * (0.7 + Math.random() * 1.6) * v2); const e = r.speed * (0.18 + 0.4 * Math.random());
        sp.spawn({ x: P.x, y: P.y, z: P.z, vx: D.x * e + Q.x, vy: (leaf ? 1.6 : 0.5) + Math.random() * 1.1, vz: D.z * e + Q.z, size: leaf ? 0.035 + Math.random() * 0.03 : 0.16 + Math.random() * 0.25, grow: leaf ? 0 : 0.75, life: leaf ? 2.4 + Math.random() * 2 : 1 + Math.random() * 1.4, kind: leaf ? 1 : 0, r: leaf ? 0.34 : DUST.r, g: leaf ? 0.24 : DUST.g, b: leaf ? 0.09 : DUST.b, a: leaf ? 1 : 0.085 * (0.4 + v2) * (1 - env.wet) }); }
    }
    if (this.accel < -0.2 && speed > 1.5 && Math.random() < dt * 26 * tier) { const v = this.own.v[Math.floor(Math.random() * this.own.v.length)]; if (v.dist < 40) { const m = Math.random() < 0.5 ? v.b0 : v.b1, side = Math.random() < 0.5 ? -1 : 1; P.set((Math.random() < 0.5 ? -1 : 1) * 1.28, 0.3, side * 0.95).applyMatrix4(m); D.setFromMatrixColumn(v.track, 0); sp.spawn({ x: P.x, y: P.y, z: P.z, vx: D.x * speed * 0.6, vy: -0.1, vz: D.z * speed * 0.6, size: 0.09, grow: 0.5, life: 0.9, kind: 2, r: 0.16, g: 0.12, b: 0.1, a: 0.16 }); } }
    // At halts the tanks are topped up: overflow drips on the ballast, and a little mist hangs where water meets hot brake gear.
    if (speed < 0.4 && ctx.train.status === 'halted') for (const v of this.own.v) { if (v.dist > 32 || v.coach.kind === 'loco' || v.coach.kind === 'eog' || v.seed < 0.45) continue; if (Math.random() < dt * 22 * tier) { P.set(3.1 + (Math.random() - 0.5) * 0.05, 0.62, v.seed > 0.7 ? 1.05 : -1.05).applyMatrix4(v.track); sp.spawn({ x: P.x, y: P.y, z: P.z, vx: (Math.random() - 0.5) * 0.15, vy: -0.3, vz: (Math.random() - 0.5) * 0.15, size: 0.012 + Math.random() * 0.01, grow: 0.01, life: 0.42, kind: 4, r: 0.75, g: 0.82, b: 0.9, a: 0.75 }); } if (Math.random() < dt * 1.4 * tier) { P.set((Math.random() < 0.5 ? -1 : 1) * 7.4 + Math.random() - 0.5, 0.35, (Math.random() < 0.5 ? -1 : 1) * 1.3).applyMatrix4(v.track); sp.spawn({ x: P.x, y: P.y, z: P.z, vx: 0, vy: 0.35, vz: 0, size: 0.18, grow: 0.3, life: 2.8, kind: 3, r: 0.9, g: 0.92, b: 0.95, a: 0.07 }); } }
    void camera; sp.update(ctx, fy);
  }
  setQuality(ctx: Ctx) { this.lodBias = 1; void ctx; }
  dispose() { this.dead = true; this.panel?.dispose(); this.off.forEach((f) => f()); this.pools.forEach((p) => p.dispose()); this.pools.clear(); this.glows.dispose(); this.beam.dispose(); this.beam2.dispose(); this.ground.dispose(); this.specks.dispose(); this.riders.dispose(); this.boards.texture.dispose(); this.root.removeFromParent(); }
}
const AT = new THREE.Matrix4(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), FLIP = { ...REST };
/** The rear bogie is the same model turned round, so its wheels turn the other way in its own frame. */
const flip = (v: Vehicle) => { FLIP.spin = -v.rig.spin; return FLIP; };

/** Prefer the simulation's deterministic opposing trains; fall back to our own generator. */
function loadTraffic(ctx: Ctx): TrafficSource { try { return simTraffic(ctx); } catch (e) { console.warn('[train] simulated traffic', e); return createFallbackTraffic(ctx.track.length); } }
export function createTrainSystem(opt: TrainOptions = {}): System { return new TrainSystem(opt); }
