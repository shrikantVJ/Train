import { el, memory } from './dom';
import { tr } from './i18n';
import { progressOf } from './progress';
/** Plain words for what is arriving, from asset names. */
const STEPS: [RegExp, string][] = [[/route/, 'Reading the route'], [/^(int_|prop|people|chai|bottle|phone)/, 'Preparing your coach'], [/^(wap|wag|lhb|icf|vande|emu|bogie|loco)/, 'Coupling the coaches'], [/^(stn|bld|station|platform)/, 'Setting out the stations'], [/^(tree|veg|palm|grass|bush|crop|rock|neem|banyan)/, 'Planting the trees'], [/^(track|ohe|sleeper|rail|bridge|signal)/, 'Laying the track']];
export const stepFor = (label: string) => STEPS.find(([r]) => r.test(label))?.[1] ?? 'Bringing in the light and land';

export function createLoading() {
  const no = el('em'), from = el('b'), to = el('b'), step = el('p', { role: 'status' }), files = el('span'), bar = el('i'), track = el('div.k-bar', { role: 'progressbar', ariaLabel: tr('Loading the ride'), 'aria-valuemin': 0, 'aria-valuemax': 100 }, bar);
  const root = el('div.k-load', {}, el('div.k-ticket', {}, el('div.k-tk', {}, el('span', {}, tr('Window seat')), no), el('div.k-tk2', {}, from, el('span', {}, tr('to')), to), el('div.k-cut'), step, track, files)); let best = 0, done = 0, expected = 90;
  return {
    root,
    start() { best = done = 0; expected = memory.get('files', 90); root.classList.remove('out'); no.textContent = ''; from.textContent = tr('Finding'); to.textContent = tr('your seat'); (from.nextElementSibling as HTMLElement).hidden = true; step.textContent = tr('Reading the route'); files.textContent = ''; this.set(0.02); },
    train(n: string, a: string, b: string) { no.textContent = n; from.textContent = a; to.textContent = b; (from.nextElementSibling as HTMLElement).hidden = false; },
    set(p: number) { best = p; bar.style.width = `${p * 100}%`; track.setAttribute('aria-valuenow', String(Math.round(p * 100))); },
    on(e: { done: number; total: number; label: string }) { if (root.classList.contains('out')) return; done = e.done; step.textContent = tr(stepFor(e.label)); files.textContent = e.total > 1 ? tr('{n} pieces in place. The first visit is the longest.', { n: e.done }) : ''; this.set(progressOf(e.done, e.total, expected, best)); },
    finish() { if (done > 5) memory.set('files', done); this.set(1); setTimeout(() => root.classList.add('out'), 120); },
  };
}
