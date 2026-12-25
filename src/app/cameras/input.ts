import { clamp } from '../../core/rng';

/** Pointer, touch, wheel and keyboard gathered into per-frame deltas. Rigs read it, nobody else touches DOM events. */
export class Input {
  /** One-finger or mouse drag this frame, CSS px. */ dx = 0; dy = 0;
  /** Two-finger pan this frame, CSS px. */ panX = 0; panY = 0;
  /** Zoom ratio this frame: over 1 means closer. */ zoom = 1;
  dragging = false; doubleTap = false;
  /** Seconds since the person last touched the view. */ idle = 1e3;
  /** Held keys as axes, -1..1. */ keyX = 0; keyY = 0; walk = 0; strafe = 0; lift = 0;
  height = 1;
  private pts = new Map<number, { x: number; y: number }>(); private keys = new Set<string>(); private acc = { dx: 0, dy: 0, px: 0, py: 0, z: 1, dbl: false };
  private down = { t: 0, x: 0, y: 0, moved: false, n: 0 }; private lastTap = { t: 0, x: 0, y: 0 }; private off: (() => void)[] = [];

  constructor(private el: HTMLElement) {
    el.style.touchAction = 'none'; const on = (t: EventTarget, k: string, f: (e: never) => void, o?: AddEventListenerOptions) => { t.addEventListener(k, f as EventListener, o); this.off.push(() => t.removeEventListener(k, f as EventListener, o)); };
    on(el, 'pointerdown', (e: PointerEvent) => { if (this.pts.size >= 2) return; this.pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); try { el.setPointerCapture(e.pointerId); } catch { /* synthetic pointers cannot be captured */ } if (this.pts.size === 1) this.down = { t: e.timeStamp, x: e.clientX, y: e.clientY, moved: false, n: 1 }; else this.down.n = 2; this.idle = 0; });
    on(el, 'pointermove', (e: PointerEvent) => this.move(e)); on(el, 'pointerup', (e: PointerEvent) => this.up(e)); on(el, 'pointercancel', (e: PointerEvent) => { this.pts.delete(e.pointerId); this.down.moved = true; });
    on(el, 'wheel', (e: WheelEvent) => { e.preventDefault(); const u = e.deltaMode === 1 ? 24 : 1; this.idle = 0; this.acc.z *= Math.exp(-clamp(e.deltaY * u, -240, 240) * (e.ctrlKey ? 0.008 : 0.0012)); }, { passive: false });
    on(el, 'contextmenu', (e: Event) => e.preventDefault());
    const typing = (e: KeyboardEvent) => e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test((e.target as HTMLElement | null)?.tagName ?? '');
    on(window, 'keydown', (e: KeyboardEvent) => { if (!typing(e)) this.keys.add(e.code); }); on(window, 'keyup', (e: KeyboardEvent) => this.keys.delete(e.code)); on(window, 'blur', () => { this.keys.clear(); this.pts.clear(); });
  }
  private move(e: PointerEvent) {
    const p = this.pts.get(e.pointerId); if (!p) return; const mx = e.clientX - p.x, my = e.clientY - p.y; this.idle = 0;
    if (this.pts.size === 1) {
      if (!this.down.moved && Math.hypot(e.clientX - this.down.x, e.clientY - this.down.y) < 6) return; // a tap belongs to whatever was tapped, not to the camera
      if (!this.down.moved) { this.down.moved = true; p.x = e.clientX; p.y = e.clientY; return; } this.acc.dx += mx; this.acc.dy += my;
    } else {
      let o = p; this.pts.forEach((q) => { if (q !== p) o = q; }); const a = Math.hypot(p.x - o.x, p.y - o.y), b = Math.hypot(e.clientX - o.x, e.clientY - o.y);
      if (a > 12 && b > 12) this.acc.z *= b / a; this.acc.px += mx / 2; this.acc.py += my / 2; if (Math.hypot(e.clientX - this.down.x, e.clientY - this.down.y) > 260 || Math.abs(b - a) > 3) this.down.moved = true;
    }
    p.x = e.clientX; p.y = e.clientY;
  }
  private up(e: PointerEvent) {
    if (!this.pts.delete(e.pointerId)) return; const quick = e.timeStamp - this.down.t < 320 && !this.down.moved; if (this.pts.size) { this.down.moved = this.down.moved || !quick; return; }
    if (!quick) return; if (this.down.n === 2) { this.acc.dbl = true; return; }
    if (e.timeStamp - this.lastTap.t < 320 && Math.hypot(e.clientX - this.lastTap.x, e.clientY - this.lastTap.y) < 36) { this.acc.dbl = true; this.lastTap.t = 0; } else this.lastTap = { t: e.timeStamp, x: e.clientX, y: e.clientY };
  }
  /** Call once at the start of a frame. */
  begin(dt: number) {
    const a = this.acc, k = (c: string) => (this.keys.has(c) ? 1 : 0); this.height = this.el.clientHeight || innerHeight; this.idle += dt;
    this.dx = a.dx; this.dy = a.dy; this.panX = a.px; this.panY = a.py; this.zoom = a.z; this.doubleTap = a.dbl; a.dx = a.dy = a.px = a.py = 0; a.z = 1; a.dbl = false; this.dragging = this.pts.size === 1 && this.down.moved;
    this.keyX = k('ArrowRight') - k('ArrowLeft'); this.keyY = k('ArrowUp') - k('ArrowDown'); this.walk = k('KeyW') - k('KeyS'); this.strafe = k('KeyD') - k('KeyA'); this.lift = k('KeyE') - k('KeyQ');
    const z = k('Equal') + k('NumpadAdd') - k('Minus') - k('NumpadSubtract'); if (z) this.zoom *= Math.exp(z * 1.1 * dt); if (z || this.keyX || this.keyY || this.walk || this.strafe || this.lift) this.idle = 0;
    if (this.keys.has('Space')) { this.doubleTap = true; this.keys.delete('Space'); }
  }
  dispose() { this.off.forEach((f) => f()); }
}
