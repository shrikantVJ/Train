import { expect, test } from 'vitest';
import type { TrackFrame } from '../../src/core/contracts';
import { LAMP_VECS, LAMPS, writeLamps } from '../../src/world/sky/lampLight';
import { AC3, CHAIR, EMU, seatFromBerth } from '../../src/world/interior/layout';
import { buildTrim, ring, type TrimLists } from '../../src/world/interior/trim';

const straight = (s: number, o: TrackFrame) => Object.assign(o, { s, x: s, y: 10, z: 0, tx: 1, tz: 0, rx: 0, rz: 1, grade: 0, curvature: 0, heading: 0 });
test('lamp rows keep their place in the world while the camera moves', () => {
  Object.assign(LAMPS, { on: 1, s0: 1000, s1: 1600, rows: [{ d: -5, h: 6.8, pitch: 24, s0: 1009, from: 1200, to: 1400, outside: true, r: 3, g: 2, b: 1 }] }); const at = (s: number) => { const A = new Float32Array(LAMP_VECS * 4); writeLamps(A, straight, s, { x: 0, y: 0, z: 0 }, { tail: 900, head: 1500, r: 0, g: 0, b: 0 }, 1, 4); return A; };
  for (const s of [1010, 1023.5, 1300, 1599]) { const A = at(s), lamp = A[47] + s, k = (lamp - 1009) / 24; expect(Math.abs(k - Math.round(k))).toBeLessThan(1e-3); expect(A[51]).toBe(((Math.round(k) % 251) + 251) % 251); expect(A[47]).toBeGreaterThanOrEqual(-1e-3); expect(A[47]).toBeLessThan(24.001); expect(A[76]).toBeGreaterThan(A[77]); expect(A[39] - A[38]).toBeCloseTo(600); }
  expect(at(5000)[43]).toBe(0); LAMPS.on = 0; expect(at(1300)[43]).toBe(0);
});
test('a window frame stands proud of the wall and faces the room', () => { const g = ring(1, 0.6, 0.05, [[0, -0.05], [0, 0.01], [0.03, 0.01]], 4), p = g.attributes.position, n = g.attributes.normal; let top = -9, low = 9; for (let i = 0; i < p.count; i++) { top = Math.max(top, p.getZ(i)); low = Math.min(low, p.getZ(i)); if (n.getZ(i) !== 0 && Math.abs(n.getZ(i)) > 0.9) expect(n.getZ(i)).toBeGreaterThan(0); } expect(top).toBeCloseTo(0.01); expect(low).toBeCloseTo(-0.05); });
test('joinery stays inside the coach and light enough for a phone', () => {
  for (const [l, n] of [[CHAIR, 20], [EMU, 40], [AC3, 39]] as const) for (const low of [true, false]) { const T: TrimLists = { steel: [], ivory: [], wall: [], dark: [], cloth: [], sheet: [] }; buildTrim(l, seatFromBerth(l, 'C1', n), low, T); let tris = 0; for (const g of Object.values(T).flat()) { const p = g.attributes.position; tris += (g.index?.count ?? p.count) / 3; for (let i = 0; i < p.count; i++) { expect(Number.isFinite(p.getX(i) + p.getY(i) + p.getZ(i))).toBe(true); expect(Math.abs(p.getZ(i))).toBeLessThan(l.wallZ + 0.07); } } expect(tris).toBeGreaterThan(100); expect(tris).toBeLessThan(low ? 5200 : 9000); }
});
