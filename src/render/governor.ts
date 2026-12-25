import type { Bus, Tier } from '../core/contracts'; import { qualityFor } from '../core/quality';
/**
 * Keeps frame time steady. Step 1: internal resolution, in small steps (the canvas never changes size, so nothing flashes).
 * Down is quick (half a second when frames take twice as long as they should), up is slow and one small step at a time.
 * Step 2, only after sustained trouble at the lowest resolution: ask for a lower tier with bus 'quality' (the engine acts on it, one system a frame). At most 3 asks, and never upward past the starting tier.
 * Phones aim for a steady 45 (low tier 40): a held rate looks smoother than one that swings between 60 and 30, and keeps the phone cool.
 * URL: ?gov=0 off, ?gov=1 forced on (software renderers are off by default), ?fps=30 changes the target.
 */
export interface Perf { fps: number; ms: number; p95: number; gpuMs: number; cpuMs: number; scale: number; tier: Tier; width: number; height: number; hitches: number; steps: number; asks: number; bound: '' | 'gpu' | 'cpu'; calls: number; tris: number; passes: string[]; governor: boolean }
const DOWN: Record<Tier, Tier | null> = { ultra: 'high', high: 'medium', medium: 'low', low: null }, MIN: Record<Tier, number> = { ultra: 0.6, high: 0.62, medium: 0.65, low: 0.7 };
const STEP = 0.9, AIM: Record<Tier, number> = { ultra: 60, high: 60, medium: 45, low: 40 };

export class Governor {
  readonly perf: Perf; enabled: boolean; scale = 1;
  private buf = new Float32Array(90); private n = 0; private slow = 0; private last = 0; private win = 0; private winMs = 0; private bad = 0; private good = 0; private hold = 0; private probeWait = 8; private probing = 0; private lastAsk = -1e9; private budget: number;
  constructor(private bus: Bus, tier: Tier, software: boolean, private forcedTier: boolean) {
    const q = new URLSearchParams(location.search), g = q.get('gov'); this.enabled = g === '1' || (g !== '0' && !software); this.budget = 1000 / clampFps(Number(q.get('fps')) || AIM[tier]);
    this.perf = { fps: 0, ms: 0, p95: 0, gpuMs: 0, cpuMs: 0, scale: 1, tier, width: 0, height: 0, hitches: 0, steps: 0, asks: 0, bound: '', calls: 0, tris: 0, passes: [], governor: this.enabled }; this.hold = 4;
  }
  /** A new tier starts from full scale, minus what we already know about the device. */
  reset(tier: Tier) { this.perf.tier = tier; if (!new URLSearchParams(location.search).get('fps')) this.budget = 1000 / AIM[tier]; this.scale = 1; this.bad = this.good = 0; this.hold = 4; this.probing = 0; this.probeWait = 8; this.last = 0; }
  pause(sec = 2) { this.hold = Math.max(this.hold, sec); this.last = 0; }
  /** Call once a frame. Returns true when the internal scale changed. */
  frame(now: number): boolean {
    const p = this.perf; let ms = this.last ? now - this.last : 0; this.last = now; p.scale = this.scale; if (ms <= 0) return false; if (ms > 250) { p.hitches++; if (++this.slow < 3) return false; /* one long frame is a hiccup, three in a row are the truth */ ms = Math.min(ms, 500); } else this.slow = 0;
    this.buf[this.n++ % this.buf.length] = ms; this.win++; this.winMs += ms; if (this.winMs < 500) return false;
    const mean = this.winMs / this.win, sec = this.winMs / 1000; this.win = this.winMs = 0; p.ms = +mean.toFixed(2); p.fps = Math.round(1000 / mean); const s = Array.from(this.buf.subarray(0, Math.min(this.n, this.buf.length))).sort((a, b) => a - b); p.p95 = +s[Math.floor(s.length * 0.95)].toFixed(2);
    if (!this.enabled) return false; if (this.hold > 0) { this.hold -= sec; return false; }
    const over = mean > this.budget * 1.15, gpu = p.gpuMs, cpuBound = over && ((gpu > 0 && gpu < this.budget * 0.6) || p.cpuMs > this.budget); p.bound = over ? (cpuBound ? 'cpu' : 'gpu') : ''; const headroom = gpu > 0 ? gpu < this.budget * 0.72 : mean < this.budget * 1.06;
    if (over) { this.bad += sec; this.good = 0; } else if (headroom) { this.good += sec; this.bad = Math.max(0, this.bad - sec * 2); } else { this.bad = Math.max(0, this.bad - sec); this.good = 0; }
    // A step up that hurts is taken back at once, and the next try waits twice as long.
    if (this.probing > 0) { this.probing -= sec; if (over) { this.probing = 0; this.probeWait = Math.min(120, this.probeWait * 2); return this.to(this.scale * STEP, 2); } }
    const min = MIN[p.tier];
    const awful = mean > this.budget * 1.7; if (this.bad > (awful ? 0.45 : 1) && !cpuBound && this.scale > min + 0.01) { const jump = awful ? STEP ** 3 : STEP; return this.to(Math.max(min, this.scale * jump), awful ? 0.6 : 1); }
    if (this.good > this.probeWait && this.scale < 1) { this.probing = 4; return this.to(Math.min(1, this.scale / STEP), 0.5); }
    if (this.bad > (awful ? 2.5 : 6) && (cpuBound || this.scale <= min + 0.01)) this.ask(now);
    return false;
  }
  private to(v: number, hold: number) { this.scale = +v.toFixed(3); this.perf.scale = this.scale; this.perf.steps++; this.bad = this.good = 0; this.hold = hold; return true; }
  private ask(now: number) { const next = DOWN[this.perf.tier]; this.bad = 0; if (!next || this.forcedTier || this.perf.asks >= 3 || now - this.lastAsk < 12000) return; this.lastAsk = now; this.perf.asks++; this.hold = 5; this.bus.emit('quality', qualityFor(next)); }
}
const clampFps = (f: number) => Math.max(20, Math.min(120, f));

/** GPU time through EXT_disjoint_timer_query_webgl2 where the browser offers it. */
export class GpuTimer {
  private ext: { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number } | null; private pending: WebGLQuery[] = []; private free: WebGLQuery[] = []; private open = false; ms = 0;
  constructor(private gl: WebGL2RenderingContext) { this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); }
  begin() { if (!this.ext || this.pending.length > 3) return; const q = this.free.pop() ?? this.gl.createQuery(); if (!q) return; this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT, q); this.pending.push(q); this.open = true; }
  end() { if (!this.ext) return; const gl = this.gl; if (this.open) { gl.endQuery(this.ext.TIME_ELAPSED_EXT); this.open = false; } const q = this.pending[0]; if (!q || this.pending.length < 2 || !gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) return; this.pending.shift(); this.free.push(q); if (gl.getParameter(this.ext.GPU_DISJOINT_EXT)) return; const v = (gl.getQueryParameter(q, gl.QUERY_RESULT) as number) / 1e6; if (v > 0 && v < 500) this.ms = this.ms ? this.ms + (v - this.ms) * 0.1 : v; }
}
