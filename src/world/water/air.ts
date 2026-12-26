/**
 * Things in the air, one draw call each and only while they show: rain, low mist and evening smoke haze over fields, cooking and stubble
 * smoke, fireflies and lamp moths. Everything moves in the vertex shader. Where they appear is artistic; when follows hour, biome and weather.
 */
import { stopS } from '../../core/stations';
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { clamp, hash2, lerp, smooth } from '../../core/rng';
import { BIOMES } from '../biomes';
import { ATMO, FOG_GLSL } from '../sky/fog';
import { fieldMaskAt, landAt } from '../terrain';

/** Winter fog country: the northern plain, the Bengal fields and the floor of the Kashmir valley keep their ground fog well into the morning. */
const FOG: Record<string, number> = { punjab_plain: 1, gangetic: 0.9, bengal_delta: 0.7, kashmir_valley: 0.75, sal_upland: 0.4, rajputana: 0.35 };

export interface Air { update(c: Ctx): void; setQuality(c: Ctx): void; dispose(): void }
const N = { low: [500, 22, 3, 60], medium: [1100, 40, 5, 130], high: [2200, 64, 7, 220], ultra: [3600, 90, 9, 320] } as const;
const PUFFS = 22, MIST_R = 620, MOTH_R = 70;
const PREMUL = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } as const;
const OUT = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>';

function instanced(n: number, attrs: Record<string, number>, mat: THREE.ShaderMaterial, name: string) {
  const g = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(2, 2); g.index = pl.index; g.setAttribute('position', pl.attributes.position); const a: Record<string, THREE.InstancedBufferAttribute> = {}; for (const k in attrs) { a[k] = new THREE.InstancedBufferAttribute(new Float32Array(n * attrs[k]), attrs[k]); g.setAttribute(k, a[k]); }
  g.instanceCount = n; const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.visible = false; m.name = 'air-' + name; return { m, a, g };
}

