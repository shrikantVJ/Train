import * as THREE from 'three';
import type { CameraMode } from '../core/contracts'; import { createBus } from '../core/bus'; import { detectTier } from '../core/quality'; import { createDataStore } from '../data'; import { createRouteTrack, createSim } from '../sim'; import { createUI } from '../ui'; import { Engine } from './engine'; import { createSystems } from './systems';

/** Deep link: ?train=22102&cam=seat&t=2026-12-25T19:05&s=187000&q=high&rate=1 (t and s are for testing and sharing). */
const query = new URLSearchParams(location.search), bus = createBus(), store = createDataStore();
let offset = 0, rate = 1, anchorReal = Date.now(), anchorSim = Date.now(), engine: Engine | null = null, renderer: THREE.WebGLRenderer | null = null; const ready = () => { (window as never as Record<string, unknown>).__ready = true; };
const clock = { now: () => anchorSim + (Date.now() - anchorReal) * rate + offset };
const setTime = (ms: number | null) => { anchorReal = Date.now(); anchorSim = ms ?? Date.now(); if (ms === null) rate = 1; bus.emit('time', { ms: clock.now(), live: ms === null }); };
if (query.has('t')) setTime(Date.parse(query.get('t')! + '+05:30')); 
async function openRide(no: string) {
  if (!renderer && !document.createElement('canvas').getContext('webgl2')) { bus.emit('toast', { text: 'This browser has no 3D graphics. Open Khidki in Chrome on your phone to ride.' }); bus.emit('view', { screen: 'map' }); return; }
  closeRide(); const canvas = document.getElementById('stage') as HTMLCanvasElement; canvas.hidden = false; bus.emit('view', { screen: 'ride' }); bus.emit('loading', { done: 0, total: 1, label: 'route' });
  renderer ??= new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); const route = await store.route(no), track = createRouteTrack(route), sim = createSim(route, track); if (query.has('s')) setTime(sim.timeAt(Number(query.get('s'))));
  engine = new Engine(renderer, bus, route, track, sim, clock, createSystems(), detectTier(renderer.getContext() as WebGL2RenderingContext)); const cam = query.get('cam') as CameraMode | null; engine.setCamera(cam ?? 'seat'); (window as never as Record<string, unknown>).__khidki = { engine, bus, sim, route, track, setTime }; await engine.start(() => { ui.rideReady(); ready(); });
}
function closeRide() { if (!engine) return; engine.dispose(); engine = null; (document.getElementById('stage') as HTMLCanvasElement).hidden = true; bus.emit('view', { screen: 'map' }); }
const ui = createUI({ root: document.getElementById('ui')!, bus, store, now: clock.now, ride: () => (engine ? { ctx: engine.ctx, sim: engine.sim as never } : null), setTime, setRate: (x) => { anchorSim = clock.now(); anchorReal = Date.now(); rate = x; }, setCamera: (m) => engine?.setCamera(m), setTier: (t) => engine?.setTier(t), openRide, closeRide, interact: (id, value) => bus.emit('interact', { id, value }), photo: () => engine?.photo() ?? Promise.resolve(null) });
bus.on('select:train', ({ no }) => void openRide(no)); const loop = () => { requestAnimationFrame(loop); ui.update(); }; loop();
if (query.has('train')) void openRide(query.get('train')!).catch((e) => { console.error(e); bus.emit('toast', { text: 'This train could not be loaded.' }); closeRide(); bus.emit('view', { screen: 'map' }); }); else ready();
