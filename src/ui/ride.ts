import type { CameraMode, RouteData } from '../core/contracts';
import type { TrainSim } from '../sim';
import { getJson } from '../assets/files';
import { el, istTime, span } from './dom';
import { GENERATED, qualityOf, SOURCE } from './honesty';
import { dropMeets, followMeets, meetLine, meetsSheet } from './meets';
import { tr } from './i18n';
import { icon, type IconName } from './icons';
import type { UIDeps } from './index';
import { createLoading } from './loading';
import { photoMode } from './photo';
import { createRibbon } from './ribbon';
import { takeIntent } from './intent';
import { sit } from './seat';
import { factPlace, kmScale } from './scale';
import { sheet } from './sheet';
import { baySheet, dropSync, moreSheet, setSound, soundOn, sourceSheet, stopsSheet } from './sheets';

const VIEWS: [CameraMode, string, string][] = [['seat', 'Window seat', 'Your own berth'], ['door', 'Open door', 'Wind and the whole train'], ['cab', 'Driver', 'The line ahead'], ['chase', 'Alongside', 'Flying next to it'], ['trackside', 'Trackside', 'Watch it go past'], ['platform', 'Platform', 'At the next station'], ['drone', 'From above', 'The land around'], ['orbit', 'The train', 'Look at each coach']];
interface Fact { km: number; /** metres along our line */ s: number; side: number; title: string; text: string }
const QUIET = 4500;

