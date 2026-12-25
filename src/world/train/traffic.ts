import type { Consist, Ctx } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { createTraffic } from '../../sim/traffic';
import { simulatedConsist } from './consist';

/** A train on the opposite line. s is the chainage of its nose; it runs toward lower chainage. Always simulated, never shown as real. */
export interface Opposing { id: number; type: string; s: number; speed: number; accel: number; /** ready-made coach list, else one is made from the type */ consist?: Consist }
export interface TrafficSource { near(ctx: Ctx, range: number): Opposing[] }

/**
 * The simulation's shared stream of opposing trains, so sound and picture agree. Half of its passenger trains are shown as goods trains
 * of the same length (27 open wagons), because goods trains are what one meets most on this line.
 */
export function simTraffic(ctx: Ctx): TrafficSource {
  /* on a suburban line the ordinary trains we meet are locals too */ const city = ctx.route.consist.coaches[0]?.asset === 'emu_motor';
  const t = createTraffic(ctx.route, ctx.track), out: Opposing[] = [], made = new Map<number, Consist>();
  return { near(c, range) { const list = t.near(c.env.timeMs, c.visualS, range); out.length = 0; for (const q of list) { let k = made.get(q.id); if (!k) { k = q.kind === 'passenger' && city ? simulatedConsist('suburban', 0) : q.kind === 'passenger' && hash2(q.id, 31) < 0.5 ? simulatedConsist('freight', 0) : { coaches: q.livery === 'icf_blue' ? q.coaches.map((x) => (x.asset === 'lhb_general' ? { ...x, asset: 'icf_general' } : x)) : q.coaches, livery: q.livery, source: 'simulated', approx: true, vmaxKmh: 110 }; if (made.size > 40) made.clear(); made.set(q.id, k); } out.push({ id: q.id, type: q.kind, s: q.s, speed: q.speed, accel: 0, consist: k }); } return out; } };
}

/** Deterministic timetable of made-up opposing trains: the same evening always meets the same trains. */
export function createFallbackTraffic(length: number, headwayMin = 13): TrafficSource {
  const types = ['superfast', 'freight', 'express', 'superfast', 'freight', 'rajdhani', 'passenger', 'express', 'freight', 'duronto', 'superfast', 'garibrath'], out: Opposing[] = [], H = headwayMin * 60000;
  const spec = (k: number) => { const type = types[Math.floor(hash2(k, 5) * types.length)], v = type === 'freight' ? 14 + 5 * hash2(k, 8) : type === 'passenger' ? 17 + 4 * hash2(k, 8) : 24 + 8 * hash2(k, 8); return { type, v, t0: k * H + hash2(k, 3) * H * 0.7 }; };
  return { near(ctx, range) { out.length = 0; const now = ctx.env.timeMs, s = ctx.visualS, back = (length / 13) * 1000; for (let k = Math.floor((now - back) / H) - 1; k * H < now; k++) { const q = spec(k); if (q.t0 > now) continue; const p = length + 700 - (q.v * (now - q.t0)) / 1000; if (p > s - range - 700 && p < s + range) out.push({ id: k, type: q.type, s: p, speed: q.v, accel: 0 }); } return out; } };
}
