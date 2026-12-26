import * as THREE from 'three';
import { turn } from '../../assets/turn';
import type { AssetHandle, Ctx } from '../../core/contracts';
import { liveryOf } from '../train/consist';
import { sourceFrom, sourceSlowly, type PartSource } from './pool';

/** Trains that stand on the other lines of a station. Always made up, never a real working. Light models only: they are scenery. */
export const RAKES = { rake_lhb_s: ['lhb_sleeper', 'bogie_fiat', 7.45, 'lhb_red'], rake_lhb_b: ['lhb_ac3', 'bogie_fiat', 7.45, 'lhb_red'], rake_icf_s: ['icf_sleeper', 'icf_bogie', 7.3915, 'icf_blue'], rake_icf_g: ['icf_general', 'icf_bogie', 7.3915, 'icf_blue'], rake_loco: ['wap7', 'bogie_wap7', 6.0, ''] } as const;
export type RakeId = keyof typeof RAKES;
/** The inside of a coach seen from another platform: a dark room that glows after dusk. */
const DARK = Object.assign(new THREE.MeshStandardMaterial(), { name: 'GLASS_room' });
export const rakeLength = (k: RakeId) => (k === 'rake_loco' ? 20.562 : k.startsWith('rake_icf') ? 22.297 : 24);

/** A coach from the far side of the station: bands of colour, a strip of windows, a round roof, wheels in shadow. About a hundred triangles. */
function distant(len: number, a: THREE.Material, b: THREE.Material, pane: THREE.Material): THREE.Group {
  const g = new THREE.Group(), dk = new THREE.MeshStandardMaterial({ color: '#17181a', roughness: 0.9 }), rf = new THREE.MeshStandardMaterial({ color: '#9a9d9e', roughness: 0.7 }), L = len - 0.7, add = (m: THREE.Material, w: number, h: number, d: number, x: number, y: number) => { const q = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); q.position.set(x, y, 0); g.add(q); };
  add(dk, L - 5, 0.5, 2.3, 0, 0.8); add(a, L, 0.95, 3.22, 0, 1.55); add(b, L, 0.8, 3.2, 0, 2.42); add(a, L, 0.36, 3.22, 0, 3.0); add(pane, L - 3.4, 0.55, 3.24, 0, 2.42); for (const x of [-1, 1]) add(dk, 3.1, 0.72, 2.3, x * (len / 2 - 4.6), 0.52); const c = new THREE.Mesh(new THREE.CylinderGeometry(1.61, 1.61, L, 10, 1, false, 0, Math.PI), rf); c.scale.set(0.52, 1, 1); c.rotation.z = Math.PI / 2; c.rotation.order = 'ZXY'; c.position.y = 3.17; g.add(c); return g;
}
export async function loadRakes(ctx: Ctx, put: (name: string, s: PartSource) => void): Promise<void> {
  for (const id of Object.keys(RAKES) as RakeId[]) try {
    const [body, bogie, pivot, paint] = RAKES[id], b = await ctx.assets.load(body, 2), w = await ctx.assets.load(bogie, 2), liv = liveryOf(paint), seen = new Map<THREE.Material, THREE.Material>(); await turn();
    const skin = (m: THREE.MeshStandardMaterial): THREE.Material => { let q = seen.get(m); if (!q) { const pane = /^(GLASS|FROST)/.test(m.name), a = /__livery_a/.test(m.name), c = /__livery_b/.test(m.name); if (pane) { const e = new THREE.MeshStandardMaterial({ color: '#0b0d10', roughness: 0.12 }); e.name = 'EMIT_pane'; e.emissive.setRGB(0.026, 0.022, 0.015); e.emissiveIntensity = 8; q = e; } else if ((a || c) && liv) { const e = m.clone(); e.color.set(a ? liv.a : liv.b); q = e; } else q = m; seen.set(m, q); } return q; };
    const compose = (i: number) => { const g = new THREE.Group(), add = (h: AssetHandle, x: number) => { const o = h.lods[Math.min(i, h.lods.length - 1)].clone(true); o.position.x += x; o.traverse((n) => { const me = n as THREE.Mesh; if (me.isMesh) me.material = skin(me.material as THREE.MeshStandardMaterial); }); const hide = /^(interior|decal|coachboard|destboard|lv_board|tail_lamps)/; o.traverse((n) => { if (hide.test(n.name)) n.traverse((q) => { if ((q as THREE.Mesh).isMesh) (q as THREE.Mesh).userData.skip = true; }); }); g.add(o); }; add(b, 0); add(w, pivot); add(w, -pivot); if (id !== 'rake_loco') { const c = new THREE.Mesh(new THREE.BoxGeometry(rakeLength(id) - 1.3, 1.9, 2.78), skin(DARK)); c.position.set(0, 2.36, 0); g.add(c); } return g; };
    const n = b.lods.length, lods = n > 1 ? [compose(n - 2), compose(n - 1)] : [compose(0)], h: AssetHandle = { id, lods, tris: [], bbox: new THREE.Box3().setFromObject(lods[0]) }; await turn(); const q = await sourceSlowly(ctx, id, h, { pick: (q) => !q.userData.skip, plain: true }); if (id !== 'rake_loco') { const a = new THREE.MeshStandardMaterial({ color: liv?.a ?? '#9c1f22', roughness: 0.45 }), b = new THREE.MeshStandardMaterial({ color: liv?.b ?? '#a9aaa7', roughness: 0.45 }), far = distant(rakeLength(id), a, b, skin(DARK)); q.lods.splice(2, 9, sourceFrom(ctx, id, { id, lods: [far], tris: [], bbox: h.bbox }, { plain: true }).lods[0]); } put(id, q); await new Promise((r) => setTimeout(r, 0));
  } catch { /* a missing model only means that line stays empty */ }
}
