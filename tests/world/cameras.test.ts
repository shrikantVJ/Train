import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import type { CameraMode } from '../../src/core/contracts'; import { builtAt } from '../../src/world/settlement/occupied'; import { stationSpans } from '../../src/world/track/layout'; import { photoSpot, planStation } from '../../src/world/station/plan'; import { stubPage, veil, world, type World } from './cameraHarness';
// The real camera system on the real land and town plan: it must never be inside a hill or a house, lose the train behind either, or leave the screen dark.
let w: World, ghat: World; beforeAll(async () => { const dom = stubPage(); w = await world('22102', dom); ghat = await world('12779', dom); }, 60000); afterAll(() => vi.unstubAllGlobals());
function ride(q: World, m: CameraMode, s0: number, sec = 24) {
  q.mode('seat'); q.go(s0, 20); q.step(0.03); q.mode(m); const o = { dark: 0, house: 0, under: 0, hidden: 0, n: 0 };
  for (let i = 0; i < sec * 30; i++) { q.step(1 / 30); if (i < 20) continue; const c = q.cam(), g = q.ground(c.x, c.z), v = q.ctx.visualS; o.n++; if (veil.level > 0.5) o.dark++; if (q.r.features.some((f) => f.type === 'tunnel' && f.s0 < v + 60 && f.s1 > v - 560)) continue; const b = builtAt(c.x, c.z, 0.3); if (b && c.y < g + b) o.house++; if (c.y < g + 0.2) o.under++;
    const seen = [10, 60, 110, 180, 260].some((back) => { const p = q.ctx.track.at(v - back, 0, 2.5, { x: 0, y: 0, z: 0 }); for (let k = 0.1; k < 0.95; k += 0.1) { const x = c.x + (p.x - c.x) * k, z = c.z + (p.z - c.z) * k, y = c.y + (p.y - c.y) * k; if (y < q.ground(x, z) + builtAt(x, z, 0)) return false; } return true; }); if (!seen) o.hidden++; }
  return { dark: o.dark / o.n, house: o.house / o.n, under: o.under / o.n, hidden: o.hidden / o.n };
}
describe('outside cameras', () => {
  it.each([['chase', 1257000], ['chase', 1548000], ['chase', 1500000], ['drone', 905000], ['drone', 1257000], ['drone', 1650000], ['trackside', 166000], ['orbit', 1257000]] as const)('%s at %i m on 22102 keeps the train in sight', (m, s) => { const r = ride(w, m, s); expect(r.dark).toBeLessThan(0.08); expect(r.house).toBeLessThan(0.02); expect(r.under).toBeLessThan(0.02); expect(r.hidden).toBeLessThan(0.03); }, 30000);
  it.each([['drone', 58000], ['drone', 85000], ['drone', 1405000], ['chase', 66000], ['chase', 58000]] as const)('%s at %i m in the ghats of 12779 is not behind a hill', (m, s) => { const r = ride(ghat, m, s); expect(r.dark).toBeLessThan(0.1); expect(r.under).toBeLessThan(0.03); expect(r.hidden).toBeLessThan(0.05); }, 30000);
  it('does not restart its cut for ever when frames are slow', () => { w.mode('seat'); w.go(1548000, 22); w.step(0.1); w.mode('chase'); let dark = 0; for (let i = 0; i < 60; i++) { w.ctx.visualS += 28; w.step(0.1); if (veil.level > 0.5) dark++; } expect(dark).toBeLessThan(12); });
});
describe('platform view', () => {
  it('stands on our own platform, clear of stairs, looking back along it', () => { for (const q of stationSpans(w.r).filter((x) => x.stop > 0)) { const p = planStation(q), s = photoSpot(p); expect(s.s, q.code).toBeGreaterThan(p.s0 + 30); expect(s.s, q.code).toBeLessThan(p.s1 - 10); expect(p.fobs.some((f) => s.s > f - 24 && s.s < f + 6), q.code).toBe(false); }
    const q = stationSpans(w.r).find((x) => x.code === 'SUR')!; w.mode('seat'); w.go(q.s - 700, 15); w.step(0.1); w.mode('platform'); for (let i = 0; i < 60; i++) w.step(1 / 30); const c = w.cam(), n = w.ctx.track.nearest(c.x, c.z, q.s, 700), d = w.ctx.camera.getWorldDirection(w.ctx.camera.position.clone()), f = w.ctx.track.frameAt(n.s); expect(Math.abs(n.d)).toBeGreaterThan(4.5); expect(d.x * f.tx + d.z * f.tz).toBeLessThan(-0.9); });
});
