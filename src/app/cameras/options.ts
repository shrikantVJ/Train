import type { Bus } from '../../core/contracts';

/** Switches the interface can flip with bus 'interact' {id, value}. See README at the top of index.ts for the ids. */
export interface CameraOptions { director: boolean; gyro: boolean; reducedMotion: boolean }
export const cameraOptions: CameraOptions = { director: false, gyro: false, reducedMotion: false };

const media = typeof matchMedia === 'function' ? matchMedia('(prefers-reduced-motion: reduce)') : null;
const truthy = (v: unknown, now: boolean) => (v === undefined ? !now : v === true || v === 1 || v === 'on' || v === 'true');

/** Phone attitude as extra yaw and pitch, relative to how it was held when switched on. */
export class Gyro {
  yaw = 0; pitch = 0; private refYaw: number | null = null; private refPitch = 0; private tYaw = 0; private tPitch = 0; private on = false;
  async enable(): Promise<boolean> {
    const D = (globalThis as { DeviceOrientationEvent?: { requestPermission?: () => Promise<string> } }).DeviceOrientationEvent; if (!D) return false;
    if (D.requestPermission) try { if ((await D.requestPermission()) !== 'granted') return false; } catch { return false; }
    if (!this.on) { this.on = true; this.refYaw = null; addEventListener('deviceorientation', this.read); } return true;
  }
  disable() { this.on = false; removeEventListener('deviceorientation', this.read); this.tYaw = this.tPitch = 0; }
  recentre() { this.refYaw = null; }
  private read = (e: DeviceOrientationEvent) => {
    if (e.alpha === null || e.beta === null || e.gamma === null) return; const R = Math.PI / 180, a = e.alpha * R, b = e.beta * R, g = e.gamma * R;
    // Direction out of the BACK of the phone (device -Z) in the earth frame (x east, y north, z up), from the W3C Z-X'-Y'' angles.
    const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cg = Math.cos(g), sg = Math.sin(g);
    const x = -(ca * sg + sa * sb * cg), y = -(sa * sg - ca * sb * cg), z = -cb * cg; if (Math.hypot(x, y) < 0.12) return; // pointing straight up or down: heading undefined
    const yaw = Math.atan2(x, y), pitch = Math.asin(Math.max(-1, Math.min(1, z)));
    if (this.refYaw === null) { this.refYaw = yaw; this.refPitch = pitch; this.tYaw = this.tPitch = 0; return; }
    let d = yaw - this.refYaw - this.tYaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.tYaw += d; this.tPitch = pitch - this.refPitch;
  };
  update(dt: number) { const k = 1 - Math.exp(-14 * dt); this.yaw += (this.tYaw - this.yaw) * k; this.pitch += (this.tPitch - this.pitch) * k; }
}

/** Wires options to the bus; returns an unsubscribe. */
export function bindOptions(bus: Bus, gyro: Gyro): () => void {
  let forced: boolean | null = null; const motion = () => { cameraOptions.reducedMotion = forced ?? media?.matches ?? false; }; motion(); media?.addEventListener?.('change', motion);
  const off = bus.on('interact', ({ id, value }) => {
    if (id === 'auto-director' || id === 'director') cameraOptions.director = truthy(value, cameraOptions.director);
    else if (id === 'reduced-motion') { forced = truthy(value, cameraOptions.reducedMotion); motion(); }
    else if (id === 'gyro' || id === 'gyroscope') {
      const want = truthy(value, cameraOptions.gyro); if (!want) { cameraOptions.gyro = false; gyro.disable(); return; }
      void gyro.enable().then((ok) => { cameraOptions.gyro = ok; if (!ok) bus.emit('toast', { text: 'This device did not share its motion sensor.' }); });
    }
  });
  return () => { off(); media?.removeEventListener?.('change', motion); gyro.disable(); };
}
