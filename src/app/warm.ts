/**
 * New things are made ready before they are first drawn: shaders are built in the background and pictures go to the graphics chip one at a time,
 * while the object waits on a hidden layer. Without this the first look at every town, station or train is a visible stall.
 * It also lets go of vertex data once the graphics chip has it (see release()).
 */
import * as THREE from 'three';
type Props = { get(o: unknown): { currentProgram?: { isReady(): boolean }; __webglTexture?: unknown; __version?: number } };
type Drawn = THREE.Mesh & { isPoints?: boolean; isLine?: boolean; isInstancedMesh?: boolean; isBatchedMesh?: boolean; instanceColor?: unknown };
interface Wait { o: Drawn; mats: THREE.Material[]; tex: THREE.Texture[]; hid: boolean; asked: boolean; t: number; /** when its shaders were asked for */ at?: number }
const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap', 'alphaMap', 'bumpMap'] as const;
/** Scene parts whose vertex data nobody reads again after the first draw. Batched meshes keep theirs: they write new shapes into it. */
const RELEASE = /^(scatter|track\d|ohe|lineside|trackInst|station_parts|train)/;
/** What the rider sits in or stands on: a better model replaces the plain one in a single frame there, so it must never be missing for a moment. */
const NOW = /^(interior|train|track|ohe|lineside|trackInst|sky|terrain|company|details|placeholder)/;
const BUSY = /^(station|settlement)/;
const EMPTY = new Map<Function, unknown>(); // one empty array per number type
function drop(this: THREE.BufferAttribute) { const C = this.array.constructor as new (n: number) => THREE.TypedArray; let e = EMPTY.get(C) as THREE.TypedArray | undefined; if (!e) EMPTY.set(C, (e = new C(0))); this.array = e; }

