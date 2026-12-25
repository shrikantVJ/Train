/**
 * Wake me before my station. It needs this page open and the screen on, because a web page cannot wake a locked phone; every screen here says so.
 * The time comes from the ride's own estimate, moved by GPS or by a station you confirmed.
 */
import type { RouteData } from '../core/contracts';
import type { TrainSim } from '../sim';
import { el, istTime, memory, span } from './dom';
import { tr } from './i18n';
import { icon } from './icons';
import type { UIDeps } from './index';
import { getOff } from './intent';
import { sheet } from './sheet';
import { stopIndex } from './trip';

/** Minutes left until it should ring, never on a run other than the one it was set for. Pure, for the tests. */
export interface Watch { runDate: string; stop: number; before: number; eta: number; rung: boolean }
export function tick(w: Watch, sim: Pick<TrainSim, 'runDate' | 'arrivalMs'>, now: number): 'wait' | 'ring' { if (sim.runDate === w.runDate) w.eta = sim.arrivalMs(w.stop); return !w.rung && now >= w.eta - w.before * 60000 ? 'ring' : 'wait'; }

interface Live extends Watch { sim: TrainSim; route: RouteData }
let on: Live | null = null, timer = 0, lock: { release(): Promise<void> } | null = null, ac: AudioContext | null = null, chip: HTMLElement | null = null, ringing: HTMLElement | null = null, noise = 0;
export const alarmOn = () => !!on;
const hold = async () => { if (!on || document.hidden) return; try { lock = await (navigator as never as { wakeLock?: { request(t: string): Promise<{ release(): Promise<void> }> } }).wakeLock?.request('screen') ?? null; } catch { lock = null; } };
const name = (w: Live) => w.route.stops[w.stop].name;
/** A soft rising chime that grows over half a minute, and three short buzzes. */
function chime(level: number) {
  if (ac) { void ac.resume(); const t = ac.currentTime; [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => { const o = ac!.createOscillator(), g = ac!.createGain(), at = t + i * 0.22; o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(level, at + 0.03); g.gain.exponentialRampToValueAtTime(0.0008, at + 1.1); o.connect(g).connect(ac!.destination); o.start(at); o.stop(at + 1.2); }); }
  try { navigator.vibrate?.([350, 150, 350, 150, 500]); } catch { /* not allowed or not there */ }
}
function quiet() { clearInterval(noise); try { navigator.vibrate?.(0); } catch { /* nothing to stop */ } ringing?.remove(); ringing = null; }
export function stopAlarm() { quiet(); clearInterval(timer); document.removeEventListener('visibilitychange', wakeUp); void lock?.release().catch(() => 0); lock = null; void ac?.close().catch(() => 0); ac = null; chip?.remove(); chip = null; on = null; }
let wakeUp = () => {};

function start(d: UIDeps, w: Live) {
  stopAlarm(); on = w; try { ac = new AudioContext(); /* a silent tone keeps the sound output open until it is needed */ const o = ac.createOscillator(), g = ac.createGain(); g.gain.value = 0.0001; o.connect(g).connect(ac.destination); o.start(); } catch { ac = null; }
  chip = el('button.k-chip', { onclick: () => { d.root.querySelectorAll('.k-back').forEach((x) => x.remove()); if (on) d.root.append(setSheet(d, on)); } }, icon('bell', 16), el('span')); d.root.append(chip);
  const look = () => { if (!on) return; const left = on.eta - Date.now(); chip!.lastElementChild!.textContent = left > 0 ? `${span(left)}, ${name(on)}` : name(on); chip!.setAttribute('aria-label', tr('Alarm for {s}', { s: name(on) })); if (tick(on, on.sim, Date.now()) === 'ring') { on.rung = true; ring(d); } };
  wakeUp = () => { if (!document.hidden) { void hold(); look(); } }; document.addEventListener('visibilitychange', wakeUp); void hold(); timer = window.setInterval(look, 1000); look();
}
function ring(d: UIDeps) {
  document.querySelector('.k-dark')?.remove(); d.pause(false); if (!on) return; const w = on, left = w.eta - Date.now(); let level = 0.12;
  ringing = el('div.k-ring', { role: 'alertdialog', ariaLabel: tr('Time to wake up') }, el('div', {}, icon('bell', 44), el('h1', {}, name(w)), el('p', {}, left > 45000 ? tr('In about {t}, at {c}.', { t: span(left), c: istTime(w.eta) }) : tr('You should be there about now.')), el('p.k-note', {}, tr('Estimated. Look out for the name board before you get off.'))), el('div', {}, el('button.k-go', { onclick: () => stopAlarm() }, tr('I am awake')), left > 6 * 60000 ? el('button.k-soft.k-wide', { onclick: () => { quiet(); w.before = Math.max(1, Math.floor(left / 60000) - 5); w.rung = false; } }, tr('Ring again in 5 minutes')) : null)); d.root.append(ringing); chime(level); noise = window.setInterval(() => { level = Math.min(0.7, level * 1.25); chime(level); }, 2600);
}
/** Black screen with the time, so the phone can lie beside you with little light and little battery. */
function dark(d: UIDeps) {
  const time = el('b'), sub = el('span'), box = el('div'), root = el('div.k-dark', { role: 'button', tabIndex: 0, ariaLabel: tr('Dark screen. Tap to come back'), onclick: () => leave() }, box); box.append(time, sub, el('small', {}, tr('Tap to come back'))); const leave = () => { clearInterval(t); root.remove(); d.pause(false); };
  const draw = () => { if (!root.isConnected) { clearInterval(t); return; } const m = Math.floor(Date.now() / 60000); time.textContent = istTime(Date.now()); sub.textContent = on ? tr('{s} in {t}, estimated', { s: name(on), t: span(Math.max(0, on.eta - Date.now())) }) : ''; box.style.transform = `translate(${((m * 37) % 41) - 20}px,${((m * 53) % 121) - 60}px)`; /* moves a little each minute so no pixel stays lit */ }; const t = window.setInterval(draw, 5000); d.root.append(root); d.pause(true); draw();
}

