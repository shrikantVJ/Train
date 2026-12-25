/** Turns named nodes of the coach model into moving parts. Pivots are rebuilt from the geometry, because the asset pipeline re-centres quantised meshes. */
import * as THREE from 'three';
import { bayX, type Layout } from './layout';
import { Spring } from './cloth';

export interface Part { kind: string; bay: number; tag: string; name: string; pivot: THREE.Group; box: THREE.Box3; spring: Spring; /** maps spring value 0..1 to a pose */ pose: (x: number) => void; hi: { value: number }; axis?: THREE.Vector3; radius?: number }
const DOOR = /^door_([FR])_([LR])$/;
const RX = /^(fan_blades|shutter_glass|shutter_metal|berth_middle|table|switch|chain|blind|reading|curtain)_(\d+)(?:_([A-Za-z0-9]+))?$/;
/** Centre and thinnest direction of the vertices: the axle of a fan. */
function axle(o: THREE.Object3D): { c: THREE.Vector3; n: THREE.Vector3; r: number } {
  const pts: THREE.Vector3[] = []; o.traverse((x) => { const g = (x as THREE.Mesh).geometry; if (!g) return; const p = g.attributes.position, step = Math.max(1, Math.floor(p.count / 3000)); for (let i = 0; i < p.count; i += step) pts.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(x.matrixWorld)); });
  const b = new THREE.Box3().setFromPoints(pts), c = b.getCenter(new THREE.Vector3()), m = new Float64Array(9), a = new THREE.Vector3(); for (const p of pts) a.add(p); a.divideScalar(pts.length); for (const p of pts) { const d = [p.x - a.x, p.y - a.y, p.z - a.z]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) m[i * 3 + j] += d[i] * d[j]; }
  const tr = m[0] + m[4] + m[8]; let v = new THREE.Vector3(0.31, 0.83, 0.47); for (let k = 0; k < 120; k++) v = new THREE.Vector3(tr * v.x - (m[0] * v.x + m[1] * v.y + m[2] * v.z), tr * v.y - (m[3] * v.x + m[4] * v.y + m[5] * v.z), tr * v.z - (m[6] * v.x + m[7] * v.y + m[8] * v.z)).normalize();
  if (v.y < 0) v.negate(); // The farthest vertices are the three blade tips; the circle through them gives the true axle even if vertices are unevenly spread.
  let c2 = a.clone(); for (let it = 0; it < 60; it++) { let far = pts[0], fd = 0; for (const p of pts) { const d = p.clone().sub(c2).addScaledVector(v, -p.clone().sub(c2).dot(v)).lengthSq(); if (d > fd) { fd = d; far = p; } } const dir = far.clone().sub(c2); dir.addScaledVector(v, -dir.dot(v)); c2.addScaledVector(dir, 1 / (it + 2)); } void c;
  let r = 0; for (const p of pts) { const d = p.clone().sub(c2); d.addScaledVector(v, -d.dot(v)); r = Math.max(r, d.length()); } return { c: c2, n: v, r };
}
export function collectParts(root: THREE.Object3D, l: Layout): Part[] {
  root.updateMatrixWorld(true); const found: THREE.Object3D[] = []; root.traverse((o) => { if ((RX.test(o.name) || DOOR.test(o.name)) && !found.some((f) => { let p: THREE.Object3D | null = o.parent; while (p) { if (p === f) return true; p = p.parent; } return false; })) found.push(o); }); const parts: Part[] = [];
  for (const o of found) { const dm = DOOR.exec(o.name), [, kind, b, tag = ''] = dm ? ['', 'door', '0', dm[1] + dm[2]] : RX.exec(o.name)!, bay = +b, box = new THREE.Box3().setFromObject(o); if (box.isEmpty()) continue; const s = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3()), pivot = new THREE.Group(); pivot.name = `pivot_${o.name}`; const at = c.clone(); let pose: Part['pose'] = () => {}, axis: THREE.Vector3 | undefined, radius: number | undefined; const spring = new Spring(0, 0, 90, 14), x0 = bayX(l, bay);
    /* a plain node above the mesh keeps the artist's hinge */ const hinge = !(o as THREE.Mesh).isMesh && Math.abs(o.scale.x - 1) < 1e-4 && o.getWorldPosition(new THREE.Vector3()).lengthSq() > 1e-6 ? new THREE.Vector3().setFromMatrixPosition(o.matrixWorld) : null; if (hinge) at.copy(hinge);
    if (kind === 'fan_blades') { const f = axle(o); at.copy(f.c); axis = f.n; radius = f.r; if (hinge && hinge.distanceTo(f.c) < 0.12) { at.copy(hinge); axis = new THREE.Vector3(0, 1, 0).applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion())); if (Math.abs(axis.dot(f.n)) < 0.96) axis = f.n; } }
    else if (kind.startsWith('shutter')) { const up = c.y - l.winY, y = at.y; /* 0 open (up in the wall), 1 closed and centred on the opening */ pose = up > 0.2 ? (x) => { pivot.position.y = y - up * x; } : (x) => { pivot.position.y = y + (1 - x) * l.winH * 0.985; }; spring.k = 60; spring.c = 13; }
    else if (kind === 'berth_middle') { const e = Math.sign(c.x - x0) || 1, folded = s.y > s.x; if (!hinge) at.set(e > 0 ? box.max.x : box.min.x, folded ? box.max.y : box.min.y + s.y * 0.5, c.z); /* 0 backrest, 1 bed */ const bed = folded ? -Math.PI / 2 : 0, down = folded ? 0 : Math.PI / 2; pose = (x) => { pivot.rotation.z = e * (down + (bed - down) * x); }; spring.k = 46; spring.c = 10; }
    else if (kind === 'table') { const wall = Math.sign(c.z), folded = s.y > s.z; if (!hinge) at.set(c.x, folded ? box.max.y : c.y, wall > 0 ? box.max.z : box.min.z); /* 1 open */ pose = (x) => { const open = folded ? 1 : 0, shut = folded ? 0 : 1; pivot.rotation.x = wall * -1.5 * (shut + (open - shut) * x) * (folded ? -1 : 1); }; spring.x = spring.target = folded ? 0 : 1; }
    else if (kind === 'switch') { pose = (x) => { pivot.rotation.x = (x - 0.5) * 0.2 * Math.sign(c.z); }; spring.k = 600; spring.c = 30; }
    else if (kind === 'chain') { const y = at.y; pose = (x) => { pivot.position.y = y - 0.03 * x; pivot.rotation.x = 0.12 * x; }; spring.k = 260; spring.c = 7; }
    else if (kind === 'door') { const e = Math.sign(c.x), side = Math.sign(c.z), hx = e * 11.29; if (!hinge) at.set(hx, box.min.y, side * (l.wallZ + 0.02)); const shut = new THREE.Vector3(-e, 0, 0), open = new THREE.Vector3(0, 0, -side), was = s.x < s.z, now = was ? open : shut, q0 = new THREE.Quaternion().setFromUnitVectors(now, shut), q1 = new THREE.Quaternion().setFromUnitVectors(now, open); pose = (x) => { pivot.quaternion.slerpQuaternions(q0, q1, x); }; spring.x = spring.target = was ? 1 : 0; spring.k = 16; spring.c = 5.5; }
    else if (kind === 'blind') { at.y = box.max.y; pose = (x) => { pivot.scale.y = 0.08 + 0.92 * x; }; spring.k = 50; spring.c = 14; }
    else if (kind === 'curtain') { at.set(box.min.x, box.max.y, c.z); pose = (x) => { pivot.scale.x = 0.24 + 0.76 * x; }; spring.x = spring.target = 1; spring.k = 40; spring.c = 12; }
    pivot.position.copy(at); root.add(pivot); pivot.updateMatrixWorld(true); pivot.attach(o); parts.push({ kind, bay, tag, name: o.name, pivot, box, spring, pose, hi: { value: 0 }, axis, radius }); }
  return parts;
}
