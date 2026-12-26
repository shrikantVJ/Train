/** "12951 passes you in 4 min, on the right." The list, and the line on the ride screen. */
import { findMeets, showMeets, type Meet, type TrainSim } from '../sim';
import { getSeat } from '../world/interior';
import { el, istTime, span } from './dom';
import { tr } from './i18n';
import type { UIDeps } from './index';
import { timetable } from './net';
import { kmScale } from './scale';
import { sheet } from './sheet';
import { tidyName } from './names';

let list: Meet[] = [], key = '', busy = false, forNo = '';
export const upcoming = (now: number, n = 60) => list.filter((m) => m.ms > now).slice(0, n);
/** Works the list out again when the run or its delay changes. Cheap enough to call often. */
export async function followMeets(d: UIDeps): Promise<void> {
  const r = d.ride(); if (!r || busy) return; const sim = r.sim as unknown as TrainSim, { route } = r.ctx, n = route.stops.length - 1, k = `${route.trainNo} ${sim.runDate} ${Math.round(sim.arrivalMs(n) / 20000)} ${Math.round(sim.arrivalMs(Math.min(n, r.ctx.train.next)) / 20000)}`; if (k === key) return;
  busy = true; try { const net = await timetable(); if (d.ride()?.ctx.route !== route) return; list = findMeets(net, { route, timeAt: (s) => sim.timeAt(s), arrivalMs: (i) => sim.arrivalMs(i), departureMs: (i) => sim.departureMs(i) }); key = k; if (forNo && forNo !== route.trainNo) showMeets(forNo, null); showMeets((forNo = route.trainNo), list); } catch { /* no timetable: the ride goes on without this */ } finally { busy = false; }
}
export function dropMeets() { if (forNo) showMeets(forNo, null); list = []; key = forNo = ''; }
/** One line, only when a train is close. */
export function meetLine(now: number): string { const m = list.find((x) => x.ms > now - 8000); if (!m || m.ms - now > 5 * 60000) return ''; const who = `${m.no} ${tidyName(m.name)}`; return m.ms - now < 20000 ? tr('{who} on the right', { who }) : tr(m.station ? '{who} at {s} in {t}, on the right' : '{who} in {t}, on the right', { who, s: m.station ?? '', t: span(Math.max(60000, m.ms - now)) }); }

export function meetsSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const scale = kmScale(r.ctx.route.stops, (r.sim as unknown as TrainSim).stationS), body = el('div.k-list'), box = sheet(tr('Trains you will meet'), tr('Estimated from the timetable. Tap one to go to that moment.'), body);
  const draw = () => { const now = d.now(), up = upcoming(now); body.replaceChildren(...(up.length ? up.map((m) => el('button.k-row', { onclick: () => { d.setTime(m.ms - 20000); /* from a left window you would miss it */ if (r.ctx.cameraMode === 'platform' || (r.ctx.cameraMode === 'seat' && getSeat()?.side !== 'R')) d.setCamera('chase'); box.remove(); } }, el('div', {}, el('b', {}, tidyName(m.name)), el('span', {}, el('em', {}, m.no), m.station ? tr('at {s}, on the right', { s: m.station }) : tr('at km {k}, on the right', { k: Math.round(scale.km(m.s)) }))), el('time', {}, istTime(m.ms), el('span', {}, tr('in {t}', { t: span(m.ms - now) }))))) : [el('p.k-note', {}, tr(busy || !key ? 'Reading the timetable' : 'No more trains on the other line in this timetable.'))]), ...(up.some((m) => !m.sure) ? [el('p.k-note', {}, tr('The timetable is from about 2016 and does not say on which days most trains run. Goods trains are not in it.'))] : [])); };
  void followMeets(d).then(draw); draw(); return box;
}
