/** Map camera: a perspective camera over a plane, with touch, mouse, wheel and keyboard input, inertia and smooth flights. */
import * as THREE from 'three';
import { clamp, damp, smooth } from '../../core/rng';
import { WIN } from './geo';

const FOV = 32, TAN = Math.tan((FOV * Math.PI) / 360);
export const Z_MIN = -3.1, Z_MAX = 9.6;
export interface View { x: number; y: number; /** log2 of CSS pixels per map km */ z: number; /** tilt from straight down, radians */ t: number }
export interface Insets { top: number; right: number; bottom: number; left: number }
interface Flight { a: View; b: View; t: number; dur: number; path: (k: number) => { x: number; y: number; z: number } }

/** van Wijk and Nuij: zoom out, travel, zoom in, at a constant perceived speed. */
function flightPath(a: View, b: View, px: number): { path: Flight['path']; len: number } {
  const w0 = px / 2 ** a.z, w1 = px / 2 ** b.z, dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy, rho = 1.25, r2 = rho * rho;
  if (d2 < (w0 * 1e-3) ** 2) { const S = Math.log(w1 / w0) / rho; return { len: Math.abs(S), path: (k) => ({ x: a.x + k * dx, y: a.y + k * dy, z: a.z + (b.z - a.z) * k }) }; }
  const d = Math.sqrt(d2), b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d2) / (2 * w0 * r2 * d), b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d2) / (2 * w1 * r2 * d), r = (v: number) => Math.log(Math.sqrt(v * v + 1) - v), s0 = r(b0), S = (r(b1) - s0) / rho;
  return { len: S, path: (k) => { const s = k * S, u = (w0 / (r2 * d)) * (Math.cosh(s0) * Math.tanh(rho * s + s0) - Math.sinh(s0)); return { x: a.x + u * dx, y: a.y + u * dy, z: Math.log2((px * Math.cosh(rho * s + s0)) / (w0 * Math.cosh(s0))) }; } };
}

export class MapCamera {
  readonly cam = new THREE.PerspectiveCamera(FOV, 1, 1, 10); readonly view: View = { x: 0, y: 0, z: -2, t: 0 };
  w = 1; h = 1; /** changes whenever the picture must be redrawn */ version = 0; interacting = false; lastInput = -1e9;
  onTap: (x: number, y: number, touch: boolean) => boolean = () => false; onHover: (x: number, y: number) => void = () => {}; /** the person took over from a flight or follow */ onGrab: () => void = () => {};
  private flight: Flight | null = null; private vx = 0; private vy = 0; private zGoal: number | null = null; private zx = 0; private zy = 0; private ptr = new Map<number, { x: number; y: number; x0: number; y0: number; t0: number }>();
  private mode: 'none' | 'pan' | 'pair' | 'zoom' | 'tilt' = 'none'; private lastTap = { x: 0, y: 0, t: -1e9 }; private moved = false; private last = { x: 0, y: 0, t: 0 }; private pair = { d: 0, x: 0, y: 0, d0: 0, y0a: 0, y0b: 0 }; private ray = new THREE.Raycaster(); private nd = new THREE.Vector2(); private keys = new Set<string>(); private off: (() => void)[] = [];
  private m = new Float64Array(16); readonly pvm = new THREE.Matrix4();

