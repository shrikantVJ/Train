import * as THREE from 'three';
import type { Bus, CameraMode, Ctx, Quality, RouteData, RouteTrack, System, Tier, Uniforms } from '../core/contracts';
import { damp } from '../core/rng'; import { qualityFor } from '../core/quality'; import { createLibrary } from '../assets/library'; import { createRenderPipeline, type RenderPipeline } from '../render';
import type { Sim } from '../sim'; import { bridgesOf, tunnelsOf } from '../world/track/layout';
import type { Library } from '../assets/library'; import { dropStacks } from '../assets/pictures'; import { newTurns, openTurns } from '../assets/turn'; import { losses, noteLoss, sharpness } from '../core/quality'; import { DetailBudget } from './budget'; import { Warmup } from './warm'; import { lostCard } from './lost';

export interface Clock { now(): number }
/** Owns one ride: context, system order, floating origin and the frame loop. Systems never call each other, they read ctx. */
export class Engine {
  readonly ctx: Ctx; private pipeline!: RenderPipeline; private ready: System[] = []; private raf = 0; private last = 0; private paused = false; private gap = 0; private budget: DetailBudget; private warm: Warmup; private changing: System[] = []; private off: (() => void)[] = []; private frames = 0;
  constructor(readonly renderer: THREE.WebGLRenderer, readonly bus: Bus, route: RouteData, track: RouteTrack, readonly sim: Sim, readonly clock: Clock, private systems: System[], tier: Tier) {
    const uniforms: Uniforms = { uTime: { value: 0 }, uWind: { value: new THREE.Vector2(1, 0.3) }, uNight: { value: 0 }, uLamp: { value: 0 }, uSkyTint: { value: new THREE.Color(1, 1, 1) }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uWet: { value: 0 } };
    const quality = qualityFor(tier), train = sim.state(clock.now()), f = track.frameAt(train.s); const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.05, 30000);
    const c: Partial<Ctx> = { renderer, scene: new THREE.Scene(), camera, origin: { x: f.x, y: f.y, z: f.z }, quality, uniforms, bus, route, track, train, visualS: train.s, speed: train.speed, cameraMode: 'chase', cameraInside: false, dt: 0, time: 0 };
    c.env = { timeMs: clock.now(), lat: 0, lon: 0, hourLocal: 12, sunDir: new THREE.Vector3(0.4, 0.8, 0.4).normalize(), sunColor: new THREE.Color(1, 0.95, 0.86), sunIntensity: 5, moonDir: new THREE.Vector3(0, -1, 0), moonIntensity: 0, moonPhase: 0, night: 0, lamps: 0, zenith: new THREE.Color('#4a7fc4'), horizon: new THREE.Color('#cfdbe6'), ambient: new THREE.Color(1, 1, 1), fogColor: new THREE.Color('#cfdbe6'), fogDensity: 0.00012, exposure: 0.6, cloud: 0.3, haze: 0.4, rain: 0, wet: 0, wind: new THREE.Vector2(3, 1), envMap: null, inTunnel: 0 };
    c.assets = createLibrary(renderer, uniforms, () => c.quality!, (done, total, label) => bus.emit('loading', { done, total, label }), (id) => this.notYet(id)); c.terrain = { heightAt: (x, z, h) => track.frameAt(track.nearest(x, z, h).s).y - 1.2 }; c.pose = { coachCount: 0, getCoachFrame: (_i, m) => m.identity() };
    if (renderer.debug) renderer.debug.checkShaderErrors = import.meta.env.DEV; /* asking for the log makes the page wait for the chip */
    this.ctx = c as Ctx; this.budget = new DetailBudget(structuredClone(quality)); this.warm = new Warmup(renderer, camera, this.ctx.scene); this.warm.lean = tier === 'low' || tier === 'medium';
    // The governor asks for a lower tier through the bus; without someone acting on it a slow phone would stay slow.
    this.off.push(bus.on('quality', (q) => { if (q.tier !== this.ctx.quality.tier) this.setTier(q.tier); }));
  }
  /** Fill ctx from the clock once so systems can initialise at the right place and time. */
  private tick(dt: number) {
    const c = this.ctx, now = this.clock.now(), t = this.sim.state(now); c.train = t; c.dt = dt; c.time += dt; c.uniforms.uTime.value = c.time;
    // Visual position runs on speed and eases to the simulated one, so a delay correction glides instead of jumping. Large gaps (scrubbing) cut.
    this.gap = t.s - (c.visualS + c.speed * dt); if (Math.abs(this.gap) > 600 || dt === 0) c.visualS = t.s; else c.visualS += c.speed * dt + this.gap * damp(0.8, dt); c.speed += (t.speed - c.speed) * (dt === 0 ? 1 : damp(2.5, dt));
    const f = c.track.frameAt(c.visualS); if (Math.hypot(f.x - c.origin.x, f.z - c.origin.z) > 1500) this.rebase(f.x, f.y, f.z);
    const ll = c.track.latLonAt(c.visualS); c.env.timeMs = now; c.env.lat = ll.lat; c.env.lon = ll.lon; c.env.hourLocal = ((now / 3600000 + 5.5) % 24 + 24) % 24;
  }
  private rebase(x: number, y: number, z: number) { const c = this.ctx, dx = c.origin.x - x, dy = c.origin.y - y, dz = c.origin.z - z; c.origin.x = x; c.origin.y = y; c.origin.z = z; c.camera.position.add(new THREE.Vector3(dx, dy, dz)); this.place(); }
  /** Children with userData.world are positioned from doubles relative to the floating origin. */
  private place() { const o = this.ctx.origin; for (const g of this.ctx.scene.children) { const w = g.userData.world as { x: number; y: number; z: number } | undefined; if (w) g.position.set(w.x - o.x, w.y - o.y, w.z - o.z); } }
  async start(onFirst?: () => void) {
    this.tick(0); this.pipeline = createRenderPipeline(this.ctx); this.resize(); addEventListener('resize', this.resized); this.renderer.domElement.addEventListener('webglcontextlost', this.onLost);
    // The coach and the line under it first, so there is something to look at; stations, towns and plants arrive while frames already run.
    const first = new Set(['sky', 'terrain', 'track', 'train', 'interior', 'camera', 'cameras', ...(this.ctx.cameraMode === 'platform' ? ['station'] : [])]), robot = navigator.webdriver /* automated screenshots want the whole world in the first frame */, late = robot ? [] : this.systems.filter((s) => !first.has(s.name));
    openTurns(); let coach: Promise<unknown> | null = null; const pair = (n: string) => n === 'train' || n === 'interior'; /* these two only share downloads, so they load side by side */ for (const s of this.systems) if (robot || first.has(s.name)) { await within(pair(s.name) ? (coach ??= Promise.all(this.systems.filter((x) => pair(x.name)).map((x) => this.bring(x)))) : this.bring(s), robot ? 120000 : 45000); if (this.gone) return; }
    // Everything else starts behind the card too, but is not allowed to hold it for long: what is not here by then joins the ride later, a little at a time.
    const rest = Promise.all(late.map((s) => this.bring(s))) /* in order: the towns are planned before anything is planted */; if (late.length) await within(rest, Engine.patience); if (this.gone) return;
    // One round of updates fills the scene, then shaders and pictures are made ready behind the loading card, so the first seconds run smoothly.
    this.move(0); this.lamps(); await this.warm.all(robot ? 20000 : 6000); for (let i = 0; i < (robot ? 1 : 4); i++) { if (this.gone) return; this.frame(0); await new Promise((r) => setTimeout(r, 0)); } if (this.gone) return; onFirst?.(); this.last = performance.now(); this.raf = requestAnimationFrame(this.loop); await rest;
  }
  /** How long the card waits for what is not the coach itself, ms. */ static patience = 6000;
  private gone = false; private waits: { spans: { s0: number; s1: number }[]; go: () => void }[] = [];
  /** Tunnel and bridge kits (2 MB) are fetched when one is within a few minutes' ride; simple shapes stand in until then. */
  private notYet(id: string): Promise<void> | null { const r = this.ctx?.route; if (!r || navigator.webdriver) return null; const spans = id === 'lm_tunnels' ? tunnelsOf(r) : id === 'lm_bridges' ? bridgesOf(r) : null; if (!spans) return null; return new Promise((go) => { this.waits.push({ spans, go }); this.fetchNear(); }); }
  private fetchNear() { const s = this.ctx.visualS; this.waits = this.waits.filter((w) => { if (!w.spans.some((q) => q.s0 < s + 9000 && q.s1 > s - 3000)) return true; w.go(); return false; }); }
  /** Start one system and slot it into its fixed place in the update order. */
  private async bring(s: System) { try { await s.init(this.ctx); if (this.gone) { s.dispose?.(); return; } this.ready.push(s); this.ready.sort((a, b) => this.systems.indexOf(a) - this.systems.indexOf(b)); } catch (e) { console.error(`[${s.name}] init`, e); } }
  private move(dt: number) { this.tick(dt); this.place(); for (const s of this.ready) try { s.update(this.ctx); } catch (e) { this.fail(s, e); } this.place(); }
  private frame(dt: number) {
    if (this.changing.length) { const s = this.changing.shift()!; try { s.setQuality?.(this.ctx); } catch (e) { this.fail(s, e); } } // a new tier reaches one system a frame
    this.move(dt); this.lamps(); if (this.frames++ > 2) this.warm.step(navigator.webdriver ? Math.max(3, dt * 120) : 4); this.shade(); this.pipeline.render(this.ctx); const i = this.renderer.info.render, g = this.pipeline.governor.perf; if (this.budget.frame(i.triangles, i.calls, dt, g.bound === 'cpu' || (g.bound === 'gpu' && g.scale < 0.75))) this.budget.apply(this.ctx.quality); if (this.frames % 10 === 0) { (this.ctx.assets as Library).tend(); if (this.waits.length) this.fetchNear(); } if (this.frames % 601 === 600) dropStacks(this.renderer, this.ctx.scene);
  }
  private key: THREE.DirectionalLight | undefined; private spare = new THREE.PointLight('#ffffff', 0, 1, 2);
  /** Every material's shader is built for a fixed number of lights; one lamp more and all of them are built again, a stall of a second. So a dark stand-in holds the place
   *  of the platform lamp until the station brings it. The low tier has no lamp: it would cost every pixel of the picture. */
  private lamps() { const c = this.ctx, low = c.quality.tier === 'low'; let n = 0; for (const o of c.scene.children) if ((o as THREE.PointLight).isPointLight && o !== this.spare) { o.visible = !low && n === 0; n++; } if (!this.spare.parent) { this.spare.name = 'spare-lamp'; c.scene.add(this.spare); } this.spare.visible = !low && n === 0; }
  /** Phones: at a standstill shadows are redrawn every third frame, and moon shadows, which nobody can make out, are faded away and not drawn at all. Shaders stay the same either way. */
  private shade() {
    const c = this.ctx, m = this.renderer.shadowMap; if (!c.quality.shadows || c.quality.shadowCascades !== 1) { m.autoUpdate = true; return; } if (!this.key?.parent) this.key = c.scene.getObjectByName('key-light') as THREE.DirectionalLight | undefined; if (!this.key) return;
    const k = 1 - Math.min(1, Math.max(0, (c.env.night - 0.8) / 0.15)); this.key.shadow.intensity = k; m.autoUpdate = this.frames < 4 || (k > 0 && (Math.abs(c.speed) > 0.3 || this.frames < 60)); if (!m.autoUpdate && k > 0 && this.frames % 3 === 0) m.needsUpdate = true;
  }
  private fails = new Map<System, number>();
  private fail(s: System, e: unknown) { const n = (this.fails.get(s) ?? 0) + 1; this.fails.set(s, n); if (n <= 2) console.error(`[${s.name}] update`, e); if (n > 20) this.ready = this.ready.filter((x) => x !== s); }
  private loop = (t: number) => { this.raf = requestAnimationFrame(this.loop); if (this.paused || document.hidden) { this.last = t; return; } const dt = Math.min(0.1, Math.max(0.001, (t - this.last) / 1000)); this.last = t; this.frame(dt); newTurns(8); const i = this.renderer.info; (window as never as Record<string, unknown>).__stats = { ms: +(dt * 1000).toFixed(1), calls: i.render.calls, tris: i.render.triangles, geo: i.memory.geometries, tex: i.memory.textures, s: Math.round(this.ctx.visualS), tier: this.ctx.quality.tier, detail: +this.budget.scale.toFixed(2), warming: this.warm.waiting }; };
  private later = 0;
  /** The address bar sliding away fires this many times; new picture buffers are made once it has settled. */
  private resized = () => { clearTimeout(this.later); this.later = setTimeout(this.resize, 140) as unknown as number; };
  private resize = () => { const w = innerWidth, h = innerHeight; this.renderer.setPixelRatio(sharpness(this.ctx.quality, w, h, devicePixelRatio)); this.ctx.camera.aspect = w / h; this.ctx.camera.updateProjectionMatrix(); this.pipeline?.resize(w, h); };
  setTier(t: Tier) { if (t === this.ctx.quality.tier) return; this.ctx.quality = qualityFor(t) as Quality; this.warm.lean = t === 'low' || t === 'medium'; this.budget.reset(structuredClone(this.ctx.quality)); this.resize(); this.pipeline.setQuality(this.ctx); this.changing = this.ready.filter((s) => s.setQuality); this.bus.emit('quality', this.ctx.quality); }
  /** The phone took the graphics chip away (memory, or another app). Pictures are no longer held on this side, so the ride starts afresh at the same place, one tier lower. */
  private onLost = (e: Event) => { e.preventDefault(); if (this.gone) return; this.paused = true; noteLoss(); lostCard(this.ctx.route.trainNo, this.ctx.cameraMode, this.clock.now(), losses(), this.renderer.domElement); };
  setCamera(m: CameraMode) { this.ctx.cameraMode = m; this.bus.emit('camera', { mode: m }); }
  /** Render now and read the canvas, for photo mode. */
  photo(): Promise<Blob | null> { this.frame(0.0001); return new Promise((r) => this.renderer.domElement.toBlob(r, 'image/jpeg', 0.93)); }
  dispose() { this.gone = true; openTurns(); cancelAnimationFrame(this.raf); removeEventListener('resize', this.resized); clearTimeout(this.later); this.renderer.domElement.removeEventListener('webglcontextlost', this.onLost); this.off.forEach((f) => f()); this.renderer.shadowMap.autoUpdate = true; this.ready.forEach((s) => s.dispose?.()); this.pipeline?.dispose(); freePictures(this.ctx.scene); this.ctx.scene.clear(); }
}
/** Wait for something, but not for ever. */
const within = (p: Promise<unknown>, ms: number) => new Promise<void>((go) => { const t = setTimeout(go, ms), end = () => { clearTimeout(t); go(); }; p.then(end, end); });
/** The next ride brings its own pictures; these go back at once instead of when the browser gets round to it. */
function freePictures(scene: THREE.Object3D) { const done = new Set<unknown>(); scene.traverse((o) => { const l = (o as THREE.Mesh).material; for (const m of Array.isArray(l) ? l : l ? [l] : []) if (!done.has(m)) { done.add(m); for (const v of Object.values(m)) if ((v as THREE.Texture | null)?.isTexture && !done.has(v)) { done.add(v); (v as THREE.Texture).dispose(); } } }); }
