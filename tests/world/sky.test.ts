import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { AZ, Atmosphere, EL, luma, meanSky, run } from '../../src/world/sky/atmosphere';
import { heavens } from '../../src/world/sky/astro';
import { ATMO, FOG_GLSL, installFog } from '../../src/world/sky/fog';
import { createGrade, gradeFor } from '../../src/render/grade';
import type { EnvState } from '../../src/core/contracts';

const sky = (alt: number, haze = 0.35) => { const a = new Atmosphere(), t = new Float32Array(AZ * EL * 4); run(a.setHaze(haze)); run(a.sky(Math.sin((alt * Math.PI) / 180), t)); return { a, t }; };
const at = (t: Float32Array, row: number, col: number) => { const k = (row * AZ + col) * 4; return [t[k], t[k + 1], t[k + 2]]; };

describe('sky', () => {
  it('is blue overhead and paler at the horizon by day', () => { const { t } = sky(35), z = at(t, 30, 16), h = at(t, 3, 22); expect(z[2] / z[0]).toBeGreaterThan(1.8); expect(h[2] / h[0]).toBeLessThan(z[2] / z[0]); expect(luma(h[0], h[1], h[2])).toBeGreaterThan(luma(z[0], z[1], z[2])); });
  it('is warm toward a low sun and cool away from it', () => { const { t } = sky(2), s = at(t, 4, 2), o = at(t, 12, 31); expect(s[0]).toBeGreaterThan(s[2]); expect(o[2]).toBeGreaterThan(o[0]); });
  it('reddens the sun as it sinks and never yields a bad number', () => { const { a, t } = sky(5), lo: [number, number, number] = [0, 0, 0], hi: [number, number, number] = [0, 0, 0]; a.trans(80, 0.05, lo); a.trans(80, 0.9, hi); expect(lo[2] / lo[0]).toBeLessThan(hi[2] / hi[0]); expect(meanSky(t).every((v) => Number.isFinite(v) && v > 0)).toBe(true); });
  it('puts the 26 December 2026 sun and moon where they belong over the Deccan', () => { const d = heavens(Date.parse('2026-12-26T12:20:00+05:30'), 17.3, 76.8), n = heavens(Date.parse('2026-12-26T23:00:00+05:30'), 17.3, 76.8); expect(d.sunAlt).toBeGreaterThan(47); expect(d.sunAlt).toBeLessThan(51); expect(n.sunAlt).toBeLessThan(-40); expect(n.moonFraction).toBeGreaterThan(0.85); expect(n.moonAlt).toBeGreaterThan(20); });
});
describe('haze', () => {
  it('declares as many vectors as the shared table holds and reaches every lit material', () => { installFog(); expect(FOG_GLSL).toContain(`uAtmo[${ATMO.length / 4}]`); expect(THREE.ShaderChunk.lights_fragment_begin).toContain('kCloudShade'); expect(THREE.ShaderChunk.opaque_fragment).toContain('kApplyFog'); });
});
describe('grade', () => {
  it('moves smoothly from day to night', () => { let last = -1; for (let e = 20; e >= -14; e -= 0.5) { const g = gradeFor({ sunDir: new THREE.Vector3(0, Math.sin((e * Math.PI) / 180), 0), night: THREE.MathUtils.smoothstep(-e, -1.5, 9), inTunnel: 0, cloud: 0.3, haze: 0.4, wet: 0, rain: 0 } as EnvState, createGrade()); if (last > 0) expect(Math.abs(g.contrast - last)).toBeLessThan(0.03); last = g.contrast; expect(g.white.x).toBeGreaterThan(0.9); } });
});
