import type { Coach, CoachKind } from '../core/contracts';
import { el } from './dom';
export const KIND: Record<CoachKind, string> = { loco: 'Locomotive', eog: 'Power, luggage and guard', general: 'General, no reservation', sleeper: 'Sleeper', ac3: 'AC 3 tier', ac2: 'AC 2 tier', ac1: 'AC first class', chair: 'Chair car', pantry: 'Pantry car', emu: 'Suburban' };
/** The rake from the front. With onPick only coaches you can sit in are active. */
export function coachStrip(coaches: Coach[], o: { note: string; selected?: string; can?(c: Coach): boolean; onPick?(c: Coach): void }): HTMLElement {
  const line = el('p.k-note'), row = el('div.k-coaches', { role: 'group', ariaLabel: 'Coaches, front of the train first' });
  const say = (c: Coach) => { line.replaceChildren(el('b', {}, c.label), ` ${KIND[c.kind]}, ${coaches.indexOf(c) + 1} of ${coaches.length} from the front`); };
  const mark = (label?: string) => row.querySelectorAll<HTMLElement>('button').forEach((b) => { const on = b.dataset.c === label; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  for (const c of coaches) row.append(el(`button.k-coach.${c.kind}`, { 'data-c': c.label, ariaLabel: `${c.label}, ${KIND[c.kind]}`, disabled: !!o.can && !o.can(c), onclick: () => { mark(c.label); say(c); o.onPick?.(c); } }, c.kind === 'loco' ? 'Eng' : c.label));
  mark(o.selected); const s = coaches.find((c) => c.label === o.selected); if (s) say(s); else line.textContent = o.note;
  if (s) setTimeout(() => row.querySelector<HTMLElement>('.on')?.scrollIntoView({ block: 'nearest', inline: 'center' }), 60);
  return el('div.k-rake', {}, row, line);
}
