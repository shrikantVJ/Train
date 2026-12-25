/** Terrain alone. Same query parameters as the harness, e.g. /dev/terrain.html?s=12000&eye=0,2.4,-1.5&at=40,-1,-60
 *  &freeze=3 stops after that many frames (software rendering is slow; 0 = keep running).
 *  window.__view({ s, eye, at, hour, fov }) jumps, waits for the land to finish building, draws and pauses: used by dev/terrain.shots.mjs */
import { createTerrainSystem } from '../src/world/terrain'; import { Q, runHarness } from './harness';
const W = window as never as Record<string, any>; const stop = Number(Q.get('freeze') ?? 3); let n = 0, sOver: number | null = null, idle: (() => void) | null = null;
void runHarness({ systems: [createTerrainSystem()], onFrame: () => { n++; if (idle && n > 3 && W.__terrain.pending() === 0) { const f = idle; idle = null; f(); } if (stop && n >= stop && !idle) W.__khidki.engine.paused = true; } }).then((e) => {
  const st = e.sim.state.bind(e.sim); e.sim.state = (t: number) => { const o = st(t); if (sOver !== null) o.s = sOver; return o; };
  W.__view = (v: Record<string, string | number>) => new Promise<unknown>((r) => { if (v.s !== undefined) sOver = Number(v.s); for (const [k, q] of Object.entries(v)) Q.set(k, String(q)); n = 0; const t0 = performance.now(); W.__terrain.fast = true; idle = () => { W.__terrain.fast = false; n = stop; r({ ms: Math.round(performance.now() - t0), tris: e.renderer.info.render.triangles, calls: e.renderer.info.render.calls }); }; W.__khidki.engine.paused = false; });
});
