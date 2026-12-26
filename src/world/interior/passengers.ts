/** The people you share the coach with, and the grab handles that swing above them. Who sits where depends on the bay, so a seat always has the same company. */
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { AssetLibrary } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { Pendulum } from './cloth';
import { bayX, type Layout, type Seat } from './layout';
import { CHAIR, EMU, EMU_BENCHES, seatView } from './seats';
import { propLight, type Dress } from './props';

/** Parts of the `int_people` kit. Origin on the floor under the hips, facing +X, made for a seat 0.45 m high; `lie` has its origin on the mattress, head at -Z. */
export type Who = 'sit_phone' | 'sit_doze' | 'sit_look' | 'sit_read' | 'lie_sleep';
export interface Place { who: Who; x: number; y: number; z: number; yaw: number; /** breath and sway offset */ phase: number }
const SEATED: Who[] = ['sit_doze', 'sit_phone', 'sit_look', 'sit_read'];

/** Everyone near this seat, nearest first. Never puts a person in your place, across your window or on the seat you look past. */
export function castFor(l: Layout, seat: Seat): Place[] {
  const F = l.floor, out: Place[] = [], put = (who: Who, x: number, z: number, facing: number, y = F + 0.02) => out.push({ who, x, y, z, yaw: facing > 0 ? 0 : Math.PI, phase: hash2(Math.round(x * 10), Math.round(z * 10)) * 6.28 });
  if (l.asset === 'int_sleeper' || l.asset === 'int_ac3') {
    const x = bayX(l, seat.bay), right = seat.side === 'R', up = F + 1.655; const lie = (lx: number, z: number, y: number) => out.push({ who: 'lie_sleep', x: lx, y, z, yaw: 0, phase: 1 });
    if (right) { put('sit_look', x + 0.6, -1.12, -1); put('sit_phone', x + 0.6, -0.42, -1); put('sit_doze', x - 0.6, -0.86, 1); lie(x - 0.595, -0.55, up); } else { const mine = seat.berth ? (seat.berth - 1) % 8 : 0, front = mine > 2 ? -1 : 1; put('sit_phone', x + front * 0.6, -0.3, -front); put('sit_doze', x - front * 0.6, -0.1, front); lie(x + front * 0.595, -0.55, up); }
    if (seat.bay < l.bays) { const n = bayX(l, seat.bay + 1); put('sit_read', n + 0.6, -0.35, -1); if (right) put('sit_doze', n - 0.6, -0.15, 1); } if (seat.bay > 1) { const n = bayX(l, seat.bay - 1); put('sit_look', n - 0.6, -0.3, 1); }
  } else if (l.asset === 'int_chair') {
    const me = seatView('int_chair', seat.berth); for (let n = 1; n <= 78; n++) { const v = seatView('int_chair', n), d = (v.seat.x - me.seat.x) * me.facing; if (n === me.number || Math.abs(d) > 2.6 || hash2(n, 5) > 0.72) continue; /* the seat beside you stays free, and nobody sits in front of your window */ if (v.side === me.side && Math.abs(d) < 0.2) continue; put(SEATED[Math.floor(hash2(n, 9) * 3.99)], v.seat.x - v.facing * 0.06, v.seat.z, v.facing, F + 0.012); }
  } else if (l.asset === 'int_emu') {
    const me = seatView('int_emu', seat.berth); EMU_BENCHES.forEach((b, i) => { for (let k = 0; k < 3; k++) { const n = i * 3 + k + 1, v = seatView('int_emu', n), ahead = (v.seat.x - me.seat.x) * me.facing; if (n === me.number || Math.abs(ahead) > 3.2 || hash2(n, 3) > 0.6) continue; if (v.side === me.side && (Math.abs(ahead) < 0.2 ? k < 2 : ahead > 0 && ahead < 1.6 && k === 0)) continue; put(SEATED[Math.floor(hash2(n, 8) * 3.99)], b.x + b.facing * 0.27, v.z, b.facing, F - 0.01); } });
  }
  const e = seat.side === 'R' ? 1 : -1, mx = isRow(l) ? seatView(l.asset as 'int_chair', seat.berth).x : bayX(l, seat.bay) - 0.5; return out.sort((a, b) => Math.hypot(a.x - mx, a.z - e) - Math.hypot(b.x - mx, b.z - e));
}
const isRow = (l: Layout) => l.asset === 'int_chair' || l.asset === 'int_emu';

