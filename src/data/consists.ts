/** Typical make-up by class, distance and time of day, used until a train has its own sourced coach order. Always approx: shape and labels follow common practice, not this train's chart.
 * Coach 0 is always the engine (cameras, pantograph and stations rely on it). Every vehicle uses one of six models, so a chair car wears the AC-3 body, a pantry likewise, and local trains are short rakes of general coaches. */
import type { Coach, CoachKind, Consist, TrainType } from '../core/contracts';
import { hash2 } from '../core/rng';
const A: Record<Exclude<CoachKind, 'emu'>, [string, string?]> = { loco: ['wap7'], eog: ['lhb_eog'], general: ['lhb_general', 'int_sleeper'], sleeper: ['lhb_sleeper', 'int_sleeper'], ac3: ['lhb_ac3', 'int_ac3'], ac2: ['lhb_ac2', 'int_ac3'], ac1: ['lhb_ac2', 'int_ac3'], chair: ['lhb_ac3', 'int_ac3'], pantry: ['lhb_ac3'] };
const c = (kind: keyof typeof A, label: string): Coach => { const [asset, interior] = A[kind]; return interior ? { label, kind, asset, interior } : { label, kind, asset }; };
const run = (kind: keyof typeof A, p: string, n: number, from = 1) => Array.from({ length: Math.max(0, n) }, (_, i) => c(kind, `${p}${i + from}`));
export interface ConsistHint { no: string; name: string; km: number; durMin: number; depMin: number }
/** All 52xxx numbers in this timetable are metre or narrow gauge lines, and so are the Kalka to Shimla specials and the Nilgiri trains. Most metre gauge ones have since been converted or closed. */
export const isNarrow = (no: string) => /^(52|0245[1-4]|5613[6-9]|5614[0-3])/.test(no);
/** `livery` is a key of the colour table in src/world/train/consist.ts */
export function typicalConsist(type: TrainType, h: ConsistHint): Consist {
  const n = h.name.toLowerCase(), v = hash2(parseInt(h.no, 10) || 1, 17), pick = (a: number, b: number) => a + Math.floor(v * (b - a + 1)), E = c('loco', 'ENG'), end = h.depMin + h.durMin, night = h.durMin > 540 || (end > 1440 + 120 && h.durMin > 300), kids = (...k: Coach[][]) => [E, ...k.flat()], eog = (i: number) => [c('eog', `EOG${i}`)], slr = (i: number) => [c('eog', `SLR${i}`)];
  const make = (vmaxKmh: number, livery: string, coaches: Coach[], what: string): Consist => ({ coaches, livery, vmaxKmh, approx: true, source: `Estimated: ${what}. The real coach order of this train is not known here` });
  if (isNarrow(h.no)) return make(60, 'passenger', kids(run('general', 'GS', h.km > 90 ? pick(6, 8) : pick(4, 5))), 'a short local rake. This is a metre or narrow gauge train; engine, coaches and track are drawn as broad gauge');
  if (/jan ?shata/.test(n)) return make(110, 'shatabdi', kids(eog(1), run('general', 'D', pick(9, 13)), run('chair', 'C', 2), eog(2)), 'typical Jan Shatabdi (D = second sitting, C = AC chair car)');
  if (/humsafar/.test(n)) return make(130, 'humsafar', kids(eog(1), run('ac3', 'B', 16), eog(2)), 'typical Humsafar'); if (/antyoday|jan ?sadharan/.test(n)) return make(110, 'lhb_red', kids(slr(1), run('general', 'GS', pick(15, 18)), slr(2)), 'typical unreserved express');
  switch (type) {
    case 'rajdhani': { const long = h.km > 1700; return make(130, 'rajdhani', kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', long ? 4 : 5), run('ac3', 'B', 5), [c('pantry', 'PC')], run('ac3', 'B', pick(4, 6), 6), eog(2)), 'typical Rajdhani, all air-conditioned, 18 to 20 coaches'); }
    case 'duronto': return h.durMin < 480 && !night ? make(130, 'duronto', kids(eog(1), run('chair', 'C', 8), run('general', 'D', 6), eog(2)), 'typical daytime Duronto') : make(130, 'duronto', kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', 2), run('ac3', 'B', pick(4, 6)), [c('pantry', 'PC')], run('sleeper', 'S', pick(5, 8)), eog(2)), 'typical Duronto');
    case 'shatabdi': return make(130, 'shatabdi', kids(eog(1), run('chair', 'E', h.km > 250 ? 2 : 1), run('chair', 'C', pick(9, 14)), eog(2)), 'typical Shatabdi (E = executive, C = chair car)');
    case 'tejas': return make(130, 'tejas', kids(eog(1), run('chair', 'E', 1), run('chair', 'C', pick(9, 11)), eog(2)), 'typical Tejas');
    case 'vandebharat': return make(130, 'vandebharat', kids(run('chair', 'C', h.km > 500 ? 15 : 7)), 'chair cars behind an engine; the real train has no separate engine');
    case 'garibrath': return make(130, 'garibrath', kids(eog(1), run('ac3', 'G', pick(14, 18)), eog(2)), 'typical Garib Rath, all AC 3-tier');
    case 'suburban': return make(100, 'suburban', kids(run('general', 'M', pick(8, 9))), 'a short rake of general coaches behind an engine, standing in for the electric multiple unit that really runs');
    case 'passenger': { const mu = /\b[md]?e?mu\b/.test(n), sl = !mu && night && h.km > 300 ? pick(1, 3) : 0; return make(100, 'passenger', mu ? kids(run('general', 'GS', 8)) : kids(slr(1), run('general', 'GS', pick(8, 11)), run('sleeper', 'S', sl), slr(2)), mu ? 'a short rake of general coaches behind an engine, standing in for the multiple unit that really runs' : 'typical ordinary passenger rake'); }
    default: {
      const fast = type === 'superfast', lhb = fast || type === 'special' || h.km > 1100, livery = lhb ? 'lhb_red' : 'icf_blue', gen = 2 + (v > 0.5 ? 1 : 0), G2 = run('general', 'GS', 1, gen + 1);
      if (!night) return make(110, livery, kids(slr(1), run('general', 'GS', gen), run('general', 'D', pick(6, 10)), run('chair', 'C', h.km > 200 ? 2 : 1), G2, slr(2)), 'typical daytime intercity rake (D = second sitting, C = AC chair car)');
      if (/\bac\b|a\.c/.test(n)) return make(130, livery, kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', 4), run('ac3', 'B', pick(9, 12)), [c('pantry', 'PC')], eog(2)), 'typical all-AC express');
      const far = h.km > 1200, S = far ? pick(7, 9) : pick(8, 11), B = far ? pick(4, 6) : fast ? pick(3, 4) : pick(1, 3), a = far ? 2 : h.km > 400 ? 1 : 0;
      return make(110, livery, kids(slr(1), run('general', 'GS', gen), run('sleeper', 'S', S), far ? [c('pantry', 'PC')] : [], run('ac3', 'B', B), run('ac2', 'A', a), fast && far && v > 0.6 ? run('ac1', 'H', 1) : [], G2, slr(2)), `typical overnight ${fast ? 'superfast' : 'express'} rake`);
    }
  }
}
