/** The driver's gauges and display, drawn here so that they show what the train is doing. Same sheet as blender/assets/wap7_tex.py: four gauges on the left, the display on the right, a row of switch labels under it. */
import * as THREE from 'three';

const W = 1024, H = 512, FONT = 'Khidki, system-ui, sans-serif';
interface Gauge { title: string; unit: string; max: number; red: number; steps: number }
const GAUGES: Gauge[] = [{ title: 'SPEED', unit: 'km/h', max: 160, red: 140, steps: 8 }, { title: 'BRAKE PIPE', unit: 'kg/cm2', max: 10, red: 8, steps: 10 }, { title: 'FEED PIPE', unit: 'kg/cm2', max: 10, red: 8, steps: 10 }, { title: 'OHE', unit: 'kV', max: 35, red: 30, steps: 7 }];

export class Dash {
  readonly texture: THREE.CanvasTexture; private g: CanvasRenderingContext2D; private shown = ''; private wait = 0;
  constructor(private engine: string, small: boolean) {
    const c = document.createElement('canvas'), k = small ? 0.5 : 1; c.width = W * k; c.height = H * k; this.g = c.getContext('2d')!; this.g.scale(k, k); this.texture = new THREE.CanvasTexture(c); this.texture.flipY = false; this.texture.colorSpace = THREE.SRGBColorSpace; this.texture.anisotropy = 4; this.set(0, 0, 1);
  }
  /** Redrawn at most twice a second, and only when a figure has changed. accel in m/s2. */
  set(kmh: number, accel: number, dt: number) {
    this.wait -= dt; const v = Math.round(Math.abs(kmh)), pull = Math.round(Math.min(1, Math.max(0, v < 1 ? 0 : 0.16 + accel * 2.2)) * 10) / 10, brake = Math.round(Math.min(1, Math.max(0, -accel * 2)) * 10) / 10, key = `${v} ${pull} ${brake}`; if (key === this.shown || this.wait > 0) return; this.wait = 0.5; this.shown = key; this.draw(v, pull, brake); this.texture.needsUpdate = true;
  }
  private text(s: string, x: number, y: number, size: number, col: string, align: CanvasTextAlign = 'center', weight = 600) { const g = this.g; g.font = `${weight} ${size}px ${FONT}`; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y); }
  private draw(v: number, pull: number, brake: number) {
    const oil = this.engine.startsWith('WDP'), g = this.g, box = (x: number, y: number, w: number, h: number, c: string) => { g.fillStyle = c; g.fillRect(x, y, w, h); }; box(0, 0, W, H, '#0c0e10');
    GAUGES.forEach((q, i) => this.gauge(q, 128 + 256 * (i % 2), 128 + 256 * (i >> 1), [v, 5 - brake * 1.5, 6, 25][i]));
    const x = 512; box(x, 0, 512, 384, '#060e18'); box(x + 8, 8, 496, 38, '#103654'); this.text(`${this.engine}   DRIVER DISPLAY`, x + 20, 28, 18, '#c8e6fa', 'left'); this.text('NODE 590', 1008, 28, 16, '#ffbe46', 'right');
    ([['TE kN', pull], ['BE kN', brake], [oil ? 'RPM' : 'OHE kV', oil ? 0.3 + pull * 0.6 : 0.72], ['LINE A', 0.12 + pull * 0.8], ['BUR V', 0.83]] as const).forEach(([n, f], j) => { const y = 66 + j * 40; this.text(n, x + 20, y + 13, 16, '#a0becd', 'left'); g.strokeStyle = '#3c6478'; g.lineWidth = 1; g.strokeRect(x + 110, y, 220, 26); box(x + 112, y + 2, 216 * f, 22, j === 2 ? '#e6aa32' : j === 1 ? '#d8604a' : '#28be82'); });
    [oil ? 'ENGINE ON' : 'PAN 2 UP', oil ? 'FUEL OK' : 'VCB CLOSED', oil ? 'COOLANT OK' : 'HOG ON', 'SANDER OFF', 'BOGIE 1 OK', 'BOGIE 2 OK'].forEach((t, j) => { box(x + 350, 62 + j * 34, 150, 28, t.endsWith('OFF') ? '#323238' : '#145038'); this.text(t, x + 425, 77 + j * 34, 15, '#dcf5e6'); });
    this.text(String(v), x + 120, 320, 78, '#f0f5fa'); this.text('km/h', x + 215, 336, 22, '#a0b4be'); for (let j = 0; j < 8; j++) box(x + 270 + j * 28, 350 - j * 9, 20, 16 + j * 9, j < v / 16 ? '#3c96dc' : '#243846');
    ['PANTO', 'VCB', 'HEAD LT', 'MARKER', 'SAND', 'CAB LT', 'WIPER', 'HORN'].forEach((t, j) => { box(x + j * 64, 392, 60, 54, '#6e6e66'); this.text(t, x + j * 64 + 30, 420, 12, '#0c0c0c', 'center', 700); });
  }
  private gauge(q: Gauge, cx: number, cy: number, v: number) {
    const g = this.g, n = q.steps * 5, at = (a: number, r: number): [number, number] => [cx + r * Math.cos(a), cy + r * Math.sin(a)], ang = (f: number) => ((135 + 270 * f) * Math.PI) / 180; g.fillStyle = '#101113'; g.beginPath(); g.arc(cx, cy, 126, 0, 7); g.fill();
    for (let j = 0; j <= n; j++) { const a = ang(j / n), big = j % 5 === 0, val = (q.max * j) / n, col = val > q.red ? '#e13c28' : '#ebebe1'; g.strokeStyle = col; g.lineWidth = big ? 4 : 2; g.beginPath(); g.moveTo(...at(a, big ? 96 : 106)); g.lineTo(...at(a, 117)); g.stroke(); if (big) this.text(String(Math.round(val)), ...at(a, 78), 19, col); }
    this.text(q.title, cx, cy + 46, 14, '#dcdcd2'); this.text(q.unit, cx, cy - 38, 14, '#bebeb4'); const a = ang(Math.min(1, v / q.max)), p = at(a, 100), b = at(a, -22), ox = -Math.sin(a) * 5, oy = Math.cos(a) * 5; g.fillStyle = '#ff8c28'; g.beginPath(); g.moveTo(...p); g.lineTo(b[0] + ox, b[1] + oy); g.lineTo(b[0] - ox, b[1] - oy); g.fill(); g.fillStyle = '#3c3c3e'; g.beginPath(); g.arc(cx, cy, 12, 0, 7); g.fill();
  }
  dispose() { this.texture.dispose(); }
}
/** Engines whose own model has a bare desk get a display standing on it: where (vehicle axes), how wide, how far it leans back. */
const BARE: Record<string, { name: string; at: [number, number, number]; wide: number; lean: number }> = { wdp4d: { name: 'WDP 4D', at: [9.1, 2.57, -0.46], wide: 0.33, lean: 0.55 }, emu_motor: { name: 'EMU', at: [10.14, 2.22, -0.46], wide: 0.3, lean: 0.6 } };
export class Panel {
  readonly mesh: THREE.Mesh; readonly dash: Dash; private local: THREE.Matrix4;
  static wanted(asset: string) { return asset in BARE; }
  constructor(asset: string, small: boolean) {
    const b = BARE[asset], h = b.wide * 0.75, g = new THREE.PlaneGeometry(b.wide, h), uv = g.getAttribute('uv'); this.dash = new Dash(b.name, small); for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.5 + uv.getX(i) * 0.5, (1 - uv.getY(i)) * 0.75);
    const face = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: this.dash.texture, emissiveMap: this.dash.texture, emissive: '#ffffff', emissiveIntensity: 0.8, color: '#565656', roughness: 1, envMapIntensity: 0, name: 'cab_panel' })), back = new THREE.Mesh(new THREE.BoxGeometry(b.wide + 0.05, h + 0.05, 0.05).translate(0, 0, -0.028), new THREE.MeshStandardMaterial({ color: '#15181a', roughness: 0.6, name: 'cab_panel_case' }));
    this.mesh = face; face.add(back); face.name = 'cab-panel'; face.matrixAutoUpdate = false; face.frustumCulled = false; this.local = new THREE.Matrix4().makeTranslation(...b.at).multiply(new THREE.Matrix4().makeRotationY(-Math.PI / 2)).multiply(new THREE.Matrix4().makeRotationX(-b.lean));
  }
  place(body: THREE.Matrix4) { this.mesh.matrix.multiplyMatrices(body, this.local); this.mesh.matrixWorldNeedsUpdate = true; }
  dispose() { this.dash.dispose(); this.mesh.traverse((o) => { const m = o as THREE.Mesh; m.geometry.dispose(); (m.material as THREE.Material).dispose(); }); this.mesh.removeFromParent(); }
}
