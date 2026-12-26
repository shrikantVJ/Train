import { describe, expect, it } from 'vitest'; import { factPlace, kmScale } from '../../src/ui/scale';
describe('published km against our line', () => {
  const stops = [{ km: 0 }, { km: 100 }, { km: 300 }], at = [500, 80500, 180500], k = kmScale(stops, at);
  it('agrees at every station and in between', () => { stops.forEach((s, i) => { expect(k.km(at[i])).toBeCloseTo(s.km); expect(k.s(s.km)).toBeCloseTo(at[i]); }); expect(k.km(130500)).toBeCloseTo(200); expect(k.s(50)).toBeCloseTo(40500); });
  it('stops at both ends', () => { expect(k.km(0)).toBe(0); expect(k.km(999999)).toBe(300); expect(k.s(-5)).toBe(500); });
  it('puts notes with published km by station and all others by share', () => { expect(factPlace('22102', k, 300, 181000)(100)).toBeCloseTo(80500); expect(factPlace('10103', k, 300, 181000)(150)).toBeCloseTo(90500); });
});
