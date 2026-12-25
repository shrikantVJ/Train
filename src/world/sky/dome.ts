import * as THREE from 'three';
import { ATMO, FOG_GLSL } from './fog';
import { AZ, EL } from './atmosphere';
/** Two thin procedural cloud decks on a curved-looking plane. x: how opaque, y: light left after self-shadowing. Shared by dome, reflections and stars. */
export const CLOUD_GLSL = /* glsl */`
#ifndef K_TEX
#define K_TEX texture2D
#endif
uniform sampler2D uNoise; uniform vec4 uCloud; uniform vec4 uCloudOff; uniform vec3 uCloudLit;
vec2 kClouds( vec3 d ) {
  float h = max( d.y, 0.0 ); if ( uCloud.x + uCloud.z < 0.01 ) return vec2( 0.0, 1.0 );
  vec2 p = d.xz / ( h + 0.11 ), a = p * 0.052 + uCloudOff.xy; float w = K_TEX( uNoise, a * 0.37 + 0.31 ).r;
  float n = K_TEX( uNoise, a + w * 0.05 ).r * 0.62 + K_TEX( uNoise, a * 4.3 - uCloudOff.xy ).g * 0.26 + K_TEX( uNoise, a * 9.1 ).b * 0.12;
  float n2 = K_TEX( uNoise, a + w * 0.05 + uCloudLit.xy * 0.02 ).r;
  float e = 1.02 - uCloud.x * 0.86, k = smoothstep( e - 0.2, e + 0.26, n + ( w - 0.5 ) * 0.36 );
  vec2 q = vec2( dot( p, vec2( 0.8, 0.6 ) ) * 0.021, dot( p, vec2( -0.6, 0.8 ) ) * 0.075 ) + uCloudOff.zw; float c = K_TEX( uNoise, q + w * 0.09 ).a * K_TEX( uNoise, q * 2.7 + 0.2 ).r;
  c = smoothstep( 0.2, 0.72, c + ( w - 0.5 ) * 0.5 ) * uCloud.z;
  float f = smoothstep( 0.0, 0.2, h ); return vec2( ( 1.0 - ( 1.0 - k * uCloud.y ) * ( 1.0 - c ) ) * f, exp( -1.5 * k * smoothstep( e - 0.2, e + 0.45, n2 ) ) );
}`;
const SKY_GLSL = /* glsl */`
#define PI2_ 1.5707963
uniform sampler2D uLut; uniform vec3 uSunDir, uMoonDir, uCloudSun, uCloudMoon, uCloudAmb, uGround, uAir; uniform vec4 uGlow[3]; uniform vec3 uGlowCol; uniform mat3 uEq; uniform float uMilky;
${FOG_GLSL}
${CLOUD_GLSL}
vec3 kLut( vec3 d, vec2 az, float row ) { float c = dot( d.xz * inversesqrt( dot( d.xz, d.xz ) + 1e-6 ), az ), u = sqrt( acos( clamp( c, -1.0, 1.0 ) ) / 3.14159265 ), v = sqrt( max( asin( clamp( d.y, 0.0, 1.0 ) ), 0.0 ) / PI2_ );
  return K_TEX( uLut, vec2( ( u * ${AZ - 1}.0 + 0.5 ) / ${AZ}.0, ( clamp( v * ${EL}.0, 0.5, ${EL}.0 - 0.5 ) + row ) / ${EL * 2}.0 ) ).rgb; }
float kPhase( float c, float g ) { return ( 1.0 - g * g ) * pow( 1.0 + g * g - 2.0 * g * c, -1.5 ) * 0.25; }
vec3 kSky( vec3 d, bool detail, vec3 extra ) {
  vec3 col = kLut( d, uAtmo[4].xy, 0.0 ) + kLut( d, uAtmo[4].zw, ${EL}.0 ) + uAir * ( 0.75 + 0.5 * exp( -max( d.y, 0.0 ) * 5.0 ) );
  if ( detail && uMilky > 0.001 ) { vec3 g = d * uEq; float b = dot( g, vec3( -0.8676, -0.1981, 0.456 ) ), l = dot( g, vec3( -0.0549, -0.8734, -0.4838 ) ), n = K_TEX( uNoise, g.xy * 0.9 + g.z * 0.31 ).r, r = K_TEX( uNoise, g.zx * 1.7 + g.y * 0.6 ).g; float m = exp( -b * b * 34.0 ) * ( 0.35 + 0.9 * n ) - exp( -b * b * 300.0 ) * smoothstep( 0.45, 0.8, r ) * 0.5; col += vec3( 0.82, 0.88, 1.0 ) * uMilky * max( m, 0.0 ) * ( 0.75 + 0.35 * l ) * smoothstep( 0.0, 0.35, d.y ); }
  col += extra;
  vec2 k = kClouds( d ); if ( k.x > 0.002 ) { float s = dot( d, uSunDir ), m = dot( d, uMoonDir ), thin = 1.0 - 0.6 * k.x;
    vec3 c = uCloudAmb * ( 0.55 + 0.45 * k.y ) + uCloudSun * k.y * ( 0.3 + thin * min( kPhase( s, 0.72 ), 6.0 ) ) + uCloudMoon * k.y * ( 0.3 + thin * min( kPhase( m, 0.8 ), 9.0 ) );
    col = mix( col, c, k.x ); }
  float up = max( d.y, 0.0 ), len = d.y < 0.0 ? min( 60000.0, max( cameraPosition.y - uAtmo[5].w, 1.0 ) / -d.y ) : 60000.0;
  if ( d.y < 0.0 ) col = mix( col, uGround, smoothstep( 0.0, -0.004, d.y ) );
  vec3 t = exp( -kHaze( cameraPosition.y, d.y * len, len ) * uAtmo[5].rgb ); col = col * t + kHorizon( d ) * ( 1.0 - t );
  vec2 a = d.xz * inversesqrt( dot( d.xz, d.xz ) + 1e-6 ); float g = 0.0; for ( int i = 0; i < 3; i ++ ) { float q = max( dot( a, uGlow[i].xy ), 0.0 ); g += uGlow[i].z * pow( q, uGlow[i].w ) * exp( -up * ( 5.0 + uGlow[i].w * 0.1 ) ); }
  return col + uGlowCol * g * smoothstep( -0.03, 0.01, d.y );
}`;
export interface SkyUniforms extends Record<string, THREE.IUniform> { uLut: THREE.IUniform<THREE.DataTexture>; uSunDir: THREE.IUniform<THREE.Vector3>; uMoonDir: THREE.IUniform<THREE.Vector3>; uCloudSun: THREE.IUniform<THREE.Color>; uCloudMoon: THREE.IUniform<THREE.Color>; uCloudAmb: THREE.IUniform<THREE.Color>; uGround: THREE.IUniform<THREE.Color>; uAir: THREE.IUniform<THREE.Color>; uGlowCol: THREE.IUniform<THREE.Color>; uGlow: THREE.IUniform<THREE.Vector4[]>; uEq: THREE.IUniform<THREE.Matrix3>; uMilky: THREE.IUniform<number>; uNoise: THREE.IUniform<THREE.Texture>; uCloud: THREE.IUniform<THREE.Vector4>; uCloudOff: THREE.IUniform<THREE.Vector4>; uCloudLit: THREE.IUniform<THREE.Vector3>; uTime: THREE.IUniform<number>; uAtmo: THREE.IUniform<Float32Array> }
export function skyUniforms(lut: THREE.DataTexture, noise: THREE.Texture, uTime: THREE.IUniform<number>): SkyUniforms {
  const c = () => ({ value: new THREE.Color(0, 0, 0) }), v = () => ({ value: new THREE.Vector3(0, 1, 0) });
  return { uLut: { value: lut }, uNoise: { value: noise }, uTime, uAtmo: { value: ATMO }, uSunDir: v(), uMoonDir: v(), uCloudLit: v(), uCloudSun: c(), uCloudMoon: c(), uCloudAmb: c(), uGround: c(), uAir: c(), uGlowCol: c(), uGlow: { value: [new THREE.Vector4(1, 0, 0, 1), new THREE.Vector4(1, 0, 0, 1), new THREE.Vector4(1, 0, 0, 1)] }, uEq: { value: new THREE.Matrix3() }, uMilky: { value: 0 }, uCloud: { value: new THREE.Vector4(0.3, 1, 0.3, 0) }, uCloudOff: { value: new THREE.Vector4() } };
}
/** One screen-filling triangle at the far plane, drawn after opaque geometry so hidden sky costs nothing. */
export function createDome(u: SkyUniforms, moon: THREE.Texture) {
  const own = { uMoonTex: { value: moon }, uSunDisc: { value: new THREE.Color() }, uMoonDisc: { value: new THREE.Color() }, uMoonUp: { value: new THREE.Vector3(0, 1, 0) }, uMoonSun: { value: new THREE.Vector3(0, 0, 1) }, uMoonR: { value: 0.0078 } };
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  const m = new THREE.ShaderMaterial({ name: 'SKY_dome', uniforms: { ...u, ...own }, depthWrite: false, depthFunc: THREE.LessEqualDepth, side: THREE.DoubleSide,
    vertexShader: 'varying vec3 vD; void main(){ gl_Position = vec4( position.xy, 1.0, 1.0 ); vec4 v = inverse( projectionMatrix ) * vec4( position.xy, -1.0, 1.0 ); vD = ( vec4( v.xyz / v.w, 0.0 ) * viewMatrix ).xyz; }',
    fragmentShader: /* glsl */`varying vec3 vD; uniform sampler2D uMoonTex; uniform vec3 uSunDisc, uMoonDisc, uMoonUp, uMoonSun; uniform float uMoonR; ${SKY_GLSL}
      void main(){ vec3 d = normalize( vD ), e = vec3( 0.0 );
        vec3 q = d - uSunDir; q.y *= 1.0 + 0.25 * smoothstep( 0.12, 0.0, uSunDir.y ); float r = length( q ) / 0.0058, w = fwidth( r ), sd = 1.0 - smoothstep( 1.0 - w, 1.0 + w, r );
        e += uSunDisc * ( sd * ( 0.45 + 0.55 * sqrt( max( 0.0, 1.0 - r * r ) ) ) + 0.012 * exp( -r * 0.16 ) + 0.0035 * exp( -r * 0.035 ) );
        vec3 mr = cross( uMoonDir, uMoonUp ); vec2 p = vec2( dot( d, mr ), dot( d, uMoonUp ) ) / uMoonR; float front = step( 0.0, dot( d, uMoonDir ) ), p2 = dot( p, p ), pr = sqrt( p2 ), pw = fwidth( pr );
        vec4 mt = texture2D( uMoonTex, clamp( p * 0.4854 + 0.5, 0.0, 1.0 ) ); vec3 mv = vec3( 0.0 );
        if ( front > 0.5 ) { float disc = 1.0 - smoothstep( 1.0 - pw, 1.0 + pw * 0.5, pr );
          if ( disc > 0.0 ) { float z = sqrt( max( 0.0, 1.0 - p2 ) ); vec3 n = normalize( mr * p.x + uMoonUp * p.y - uMoonDir * z ); float l = dot( n, uMoonSun ), mu = max( z, 0.03 ), lit = smoothstep( -0.03, 0.1, l ) * max( l, 0.0 ) / ( max( l, 0.0 ) + mu ) * 2.0; mv = uMoonDisc * ( mt.r * mt.r * 1.35 * ( 0.8 + 0.4 * mt.g ) * lit + 0.006 ) * disc; }
          mv += uMoonDisc * ( 0.05 * exp( -pr * 0.7 ) + 0.012 * exp( -pr * 0.11 ) ); }
        vec3 c = kSky( d, true, e + mv );
        c *= 1.0 + ( fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) - 0.5 ) * 0.03;
        gl_FragColor = vec4( max( c, 0.0 ), 1.0 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 900; mesh.name = 'sky-dome'; mesh.matrixAutoUpdate = false; mesh.castShadow = mesh.receiveShadow = false; return { mesh, own };
}
/**
 * Image-based light straight from the sky functions, written in three's PMREM cube layout. No source cube and no 256-sample filter:
 * each roughness level integrates the smooth sky itself. One face per frame into a back buffer, then swap, so it never hitches.
 */
export class SkyEnv {
  private rts: THREE.WebGLCubeRenderTarget[] = []; private cams: THREE.CubeCamera; private box: THREE.Mesh<THREE.BoxGeometry, THREE.ShaderMaterial>; private front = 1; private step = -1; private lods: number; ready = false;
  constructor(private r: THREE.WebGLRenderer, u: SkyUniforms, readonly size: number) {
    this.lods = Math.log2(size) - 2; for (let i = 0; i < 2; i++) { const t = new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false }); for (let l = 0; l < this.lods; l++) (t.texture.mipmaps as unknown[]).push({ width: size >> l, height: size >> l }); (t.texture as unknown as { isPMREMTexture: boolean }).isPMREMTexture = true; t.texture.name = 'SkyPMREM'; this.rts.push(t); }
    this.cams = new THREE.CubeCamera(1, 10, this.rts[0]); this.cams.coordinateSystem = r.coordinateSystem; this.cams.updateCoordinateSystem(); this.cams.updateMatrixWorld(true);
    this.box = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 5), new THREE.ShaderMaterial({ name: 'SKY_env', side: THREE.BackSide, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { ...u, uRough: { value: 0 }, uCount: { value: 1 } }, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
      fragmentShader: /* glsl */`#define K_TEX( s, c ) textureLod( s, c, 1.0 )
      varying vec3 vD; uniform float uRough; uniform int uCount; ${SKY_GLSL}
      void main(){ vec3 n = normalize( vD ); if ( uCount < 2 ) { gl_FragColor = vec4( min( kSky( n, false, vec3( 0.0 ) ), 60.0 ), 1.0 ); return; }
        float a = uRough * uRough, a2 = a * a, W = 0.0; vec3 up = abs( n.y ) < 0.99 ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 ), t = normalize( cross( up, n ) ), b = cross( n, t ), c = vec3( 0.0 );
        for ( int i = 0; i < uCount; i ++ ) { float x = ( float( i ) + 0.5 ) / float( uCount ), q = 1.0 / ( 1.0 - x + a2 * x ), l = ( 1.0 - x - a2 * x ) * q; if ( l <= 0.0 ) continue; float ph = float( i ) * 2.39996323, s = 2.0 * a * sqrt( x * ( 1.0 - x ) ) * q; vec3 v = n * l + ( t * cos( ph ) + b * sin( ph ) ) * s; c += min( kSky( normalize( v ), false, vec3( 0.0 ) ), 60.0 ) * l; W += l; }
        gl_FragColor = vec4( c / W, 1.0 ); }` })); this.box.frustumCulled = false;
  }
  get texture() { return this.rts[this.front].texture; }
  get busy() { return this.step >= 0; }
  begin() { if (this.step < 0) this.step = 0; }
  /** render n faces; true when a new map has just been swapped in */
  advance(n: number, y: number): boolean {
    if (this.step < 0) return false; const r = this.r, back = this.rts[1 - this.front], old = r.getRenderTarget(), f = r.getActiveCubeFace(), mip = r.getActiveMipmapLevel(), total = this.lods * 6, U = this.box.material.uniforms, sh = r.shadowMap.enabled, ac = r.autoClear, tm = r.toneMapping; r.shadowMap.enabled = false; r.autoClear = false; r.toneMapping = THREE.NoToneMapping; this.cams.position.set(0, y, 0); this.box.position.set(0, y, 0); this.cams.updateMatrixWorld(true);
    while (n-- > 0 && this.step < total) { const lod = (this.step / 6) | 0, face = this.step % 6, s = this.size >> lod; U.uRough.value = 1 - Math.sqrt(1 - lod / (this.lods - 1)); U.uCount.value = lod === 0 ? 1 : lod === 1 ? 20 : lod === 2 ? 40 : 96; back.viewport.set(0, 0, s, s); r.setRenderTarget(back, face, lod); r.render(this.box as never, this.cams.children[face] as THREE.Camera); this.step++; }
    back.viewport.set(0, 0, this.size, this.size); r.setRenderTarget(old, f, mip); r.shadowMap.enabled = sh; r.autoClear = ac; r.toneMapping = tm; if (this.step < total) return false; this.step = -1; this.front = 1 - this.front; this.ready = true; return true;
  }
  dispose() { this.rts.forEach((t) => t.dispose()); this.box.geometry.dispose(); this.box.material.dispose(); }
}
