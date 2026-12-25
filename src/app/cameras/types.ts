import type * as THREE from 'three';
import type { CameraMode, Ctx } from '../../core/contracts';
import type { Input } from './input';
import type { CameraOptions } from './options';

/** One camera result. `pos` is in WORLD metres (doubles, not scene space) so nothing jumps when the floating origin moves. */
export interface Pose {
  pos: THREE.Vector3; quat: THREE.Quaternion; fov: number; near: number; far: number;
  /** World-space direction (metres) in which this view is best left or entered: out of the window, up and away... Shapes the blend arc. */
  exit: THREE.Vector3;
}
export interface RigFrame { ctx: Ctx; dt: number; input: Input; opt: CameraOptions; /** portrait amount 0 (wide) .. 1 (phone upright) */ tall: number }
export interface Rig {
  readonly mode: CameraMode;
  /** Inside a vehicle: the interior is drawn and near plane is short. */
  readonly inside: boolean;
  /** Fixed to the ground: always reached with a cut, never a blend. */
  readonly fixed: boolean;
  /** Called when the view becomes active. `from` is the pose we come from, null on a cold start. */
  enter(f: RigFrame, from: Pose | null): void;
  update(f: RigFrame, out: Pose): void;
  /** Position jumped (scrub, new station): drop all smoothing. */
  snap?(): void;
  /** Rig asks the director for a film cut before its next framing. The switch is made in `cut()` while the screen is black. */
  wantsCut?(): boolean; cut?(f: RigFrame): void;
  /** Consist index of the vehicle this rig is in or looks at. */
  vehicle?(ctx: Ctx): number;
}
