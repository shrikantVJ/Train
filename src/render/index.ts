/**
 * The final image. Owner: render agent.
 *   scene (HDR) → occlusion → lens set-up → gather (shutter streak + depth of field) → glow → light shafts → one final pass.
 * Low tier runs scene → small glow → the same final pass, so colour never shifts between tiers.
 */
import * as THREE from 'three';
import type { CameraMode, Ctx, Quality, TrackFrame } from '../core/contracts'; import { clamp, damp, lerp, smooth } from '../core/rng';
import { VERT } from './shaders/common'; import { AO, AO_BLUR } from './shaders/ao'; import { DOWN, UP } from './shaders/bloom'; import { FOCUS, GATHER, PREP } from './shaders/lens'; import { SHAFTS_A, SHAFTS_B } from './shaders/shafts'; import { FINAL } from './shaders/final';
import { createGrade, gradeFor } from './grade'; import { Governor, GpuTimer } from './governor';

/** Switches for test pages and settings; every one defaults to on. */
export interface Effects { ao: boolean; bloom: boolean; dof: boolean; motion: boolean; shafts: boolean; grade: boolean; vignette: boolean; grain: boolean; dither: boolean; aa: boolean; rain: boolean; sharpen: boolean; /** automatic exposure, whole picture and local */ meter: boolean }
export interface RenderPipeline { render(ctx: Ctx): void; resize(w: number, h: number): void; setQuality(ctx: Ctx): void; dispose(): void; readonly fx: Effects; readonly governor: Governor }

type U = Record<string, THREE.IUniform>;
/** Blur diameter as a share of picture height per dioptre of focus error. Indoors stays close to deep focus. */
const APERTURE: Record<CameraMode, number> = { seat: 0.0026, door: 0.0026, cab: 0.002, platform: 0.022, trackside: 0.025, chase: 0.02, orbit: 0.02, drone: 0 };

class Pass {
  readonly mat: THREE.RawShaderMaterial; constructor(frag: string, readonly u: U, defines: Record<string, unknown> = {}, blend = false) { this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: frag, uniforms: u, defines, depthTest: false, depthWrite: false, toneMapped: false, transparent: blend, blending: blend ? THREE.NormalBlending : THREE.NoBlending }); if (blend) this.mat.premultipliedAlpha = false; }
}

