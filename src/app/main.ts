import * as THREE from 'three';
import type { CameraMode, Tier } from '../core/contracts'; import { createBus } from '../core/bus'; import { detectTier } from '../core/quality'; import { createDataStore } from '../data'; import { createRouteTrack, createSim } from '../sim'; import { createUI } from '../ui'; import { memory } from '../ui/dom'; import { tr } from '../ui/i18n'; import { giveIntent } from '../ui/intent'; import { saver, startWorker } from '../ui/offline'; import { momentText, readMoment } from '../ui/share'; import { Engine } from './engine'; import { createSystems } from './systems';

/** Deep link: ?train=22102&cam=seat&t=2026-12-25T19:05&s=187000&q=high&rate=1 (for testing). A shared link has at=<metres along the route> and side=L|R as well; see src/ui/share.ts. */
const query = new URLSearchParams(location.search), bus = createBus(), store = createDataStore();
/** The address describes one moment, so it counts for the first ride only. */ let first = true;
let offset = 0, rate = 1, anchorReal = Date.now(), anchorSim = Date.now(), engine: Engine | null = null, renderer: THREE.WebGLRenderer | null = null; const ready = () => { (window as never as Record<string, unknown>).__ready = true; };
const clock = { now: () => anchorSim + (Date.now() - anchorReal) * rate + offset };
const setTime = (ms: number | null) => { anchorReal = Date.now(); anchorSim = ms ?? Date.now(); if (ms === null) rate = 1; bus.emit('time', { ms: clock.now(), live: ms === null }); };
if (query.has('t')) setTime(Date.parse(query.get('t')! + '+05:30')); 
/** What the person picked, else light when the phone's data saver is on, else a guess from the graphics chip. */
let chosen = memory.get<Tier | null>('tier', null), guess: Tier | null = null;
function tier(): Tier {
  if (query.has('q') || !chosen) { if (saver() && !query.has('q')) return 'low'; if (!guess) { const gl = (renderer?.getContext() ?? document.createElement('canvas').getContext('webgl2')) as WebGL2RenderingContext | null; guess = gl ? detectTier(gl) : 'low'; if (!renderer) gl?.getExtension('WEBGL_lose_context')?.loseContext(); } return guess; } return chosen;
}
async function openRide(no: string) {
  if (!renderer && !document.createElement('canvas').getContext('webgl2')) { bus.emit('toast', { text: tr('This browser has no 3D graphics. Open Khidki in Chrome on your phone to ride.') }); bus.emit('view', { screen: 'map' }); return; }
  drop(); riding = true; const canvas = document.getElementById('stage') as HTMLCanvasElement; canvas.hidden = false; bus.emit('view', { screen: 'ride' }); bus.emit('loading', { done: 0, total: 1, label: 'route' });
  renderer ??= new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); const route = await store.route(no), track = createRouteTrack(route), link = first ? query : null, seen = link && readMoment(link), sim = createSim(route, track, undefined, seen ? { nowMs: seen.ms, persist: false } : {}); first = false;
  // A shared moment is a place as well as a time: the sender's train may have been late, or its fix may have moved it.
  if (seen) { const s = Math.min(track.length, seen.s); if (Math.abs(sim.sample(seen.ms).s - s) > 300) { sim.applyFix({ source: 'user', asOfMs: seen.ms, s }, seen.ms); const off = bus.on('time', (e) => { if (e.live) { off(); sim.clearFix(); } }); } giveIntent({ train: no, say: `${tr('Shared with you.')} ${momentText(route, s, track.length, seen.ms)[1]}. ${tr('Estimated.')}` }); } if (link?.has('s')) setTime(sim.timeAt(Number(link.get('s'))));
  engine = new Engine(renderer, bus, route, track, sim, clock, createSystems(), tier()); const cam = link?.get('cam') as CameraMode | null | undefined; engine.setCamera(cam ?? 'seat'); (window as never as Record<string, unknown>).__khidki = { engine, bus, sim, route, track, setTime }; await engine.start(() => { ui.rideReady(); if (seen?.side) bus.emit('interact', { id: 'seat', value: `side:${seen.side}` }); ready(); });
}
/** All a ride has put on the graphics chip. three.js asks every shape, material and picture it sends there to say when it goes, so those requests are the list. A ride's parts let go of their own things, but not of the models and pictures they shared; without this every boarding left about 100 pictures and 300 shapes behind. Shared things are simply sent again on the next ride. */
type Goes = { dispose?(): void }; const sent: WeakRef<Goes>[] = []; let riding = false;
{ const P = THREE.EventDispatcher.prototype as unknown as { addEventListener(type: string, f: unknown): void }, add = P.addEventListener; P.addEventListener = function (this: Goes, type: string, f: unknown) { if (riding && type === 'dispose') sent.push(new WeakRef(this)); add.call(this, type, f); }; }
function drop() { if (!engine) return; engine.dispose(); riding = false; for (const w of sent) w.deref()?.dispose?.(); sent.length = 0; engine = null; (document.getElementById('stage') as HTMLCanvasElement).hidden = true; bus.emit('view', { screen: 'map' }); }
/** The map always shows the present, whatever moment the ride was looking at. */
function closeRide() { const was = engine; drop(); if (was) setTime(null); }
const ui = createUI({ root: document.getElementById('ui')!, bus, store, now: clock.now, ride: () => (engine ? { ctx: engine.ctx, sim: engine.sim as never } : null), setTime, setRate: (x) => { anchorSim = clock.now(); anchorReal = Date.now(); rate = x; }, setCamera: (m) => engine?.setCamera(m), tier, setTier: (t) => { chosen = t; memory.set('tier', t); engine?.setTier(t); }, openRide, closeRide, interact: (id, value) => bus.emit('interact', { id, value }), photo: () => engine?.photo() ?? Promise.resolve(null), pause: (v) => { if (engine) engine['paused'] = v; } });
bus.on('select:train', ({ no }) => void openRide(no)); const loop = () => { requestAnimationFrame(loop); ui.update(); }; loop();
if (query.has('train')) void openRide(query.get('train')!).catch((e) => { console.error(e); bus.emit('toast', { text: tr('This train could not be loaded. Check your connection and try again.') }); closeRide(); bus.emit('view', { screen: 'map' }); }); else ready();
startWorker();
