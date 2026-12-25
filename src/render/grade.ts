import * as THREE from 'three';
import type { EnvState } from '../core/contracts'; import { clamp, lerp, smooth } from '../core/rng';

/** Film-style grade. Day is clean, golden hour warms the highlights over faintly violet shadows, night cools the shadows and leaves lamps warm. */
export interface Grade { white: THREE.Vector3; shadow: THREE.Vector3; high: THREE.Vector3; floor: THREE.Vector3; contrast: number; saturation: number; vignette: number; bloom: number; grain: number }
export const createGrade = (): Grade => ({ white: new THREE.Vector3(1, 1, 1), shadow: new THREE.Vector3(), high: new THREE.Vector3(), floor: new THREE.Vector3(), contrast: 1.2, saturation: 1.15, vignette: 0.3, bloom: 0.05, grain: 0.03 });
type Row = [white: number[], shadow: number[], high: number[], contrast: number, saturation: number, vignette: number, bloom: number, grain: number, floor: number[]];
const DAY: Row = [[1.012, 1, 0.985], [0.002, 0.002, 0.003], [0.006, 0.003, -0.004], 1.32, 1.24, 0.17, 0.035, 0.028, [0.010, 0.0095, 0.009]];
const GOLDEN: Row = [[1.035, 1, 0.955], [0.005, 0.001, 0.010], [0.014, 0.004, -0.014], 1.3, 1.22, 0.28, 0.06, 0.034, [0.013, 0.011, 0.012]];
const NIGHT: Row = [[1.0, 0.995, 1.02], [0.001, 0.003, 0.012], [0.008, 0.003, -0.006], 1.28, 1.08, 0.36, 0.12, 0.045, [0.010, 0.0125, 0.019]];
export function gradeFor(e: EnvState, g: Grade): Grade {
  const elev = (Math.asin(clamp(e.sunDir.y, -1, 1)) * 180) / Math.PI, tun = clamp(e.inTunnel, 0, 1), n = Math.max(clamp(e.night, 0, 1), tun), au = smooth(-7, -1, elev) * (1 - smooth(7, 20, elev)) * (1 - tun) * (1 - 0.6 * clamp(e.cloud, 0, 1));
  const mix = (i: number, k: number) => { const f = (r: Row) => (Array.isArray(r[i]) ? (r[i] as number[])[k] : (r[i] as number)); return lerp(lerp(f(DAY), f(NIGHT), n), f(GOLDEN), au * (1 - n * 0.5)); };
  g.white.set(mix(0, 0), mix(0, 1), mix(0, 2)); g.shadow.set(mix(1, 0), mix(1, 1), mix(1, 2)); g.high.set(mix(2, 0), mix(2, 1), mix(2, 2)); g.floor.set(mix(8, 0), mix(8, 1), mix(8, 2)); g.contrast = mix(3, 0); g.saturation = mix(4, 0) * (1 - 0.12 * clamp(e.rain, 0, 1)); g.vignette = mix(5, 0); g.bloom = mix(6, 0) * (1 + 0.5 * clamp(e.haze, 0, 1) + 0.5 * clamp(e.wet, 0, 1)); g.grain = mix(7, 0); return g;
}
