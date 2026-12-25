import * as THREE from 'three';
/**
 * Clouds as a slowly baked sky map. A real ray march through a slab of fair-weather cumulus, with the light walked toward the sun,
 * is far too dear for a phone every frame, but clouds barely change in half a minute: so one small tile of a panorama is marched
 * per frame, two panoramas are cross-faded, and the dome pays one texture read (plus one of fine noise for crisp edges).
 *   R sunlight scattered (premultiplied)  G skylight scattered (premultiplied)  B opacity  A cirrus opacity
 * Colour is applied when drawing, so dawn and dusk tint them continuously between bakes.
 */
const MAP = /* glsl */`
vec2 kCloudUv( vec3 d ) { return vec2( atan( d.z, d.x ) * 0.15915494 + 0.5, sqrt( max( d.y, 0.0 ) ) ); }`;
/** kCloud( d ): the baked texel, drifted by the wind since its bake. Works in vertex and fragment shaders. */
export const CLOUD_GLSL = /* glsl */`
uniform sampler2D uCloudA, uCloudB; uniform vec4 uCloudMove; uniform float uCloudMix;
${MAP}
vec4 kCloud( vec3 d ) {
  if ( d.y <= 0.0 ) return vec4( 0.0 );
  vec4 a = textureLod( uCloudA, kCloudUv( normalize( d + vec3( uCloudMove.x, 0.0, uCloudMove.y ) * d.y ) ), 0.0 );
  if ( uCloudMix < 0.999 ) a = mix( textureLod( uCloudB, kCloudUv( normalize( d + vec3( uCloudMove.z, 0.0, uCloudMove.w ) * d.y ) ), 0.0 ), a, uCloudMix );
  return a;
}`;
const BAKE = /* glsl */`
varying vec2 vUv; uniform sampler2D uNoise; uniform vec2 uOff, uOffHigh; uniform vec4 uAmt; uniform vec3 uSun; uniform float uPix;
const float H0 = 950.0, H1 = 2300.0, RE = 7.4e6;
float dist( float dy, float h ) { float a = ( 1.0 - dy * dy ) / ( 2.0 * RE ); return 2.0 * h / ( dy + sqrt( dy * dy + 4.0 * a * h ) ); }
vec4 tex( vec2 p, float size, float lod ) { return textureLod( uNoise, p / size, max( 0.0, lod - log2( size / 256.0 ) ) ); }
/** how far a column stands above the cloud threshold: one broad field decides where clouds gather, one draws the single heaps */
float field( vec2 p, float lod ) { float w = tex( p, 36000.0, lod ).r, s = tex( p.yx + 3100.0, 9000.0, lod ).r; return s * 0.74 + w * 0.42 - uAmt.x; }
float dens( vec2 p, float hh, float f, float lod ) {
  float top = f - 0.36 * hh * hh - 0.13 * hh; if ( top < -0.02 ) return 0.0;
  float h = hh * ( H1 - H0 ); float a = 1.0 - tex( vec2( p.x + p.y * 0.35, h * 1.3 + p.y * 0.8 ), 2400.0, lod ).a, b = 1.0 - tex( vec2( p.y - p.x * 0.3 + h * 0.4, h * 1.1 - p.x * 0.7 ), 900.0, lod ).a;
  float e = ( 1.0 - ( a * 0.6 + b * 0.4 ) ) * ( 0.15 + 0.17 * hh ); return clamp( ( top - e ) / 0.045, 0.0, 1.0 ) * smoothstep( 0.0, 0.05, hh );
}
void main(){
  float dy = vUv.y * vUv.y, az = ( vUv.x - 0.5 ) * 6.2831853, c = sqrt( max( 0.0, 1.0 - dy * dy ) ); vec3 d = vec3( cos( az ) * c, dy, sin( az ) * c ); vec4 o = vec4( 0.0 );
  // heaps
  if ( uAmt.y > 0.0 ) {
    float t0 = dist( dy, H0 ), t1 = min( dist( dy, H1 ), t0 + 14000.0 ), T = 1.0, far = exp( -t0 / 42000.0 ); const int N = 96; float big = ( t1 - t0 ) / 34.0, ds = big, miss = 9.0, t = t0 + ds * 0.5, lod = log2( max( 1.0, t0 * uPix ) );
    vec3 sd = normalize( vec3( uSun.x, max( uSun.y, 0.06 ), uSun.z ) );
    for ( int i = 0; i < N; i ++ ) { if ( t > t1 ) break;
      float h = t * dy + t * t * ( 1.0 - dy * dy ) / ( 2.0 * RE ), hh = ( h - H0 ) / ( H1 - H0 ); vec2 p = d.xz * t + uOff; float f = field( p, lod ), k = f > -0.02 && hh < 1.0 ? dens( p, hh, f, lod ) : 0.0;
      // stride through clear air, then step back and tread finely inside a heap
      if ( k > 0.004 && miss > 4.5 ) { miss = 0.0; t -= big * 0.8; ds = big * 0.2; continue; } if ( k > 0.004 ) miss = 0.0; else { miss += 1.0; if ( miss > 4.5 ) ds = big; }
      if ( k > 0.004 ) { {
          float tau = 0.0, st = 45.0, s = 0.0; for ( int j = 0; j < 5; j ++ ) { s += st; float h2 = hh + sd.y * s / ( H1 - H0 ); vec2 p2 = p + sd.xz * s; if ( h2 < 1.0 ) tau += dens( p2, h2, field( p2, lod + 1.0 ), lod + 1.0 ) * st * 1.6; st *= 1.75; }
          tau *= 0.022; float sun = 0.72 * exp( -tau ) + 0.24 * exp( -tau * 0.28 ) + 0.09 * exp( -tau * 0.07 ), a = 1.0 - exp( -k * ds * 0.03 ), sky = mix( 0.6, 1.05, smoothstep( 0.0, 0.7, hh ) ) * ( 1.0 - 0.25 * k );
          o.r += T * a * sun; o.g += T * a * sky; T *= 1.0 - a; if ( T < 0.02 ) break; } }
      t += ds; }
    o.b = 1.0 - T; o.rgb *= far * uAmt.y;
  }
  // high ice: combed streaks with torn edges, gathered in patches
  if ( uAmt.z > 0.0 ) {
    float t = dist( dy, 8500.0 ), lod = log2( max( 1.0, t * uPix ) ); vec2 p = d.xz * t + uOffHigh; float w = tex( p, 90000.0, lod ).r, w2 = tex( p + 7000.0, 31000.0, lod ).g; p += vec2( w - 0.5, w2 - 0.5 ) * 6500.0;
    vec2 q = vec2( dot( p, vec2( 0.86, 0.51 ) ) * 0.17, dot( p, vec2( -0.51, 0.86 ) ) ); float a = tex( q, 30000.0, lod ).r, b = tex( q * vec2( 1.7, 1.0 ) + 900.0, 9000.0, lod ).a, g = tex( q * vec2( 3.0, 1.0 ), 3600.0, lod ).g;
    float s = a * 0.6 + b * 0.17 + g * 0.23; o.a = pow( smoothstep( 0.42, 0.92, s + ( w - 0.5 ) * 0.75 + ( w2 - 0.5 ) * 0.25 ), 1.35 ) * uAmt.z * exp( -t / 160000.0 );
  }
  gl_FragColor = o;
}`;
const PERIOD = 720000; // metres: every noise size above divides it closely enough, so offsets can wrap
export class CloudMap {
  private rt: THREE.WebGLRenderTarget[]; private mesh: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private cam = new THREE.Camera(); private front = 0; private tile = -1; private at = [{ x: 0, z: 0 }, { x: 0, z: 0 }]; private fade = 1; ready = false;
  readonly u = { uCloudA: { value: null as unknown as THREE.Texture }, uCloudB: { value: null as unknown as THREE.Texture }, uCloudMove: { value: new THREE.Vector4() }, uCloudMix: { value: 1 } };
  constructor(private r: THREE.WebGLRenderer, noise: THREE.Texture, readonly w: number) {
    const h = w / 8, half = !!r.getContext().getExtension('EXT_color_buffer_float') || !!r.getContext().getExtension('EXT_color_buffer_half_float'); this.rt = [0, 1].map(() => { const t = new THREE.WebGLRenderTarget(w, h, { type: half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping }); t.texture.name = 'clouds'; t.scissorTest = true; return t; });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ name: 'SKY_cloudbake', depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false, uniforms: { uNoise: { value: noise }, uOff: { value: new THREE.Vector2() }, uOffHigh: { value: new THREE.Vector2() }, uAmt: { value: new THREE.Vector4() }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uPix: { value: 6 / w } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = position.xy * 0.5 + 0.5; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: BAKE })); this.mesh.frustumCulled = false; this.u.uCloudA.value = this.rt[0].texture; this.u.uCloudB.value = this.rt[1].texture;
  }
  get busy() { return this.tile >= 0 || this.fade < 1; }
  /** cloud and cirrus 0..1, wind drift in metres so far, light direction */
  begin(cloud: number, cirrus: number, x: number, z: number, light: THREE.Vector3) {
    if (this.busy) return; const U = this.mesh.material.uniforms, m = (v: number) => ((v % PERIOD) + PERIOD) % PERIOD; this.at[1 - this.front] = { x, z }; U.uOff.value.set(m(x), m(z)); U.uOffHigh.value.set(m(x * 2.2 + 41000), m(z * 2.2)); U.uSun.value.copy(light); U.uAmt.value.set(0.86 - 0.42 * Math.pow(cloud, 0.9), cloud > 0.02 ? 1 : 0, cirrus, 0); this.tile = 0;
  }
  /** march n tiles; everything at once when n is large */
  advance(n: number, dt: number) {
    if (this.tile >= 0) {
      const NX = 16, NY = 4, r = this.r, t = this.rt[1 - this.front], old = r.getRenderTarget(), f = r.getActiveCubeFace(), mip = r.getActiveMipmapLevel(), sh = r.shadowMap.enabled, ac = r.autoClear, tm = r.toneMapping, tw = this.w / NX, th = this.w / 8 / NY; r.shadowMap.enabled = false; r.autoClear = false; r.toneMapping = THREE.NoToneMapping;
      if (n >= NX * NY) { t.scissor.set(0, 0, this.w, this.w / 8); r.setRenderTarget(t); r.render(this.mesh as never, this.cam); this.tile = NX * NY; }
      while (n-- > 0 && this.tile < NX * NY) { t.scissor.set(Math.floor((this.tile % NX) * tw), Math.floor(((this.tile / NX) | 0) * th), Math.ceil(tw), Math.ceil(th)); r.setRenderTarget(t); r.render(this.mesh as never, this.cam); this.tile++; }
      r.setRenderTarget(old, f, mip); r.shadowMap.enabled = sh; r.autoClear = ac; r.toneMapping = tm;
      if (this.tile >= NX * NY) { this.tile = -1; this.front = 1 - this.front; this.fade = this.ready ? 0 : 1; this.ready = true; this.u.uCloudA.value = this.rt[this.front].texture; this.u.uCloudB.value = this.rt[1 - this.front].texture; }
    } else if (this.fade < 1) this.fade = Math.min(1, this.fade + dt / 5);
    this.u.uCloudMix.value = this.fade;
  }
  /** jump: skip the cross-fade */
  settle() { this.fade = 1; this.u.uCloudMix.value = 1; }
  drift(x: number, z: number) { const a = this.at[this.front], b = this.at[1 - this.front], k = 1 / 1300; this.u.uCloudMove.value.set((x - a.x) * k, (z - a.z) * k, (x - b.x) * k, (z - b.z) * k); }
  dispose() { this.rt.forEach((t) => t.dispose()); this.mesh.geometry.dispose(); this.mesh.material.dispose(); }
}
