import * as THREE from 'three';
import type { Bus, CameraMode, Ctx, Quality, RouteData, RouteTrack, System, Tier, Uniforms } from '../core/contracts';
import { damp } from '../core/rng'; import { qualityFor } from '../core/quality'; import { createLibrary } from '../assets/library'; import { createRenderPipeline, type RenderPipeline } from '../render';
import type { Sim } from '../sim';

export interface Clock { now(): number }
/** Owns one ride: context, system order, floating origin and the frame loop. Systems never call each other, they read ctx. */
export class Engine {
  readonly ctx: Ctx; private pipeline!: RenderPipeline; private ready: System[] = []; private raf = 0; private last = 0; private paused = false; private gap = 0;
  constructor(readonly renderer: THREE.WebGLRenderer, readonly bus: Bus, route: RouteData, track: RouteTrack, readonly sim: Sim, readonly clock: Clock, private systems: System[], tier: Tier) {
    const uniforms: Uniforms = { uTime: { value: 0 }, uWind: { value: new THREE.Vector2(1, 0.3) }, uNight: { value: 0 }, uLamp: { value: 0 }, uSkyTint: { value: new THREE.Color(1, 1, 1) }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uWet: { value: 0 } };
    const quality = qualityFor(tier), train = sim.state(clock.now()), f = track.frameAt(train.s); const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.05, 30000);
    const c: Partial<Ctx> = { renderer, scene: new THREE.Scene(), camera, origin: { x: f.x, y: f.y, z: f.z }, quality, uniforms, bus, route, track, train, visualS: train.s, speed: train.speed, cameraMode: 'chase', cameraInside: false, dt: 0, time: 0 };
    c.env = { timeMs: clock.now(), lat: 0, lon: 0, hourLocal: 12, sunDir: new THREE.Vector3(0.4, 0.8, 0.4).normalize(), sunColor: new THREE.Color(1, 0.95, 0.86), sunIntensity: 5, moonDir: new THREE.Vector3(0, -1, 0), moonIntensity: 0, moonPhase: 0, night: 0, lamps: 0, zenith: new THREE.Color('#4a7fc4'), horizon: new THREE.Color('#cfdbe6'), ambient: new THREE.Color(1, 1, 1), fogColor: new THREE.Color('#cfdbe6'), fogDensity: 0.00012, exposure: 0.6, cloud: 0.3, haze: 0.4, rain: 0, wet: 0, wind: new THREE.Vector2(3, 1), envMap: null, inTunnel: 0 };
    c.assets = createLibrary(renderer, uniforms, () => c.quality!, (done, total, label) => bus.emit('loading', { done, total, label })); c.terrain = { heightAt: (x, z, h) => track.frameAt(track.nearest(x, z, h).s).y - 1.2 }; c.pose = { coachCount: 0, getCoachFrame: (_i, m) => m.identity() };
    this.ctx = c as Ctx;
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
    this.tick(0); this.pipeline = createRenderPipeline(this.ctx); this.resize(); addEventListener('resize', this.resize);
    // The coach and the line under it first, so there is something to look at; stations, towns and plants arrive while frames already run.
    const first = new Set(['sky', 'terrain', 'track', 'train', 'interior', 'camera', 'cameras', ...(this.ctx.cameraMode === 'platform' ? ['station'] : [])]), robot = navigator.webdriver /* automated screenshots want the whole world in the first frame */, late = robot ? [] : this.systems.filter((s) => !first.has(s.name));
    for (const s of this.systems) if (robot || first.has(s.name)) await this.bring(s); if (this.gone) return; this.frame(0); onFirst?.(); this.last = performance.now(); this.raf = requestAnimationFrame(this.loop);
    for (const s of late) { await new Promise((r) => setTimeout(r, 0)); if (this.gone) return; await this.bring(s); }
  }
  private gone = false;
  /** Start one system and slot it into its fixed place in the update order. */
  private async bring(s: System) { try { await s.init(this.ctx); if (this.gone) { s.dispose?.(); return; } this.ready.push(s); this.ready.sort((a, b) => this.systems.indexOf(a) - this.systems.indexOf(b)); } catch (e) { console.error(`[${s.name}] init`, e); } }
  private frame(dt: number) { this.tick(dt); this.place(); for (const s of this.ready) try { s.update(this.ctx); } catch (e) { this.fail(s, e); } this.place(); this.pipeline.render(this.ctx); }
  private fails = new Map<System, number>();
  private fail(s: System, e: unknown) { const n = (this.fails.get(s) ?? 0) + 1; this.fails.set(s, n); if (n <= 2) console.error(`[${s.name}] update`, e); if (n > 20) this.ready = this.ready.filter((x) => x !== s); }
  private loop = (t: number) => { this.raf = requestAnimationFrame(this.loop); if (this.paused || document.hidden) { this.last = t; return; } const dt = Math.min(0.1, Math.max(0.001, (t - this.last) / 1000)); this.last = t; this.frame(dt); const i = this.renderer.info; (window as never as Record<string, unknown>).__stats = { ms: +(dt * 1000).toFixed(1), calls: i.render.calls, tris: i.render.triangles, geo: i.memory.geometries, tex: i.memory.textures, s: Math.round(this.ctx.visualS), tier: this.ctx.quality.tier }; };
  private resize = () => { const w = innerWidth, h = innerHeight; this.renderer.setPixelRatio(Math.min(devicePixelRatio, this.ctx.quality.pixelRatio)); this.ctx.camera.aspect = w / h; this.ctx.camera.updateProjectionMatrix(); this.pipeline?.resize(w, h); };
  setTier(t: Tier) { this.ctx.quality = qualityFor(t) as Quality; this.resize(); this.pipeline.setQuality(this.ctx); this.ready.forEach((s) => s.setQuality?.(this.ctx)); this.bus.emit('quality', this.ctx.quality); }
  setCamera(m: CameraMode) { this.ctx.cameraMode = m; this.bus.emit('camera', { mode: m }); }
  /** Render now and read the canvas, for photo mode. */
  photo(): Promise<Blob | null> { this.frame(0.0001); return new Promise((r) => this.renderer.domElement.toBlob(r, 'image/jpeg', 0.93)); }
  dispose() { this.gone = true; cancelAnimationFrame(this.raf); removeEventListener('resize', this.resize); this.ready.forEach((s) => s.dispose?.()); this.pipeline?.dispose(); this.ctx.scene.clear(); }
}
