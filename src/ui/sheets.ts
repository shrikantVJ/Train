import type { Coach, Tier } from '../core/contracts';
import type { TrainSim } from '../sim';
import { createLiveSync, type LiveSync } from '../sim/providers';
import { getInteractables, getSeat } from '../world/interior';
import { layoutFor } from '../world/interior/layout';
import { activeProvider, cleanPnr, lookupPnr, PNR_TEXT } from '../pnr';
import { cameraOptions } from '../app/cameras/options';
import { coachStrip } from './coaches';
import { el, istTime, memory, type Kid } from './dom';
import { GENERATED, qualityOf, SOURCE } from './honesty';
import { icon, type IconName } from './icons';
import type { UIDeps } from './index';
import { MAP_CREDITS } from './map';

/** Bottom sheet on a phone, side panel on a wide screen. Closes on the cross, outside, or Escape. */
export function sheet(title: string, sub: string, ...kids: Kid[]): HTMLElement {
  const before = document.activeElement as HTMLElement | null, close = () => { back.remove(); before?.focus?.({ preventScroll: true }); };
  const box = el('section.k-sheet', { role: 'dialog', ariaLabel: title, tabIndex: -1 }, el('div.k-h', {}, el('div', {}, el('h1', {}, title), sub ? el('p.k-sub', {}, sub) : null), el('button.k-ib', { ariaLabel: 'Close', onclick: close }, icon('close'))), ...kids);
  const back = el('div.k-back', { onclick: (e: Event) => { if (e.target === back) close(); }, onkeydown: (e: Event) => { if ((e as KeyboardEvent).key === 'Escape') { e.stopPropagation(); close(); } } }, box);
  setTimeout(() => box.focus({ preventScroll: true }), 30); return back;
}
const row = (title: string, sub: string, end: Kid, onclick?: () => void, cls = '') => el(onclick ? `button.k-row${cls}` : `div.k-row${cls}`, onclick ? { onclick } : {}, el('div', {}, el('b', {}, title), sub ? el('span', {}, sub) : null), end);
const tile = (i: IconName, title: string, sub: string, onclick: () => void) => el('button.k-row', { onclick }, icon(i), el('div', {}, el('b', {}, title), el('span', {}, sub)), icon('next', 16));
const toggle = (title: string, sub: string, on: boolean, set: (v: boolean) => void) => { const b = el('button.k-row.k-switch', { role: 'switch', onclick: () => { on = !on; draw(); set(on); } }, el('div', {}, el('b', {}, title), el('span', {}, sub)), el('i')); const draw = () => b.setAttribute('aria-checked', String(on)); draw(); return b; };

// ---------- about ----------
export function creditsSheet(): HTMLElement {
  const part = (h: string, ...t: string[]) => [el('h2', {}, h), ...t.map((x) => el('p', {}, x))];
  return sheet('About Khidki', 'Khidki means window. This is the window seat.', el('div.k-list.k-prose', {},
    ...part('How true is it?', 'Train positions are estimates from timetables. They change to your GPS or to a station you confirm only when you ask for that.', 'Land, buildings and coaches are original work inspired by the real places. Close, not exact. On most routes the scenery and stations are generated from maps, not surveyed.'),
    ...part('Timetable', 'DataMeet Indian Railways data (CC0), from about 2016. Train 22102 uses times published in December 2026.'),
    ...part('Maps and height', String(MAP_CREDITS), 'Rail alignment: datta07/INDIAN-SHAPEFILES. Ground height: ITU-R P.1511 grid.'),
    ...part('Hills and land cover', 'Along 22102: Global Map - Global version - Version 2, Geospatial Information Authority of Japan, and GLCNMO Version 3 © Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations.'),
    ...part('Made with', 'three.js, meshoptimizer and suncalc. Type: Inter and Noto Sans (SIL Open Font License).'),
    ...part('Not official', 'Khidki is not linked to Indian Railways, IRCTC or any other train tracker. For travel decisions use the official enquiry on 139.')));
}
export function sourceSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const s = r.ctx.train.source, no = r.ctx.route.trainNo, note = (r.sim as unknown as TrainSim).note?.(d.now());
  return sheet(SOURCE[s].short, 'Where this position comes from', el('div.k-prose', {}, el('p', {}, SOURCE[s].why), note ? el('p', {}, note) : null, qualityOf(no) === 'generated' ? el('p', {}, GENERATED) : null));
}