/** Lamp light by facing and by how open the spot is (baked), daylight from the nearer window. */
function light(g: THREE.BufferGeometry, side: number, yaw: number) {
  const n = g.attributes.normal, a = g.attributes.color, c = new Float32Array(n.count * 4), cs = Math.cos(yaw), sn = Math.sin(yaw); for (let i = 0; i < n.count; i++) { const open = a ? Math.min(1, 0.25 + 0.95 * a.getW(i)) : 0.7, nx = n.getX(i), ny = n.getY(i), nz = -sn * nx + cs * n.getZ(i), lamp = 0.52 * open * (0.4 + 0.6 * Math.max(0, ny)), day = open * (0.2 + 0.2 * Math.max(0, ny) + 0.42 * Math.max(0, nz * side) + 0.16 * Math.max(0, -nz * side)); c[i * 4] = Math.sqrt(lamp / 4); c[i * 4 + 1] = Math.sqrt((lamp * 0.96) / 4); c[i * 4 + 2] = Math.sqrt((lamp * 0.88) / 4); c[i * 4 + 3] = day; } g.setAttribute('color', new THREE.BufferAttribute(c, 4));
}
export class Company {
  readonly root = new THREE.Group(); private who: { o: THREE.Object3D; p: Place; y: number }[] = []; private made: { dispose(): void }[] = []; private run = 0;
  constructor() { this.root.name = 'company'; }
  clear() { this.run++; this.root.clear(); this.made.forEach((m) => m.dispose()); this.made = []; this.who = []; }
  /** `count` limits people by phone class. Missing kit: the coach is simply empty. */
  async seat(assets: AssetLibrary, level: number, l: Layout, seat: Seat, count: number, dress: (o: THREE.Object3D) => { dispose(): void }[], ready: (o: THREE.Object3D) => void) {
    this.clear(); const run = this.run, cast = castFor(l, seat).slice(0, count); try { const kit = new Map<Who, THREE.Object3D>(); const model = (await assets.load('int_people', level)).lods[0]; for (const w of new Set(cast.map((c) => c.who))) { const o = model.getObjectByName(w); if (o) kit.set(w, o); } if (run !== this.run) return; for (const p of cast) { const part = kit.get(p.who); if (!part) continue; const g = new THREE.Group(), o = part.clone(true); o.position.set(0, 0, 0); o.traverse((x) => { const m = x as THREE.Mesh; if (m.isMesh) { m.geometry = m.geometry.clone(); light(m.geometry, p.z > 0 ? 1 : -1, p.yaw); this.made.push(m.geometry); } }); g.add(o); g.position.set(p.x, p.y, p.z); g.rotation.y = p.yaw; this.root.add(g); this.who.push({ o: g, p, y: p.y }); } this.made.push(...dress(this.root)); ready(this.root); } catch (e) { console.warn('[interior] passengers', (e as Error).message); }
  }
  /** Bodies give a little to the ride; sleepers breathe. */
  update(g: THREE.Vector3, t: number) { for (const { o, p } of this.who) { const s = p.who === 'lie_sleep' ? 0 : 1; o.rotation.set(s * g.z * 0.012 + s * 0.006 * Math.sin(t * 0.7 + p.phase), p.yaw + s * 0.008 * Math.sin(t * 0.41 + p.phase), -s * g.x * 0.01); o.scale.y = 1 + (s ? 0.0016 : 0.012) * Math.sin(t * 1.5 + p.phase); } }
}