export function createAir(c: Ctx, noise: THREE.Texture): Air {
  const time = c.uniforms.uTime, wind = c.uniforms.uWind, uE = { value: new THREE.Color() }, uBase = { value: new THREE.Vector3() }, atmo = { value: ATMO }, tN = { value: noise }, M = Math.max; let nr = 0, built: { m: THREE.Mesh; g: THREE.BufferGeometry }[] = [], frame = 0;

  // ---- rain: a box of streaks carried with the camera but fixed to the world, so the train runs through it. Nothing falls inside the coach.
  const rainM = new THREE.ShaderMaterial({ ...PREMUL, uniforms: { uTime: time, uE, uCam: { value: new THREE.Vector3() }, uVel: { value: new THREE.Vector3() }, uRel: { value: new THREE.Vector3() }, uLine: { value: new THREE.Vector4() }, uTop: { value: 0 }, uAmt: { value: 0 } },
    vertexShader: `attribute vec4 aS; uniform float uTime, uTop, uAmt; uniform vec3 uCam, uVel, uRel; uniform vec4 uLine; varying float vA; varying vec2 vP; const vec3 B = vec3( 26.0, 15.0, 26.0 );
      void main(){ vec3 p = mod( aS.xyz * B + uVel + vec3( 0.0, -uTime * 0.9 * aS.w, 0.0 ) - uCam, B ) - B * 0.5; vec3 w = p + cameraPosition; float d = length( p ); vec3 dir = normalize( uRel ), side = normalize( cross( dir, p / d ) ); float len = 0.012 * length( uRel ) + 0.05, wd = 0.0016 + d * 0.0009; w += dir * position.y * len + side * position.x * wd;
        float lat = dot( w.xz - uLine.xy, uLine.zw ); float in_ = step( abs( lat ), 1.75 ) * step( w.y, uTop ); vA = step( aS.w, uAmt ) * ( 1.0 - in_ ) * smoothstep( 13.0, 7.0, d ) * smoothstep( 0.5, 1.4, d ); vP = position.xy; gl_Position = vA > 0.0 ? projectionMatrix * viewMatrix * vec4( w, 1.0 ) : vec4( 2.0, 2.0, 2.0, 1.0 ); }`,
    fragmentShader: `uniform vec3 uE; varying float vA; varying vec2 vP; void main(){ float a = vA * 0.30 * ( 1.0 - vP.x * vP.x ) * ( 1.0 - vP.y * vP.y ); gl_FragColor = vec4( uE * 1.15 * a, a * 0.55 ); ${OUT} }` });

  // ---- mist: wide soft cards standing on the fields, denser near water at dawn; in the evening the same cards are thin blue cooking smoke
  const mistM = new THREE.ShaderMaterial({ ...PREMUL, uniforms: { uTime: time, uWind: wind, uE, uBase, uAtmo: atmo, tN, uAmt: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uH: { value: 1 } },
    vertexShader: `attribute vec4 aP; attribute vec2 aQ; uniform vec3 uBase; uniform float uTime, uH; uniform vec2 uWind; varying vec2 vUv; varying vec3 vR; varying float vA, vS;
      void main(){ vec3 c = aP.xyz + uBase; c.xz += uWind * ( mod( uTime * 0.12 + aQ.y * 40.0, 40.0 ) - 20.0 ); vec3 r = c - cameraPosition; float d = length( r.xz ); vec2 s = vec2( -r.z, r.x ) / max( d, 1.0 ); vec3 w = c; w.xz += s * position.x * aP.w; w.y += ( position.y * 0.5 + 0.42 ) * aQ.x * uH; vR = w - cameraPosition; vUv = position.xy; vS = aQ.y; float life = mod( uTime * 0.12 + aQ.y * 40.0, 40.0 ) / 40.0; vA = smoothstep( 30.0, 95.0, d ) * smoothstep( ${MIST_R}.0, ${(MIST_R * 0.6).toFixed(1)}, d ) * smoothstep( 0.0, 0.15, life ) * smoothstep( 1.0, 0.85, life ); gl_Position = projectionMatrix * viewMatrix * vec4( w, 1.0 ); }`,
    fragmentShader: `${FOG_GLSL} uniform sampler2D tN; uniform vec3 uE, uTint; uniform float uAmt, uTime; varying vec2 vUv; varying vec3 vR; varying float vA, vS;
      void main(){ vec2 q = vec2( vUv.x * 0.55 + vS * 7.0, vUv.y * 0.12 + vS * 3.0 ); float n = texture2D( tN, q * 0.5 + uTime * 0.0012 ).r * 0.65 + texture2D( tN, q * 1.7 - uTime * 0.002 ).g * 0.35; float y = vUv.y * 0.5 + 0.5, sh = ( 1.0 - pow( abs( vUv.x ), 2.5 ) ) * smoothstep( 0.0, 0.22, y ) * pow( 1.0 - y, 1.3 ); float a = clamp( sh * vA * uAmt * smoothstep( 0.22, 0.75, n ) * 1.5, 0.0, 0.8 ); if ( a < 0.003 ) discard; vec3 c = uE * uTint; if ( uAtmo[1].w > 0.0 ) c = kApplyFog( mix( c, kHorizon( normalize( vR ) ), 0.45 ), vR ); gl_FragColor = vec4( c * a, a ); ${OUT} }` });

  // ---- smoke columns: rise, meet the still evening layer, then lie down along the wind
  const smokeM = new THREE.ShaderMaterial({ ...PREMUL, uniforms: { uTime: time, uWind: wind, uE, uBase, uAtmo: atmo, tN, uAmt: { value: 0 } },
    vertexShader: `attribute vec4 aP; attribute vec3 aQ; uniform vec3 uBase; uniform float uTime; uniform vec2 uWind; varying vec2 vUv; varying vec3 vR; varying float vA, vS, vL;
      void main(){ float life = fract( aQ.x + uTime * 0.022 ), up = aP.w * ( 1.0 - exp( -life * 3.6 ) ); vec3 c = aP.xyz + uBase; c.y += up; float wv = life * life * 46.0; c.xz += uWind * wv * 0.34 + vec2( sin( aQ.y * 40.0 + life * 7.0 ), cos( aQ.y * 23.0 + life * 5.0 ) ) * life * 2.6; float sz = aQ.z * ( 0.35 + 7.5 * life ); vec3 r = normalize( c - cameraPosition ), s = normalize( vec3( -r.z, 0.0, r.x ) ), u = cross( s, r ); if ( u.y < 0.0 ) u = -u; vec3 w = c + ( s * position.x * ( 1.0 + life ) + u * position.y ) * sz; vR = w - cameraPosition; vUv = position.xy; vS = aQ.y; vL = life; vA = smoothstep( 0.0, 0.05, life ) * pow( 1.0 - life, 1.4 ) * smoothstep( 12.0, 30.0, length( vR ) ); gl_Position = projectionMatrix * viewMatrix * vec4( w, 1.0 ); }`,
    fragmentShader: `${FOG_GLSL} uniform sampler2D tN; uniform vec3 uE; uniform float uAmt; varying vec2 vUv; varying vec3 vR; varying float vA, vS, vL;
      void main(){ float r = length( vUv ); float n = texture2D( tN, vUv * 0.16 + vS * 5.0 + vL * 0.12 ).r * 0.6 + texture2D( tN, vUv * 0.45 + vS * 9.0 - vL * 0.2 ).g * 0.4; float a = vA * uAmt * smoothstep( 1.0, 0.1, r + ( n - 0.5 ) * 0.9 ) * 0.42; if ( a < 0.003 ) discard; vec3 c = uE * vec3( 0.60, 0.62, 0.66 ) * ( 0.85 + 0.35 * vUv.y ); if ( uAtmo[1].w > 0.0 ) c = kApplyFog( c, vR ); gl_FragColor = vec4( c * a, a ); ${OUT} }` });

  // ---- fireflies over wet ground, or moths round the platform lamps when standing in a station
  const flyM = new THREE.ShaderMaterial({ ...PREMUL, uniforms: { uTime: time, uBase, uAmt: { value: 0 }, uMoth: { value: 0 } },
    vertexShader: `attribute vec4 aP; attribute float aK; uniform vec3 uBase; uniform float uTime, uAmt, uMoth; varying vec2 vUv; varying float vA; void main(){ float t = uTime * mix( 0.35, 2.6, uMoth ) + aP.w * 60.0; vec3 o = vec3( sin( t * 1.3 ) + 0.6 * sin( t * 2.7 + 1.0 ), 0.5 * sin( t * 1.9 + 2.0 ), cos( t * 1.1 ) + 0.6 * sin( t * 3.1 ) ) * mix( 0.8, 0.32, uMoth ); vec3 w = aP.xyz + uBase + o, r = w - cameraPosition; float d = length( r ); float bl = smoothstep( 0.55, 1.0, sin( uTime * ( 1.6 + aP.w ) + aP.w * 80.0 ) ); vA = step( aK, uAmt ) * mix( bl, 0.5 + 0.5 * abs( sin( t * 17.0 ) ), uMoth ) * smoothstep( 80.0, 40.0, d ) * smoothstep( 1.0, 3.0, d ); float sz = mix( 0.045, 0.012, uMoth ) + d * 0.0011; vUv = position.xy; vec4 v = viewMatrix * vec4( w, 1.0 ); v.xy += position.xy * sz; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform float uMoth; varying vec2 vUv; varying float vA; void main(){ float g = exp( -dot( vUv, vUv ) * 5.0 ) * vA; gl_FragColor = vec4( mix( vec3( 0.55, 0.9, 0.16 ) * 1.6, vec3( 0.8, 0.72, 0.55 ) * 0.7, uMoth ) * g, 0.0 ); ${OUT} }` });

  let rain: ReturnType<typeof instanced>, mist: typeof rain, smoke: typeof rain, fly: typeof rain, plumes = 5, at = { x: 1e12, z: 0, y: 0 }, moth = -1, mothNext = -1, job: Generator<void> | null = null; const fall = new THREE.Vector3();
  function build(ctx: Ctx) {
    for (const b of built) { b.m.removeFromParent(); b.g.dispose(); } const q = N[ctx.quality.tier]; nr = q[0]; plumes = q[2]; at.x = 1e12; moth = -1; job = null;
    rain = instanced(q[0], { aS: 4 }, rainM, 'rain'); for (let i = 0; i < q[0]; i++) rain.a.aS.setXYZW(i, hash2(i, 1), hash2(i, 2), hash2(i, 3), hash2(i, 4));
    mist = instanced(q[1], { aP: 4, aQ: 2 }, mistM, 'mist'); smoke = instanced(q[2] * PUFFS, { aP: 4, aQ: 3 }, smokeM, 'smoke'); fly = instanced(q[3], { aP: 4, aK: 1 }, flyM, 'insects'); built = [rain, mist, smoke, fly]; mist.m.renderOrder = 6; smoke.m.renderOrder = 7; rain.m.renderOrder = 20; for (const b of built) ctx.scene.add(b.m);
  }
  /** Re-seat everything around the camera. Same cell, same place, whatever the direction of travel. */
  function* seat(ctx: Ctx, x: number, z: number): Generator<void> {
    const next = { x, y: ctx.track.frameAt(ctx.visualS).y, z }, mp = new Float32Array(mist.a.aP.array.length), mq = new Float32Array(mist.a.aQ.array.length), sp = new Float32Array(smoke.a.aP.array.length), sq = new Float32Array(smoke.a.aQ.array.length); const s = ctx.visualS, R = MIST_R; let k = 0, n = mist.g.instanceCount as number; n = mist.a.aP.count; const C = (R * 2) / Math.sqrt(n), i0 = Math.floor((x - R) / C), j0 = Math.floor((z - R) / C), m = Math.floor(Math.sqrt(n));
    for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const a = i0 + i + 1, b = j0 + j + 1, px = (a + hash2(a, b)) * C, pz = (b + hash2(b, a + 7)) * C, h = hash2(a * 3, b * 5), near = Math.abs(ctx.track.nearest(px, pz, s, 900).d); mp.set([px - x, near < 26 ? -999 : ctx.terrain.heightAt(px, pz, s) - next.y, pz - z, 55 + 75 * h], k * 4); mq.set([3 + 4.5 * hash2(a, b + 3), h], k * 2); k++; if (k % 2 === 0) yield; }
    // smoke: one fire per 480 m of line and side at most, on or beside fields
    let p = 0; const q = { x: 0, y: 0, z: 0 }, B = 480, c0 = Math.round(s / B); for (let o = 0; o < 14 && p < plumes; o++) { const cell = c0 + (o % 2 ? (o + 1) / 2 : -o / 2), side = hash2(cell, 91) > 0.5 ? 1 : -1; if (hash2(cell, 17) < 0.35) continue; ctx.track.at(clamp((cell + hash2(cell, 5)) * B, 0, ctx.track.length), side * (90 + 420 * hash2(cell, 6) ** 1.4), 0, q); if (fieldMaskAt(q.x, q.z, s) < 0.05 && hash2(cell, 8) < 0.6) continue; const y = ctx.terrain.heightAt(q.x, q.z, s) + 0.3, top = 7 + 13 * hash2(cell, 12), sz = 0.5 + 0.55 * hash2(cell, 13); for (let i = 0; i < PUFFS; i++) { sp.set([q.x - x, y - next.y, q.z - z, top], (p * PUFFS + i) * 4); sq.set([(i + hash2(i, cell)) / PUFFS, hash2(i, cell + 50), sz], (p * PUFFS + i) * 3); } p++; yield; }
    const fl = yield* flies(ctx, x, z, next.y); at = next; mist.g.instanceCount = k; smoke.g.instanceCount = p * PUFFS; (mist.a.aP.array as Float32Array).set(mp); (mist.a.aQ.array as Float32Array).set(mq); (smoke.a.aP.array as Float32Array).set(sp); (smoke.a.aQ.array as Float32Array).set(sq); (fly.a.aP.array as Float32Array).set(fl); moth = mothNext;
    for (const u of [mist.a.aP, mist.a.aQ, smoke.a.aP, smoke.a.aQ, fly.a.aP, fly.a.aK]) u.needsUpdate = true;
  }
  function* flies(ctx: Ctx, x: number, z: number, y0: number): Generator<void, Float32Array> {
    const s = ctx.visualS, q = { x: 0, y: 0, z: 0 }, st = ctx.route.stops.find((v) => Math.abs(stopS(ctx.route, v) - s) < 320), L = st ? ctx.route.stations[st.code] : undefined; mothNext = L ? 1 : 0; const n = fly.a.aP.count, o = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { const h = hash2(i, 61), g = hash2(i, 62), e = hash2(i, 63); if (L) { const lamp = Math.floor(i / 9); ctx.track.at(clamp(Math.round(s / 20) * 20 + (lamp % 2 ? 1 : -1) * Math.ceil(lamp / 2) * 20, 0, ctx.track.length), L.ourSide * 5.4 + (h - 0.5) * 1.2, 3.9 + g * 1.2, q); o.set([q.x - x, q.y - y0, q.z - z, e], i * 4); } else { const cl = hash2(i >> 3, Math.round(s / 60)); ctx.track.at(clamp(s + (cl * 2 - 1) * MOTH_R + (h - 0.5) * 14, 0, ctx.track.length), (g > 0.5 ? 1 : -1) * (13 + 34 * hash2(i >> 3, 71) + 6 * e), 0, q); o.set([q.x - x, ctx.terrain.heightAt(q.x, q.z, s) - y0 + 0.6 + 2.6 * e, q.z - z, e], i * 4); } fly.a.aK.setX(i, (i + 0.5) / n); if (i % 6 === 5) yield; } return o;
  }
  build(c);
  return {
    update(ctx) {
      const e = ctx.env, o = ctx.origin, cam = ctx.camera.position, b = landAt(ctx.visualS, ctx.track), cold = lerp(FOG[b.a] ?? 0, FOG[b.b] ?? 0, b.mix), A = BIOMES[b.a], B = BIOMES[b.b], water = lerp(A.water, B.water, b.mix), field = lerp(A.field.share, B.field.share, b.mix), H = e.hourLocal, out = e.inTunnel < 0.5, f = ctx.track.frameAt(ctx.visualS); frame++;
      const key = e.sunIntensity > 0.0008 ? e.sunIntensity : 0; uE.value.setRGB(e.ambient.r + e.sunColor.r * key * 0.09 + e.moonIntensity * 0.06, e.ambient.g + e.sunColor.g * key * 0.09 + e.moonIntensity * 0.075, e.ambient.b + e.sunColor.b * key * 0.09 + e.moonIntensity * 0.095);
      const dawn = smooth(3.2, 5.6, H) * (1 - smooth(7.6 + 1.8 * cold, 9.3 + 2 * cold, H)), eve = smooth(17.1, 18.4, H) * (1 - smooth(21, 23.5, H)), damp = clamp(0.25 + water * 1.3, 0, 1) * smooth(0.05, 0.4, field + water * 0.4), am = out ? M(dawn * M(0.75 * damp, 0.95 * cold), eve * 0.3 * smooth(0.05, 0.5, field)) : 0; mistM.uniforms.uAmt.value = am; mistM.uniforms.uH.value = dawn > 0.05 ? 1 : 0.8; (mistM.uniforms.uTint.value as THREE.Color).setRGB(lerp(0.8, 1.02, dawn), lerp(0.86, 1.02, dawn), 1); mist.m.visible = am > 0.02;
      const cook = M(eve, smooth(5.8, 6.8, H) * (1 - smooth(8.6, 10, H))), sm = out ? M(cook, 0.45 * smooth(10, 11, H) * (1 - smooth(16.6, 17.4, H))) * smooth(0.05, 0.4, field) * (1 - e.rain) : 0; smokeM.uniforms.uAmt.value = sm; smoke.m.visible = sm > 0.02 && smoke.g.instanceCount > 0;
      const night = smooth(0.75, 1, e.night), fl = out ? night * (moth === 1 ? 0.9 * e.lamps : smooth(0.12, 0.4, water) * 0.55) * (1 - M(e.rain, smooth(23, 24, H))) : 0; flyM.uniforms.uAmt.value = fl; flyM.uniforms.uMoth.value = M(0, moth); fly.m.visible = fl > 0.03;
      const x = cam.x + o.x, z = cam.z + o.z, far = Math.hypot(x - at.x, z - at.z); if ((mist.m.visible || smoke.m.visible || fly.m.visible) && (far > 45 || (moth === 1) !== !!ctx.route.stops.some((v) => Math.abs(stopS(ctx.route, v) - ctx.visualS) < 320))) { if (!job && (far > 90 || frame % 40 === 0 || moth < 0)) job = seat(ctx, x, z); } if (job) { const cut = far > 2000, end = performance.now() + 0.6; do if (job.next().done) { job = null; break; } while (cut || performance.now() < end); } uBase.value.set(at.x - o.x, at.y - o.y, at.z - o.z);
      rain.m.visible = e.rain > 0.02 && out; if (rain.m.visible) { const U = rainM.uniforms, w = (v: number, k: number) => ((v % k) + k) % k; (U.uCam.value as THREE.Vector3).set(w(x, 26), w(cam.y + o.y, 15), w(z, 26)); const V = fall.set(e.wind.x * 0.6, -8.2, e.wind.y * 0.6), O = (U.uVel.value as THREE.Vector3).addScaledVector(V, ctx.dt); O.set(O.x % 26, O.y % 15, O.z % 26); const ride = ctx.cameraMode === 'trackside' || ctx.cameraMode === 'platform' ? 0 : ctx.speed; (U.uRel.value as THREE.Vector3).set(V.x - f.tx * ride, V.y, V.z - f.tz * ride); (U.uLine.value as THREE.Vector4).set(f.x - o.x, f.z - o.z, f.rx, f.rz); U.uTop.value = f.y - o.y + 4.1; U.uAmt.value = clamp(e.rain * 1.2, 0, 1); rain.g.instanceCount = nr; }
    },
    setQuality: build,
    dispose() { for (const b of built) b.g.dispose(); [rainM, mistM, smokeM, flyM].forEach((m) => m.dispose()); },
  };
}
