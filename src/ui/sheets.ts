import type { Tier } from '../core/contracts';
import type { TrainSim } from '../sim';
import { sheet } from './sheet';
import { createLiveSync, type LiveSync } from '../sim/providers';
import { getInteractables } from '../world/interior';
import { alarmOn, alarmSheet } from './alarm';
import { keepSheet } from './keep';
import { meetsSheet } from './meets';
import { canInstall, canKeep, install } from './offline';
import { seatSheet } from './seat';
import { here, shareSheet } from './share';
import { cameraOptions } from '../app/cameras/options';
import { el, istTime, memory, type Kid } from './dom';
import { GENERATED, qualityOf, SOURCE } from './honesty';
import { LANGS, lang, setLang, tr, type Lang } from './i18n';
import { icon, type IconName } from './icons';
import type { UIDeps } from './index';
import { MAP_CREDITS } from './map';

const row = (title: string, sub: string, end: Kid, onclick?: () => void, cls = '') => el(onclick ? `button.k-row${cls}` : `div.k-row${cls}`, onclick ? { onclick } : {}, el('div', {}, el('b', {}, title), sub ? el('span', {}, sub) : null), end);
const tile = (i: IconName, title: string, sub: string, onclick: () => void) => el('button.k-row', { onclick }, icon(i), el('div', {}, el('b', {}, tr(title)), el('span', {}, tr(sub))), icon('next', 16));
const toggle = (title: string, sub: string, on: boolean, set: (v: boolean) => void) => { const b = el('button.k-row.k-switch', { role: 'switch', onclick: () => { on = !on; draw(); set(on); } }, el('div', {}, el('b', {}, tr(title)), el('span', {}, tr(sub))), el('i')); const draw = () => b.setAttribute('aria-checked', String(on)); draw(); return b; };

// ---------- about ----------
export function creditsSheet(): HTMLElement {
  const part = (h: string, ...t: string[]) => [el('h2', {}, tr(h)), ...t.map((x) => el('p', {}, tr(x)))];
  const add = canInstall() ? el('button.k-soft.k-wide', { onclick: () => { add?.remove(); void install(); } }, tr('Add Khidki to the home screen')) : null; return sheet('About Khidki', 'Khidki means window. This is the window seat.', add, el('div.k-list.k-prose', {},
    ...part('How true is it?', 'Train positions are estimates from timetables. They change to your GPS or to a station you confirm only when you ask for that.', 'Land, buildings and coaches are original work inspired by the real places. Close, not exact. On most routes the scenery and stations are generated from maps, not surveyed.'),
    ...part('Timetable', 'DataMeet Indian Railways data (CC0), from about 2016. Train 22102 uses times published in December 2026.'),
    ...part('Maps and height', String(MAP_CREDITS), 'Rail alignment: datta07/INDIAN-SHAPEFILES. Ground height: ITU-R P.1511 grid.'),
    ...part('Hills and land cover', 'Along 22102: Global Map - Global version - Version 2, Geospatial Information Authority of Japan, and GLCNMO Version 3 © Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations.'),
    ...part('Made with', 'three.js, meshoptimizer and suncalc. Type: Inter and Noto Sans (SIL Open Font License).'),
    ...part('Not official', 'Khidki is not linked to Indian Railways, IRCTC or any other train tracker. For travel decisions use the official enquiry on 139.')));
}
export function sourceSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const s = r.ctx.train.source, no = r.ctx.route.trainNo, note = (r.sim as unknown as TrainSim).note?.(d.now());
  return sheet(SOURCE[s].short, 'Where this position comes from', el('div.k-prose', {}, el('p', {}, tr(SOURCE[s].why)), note ? el('p', {}, note) : null, qualityOf(no) === 'generated' ? el('p', {}, tr(GENERATED)) : null));
}

