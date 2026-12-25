/** The coach drawn from above, front of the train at the top. Tap a berth, see what is on that side, then sit there. */
import type { Coach, RouteData } from '../core/contracts';
import { getJson } from '../assets/files';
import { createRouteTrack, createSim } from '../sim';
import { getSeat } from '../world/interior';
import { coachStrip } from './coaches';
import { el, num } from './dom';
import { qualityOf } from './honesty';
import { tr } from './i18n';
import { icon } from './icons';
import type { UIDeps } from './index';
import { giveIntent } from './intent';
import { planFor, seatCommand, seatOf, type CoachPlan, type Kind, type PlanSeat } from './seatplan';
import { sheet } from './sheet';
import { sights, sunSides, type SideFact, type Sight, type SunSides } from './sides';
import { ticketSheet } from './ticket';

/** The berth taken on this visit. Kept in memory only, never stored. */
let mine: { train: string; coach: string; berth: number } | null = null;
export const mySeat = () => mine;
const SHORT: Record<Kind, string> = { lower: 'Lower', middle: 'Middle', upper: 'Upper', 'side lower': 'Side lower', 'side upper': 'Side upper', window: 'Window', 'middle seat': 'Middle', aisle: 'Aisle', bench: 'Window' };
export const canSit = (c: Coach) => !!planFor(c) && !!c.interior;
/** "Berth 39, side lower, bay 5" */
export function seatText(p: CoachPlan, n: number): string { const s = seatOf(p, n); if (!s) return ''; return p.type === 'free' ? tr(s.side === 'L' ? 'Left window, row {b}' : 'Right window, row {b}', { b: s.bay }) : `${tr(p.type === 'seats' ? 'Seat {n}' : 'Berth {n}', { n })}, ${tr(SHORT[s.kind]).toLowerCase()}`; }

/** Sit there now. Used by the picker, a pasted ticket and a train boarded with a seat already chosen. */
export function sit(d: UIDeps, coach: string, n: number): boolean {
  const r = d.ride(), c = r?.ctx.route.consist.coaches.find((x) => x.label === coach), p = c && planFor(c); if (!r || !c || !p || !seatOf(p, n)) return false;
  mine = { train: r.ctx.route.trainNo, coach, berth: n }; d.setCamera('seat'); d.interact('seat', seatCommand(c, p, n)); return true;
}
interface Source { route: RouteData; timeAt(s: number): number; length: number }
/** From the ride when there is one, else worked out for a train that has not been boarded yet. */
async function sourceOf(d: UIDeps, no?: string): Promise<Source> {
  const r = d.ride(); if (r && (!no || r.ctx.route.trainNo === no)) return { route: r.ctx.route, timeAt: (s) => r.sim.timeAt(s), length: r.ctx.track.length };
  const route = await d.store.route(no!), track = createRouteTrack(route), sim = createSim(route, track, undefined, { nowMs: d.now(), persist: false }); sim.state(d.now()); return { route, timeAt: (s) => sim.timeAt(s), length: track.length };
}

