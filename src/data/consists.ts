/** Typical make-up by class, distance and time of day, used until a train has its own sourced coach order. Always approx: shape and labels follow common practice, not this train's chart.
 * Coach 0 is always the leading vehicle, kind 'loco' (cameras and stations rely on it): an engine, or the driving motor coach of a multiple unit.
 *
 * Which vehicles, and why (all general practice, not this train's roster):
 * - LHB coaches: Rajdhani, Shatabdi, Duronto, Tejas, Humsafar and superfast trains. https://en.wikipedia.org/wiki/LHB_coach
 * - ICF coaches, two-tone blue: other express and passenger trains. ICF built ordinary stock until 2018 and it wore blue from the 1990s to 2018,
 *   the years this timetable (about 2016) describes. https://en.wikipedia.org/wiki/ICF_coach
 * - Suburban trains: 12 cars, a driving motor coach at each end and plain motor coaches between, two trailers to each motor. https://irfca.org/faq/faq-mu.html
 * - Diesel engine: see isDiesel. The LHB pantry has its own body, the ICF one wears the AC-3 body, and so do the two tier and first class AC coaches of a blue train. */
import type { Coach, CoachKind, Consist, TrainType } from '../core/contracts';
import { hash2 } from '../core/rng';
import pack from '../../tools/pack.json';
/** Rows of seats as soon as phones may load that interior (its line in tools/pack.json), the AC-3 one until then. */
const CHAIR = 'int_chair' in pack ? 'int_chair' : 'int_ac3';
const A: Record<Exclude<CoachKind, 'emu'>, [string, string?]> = { loco: ['wap7'], eog: ['lhb_eog'], general: ['lhb_general', 'int_sleeper'], sleeper: ['lhb_sleeper', 'int_sleeper'], ac3: ['lhb_ac3', 'int_ac3'], ac2: ['lhb_ac2', 'int_ac3'], ac1: ['lhb_ac2', 'int_ac3'], chair: ['lhb_chair', CHAIR], pantry: ['lhb_pantry'] };
/** Older all-steel (ICF) bodies for the same classes. SLR is the second class, luggage and guard van at each end. */
const ICF: Partial<typeof A> = { general: ['icf_general', 'int_sleeper'], sleeper: ['icf_sleeper', 'int_sleeper'], eog: ['icf_slr'], ac3: ['icf_ac3', 'int_ac3'], ac2: ['icf_ac3', 'int_ac3'], ac1: ['icf_ac3', 'int_ac3'], pantry: ['icf_ac3'] };
const icf = (l: Coach[]): Coach[] => l.map((q) => { const m = ICF[q.kind as keyof typeof A]; return m ? { ...q, asset: m[0], ...(m[1] ? { interior: m[1] } : {}) } : q; });
const c = (kind: keyof typeof A, label: string): Coach => { const [asset, interior] = A[kind]; return interior ? { label, kind, asset, interior } : { label, kind, asset }; };
const run = (kind: keyof typeof A, p: string, n: number, from = 1) => Array.from({ length: Math.max(0, n) }, (_, i) => c(kind, `${p}${i + from}`));
const car = (label: string, asset: string, interior = true): Coach => ({ label, kind: 'general', asset, ...(interior ? { interior: 'int_emu' } : {}) });
/** Multiple unit: D driving motor coach, M motor coach, T trailer. The last D faces backwards. No separate engine. */
const unit = (plan: string): Coach[] => { let m = 0, t = 0; return [...plan].map((k, i) => (k === 'D' ? (i ? car(`M${++m}`, 'emu_motor', false) : { label: `M${++m}`, kind: 'loco', asset: 'emu_motor' }) : k === 'M' ? car(`M${++m}`, 'emu_mid') : car(`T${++t}`, 'emu_trailer'))); };
const TWELVE = 'DTTTMTTMTTTD', NINE = 'DTTTMTTTD', EIGHT = 'DTTTTTTD';
/**
 * Lines worked by diesel engines when this timetable was made. The second figure of an Indian train number is the zone that runs it (0 Konkan, 5 North Eastern and
 * Northeast Frontier, 6 Southern and South Western, 4 Northern and North Western) and the third often the division, so 147, 148 are Bikaner and Jodhpur and 565, 566, 162 Mysuru.
 * 7xxxx numbers are diesel multiple units. https://irfca.org/faq/faq-number.html . Most of these lines have been wired since. A rule of thumb, not a record of each train's engine.
 */
