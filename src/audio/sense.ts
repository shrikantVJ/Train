/** Reads the shared ride context and turns it into what a listener would notice. */
import * as THREE from 'three';
import type { BiomeId, Coach, Ctx, RouteData } from '../core/contracts';
import { clamp, hash2, smooth } from '../core/rng';
import { getInteractables } from '../world/interior';
import { stationSpans, tracksOf, type StationSpan } from '../world/track/layout';
import type { Joint, JointFinder, Sense } from './types';

const LOCO = 20.56, COACH = 24, BOGIE = 14.9 / 2, BASE = 2.56 / 2, RAIL = 13;
/** Distances behind the nose. The WAP-7 stands on two three-axle bogies, LHB coaches on two Fiat bogies. */
export function axleOffsets(coaches: Pick<Coach, 'kind'>[]): number[] { const a: number[] = []; let x = 0; for (const c of coaches) { const loco = c.kind === 'loco', len = loco ? LOCO : COACH, m = x + len / 2; a.push(...(loco ? [-7.55, -5.7, -3.85, 3.85, 5.7, 7.55] : [-BOGIE - BASE, -BOGIE + BASE, BOGIE - BASE, BOGIE + BASE]).map((d) => m + d)); x += len; } return a; }

/** Rail joints near a chainage. Long-welded rail only murmurs at its 13 m welds; yards, turnouts, bridge ends and older stretches knock. Which stretches are old is artistic. */
export function jointFinder(route: RouteData): JointFinder {
  const hard: Joint[] = []; for (const t of tracksOf(route)) if (t.id > 1 && t.dFrom === 0) for (const [s, dir] of [[t.s0, 1], [t.s1, -1]]) hard.push({ s, g: 0.9 }, { s: s + dir * 11.6, g: 0.65 }, { s: s + dir * 27.3, g: 1.15 }); for (const f of route.features) if (f.type === 'bridge' && f.side === 0) hard.push({ s: f.s0, g: 0.8 }, { s: f.s1, g: 0.8 }); hard.sort((a, b) => a.s - b.s); const yards = stationSpans(route).map((q) => [q.s0 - 250, q.s1 + 250]);
  return (a, b, out) => { const yard = yards.some(([y0, y1]) => y1 > a && y0 < b); for (let k = Math.ceil(a / RAIL); k * RAIL <= b; k++) { const old = hash2(Math.floor((k * RAIL) / 4200), 71) < 0.45, panel = k % 3 === 0; out.push({ s: k * RAIL, g: yard ? 0.62 : old && panel ? 0.95 : 0.19 + 0.14 * hash2(k, 5) }); } let i = 0, j = hard.length; while (i < j) { const m = (i + j) >> 1; if (hard[m].s < a) i = m + 1; else j = m; } for (; i < hard.length && hard[i].s <= b; i++) out.push(hard[i]); return out; };
}

