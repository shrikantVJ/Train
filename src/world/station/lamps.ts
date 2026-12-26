import type { Ctx } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { LAMPS, type LampRow } from '../sky/lampLight';
import type { Station } from './build';
import { PLAT_H } from './plan';

/** Tubes under the roofs, twelve to a bay, taken together as one bright spot every six metres; posts in the open every 24 m. Colours follow the fittings of each roof. */
const TUBE = { heritage: [1.12, 0.78, 0.44], shelters: [0.94, 0.96, 0.98], peb: [0.93, 0.97, 1.02], terminal: [0.93, 0.97, 1.02] };
/**
 * Tell the sky which rows of lamps stand at the station nearest the camera. Two rows belong to our own platform (under its roof, and the posts beyond the roof), two to the
 * platform across the line. Heights are above the rail.
 */
export function sayLamps(ctx: Ctx, near: Station | null, camS: number): void {
  if (!near) { LAMPS.on = 0; LAMPS.rows.length = 0; return; } const p = near.plan, our = near.ourFace; LAMPS.on = 1; LAMPS.s0 = p.s0; LAMPS.s1 = p.s1; void ctx;
  const roof = p.roofs.length ? p.roofs.reduce((a, b) => (Math.abs((a.a + a.b) / 2 - camS) < Math.abs((b.a + b.b) / 2 - camS) ? a : b)) : null, seed = Math.round(p.s) ^ (near.span.code.charCodeAt(0) * 7919), warm = roof?.kind === 'heritage' || hash2(seed, 3) < 0.35, post = warm ? [1.15, 0.72, 0.34] : [0.98, 0.96, 0.9];
  const across = p.platforms.filter((q) => q !== our).sort((a, b) => Math.min(Math.abs(a.dMin), Math.abs(a.dMax)) - Math.min(Math.abs(b.dMin), Math.abs(b.dMax)))[0], out: LampRow[] = [];
  for (const q of [our, across]) { if (!q) continue; const right = Math.abs(q.dMin) < Math.abs(q.dMax), e = right ? q.dMin : q.dMax, sg = right ? 1 : -1, w = q.width / 10; if (roof) { const c = TUBE[roof.kind]; out.push({ d: e + sg * (roof.kind === 'shelters' ? 3.4 : 2.6) * w, h: PLAT_H + (roof.kind === 'shelters' ? 3.6 : roof.kind === 'heritage' ? 3.5 : 4.5), pitch: 6, s0: roof.a + 3, from: roof.a, to: roof.b, r: c[0] * 7.5, g: c[1] * 7.5, b: c[2] * 7.5 }); }
    out.push({ d: q.island ? (q.dMin + q.dMax) / 2 : e + sg * q.width * 0.72, h: PLAT_H + 6.05, pitch: 24, s0: q.s0 + 9, from: roof ? roof.a - 5 : p.s1 + 1e4, to: roof ? roof.b + 5 : p.s1 + 1e4 + 1, outside: true, r: post[0] * 30, g: post[1] * 30, b: post[2] * 30 }); }
  LAMPS.rows = out;
}
