/** 60 kg/m flat-bottom rail: extruded section, polished running band, brown web, dusty foot, headlight and sky streaks. */
import * as THREE from 'three';
import type { Ctx, RouteData, TrackFrame } from '../../core/contracts';
import { patchBaked } from '../../assets/bakedLight';
import { HEAD_GLSL, type StoneMaps, type TrackU, TUNNEL_LAMP } from './ballast';
import { bridgeAt, G, openSky, type Track, tunnelLamp } from './layout';
import type { Builder } from './util';

type P2 = [number, number];
const HALF: P2[] = [[0, 0], [0.0145, -0.0004], [0.0228, -0.0016], [0.0285, -0.0032], [0.0332, -0.0068], [0.0357, -0.0119], [0.0363, -0.022], [0.0369, -0.034], [0.035, -0.0374], [0.0175, -0.0439], [0.0106, -0.051], [0.0084, -0.07], [0.0083, -0.095], [0.0098, -0.125], [0.017, -0.14], [0.038, -0.1487], [0.073, -0.1596], [0.075, -0.163], [0.075, -0.172]];
/** Section points with split normals at hard corners: x lateral, y up, nx, ny; pairs of points form faces. */
export interface Section { p: { y: number; z: number; ny: number; nz: number }[]; segs: [number, number][] }
export function section(half: P2[]): Section {
  const ring: P2[] = [...half.slice().reverse().map(([y, z]) => [-y, z] as P2), ...half.slice(1)], n = ring.length, fn: P2[] = []; for (let i = 0; i < n - 1; i++) { const dy = ring[i + 1][0] - ring[i][0], dz = ring[i + 1][1] - ring[i][1], l = Math.hypot(dy, dz) || 1; fn.push([-dz / l, dy / l]); }
  const s: Section = { p: [], segs: [] }; for (let i = 0; i < n - 1; i++) { const nm = (k: number): P2 => { const a = fn[i], b = fn[k]; if (!b || a[0] * b[0] + a[1] * b[1] < 0.62) return a; const x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y); return [x / l, y / l]; }; const A = nm(i - 1), B = nm(i + 1); const k = s.p.length; s.p.push({ y: ring[i][0], z: ring[i][1], ny: A[0], nz: A[1] }, { y: ring[i + 1][0], z: ring[i + 1][1], ny: B[0], nz: B[1] }); s.segs.push([k, k + 1]); } return s;
}
export const SEC_HI = section(HALF), SEC_MID = section([0, 2, 4, 6, 8, 10, 12, 14, 16, 18].map((i) => HALF[i])), SEC_LOW = section([0, 4, 8, 11, 14, 17, 18].map((i) => HALF[i]));
/** Swap in the measured section from the track kit when it is there. */
export async function loadProfile(ctx: Ctx) { try { const j = await ctx.assets.json<{ points: P2[] }>('assets/rail_profile.json'); const h = j.points.slice(0, Math.floor(j.points.length / 2)).filter((p) => p[0] >= 0); if (h.length > 12) Object.assign(SEC_HI, section(h)); } catch { /* built-in section stays */ } }

