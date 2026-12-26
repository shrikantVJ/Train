import * as THREE from 'three';
import type { Ctx, System } from '../../core/contracts';
import { bakeStones, bedMaterial, type StoneMaps, type TrackU } from './ballast';
import { TrackCells } from './cells';
import { loadProfile, railMaterial } from './rails';
import { Overhead } from './ohe';
import { Sleepers } from './sleepers';
import { Lineside } from './lineside';
import { Structures } from './structures';
import { Glows, InstPool } from './util';
import { tunnelsOf } from './layout';
import { smooth } from '../../core/rng';

/** Permanent way: bed, rails, sleepers, overhead line, signals, crossings, bridges, tunnels. Layout rules live in layout.ts. */
export function createTrackSystem(): System {
  let maps: StoneMaps, cells: TrackCells, sleepers: Sleepers, ohe: Overhead, side: Lineside, str: Structures, glows: Glows, tu: TrackU, lastS = NaN; const p = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), w = { x: 0, y: 0, z: 0 };
  const build = (ctx: Ctx) => { InstPool.lean = ctx.quality.tier === 'low' || ctx.quality.tier === 'medium'; cells = new TrackCells(ctx, bedMaterial(ctx, maps, tu), railMaterial(ctx, maps, tu)); sleepers = new Sleepers(ctx, maps); ohe = new Overhead(ctx); str = new Structures(ctx); side = new Lineside(ctx); glows = new Glows(160, ctx.uniforms); ctx.scene.add(glows.mesh); lastS = NaN; };
  const drop = (ctx: Ctx) => { ohe.dispose(); str.dispose(); side.dispose(); ctx.scene.remove(glows.mesh); };
  return {
    name: 'track',
    async init(ctx) {
      maps = bakeStones(ctx.renderer, ctx.quality.tier === 'low' ? 512 : 1024, ctx.quality.anisotropy); tu = { uHead: { value: new THREE.Vector3() }, uHeadDir: { value: new THREE.Vector3(1, 0, 0) }, uHeadI: { value: 0 }, uPaint: { value: 150 }, uPom: { value: 14 } };
      await loadProfile(ctx); build(ctx);
    },
    update(ctx) {
      const c = ctx.camera.position, near = ctx.track.nearest(c.x + ctx.origin.x, c.z + ctx.origin.z, ctx.visualS, 1200), f = ctx.track.frameAt(near.s), h = c.y + ctx.origin.y - f.y, jump = !(Math.abs(near.s - lastS) < 400); lastS = near.s;
      const R = sleepers.ranges(Math.max(0, h)); tu.uPaint.value = R.far * 0.92; tu.uPom.value = ctx.quality.tier === 'low' ? 0.01 : ctx.quality.tier === 'medium' ? 8 : 18;
      ctx.track.at(ctx.visualS + 0.4, 0, 3.3, w); a.set(w.x - ctx.origin.x, w.y - ctx.origin.y, w.z - ctx.origin.z); ctx.track.at(ctx.visualS + 60, 0, 0.4, w); b.set(w.x - ctx.origin.x, w.y - ctx.origin.y, w.z - ctx.origin.z).sub(a).normalize(); p.copy(a).applyMatrix4(ctx.camera.matrixWorldInverse); tu.uHead.value.copy(p); tu.uHeadDir.value.copy(b).transformDirection(ctx.camera.matrixWorldInverse); tu.uHeadI.value = 0.04 + 0.96 * Math.max(ctx.env.night, ctx.env.inTunnel, ctx.env.lamps * 0.6);
      cells.update(near.s, Math.hypot(near.d, h) * 0.7, jump); sleepers.openDecks = str.kit; sleepers.update(near.s, near.d, Math.max(0, h)); ohe.update(near.s, jump);
      glows.begin(ctx.env.fogDensity); str.update(near.s, glows, ctx.origin, c); side.update(near.s, glows, c, jump); glows.end();
      // Darkness follows the camera, not the train: full about 45 m inside, and only within the bore.
      let dark = 0; for (const t of tunnelsOf(ctx.route)) if (near.s > t.s0 && near.s < t.s1 && Math.abs(near.d - 2.65) < 7 && h < 10) dark = smooth(0, 45, Math.min(near.s - t.s0, t.s1 - near.s)); ctx.env.inTunnel = dark;
    },
    setQuality(ctx) { cells.clear(); sleepers.dispose(); drop(ctx); build(ctx); },
    dispose() { cells.clear(); sleepers.dispose(); ohe.dispose(); str.dispose(); side.dispose(); maps.dispose(); },
  };
}
