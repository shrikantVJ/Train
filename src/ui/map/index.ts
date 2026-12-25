/**
 * India map screen. Owner: map agent.
 *   const map = createMap({ root, bus, store, now, onSelect: (no) => map.focusTrain(no) });  map.show();  map.update() every frame.
 * The map picks trains and reports them; it never opens a sheet itself. Tell it how much of the screen your panels cover with setInsets().
 */
import * as THREE from 'three';
import type { Bus, DataStore, TrainSummary, TrainType } from '../../core/contracts';
import { clamp, damp, smooth } from '../../core/rng';
import { loadMapFiles, loadTextures, type MapFiles, type MapTextures } from './assets';
import { MapCamera, type Insets, type View } from './camera';
import { INDIA, WIN, latOf, lonOf, mx, my, stretch, sunVector } from './geo';
import { LabelLayer, type LabelCand } from './labels';
import { loadNet, type Net } from './net';
import { at, buildPath, hhmm, project as onPath, timetableS, type TrainPath } from './route';
import * as SH from './shaders';
import { ACCENT, MAP_CREDITS, SEAS, STATES, TRAIN_STYLE } from './style';
export { MAP_CREDITS, TRAIN_STYLE } from './style';
export type { Insets } from './camera';

export interface MapOptions {
  root: HTMLElement; bus: Bus; store: DataStore; now(): number;
  /** a train was tapped; null when an empty place was tapped while a train was chosen */ onSelect?(no: string | null): void;
  /** a station was tapped (only when no train was closer) */ onStation?(code: string, name: string): void;
  /** receives the credits text once, for the UI to place */ credits?(text: string): void;
  /** screen covered by panels, CSS px; defaults to a bottom sheet on phones while a train is chosen */ insets?(): Partial<Insets>;
}
export interface MapView {
  show(): void; hide(): void; update(): void; focusTrain(no: string): Promise<void>; clear(): void;
  /** everything below is extra */
  setInsets(i: Partial<Insets> | null): void; /** closer look at the chosen train, following it until the person moves the map */ follow(): void; home(): void; /** null shows every class */ setFilter(types: TrainType[] | null): void; flyTo(lat: number, lon: number, zoom?: number): void; running(): number; ready: Promise<void>; dispose(): void;
}
const TYPES = Object.keys(TRAIN_STYLE) as TrainType[], col = (h: string) => { const c = new THREE.Color().setStyle(h, THREE.LinearSRGBColorSpace); return new THREE.Vector3(c.r, c.g, c.b); };
const quad = () => new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3), QI = [0, 1, 2, 0, 2, 3];
const LABELS = {
  city: { size: 13, weight: 560, color: '#e9eef6' }, city2: { size: 11.5, weight: 500, color: '#c3cddb' }, away: { size: 11, weight: 460, color: '#7f8b9d' }, state: { size: 10.5, weight: 560, color: '#8493aa', spacing: 2.2, halo: 0.45 }, sea: { size: 13, weight: 420, color: '#5d7e9c', spacing: 2.6, italic: true, halo: 0.25 },
  stn1: { size: 12.5, weight: 560, color: '#e4eaf3' }, stn2: { size: 11.5, weight: 480, color: '#b9c4d4' }, stn3: { size: 10.5, weight: 460, color: '#96a3b6' },
  train: { size: 11, weight: 620, color: '#f2f5fa', pill: 'rgba(13,18,27,.86)', sub: { size: 9.5, weight: 460, color: '#a4b0c2' } }, chosen: { size: 12.5, weight: 680, color: '#1a1204', pill: ACCENT },
  stop: { size: 12, weight: 600, color: '#fff4de', sub: { size: 10.5, weight: 480, color: '#d9bd8a' } }, stop2: { size: 11, weight: 500, color: '#d8cdb8', sub: { size: 10, weight: 460, color: '#a9977a' } },
};
interface Chosen { no: string; idx: number; path: TrainPath; s: number; x: number; y: number; live: boolean; route: THREE.Mesh; dots: THREE.Points }