const f = {} as TrackFrame;
/** Sweep one rail from a to b. off: lateral offset function of the rail centre; y lifts it. */
export function sweepRail(ctx: Ctx, B: Builder, o: { x: number; y: number; z: number }, sec: Section, a: number, b: number, step: number, sBase: number, off: (s: number) => number, y = 0, dull = 0) {
  const rows = Math.max(1, Math.ceil((b - a) / step)), base = B.count, m = sec.p.length;
  for (let i = 0; i <= rows; i++) { const s = a + ((b - a) * i) / rows; ctx.track.frameAt(s, f); const d = off(s), sky = openSky(ctx.route, s), lamp = Math.sqrt(tunnelLamp(ctx.route, s) / 4); for (const p of sec.p) { const dd = d + p.y; B.v(f.x + f.rx * dd - o.x, f.y + p.z + y - o.y, f.z + f.rz * dd - o.z, f.rx * p.ny, p.nz, f.rz * p.ny); B.a('aT', s - sBase, p.y, p.z, dull); const ao = p.z > -0.03 ? 1 : p.z > -0.14 ? 0.72 : 0.6; B.a('color', lamp, lamp * 0.86, lamp * 0.62, sky * ao); } }
  for (let i = 0; i < rows; i++) for (const [p, q] of sec.segs) { const A = base + i * m; B.quad(A + p, A + q, A + m + q, A + m + p); }
}
export function* railsForCell(ctx: Ctx, B: Builder, o: { x: number; y: number; z: number }, tr: Track[], a: number, b: number, sBase: number, lod: number): Generator<void> {
  const phone = ctx.quality.tier === 'low' || ctx.quality.tier === 'medium', sec = lod === 0 ? (phone ? SEC_MID : SEC_HI) : phone ? SEC_LOW : SEC_MID, step = lod === 0 ? (phone ? 4 : 2.4) : phone ? 12 : 6; const route: RouteData = ctx.route;
  for (const t of tr) { const s0 = Math.max(a, t.s0), s1 = Math.min(b, t.s1); if (s1 - s0 < 0.05) continue; for (const side of [-1, 1]) sweepRail(ctx, B, o, sec, s0, s1, t.lead ? Math.min(step, phone && lod ? 6 : 3) : step, sBase, (s) => t.d(s) + side * G.railD, t.lead ? -0.0012 * (t.id % 3 + 1) : 0); yield;
    // Guard rails over ballasted bridges (open decks bring their own) and check rails opposite each crossing nose.
    if (!t.lead) { for (let q = Math.floor(s0 / 48) * 48; q < s1; q += 48) { const br = bridgeAt(route, q + 24, 30); if (!br?.ballasted) continue; const g0 = Math.max(s0, q, br.s0 - 12), g1 = Math.min(s1, q + 48, br.s1 + 12); if (g1 > g0) for (const side of [-1, 1]) sweepRail(ctx, B, o, SEC_MID, g0, g1, step, sBase, (s) => t.d(s) + side * 0.62, -0.012, 1); } }
    else for (const end of [0, 1]) { const dir = Math.sign(t.dMain - t.dFrom); let c = 0; for (let q = 0; q < t.lead; q += 0.5) { const s = end ? t.s1 - q : t.s0 + q; if (Math.abs(t.d(s) - t.dFrom) > 2 * G.railD) { c = s; break; } } const g0 = Math.max(s0, c - 2.4), g1 = Math.min(s1, c + 2.4); if (g1 > g0 && lod === 0) { const fl = (s: number) => Math.max(0, Math.abs(s - c) - 1.6) * 0.05; sweepRail(ctx, B, o, SEC_MID, g0, g1, 0.8, sBase, (s) => t.dFrom - dir * (G.railD - 0.115 - fl(s)), 0.004, 1); sweepRail(ctx, B, o, SEC_MID, g0, g1, 0.8, sBase, (s) => t.d(s) + dir * (G.railD - 0.115 - fl(s)), 0.004, 1); } } }
}
export function railMaterial(ctx: Ctx, maps: StoneMaps, tu: TrackU): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 1, name: 'TRK_rail' });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { tNz: { value: maps.noise }, uWet: ctx.uniforms.uWet, ...tu });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aT; varying vec4 vT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvT = aT;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vT; uniform sampler2D tNz; uniform float uWet; uniform vec3 uHead; uniform vec3 uHeadDir; uniform float uHeadI; float gR, gM, gPol; vec3 gTan;`)
      .replace('#include <map_fragment>', /* glsl */`
      { vec3 N = normalize(vNormal); vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); float ux = dFdx(vT.x), uy = dFdy(vT.x); vec3 T = cross(dpy, N) * ux + cross(N, dpx) * uy; float det = dot(dpx, cross(dpy, N)); gTan = normalize(T * sign(det) + 1e-6);
        vec4 a = texture2D(tNz, vec2(vT.x / 3.0, vT.y * 5.0 + vT.z * 5.0)), b = texture2D(tNz, vec2(vT.x * 1.5, vT.y * 9.0 + vT.z * 9.0)), c = texture2D(tNz, vec2(vT.x / 48.0, 0.37)); vec4 st = texture2D(tNz, vec2(vT.x / 6.0, vT.y * 24.0));
        gPol = smoothstep(0.0325, 0.0255, abs(vT.y) + (a.x - 0.5) * 0.006) * step(-0.0062, vT.z) * (1.0 - vT.w * 0.85); float headSide = step(-0.036, vT.z) * (1.0 - gPol);
        vec3 rust = mix(vec3(0.115, 0.055, 0.032), vec3(0.24, 0.125, 0.07), b.x * 0.7 + a.y * 0.5); vec3 dust = vec3(0.30, 0.235, 0.165); float dk = smoothstep(-0.135, -0.165, vT.z) * 0.6 * (0.4 + a.z) + 0.14 * b.y; vec3 col = mix(rust, dust, clamp(dk, 0.0, 0.85));
        col = mix(col, vec3(0.16, 0.11, 0.085) * (0.7 + 0.6 * a.w), headSide * 0.8); vec3 steel = vec3(0.60, 0.585, 0.565) * (0.86 + 0.2 * st.x); float edge = smoothstep(0.016, 0.029, abs(vT.y)); steel = mix(steel, vec3(0.36, 0.32, 0.29), edge * 0.6);
        diffuseColor.rgb = mix(col, steel, gPol); gM = mix(0.25 * headSide, 1.0, gPol); gR = mix(mix(0.86, 0.6, headSide), 0.20 + 0.16 * st.y * st.y + 0.10 * c.x + edge * 0.14, gPol); gR = mix(gR, 0.12, uWet * gPol); diffuseColor.rgb *= mix(1.0, 0.62, uWet * (1.0 - gPol)); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gM;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{ reflectedLight.directDiffuse *= smoothstep(0.0, 0.25, vBaked.a); reflectedLight.directSpecular *= smoothstep(0.0, 0.25, vBaked.a); ${HEAD_GLSL.replace('RAIL', 'gPol')} }`);
  };
  patchBaked(m, ctx.uniforms, { baked: true, lamp: TUNNEL_LAMP }); m.customProgramCacheKey = () => 'trk-rail'; return m;
}
