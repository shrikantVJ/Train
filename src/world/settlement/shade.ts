/** Soft shadows on the ground under buildings, for phones: one quad a building, pushed away from the sun by its height. One draw call, no shadow pass. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';

export class Shade {
  readonly mesh: THREE.InstancedMesh; private u = { uCast: { value: new THREE.Vector3() }, uAnchor: { value: new THREE.Vector3() } }; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private p = new THREE.Vector3(); private s = new THREE.Vector3();
  constructor(readonly cap: number) {
    const mat = new THREE.MeshBasicMaterial({ name: 'settlement_shade', color: '#0b0a10', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6 }); mat.fog = false;
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uCast; varying vec3 vS;').replace('#include <project_vertex>', `float H = length( instanceMatrix[1].xyz ); vec4 w = modelMatrix * instanceMatrix * vec4( position.x, 0.0, position.z, 1.0 ), c0 = modelMatrix * instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 );
        vec2 o = w.xz - c0.xz, dir = uCast.xy; float t = smoothstep( -0.15, 0.35, dot( normalize( o + 1e-4 ), normalize( dir + 1e-5 ) ) ); w.xz += normalize( o + 1e-4 ) * 0.9 + dir * min( H, 14.0 ) * t; float far = length( w.xyz - cameraPosition ); w.y += 0.05 + far * 0.0012; vS = vec3( position.xz * 2.0, uCast.z * ( 1.0 - smoothstep( 220.0, 620.0, far ) ) ); vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vS;').replace('#include <color_fragment>', '#include <color_fragment>\nvec2 g = smoothstep( vec2( 1.0 ), vec2( 0.62 ), abs( vS.xy ) ); diffuseColor.a *= g.x * g.y * vS.z;');
    };
    this.mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1, 2, 2).rotateX(-Math.PI / 2), mat, cap); this.mesh.name = 'settlement_shade'; this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.renderOrder = 2; this.mesh.castShadow = this.mesh.receiveShadow = false;
  }
  begin() { this.mesh.count = 0; }
  /** Footprint corners in part axes, height, place relative to the group. */
  add(x: number, y: number, z: number, yaw: number, f: readonly number[], k: number) { if (this.mesh.count >= this.cap) return; const cx = ((f[0] + f[2]) / 2) * k, cz = ((f[1] + f[3]) / 2) * k, c = Math.cos(yaw), s = Math.sin(yaw); this.m.compose(this.p.set(x + cx * c + cz * s, y, z - cx * s + cz * c), this.q.setFromEuler(this.e.set(0, yaw, 0)), this.s.set((f[2] - f[0]) * k, Math.max(0.5, f[4] * k * 0.85), (f[3] - f[1]) * k)); this.mesh.setMatrixAt(this.mesh.count++, this.m); }
  end() { this.mesh.instanceMatrix.needsUpdate = true; }
  update(ctx: Ctx) { const d = ctx.env.sunDir, up = Math.max(0.2, d?.y ?? 1), day = Math.min(1, Math.max(0, (ctx.env.sunIntensity ?? 0) / 2.5)) * Math.min(1, Math.max(0, (d?.y ?? 0) * 12)), l = Math.min(2.2, Math.hypot(d?.x ?? 0, d?.z ?? 0) / up) * day, a = Math.atan2(-(d?.z ?? 0), -(d?.x ?? 0)); this.u.uCast.value.set(Math.cos(a) * l, Math.sin(a) * l, 0.3 + 0.27 * day); this.mesh.visible = this.mesh.count > 0; }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); (this.mesh.material as THREE.Material).dispose(); this.mesh.dispose(); }
}
