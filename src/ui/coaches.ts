import type { Coach, CoachKind } from '../core/contracts';
import { el } from './dom';
import { tr } from './i18n';
import { planId } from './seatplan';
export const KIND: Record<CoachKind, string> = { loco: 'Locomotive', eog: 'Power, luggage and guard', general: 'General, no reservation', sleeper: 'Sleeper', ac3: 'AC 3 tier', ac2: 'AC 2 tier', ac1: 'AC first class', chair: 'Chair car', pantry: 'Pantry car', emu: 'Suburban' };
/** D coaches and locals share the plain second class body, but not its rules. */
/** Trainsets and locals have no engine: their first car carries the driver and passengers. */
const engine = (c: Coach) => c.kind === 'loco' && !/^(vande|emu)_/.test(c.asset), drives = (c: Coach) => /^(vande_dtc|emu_motor)$/.test(c.asset);
const kindOf = (c: Coach) => { if (drives(c)) return tr('Driving car, cab at the end'); const p = planId(c); return tr(p === 'second' ? 'Second sitting, numbered seats' : p === 'suburban' ? 'Suburban' : KIND[c.kind]); };
/** The rake from the front. With onPick only coaches you can sit in are active. */
export function coachStrip(coaches: Coach[], o: { note: string; selected?: string; can?(c: Coach): boolean; onPick?(c: Coach): void }): HTMLElement {
  const line = el('p.k-note'), row = el('div.k-coaches', { role: 'group', ariaLabel: tr('Coaches, front of the train first') });
  const say = (c: Coach) => { line.replaceChildren(el('b', {}, c.label), ` ${kindOf(c)}. ${tr('{i} of {n} from the front', { i: coaches.indexOf(c) + 1, n: coaches.length })}`); };
  const mark = (label?: string) => row.querySelectorAll<HTMLElement>('button').forEach((b) => { const on = b.dataset.c === label; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  for (const c of coaches) row.append(el(`button.k-coach.${c.kind}`, { 'data-c': c.label, ariaLabel: `${c.label}, ${kindOf(c)}`, disabled: !!o.can && !o.can(c), onclick: () => { mark(c.label); say(c); o.onPick?.(c); } }, engine(c) ? tr('Eng') : c.label));
  mark(o.selected); const s = coaches.find((c) => c.label === o.selected); if (s) say(s); else line.textContent = tr(o.note);
  if (s) setTimeout(() => row.querySelector<HTMLElement>('.on')?.scrollIntoView({ block: 'nearest', inline: 'center' }), 60);
  return el('div.k-rake', {}, row, line);
}