export class Warmup {
  private known = new WeakMap<THREE.Material, Set<number>>(); private geo = new WeakSet<THREE.BufferGeometry>(); private line: Wait[] = []; /** own layer of what we hid, and how many waits it still has */ private hidden = new Map<THREE.Object3D, { mask: number; n: number }>(); private cast: { o: THREE.Object3D }[] = []; private n = 0; private kids = new WeakMap<THREE.Object3D, number>(); freed = 0;
  constructor(private r: THREE.WebGLRenderer, private camera: THREE.Camera, private scene: THREE.Scene) { if ((r as { extensions?: { has(n: string): boolean } }).extensions?.has('KHR_parallel_shader_compile')) { this.patience = 6000; this.settle = 0; } }
  /** phones: spend no second pass on glass */ lean = false;
  /** With background shader building we can ask when it is done; without it we give it a moment, since the first use of an unfinished one stops the page. */
  private patience = 4000; private settle = 600;
  private get props() { return (this.r as unknown as { properties: Props }).properties; }
  get waiting() { return this.line.length; }
  /** Find what is new. hide: keep it out of the picture until it is ready. */
  scan(hide: boolean, all = true) {
    for (const root of this.scene.children) { /* shared batches change all the time: look at them before every picture */ if (!all && !BUSY.test(root.name) && this.kids.get(root) === root.children.length) continue; this.kids.set(root, root.children.length); const free = RELEASE.test(root.name), now = hide && NOW.test(root.name); root.traverse((x) => {
      const o = x as Drawn; if (!(o.isMesh || o.isPoints || o.isLine) || !o.material || (o.isBatchedMesh && (!o.visible || !o.geometry.index))) return; /* an empty batch would get the wrong shader */ const g = o.geometry; if (free && !o.isBatchedMesh && !this.geo.has(g)) { this.geo.add(g); this.release(g); }
      const kind = (o.isInstancedMesh ? 1 : 0) | (o.instanceColor ? 2 : 0) | (o.isBatchedMesh ? 4 : 0) | (o.receiveShadow ? 8 : 0) | ((o as { _colorsTexture?: unknown })._colorsTexture ? 16 : 0), mats = Array.isArray(o.material) ? o.material : [o.material]; let fresh = false; for (const m of mats) { if (this.lean && m.transparent && m.side === THREE.DoubleSide) m.forceSinglePass = true; /* see-through things are otherwise drawn twice, back then front */  let k = this.known.get(m); if (!k) this.known.set(m, (k = new Set())); if (!k.has(kind)) { k.add(kind); fresh = true; } } if (!fresh || now) return;
      if (hide) { const h = this.hidden.get(o); if (h) h.n++; else { this.hidden.set(o, { mask: o.layers.mask, n: 1 }); o.layers.mask = 0; } } this.line.push({ o, mats, tex: [], hid: hide, asked: false, t: performance.now() });
    }); }
  }
  /** Every few frames look for new things; every frame move a little work along. */
  step(ms: number) {
    const c = this.cast.pop(); if (c?.o.parent) c.o.castShadow = true; // shadows of new things one at a time, since each may need a shader of its own
    this.scan(true, this.n++ % 5 === 0); if (!this.line.length) return; const t0 = performance.now(), p = this.props; let i = 0;
    while (i < this.line.length) {
      const w = this.line[i], late = t0 - w.t > this.patience; if (!w.asked && performance.now() - t0 < ms) { this.ask(w); } if (!w.asked) { if (late) this.show(i); else i++; continue; }
      while (w.tex.length && performance.now() - t0 < ms) { const t = w.tex.pop()!; if (p.get(t).__version !== t.version && t.image) this.r.initTexture(t); }
      if (late || (!w.tex.length && t0 - (w.at ?? 0) > this.settle && w.mats.every((m) => p.get(m).currentProgram?.isReady() ?? true))) this.show(i); else i++;
    }
  }
  private ask(w: Wait) { w.asked = true; w.at = performance.now(); try { const kids = w.o.children; w.o.children = []; try { this.r.compile(w.o, this.camera, this.scene); } finally { w.o.children = kids; } } catch (e) { console.warn('warm-up', e); } for (const m of w.mats) for (const k of MAPS) { const t = (m as unknown as Record<string, THREE.Texture | null | undefined>)[k]; if (t && this.props.get(t).__version !== t.version && !w.tex.includes(t)) w.tex.push(t); } }
  private show(i: number) { const w = this.line[i], h = w.hid ? this.hidden.get(w.o) : undefined; if (h && --h.n <= 0) { w.o.layers.mask = h.mask; this.hidden.delete(w.o); if (w.o.castShadow) { w.o.castShadow = false; this.cast.push({ o: w.o }); } } this.line[i] = this.line[this.line.length - 1]; this.line.pop(); }
  /** Before the first picture, behind the loading card: everything at once, then wait for the chip (or give up after max ms). */
  async all(max: number) {
    this.scan(false); const end = performance.now() + max; let t = performance.now(); const breathe = async () => { if (performance.now() - t > 12) { await new Promise((r) => setTimeout(r, 0)); t = performance.now(); } };
    for (const w of this.line) if (!w.asked) { this.ask(w); await breathe(); } for (const w of this.line) while (w.tex.length && performance.now() < end) { const x = w.tex.pop()!; if (this.props.get(x).__version !== x.version && x.image) this.r.initTexture(x); await breathe(); }
    while (performance.now() < end && !this.line.every((w) => w.mats.every((m) => this.props.get(m).currentProgram?.isReady() ?? true))) await new Promise((r) => setTimeout(r, 16)); while (this.line.length) this.show(this.line.length - 1);
  }
  /** Still-standing shapes keep only their size on this side; the numbers live on the graphics chip. Shapes shared with the model library are left alone: they may be read again. */
  private release(g: THREE.BufferGeometry) {
    const list = [...Object.values(g.attributes), g.index].filter((a): a is THREE.BufferAttribute => !!a && (a as THREE.BufferAttribute).isBufferAttribute === true && !(a as THREE.InstancedBufferAttribute).isInstancedBufferAttribute && (a as THREE.BufferAttribute).usage === THREE.StaticDrawUsage && !(a as { lib?: boolean }).lib && (a as THREE.BufferAttribute).array.length > 0); if (!list.length) return;
    if (g.attributes.position && (g.attributes.position as THREE.BufferAttribute).array?.length) { if (!g.boundingSphere) g.computeBoundingSphere(); if (!g.boundingBox) g.computeBoundingBox(); } for (const a of list) { this.freed += a.array.byteLength; a.onUpload(drop); }
  }
}
