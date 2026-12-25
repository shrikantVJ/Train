/** Ballast section and the bed mesh of one cell. */
import * as THREE from 'three';
import type { Ctx, TrackFrame } from '../../core/contracts';
import { BIOMES } from '../biomes';
import { bumps } from './ballast';
import { bridgeAt, openSky, type Track, tunnelLamp, tunnelsOf } from './layout';
import type { Builder } from './util';

/** [|d|, height above rail top, soil share] from the middle outward: crib, crest, 1:1.6 shoulder, cess path, bank edge. */
const PROF: [number, number, number][] = [[0, -0.238, 0], [0.45, -0.226, 0], [0.8, -0.222, 0], [1.05, -0.214, 0], [1.3, -0.202, 0], [1.5, -0.19, 0], [1.66, -0.186, 0], [1.76, -0.205, 0], [1.95, -0.33, 0.02], [2.15, -0.455, 0.06], [2.36, -0.585, 0.16], [2.6, -0.725, 0.42], [2.9, -0.79, 0.8], [3.3, -0.865, 1], [3.75, -0.98, 1], [4.3, -1.5, 1]];
const MID = [0, 3, 6, 7, 9, 11, 13, 15].map((i) => PROF[i]), FAR = [0, 7, 11, 13, 15].map((i) => PROF[i]);
export function bedHeight(d: number): number { const a = Math.abs(d); for (let i = 1; i < PROF.length; i++) if (a <= PROF[i][0]) { const [x0, y0] = PROF[i - 1], [x1, y1] = PROF[i]; return y0 + ((y1 - y0) * (a - x0)) / (x1 - x0); } return PROF[PROF.length - 1][1]; }

const f = {} as TrackFrame, cA = new THREE.Color(), cB = new THREE.Color();
/** Generator: yields every few rows so tiles build across frames. */
export function* bedForCell(ctx: Ctx, B: Builder, o: { x: number; y: number; z: number }, tr: Track[], a: number, b: number, sBase: number, lod: number): Generator<void> {
  const phone = ctx.quality.tier === 'low' || ctx.quality.tier === 'medium', route = ctx.route, all = tr, tun = tunnelsOf(route);
  for (const t of tr) {
    // On phones only our line and the one beside it get the finest stones; yard tracks further off are seen at a flat angle.
    const yard = phone && lod === 0 && Math.abs(t.d((a + b) / 2)) > 7, prof = lod === 0 && !yard ? PROF : lod < 2 ? MID : FAR, n = prof.length * 2 - 1, step = lod === 0 ? (yard ? 2.4 : phone ? 1.2 : 0.6) : lod === 1 ? (phone ? 6 : 3) : 12;
    const s0 = Math.max(a, t.s0), s1 = Math.min(b, t.s1); if (s1 - s0 < 0.05) continue; const rows = Math.max(1, Math.ceil((s1 - s0) / step)); let prev = -1, prevKind = 0; const bias = t.lead ? -0.012 - 0.004 * (t.id % 3) : 0;
    for (let i = 0; i <= rows; i++) {
      const s = s0 + ((s1 - s0) * i) / rows; ctx.track.frameAt(s, f); const d0 = t.d(s), br = bridgeAt(route, s), open = !!br && !br.ballasted, kind = open ? (lod === 0 ? 0 : 2) : 1, sky = openSky(route, s), lamp = Math.sqrt(tunnelLamp(route, s) / 4), inT = tun.some((q) => s > q.s0 && s < q.s1);
      let gl = 1e9, gr = 1e9; for (const q of all) if (q !== t && s >= q.s0 && s <= q.s1) { const g = q.d(s) - d0; if (g < -0.02 && -g < gl) gl = -g; if (g > 0.02 && g < gr) gr = g; }
      const bi = ctx.track.biomeAt(s); cA.set(BIOMES[bi.a].tint).lerp(cB.set(BIOMES[bi.b].tint), bi.mix).multiplyScalar(0.8); const base = B.count;
      for (let k = 0; k < n; k++) {
        const j = k - prof.length + 1, side = j < 0 ? -1 : 1, P = prof[Math.abs(j)]; let q = P[0], h = P[1], soil = P[2]; const gap = side < 0 ? gl : gr;
        if (gap < 7) { const half = gap / 2 + 0.05; if (q > half) { q = half; } if (q > 1.76) { h = -0.205 - Math.min(0.24, (q - 1.76) * 0.32); soil = 0.1; } else if (gap < 3.6 && q > 1.66) h = -0.186; }
        if (br && !open && q > 1.92) { q = 1.95; h = -0.28; soil = 0; } if (kind === 2) { q = Math.min(q, 1.38); h = -0.26; soil = 1; } if (inT && q > 2.7) { q = Math.min(q, 3.6); h = -0.74; soil = 0.55; }
        const d = d0 + side * q; if (lod === 0 && kind === 1) h += bumps(s, d) * (q < 1.45 ? 0.35 : soil > 0.7 ? 1.1 : 1.6); h += bias; const ao = q < 1.45 ? 0.92 : 1, up = lod === 0 ? 0 : 0;
        const nx = P[2] > 0 && P[2] < 0.6 ? side * 0.5 : 0, ny = Math.sqrt(1 - nx * nx) + up; B.v(f.x + f.rx * d - o.x, f.y + h - o.y, f.z + f.rz * d - o.z, f.rx * nx, ny, f.rz * nx);
        B.a('aT', s - sBase, d, d - d0, t.lead && Math.abs(d0 - t.dFrom) < 0.4 ? 0 : 1); if (kind === 2) B.a('aS', 0.02, 0.018, 0.016, 1); else B.a('aS', cA.r, cA.g, cA.b, soil); B.a('color', lamp, lamp * 0.86, lamp * 0.62, sky * ao);
      }
      if (prev >= 0 && kind && prevKind === kind) for (let k = 0; k < n - 1; k++) B.quad(prev + k, prev + k + 1, base + k + 1, base + k); prev = base; prevKind = kind; if (i % 10 === 9) yield;
    }
  }
}