// ---------- on board ----------
let sync: LiveSync | null = null, syncFor: unknown = null;
export function dropSync() { sync?.dispose(); sync = null; syncFor = null; }
const GPS: Record<string, string> = { off: 'Your position stays on this phone.', asking: 'Allow location if your phone asks.', searching: 'Looking for a signal. Hold the phone near the window.', on: 'Matched to the track. The ride now follows your train.', away: 'You do not seem to be near this route, so nothing was changed.', denied: 'Location is blocked for this site. Allow it in your browser, or tap a station below.', unavailable: 'This browser has no GPS. Tap a station below instead.' };
export function onboardSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; d.setTime(null);
  if (syncFor !== r.sim) { dropSync(); syncFor = r.sim; sync = createLiveSync({ route: r.ctx.route, track: r.ctx.track, sim: r.sim as unknown as TrainSim, now: d.now, bus: d.bus }); }
  const s = sync!, say = el('p.k-note', { role: 'status' }), gps = el('button.k-go', { onclick: () => { d.setTime(null); s.gps.start(); show(); } }, 'Use my GPS'), show = () => { say.textContent = GPS[s.gps.status] ?? ''; gps.textContent = ['asking', 'searching'].includes(s.gps.status) ? 'Looking for you' : s.gps.status === 'on' ? 'GPS is on' : 'Use my GPS'; };
  const off = s.gps.onChange(() => { if (!box.isConnected) off(); else show(); });
  const list = el('div.k-list', {}, ...s.choices(9).map((c) => row(c.name, c.halt ? `${c.code}, a stop` : c.code, icon('next', 16), () => { const x = s.station(c.code, 'passed'); d.bus.emit('toast', { text: x.ok ? `Matched. You just passed ${c.name}.` : `That does not fit this run: ${x.reason ?? 'try another station'}.` }); if (x.ok) box.remove(); })));
  const box = sheet('I’m on this train', 'Match the ride to where you really are', gps, say, el('h2', {}, 'Or tap the station you just passed'), list, el('button.k-soft', { onclick: () => { s.gps.stop(); s.clear(); d.bus.emit('toast', { text: 'Back to the timetable estimate.' }); box.remove(); } }, 'Forget this, use the timetable'));
  show(); return box;
}
export function baySheet(d: UIDeps): HTMLElement {
  const list = el('div.k-list');
  const draw = () => { const it = getInteractables(); list.replaceChildren(...(it.length ? it.map((i) => el(`button.k-row${i.kind === 'toggle' ? '.k-switch' : ''}`, { ...(i.kind === 'toggle' ? { role: 'switch', 'aria-checked': String(i.value === true) } : {}), onclick: () => { d.interact(i.id); setTimeout(draw, 160); } }, el('div', {}, el('b', {}, i.label), el('span', {}, i.state)), i.kind === 'toggle' ? el('i') : null)) : [el('p.k-note', {}, 'You are outside the coach. Sit at the window to use the fan, lights, shutter and chai.'), el('button.k-go', { onclick: () => { d.setCamera('seat'); box.remove(); } }, 'Sit at the window')])); };
  const box = sheet('In your bay', 'You can also tap these things in the coach', list); draw(); const t = setInterval(() => { if (!box.isConnected) clearInterval(t); else if (!list.matches(':active')) draw(); }, 2500); return box;
}

// ---------- seat ----------
const SEATS = ['sleeper', 'ac3', 'ac2'], BERTH = ['lower', 'middle', 'upper', 'lower', 'middle', 'upper', 'side lower', 'side upper'];
const berths = (c: Coach) => { const l = layoutFor(c); return l.bays * l.berthsPerBay; };
/** Bay and position of a berth. AC 2 tier has another plan, so nothing is claimed for it. */
export function berthText(c: Coach, n: number): string { return c.kind === 'ac2' ? `Berth ${n}` : `Berth ${n}, ${BERTH[(n - 1) % 8]}, bay ${Math.floor((n - 1) / 8) + 1}`; }
export function seatSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const { consist, trainNo } = r.ctx.route, can = (c: Coach) => SEATS.includes(c.kind) && !!c.interior, open = consist.coaches.filter(can);
  if (!open.length) return sheet('Your seat', '', el('p.k-note', {}, 'This train has no berths to choose from. The window view uses the first coach.'));
  const cur = getSeat(); let coach = open.find((c) => c.label === cur?.coach) ?? open.find((c) => c.kind === 'sleeper') ?? open[0]; const say = el('p.k-note', { role: 'status' }), n = el<HTMLInputElement>('input.k-input', { type: 'text', inputMode: 'numeric', maxLength: 2, value: String(cur?.berth ?? 39), autocomplete: 'off', id: 'k-berth', oninput: () => check() });
  const check = () => { const v = Number(n.value), ok = Number.isInteger(v) && v >= 1 && v <= berths(coach); say.textContent = ok ? `${berthText(coach, v)} in ${coach.label}` : `${coach.label} has berths 1 to ${berths(coach)} here.`; go.disabled = !ok; return ok; };
  const go = el<HTMLButtonElement>('button.k-go', { onclick: () => { if (!check()) return; d.setCamera('seat'); d.interact('seat', `${coach.label}-${Number(n.value)}`); box.remove(); } }, 'Take me to my seat');
  const strip = () => coachStrip(consist.coaches, { note: '', selected: coach.label, can, onPick: (c) => { coach = c; check(); } }), hold = el('div', {}, strip());
  const box = sheet('Your seat', 'Coach and berth, as printed on your ticket', hold, consist.approx ? el('p.k-note', {}, 'Usual coach order, not confirmed.') : null, el('label.k-field', { htmlFor: 'k-berth' }, el('span', {}, 'Berth'), n), say, go, pnrPart());
  check(); return box;

  /** With no approved source we do not even ask for the number. */
  function pnrPart(): HTMLElement {
    const p = activeProvider(); if (!p) return el('p.k-note.k-rule', {}, PNR_TEXT.off);
    const i = el<HTMLInputElement>('input.k-input', { type: 'text', inputMode: 'numeric', autocomplete: 'off', spellcheck: false, maxLength: 13, ariaLabel: 'PNR, 10 digits', placeholder: '10-digit PNR' }), msg = el('p.k-note', { role: 'status' }, `Your PNR is sent to ${p.label} for this lookup and is not kept.`);
    const b = el<HTMLButtonElement>('button.k-soft', { onclick: async () => {
      if (!cleanPnr(i.value)) { msg.textContent = PNR_TEXT.format; return; } b.disabled = true; const x = await lookupPnr(i.value); b.disabled = false; i.value = ''; if (!x.ok) { msg.textContent = PNR_TEXT[x.reason]; return; }
      const c = open.find((y) => y.label === x.seat.coach); if (x.seat.train !== trainNo || !c) { msg.textContent = 'That booking is for another train or coach.'; return; } coach = c; n.value = String(x.seat.berth); hold.replaceChildren(strip()); check(); msg.textContent = 'Found your seat.';
    } }, 'Find my seat');
    return el('div.k-rule', {}, el('div.k-field', {}, i, b), msg);
  }
}