export function createRenderPipeline(ctx: Ctx): RenderPipeline {
  const r = ctx.renderer, gl = r.getContext() as WebGL2RenderingContext, hdr = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')); gl.getExtension('OES_texture_float_linear');
  const saved = { cs: r.outputColorSpace, tm: r.toneMapping, ar: r.info.autoReset }; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false; if (hdr) r.outputColorSpace = THREE.LinearSRGBColorSpace; // same shader programs on and off screen
  const query = new URLSearchParams(location.search), dbg = gl.getExtension('WEBGL_debug_renderer_info'), software = /swiftshader|llvmpipe|software/i.test(dbg ? String(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)) : '');
  const governor = new Governor(ctx.bus, ctx.quality.tier, software, query.has('q')), perf = governor.perf; (window as never as Record<string, unknown>).__perf = perf; let timer = new GpuTimer(gl);
  const fx: Effects = { ao: true, bloom: true, dof: true, motion: true, shafts: true, grade: true, vignette: true, grain: true, dither: true, aa: true, rain: true, sharpen: true, meter: true }; (query.get('fxoff') ?? '').split(',').forEach((k) => { if (k in fx) fx[k as keyof Effects] = false; });

  // ---------- full-screen drawing ----------
  const tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))), quad = new THREE.Scene(), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); tri.frustumCulled = false; quad.add(tri); quad.matrixWorldAutoUpdate = false;
  const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); black.needsUpdate = true;
  const draw = (p: Pass, to: THREE.WebGLRenderTarget | null, name?: string) => { tri.material = p.mat; r.setRenderTarget(to); r.render(quad, flat); if (name) perf.passes.push(name); };
  const rt = (w: number, h: number, o: THREE.RenderTargetOptions = {}) => new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, ...o });

  // ---------- shared uniforms ----------
  const V = (n = 0) => ({ value: n }), T = () => ({ value: black as THREE.Texture | null }), v2 = () => ({ value: new THREE.Vector2() }), v3 = () => ({ value: new THREE.Vector3() }), v4 = () => ({ value: new THREE.Vector4() });
  const s = { proj: v4(), depth: v4(), full: v2(), tDepth: T(), tScene: T(), tAo: T(), exposure: V(1), aoAmount: V(0), light: v3(), aspect: V(1) };
  const ao = new Pass(AO, { tDepth: s.tDepth, uProj: s.proj, uDepth: s.depth, uFull: s.full, uInside: V() }, { SLICES: 2, STEPS: 4 }), aoBlur = new Pass(AO_BLUR, { tAo: T() });
  const focus = new Pass(FOCUS, { tDepth: s.tDepth, tPrev: T(), uBlend: V(1), uProj: s.proj, uDepth: s.depth });
  const lensU = { velGround: v3(), velTrain: v3(), pos: v3(), up: v3(), right: v3(), fwd: v3() };
  const prep = new Pass(PREP, { tScene: s.tScene, tDepth: s.tDepth, tFocus: T(), tAo: s.tAo, uProj: s.proj, uDepth: s.depth, uFull: s.full, uAperture: V(), uMaxCoc: V(), uAoAmount: s.aoAmount, uExposure: s.exposure, uProjMat: { value: new THREE.Matrix4() }, uVelGround: lensU.velGround, uVelTrain: lensU.velTrain, uTrkPos: lensU.pos, uTrkUp: lensU.up, uTrkRight: lensU.right, uTrkFwd: lensU.fwd, uTrkCurve: V(), uMaxVel: V() });
  const gather = new Pass(GATHER, { tColor: T(), tInfo: T(), uTexel: v2(), uMaxCoc: V() }, { VTAPS: 10, DTAPS: 24 });
  const downFirst = new Pass(DOWN, { tSrc: T(), uTexel: v2(), uExposure: s.exposure }, { FIRST: 1 }), down = new Pass(DOWN, { tSrc: T(), uTexel: v2(), uExposure: s.exposure }), up = new Pass(UP, { tSrc: T(), uTexel: v2(), uSpread: V(0.7) }, {}, true);
  const shA = new Pass(SHAFTS_A, { tDepth: s.tDepth, tBright: T(), uLight: s.light, uAspect: s.aspect, uExposure: s.exposure, uFrame: V(), uProj: s.proj, uDepth: s.depth }), shB = new Pass(SHAFTS_B, { tSrc: T(), uLight: s.light, uAspect: s.aspect });
  const final = new Pass(FINAL, { tScene: s.tScene, tLens: T(), tAo: s.tAo, tBloom: T(), tShafts: T(), tLocal: T(), uLocal: V(), tDepth: s.tDepth, uProj: s.proj, uDepth: s.depth, uFull: s.full, uOut: v2(), uExposure: s.exposure, uTrim: V(1), uBloom: V(), uShaft: V(), uAoAmount: s.aoAmount, uVignette: V(), uGrain: V(), uDither: V(1), uSharpen: V(), uRain: V(), uTime: V(), uAspect: s.aspect, uEdge: V(0.12), uFrame: { value: 0 }, uShaftColor: v3(), uWhite: v3(), uShadow: v3(), uHigh: v3(), uFloor: v3(), uLook: v2(), uDim: V(1) });
  const passes = [ao, aoBlur, focus, prep, gather, downFirst, down, up, shA, shB, final];

  // ---------- targets ----------
  let sceneT: THREE.WebGLRenderTarget | null = null, aoT: THREE.WebGLRenderTarget[] = [], prepT: THREE.WebGLRenderTarget | null = null, lensT: THREE.WebGLRenderTarget | null = null, bloomT: THREE.WebGLRenderTarget[] = [], shT: THREE.WebGLRenderTarget[] = [], focusT: THREE.WebGLRenderTarget[] = [], q: Quality = ctx.quality, focusCold = true, lost = false, frame = 0, needsDepth = false;
  const freeTargets = () => { [sceneT, prepT, lensT, ...aoT, ...bloomT, ...shT].forEach((t) => { t?.depthTexture?.dispose(); t?.dispose(); }); sceneT = prepT = lensT = null; aoT = []; bloomT = []; shT = []; };
  const out = new THREE.Vector2();
  function build() {
    freeTargets(); if (!hdr) return; r.getDrawingBufferSize(out); const w = Math.max(2, Math.round((out.x * governor.scale) / 2) * 2), h = Math.max(2, Math.round((out.y * governor.scale) / 2) * 2), hw = w / 2, hh = h / 2, P = q.post, low = q.tier === 'low', rev = !!r.state.buffers.depth.getReversed?.();
    needsDepth = P.ao || P.dof || P.motionBlur || !low; const samples = P.aa === 'smaa' ? (w * h < 3.2e6 ? 4 : 2) : 0;
    sceneT = rt(w, h, { depthBuffer: true, samples: Math.min(samples, r.capabilities.maxSamples) }); sceneT.texture.name = 'hdr'; if (needsDepth) { const d = new THREE.DepthTexture(w, h, rev ? THREE.FloatType : THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; sceneT.depthTexture = d; } sceneT.resolveDepthBuffer = needsDepth;
    if (P.ao) aoT = [0, 1].map(() => rt(hw, hh, { format: THREE.RGFormat })); if (P.dof || P.motionBlur) { prepT = rt(hw, hh, { count: 2 }); lensT = rt(hw, hh); if (!focusT.length) focusT = [0, 1].map(() => rt(1, 1, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })); }
    if (P.bloom) { let bw = low ? w >> 2 : hw, bh = low ? h >> 2 : hh; const n = low ? 5 : 7; for (let i = 0; i < n && Math.min(bw, bh) >= 4; i++) { bloomT.push(rt(bw, bh)); bw >>= 1; bh >>= 1; } } if (!low) shT = [0, 1].map(() => rt(w >> 2, h >> 2));
    s.full.value.set(w, h); s.aspect.value = w / h; perf.width = w; perf.height = h; focusCold = true;
    const d = final.mat.defines as Record<string, unknown>, want: Record<string, boolean> = { USE_FXAA: P.aa !== 'none', USE_SHARPEN: true, USE_AO: P.ao, USE_LENS: !!lensT, USE_BLOOM: P.bloom, USE_SHAFTS: !low, USE_RAIN: !low }; let dirty = false; for (const k in want) if (want[k] !== k in d) { dirty = true; if (want[k]) d[k] = 1; else delete d[k]; } if (dirty) final.mat.needsUpdate = true;
    const set = (p: Pass, k: string, on: unknown) => { const m = p.mat.defines as Record<string, unknown>; if (m[k] === on) return; if (on === undefined) delete m[k]; else m[k] = on; p.mat.needsUpdate = true; }; set(prep, 'USE_AO', P.ao ? 1 : undefined); set(gather, 'USE_DOF', P.dof ? 1 : undefined); const ul = q.tier === 'ultra'; set(ao, 'SLICES', ul ? 3 : 2); set(ao, 'STEPS', ul ? 5 : 4); set(gather, 'DTAPS', ul ? 36 : 24); set(gather, 'VTAPS', ul ? 14 : 10); (final.u.uEdge as { value: number }).value = samples ? 0.2 : 0.125;
  }

  // ---------- per-frame inputs ----------
  const grade = createGrade(), tf = {} as TrackFrame, camW = new THREE.Vector3(), prev = { x: 0, y: 0, z: 0, s: 0, ok: false }, tmp = new THREE.Vector3(), view = new THREE.Matrix4(), rot = new THREE.Matrix3(); let ride = 1, sinceNearest = 0, camS = ctx.visualS;
  /** How much of the train's motion the camera shares: 1 when riding, 0 when it watches from the ground. User orbiting and looking round never smears. */
  function motion(c: Ctx) {
    const cam = c.camera; cam.updateMatrixWorld(); camW.setFromMatrixPosition(cam.matrixWorld); view.copy(cam.matrixWorldInverse); rot.setFromMatrix4(view); const wx = camW.x + c.origin.x, wy = camW.y + c.origin.y, wz = camW.z + c.origin.z;
    if (sinceNearest-- <= 0) { camS = c.track.nearest(wx, wz, c.visualS, 1500).s; sinceNearest = 20; } else if (ride > 0.5) camS += c.visualS - prev.s;
    const f = c.track.frameAt(camS, tf), ds = c.visualS - prev.s, k = prev.ok && Math.abs(ds) > 1e-3 ? clamp(((wx - prev.x) * f.tx + (wz - prev.z) * f.tz) / ds, -0.2, 1.2) : ride; const inside = c.cameraInside || c.cameraMode === 'seat' || c.cameraMode === 'cab' || c.cameraMode === 'door'; ride = inside ? 1 : ride + (clamp(k, 0, 1) - ride) * damp(10, Math.max(c.dt, 0.001)); prev.x = wx; prev.y = wy; prev.z = wz; prev.s = c.visualS; prev.ok = true;
    const g = f.grade || 0; lensU.pos.value.set(f.x - c.origin.x, f.y - c.origin.y, f.z - c.origin.z).applyMatrix4(view); lensU.fwd.value.set(f.tx, g, f.tz).normalize().applyMatrix3(rot); lensU.right.value.set(f.rx, 0, f.rz).applyMatrix3(rot); lensU.up.value.crossVectors(lensU.right.value, lensU.fwd.value).normalize(); (prep.u.uTrkCurve as { value: number }).value = f.curvature;
    const shutter = 1 / 96, d = c.speed * shutter; lensU.velGround.value.copy(lensU.fwd.value).multiplyScalar(-d * ride); lensU.velTrain.value.copy(lensU.fwd.value).multiplyScalar(d * (1 - ride)); return d * Math.max(ride, 1 - ride);
  }
  /** Screen position and strength of the sun or moon. Returns 0 when it cannot matter. */
  function light(c: Ctx): number {
    const e = c.env, sun = e.sunDir.y > -0.03 && e.sunIntensity > 0.01, dir = sun ? e.sunDir : e.moonDir; if (e.inTunnel > 0.9 || (!sun && (e.moonDir.y < 0 || e.moonIntensity <= 0))) return 0;
    tmp.copy(dir).transformDirection(c.camera.matrixWorldInverse); if (tmp.z > -0.05) return 0; const p = c.camera.projectionMatrix.elements, x = (tmp.x * p[0]) / -tmp.z - p[8], y = (tmp.y * p[5]) / -tmp.z - p[9]; s.light.value.set(x * 0.5 + 0.5, y * 0.5 + 0.5, 0);
    const edge = 1 - smooth(1, 1.7, Math.max(Math.abs(x), Math.abs(y))), low = 1 - 0.6 * smooth(0.25, 0.8, dir.y), haze = 0.35 + 0.9 * clamp(e.haze, 0, 1), col = final.u.uShaftColor.value as THREE.Vector3; const k = (edge * low * haze * (1 - e.inTunnel) * (1 - 0.7 * clamp(e.cloud, 0, 1)) * (c.cameraInside ? 0.6 : 1)) / Math.max(e.exposure, 0.05);
    if (sun) col.set(e.sunColor.r, e.sunColor.g, e.sunColor.b).multiplyScalar(0.21 * smooth(0, 2, e.sunIntensity)); else col.set(0.62, 0.72, 0.95).multiplyScalar(0.09 * smooth(0, 0.1, e.moonIntensity)); return k;
  }

  // ---------- metering ----------
  /** The smallest glow level is a thumbnail of the picture: read it back without stalling a few times a second and trim exposure like a phone does. */
  const meter = { trim: 0, want: 0, wait: 0, busy: false, ok: true, buf: new Uint16Array(0) };
  function measure(c: Ctx) {
    const cut = c.dt === 0; meter.trim += (meter.want - meter.trim) * (cut ? 1 : damp(meter.want < meter.trim ? 2.2 : 1.1, Math.max(c.dt, 0.001))); const t = bloomT[bloomT.length - 1]; if (!meter.ok || meter.busy || !t || --meter.wait > 0) return; meter.wait = 9; meter.busy = true;
    const w = t.width, h = t.height, X = s.exposure.value, night = Math.max(clamp(c.env.night, 0, 1), c.env.inTunnel), inside = c.cameraInside; if (meter.buf.length !== w * h * 4) meter.buf = new Uint16Array(w * h * 4);
    r.readRenderTargetPixelsAsync(t, 0, 0, w, h, meter.buf).then(() => { let sum = 0, W = 0; const b = meter.buf, f = THREE.DataUtils.fromHalfFloat; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = (y * w + x) * 4, u = (x + 0.5) / w - 0.5, v = (y + 0.5) / h - 0.5, q = 1.3 - 2 * (u * u + v * v); sum += q * Math.log2(Math.max(0, f(b[k]) * 0.2126 + f(b[k + 1]) * 0.7152 + f(b[k + 2]) * 0.0722) * X + 0.004); W += q; }
      const m = sum / W; if (Number.isFinite(m)) meter.want = clamp((-2.05 - (inside ? 1.15 : 1.75) * night - m) * 0.6, -0.7, 0.85 - (inside ? 0.15 : 0.45) * night); (perf as unknown as Record<string, number>).meter = +m.toFixed(2); }).catch(() => { meter.ok = false; meter.want = 0; }).finally(() => { meter.busy = false; });
  }
  function render(c: Ctx) {
    if (lost) return; const now = performance.now(); if (governor.frame(now)) build(); perf.passes.length = 0; r.info.reset(); frame = (frame + 1) % 65536; timer.begin(); s.exposure.value = Math.max(1e-3, c.env.exposure);
    if (!sceneT) { r.toneMapping = THREE.AgXToneMapping; r.toneMappingExposure = c.env.exposure; r.setRenderTarget(null); r.render(c.scene, c.camera); timer.end(); return; } // no float targets on this device
    r.setRenderTarget(sceneT); r.render(c.scene, c.camera); perf.passes.push('scene'); const P = q.post, u = final.u, fw = perf.width, fh = perf.height, inside = c.cameraInside || c.env.inTunnel > 0.5;
    const cp = c.camera.projectionMatrix.elements, rev = !!r.state.buffers.depth.getReversed?.(); s.proj.value.set(cp[0], cp[5], cp[8], cp[9]); s.depth.value.set(cp[10], cp[14], rev ? 1 : 0, c.camera.far); s.tScene.value = sceneT.texture; s.tDepth.value = sceneT.depthTexture ?? black;
    // occlusion
    const useAo = P.ao && fx.ao; s.aoAmount.value = useAo ? (c.cameraInside ? 0.62 : 0.78) : 0; if (useAo) { ao.u.uInside.value = c.cameraInside ? 1 : 0; draw(ao, aoT[0], 'ao'); aoBlur.u.tAo.value = aoT[0].texture; draw(aoBlur, aoT[1], 'ao blur'); s.tAo.value = aoT[1].texture; } else s.tAo.value = black;
    // shutter and lens
    u.tLens.value = black;
    if (prepT && lensT) {
      const move = motion(c), ap = P.dof && fx.dof ? APERTURE[c.cameraMode] ?? 0 : 0, mb = P.motionBlur && fx.motion && move > 0.004;
      if (mb || ap > 0) {
        if (ap > 0) { focusT.reverse(); focus.u.tPrev.value = focusT[1].texture; focus.u.uBlend.value = focusCold ? 1 : damp(5, Math.max(c.dt, 0.001)); focusCold = false; draw(focus, focusT[0], 'focus'); prep.u.tFocus.value = focusT[0].texture; } else prep.u.tFocus.value = black;
        if (!mb) { lensU.velGround.value.set(0, 0, 0); lensU.velTrain.value.set(0, 0, 0); } const maxC = ap > 0 ? clamp(fh * 0.5 * 0.0105, 1, 9) : 0; prep.u.uAperture.value = ap * fh * 0.25; prep.u.uMaxCoc.value = maxC; prep.u.uMaxVel.value = fh * 0.5 * 0.055; (prep.u.uProjMat.value as THREE.Matrix4).copy(c.camera.projectionMatrix); draw(prep, prepT, 'lens prep');
        gather.u.tColor.value = prepT.textures[0]; gather.u.tInfo.value = prepT.textures[1]; (gather.u.uTexel.value as THREE.Vector2).set(2 / fw, 2 / fh); gather.u.uMaxCoc.value = maxC; draw(gather, lensT, 'lens'); u.tLens.value = lensT.texture;
      }
    }
    // glow
    const g = fx.grade ? gradeFor(c.env, grade) : null, useBloom = bloomT.length > 1 && fx.bloom;
    if (useBloom) {
      let src: THREE.Texture = sceneT.texture, sw = fw, sh = fh; bloomT.forEach((t, i) => { const p = i ? down : downFirst; p.u.tSrc.value = src; const k = i === 0 && q.tier === 'low' ? 1.6 : 1; (p.u.uTexel.value as THREE.Vector2).set(k / sw, k / sh); draw(p, t); src = t.texture; sw = t.width; sh = t.height; }); r.autoClear = false;
      for (let i = bloomT.length - 1; i > 0; i--) { up.u.tSrc.value = bloomT[i].texture; (up.u.uTexel.value as THREE.Vector2).set(1 / bloomT[i].width, 1 / bloomT[i].height); up.u.uSpread.value = i > 4 ? 0.6 : 0.7 + 0.1 * clamp(c.env.night, 0, 1); draw(up, bloomT[i - 1]); } r.autoClear = true; perf.passes.push('bloom'); u.tBloom.value = bloomT[0].texture; u.tLocal.value = bloomT[Math.min(q.tier === 'low' ? 2 : 3, bloomT.length - 1)].texture; if (fx.meter) measure(c); else meter.trim = 0;
    } else u.tBloom.value = black;
    // shafts
    const sk = shT.length && fx.shafts ? light(c) : 0; if (sk > 0.01) { shA.u.tBright.value = useBloom ? bloomT[Math.min(2, bloomT.length - 1)].texture : sceneT.texture; draw(shA, shT[0]); shB.u.tSrc.value = shT[0].texture; draw(shB, shT[1], 'shafts'); u.tShafts.value = shT[1].texture; } else u.tShafts.value = black; u.uShaft.value = sk;
    // final
    if (useBloom && fx.meter) { { const n = clamp(c.env.night, 0, 1); u.uLocal.value = lerp(0.18, 0.12, n) + (c.cameraInside ? 0 : 0.5 * n * (1 - n)); } final.u.uTrim.value = Math.pow(2, meter.trim); } else { u.uLocal.value = 0; final.u.uTrim.value = 1; }
    u.uBloom.value = useBloom ? g?.bloom ?? 0.05 : 0; u.uVignette.value = fx.vignette ? g?.vignette ?? 0.3 : 0; u.uGrain.value = P.grain && fx.grain ? g?.grain ?? 0.03 : 0; u.uDither.value = fx.dither ? 1 : 0; u.uSharpen.value = fx.sharpen ? (governor.scale < 0.97 ? 0.14 : q.tier === 'low' ? 0.04 : 0.06) : 0; u.uRain.value = fx.rain && !inside ? smooth(0.05, 0.8, c.env.rain) : 0; u.uTime.value = c.time % 3600; u.uFrame.value = frame; (u.uEdge as { value: number }).value = !fx.aa ? 1e3 : sceneT.samples ? 0.2 : 0.125;
    u.uDim.value = 1 - (inside ? 0.34 : 0.42) * smooth(0.3, 1, c.env.night);
    if (g) { (u.uWhite.value as THREE.Vector3).copy(g.white); (u.uShadow.value as THREE.Vector3).copy(g.shadow); (u.uHigh.value as THREE.Vector3).copy(g.high); (u.uFloor.value as THREE.Vector3).copy(g.floor); (u.uLook.value as THREE.Vector2).set(g.contrast, g.saturation); } else { (u.uWhite.value as THREE.Vector3).set(1, 1, 1); (u.uShadow.value as THREE.Vector3).set(0, 0, 0); (u.uHigh.value as THREE.Vector3).set(0, 0, 0); (u.uFloor.value as THREE.Vector3).set(0, 0, 0); (u.uLook.value as THREE.Vector2).set(1, 1); }
    draw(final, null, 'final'); timer.end(); perf.gpuMs = +timer.ms.toFixed(2); perf.calls = r.info.render.calls; perf.tris = r.info.render.triangles; const t0 = document.timeline?.currentTime as number | null; const cpu = t0 ? performance.now() - t0 : 0; if (cpu > 0 && cpu < 250) perf.cpuMs = +(perf.cpuMs + (cpu - perf.cpuMs) * 0.1).toFixed(2);
  }

  // ---------- context loss, resize, tiers ----------
  const canvas = r.domElement, onLost = () => { lost = true; freeTargets(); focusT.forEach((t) => t.dispose()); focusT = []; }, onBack = () => { lost = false; r.toneMapping = THREE.NoToneMapping; gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear'); timer = new GpuTimer(gl); black.needsUpdate = true; build(); governor.pause(4); };
  canvas.addEventListener('webglcontextlost', onLost); canvas.addEventListener('webglcontextrestored', onBack); const offLoad = ctx.bus.on('loading', () => governor.pause(2)), offCam = ctx.bus.on('camera', () => { focusCold = true; prev.ok = false; sinceNearest = 0; governor.pause(1); }); const onVis = () => governor.pause(2); document.addEventListener('visibilitychange', onVis);
  return {
    fx, governor, render, resize(w, h) { r.setSize(w, h); if (!lost) build(); governor.pause(2); }, setQuality(c) { q = c.quality; governor.reset(q.tier); prev.ok = false; if (!lost) build(); },
    dispose() { canvas.removeEventListener('webglcontextlost', onLost); canvas.removeEventListener('webglcontextrestored', onBack); document.removeEventListener('visibilitychange', onVis); offLoad(); offCam(); freeTargets(); focusT.forEach((t) => t.dispose()); passes.forEach((p) => p.mat.dispose()); tri.geometry.dispose(); black.dispose(); r.setRenderTarget(null); r.outputColorSpace = saved.cs; r.toneMapping = saved.tm; r.info.autoReset = saved.ar; },
  };
}
