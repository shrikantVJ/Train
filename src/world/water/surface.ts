/** The one water material. Premultiplied alpha: mirror + murk over whatever bed the terrain drew underneath. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { FOG_GLSL, ATMO } from '../sky/fog';

export type WaterMaterial = THREE.ShaderMaterial & { u: ReturnType<typeof uniforms> };
/** World positions are folded to this many metres before they reach the shader; every pattern repeats inside it, so moving the origin never shows. */
export const WRAP = 960;
const uniforms = (time: { value: number }) => ({ uTime: time, uAtmo: { value: ATMO }, tWave: { value: null as THREE.Texture | null }, tNoise: { value: null as THREE.Texture | null }, tEnv: { value: null as THREE.Texture | null }, tMirror: { value: null as THREE.Texture | null }, uMirror: { value: new THREE.Matrix4() }, uMirrorOn: { value: 0 }, uMirrorY: { value: 0 },
  uShift: { value: new THREE.Vector2() }, uWindV: { value: new THREE.Vector2(3, 1) }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) }, uKeyCol: { value: new THREE.Color() }, uAmb: { value: new THREE.Color() }, uRain: { value: 0 }, uDrift: { value: new THREE.Vector2() }, uBankCol: { value: new THREE.Color('#2c3418') } });

export function createWaterMaterial(ctx: Ctx): WaterMaterial {
  const u = uniforms(ctx.uniforms.uTime);
  const m = new THREE.ShaderMaterial({ name: 'WATER', uniforms: u as never, transparent: true, depthWrite: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, defines: { TIER: { low: 0, medium: 1, high: 2, ultra: 3 }[ctx.quality.tier] },
    vertexShader: /* glsl */`
      attribute vec4 aW; attribute vec2 aEdge, aFlow; varying vec4 vW; varying vec2 vEdge, vFlow; varying vec3 vPos; varying vec2 vXZ; uniform vec2 uShift;
      void main() { vW = aW; vEdge = aEdge; vFlow = aFlow; vec4 w = modelMatrix * vec4( position, 1.0 ); vPos = w.xyz; vXZ = w.xz + uShift; vec4 v = viewMatrix * w;
        gl_Position = projectionMatrix * v;
        // far away the depth buffer is coarser than the water is deep: take depth from a point a touch nearer, so shores do not flicker
        vec4 q = projectionMatrix * vec4( v.xyz * ( 1.0 - 0.0022 * smoothstep( 80.0, 900.0, -v.z ) ), 1.0 ); gl_Position.z = q.z / q.w * gl_Position.w; }`,
    fragmentShader: /* glsl */`
      varying vec4 vW; varying vec2 vEdge, vFlow; varying vec3 vPos; varying vec2 vXZ;
      uniform float uTime, uRain, uMirrorOn, uMirrorY; uniform vec2 uWindV, uDrift; uniform vec3 uKeyDir, uKeyCol, uAmb, uBankCol; uniform sampler2D tWave, tNoise, tMirror; uniform samplerCube tEnv; uniform mat4 uMirror;
      ${FOG_GLSL}
      const float K = 1.0 / ${WRAP}.0;
      vec2 wave( vec2 a, vec2 b, vec2 drift ) { return texture2D( tWave, vec2( dot( vXZ, a ), dot( vXZ, b ) ) * K + drift ).xy * 2.0 - 1.0; }
      float hash( vec2 p ) { return fract( sin( dot( mod( p, 512.0 ), vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
      void main() {
        float inside = vW.x, tone = vW.y; if ( inside < -1.6 ) discard;
        vec3 ray = vPos - cameraPosition; float dist = length( ray ); vec3 V = -ray / dist; float t = uTime;
        // ---- ripples: long swell, wind chop, fine glitter. Gusts leave parts of a tank like glass.
        float wind = length( uWindV ), gust = texture2D( tNoise, vXZ * K * 4.0 - uDrift * 0.002 ).r, calm = mix( 0.16, 1.0, smoothstep( 0.36, 0.66, gust + 0.03 * ( wind - 3.0 ) ) ) * smoothstep( -1.0, 14.0, inside + 4.0 );
        vec2 wd = uDrift, fl = vFlow * t; float amp = ( 0.055 + 0.02 * wind ) * calm + 0.02;
        vec2 s = wave( vec2( 58.0, 13.0 ), vec2( -13.0, 58.0 ), wd * 0.021 - fl * 0.06 ) * 0.9;
        #if TIER > 0
          s += wave( vec2( -170.0, 214.0 ), vec2( -214.0, -170.0 ), vec2( wd.y, -wd.x ) * 0.05 - fl * 0.12 ) * 0.75;
        #endif
        s += wave( vec2( 19.0, -23.0 ), vec2( 23.0, 19.0 ), -wd * 0.008 ) * 0.7; s *= amp;
        #if TIER > 1
          if ( dist < 70.0 ) s += wave( vec2( 660.0, 210.0 ), vec2( -210.0, 660.0 ), wd * 0.16 - fl * 0.2 ) * amp * 0.7 * ( 1.0 - smoothstep( 25.0, 70.0, dist ) );
        #endif
        if ( uRain > 0.02 && dist < 60.0 ) { vec2 q = vXZ * 2.2, c = floor( q ); float h = hash( c ), ph = fract( t * 1.4 + h ); vec2 o = fract( q ) - 0.5 - ( vec2( hash( c + 7.0 ), hash( c + 3.0 ) ) - 0.5 ) * 0.4; float r = length( o ), k = sin( ( r - ph * 0.45 ) * 60.0 ) * exp( -abs( r - ph * 0.45 ) * 26.0 ) * ( 1.0 - ph ); s += o / max( r, 0.02 ) * k * 0.5 * uRain * step( h, uRain * 1.3 ); }
        vec3 N = normalize( vec3( s.x, 1.0, s.y ) );
        float far = smoothstep( 15.0, 500.0, dist ), sig2 = 0.0007 + amp * amp * mix( 0.35, 2.2, far ), sig = sqrt( sig2 );
        float NV = max( dot( N, V ), 0.0 ), F = 0.02 + 0.98 * pow( 1.0 - NV, 5.0 * exp( -2.69 * sig ) ) / ( 1.0 + 22.7 * pow( sig, 1.5 ) );
        // ---- mirror
        vec3 R = reflect( -V, N ); R.y = abs( R.y ) + sig * 0.55; R = normalize( R ); vec3 sky = textureLod( tEnv, R, 0.6 + sig * 7.0 ).rgb;
        vec2 rh = normalize( R.xz ); float ds = max( inside, 0.4 ) / max( dot( -normalize( vEdge + 1e-5 ), rh ), 0.035 ); // metres to the shore the mirror ray heads for
        vec2 hit = ( vXZ + rh * min( ds, 900.0 ) ) * K; float crown = vW.w * ( 0.25 + 1.5 * texture2D( tNoise, hit * 11.0 ).g ), rise = R.y / length( R.xz ) * ds;
        float bank = ( 1.0 - smoothstep( crown * 0.72, crown * 1.12 + sig * ds * 0.25, rise ) ) * ( 1.0 - smoothstep( 260.0, 900.0, ds ) );
        vec3 E = uKeyCol * max( uKeyDir.y, 0.0 ) * 0.3183 + uAmb, side = uBankCol * ( 0.6 + 0.8 * texture2D( tNoise, hit * 37.0 ).b ) * ( uAmb + uKeyCol * 0.12 );
        if ( vW.w < 2.0 ) side = vec3( 0.30, 0.235, 0.16 ) * E;
        vec3 mir = mix( sky, side, bank * 0.92 );
        #if TIER > 1
          if ( uMirrorOn > 0.0 && abs( vPos.y - uMirrorY ) < 0.3 ) { vec4 q = uMirror * vec4( vPos, 1.0 ); vec2 uv = q.xy / q.w + s * vec2( 0.45, 0.9 ) / ( 1.0 + dist * 0.004 ); vec4 pr = texture2D( tMirror, clamp( uv, 0.002, 0.998 ) ); mir = mix( mir, pr.rgb, uMirrorOn * 0.96 ); }
        #endif
        // ---- body colour and bed: shallow edges show the sand through
        float depth = max( 0.0, inside + 0.8 ) * 0.075 + 0.03 * smoothstep( -1.0, 0.0, inside ), turb = mix( 3.4, 1.1, tone );
        float T = exp( -depth * turb * ( 1.0 + 0.6 / max( NV, 0.25 ) ) ); vec3 alb = mix( vec3( 0.105, 0.083, 0.044 ), vec3( 0.022, 0.046, 0.040 ), tone ); alb = mix( alb * vec3( 1.25, 1.2, 1.1 ), alb, smoothstep( 0.0, 1.4, depth ) );
        alb *= 0.86 + 0.28 * texture2D( tNoise, vXZ * K * 9.0 + 0.3 - vFlow * t * 0.004 ).b; vec3 murk = alb * E;
        // ---- sun or moon on the ripples
        vec3 H = normalize( uKeyDir + V ); float c = max( dot( N, H ), 0.05 ), c2 = c * c, D = exp( -( 1.0 - c2 ) / ( c2 * sig2 * 2.0 ) ) / ( 6.2832 * sig2 * c2 * c2 ), fh = 0.02 + 0.98 * pow( 1.0 - max( dot( V, H ), 0.0 ), 5.0 );
        vec3 glint = uKeyCol * min( D * fh / ( 4.0 * max( NV, 0.09 ) ), 26.0 ) * smoothstep( -0.01, 0.03, uKeyDir.y ) * ( 1.0 - 0.9 * bank );
        vec3 col = mir * F + glint + murk * ( 1.0 - F ) * ( 1.0 - T ); float a = 1.0 - ( 1.0 - F ) * T, edge = smoothstep( -1.6, 0.4, inside ); 
        // thin scum line that every standing water has on its lee shore
        float scum = smoothstep( 0.55, 0.8, texture2D( tNoise, vXZ * K * 60.0 ).a ) * smoothstep( -0.8, 0.0, inside ) * ( 1.0 - smoothstep( 0.4, 2.2, inside ) ) * 0.35; col = mix( col, vec3( 0.42, 0.39, 0.30 ) * E, scum ); a = max( a, scum );
        // ---- water hyacinth mats and lotus pads
        #if TIER > 0
        if ( vW.z > 0.02 ) {
          float mat = texture2D( tNoise, vXZ * K * 7.0 ).r * 0.6 + texture2D( tNoise, vXZ * K * 31.0 ).g * 0.4, near = 1.0 - smoothstep( 4.0, 46.0, inside ), thr = 0.80 - 0.42 * vW.z * ( 0.35 + near );
          float g1 = texture2D( tNoise, vXZ * K * 240.0 ).b, w = smoothstep( thr, thr + 0.05, mat + ( g1 - 0.5 ) * 0.10 ) * smoothstep( -0.4, 0.8, inside );
          vec3 leaf = mix( vec3( 0.040, 0.085, 0.018 ), vec3( 0.115, 0.17, 0.045 ), g1 ) * ( 0.65 + 0.7 * texture2D( tNoise, vXZ * K * 660.0 ).r );
          float pads = 0.0; vec3 padc = leaf; if ( dist < 130.0 ) { float zone = smoothstep( thr - 0.12, thr - 0.02, mat ); for ( int k = 0; k < 2; k ++ ) { vec2 q = vXZ * ( k == 0 ? 1.6 : 3.2 ) + float( k ) * 5.3, id = floor( q ); float h = hash( id + float( k ) * 31.0 ); vec2 o = fract( q ) - 0.5 - ( vec2( hash( id + 11.0 ), hash( id + 23.0 ) ) - 0.5 ) * 0.36; float r = length( o ), an = atan( o.y, o.x ) - h * 6.283, fw = fwidth( r ) + 0.01, rad = 0.2 + 0.13 * h, on = ( 1.0 - smoothstep( rad - fw, rad + fw, r ) ) * smoothstep( 0.06, 0.12, abs( an ) + 0.1 * step( r, 0.03 ) ) * step( h, zone * 0.8 );
              if ( on > 0.01 ) { pads = max( pads, on ); padc = mix( vec3( 0.055, 0.12, 0.03 ), vec3( 0.13, 0.17, 0.05 ), hash( id + 3.0 ) ) * ( 0.8 + 0.5 * smoothstep( 0.0, rad, r ) + 0.12 * cos( an * 11.0 ) ); if ( h < 0.035 ) padc = mix( vec3( 0.62, 0.20, 0.34 ), vec3( 0.75, 0.55, 0.60 ), smoothstep( 0.06, 0.0, r ) ); } } pads *= 1.0 - smoothstep( 70.0, 130.0, dist ); }
          vec3 mc = leaf; w = max( w, 0.0 ); float cov = max( w, pads ); mc = w > pads ? leaf : padc; col = mix( col, mc * ( E + uKeyCol * 0.05 ) + sky * 0.03, cov ); a = mix( a, 1.0, cov ); }
        #endif
        a = clamp( a * edge, 0.0, 1.0 ); col *= edge; if ( a < 0.004 ) discard;
        if ( uAtmo[1].w > 0.0 ) col = kApplyFog( col / a, ray ) * a;
        gl_FragColor = vec4( min( col, vec3( 40.0 ) ), a );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }) as unknown as WaterMaterial;
  m.u = u; return m;
}
const mod = (v: number) => ((v % WRAP) + WRAP) % WRAP;
/** Copy light, wind and origin into the shared uniforms. */
export function feed(m: WaterMaterial, c: Ctx): void {
  const e = c.env, u = m.u, sun = e.sunIntensity > 0.0008; u.uShift.value.set(mod(c.origin.x), mod(c.origin.z)); u.uWindV.value.copy(e.wind); const w = Math.max(0.1, e.wind.length()); u.uDrift.value.addScaledVector(e.wind, c.dt / w); u.uRain.value = e.rain; if (e.envMap && (e.envMap as THREE.CubeTexture).isCubeTexture) u.tEnv.value = e.envMap;
  u.uKeyDir.value.copy(sun ? e.sunDir : e.moonDir); const q = u.uKeyCol.value; if (sun) q.copy(e.sunColor).multiplyScalar(e.sunIntensity); else q.setRGB(0.66, 0.8, 1).multiplyScalar(e.moonIntensity); u.uAmb.value.copy(e.ambient);
}