// ---------- stations ----------
export function stopsSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const st = r.ctx.route.stops, i = r.ctx.train.next, sim = r.sim as unknown as TrainSim;
  const list = el('div.k-list.k-line', {}, ...st.map((s, k) => row(s.name, `${Math.round(s.km)} km${k === i ? ', next stop' : ''}`, el('time', {}, istTime(k ? sim.arrivalMs(k) : sim.departureMs(0))), () => { d.setTime((k ? sim.arrivalMs(k) : sim.departureMs(0)) - 25000); d.setCamera('platform'); box.remove(); }, k === i ? '.on' : k < i ? '.past' : '')));
  const box = sheet('Stations', 'Tap one to stand on its platform as the train comes in', list); setTimeout(() => list.children[Math.max(0, i - 1)]?.scrollIntoView({ block: 'start' }), 40); return box;
}

// ---------- picture and sound ----------
const TIERS: [Tier, string, string][] = [['low', 'Light', 'Saves battery'], ['medium', 'Balanced', 'Most phones'], ['high', 'High', 'Newer phones'], ['ultra', 'Ultra', 'Computers']];
export const soundOn = () => memory.get('sound', true);
export function setSound(d: UIDeps, v: boolean) { memory.set('sound', v); d.interact('sound', v); }
export function settingsSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const g = el('div.k-two', { role: 'group', ariaLabel: 'Picture quality' });
  const draw = (now: Tier) => g.replaceChildren(...TIERS.map(([t, l, s]) => el(`button.k-soft${now === t ? '.on' : ''}`, { 'aria-pressed': String(now === t), onclick: () => { d.setTier(t); draw(t); } }, el('b', {}, l), el('span', {}, s)))); draw(r.ctx.quality.tier);
  return sheet('Picture and motion', 'Pick a lighter picture if it stutters', g, el('div.k-list', {}, toggle('Sound', 'Wheels, wind and the coach around you', soundOn(), (v) => setSound(d, v)), toggle('Auto cameras', 'Changes the view by itself now and then', cameraOptions.director, (v) => d.interact('auto-director', v)), toggle('Look by moving the phone', 'Your phone may ask for permission', cameraOptions.gyro, (v) => d.interact('gyro', v)), toggle('Less motion', 'Steadier cameras, no sway', cameraOptions.reducedMotion, (v) => d.interact('reduced-motion', v))));
}
export function moreSheet(d: UIDeps, open: (f: (x: UIDeps) => HTMLElement | null) => void, photo: () => void): HTMLElement {
  const go = (f: (x: UIDeps) => HTMLElement | null) => () => { box.remove(); open(f); }, on = soundOn();
  const box = sheet('More', '', el('div.k-list', {}, tile('phone', 'I’m on this train', 'Match it to your GPS or last station', go(onboardSheet)), tile('seat', 'My seat', 'Go to your coach and berth', go(seatSheet)), tile('photo', 'Take a photo', 'Frame it, then save or share', () => { box.remove(); photo(); }), tile(on ? 'sound' : 'mute', on ? 'Sound is on' : 'Sound is off', on ? 'Tap to turn it off' : 'Tap to turn it on', () => { setSound(d, !on); box.remove(); d.bus.emit('toast', { text: on ? 'Sound off.' : 'Sound on.' }); }), tile('tune', 'Picture and motion', 'Quality, cameras, less motion', go(settingsSheet)), tile('info', 'About and credits', 'Sources, licences, what is estimated', go(creditsSheet)))); return box;
}