/** Ride screen. It fades while you look out of the window and returns on touch. */
export function createRide(d: UIDeps) {
  const root = el('div', { hidden: true }), hud = el('div.k-hud'), load = createLoading(), label = el('span.k-over'), name = el('b'), sub = el('span'), badge = el('button.k-badge', { onclick: () => open(sourceSheet) }, el('i'), el('span'), icon('info', 14)), speed = el('b'), cap = el('aside.k-cap', { hidden: true }), meet = el('button.k-meet.k-fade', { hidden: true, onclick: () => open(meetsSheet) });
  const ribbon = createRibbon({ seek: (ms) => d.setTime(ms), now: () => d.setTime(null), awake: () => wake() }), open = (f: (x: UIDeps) => HTMLElement | null) => { root.querySelector('.k-back')?.remove(); const s = f(d); if (s) root.append(s); };
  const tab = (i: IconName, text: string, f: () => void) => el('button', { onclick: f }, icon(i), el('span', {}, tr(text))), viewTab = tab('view', 'View', () => open(viewSheet)), viewName = viewTab.lastElementChild as HTMLElement;
  const dock = el('nav.k-dock', { ariaLabel: tr('Ride') }, viewTab, tab('bay', 'In the bay', () => open(baySheet)), tab('stations', 'Stations', () => open(stopsSheet)), tab('photo', 'Photo', () => shoot()), tab('more', 'More', () => open((x) => moreSheet(x, open))));
  hud.append(el('div.k-shade.k-fade'), el('header.k-ridetop.k-fade', {}, el('button.k-ib.k-glass', { onclick: () => d.closeRide(), ariaLabel: tr('Back to the map') }, icon('back')), el('div.k-next', {}, label, name, sub), el('div.k-speed', {}, speed, el('span', {}, tr('km/h'))), badge), el('footer.k-foot', {}, cap, meet, el('div.k-controls.k-fade', {}, ribbon.root, dock))); root.append(hud, load.root); d.root.append(root);
  let facts: Fact[] = [], shown = -2, closed = -2, until = 0, lastT = 0, active = false, idle = 0, route: RouteData | null = null, live = true, mode: CameraMode = 'seat', told = '', lastM = 0, begun = 0;

  function viewSheet() { const box = sheet('View', '', el('div.k-views', {}, ...VIEWS.map(([m, l, s]) => el(`button.k-soft${m === mode ? '.on' : ''}`, { 'aria-pressed': String(m === mode), onclick: () => { d.setCamera(m); box.remove(); } }, el('b', {}, tr(l)), el('span', {}, tr(s)))))); return box; }
  function shoot() { root.querySelector('.k-back')?.remove(); hud.hidden = true; root.append(photoMode(d, () => { hud.hidden = false; wake(); })); }
  function wake() { idle = performance.now(); hud.classList.remove('idle'); }
  addEventListener('pointerdown', () => { if (active) wake(); }, true); addEventListener('pointermove', (e) => { if (active && e.pointerType === 'mouse') wake(); }); addEventListener('keydown', () => { if (active) wake(); });
  const showView = (m: CameraMode) => { mode = m; viewName.textContent = tr(VIEWS.find((v) => v[0] === m)?.[1] ?? 'View'); };
  d.bus.on('camera', (e) => showView(e.mode)); d.bus.on('time', (e) => { live = e.live; ribbon.live(e.live); shown = closed = -2; cap.hidden = true; }); d.bus.on('loading', (e) => { if (active) load.on(e); });

  function begin(R: RouteData, length: number, sim: TrainSim) {
    const scale = kmScale(R.stops, sim.stationS), place = factPlace(R.trainNo, scale, R.stops[R.stops.length - 1].km, length); route = R; facts = []; load.train(R.trainNo, R.stops[0].name.replace(/ (Jn|Junction)$/, ''), R.stops[R.stops.length - 1].name); ribbon.set({ route: R, length, scale, timeAt: (s) => sim.timeAt(s) }); ribbon.live(live);
    if (qualityOf(R.trainNo) === 'detailed') void getJson<Fact[]>(`data/facts_${R.trainNo}.json`).then((f) => { if (route === R) facts = f.map((x) => ({ ...x, s: place(x.km) })); }).catch(() => 0);
  }
  function caption(s: number) { const i = facts.findIndex((f) => s > f.s - 900 && s < f.s + 1500); if (i === shown) { /* long enough to read twice, then the window is yours again */ if (i >= 0 && !cap.hidden && performance.now() > until) { closed = i; cap.hidden = true; } return; } shown = i; cap.hidden = i < 0 || i === closed; if (i < 0) return; const f = facts[i]; until = performance.now() + 7000 + (f.title.length + f.text.length) * 55; const  where = f.side ? tr(f.side > 0 ? 'Look right' : 'Look left') : tr('Right here'); cap.replaceChildren(el('div', {}, el('span.k-over', {}, where), el('b', {}, f.title), el('p', {}, f.text)), el('button.k-ib', { ariaLabel: tr('Close this note'), onclick: () => { closed = i; cap.hidden = true; } }, icon('close', 18))); }

  return {
    show() { active = true; root.hidden = false; hud.hidden = true; route = null; shown = closed = -2; cap.hidden = true; load.start(); },
    hide() { active = false; root.hidden = true; dropSync(); dropMeets(); root.querySelectorAll('.k-back,.k-photo').forEach((x) => x.remove()); },
    ready() { hud.hidden = false; const want = takeIntent(d.ride()?.ctx.route.trainNo ?? ''); if (want?.coach && want.berth) sit(d, want.coach, want.berth); load.finish(); setSound(d, soundOn()); wake(); idle += 5000; begun = performance.now(); const no = route?.trainNo ?? d.ride()?.ctx.route.trainNo; if (want?.say) d.bus.emit('toast', { text: want.say }); else if (no && no !== told && qualityOf(no) === 'generated') { told = no; d.bus.emit('toast', { text: tr(GENERATED) }); } },
    update() {
      if (!active) return; const r = d.ride(), t = performance.now(); if (t - idle > QUIET && !ribbon.dragging && !root.querySelector('.k-back') && !hud.matches(':focus-visible') && !hud.querySelector(':focus-visible')) hud.classList.add('idle');
      if (!r || t - lastT < 250) return; lastT = t; const c = r.ctx, T = c.train, R = c.route; if (route !== R) begin(R, c.track.length, r.sim as TrainSim); if (c.cameraMode !== mode) showView(c.cameraMode);
      const here = R.stops[T.prev], nx = R.stops[T.next] ?? R.stops[R.stops.length - 1], in_ = span(T.etaNextMs - d.now()), at = istTime(T.etaNextMs);
      if (T.status === 'arrived') { label.textContent = tr('Arrived'); name.textContent = nx.name; sub.textContent = tr('End of the line'); } else if (T.status === 'scheduled') { label.textContent = tr('Not left yet'); name.textContent = R.stops[0].name; sub.textContent = tr('Leaves at {t}', { t: istTime(r.sim.runStartMs) }); } else if (T.status === 'halted') { label.textContent = tr('Stopped at'); name.textContent = here?.name ?? nx.name; sub.textContent = tr('Then {s} at {t}', { s: nx.name, t: at }); } else { label.textContent = tr('Next stop'); name.textContent = nx.name; sub.textContent = tr('{t}, in {d}', { t: at, d: in_ }); }
      badge.className = `k-badge ${live ? T.source : 'travel'}`; badge.children[1].textContent = live ? tr(SOURCE[T.source].short) : tr('Estimated for {t}', { t: istTime(d.now()) }); speed.textContent = String(Math.round(Math.abs(c.speed) * 3.6));
      if (hud.classList.contains('idle') === false) ribbon.update(c.visualS); if (t - lastM > 3000 && !hud.hidden) { lastM = t; if (t - begun > 6000) void followMeets(d); const line = T.status === 'arrived' ? '' : meetLine(d.now()); meet.textContent = line; meet.hidden = !line; }
      caption(c.visualS);
    },
  };
}