export function createMap(o: MapOptions): MapView {
  const { root, store } = o, mq = matchMedia('(prefers-reduced-motion: reduce)');
  const host = document.createElement('div'); Object.assign(host.style, { position: 'absolute', inset: '0', overflow: 'hidden', background: '#060a10', pointerEvents: 'auto', touchAction: 'none', outline: 'none', userSelect: 'none', cursor: 'grab', opacity: '0', transition: 'opacity .7s ease' }); (host.style as unknown as Record<string, string>).webkitUserSelect = 'none'; host.tabIndex = 0; host.setAttribute('role', 'application'); host.setAttribute('aria-label', 'Map of India with running trains. Drag to move, pinch or scroll to zoom.');
  const canvas = document.createElement('canvas'); Object.assign(canvas.style, { position: 'absolute', inset: '0', width: '100%', height: '100%' }); const labels = new LabelLayer(LABELS as never); host.append(canvas, labels.canvas); root.prepend(host);

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); renderer.autoClear = false; renderer.setClearColor(0x060a11, 1);
  const cam = new MapCamera(host, () => mq.matches), scene = new THREE.Scene(), dummy = new THREE.Camera(); scene.matrixAutoUpdate = false;
  const dark = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat); dark.needsUpdate = true;
  const U = { uPV: { value: cam.pvm }, uCenter: { value: new THREE.Vector2() }, uWin: { value: new THREE.Vector4(WIN.x0, WIN.y0, WIN.x1, WIN.y1) }, uRes: { value: new THREE.Vector2(1, 1) }, uLift: { value: 0 }, uZ: { value: 0 }, uTime: { value: 0 }, uDim: { value: 0 }, uDpr: { value: 1 }, uSun: { value: new THREE.Vector3() }, uHeight: { value: dark as THREE.Texture }, uKmpp: { value: 1 }, uPx: { value: 1 } };
  const mat = (vs: string, fs: string, uniforms: Record<string, THREE.IUniform>, blend: 'none' | 'max' | 'over' | 'add') => { const m = new THREE.RawShaderMaterial({ vertexShader: vs.replace('#version 300 es\n', ''), fragmentShader: fs.replace('#version 300 es\n', ''), glslVersion: THREE.GLSL3, uniforms: { ...U, ...uniforms }, depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide }); m.blending = blend === 'none' ? THREE.NoBlending : THREE.CustomBlending; if (blend !== 'none') { m.blendSrc = THREE.OneFactor; m.blendDst = blend === 'over' ? THREE.OneMinusSrcAlphaFactor : THREE.OneFactor; m.blendSrcAlpha = THREE.OneFactor; m.blendDstAlpha = m.blendDst; m.blendEquation = blend === 'max' ? THREE.MaxEquation : THREE.AddEquation; } return m; };
  const add = <T extends THREE.Object3D>(m: T, order: number) => { m.frustumCulled = false; m.renderOrder = order; scene.add(m); return m; };

  let files: MapFiles, net: Net, tex: MapTextures, trains: TrainSummary[] = [], byNo = new Map<string, number>(), chosen: Chosen | null = null, wantNo: string | null = null, insetsManual: Partial<Insets> | null = null, visible = false, loaded = false, dead = false, following = false, W = 1, H = 1, dpr = 1, filter: Set<TrainType> | null = null;
  const lift = () => 210 * (1 - smooth(1.2, 4.2, cam.view.z)), hAt = (x: number, y: number) => (tex ? tex.heightAt(x, y) * U.uLift.value : 0), proj = (x: number, y: number, out: { x: number; y: number; s: number }) => cam.project(x, y, hAt(x, y), out);

  /** zoom at which the i-th busiest station appears */
  const zOfRank = (i: number) => (i < 14 ? 0.1 : 0.4 + (Math.log(i / 14) / Math.log(560)) * 3.3);
  let dirty = true;

  // ---------- lines ----------
  /** Douglas-Peucker on a slice of the network; fills `keep` with point indexes */
  function thin(x: Float32Array, y: Float32Array, a: number, b: number, tol: number, keep: number[]) { keep.length = 0; const go = (i: number, j: number) => { const dx = x[j] - x[i], dy = y[j] - y[i], L = Math.hypot(dx, dy); let w = tol, m = -1; for (let k = i + 1; k < j; k++) { const d = L > 1e-6 ? Math.abs((x[k] - x[i]) * dy - (y[k] - y[i]) * dx) / L : Math.hypot(x[k] - x[i], y[k] - y[i]); if (d > w) { w = d; m = k; } } if (m > 0) { go(i, m); go(m, j); } else keep.push(j); }; keep.push(a); go(a, b); }
  const lineMat = (u: Partial<Record<string, unknown>>) => mat(SH.LINE_VS, SH.LINE_FS, Object.fromEntries(Object.entries({ uColor: new THREE.Vector3(), uColor2: new THREE.Vector3(), uAlpha: 1, uGlow: 0, uDash: 0, uProg: 0, uMode: 0, uWidth: 1, uPad: 1.5, uGrow: 0, uMinZ: 0, ...u }).map(([k, v]) => [k, { value: v }])), 'max');
  const lineGeo = (l: number[], k: number[]) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]), 3)); g.setIndex(QI); g.setAttribute('aL', new THREE.InstancedBufferAttribute(new Float32Array(l), 4)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(new Float32Array(k), 3)); g.instanceCount = l.length / 4; return g; };
  const polyGeo = (ls: Float32Array[]) => { const l: number[] = [], k: number[] = []; for (const p of ls) for (let i = 0; i + 3 < p.length; i += 2) { l.push(p[i], p[i + 1], p[i + 2], p[i + 3]); k.push(1, 0, 0); } return lineGeo(l, k); };
  let mStates: THREE.RawShaderMaterial, mRivers: THREE.RawShaderMaterial, mIndia: THREE.RawShaderMaterial, mRail: THREE.RawShaderMaterial, mCoast: THREE.RawShaderMaterial, mDots: THREE.RawShaderMaterial, railFar: THREE.Mesh, railNear: THREE.Mesh;
  const mTrain = mat(SH.TRAIN_VS, SH.TRAIN_FS, { uMix: { value: 0 }, uSel: { value: -9 }, uKmh: { value: 0 }, uPal: { value: [...TYPES.map((t) => col(TRAIN_STYLE[t].color)), col('#ffffff')] }, uMask: { value: new Array(12).fill(1) }, uAlpha: { value: 1 }, uHasSel: { value: 0 }, uNightC: { value: 1 } }, 'over');
  const mPulse = mat(SH.PULSE_VS, SH.PULSE_FS, { uPos: { value: new THREE.Vector2() }, uR: { value: 46 }, uColor: { value: col(ACCENT) }, uAlpha: { value: 0 } }, 'add');
  const pulse = add(new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', quad()).setIndex(QI), mPulse), 60); pulse.visible = false;

  // ---------- trains ----------
  let tg: THREE.InstancedBufferGeometry | null = null, aP: THREE.InstancedBufferAttribute, aH: THREE.InstancedBufferAttribute, aT: THREE.InstancedBufferAttribute, nTr = 0, count = 0; let bufA: Float32Array | undefined, stamp: Float32Array, last: Float32Array /* x, y per run */, tick = 0, t0 = 0, t1 = 0, lastNow = 0, lastReal = 0, rate = 1; const slotOf = new Map<number, number>();
  /** A train that runs for more than a day can be on the line several times at once; id = train * RUNS + run, run 0 left last. */
  const RUNS = 4; let cap = 0;
  function initTrains() {
    nTr = trains.length; stamp = new Float32Array(nTr * RUNS).fill(-1); last = new Float32Array(nTr * RUNS * 2); cap = Math.ceil(nTr * 1.6) + 8; const n = cap + 1; tg = new THREE.InstancedBufferGeometry(); tg.setAttribute('position', quad()); tg.setIndex(QI);
    aP = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); aH = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); aT = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); [aP, aH, aT].forEach((a) => a.setUsage(THREE.DynamicDrawUsage)); tg.setAttribute('aP', aP); tg.setAttribute('aH', aH); tg.setAttribute('aT', aT); tg.instanceCount = 0; add(new THREE.Mesh(tg, mTrain), 70);
  }
  /** Two timetable samples a few seconds apart; the shader glides between them. */
  function sample(now: number, fresh: boolean) {
    if (!tg) return; const span = clamp(4 * Math.max(Math.abs(rate), 0.05), 0.4, 240) * 1000 * (rate < 0 ? -1 : 1);
    const each = (t: number, f: (id: number, x: number, y: number, h: number) => void) => { const r = store.positions(t, bufA), d = r.data; bufA = d; tick++; let k0 = -1, run = 0; for (let i = 0; i < r.count; i++) { const k = d[i * 4]; run = k === k0 ? run + 1 : 0; k0 = k; if (run < RUNS) f(k * RUNS + run, mx(d[i * 4 + 1]), my(d[i * 4 + 2]), d[i * 4 + 3]); } };
    if (fresh) { each(now, (id, x, y) => { stamp[id] = tick; last[id * 2] = x; last[id * 2 + 1] = y; }); t0 = now; } else t0 = t1;
    t1 = t0 + span; const prev = tick, P = aP.array as Float32Array, Hh = aH.array as Float32Array, T = aT.array as Float32Array, secs = Math.abs(span) / 1000, jump = Math.max(3, secs * 0.07); let n = 0; slotOf.clear();
    each(t1, (id, x, y, h) => {
      if (n >= cap) return; let x0 = x, y0 = y; if (stamp[id] === prev) { x0 = last[id * 2]; y0 = last[id * 2 + 1]; } let d = Math.hypot(x - x0, y - y0); if (d > jump) { x0 = x; y0 = y; d = secs * 0.015; }
      P[n * 4] = x0; P[n * 4 + 1] = y0; P[n * 4 + 2] = x; P[n * 4 + 3] = y; Hh[n * 2] = h; Hh[n * 2 + 1] = (d / stretch(y) / secs) * 3600; const ty = TYPES.indexOf(trains[(id / RUNS) | 0].type), c = ty < 0 ? 7 : ty; T[n * 4] = c; T[n * 4 + 1] = TRAIN_STYLE[TYPES[c]].coaches; T[n * 4 + 2] = (id * 0.618) % 1; T[n * 4 + 3] = id; slotOf.set(id, n); n++; stamp[id] = tick; last[id * 2] = x; last[id * 2 + 1] = y;
    });
    count = n; lift2top(); tg.instanceCount = count + 1; [aP, aH, aT].forEach((a) => { a.clearUpdateRanges(); a.addUpdateRange(0, (count + 1) * a.itemSize); a.needsUpdate = true; });
  }
  /** The chosen train is drawn last so nothing covers it. */
  function lift2top() { const T = aT.array as Float32Array, n = count; T[n * 4] = -1; if (!chosen) return; const q = slotOf.get(chosen.idx); const P = aP.array as Float32Array, Hh = aH.array as Float32Array; if (q !== undefined) { P.copyWithin(n * 4, q * 4, q * 4 + 4); Hh.copyWithin(n * 2, q * 2, q * 2 + 2); T.copyWithin(n * 4, q * 4, q * 4 + 4); T[q * 4] = -1; } else if (chosen.live) { P.set([chosen.x, chosen.y, chosen.x, chosen.y], n * 4); Hh.set([at(chosen.path, chosen.s).heading, 60], n * 2); const ty = TYPES.indexOf(chosen.path.type); T.set([ty < 0 ? 7 : ty, 22, 0, chosen.idx], n * 4); } }
  const mixNow = (now: number) => (t1 === t0 ? 0 : (now - t0) / (t1 - t0));
  function posOf(k: number, m: number, out: { x: number; y: number }): boolean { const q = slotOf.get(k); if (q === undefined) return false; const P = aP.array as Float32Array; out.x = P[q * 4] + (P[q * 4 + 2] - P[q * 4]) * m; out.y = P[q * 4 + 1] + (P[q * 4 + 3] - P[q * 4 + 1]) * m; return true; }

  // ---------- load ----------
  async function load(self: () => MapView) {
    const [f, n, t, list] = await Promise.all([loadMapFiles(), loadNet(), loadTextures(Math.min(8, renderer.capabilities.getMaxAnisotropy())), store.trains()]); if (dead) return; files = f; net = n; tex = t; trains = list; byNo = new Map(list.map((x, i) => [x.no, i])); U.uHeight.value = t.height;
    const base = new THREE.PlaneGeometry(WIN.x1 - WIN.x0, WIN.y1 - WIN.y0, 192, 132); base.translate((WIN.x0 + WIN.x1) / 2, (WIN.y0 + WIN.y1) / 2, 0);
    add(new THREE.Mesh(base, mat(SH.BASE_VS, SH.BASE_FS, { uLand: { value: t.land }, uIndia: { value: t.india }, uShelf: { value: t.shelf }, uRelief: { value: t.relief }, uCover: { value: t.cover }, uLights: { value: t.lights } }, 'none')), 0);
    const L = f.lines, line = (g: THREE.BufferGeometry, m: THREE.RawShaderMaterial, z: number) => { add(new THREE.Mesh(g, m), z); return m; };
    mRivers = line(polyGeo(L.rivers), lineMat({ uColor: new THREE.Vector3(0.11, 0.2, 0.3), uWidth: 0.9 }), 10); line(polyGeo(L.border), lineMat({ uColor: new THREE.Vector3(0.17, 0.2, 0.25), uWidth: 0.8 }), 11); mStates = line(polyGeo(L.states), lineMat({ uColor: new THREE.Vector3(0.24, 0.29, 0.36), uWidth: 0.8 }), 12);
    mCoast = line(polyGeo(L.coast), lineMat({ uColor: new THREE.Vector3(0.21, 0.32, 0.41), uWidth: 0.9, uGlow: 0.2, uPad: 4 }), 13); mIndia = line(polyGeo(L.india), lineMat({ uColor: new THREE.Vector3(0.5, 0.57, 0.66), uWidth: 1.15, uGlow: 0.28, uPad: 6 }), 14);
    const rails = (tol: number) => { const el: number[] = [], ek: number[] = [], keep: number[] = []; for (let e = 0; e + 1 < n.first.length; e++) { const a = n.first[e], b = n.first[e + 1]; if (b - a < 2) continue; const w = clamp(Math.pow(n.load[e] / 170, 0.62), 0.04, 1); thin(n.px, n.py, a, b - 1, tol, keep); for (let i = 0; i + 1 < keep.length; i++) { el.push(n.px[keep[i]], n.py[keep[i]], n.px[keep[i + 1]], n.py[keep[i + 1]]); ek.push(w, 0, 0); } } return lineGeo(el, ek); };
    mRail = lineMat({ uMode: 1, uWidth: 1.6, uPad: 5, uGlow: 0.55, uGrow: 0.5 }); railFar = add(new THREE.Mesh(rails(1.1), mRail), 20); railNear = add(new THREE.Mesh(rails(0.004), mRail), 20);
    const S = n.order.length, pos = new Float32Array(S * 3), ad = new Float32Array(S * 4); n.order.forEach((k, i) => { pos.set([n.x[k], n.y[k], 0], i * 3); ad.set([zOfRank(i) - 0.35, i < 60 ? 6.4 : i < 400 ? 5.4 : i < 1800 ? 4.6 : 3.9, 0, 0], i * 4); }); mDots = mat(SH.DOT_VS, SH.DOT_FS, { uColor: { value: new THREE.Vector3(0.80, 0.87, 0.95) }, uColor2: { value: new THREE.Vector3() }, uAlpha: { value: 0.95 }, uProg: { value: 0 }, uRoute: { value: 0 } }, 'over'); add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3)).setAttribute('aD', new THREE.BufferAttribute(ad, 4)), mDots), 40);
    initTrains(); loaded = true; dirty = true; o.credits?.(MAP_CREDITS); if (wantNo) void self().focusTrain(wantNo); requestAnimationFrame(() => { if (visible) host.style.opacity = '1'; });
  }

  // ---------- framing ----------
  function insets(): Insets { const land = W > 820, base: Insets = { top: 84, right: 24, bottom: 24, left: 24 }; if (chosen || wantNo) { if (land) base.left = 440; else { base.bottom = Math.round(H * 0.46); base.top = 76; } } else if (!land) { base.bottom = Math.round(H * 0.16); base.top = Math.round(H * 0.13); base.left = base.right = 10; } return { ...base, ...(o.insets?.() ?? {}), ...(insetsManual ?? {}) }; }
  const homeView = (): View => cam.fit(INDIA, insets(), 0.2, 2), pathView = (p: TrainPath): View => { const b = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }; for (let i = 0; i < p.xy.length; i += 2) { b.x0 = Math.min(b.x0, p.xy[i]); b.x1 = Math.max(b.x1, p.xy[i]); b.y0 = Math.min(b.y0, p.xy[i + 1]); b.y1 = Math.max(b.y1, p.xy[i + 1]); } const m = Math.max(b.x1 - b.x0, b.y1 - b.y0) * 0.05 + 2; b.x0 -= m; b.x1 += m * 1.6; b.y0 -= m; b.y1 += m; return cam.fit(b, insets(), 0.3, 4.6); };
  function resize() { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; const d = Math.min(devicePixelRatio || 1, 2) * scale; if (w === W && h === H && d === dpr) return; const first = W === 1; W = w; H = h; dpr = d; renderer.setPixelRatio(d); renderer.setSize(w, h, false); labels.resize(w, h, Math.min(devicePixelRatio || 1, 2.5)); U.uRes.value.set(canvas.width, canvas.height); U.uDpr.value = d; cam.resize(w, h); dirty = true; if (first) { const v = homeView(); if (mq.matches) cam.jump(v); else { cam.jump({ ...v, z: v.z - 0.28, t: 0 }); cam.flyTo(v, 1.8); } } }

  // ---------- picking ----------
  const A = { x: 0, y: 0 }, Q = { x: 0, y: 0, s: 0 };
  function nearestTrain(px: number, py: number, reach: number): number { const m = clamp(mixNow(o.now()), 0, 1.2); let best = reach * reach, hit = -1; slotOf.forEach((_, k) => { if (filter && !filter.has(trains[(k / RUNS) | 0].type) && k !== chosen?.idx) return; posOf(k, m, A); if (!proj(A.x, A.y, Q)) return; const d = (Q.x - px) ** 2 + (Q.y - py) ** 2; if (d < best) { best = d; hit = k; } }); return hit; }
  cam.onTap = (x, y, touch) => {
    if (!loaded) return false; const l = labels.hit(x, y, 't:'); const k = l ? l.ref! : nearestTrain(x, y, touch ? 26 : 15); if (k >= 0) { o.onSelect?.(trains[(k / RUNS) | 0].no); return true; }
    if (o.onStation) { const g = cam.ground(x, y); if (g && cam.view.z > 0.5) { const n = net; let best = 20 * cam.kmpp, hit = -1; for (let j = 0; j < n.order.length && zOfRank(j) < cam.view.z + 0.3; j++) { const i = n.order[j], d = Math.hypot(n.x[i] - g.x, n.y[i] - g.y); if (d < best) { best = d; hit = i; } } if (hit >= 0) { o.onStation(n.code[hit], n.name[hit]); return true; } } }
    if (chosen) { o.onSelect?.(null); return false; } return false;
  };
  let hoverT = 0; cam.onHover = (x, y) => { const n = performance.now(); if (n - hoverT < 60 || !loaded) return; hoverT = n; host.style.cursor = nearestTrain(x, y, 13) >= 0 ? 'pointer' : 'grab'; }; cam.onGrab = () => { following = false; }; host.addEventListener('pointerdown', () => (host.style.cursor = 'grabbing')); host.addEventListener('pointerup', () => (host.style.cursor = 'grab'));

  // ---------- labels ----------
  function candidates(now: number): LabelCand[] {
    const z = cam.view.z, c: LabelCand[] = [], n = net, sel = chosen, a = cam.ground(0, H), b = cam.ground(W, H), d = cam.ground(W, 0), e = cam.ground(0, 0), g = [a, b, d, e], far = g.some((q) => !q), x0 = far ? -1e9 : Math.min(...g.map((q) => q!.x)), x1 = far ? 1e9 : Math.max(...g.map((q) => q!.x)), y0 = far ? -1e9 : Math.min(...g.map((q) => q!.y)), y1 = far ? 1e9 : Math.max(...g.map((q) => q!.y)), inV = (x: number, y: number) => x > x0 && x < x1 && y > y0 && y < y1;
    if (sel) { const st = sel.path.stops.filter((s) => s.halt), N = st.length; st.forEach((s, i) => { const end = i === 0 || i === N - 1, wait = s.arr != null && s.dep != null ? s.dep - s.arr : 0; c.push({ key: `p:${s.code}:${i}`, text: s.name, sub: hhmm(s.arr ?? s.dep), style: end || z > 1.4 ? 'stop' : 'stop2', x: s.x, y: s.y, pr: end ? 0.1 : 2 - Math.min(wait, 25) / 25, gap: 8, anchors: 'rltb', solid: true }); }); }
    const nc = sel ? 0 : z < -1.6 ? 26 : z < -0.6 ? 60 : z < 0.7 ? 150 : z < 1.6 ? 80 : 0; let k = 0; for (const q of files.cities) { if (k >= nc) break; if (!q.home) continue; k++; if (inV(q.x, q.y)) c.push({ key: `c:${q.name}`, text: q.name, style: k <= 12 ? 'city' : 'city2', x: q.x, y: q.y, pr: 3 + k * 0.02, gap: 6, anchors: 'rltb' }); }
    if (!sel && z > -2.4 && z < 0.6) files.cities.forEach((q) => { if (!q.home && inV(q.x, q.y) && q.pop > 1.5e6) c.push({ key: `a:${q.name}`, text: q.name, style: 'away', x: q.x, y: q.y, pr: 9, gap: 5, anchors: 'rl', alpha: 0.8 }); });
    if (z > 0.35) { let m = 0; for (let j = 0; j < n.order.length && m < 220; j++) { const zr = zOfRank(j), i = n.order[j]; if (zr > z) break; if (!inV(n.x[i], n.y[i])) continue; m++; c.push({ key: `s:${n.code[i]}`, text: n.name[i], style: j < 60 ? 'stn1' : j < 700 ? 'stn2' : 'stn3', x: n.x[i], y: n.y[i], pr: 4 + zr, gap: 7, anchors: 'rltb', solid: true, alpha: sel ? 0.5 : 1 }); } }
    if (z > -2.5 && z < 1.5) STATES.forEach(([t, lon, lat, minor]) => { if (minor && z < -1.3) return; c.push({ key: `z:${t}`, text: t.toUpperCase(), style: 'state', x: mx(lon), y: my(lat), pr: 7 + minor * 0.5, gap: 0, anchors: 'c', alpha: sel ? 0.4 : 0.85 }); }); if (z < 0.4) SEAS.forEach(([t, lon, lat]) => c.push({ key: `w:${t}`, text: t, style: 'sea', x: mx(lon), y: my(lat), pr: 8, gap: 0, anchors: 'c', alpha: 0.85 }));
    const m = clamp(mixNow(now), 0, 1.2); if (sel && sel.live) c.push({ key: `t:${sel.no}`, text: sel.no, style: 'chosen', x: sel.x, y: sel.y, pr: -1, gap: 15, anchors: 'tbrl', ref: sel.idx });
    if (z > 1.5) { let q = 0; slotOf.forEach((_, i) => { if (q > 160 || i === sel?.idx) return; const t = trains[(i / RUNS) | 0]; if (filter && !filter.has(t.type)) return; posOf(i, m, A); if (!inV(A.x, A.y)) return; const ty = TYPES.indexOf(t.type), minor = t.type === 'passenger' || t.type === 'suburban' || t.type === 'special'; if (minor && z < 2.4) return; q++; c.push({ key: `t:${i}`, text: t.no, sub: z > 4 ? short(t.name) : undefined, style: 'train', x: A.x, y: A.y, pr: 3.4 + ty * 0.12 + (minor ? 1.4 : 0), gap: 9 + smooth(3, 7, z) * 5, anchors: 'tb', ref: i, alpha: sel ? 0.35 : 1 }); }); }
    return c;
  }
  const short = (s: string) => (s.length > 26 ? s.slice(0, 25).trimEnd() + '…' : s);

  // ---------- frame ----------
  let tPrev = performance.now(), sinceDraw = 1, sincePlace = 1, version = -1, fading = false, dimGoal = 0, scale = 1, slow = 0, frames = 0;
  function update() {
    if (!visible || dead) return; const real = performance.now(), dt = Math.min(0.1, (real - tPrev) / 1000); tPrev = real; if (!loaded) return; resize(); if (W === 1) return;
    const now = o.now(); if (lastReal && real - lastReal > 200) { const r = (now - lastNow) / (real - lastReal); if (Math.abs(r) < 2000) rate = Math.abs(r - 1) < 0.03 ? 1 : r; lastNow = now; lastReal = real; } else if (!lastReal) { lastReal = real; lastNow = now; }
    let m = mixNow(now); if (t1 === t0 || m < -0.6 || m > 2.2) { sample(now, true); m = mixNow(now); dirty = true; } else if (m >= 1) { sample(now, false); m = mixNow(now); dirty = true; }
    const moving = cam.step(dt); if (Math.abs(U.uDim.value - dimGoal) > 0.004) { U.uDim.value += (dimGoal - U.uDim.value) * damp(5, dt); dirty = true; } else U.uDim.value = dimGoal;
    if (chosen) { track(now, m); if (following && chosen.live && !cam.flying && !cam.interacting) { const i = insets(), k = damp(4, dt), gx = chosen.x - ((i.left - i.right) / 2) * cam.kmpp, gy = chosen.y + ((i.top - i.bottom) / 2) * cam.kmpp; if (Math.hypot(gx - cam.view.x, gy - cam.view.y) > cam.kmpp * 0.05) { cam.view.x += (gx - cam.view.x) * k; cam.view.y += (gy - cam.view.y) * k; cam.apply(); } } }
    const camMoved = cam.version !== version; version = cam.version; sinceDraw += dt; sincePlace += dt; const active = moving || camMoved || dirty || fading; /* at rest: 30 fps for the pulse, trains and light grain; saves battery */ if (!active && sinceDraw < (chosen ? 0.028 : 0.045)) return;
    if (sincePlace > (camMoved ? 0.11 : 0.5) || dirty) { labels.place(candidates(now), proj, W < 700 ? 80 : 150); sincePlace = 0; }
    dirty = false; draw(real / 1000, now, m); fading = labels.draw(sinceDraw, proj, (l) => { if (l.ref === chosen?.idx && chosen) { l.x = chosen.x; l.y = chosen.y; return chosen.live; } if (!posOf(l.ref!, clamp(m, 0, 1.2), A)) return false; l.x = A.x; l.y = A.y; return true; });
    /* resolution governor: only while the camera moves, when missed frames hurt */ if (moving) { frames++; slow += dt; if (frames >= 40) { const avg = slow / frames; if (avg > 0.027 && scale > 0.6) scale -= 0.15; frames = 0; slow = 0; } } sinceDraw = 0;
  }
  function track(now: number, m: number) { const c = chosen!; if (posOf(c.idx, clamp(m, 0, 1.2), A)) { c.live = true; const q = onPath(c.path, A.x, A.y); c.s = q.s; if (q.d < 3) { const p = at(c.path, q.s); c.x = p.x; c.y = p.y; } else { c.x = A.x; c.y = A.y; } } else { const s = timetableS(c.path, now); c.live = s !== null; if (s !== null) { c.s = s; const p = at(c.path, s); c.x = p.x; c.y = p.y; const n = count * 4; (aP.array as Float32Array).set([p.x, p.y, p.x, p.y], n); (aH.array as Float32Array)[count * 2] = p.heading; aP.needsUpdate = aH.needsUpdate = true; } } (mPulse.uniforms.uPos.value as THREE.Vector2).set(c.x, c.y); }
  function draw(t: number, now: number, m: number) {
    const v = cam.view, z = v.z; U.uCenter.value.set(v.x, v.y); U.uZ.value = z; U.uLift.value = lift(); U.uTime.value = t % 1000; U.uKmpp.value = cam.kmpp; sunVector(now, U.uSun.value); const e = cam.pvm.elements; U.uPx.value = (canvas.height / 2) * cam.cam.projectionMatrix.elements[5]; void e;
    const lat = latOf(v.y) * (Math.PI / 180), lon = lonOf(v.x) * (Math.PI / 180), s = U.uSun.value, alt = s.x * Math.cos(lat) * Math.cos(lon) + s.y * Math.cos(lat) * Math.sin(lon) + s.z * Math.sin(lat);
    const set = (mm: THREE.RawShaderMaterial, k: string, x: number) => { mm.uniforms[k].value = x; }; const grow = smooth(-2.4, 4, z); set(mRail, 'uWidth', 0.95 + 1.9 * grow); set(mRail, 'uPad', 3 + 6 * grow); set(mRail, 'uAlpha', 0.80 + 0.2 * grow); set(mStates, 'uAlpha', 0.8 * (1 - 0.35 * smooth(2, 5, z))); set(mRivers, 'uAlpha', 0.35 + 0.65 * smooth(-2.2, 0.6, z)); set(mRivers, 'uWidth', 0.8 + 1.6 * smooth(0, 5, z)); set(mCoast, 'uAlpha', 1); set(mIndia, 'uWidth', 1.1 + 0.6 * grow); set(mDots, 'uAlpha', 0.95); railFar.visible = z < 0.4; railNear.visible = !railFar.visible;
    set(mTrain, 'uMix', clamp(m, 0, 1.2)); set(mTrain, 'uHasSel', chosen ? 1 : 0); set(mTrain, 'uSel', chosen ? chosen.idx : -9); set(mTrain, 'uNightC', 1 - smooth(-0.15, 0.06, alt));
    pulse.visible = !!chosen?.live; set(mPulse, 'uAlpha', chosen ? U.uDim.value * 0.9 : 0); set(mPulse, 'uR', 40 + 10 * grow); if (chosen) { const r = chosen.route.material as THREE.RawShaderMaterial, dd = chosen.dots.material as THREE.RawShaderMaterial, p = chosen.live ? chosen.s : -1; set(r, 'uProg', p); set(r, 'uWidth', 2.3 + 1.5 * grow); set(dd, 'uProg', p); set(r, 'uAlpha', U.uDim.value); set(dd, 'uAlpha', U.uDim.value); }
    renderer.clear(); renderer.render(scene, dummy); (window as unknown as Record<string, unknown>).__mapstats = { calls: renderer.info.render.calls, tris: renderer.info.render.triangles, trains: count, z, tilt: v.t, scale };
  }
  function drop() { if (!chosen) return; for (const x of [chosen.route, chosen.dots]) { scene.remove(x); x.geometry.dispose(); (x.material as THREE.Material).dispose(); } chosen = null; pulse.visible = false; dimGoal = 0; dirty = true; }

  const api: MapView = {
    get ready() { return ready; },
    show() { if (visible) return; visible = true; host.style.display = ''; host.style.visibility = 'visible'; tPrev = performance.now(); lastReal = 0; dirty = true; if (loaded) host.style.opacity = '1'; },
    hide() { visible = false; host.style.opacity = '0'; setTimeout(() => { if (!visible) host.style.visibility = 'hidden'; }, 700); },
    update,
    async focusTrain(no) {
      wantNo = no; if (!loaded) return; const idx = byNo.get(no), stops = await store.stops(no); if (wantNo !== no || dead) return; const type = idx === undefined ? 'express' : trains[idx].type, path = buildPath(no, type, stops, net); drop();
      const l: number[] = [], k: number[] = []; for (let i = 0; i + 3 < path.xy.length; i += 2) { l.push(path.xy[i], path.xy[i + 1], path.xy[i + 2], path.xy[i + 3]); k.push(1, path.s[i / 2], path.s[i / 2 + 1]); }
      const route = add(new THREE.Mesh(lineGeo(l, k), lineMat({ uMode: 2, uColor: col(ACCENT), uColor2: new THREE.Vector3(0.92, 0.80, 0.60), uWidth: 2.6, uPad: 8, uGlow: 0.5 })), 30), hs = path.stops.filter((s) => s.halt);
      const dots = add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(Float32Array.from(hs.flatMap((s) => [s.x, s.y, 0])), 3)).setAttribute('aD', new THREE.BufferAttribute(Float32Array.from(hs.flatMap((s, i) => [-9, i === 0 || i === hs.length - 1 ? 8 : 5.4, 1, s.s])), 4)), mat(SH.DOT_VS, SH.DOT_FS, { uColor: { value: col(ACCENT) }, uColor2: { value: new THREE.Vector3(0.80, 0.72, 0.58) }, uAlpha: { value: 0 }, uProg: { value: 0 }, uRoute: { value: 1 } }, 'over')), 50);
      chosen = { no, idx: idx === undefined ? -2 : idx * RUNS, path, s: 0, x: path.xy[0], y: path.xy[1], live: false, route, dots }; following = false; dimGoal = 1; dirty = true; sample(o.now(), true); track(o.now(), 0); if (!slotOf.has(chosen.idx) && chosen.live) sample(o.now(), true); resize(); if (path.xy.length >= 4) cam.flyTo(pathView(path));
    },
    clear() { wantNo = null; if (!chosen) return; drop(); following = false; if (loaded && tg) sample(o.now(), true); },
    setInsets(i) { insetsManual = i; },
    follow() { if (!chosen?.live) return; const i = insets(), z = 6.4, k = 2 ** -z, t = 0.85; following = true; cam.flyTo({ x: chosen.x - ((i.left - i.right) / 2) * k, y: chosen.y + (((i.top - i.bottom) / 2) * k) / Math.cos(t), z, t }); },
    home() { following = false; cam.flyTo(homeView()); },
    setFilter(t) { filter = t ? new Set(t) : null; mTrain.uniforms.uMask.value = [...TYPES.map((x) => (!filter || filter.has(x) ? 1 : 0)), 1]; dirty = true; },
    flyTo(lat, lon, zoom = 3.4) { following = false; const i = insets(), k = 2 ** -zoom; cam.flyTo({ x: mx(lon) - ((i.left - i.right) / 2) * k, y: my(lat) + ((i.top - i.bottom) / 2) * k, z: zoom, t: 0.35 }); },
    running: () => count,
    dispose() { dead = true; cam.dispose(); scene.traverse((x) => { const q = x as THREE.Mesh; q.geometry?.dispose?.(); (q.material as THREE.Material | undefined)?.dispose?.(); }); if (tex) Object.values(tex).forEach((x) => { if (x instanceof THREE.Texture) x.dispose(); }); renderer.dispose(); host.remove(); },
  };
  const ready = load(() => api); ready.catch((e) => { console.error('[map]', e); o.bus.emit('toast', { text: 'The map could not be loaded.' }); });
  return api;
}