  constructor(private el: HTMLElement, private reduced: () => boolean) {
    const on = <K extends keyof HTMLElementEventMap>(t: K, f: (e: HTMLElementEventMap[K]) => void, o?: AddEventListenerOptions) => { el.addEventListener(t, f as EventListener, o); this.off.push(() => el.removeEventListener(t, f as EventListener)); };
    on('pointerdown', (e) => this.down(e)); on('pointermove', (e) => this.move(e)); on('pointerup', (e) => this.up(e, false)); on('pointercancel', (e) => this.up(e, true)); on('contextmenu', (e) => e.preventDefault());
    on('wheel', (e) => { e.preventDefault(); this.grab(); const k = e.deltaMode === 1 ? 24 : 1; if (e.shiftKey) { this.view.t = clamp(this.view.t - e.deltaY * k * 0.0018, 0, this.maxTilt()); this.version++; return; } const p = this.local(e); this.zx = p.x; this.zy = p.y; this.zGoal = clamp((this.zGoal ?? this.view.z) - clamp(e.deltaY * k, -240, 240) * (e.ctrlKey ? 0.012 : 0.0034), Z_MIN, Z_MAX); }, { passive: false });
    on('keydown', (e) => { if (/^(Arrow|[+=\-_])/.test(e.key)) { this.keys.add(e.key); this.grab(); e.preventDefault(); } }); on('keyup', (e) => this.keys.delete(e.key)); on('blur', () => this.keys.clear());
  }
  dispose() { this.off.forEach((f) => f()); }
  private local(e: { clientX: number; clientY: number }) { const r = this.el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  private grab() { if (this.flight) this.flight = null; this.lastInput = performance.now(); this.onGrab(); }
  maxTilt(z = this.view.z) { return 0.72 + 0.32 * smooth(-1, 4, z); }

  private down(e: PointerEvent) {
    this.el.setPointerCapture(e.pointerId); this.el.focus({ preventScroll: true }); const p = this.local(e); this.ptr.set(e.pointerId, { ...p, x0: p.x, y0: p.y, t0: performance.now() }); if (this.flight) this.grab(); this.vx = this.vy = 0; this.zGoal = null; this.interacting = true;
    if (this.ptr.size === 1) { this.moved = false; this.mode = e.button === 2 || e.ctrlKey ? 'tilt' : 'pan'; this.last = { ...p, t: performance.now() }; }
    else if (this.ptr.size === 2) { this.moved = true; this.mode = 'pair'; const [a, b] = [...this.ptr.values()]; const d = Math.hypot(a.x - b.x, a.y - b.y); this.pair = { d, d0: d, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, y0a: a.y, y0b: b.y }; }
  }
  private move(e: PointerEvent) {
    const q = this.ptr.get(e.pointerId), p = this.local(e); if (!q) { if (e.pointerType === 'mouse') this.onHover(p.x, p.y); return; }
    const px = q.x, py = q.y; q.x = p.x; q.y = p.y;
    if (this.ptr.size === 1) {
      if (!this.moved && Math.hypot(p.x - q.x0, p.y - q.y0) < (e.pointerType === 'mouse' ? 4 : 9)) return; if (!this.moved) { this.moved = true; this.grab(); this.last = { ...p, t: performance.now() }; return; }
      if (this.mode === 'tilt') { this.view.t = clamp(this.view.t + (py - p.y) * 0.006, 0, this.maxTilt()); this.version++; return; }
      this.panPx(px, py, p.x, p.y); const now = performance.now(), dt = Math.max(1, now - this.last.t) / 1000; const k = 1 - Math.exp(-dt / 0.045), s = 2 ** -this.view.z; this.vx += (((-(p.x - this.last.x) * s) / dt) - this.vx) * k; this.vy += (((p.y - this.last.y) * s) / dt - this.vy) * k; this.last = { ...p, t: now }; return;
    }
    const [a, b] = [...this.ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y), cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2;
    if (this.mode === 'pair') { const da = a.y - this.pair.y0a, db = b.y - this.pair.y0b; if (Math.abs(d - this.pair.d0) > 14) { this.mode = 'zoom'; this.grab(); } else if (Math.abs(da) > 9 && Math.abs(db) > 9 && da * db > 0) { this.mode = 'tilt'; this.grab(); } }
    if (this.mode === 'tilt') { this.view.t = clamp(this.view.t + (this.pair.y - cy) * 0.0062, 0, this.maxTilt()); this.version++; }
    else if (this.mode === 'zoom') { this.zoomAt(clamp(this.view.z + Math.log2(d / Math.max(20, this.pair.d)), Z_MIN, Z_MAX), cx, cy, this.pair.x, this.pair.y); }
    this.pair.d = d; this.pair.x = cx; this.pair.y = cy;
  }
  private up(e: PointerEvent, cancelled: boolean) {
    const q = this.ptr.get(e.pointerId); if (!q) return; this.ptr.delete(e.pointerId); const now = performance.now();
    if (this.ptr.size === 1) { const r = [...this.ptr.values()][0]; this.mode = 'pan'; this.last = { x: r.x, y: r.y, t: now }; this.vx = this.vy = 0; return; }
    if (this.ptr.size) return; this.interacting = false; this.lastInput = now; const was = this.mode; this.mode = 'none';
    if (!this.moved && !cancelled && now - q.t0 < 500) {
      const dbl = now - this.lastTap.t < 320 && Math.hypot(q.x - this.lastTap.x, q.y - this.lastTap.y) < 30; if (dbl) { this.zx = q.x; this.zy = q.y; this.zGoal = clamp(this.view.z + 1.4, Z_MIN, Z_MAX); this.lastTap.t = -1e9; this.grab(); return; }
      const hit = this.onTap(q.x, q.y, e.pointerType !== 'mouse'); this.lastTap = { x: q.x, y: q.y, t: hit ? -1e9 : now }; return;
    }
    if (was !== 'pan' || now - this.last.t > 70 || this.reduced()) this.vx = this.vy = 0;
  }
  /** Move so that the ground under (x0,y0) ends up under (x1,y1). */
  private panPx(x0: number, y0: number, x1: number, y1: number) { const a = this.ground(x0, y0), b = this.ground(x1, y1); if (a && b) { this.view.x += a.x - b.x; this.view.y += a.y - b.y; this.limit(); this.apply(); } }
  private zoomAt(z: number, x: number, y: number, x0 = x, y0 = y) { const a = this.ground(x0, y0); this.view.z = z; this.view.t = Math.min(this.view.t, this.maxTilt()); this.apply(); const b = this.ground(x, y); if (a && b) { this.view.x += a.x - b.x; this.view.y += a.y - b.y; } this.limit(); this.apply(); }
  private limit() { const v = this.view; v.x = clamp(v.x, WIN.x0 + 900, WIN.x1 - 900); v.y = clamp(v.y, WIN.y0 + 300, WIN.y1 - 500); }

  resize(w: number, h: number) { this.w = w; this.h = h; this.cam.aspect = w / h; this.apply(); }
  /** km per CSS pixel at the centre */
  get kmpp() { return 2 ** -this.view.z; }
  get flying() { return !!this.flight; }
  apply() {
    const v = this.view, H = this.h / 2 / TAN * this.kmpp, c = this.cam; c.position.set(0, -H * Math.sin(v.t), H * Math.cos(v.t)); c.up.set(0, 1, 0); c.lookAt(0, 0, 0); c.near = H * 0.05; c.far = H * 12; c.updateProjectionMatrix(); c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert();
    this.pvm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.m.set(this.pvm.elements); this.version++;
  }
  /** Ground point under a CSS pixel, or null above the horizon. */
  ground(px: number, py: number): { x: number; y: number } | null { this.nd.set((px / this.w) * 2 - 1, 1 - (py / this.h) * 2); this.ray.setFromCamera(this.nd, this.cam); const r = this.ray.ray; if (r.direction.z > -1e-4) return null; const k = -r.origin.z / r.direction.z; return { x: this.view.x + r.origin.x + r.direction.x * k, y: this.view.y + r.origin.y + r.direction.y * k }; }
  /** CSS pixel of a map point; out.s is the local scale in px per km. False when behind the camera. */
  project(x: number, y: number, h: number, out: { x: number; y: number; s: number }): boolean {
    const m = this.m, X = x - this.view.x, Y = y - this.view.y, w = m[3] * X + m[7] * Y + m[11] * h + m[15]; if (w <= 1e-6) return false;
    out.x = (((m[0] * X + m[4] * Y + m[8] * h + m[12]) / w) * 0.5 + 0.5) * this.w; out.y = (0.5 - ((m[1] * X + m[5] * Y + m[9] * h + m[13]) / w) * 0.5) * this.h; out.s = this.h / 2 / TAN / w; return true;
  }
  /** View that shows a box inside the free part of the screen. */
  fit(b: { x0: number; y0: number; x1: number; y1: number }, i: Insets, tilt: number, maxZ = 5.2): View {
    const W = Math.max(80, this.w - i.left - i.right), H = Math.max(80, this.h - i.top - i.bottom), bw = Math.max(b.x1 - b.x0, 0.5), bh = Math.max((b.y1 - b.y0) * Math.cos(tilt), 0.5); const z = clamp(Math.log2(Math.min(W / bw, H / bh)), Z_MIN, maxZ), k = 2 ** -z;
    return { x: (b.x0 + b.x1) / 2 - ((i.left - i.right) / 2) * k, y: (b.y0 + b.y1) / 2 + (((i.top - i.bottom) / 2) * k) / Math.cos(tilt), z, t: tilt };
  }
  flyTo(b: View, dur?: number) {
    this.vx = this.vy = 0; this.zGoal = null; b = { ...b, t: Math.min(b.t, this.maxTilt(b.z)) };
    if (this.reduced() || dur === 0) { Object.assign(this.view, b); this.flight = null; this.apply(); return; }
    const { path, len } = flightPath({ ...this.view }, b, Math.max(this.w, this.h)); this.flight = { a: { ...this.view }, b, t: 0, dur: dur ?? clamp(0.55 + len * 0.42, 0.7, 2.6), path };
  }
  jump(b: View) { Object.assign(this.view, b); this.flight = null; this.vx = this.vy = 0; this.zGoal = null; this.apply(); }
  /** Advance motion. Returns true while anything moves. */
  step(dt: number): boolean {
    const v = this.view; let busy = this.interacting;
    if (this.flight) { const f = this.flight; f.t = Math.min(1, f.t + dt / f.dur); const k = f.t * f.t * f.t * (f.t * (f.t * 6 - 15) + 10), p = f.path(k); v.x = p.x; v.y = p.y; v.z = p.z; v.t = f.a.t + (f.b.t - f.a.t) * k; if (f.t >= 1) { Object.assign(v, f.b); this.flight = null; } this.apply(); return true; }
    if (this.zGoal !== null) { const d = this.zGoal - v.z; if (Math.abs(d) < 0.002) this.zGoal = null; else { this.zoomAt(v.z + d * damp(11, dt), this.zx, this.zy); busy = true; } }
    if (this.keys.size) { const s = 420 * this.kmpp * dt, k = this.keys; if (k.has('ArrowLeft')) v.x -= s; if (k.has('ArrowRight')) v.x += s; if (k.has('ArrowUp')) v.y += s; if (k.has('ArrowDown')) v.y -= s; if (k.has('+') || k.has('=')) v.z = clamp(v.z + dt * 1.8, Z_MIN, Z_MAX); if (k.has('-') || k.has('_')) v.z = clamp(v.z - dt * 1.8, Z_MIN, Z_MAX); this.limit(); this.apply(); busy = true; }
    if (!this.interacting && Math.hypot(this.vx, this.vy) > 6 * this.kmpp) { v.x += this.vx * dt; v.y += this.vy * dt; const k = Math.exp(-dt * 3.6); this.vx *= k; this.vy *= k; this.limit(); this.apply(); busy = true; } else if (!this.interacting) this.vx = this.vy = 0;
    if (!this.interacting && v.t > this.maxTilt()) { v.t += (this.maxTilt() - v.t) * damp(8, dt); this.apply(); busy = true; }
    return busy;
  }
}