export function alarmSheet(d: UIDeps, gps?: () => void): HTMLElement | null {
  const r = d.ride(); if (on) return setSheet(d, on); if (!r) return null; d.setTime(null); const sim = r.sim as unknown as TrainSim, route = r.ctx.route, now = Date.now(); sim.state(now);
  const ahead = route.stops.map((s, i) => ({ s, i, eta: sim.arrivalMs(i) })).filter((x) => x.i > 0 && x.eta > now + 60000); if (!ahead.length || sim.runStartMs > now + 24 * 3600000) return sheet(tr('Wake me'), '', el('p.k-note', {}, tr('This train is not running now, so there is no arrival to wait for.')));
  const code = getOff(route.trainNo), want = stopIndex(route.stops, code); let i = ahead.find((x) => x.i === want)?.i ?? ahead[ahead.length - 1].i, before = memory.get('before', 15); const list = el('div.k-list'), mins = el('div.k-chips', { role: 'group', ariaLabel: tr('Minutes before') }), say = el('p.k-pick', { role: 'status' });
  const draw = () => { const eta = sim.arrivalMs(i), at = eta - before * 60000; mins.replaceChildren(...[5, 10, 15, 20, 30].map((m) => el(`button${m === before ? '.on' : ''}`, { 'aria-pressed': String(m === before), onclick: () => { before = m; memory.set('before', m); draw(); } }, tr('{n} min', { n: m })))); say.replaceChildren(el('b', {}, at <= Date.now() ? tr('That is right now. Pick fewer minutes.') : tr('Rings at about {t}', { t: istTime(at) })), el('span', {}, tr('{s} is expected at {t}. Estimated.', { s: route.stops[i].name, t: istTime(eta) }))); go.disabled = at <= Date.now(); list.querySelectorAll<HTMLElement>('button').forEach((b) => { const v = b.dataset.i === String(i); b.classList.toggle('on', v); b.setAttribute('aria-pressed', String(v)); }); };
  const go = el<HTMLButtonElement>('button.k-go', { onclick: () => { start(d, { runDate: sim.runDate, stop: i, before, eta: sim.arrivalMs(i), rung: false, sim, route }); box.remove(); d.root.append(setSheet(d, on!)); } }, tr('Set the alarm'));
  list.append(...ahead.map((x) => el('button.k-row', { 'data-i': x.i, onclick: () => { i = x.i; draw(); } }, el('div', {}, el('b', {}, x.s.name)), el('time', {}, istTime(x.eta)))));
  const box = sheet(tr('Wake me'), tr('Before you arrive at'), list, el('h2', {}, tr('Minutes before')), mins, say, gps ? el('button.k-link', { onclick: () => { box.remove(); gps(); } }, tr('More exact with my GPS or the last station')) : null, go); box.firstElementChild!.classList.add('k-high'); draw(); setTimeout(() => list.querySelector('.on')?.scrollIntoView({ block: 'center' }), 60); return box;
}
function setSheet(d: UIDeps, w: Live): HTMLElement {
  const src = w.sim.state(Date.now()).source, box = sheet(tr('Alarm for {s}', { s: name(w) }), tr('Rings at about {t}, {n} min before.', { t: istTime(w.eta - w.before * 60000), n: w.before }), el('div.k-prose', {}, el('p', {}, tr('Keep this page open with the screen on. If you lock the phone, close the page or go to another app, it may not ring.')), el('p', {}, tr(src === 'timetable' ? 'The arrival time is estimated from the timetable. The train can be early or late, so do not rely on this alone for an important stop.' : 'The arrival time follows your position and is still estimated.')), el('p', {}, tr('Turn the volume up now. Plug in the phone if you can.'))), el('button.k-go', { onclick: () => { box.remove(); dark(d); } }, tr('Dark screen')), el('div.k-two', {}, el('button.k-soft', { onclick: () => { chime(0.35); } }, tr('Test the sound')), el('button.k-soft', { onclick: () => { stopAlarm(); box.remove(); } }, tr('Turn the alarm off')))); return box;
}
