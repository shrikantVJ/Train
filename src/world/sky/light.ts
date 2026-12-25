import * as THREE from 'three';
import { SunLight } from 'three/examples/jsm/lights/SunLight.js';
import type { Ctx } from '../../core/contracts';
/** The one key light: sun by day, moon by night. Two cascades on high tiers, one fitted map on medium, none on low. Both snap to shadow texels. */
export class KeyLight {
  light: THREE.Light & { shadow: THREE.LightShadow }; private sun = false; private far = 0; private m = new THREE.Matrix4(); private inv = new THREE.Matrix4(); private c = new THREE.Vector3(); private z = new THREE.Vector3();
  constructor(private ctx: Ctx) { this.light = null as never; this.build(); }
  build() {
    const q = this.ctx.quality, S = this.ctx.scene; if (this.light) { S.remove(this.light); if ('target' in this.light) S.remove(this.light.target as THREE.Object3D); this.light.dispose(); }
    this.sun = q.shadows && q.shadowCascades > 1; const l = this.sun ? new SunLight(0xffffff, 1) : new THREE.DirectionalLight(0xffffff, 1); this.light = l as never; l.name = 'key-light'; l.castShadow = q.shadows; const s = l.shadow as THREE.LightShadow; s.mapSize.setScalar(q.shadowMapSize); s.radius = this.sun ? 1.6 : 1.3; s.normalBias = 0.045; s.bias = -0.00025; this.far = 0;
    this.ctx.renderer.shadowMap.enabled = q.shadows; this.ctx.renderer.shadowMap.type = THREE.PCFShadowMap; S.add(l); if ('target' in l) S.add((l as THREE.DirectionalLight).target);
  }
  update(dir: THREE.Vector3, color: THREE.Color, intensity: number, groundY: number) {
    const l = this.light, ctx = this.ctx; l.color.copy(color); l.intensity = intensity; l.visible = true; const cam = ctx.camera, up = Math.max(0, cam.position.y - groundY); if (dir.y < 0.05) this.z.set(dir.x, 0.05, dir.z).normalize(); else this.z.copy(dir);
    if (!l.castShadow) { l.position.copy(cam.position).addScaledVector(this.z, 100); (l as unknown as THREE.DirectionalLight).target.position.copy(cam.position); return; }
    // reach grows in steps with camera height so the texel grid only changes on real camera moves
    const want = ctx.cameraInside ? 60 : 110 * Math.pow(1.5, Math.min(5, Math.max(0, Math.round(Math.log(Math.max(up, 6) / 14) / Math.log(1.5)))));
    if (this.sun) { l.position.copy(this.z); if (Math.abs(want - this.far) > 1) { this.far = want; (l.shadow.camera as THREE.OrthographicCamera).far = want; l.shadow.normalBias = 0.03 + want * 0.00025; } return; }
    const R = want * 0.5, sc = l.shadow.camera as THREE.OrthographicCamera, px = (2 * R) / l.shadow.mapSize.x; if (Math.abs(want - this.far) > 1) { this.far = want; sc.left = sc.bottom = -R; sc.right = sc.top = R; sc.near = 1; sc.far = 500; sc.updateProjectionMatrix(); l.shadow.normalBias = 0.03 + px * 0.5; }
    this.m.lookAt(this.z, new THREE.Vector3(), Math.abs(this.z.y) > 0.99 ? new THREE.Vector3(0, 0, 1) : THREE.Object3D.DEFAULT_UP); this.inv.copy(this.m).transpose(); cam.getWorldDirection(this.c); this.c.y *= 0.3; this.c.multiplyScalar(R * 0.72).add(cam.position); this.c.y = Math.min(this.c.y, groundY + 6 + up * 0.5);
    this.c.applyMatrix4(this.inv); this.c.x = Math.round(this.c.x / px) * px; this.c.y = Math.round(this.c.y / px) * px; this.c.applyMatrix4(this.m); const t = (l as unknown as THREE.DirectionalLight).target; t.position.copy(this.c); l.position.copy(this.c).addScaledVector(this.z, 250);
  }
  dispose() { this.ctx.scene.remove(this.light); this.light.dispose(); }
}
