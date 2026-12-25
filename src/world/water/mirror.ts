/** Planar reflection for the big river or lake beside the camera, on high and ultra only: half size, every second frame, near things only. */
import * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import type { WaterBody } from '../terrain';
import type { WaterMaterial } from './surface';

const HIDE = /^(water|air-|interior|stars)/;
export class Mirror {
  private rt: THREE.WebGLRenderTarget | null = null; private cam = new THREE.PerspectiveCamera(); private n = 0; private on = 0; private body: WaterBody | null = null; private plane = new THREE.Plane(); private clip = new THREE.Vector4(); private q = new THREE.Vector4(); private p = new THREE.Vector3(); private t = new THREE.Vector3(); private hidden: THREE.Object3D[] = []; private size = new THREE.Vector2();
  private readonly bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  update(c: Ctx, m: WaterMaterial, slots: Iterable<{ body: WaterBody; mesh: THREE.Mesh | null }>) {
    const tier = c.quality.tier, cam = c.camera, able = tier === 'high' || tier === 'ultra', x = cam.position.x + c.origin.x, z = cam.position.z + c.origin.z;
    if (this.n % 15 === 0) { let best = 260; this.body = null; if (able && c.env.inTunnel < 0.5) for (const s of slots) if (s.mesh?.visible) { const d = -s.body.sd(x, z); if (d < best) { best = d; this.body = s.body; } } }
    this.n++; const b = this.body, y = b ? b.level - c.origin.y : 0; if (!b || cam.position.y < y + 0.3) { this.on = 0; m.u.uMirrorOn.value = 0; return; }
    if (this.n % 2 === 0 || this.on === 0) { this.render(c, m, y); this.on = Math.min(1, this.on + 0.12); } m.u.uMirrorOn.value = this.on; m.u.uMirrorY.value = y;
  }
  private render(c: Ctx, m: WaterMaterial, y: number) {
    const r = c.renderer, src = c.camera, k = c.quality.tier === 'ultra' ? 0.6 : 0.5; r.getDrawingBufferSize(this.size); const w = Math.max(64, Math.min(1100, Math.round(this.size.x * k))), h = Math.max(64, Math.round((w * this.size.y) / this.size.x));
    if (!this.rt) this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace }); else if (this.rt.width !== w || this.rt.height !== h) this.rt.setSize(w, h);
    // mirrored camera: position, target and up reflected in the plane, then a near plane tilted onto the water so nothing below it is drawn
    src.updateMatrixWorld(); const v = this.cam; v.position.copy(src.position); v.position.y = 2 * y - v.position.y; src.getWorldDirection(this.t); this.t.y *= -1; v.up.set(0, 1, 0).applyQuaternion(src.quaternion); v.up.y *= -1; v.lookAt(this.p.copy(v.position).add(this.t)); v.far = src.far; v.near = src.near; v.projectionMatrix.copy(src.projectionMatrix); v.updateMatrixWorld();
    m.u.uMirror.value.copy(this.bias).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse); 
    this.plane.setFromNormalAndCoplanarPoint(this.t.set(0, 1, 0), this.p.set(v.position.x, y - 0.05, v.position.z)).applyMatrix4(v.matrixWorldInverse); const C = this.clip.set(this.plane.normal.x, this.plane.normal.y, this.plane.normal.z, this.plane.constant), P = v.projectionMatrix.elements, q = this.q;
    q.x = (Math.sign(C.x) + P[8]) / P[0]; q.y = (Math.sign(C.y) + P[9]) / P[5]; q.z = -1; q.w = (1 + P[10]) / P[14]; C.multiplyScalar(2 / C.dot(q)); P[2] = C.x; P[6] = C.y; P[10] = C.z + 1; P[14] = C.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    this.hidden.length = 0; for (const o of c.scene.children) if (o.visible && HIDE.test(o.name)) { o.visible = false; this.hidden.push(o); }
    const old = r.getRenderTarget(), au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; m.u.tMirror.value = null; try { r.setRenderTarget(this.rt); r.clear(); r.render(c.scene, v); } finally { r.setRenderTarget(old); r.shadowMap.autoUpdate = au; for (const o of this.hidden) o.visible = true; m.u.tMirror.value = this.rt.texture; }
  }
  dispose() { this.rt?.dispose(); }
}