const M = new THREE.Matrix4(), P = new THREE.Vector3();
const within = (s: number, a: number, b: number, soft: number) => (s < a ? smooth(soft, 0, a - s) : s > b ? smooth(soft, 0, s - b) : 1);
export class Senses {
  readonly out: Sense; private stations: StationSpan[]; private length: number; private seen = { t: -9, window: 0.6, fan: false, door: false }; private last = { t: 0, dist: -1, mode: '' }; private ac: boolean[];
  constructor(private ctx: Ctx) { const c = ctx.route.consist.coaches, axles = axleOffsets(c); this.stations = stationSpans(ctx.route); this.length = axles[axles.length - 1] + 3; this.ac = c.map((x) => ['ac1', 'ac2', 'ac3', 'chair'].includes(x.kind)); this.out = { speed: 0, accel: 0, nose: 0, ear: 0, side: 0, beyond: 0, inside: false, ac: false, window: 1, locoDist: 0, locoRate: 0, cab: false, axles, tunnel: 0, bridge: 0, bridgeKind: 'stone', curvature: 0, passing: 0, passingSpeed: 0, night: 0, hour: 12, rain: 0, wind: 0, biome: 'tn_dry_plain' as BiomeId, village: 0, river: 0, crowd: 0, fan: false, crossing: Infinity }; }
  /** Ask the coach what is open. Twice a second is plenty; a touch asks at once. */
  refresh() { this.seen.t = -9; }
  private look(now: number, door: boolean) { const q = this.seen; if (now - q.t < 0.5) return; q.t = now; let glass: boolean | null = null, metal = true; q.door = false; for (const i of getInteractables()) { if (i.id === 'glass') glass = !!i.value; else if (i.id === 'shutter') metal = !!i.value; else if (i.id === 'fan') q.fan = !!i.value; else if (i.id === 'door') q.door = !!i.value; } q.window = door ? (q.door ? 1 : 0.16) : glass === null ? 0.55 : (glass ? 1 : 0.13) * (metal ? 1 : 0.3); }
  /** Route events (horn boards) measured from the loco, everything else from the listener. */
  read(now: number): Sense {
    const c = this.ctx, o = this.out, cam = c.camera.position, wx = cam.x + c.origin.x, wz = cam.z + c.origin.z, e = c.env; o.speed = c.speed; o.accel = c.train.accel; o.nose = c.visualS; const near = c.track.nearest(wx, wz, c.visualS, c.cameraInside ? 700 : 3000); o.ear = near.s; const f = c.track.frameAt(near.s), up = cam.y + c.origin.y - f.y; o.inside = c.cameraInside; o.side = o.inside ? 1 : Math.hypot(near.d, Math.max(0, up - 1)); o.beyond = o.inside ? 0 : Math.max(0, o.ear - o.nose, o.nose - this.length - o.ear); o.cab = c.cameraMode === 'cab' && o.inside;
    const back = o.nose - o.ear, idx = clamp(back < LOCO ? 0 : 1 + Math.floor((back - LOCO) / COACH), 0, this.ac.length - 1); o.ac = o.inside && this.ac[idx]; if (o.inside) this.look(now, c.cameraMode === 'door'); o.fan = this.seen.fan; o.window = !o.inside ? 1 : o.cab ? 0.3 : o.ac && c.cameraMode !== 'door' ? 0.02 : this.seen.window;
    c.pose.getCoachFrame(0, M); P.setFromMatrixPosition(M); const dist = c.pose.coachCount ? P.distanceTo(cam) : Math.hypot(o.nose - o.ear, o.side), dt = now - this.last.t, cut = this.last.mode !== c.cameraMode || dt > 1.5 || dt <= 0; o.locoRate = o.inside || cut || this.last.dist < 0 ? 0 : o.locoRate + ((clamp((dist - this.last.dist) / dt, -90, 90) - o.locoRate) * 0.5); o.locoDist = dist; this.last = { t: now, dist, mode: c.cameraMode };
    o.curvature = f.curvature; o.night = e.night; o.hour = e.hourLocal; o.rain = e.rain; o.wind = Math.hypot(e.wind.x, e.wind.y); const b = c.track.biomeAt(o.ear); o.biome = b.mix > 0.5 ? b.b : b.a; const pass = (c.scene.userData.train as { passing?: { k: number; speed: number } } | undefined)?.passing; o.passing = pass?.k ?? 0; o.passingSpeed = pass?.speed ?? 0;
    o.tunnel = o.bridge = o.village = o.river = 0; o.crossing = Infinity; for (const q of c.route.features) { if (q.s1 < o.ear - 1500 || q.s0 > o.ear + 1500) continue; if (q.type === 'tunnel' && q.side === 0) o.tunnel = Math.max(o.tunnel, within(o.ear, q.s0, q.s1, 14) * smooth(30, 8, o.side)); else if (q.type === 'bridge' && q.side === 0) { const k = within(o.ear, q.s0, q.s1, 12); if (k > o.bridge) { o.bridge = k; const kind = String(q.params?.kind ?? 'girder'); o.bridgeKind = kind === 'truss' || kind === 'girder' ? 'steel' : 'stone'; } } else if (q.type === 'town') o.village = Math.max(o.village, within(o.ear, q.s0, q.s1, 1400)); else if (q.type === 'river' && !q.params?.dry) o.river = Math.max(o.river, within(o.ear, q.s0, q.s1, 110)); else if (q.type === 'levelcrossing' && q.params?.gated && Math.abs(q.s0 - o.nose) < 1100) { const d = (q.s0 + q.s1) / 2 - o.ear; if (Math.abs(d) < Math.abs(o.crossing)) o.crossing = d; } }
    if (o.village === 0) o.village = hash2(Math.floor(o.ear / 1700), 13) < 0.4 ? 0.45 : 0;
    o.crowd = 0; for (const q of this.stations) if (o.ear > q.s0 - 160 && o.ear < q.s1 + 160) { const busy = q.stop >= 0 ? { 1: 1, 2: 0.7, 3: 0.45 }[q.layout.tier] : { 1: 0.7, 2: 0.4, 3: 0.12 }[q.layout.tier], late = e.hourLocal < 4.5 || e.hourLocal > 23 ? 0.5 : 1; o.crowd = Math.max(o.crowd, within(o.ear, q.s0, q.s1, 160) * busy * late * smooth(70, 12, o.side)); } return o;
  }
}
