import type { Quality, Tier } from '../core/contracts';
/**
 * One triangle budget for the whole picture. After every frame the engine tells it how much was drawn; while that is above the tier's
 * limit it shortens the distances at which models drop detail, and it gives them back slowly once there is room.
 * Far things go first: the outer distance shrinks in proportion, the inner one (what sits near the rider) by a softer curve.
 */
export const LIMIT: Record<Tier, { tris: number; calls: number }> = { low: { tris: 250_000, calls: 220 }, medium: { tris: 600_000, calls: 300 }, high: { tris: 1_400_000, calls: 600 }, ultra: { tris: 3_200_000, calls: 1200 } };
/** Current scale, for systems whose distances are constants of their own (see systems.ts). */
export const detail = { value: 1 };
const FLOOR = 0.25, GOAL = 0.88;

export class DetailBudget {
  /** 1 = full detail distances, down to FLOOR */ scale = 1; private wait = 0; private calm = 0; /** share of the limit we allow ourselves: a phone that misses frames gets less than the tier's full budget */ private share = 1;
  constructor(private base: Quality) { detail.value = 1; }
  reset(q: Quality) { this.base = q; this.scale = detail.value = this.share = 1; this.wait = 0.4; this.calm = 0; }
  /** tris and calls of the last frame; dt in seconds; strained: frames are late although the picture is already at its smallest, or the processor is the limit. Returns true when the scale moved. */
  frame(tris: number, calls: number, dt: number, strained = false): boolean {
    this.share = strained ? Math.max(0.5, this.share - dt * 0.12) : Math.min(1, this.share + dt * 0.01);
    const l = LIMIT[this.base.tier], t = tris / l.tris / this.share, c = calls / l.calls, load = Math.max(t, c), low = t > 0.96 ? FLOOR : 0.6; // shorter distances save few draw calls, so for calls alone we stop early
    this.wait -= dt; if (this.wait > 0) return false;
    // Systems need a moment to act on a new distance, so look again after a short rest instead of overshooting.
    if (load > 0.96 && this.scale > low) { this.calm = 0; this.wait = load > 1.15 ? 0.15 : 0.35; this.scale = Math.max(low, this.scale * Math.max(0.72, GOAL / load)); return true; }
    if (load < 0.85 && this.scale < 1) { this.calm += dt; if (this.calm > 1.5) { this.scale = Math.min(1, this.scale * (1 + 0.03 * Math.min(1, 0.15 + (0.85 - load) * 6))); this.wait = 0.25; return true; } } else this.calm = Math.max(0, this.calm - dt);
    return false;
  }
  /** Writes the shortened distances into the quality record every system reads. */
  apply(q: Quality) { const b = this.base, s = this.scale; detail.value = s; q.lod0Range = b.lod0Range * s ** 0.6; q.lod1Range = b.lod1Range * s; q.maxTris = b.maxTris * (0.35 + 0.65 * s); }
}