/** Rows of grab handles over the doorways and the aisle of a suburban car. Each hangs from a rod along the car and swings on its own beat. */
export class Handles {
  readonly mesh: THREE.InstancedMesh; /** handles far down the car, in a few facets */ readonly far: THREE.InstancedMesh; private split = 0; private at: THREE.Vector3[] = []; private swing: Pendulum[] = []; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private one = new THREE.Vector3(1, 1, 1);
  constructor(l: Layout, dress: Dress, low: boolean, x0 = 0) {
    const y = l.floor + 1.98, flat = (g: THREE.BufferGeometry) => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!['position', 'normal', 'uv'].includes(k)) x.deleteAttribute(k); return x; }, shape = new THREE.CatmullRomCurve3([[0, -0.152], [0.012, -0.153], [0.052, -0.236], [0.056, -0.25], [0.044, -0.262], [0, -0.265], [-0.044, -0.262], [-0.056, -0.25], [-0.052, -0.236], [-0.012, -0.153]].map(([a, b]) => new THREE.Vector3(0, b, a)), true, 'centripetal');
    const make = (n: number, r: number, box: (w: number, h: number, d: number) => THREE.BufferGeometry) => propLight(mergeGeometries([new THREE.TubeGeometry(shape, n, 0.0082, r, true), new THREE.CylinderGeometry(0.021, 0.021, 0.03, Math.max(5, Math.round(n / 2.4)), 1).rotateZ(Math.PI / 2), box(0.022, 0.13, 0.005).translate(0, -0.082, 0), box(0.026, 0.024, 0.026).translate(0, -0.148, 0)].map(flat))!, 0.62, 0.34), plainBox = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d), g = low ? make(20, 5, plainBox) : make(44, 8, (w, h, d) => new RoundedBoxGeometry(w, h, d, 1, Math.min(w, h, d) * 0.3));
    for (const z of [-0.62, 0.62]) for (let x = -9.3; x < 9.35; x += 0.31) { const door = EMU.doors.some((d) => Math.abs(d - x) < 0.95); if (door || Math.round(x / 0.31) % 2 === 0) this.at.push(new THREE.Vector3(x + 0.02 * hash2(Math.round(x * 100), 4), y, z)); }
    const near = (p: THREE.Vector3) => Math.abs(p.x - x0) < 2.9; this.at.sort((a, b) => +near(b) - +near(a)); this.split = this.at.filter(near).length;
    this.swing = Array.from({ length: 12 }, (_, i) => new Pendulum(0.2 + 0.012 * i, 0.35)); const m = dress(new THREE.MeshStandardMaterial({ name: 'grab_handle', color: '#c7b23a', roughness: 0.42 })); this.mesh = new THREE.InstancedMesh(g, m, Math.max(1, this.split)); this.far = new THREE.InstancedMesh(make(10, 3, plainBox), m, Math.max(1, this.at.length - this.split)); this.mesh.count = this.split; this.far.count = this.at.length - this.split; this.mesh.frustumCulled = this.far.frustumCulled = false; this.mesh.add(this.far); this.update(new THREE.Vector3(0, -9.8, 0), 0, 0, 0.016);
  }
  update(g: THREE.Vector3, wind: number, t: number, dt: number) { const v = new THREE.Vector3(); this.swing.forEach((p, i) => p.update(v.set(g.x * 1.6 - wind * 0.4 * (0.6 + 0.4 * Math.sin(t * 4 + i)), g.y, g.z * 1.9 + 0.12 * Math.sin(t * (4.1 + i * 0.13) + i)), dt)); this.at.forEach((p, i) => { const s = this.swing[(i * 5) % 12]; this.q.setFromEuler(this.e.set(-s.z, 0, s.x * 0.5)); this.m.compose(p, this.q, this.one); if (i < this.split) this.mesh.setMatrixAt(i, this.m); else this.far.setMatrixAt(i - this.split, this.m); }); this.mesh.instanceMatrix.needsUpdate = this.far.instanceMatrix.needsUpdate = true; }
  dispose() { this.mesh.removeFromParent(); this.far.geometry.dispose(); this.far.dispose(); this.mesh.geometry.dispose(); (this.mesh.material as THREE.Material).dispose(); this.mesh.dispose(); }
}

/** Every folded tray table of the chair car in one draw. Yours opens as a real table, so its folded copy is left out. */
export function foldedTrays(dress: Dress, seat: Seat, low: boolean): THREE.InstancedMesh {
  const g = new RoundedBoxGeometry(0.02, 0.27, 0.39, low ? 1 : 2, 0.007), m = new THREE.InstancedMesh(propLight(g, 0.42, 0.2), dress(new THREE.MeshStandardMaterial({ name: 'tray', color: '#a7aaa8', roughness: 0.4 })), 80), k = new THREE.Matrix4(), e = new THREE.Euler(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1); let n = 0;
  for (let i = 1; i <= 78; i++) { const v = seatView('int_chair', i), row = v.row - 1 + v.facing; if (i === seat.berth || row < 0 || row >= CHAIR.rows || (row < CHAIR.rows / 2 ? 1 : -1) !== v.facing || (row === CHAIR.rows - 1 && v.side > 0) || (low && Math.abs(v.row - seatView('int_chair', seat.berth).row) > 5)) continue; m.setMatrixAt(n++, k.compose(trayHinge(i).add(new THREE.Vector3(v.facing * -0.022, 0.135, 0)), q.setFromEuler(e.set(0, 0, v.facing * 0.2)), one)); } m.count = n; m.frustumCulled = false; return m;
}
/** Hinge of the tray in front of a seat: on the back of the seat ahead. */
export const trayHinge = (n: number) => { const v = seatView('int_chair', n); return new THREE.Vector3(v.seat.x + v.facing * (CHAIR.pitch - 0.35), v.seat.y + 0.255, v.seat.z); };
