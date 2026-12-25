import './style.css';
import type { Bus, CameraMode, Ctx, DataStore, Tier } from '../core/contracts';
import type { Sim } from '../sim';
import { el } from './dom';
import { createHome } from './home';
import { createRide } from './ride';

/** Everything the interface may read or ask for. The UI never touches three.js. */
export interface UIDeps {
  root: HTMLElement; bus: Bus; store: DataStore; now(): number; /** null on the map screen */ ride(): { ctx: Ctx; sim: Sim } | null;
  setTime(ms: number | null): void; setRate(x: number): void; setCamera(m: CameraMode): void; setTier(t: Tier): void;
  openRide(no: string): Promise<void>; closeRide(): void; interact(id: string, value?: number | string | boolean): void; photo(): Promise<Blob | null>;
}
export function createUI(deps: UIDeps): { update(): void; rideReady(): void } {
  let screen = '', toast: HTMLElement | null = null;
  const go = (s: 'map' | 'ride') => { if (s === screen) return; screen = s; if (s === 'ride') { home.hide(); ride.show(); } else { ride.hide(); void home.show(); } };
  // A ride that fails before its engine exists never reports 'map', so the way back is handled here.
  const d: UIDeps = { ...deps, openRide: (no) => deps.openRide(no).catch((e) => { deps.closeRide(); go('map'); throw e; }) };
  const home = createHome(d), ride = createRide(d);
  d.bus.on('view', (e) => go(e.screen));
  d.bus.on('toast', ({ text }) => { toast?.remove(); const t = (toast = el('div.k-toast', { role: 'status' }, text)); d.root.append(t); setTimeout(() => t.remove(), 2600 + text.length * 45); });
  if (!new URLSearchParams(location.search).has('train')) go('map');
  return { update() { home.update(); ride.update(); }, rideReady: () => ride.ready() };
}
