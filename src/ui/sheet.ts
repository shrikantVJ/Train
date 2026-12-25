import { el, type Kid } from './dom';
import { tr } from './i18n';
import { icon } from './icons';
/** Bottom sheet on a phone, side panel on a wide screen. Closes on the cross, outside, or Escape. */
export function sheet(title: string, sub: string, ...kids: Kid[]): HTMLElement {
  const before = document.activeElement as HTMLElement | null, close = () => { back.remove(); before?.focus?.({ preventScroll: true }); };
  const box = el('section.k-sheet', { role: 'dialog', ariaLabel: tr(title), tabIndex: -1 }, el('div.k-h', {}, el('div', {}, el('h1', {}, tr(title)), sub ? el('p.k-sub', {}, tr(sub)) : null), el('button.k-ib', { ariaLabel: tr('Close'), onclick: close }, icon('close'))), ...kids);
  const back = el('div.k-back', { onclick: (e: Event) => { if (e.target === back) close(); }, onkeydown: (e: Event) => { if ((e as KeyboardEvent).key === 'Escape') { e.stopPropagation(); close(); } } }, box);
  setTimeout(() => box.focus({ preventScroll: true }), 30); return back;
}