// ---------- on board ----------
let sync: LiveSync | null = null, syncFor: unknown = null;
/** The alarm goes on using the phone's position after you leave the ride. */
export function dropSync() { if (alarmOn()) return; sync?.dispose(); sync = null; syncFor = null; }
const GPS: Record<string, string> = { off: 'Your position stays on this phone.', asking: 'Allow location if your phone asks.', searching: 'Looking for a signal. Hold the phone near the window.', on: 'Matched to the track. The ride now follows your train.', away: 'You do not seem to be near this route, so nothing was changed.', denied: 'Location is blocked for this site. Allow it in your browser, or tap a station below.', unavailable: 'This browser has no GPS. Tap a station below instead.' };
export function onboardSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; d.setTime(null);
  if (syncFor !== r.sim) { dropSync(); syncFor = r.sim; sync = createLiveSync({ route: r.ctx.route, track: r.ctx.track, sim: r.sim as unknown as TrainSim, now: d.now, bus: d.bus }); }
  const s = sync!, say = el('p.k-note', { role: 'status' }), gps = el('button.k-go', { onclick: () => { d.setTime(null); s.gps.start(); show(); } }, tr('Use my GPS')), show = () => { say.textContent = tr(GPS[s.gps.status] ?? ''); gps.textContent = ['asking', 'searching'].includes(s.gps.status) ? tr('Looking for you') : s.gps.status === 'on' ? tr('GPS is on') : tr('Use my GPS'); };
  const off = s.gps.onChange(() => { if (!box.isConnected) off(); else show(); });
  const list = el('div.k-list', {}, ...s.choices(9).map((c) => row(c.name, c.halt ? tr('{c}, a stop', { c: c.code }) : c.code, icon('next', 16), () => { const x = s.station(c.code, 'passed'); d.bus.emit('toast', { text: x.ok ? tr('Matched. You just passed {s}.', { s: c.name }) : tr('That does not fit this run. Try another station.') }); if (x.ok) box.remove(); })));
  const box = sheet('I’m on this train', 'Match the ride to where you really are', gps, say, el('h2', {}, tr('Or tap the station you just passed')), list, el('button.k-soft', { onclick: () => { s.gps.stop(); s.clear(); d.bus.emit('toast', { text: tr('Back to the timetable estimate.') }); box.remove(); } }, tr('Forget this, use the timetable')));
  show(); return box;
}
export function baySheet(d: UIDeps): HTMLElement {
  const list = el('div.k-list');
  const draw = () => { const it = getInteractables(); list.replaceChildren(...(it.length ? it.map((i) => el(`button.k-row${i.kind === 'toggle' ? '.k-switch' : ''}`, { ...(i.kind === 'toggle' ? { role: 'switch', 'aria-checked': String(i.value === true) } : {}), onclick: () => { d.interact(i.id); setTimeout(draw, 160); } }, el('div', {}, el('b', {}, tr(i.label)), el('span', {}, tr(i.state))), i.kind === 'toggle' ? el('i') : null)) : [el('p.k-note', {}, tr('You are outside the coach. Sit at the window to use the fan, lights, shutter and chai.')), el('button.k-go', { onclick: () => { d.setCamera('seat'); box.remove(); } }, tr('Sit at the window'))])); };
  const box = sheet('In your bay', 'You can also tap these things in the coach', list); draw(); const t = setInterval(() => { if (!box.isConnected) clearInterval(t); else if (!list.matches(':active')) draw(); }, 2500); return box;
}

// ---------- stations ----------
export function stopsSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const st = r.ctx.route.stops, i = r.ctx.train.next, sim = r.sim as unknown as TrainSim;
  const list = el('div.k-list.k-line', {}, ...st.map((s, k) => row(s.name, `${Math.round(s.km)} km${k === i ? `, ${tr('next stop')}` : ''}`, el('time', {}, istTime(k ? sim.arrivalMs(k) : sim.departureMs(0))), () => { d.setTime((k ? sim.arrivalMs(k) : sim.departureMs(0)) - 25000); d.setCamera('platform'); box.remove(); }, k === i ? '.on' : k < i ? '.past' : '')));
  const box = sheet('Stations', 'Tap one to stand on its platform as the train comes in', list); setTimeout(() => list.children[Math.max(0, i - 1)]?.scrollIntoView({ block: 'start' }), 40); return box;
}

