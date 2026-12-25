import type { BiomeId } from '../core/contracts';
export type Volume = 'master' | 'ambience' | 'effects';
/** All the sound engine needs to know about the world, measured afresh each tick. The engine itself never touches three.js. */
export interface Sense {
  speed: number; accel: number;
  /** chainage of the train's nose and of the listener, metres */ nose: number; ear: number;
  /** listener's distance from the train: across the track (with height), and along it when beyond either end */ side: number; beyond: number;
  inside: boolean; ac: boolean; /** 0 sealed, 1 open air */ window: number;
  /** distance to the loco and how fast it grows, m and m/s */ locoDist: number; locoRate: number; cab: boolean;
  /** axle distances behind the nose, ascending */ axles: ArrayLike<number>;
  tunnel: number; /** 0..1 on a bridge */ bridge: number; bridgeKind: 'steel' | 'stone'; curvature: number;
  passing: number; passingSpeed: number; /** metres to the nearest part of a train on the other line, Infinity when none is near; and whether it is still coming */ passGap?: number; coming?: boolean; /** sheet metal overhead: 1 in a plain coach, less under insulation */ roof?: number;
  night: number; hour: number; rain: number; wind: number; biome: BiomeId; /** 0..1 */ village: number; river: number; crowd: number;
  fan: boolean; /** nearest gated crossing: listener distance along the line, signed ahead +, or Infinity */ crossing: number;
}
/** frog: the gap in a turnout, which rings as well as knocks */
export interface Joint { s: number; g: number; frog?: boolean }
export type JointFinder = (a: number, b: number, out: Joint[]) => Joint[];
