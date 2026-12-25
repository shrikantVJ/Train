/** Lamps as points of light: street lamps, bulbs by the door, red mast lights, and whole towns on the horizon. One draw call each. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import { ATMO, FOG_GLSL } from '../sky/fog';

export class Glow {
  readonly points: THREE.Points; private g = new THREE.BufferGeometry(); private pos!: Float32Array; private col!: Uint8Array; private dat!: Float32Array; n = 0; private cap = 0; private mat: THREE.ShaderMaterial;
  constructor(ctx: Ctx, lit: { value: number }, private min: number) {
    this.mat = new THREE.ShaderMaterial({ name: 'settlement_glow', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uAtmo: { value: ATMO }, uPx: { value: 600 }, uMin: { value: min }, uLamp: ctx.uniforms.uLamp, uTime: ctx.uniforms.uTime, uLit: lit },
      vertexShader: `attribute vec3 aCol; attribute vec3 aDat; uniform float uPx, uMin, uLamp, uTime, uLit; varying vec3 vC; varying float vCore;\n${FOG_GLSL}
        void main() { vec4 wp = modelMatrix * vec4( position, 1.0 ); vec4 mv = viewMatrix * wp; vec3 ray = wp.xyz - cameraPosition; float l = length( ray ), on = uLamp;
          if ( aDat.y > 1.5 ) on *= 0.1 + 0.9 * step( 0.55, fract( uTime * 0.62 + aDat.z ) ); else if ( aDat.y > 0.5 ) on *= step( aDat.z, uLit );
          float px = uPx * aDat.x * 1.7 / max( 0.5, l ), s = clamp( px, uMin, 90.0 ), k = min( 1.0, px / uMin ); vec3 t = exp( -kHaze( cameraPosition.y, ray.y, l ) * uAtmo[5].rgb * 0.8 );
          float tw = 0.86 + 0.14 * sin( uTime * ( 2.0 + aDat.z * 5.0 ) + aDat.z * 60.0 ) * smoothstep( 500.0, 3000.0, l ); vC = aCol * aCol * t * on * tw * ( 0.16 + 0.84 * pow( k, 0.8 ) ) * mix( 1.0, 0.45, smoothstep( 14.0, 60.0, s ) ); vCore = smoothstep( 3.0, 12.0, s );
          gl_PointSize = s; gl_Position = projectionMatrix * mv; gl_Position.z -= 0.0006 * gl_Position.w * smoothstep( 20.0, 200.0, l ); if ( on < 0.004 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 ); }`,
      fragmentShader: `varying vec3 vC; varying float vCore; void main() { float r = length( gl_PointCoord - 0.5 ) * 2.0; if ( r > 1.0 ) discard; float h = ( 1.0 - r ) * ( 1.0 - r ), c = mix( smoothstep( 1.0, 0.2, r ) * 2.2, h * 0.5 + 5.0 * smoothstep( 0.16, 0.05, r ), vCore ); gl_FragColor = vec4( vC * c, 1.0 ); }` });
    this.points = new THREE.Points(this.g, this.mat); this.points.frustumCulled = false; this.points.renderOrder = 6; this.points.castShadow = false; this.grow(1024);
  }
  private grow(cap: number) { const old = this.n ? { p: this.pos, c: this.col, d: this.dat } : null; this.cap = cap; this.pos = new Float32Array(cap * 3); this.col = new Uint8Array(cap * 3); this.dat = new Float32Array(cap * 3); if (old) { this.pos.set(old.p); this.col.set(old.c); this.dat.set(old.d); } this.g.dispose(); this.g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); this.g.setAttribute('aCol', new THREE.BufferAttribute(this.col, 3, true)); this.g.setAttribute('aDat', new THREE.BufferAttribute(this.dat, 3)); }
  begin() { this.n = 0; }
  add(x: number, y: number, z: number, size: number, kind: number, seed: number, color: number) { if (this.n >= this.cap) this.grow(this.cap * 2); const i = this.n++ * 3; this.pos[i] = x; this.pos[i + 1] = y; this.pos[i + 2] = z; this.dat[i] = size; this.dat[i + 1] = kind; this.dat[i + 2] = seed; this.col[i] = color >> 16; this.col[i + 1] = (color >> 8) & 255; this.col[i + 2] = color & 255; }
  end() { this.g.setDrawRange(0, this.n); for (const k of ['position', 'aCol', 'aDat']) { const a = this.g.getAttribute(k) as THREE.BufferAttribute; a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 3); a.needsUpdate = true; } }
  update(ctx: Ctx) { this.points.visible = this.n > 0 && ctx.uniforms.uLamp.value > 0.01; const pr = ctx.renderer.getPixelRatio(); this.mat.uniforms.uPx.value = (ctx.renderer.domElement.height / 2) / Math.tan((ctx.camera.fov * Math.PI) / 360); this.mat.uniforms.uMin.value = this.min * Math.max(1, pr); }
  dispose() { this.points.removeFromParent(); this.g.dispose(); this.mat.dispose(); }
}