export function seatSheet(d: UIDeps, no?: string): HTMLElement {
  const hold = el('div.k-seat', {}, el('p.k-note', {}, tr('Reading the coaches'))), box = sheet(tr('Your seat'), '', hold); box.firstElementChild!.classList.add('k-high');
  void sourceOf(d, no).then((s) => { if (hold.isConnected || !box.parentNode) fill(d, box, hold, s, !!no && d.ride()?.ctx.route.trainNo !== no); }).catch(() => hold.replaceChildren(el('p.k-note', {}, tr('The coaches did not load. Check your connection and try again.')))); return box;
}
function fill(d: UIDeps, box: HTMLElement, hold: HTMLElement, src: Source, toBoard: boolean) {
  const { route } = src, all = route.consist.coaches, open = all.filter(canSit), ticket = el('button.k-soft.k-wide', { onclick: () => { const at = box.parentElement; box.remove(); at?.append(ticketSheet(d)); } }, tr('Read it from my ticket message'));
  if (!open.length) { hold.replaceChildren(el('p.k-note', {}, tr('This train has no seats to choose from. The window view uses the first coach.')), ticket); return; }
  const cur = mine?.train === route.trainNo ? mine : null, now = getSeat(); let coach = open.find((c) => c.label === (cur?.coach ?? (toBoard ? '' : now?.coach))) ?? open.find((c) => c.kind === 'sleeper') ?? open[0], plan = planFor(coach)!, n = cur && coach.label === cur.coach ? cur.berth : 0, sun: SunSides | null = null, seen: Sight[] = [];
  const say = el('p.k-pick', { role: 'status' }), go = el<HTMLButtonElement>('button.k-go', { onclick: () => { if (!n) return; if (toBoard) { giveIntent({ train: route.trainNo, coach: coach.label, berth: n }); box.remove(); void d.openRide(route.trainNo).catch(() => 0); } else { sit(d, coach.label, n); box.remove(); } } }, tr('Take me to my seat'));
  const list = el('div.k-list.k-plan'), note = [tr('Real coaches can be coupled either way round, so check which side your berth is on.'), plan.note ? tr(plan.note) : '', route.consist.approx ? tr('Usual coach order, not confirmed.') : ''];
  const label = () => { const s = n ? seatOf(plan, n) : null; say.replaceChildren(...(s ? [el('b', {}, `${coach.label}, ${seatText(plan, n)}`), el('span', {}, aside(s))] : [el('b', {}, coach.label), el('span', {}, tr(plan.type === 'free' ? 'Tap a window' : 'Tap your number'))])); go.disabled = !s; list.querySelectorAll<HTMLElement>('button').forEach((b) => { const on = b.dataset.n === String(n); b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }); };
  /** What this side has, in one line. */
  const aside = (s: PlanSeat): string => { const side = s.side, sunny = sunText(sun, side), v = seen.filter((x) => x.side === side), h = v.find((x) => x.what === 'hills'), w = v.find((x) => x.what === 'water'), parts = [tr(side === 'L' ? 'Left side of the train' : 'Right side of the train')]; if (sunny) parts.push(sunny); if (h) parts.push(tr('hills near km {k}', { k: num(h.km) })); if (w) parts.push(tr('water near km {k}', { k: num(w.km) })); return parts.join(', '); };
  const cell = (s: PlanSeat) => el(`button.k-berth.${s.kind.replace(' ', '-')}${s.window ? '.win' : ''}`, { 'data-n': s.n, ariaLabel: `${seatText(plan, s.n)}${s.window ? `, ${tr('at the window')}` : ''}`, onclick: () => { n = s.n; label(); } }, el('b', {}, plan.type === 'free' ? tr('Window') : String(s.n)), plan.type === 'free' || plan.type === 'seats' ? null : el('span', {}, tr(SHORT[s.kind])));
  function draw() {
    const wide = Math.max(...plan.rows.map((r) => r.left.length)), right = Math.max(1, ...plan.rows.map((r) => r.right.length)), kids: Node[] = [], head = (side: 'L' | 'R') => el('div', {}, el('b', {}, tr(side === 'L' ? 'Left side' : 'Right side')), ...sideLines(sun, seen, side).map((t) => el('span', {}, t)));
    kids.push(el('div.k-sides', {}, head('L'), head('R')), el('p.k-front', {}, icon('up', 16), tr('Front of the train')));
    // bay 1 is at the back of the coach in this ride, so the drawing runs from the last row to the first
    for (let i = plan.rows.length - 1; i >= 0; i--) { const r = plan.rows[i], next = plan.rows[i - 1], pad = (k: number, of: number) => Array.from({ length: Math.max(0, of - k) }, () => el('i')); kids.push(el(`div.k-brow${plan.type === 'berths' && next && next.bay !== r.bay ? '.end' : ''}`, { style: `--l:${wide};--r:${right}` }, ...r.left.map(cell), ...pad(r.left.length, wide), el('i.k-aisle'), ...pad(r.right.length, right), ...r.right.map(cell))); }
    list.replaceChildren(...kids, el('p.k-note', {}, note.filter(Boolean).join(' '))); label(); const on = list.querySelector<HTMLElement>('.on'); if (on) setTimeout(() => on.scrollIntoView({ block: 'center' }), 40);
  }
  hold.replaceChildren(coachStrip(all, { note: '', selected: coach.label, can: canSit, onPick: (c) => { coach = c; plan = planFor(c)!; note[1] = plan.note ? tr(plan.note) : ''; n = 0; list.scrollTop = 0; draw(); } }), list, el('div.k-stick', {}, say, go, ticket)); draw();
  setTimeout(() => { sun = sunSides({ points: route.points, step: route.step, length: src.length, timeAt: src.timeAt }); draw(); }, 60);
  if (qualityOf(route.trainNo) === 'detailed') void getJson<SideFact[]>(`data/facts_${route.trainNo}.json`).then((f) => { seen = sights(f); draw(); }).catch(() => 0);
}
function sunText(s: SunSides | null, side: 'L' | 'R'): string { if (!s || (!s.morning && !s.afternoon)) return ''; const a = s.morning === side, b = s.afternoon === side; return a && b ? tr('sun for most of the day') : a ? tr('sun side in the morning') : b ? tr('sun side in the afternoon') : s.morning === 'both' || s.afternoon === 'both' ? tr('sun for part of the day') : tr('mostly shade'); }
function sideLines(s: SunSides | null, v: Sight[], side: 'L' | 'R'): string[] {
  const out: string[] = [], t = sunText(s, side); if (t) out.push(t[0].toUpperCase() + t.slice(1)); const h = v.filter((x) => x.side === side && x.what === 'hills').length, w = v.filter((x) => x.side === side && x.what === 'water').length, H = v.filter((x) => x.what === 'hills').length, W = v.filter((x) => x.what === 'water').length;
  if (H > 1 && h > H * 0.6) out.push(tr('Most hills')); else if (h) out.push(tr('Some hills')); if (W > 1 && w > W * 0.6) out.push(tr('Most sea and lakes')); else if (w) out.push(tr('Some sea or lakes')); return out;
}
