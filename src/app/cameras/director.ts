import type { CameraMode, Ctx } from '../../core/contracts';
import { clamp, hash2, smooth } from '../../core/rng';
import { featureAt, nextFeature, stationAt, stationSpots, trainLength } from './railway';

export interface Scene { ctx: Ctx; seatSide: -1 | 1; sinceTouch: number; inside: boolean }
/** Edits the ride like a film: every 12 to 20 s it asks which view has the most to show right now. */
export class Director {
  private t = 0; private len = 15; private n = 0; private last: CameraMode[] = []; private passing = 0; private was = false; private paused = 0; private beat = 0;
  notePassing() { this.passing = 5; }
  /** The person chose a camera or is looking around: leave them alone for a while. */
  pause(sec: number) { this.paused = Math.max(this.paused, sec); }
  private score(m: CameraMode, { ctx, seatSide }: Scene): number {
    const e = ctx.env, s = ctx.visualS, v = ctx.speed, L = trainLength(ctx), halted = v < 1, night = e.night, low = night < 0.6 && e.sunDir.y < 0.22 && e.sunDir.y > -0.12 ? 1 : 0, tun = featureAt(ctx, 'tunnel', s + v * 5, 120), br = nextFeature(ctx, 'bridge', s, v * 14 + 60) ? 1 : 0;
    const water = ctx.route.features.find((f) => (f.type === 'lake' || f.type === 'river') && f.s1 > s && f.s0 < s + v * 10), st = stationAt(ctx, s).w; let to = Infinity; for (const q of stationSpots(ctx)) if (q.stop >= 0 && q.s > s - 40) { to = q.s - s; break; }
    const f = ctx.track.frameAt(s), l = night > 0.6 ? e.moonDir : e.sunDir, onRight = l.x * f.rx + l.z * f.rz, arriving = to < 1350 && to > 60 && v > 1 ? 1 : 0;
    switch (m) {
      case 'seat': return 1.15 + (low || night > 0.6 ? 0.9 * smooth(0, 0.6, onRight * seatSide) : 0) + (water && (water.side === 0 || water.side === seatSide) ? 0.8 : 0) + night * 0.35 + (this.passing > 0 && seatSide > 0 ? 1.6 : 0) + tun * 0.4;
      case 'door': return 0.55 + low * 0.45 + (water ? 0.5 : 0) + (br ? 0.5 : 0) - night * 0.5 - (halted ? 0.4 : 0) - tun * 0.3;
      case 'cab': return 0.5 + tun * 1.5 + clamp(Math.abs(f.curvature) * 500, 0, 0.6) + night * 0.3 + arriving * 0.3 - (halted ? 1 : 0);
      case 'chase': return 0.95 + low * 0.5 + br * 0.3 - tun * 1.2 - night * 0.35 - st * 0.4;
      case 'drone': return 0.75 + low * 0.7 + br * 0.9 + (water ? 0.6 : 0) - night * 0.8 - tun * 1.5 - st * 0.2;
      case 'trackside': return (v > 6 ? 1.0 : 0.2) + br * 0.9 + low * 0.4 + clamp((v - 15) / 15, 0, 0.5) - tun * 1.6 - night * 0.3 - st * 0.8;
      case 'platform': return arriving ? 3 : halted && st > 0.3 ? 1.5 : to > 1500 && s - L < 0 ? 0 : -2;
      default: return halted && st < 0.2 ? 0.4 : -1;
    }
  }
  /** Returns the next view, or null to stay. */
  update(dt: number, on: boolean, sc: Scene): CameraMode | null {
    this.passing = Math.max(0, this.passing - dt); this.paused = Math.max(0, this.paused - dt); if (!on) { this.was = false; return null; } if (!this.was) { this.was = true; this.t = this.len - 3; this.paused = 0; }
    if (this.paused > 0 || sc.sinceTouch < 8) { this.t = Math.min(this.t, this.len - 4); return null; } this.t += dt; this.beat += dt; if (this.beat < 0.25) return null; this.beat = 0; const cur = sc.ctx.cameraMode; const now = this.score(cur, sc);
    // A bridge, an arrival or a tunnel does not wait for the clock, but no shot is shorter than 6 s.
    const modes: CameraMode[] = ['seat', 'door', 'cab', 'chase', 'drone', 'trackside', 'platform', 'orbit']; let best = cur, bs = -9; for (let i = 0; i < modes.length; i++) { const m = modes[i]; if (m === cur) continue; const k = this.last.lastIndexOf(m), age = k < 0 ? 9 : this.last.length - k, v = this.score(m, sc) - (age < 4 ? 0.9 / age : 0) + hash2(this.n, i) * 0.45; if (v > bs) { bs = v; best = m; } }
    if (this.t < this.len && !(this.t > 6 && bs > now + 1.3)) return null; const arriving = cur === 'platform' && now > 2.5; if (arriving && this.t < 60) return null; // see the arrival through
    this.t = 0; this.n++; this.len = 12 + hash2(this.n, 77) * 8; this.last.push(best); if (this.last.length > 6) this.last.shift(); return best;
  }
}
