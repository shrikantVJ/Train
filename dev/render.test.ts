/** Governor behaviour on simulated devices: npx vitest run dev/render.test.ts */
import { beforeEach, expect, it } from 'vitest'; import { createBus } from '../src/core/bus'; import type { Quality, Tier } from '../src/core/contracts'; import { Governor } from '../src/render/governor';
beforeEach(() => { (globalThis as Record<string, unknown>).location = { search: '' }; });
/** cost(scale, tier) = GPU ms, cpu = CPU ms. The display shows a frame at the next 16.7 ms refresh. */
function run(sec: number, tier: Tier, cost: (s: number, t: Tier) => number, cpu = 4, query = false) {
  const bus = createBus(), g = new Governor(bus, tier, false, false), asks: Tier[] = []; bus.on('quality', (q: Quality) => { asks.push(q.tier); g.reset(q.tier); }); let t = 1000, changes = 0; const end = t + sec * 1000;
  while (t < end) { const gpu = cost(g.scale, g.perf.tier), ms = Math.ceil(Math.max(gpu, cpu) / 16.67 - 0.02) * 16.67; if (query) g.perf.gpuMs = gpu; g.perf.cpuMs = cpu; t += ms; if (g.frame(t)) changes++; } return { g, asks, changes };
}
it('leaves a fast device alone', () => { const { g, asks, changes } = run(60, 'high', (s) => 9 * s * s); expect(g.scale).toBe(1); expect(changes).toBe(0); expect(asks).toEqual([]); });
it('lowers resolution first when the GPU is a little slow', () => { const { g, asks } = run(60, 'high', (s) => 20 * s * s, 4, true); expect(g.scale).toBeLessThan(0.93); expect(g.scale).toBeGreaterThan(0.7); expect(asks).toEqual([]); expect(g.perf.fps).toBeGreaterThan(57); });
it('settles instead of hunting without timer queries', () => { const { g, changes, asks } = run(300, 'high', (s) => 20 * s * s); expect(asks).toEqual([]); expect(changes).toBeLessThan(20); expect(g.perf.fps).toBeGreaterThan(55); });
it('asks for a lower tier only after sustained trouble', () => { const { asks, g } = run(90, 'ultra', (s, t) => ({ ultra: 80, high: 60, medium: 12, low: 6 })[t] * s * s); expect(asks).toEqual(['high', 'medium']); expect(g.perf.tier).toBe('medium'); });
it('skips resolution steps when the CPU is the limit', () => { const { asks, changes } = run(30, 'high', () => 6, 24, true); expect(asks[0]).toBe('medium'); expect(changes).toBe(0); });
it('never asks more than three times', () => { const { asks } = run(400, 'ultra', () => 90); expect(asks.length).toBe(3); });
