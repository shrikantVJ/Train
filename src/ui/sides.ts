/** Which side of the train gets the sun, and which side has the hills or the sea. Left and right are the train's own, facing the engine. */
import { sunPlace } from './running';
export type Side = 'L' | 'R' | 'both' | null;
export interface SunSides { morning: Side; afternoon: Side }
export interface Line { points: ArrayLike<number>; step: number; length: number; timeAt(s: number): number }
const TAU = Math.PI * 2, IST = 330;
/** Samples the run about every 8 minutes of travel. A sun low over the nose or the tail, or nearly overhead, counts for neither side. */
export function sunSides(l: Line, from = 0, to = l.length): SunSides {
  const tally = { am: [0, 0], pm: [0, 0] }, n = Math.max(12, Math.min(260, Math.round((to - from) / 8000))), last = l.points.length / 3 - 1;
  for (let i = 0; i < n; i++) {
    const s = from + ((i + 0.5) / n) * (to - from), k = Math.min(last - 1, Math.max(0, Math.floor(s / l.step))), k1 = Math.min(last, k + Math.max(1, Math.round(2000 / l.step))), la = l.points[k * 3], lo = l.points[k * 3 + 1], ms = l.timeAt(s), sun = sunPlace(ms, la, lo);
    if (sun.alt < 0.02 || sun.alt > 1.25) continue; const head = Math.atan2((l.points[k1 * 3 + 1] - lo) * Math.cos((la * Math.PI) / 180), l.points[k1 * 3] - la), x = Math.sin((((sun.az - head) % TAU) + TAU) % TAU); if (Math.abs(x) < 0.3) continue;
    tally[(ms / 60000 + IST) % 1440 < 720 ? 'am' : 'pm'][x > 0 ? 1 : 0] += Math.cos(sun.alt);
  }
  const say = ([a, b]: number[]): Side => (a + b < 0.5 ? null : a > (a + b) * 0.68 ? 'L' : b > (a + b) * 0.68 ? 'R' : 'both'); return { morning: say(tally.am), afternoon: say(tally.pm) };
}
export interface SideFact { km: number; side: number; title: string; text: string }
const HILLS = /\b(hills?|ghats?|ranges?|massif|mountains?|peaks?|himalaya\w*|escarpment|nilgiris?|sahyadris?)\b/i, WATER = /\b(sea|coast|backwaters?|creek|bay of|ocean|lagoon|lake|gulf|estuary)\b/i;
export interface Sight { what: 'hills' | 'water'; side: 'L' | 'R'; km: number; title: string }
/** Only what the facts file places on one side. The title decides first, the text second. */
export function sights(f: readonly SideFact[]): Sight[] { const out: Sight[] = []; for (const x of f) { if (!x.side) continue; const what = HILLS.test(x.title) ? 'hills' : WATER.test(x.title) ? 'water' : HILLS.test(x.text) ? 'hills' : WATER.test(x.text) ? 'water' : null; if (what) out.push({ what, side: x.side > 0 ? 'R' : 'L', km: x.km, title: x.title }); } return out; }
