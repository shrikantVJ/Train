/** Film cut: a blink of black over the canvas and under the interface. DOM, so it costs no render pass and never lands in photos. */
export class Fade {
  private el: HTMLDivElement; private t = 0; private phase: 'off' | 'out' | 'hold' | 'in' = 'off'; private act: (() => void) | null = null; private a = 0.12; private b = 0.28; private hold = 0; level = 0;
  constructor(canvas: HTMLElement) { const d = (this.el = document.createElement('div')); d.setAttribute('aria-hidden', 'true'); d.style.cssText = 'position:fixed;inset:0;background:#04060a;opacity:0;pointer-events:none;visibility:hidden'; canvas.insertAdjacentElement('afterend', d); }
  get busy() { return this.phase === 'out' || this.phase === 'hold'; }
  run(act: () => void, out = 0.12, back = 0.3) { this.act = act; this.a = out; this.b = back; if (this.phase !== 'out') this.t = this.level * out; this.phase = 'out'; }
  update(dt: number) {
    if (this.phase === 'off') return; this.t += dt;
    if (this.phase === 'out') { this.level = Math.min(1, this.t / this.a); if (this.level >= 1) { this.act?.(); this.act = null; this.phase = 'hold'; this.hold = 0; this.t = 0; } }
    // Two frames of black let the interior, LODs and shadows catch up with the new place.
    else if (this.phase === 'hold') { if (++this.hold >= 3) { this.phase = 'in'; this.t = 0; } }
    else { const k = Math.min(1, this.t / this.b); this.level = 1 - k * k * (3 - 2 * k); if (k >= 1) { this.phase = 'off'; this.level = 0; } }
    this.el.style.visibility = this.phase === 'off' ? 'hidden' : 'visible'; this.el.style.opacity = this.level.toFixed(3);
  }
  dispose() { this.el.remove(); }
}
