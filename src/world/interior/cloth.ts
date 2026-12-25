/** Small position-based cloth for the towel (gamcha) and two-link pendulums for straps. Runs in the coach frame. */
import * as THREE from 'three';
export class Cloth {
  readonly geo: THREE.BufferGeometry; private p: Float32Array; private q: Float32Array; private pinned: Uint8Array; private links: [number, number, number][] = []; private acc = 0;
  constructor(readonly w: number, readonly h: number, readonly nx = 11, readonly ny = 17, pins: number[] = [0, 0.5, 1], gather = 0.72) {
    const n = nx * ny; this.p = new Float32Array(n * 3); this.q = new Float32Array(n * 3); this.pinned = new Uint8Array(n); const uv = new Float32Array(n * 2), idx: number[] = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, u = i / (nx - 1), v = j / (ny - 1); this.p.set([(u - 0.5) * w * gather, -v * h, Math.sin(u * 17) * 0.022 * (0.4 + v)], k * 3); uv.set([u, 1 - v], k * 2); if (i < nx - 1 && j < ny - 1) idx.push(k, k + nx, k + 1, k + 1, k + nx, k + nx + 1); }
    this.q.set(this.p); for (const u of pins) this.pinned[Math.round(u * (nx - 1))] = 1; const L = (a: number, b: number, d: number) => this.links.push([a, b, d]), dx = w / (nx - 1), dy = h / (ny - 1);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i; if (i < nx - 1) L(k, k + 1, dx); if (j < ny - 1) L(k, k + nx, dy); if (i < nx - 1 && j < ny - 1) { L(k, k + nx + 1, Math.hypot(dx, dy)); L(k + 1, k + nx, Math.hypot(dx, dy)); } if (j < ny - 2) L(k, k + 2 * nx, 2 * dy); }
    this.geo = new THREE.BufferGeometry(); this.geo.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); this.geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); this.geo.setIndex(idx); for (let i = 0; i < 90; i++) this.step(new THREE.Vector3(0, -9.8, 0), 0, 0, 1 / 60); this.geo.computeVertexNormals(); this.geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, -h / 2, 0), h);
  }
  /** g: effective gravity in the cloth's frame; wind: strength of the draught along x; t: time */
  update(g: THREE.Vector3, wind: number, t: number, dt: number) { this.acc = Math.min(this.acc + dt, 0.05); let moved = false; while (this.acc >= 1 / 60) { this.step(g, wind, t, 1 / 60); this.acc -= 1 / 60; moved = true; } if (moved) { this.geo.attributes.position.needsUpdate = true; this.geo.computeVertexNormals(); } }
  poke(x: number, z: number) { for (let k = 0; k < this.p.length; k += 3) { const v = -this.p[k + 1] / this.h; this.q[k] -= x * v; this.q[k + 2] -= z * v; } }
  private step(g: THREE.Vector3, wind: number, t: number, h: number) {
    const { p, q, pinned } = this, h2 = h * h;
    for (let i = 0, k = 0; k < p.length; i++, k += 3) { if (pinned[i]) continue; const w = wind * (0.55 + 0.45 * Math.sin(t * 5.1 + p[k + 1] * 9 + p[k] * 4)) * (0.6 + 0.4 * Math.sin(t * 1.7)), wz = wind * 0.7 * Math.sin(t * 6.7 + p[k] * 14 + p[k + 1] * 5);
      const ax = g.x - w, ay = g.y, az = g.z + wz, x = p[k], y = p[k + 1], z = p[k + 2]; p[k] += (x - q[k]) * 0.985 + ax * h2; p[k + 1] += (y - q[k + 1]) * 0.985 + ay * h2; p[k + 2] += (z - q[k + 2]) * 0.985 + az * h2; if (p[k + 2] < -0.045) p[k + 2] = -0.045; q[k] = x; q[k + 1] = y; q[k + 2] = z; }
    for (let it = 0; it < 4; it++) for (const [a, b, d] of this.links) { const i = a * 3, j = b * 3, x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2], l = Math.sqrt(x * x + y * y + z * z) || 1e-6, wa = pinned[a] ? 0 : 1, wb = pinned[b] ? 0 : 1, s = wa + wb; if (!s) continue; const f = (l - d) / l / s; if (wa) { p[i] += x * f; p[i + 1] += y * f; p[i + 2] += z * f; } if (wb) { p[j] -= x * f; p[j + 1] -= y * f; p[j + 2] -= z * f; } }
  }
}
/** Damped pendulum in two axes; angle follows the effective gravity. */
export class Pendulum { x = 0; z = 0; private vx = 0; private vz = 0; constructor(readonly len: number, readonly drag = 0.7) {}
  update(g: THREE.Vector3, dt: number) { const n = Math.ceil(dt / 0.012); dt /= n; for (let i = 0; i < n; i++) { this.vx += ((g.x * Math.cos(this.x) + g.y * Math.sin(this.x)) / this.len - this.vx * this.drag) * dt; this.vz += ((g.z * Math.cos(this.z) + g.y * Math.sin(this.z)) / this.len - this.vz * this.drag) * dt; this.x += this.vx * dt; this.z += this.vz * dt; } }
  push(vx: number, vz: number) { this.vx += vx; this.vz += vz; } apply(o: THREE.Object3D) { o.rotation.set(-this.z, 0, this.x); } }
/** Critically usable spring for all interactions. */
export class Spring { v = 0; constructor(public x: number, public target = x, public k = 120, public c = 15) {} update(dt: number) { const n = Math.ceil(dt / 0.016); dt /= Math.max(1, n); for (let i = 0; i < n; i++) { this.v += (this.k * (this.target - this.x) - this.c * this.v) * dt; this.x += this.v * dt; } return this.x; } get still() { return Math.abs(this.v) < 1e-3 && Math.abs(this.x - this.target) < 1e-3; } }