export const isDiesel = (no: string, name = ''): boolean => isNarrow(no) || /^([015]5\d{3}|[15]0\d{3}|[15]4[78]\d\d|56[56]\d\d|162\d\d|7\d{4})$/.test(no) || /\bdemu\b|\bdmu\b|diesel/i.test(name);
/**
 * Vande Bharat trainset: driving cars at both ends, pantograph on cars 3 and 6 of 8, 3, 6, 11, 14 of 16 and 3, 6, 11, 15, 18 of 20 (https://en.wikipedia.org/wiki/Vande_Bharat_(trainset)).
 * No separate engine: the first car is the leading vehicle, so it has kind 'loco' although it carries passengers. labels: coach names from the front, else C1.. with E coaches in the middle.
 */
export function vandeSet(cars: number, labels?: string[]): Coach[] {
  const pan = cars <= 8 ? [3, 6] : cars <= 16 ? [3, 6, 11, 14] : [3, 6, 11, 15, 18], ex = cars <= 8 ? [cars >> 1] : [cars >> 1, (cars >> 1) + 1]; let k = 0, e = 0; const [, interior] = A.chair;
  return Array.from({ length: cars }, (_, i) => { const n = i + 1, label = labels?.[i] ?? (ex.includes(n) ? `E${++e}` : `C${++k}`); if (i === 0) return { label, kind: 'loco' as const, asset: 'vande_dtc' }; if (n === cars) return { label, kind: 'chair' as const, asset: 'vande_dtc' }; return { label, kind: 'chair' as const, asset: pan.includes(n) ? 'vande_tc' : 'vande_mc', ...(interior ? { interior } : {}) }; });
}
export interface ConsistHint { no: string; name: string; km: number; durMin: number; depMin: number }
/** All 52xxx numbers in this timetable are metre or narrow gauge lines, and so are the Kalka to Shimla specials and the Nilgiri trains. Most metre gauge ones have since been converted or closed. */
export const isNarrow = (no: string) => /^(52|0245[1-4]|5613[6-9]|5614[0-3])/.test(no);
/** `livery` is a key of the colour table in src/world/train/consist.ts */
export function typicalConsist(type: TrainType, h: ConsistHint): Consist {
  const n = h.name.toLowerCase(), v = hash2(parseInt(h.no, 10) || 1, 17), pick = (a: number, b: number) => a + Math.floor(v * (b - a + 1)), E: Coach = { label: 'ENG', kind: 'loco', asset: isDiesel(h.no, h.name) ? 'wdp4d' : 'wap7' }, end = h.depMin + h.durMin, night = h.durMin > 540 || (end > 1440 + 120 && h.durMin > 300), kids = (...k: Coach[][]) => [E, ...k.flat()], eog = (i: number) => [c('eog', `EOG${i}`)], slr = (i: number) => [c('eog', `SLR${i}`)];
  const make = (vmaxKmh: number, livery: string, coaches: Coach[], what: string): Consist => ({ coaches, livery, vmaxKmh, approx: true, source: `Estimated: ${what}. The real coach order of this train is not known here` });
  if (isNarrow(h.no)) return make(60, 'passenger', icf(kids(run('general', 'GS', h.km > 90 ? pick(6, 8) : pick(4, 5)))), 'a short local rake. This is a metre or narrow gauge train; engine, coaches and track are drawn as broad gauge');
  if (/jan ?shata/.test(n)) return make(110, 'shatabdi', kids(eog(1), run('general', 'D', pick(9, 13)), run('chair', 'C', 2), eog(2)), 'typical Jan Shatabdi (D = second sitting, C = AC chair car)');
  if (/humsafar/.test(n)) return make(130, 'humsafar', kids(eog(1), run('ac3', 'B', 16), eog(2)), 'typical Humsafar'); if (/antyoday|jan ?sadharan/.test(n)) return make(110, 'lhb_red', kids(slr(1), run('general', 'GS', pick(15, 18)), slr(2)), 'typical unreserved express');
  if (/double ?decker/.test(n)) return make(110, 'shatabdi', kids(eog(1), run('chair', 'C', pick(8, 11)), eog(2)), 'typical day train of AC chair cars, drawn with one deck');
  // 3, 4 and 9 as the first of five figures are the suburban services of Kolkata, the other metros and Mumbai (same source as isDiesel); some are typed as plain passenger trains.
  const kind: TrainType = /shata?bdi/.test(n) ? 'shatabdi' : /^[349]\d{4}$/.test(h.no) && !isDiesel(h.no, h.name) && (type === 'passenger' || type === 'express') ? 'suburban' : type;
  switch (kind) {
    case 'rajdhani': { const long = h.km > 1700; return make(130, 'rajdhani', kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', long ? 4 : 5), run('ac3', 'B', 5), [c('pantry', 'PC')], run('ac3', 'B', pick(4, 6), 6), eog(2)), 'typical Rajdhani, all air-conditioned, 18 to 20 coaches'); }
    case 'duronto': return h.durMin < 480 && !night ? make(130, 'duronto', kids(eog(1), run('chair', 'C', 8), run('general', 'D', 6), eog(2)), 'typical daytime Duronto') : make(130, 'duronto', kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', 2), run('ac3', 'B', pick(4, 6)), [c('pantry', 'PC')], run('sleeper', 'S', pick(5, 8)), eog(2)), 'typical Duronto');
    case 'shatabdi': /* the WAP-5 of Ghaziabad works many of the Shatabdis from New Delhi (numbers 120xx): https://en.wikipedia.org/wiki/Indian_locomotive_class_WAP-5 */ if (/^120\d\d$/.test(h.no) && E.asset === 'wap7' && v < 0.5) E.asset = 'wap5'; return make(130, 'shatabdi', kids(eog(1), run('chair', 'E', h.km > 250 ? 2 : 1), run('chair', 'C', pick(9, 14)), eog(2)), 'typical Shatabdi (E = executive, C = chair car)');
    case 'tejas': return make(130, 'tejas', kids(eog(1), run('chair', 'E', 1), run('chair', 'C', pick(9, 11)), eog(2)), 'typical Tejas');
    case 'vandebharat': return make(130, 'vandebharat', vandeSet(h.km > 500 ? 16 : 8), `a ${h.km > 500 ? 16 : 8} car Vande Bharat trainset with a cab at each end`);
    case 'garibrath': return make(130, 'garibrath', kids(eog(1), run('ac3', 'G', pick(14, 18)), eog(2)), 'typical Garib Rath, all AC 3-tier');
    case 'suburban': return make(100, 'suburban', unit(/^4[67]/.test(h.no) ? NINE : TWELVE), `a ${/^4[67]/.test(h.no) ? 9 : 12} car electric multiple unit`);
    case 'passenger': {
      // 6xxxx numbers are main line electric multiple units: a driving motor coach at each end of 8 cars. Diesel units have no model, so an engine and blue coaches stand in.
      const emu = (/\bme?mu\b/.test(n) || /^6\d{4}$/.test(h.no)) && !isDiesel(h.no, h.name), dmu = /\bd[eh]?mu\b/.test(n) || /^7\d{4}$/.test(h.no), sl = !dmu && night && h.km > 300 ? pick(1, 3) : 0; if (emu) return make(100, 'memu', unit(EIGHT), 'an 8 car main line electric multiple unit');
      return make(100, 'passenger', icf(dmu ? kids(run('general', 'GS', 8)) : kids(slr(1), run('general', 'GS', pick(8, 11)), run('sleeper', 'S', sl), slr(2))), dmu ? 'a short rake behind a diesel engine, standing in for the diesel multiple unit that really runs' : 'typical ordinary passenger rake');
    }
    default: {
      const fast = type === 'superfast', lhb = fast || type === 'special' || h.km > 1100, livery = lhb ? 'lhb_red' : 'icf_blue', gen = 2 + (v > 0.5 ? 1 : 0), G2 = run('general', 'GS', 1, gen + 1), body = (l: Coach[]) => (lhb ? l : icf(l));
      if (!night) return make(110, livery, body(kids(slr(1), run('general', 'GS', gen), run('general', 'D', pick(6, 10)), run('chair', 'C', h.km > 200 ? 2 : 1), G2, slr(2))), 'typical daytime intercity rake (D = second sitting, C = AC chair car)');
      if (/\bac\b|a\.c/.test(n)) return make(130, livery, kids(eog(1), run('ac1', 'H', 1), run('ac2', 'A', 4), run('ac3', 'B', pick(9, 12)), [c('pantry', 'PC')], eog(2)), 'typical all-AC express');
      const far = h.km > 1200, S = far ? pick(7, 9) : pick(8, 11), B = far ? pick(4, 6) : fast ? pick(3, 4) : pick(1, 3), a = far ? 2 : h.km > 400 ? 1 : 0;
      return make(110, livery, body(kids(slr(1), run('general', 'GS', gen), run('sleeper', 'S', S), far ? [c('pantry', 'PC')] : [], run('ac3', 'B', B), run('ac2', 'A', a), fast && far && v > 0.6 ? run('ac1', 'H', 1) : [], G2, slr(2))), `typical overnight ${fast ? 'superfast' : 'express'} rake`);
    }
  }
}