// ---------- picture and sound ----------
const TIERS: [Tier, string, string][] = [['low', 'Light', 'Saves battery'], ['medium', 'Balanced', 'Most phones'], ['high', 'High', 'Newer phones'], ['ultra', 'Ultra', 'Computers']];
export const soundOn = () => memory.get('sound', true);
export function setSound(d: UIDeps, v: boolean) { memory.set('sound', v); d.interact('sound', v); }
export function settingsSheet(d: UIDeps): HTMLElement | null {
  const r = d.ride(); if (!r) return null; const g = el('div.k-two', { role: 'group', ariaLabel: tr('Picture quality') });
  const draw = (now: Tier) => g.replaceChildren(...TIERS.map(([t, l, s]) => el(`button.k-soft${now === t ? '.on' : ''}`, { 'aria-pressed': String(now === t), onclick: () => { d.setTier(t); draw(t); } }, el('b', {}, tr(l)), el('span', {}, tr(s))))); draw(r.ctx.quality.tier);
  return sheet('Picture and motion', 'Pick a lighter picture if it stutters', g, el('div.k-list', {}, toggle('Sound', 'Wheels, wind and the coach around you', soundOn(), (v) => setSound(d, v)), toggle('Auto cameras', 'Changes the view by itself now and then', cameraOptions.director, (v) => d.interact('auto-director', v)), toggle('Look by moving the phone', 'Your phone may ask for permission', cameraOptions.gyro, (v) => d.interact('gyro', v)), toggle('Less motion', 'Steadier cameras, no sway', cameraOptions.reducedMotion, (v) => d.interact('reduced-motion', v))));
}
/** The page starts again in the new language. On a ride it comes back to the same place, view and time. */
export function languageSheet(d: UIDeps): HTMLElement {
  const go = (l: Lang) => { if (l === lang()) { box.remove(); return; } setLang(l); const at = here(d), page = location.pathname, q = new URLSearchParams(location.search).get('q'), keep = q ? `q=${q}` : ''; location.href = !at ? `${page}${keep && `?${keep}`}` : Math.abs(d.now() - Date.now()) < 5000 ? `${page}?train=${at.m.train}&cam=${at.m.cam}${keep && `&${keep}`}` : at.link + (keep && `&${keep}`); };
  const box = sheet('Language', '', el('div.k-list', {}, ...LANGS.map(([l, n]) => el(`button.k-row${l === lang() ? '.on' : ''}`, { lang: l, 'aria-pressed': String(l === lang()), onclick: () => go(l) }, el('div', {}, el('b', {}, n))))), el('p.k-note', {}, tr('Names of stations and notes along the way stay in English.'))); return box;
}
export function moreSheet(d: UIDeps, open: (f: (x: UIDeps) => HTMLElement | null) => void): HTMLElement {
  const go = (f: (x: UIDeps) => HTMLElement | null) => () => { box.remove(); open(f); }, on = soundOn();
  const no = d.ride()?.ctx.route.trainNo ?? '';
  const box = sheet('More', '', el('div.k-list', {}, tile('phone', 'I’m on this train', 'Match it to your GPS or last station', go(onboardSheet)), tile('seat', 'My seat', 'Go to your coach and berth', go((x) => seatSheet(x))), tile('bell', 'Wake me before my station', alarmOn() ? 'The alarm is on' : 'Pick a stop and how many minutes before', go((x) => alarmSheet(x, () => open(onboardSheet)))), tile('cross', 'Trains you will meet', 'Which, when and where', go(meetsSheet)), tile('share', 'Share this moment', 'A photo and a link to this place and time', go((x) => shareSheet(x))), canKeep() ? tile('save', 'Save this ride for no signal', 'Keep it on your phone', go((x) => keepSheet(x, no))) : null, tile(on ? 'sound' : 'mute', on ? 'Sound is on' : 'Sound is off', on ? 'Tap to turn it off' : 'Tap to turn it on', () => { setSound(d, !on); box.remove(); d.bus.emit('toast', { text: tr(on ? 'Sound off.' : 'Sound on.') }); }), tile('tune', 'Picture and motion', 'Quality, cameras, less motion', go(settingsSheet)), tile('globe', 'Language', LANGS.find(([l]) => l === lang())![1], go(languageSheet)), tile('info', 'About and credits', 'Sources, licences, what is estimated', go(creditsSheet)))); return box;
}
