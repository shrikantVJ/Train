/** Paste a booking message or fill in four boxes, then go to that seat at that moment. Everything is read in the page; see src/pnr/ticket.ts for what is dropped. */
import { cleanPnr } from '../pnr';
import { parseTicket, type Ticket, type TicketClass } from '../pnr/ticket';
import type { TrainSummary } from '../core/contracts';
import { el, istTime } from './dom';
import { dayName, tr } from './i18n';
import type { UIDeps } from './index';
import { giveIntent, setGetOff } from './intent';
import { tidyName } from './names';
import { sit } from './seat';
import { sheet } from './sheet';
import { seatFor, whenFor } from './trip';

export const dayText = (iso: string) => dayName(Date.parse(`${iso}T00:00:00Z`));
const today = (ms: number) => new Date(ms + 198e5).toISOString().slice(0, 10);

export function ticketSheet(d: UIDeps): HTMLElement {
  let trains: TrainSummary[] = [], got: Ticket | null = null; const list = d.store.trains().then((t) => (trains = t)).catch(() => []), byNo = (no: string) => trains.find((t) => t.no === no);
  const area = el<HTMLTextAreaElement>('textarea.k-input.k-area', { rows: 3, placeholder: tr('Paste the booking message or ticket text here'), ariaLabel: tr('Booking message or ticket text'), autocomplete: 'off', spellcheck: false, autocapitalize: 'off' }), msg = el('p.k-note', { role: 'status' });
  const box = (label: string, props: Record<string, unknown>) => { const i = el<HTMLInputElement>('input.k-input', { type: 'text', autocomplete: 'off', spellcheck: false, ...props, oninput: () => check() }); return { i, node: el('label.k-lab', {}, el('span', {}, label), i) }; };
  const no = box(tr('Train number'), { inputMode: 'numeric', maxLength: 5, placeholder: '22102' }), date = box(tr('Date you board'), { type: 'date' }), coach = box(tr('Coach'), { maxLength: 4, placeholder: 'B3', autocapitalize: 'characters' }), berth = box(tr('Berth or seat'), { inputMode: 'numeric', maxLength: 3, placeholder: '33' });
  const found = el('p.k-pick', { hidden: true }), go = el<HTMLButtonElement>('button.k-go', { disabled: true, onclick: () => void start() }, tr('Take me to my seat'));

  const check = () => { const t = byNo(no.i.value.trim()), full = /^\d{5}$/.test(no.i.value.trim()); go.disabled = !t; found.hidden = !t && !(full && trains.length); found.replaceChildren(...(t ? [el('b', {}, `${t.no} ${tidyName(t.name)}`), el('span', {}, [date.i.value ? dayText(date.i.value) : '', coach.i.value.toUpperCase(), berth.i.value].filter(Boolean).join(', ') || tr('Add your coach and berth, or go to a window seat'))] : [tr('Train {n} is not in this timetable.', { n: no.i.value.trim() })])); };
  function read(text: string, pasted: boolean) {
    const only = cleanPnr(text.replace(/pnr|no\.?|[:.]/gi, '')); if (only) { got = null; if (pasted) area.value = ''; msg.textContent = tr('A PNR alone cannot be looked up here. No permitted railway source exists for that. Paste the whole message, or fill in the boxes below.'); return; }
    if (text.trim().length < 8) { msg.textContent = ''; return; } const t = parseTicket(text, { nowMs: Date.now(), knows: trains.length ? (n) => !!byNo(n) : undefined }), s = t.seats[0]; if (!t.train && !s) { if (pasted) msg.textContent = tr('No train or berth was found in that text. Fill in the boxes below instead.'); return; }
    got = t; if (t.train) no.i.value = t.train; if (t.date) date.i.value = t.date; coach.i.value = s?.coach ?? ''; berth.i.value = s ? String(s.berth) : ''; if (pasted) area.value = ''; // the text holds a PNR and names, so it goes as soon as it has been read
    const more = t.seats.length > 1 ? ` ${tr('{n} berths found, the first one is used.', { n: t.seats.length })}` : ''; msg.textContent = (t.status === 'waiting' ? tr('Waiting list{q}: no berth yet. You can still ride along at a window.', { q: t.queue ? ` ${t.queue}` : '' }) : t.status === 'rac' ? tr(s ? 'RAC: for now you share this side berth.' : 'RAC: no berth number yet. You can still ride along at a window.') : tr('Read. The text has been cleared.')) + more; check();
  }
  let wait = 0; area.addEventListener('paste', () => setTimeout(() => void list.then(() => read(area.value, true)), 0)); area.addEventListener('input', () => { clearTimeout(wait); wait = window.setTimeout(() => read(area.value, false), 500); });
  const clip = navigator.clipboard && 'readText' in navigator.clipboard ? el('button.k-soft.k-wide', { onclick: async () => { try { const t = await navigator.clipboard.readText(); await list; read(t, true); } catch { msg.textContent = tr('Hold your finger in the box above and choose Paste.'); area.focus(); } } }, tr('Paste')) : null;

  async function start() {
    const t = byNo(no.i.value.trim()); if (!t) return; go.disabled = true; go.textContent = tr('Finding your coach');
    try {
      const route = await d.store.route(t.no), klass: TicketClass | null = got && got.train === t.no ? got.klass : null, label = coach.i.value.trim(), b = Number(berth.i.value) || null, seat = seatFor(route.consist.coaches, { coach: label, berth: b, klass }), day = date.i.value || today(d.now()), w = whenFor(route.stops, t.days, day, got?.from ?? null, Date.now()), at = route.stops[w.stop], say: string[] = [];
      if (seat?.moved) say.push(tr('Coach {a} is not in the order used here, so you sit in {b}.', { a: label.toUpperCase(), b: seat.coach })); if (seat?.other) say.push(tr('Our plan of this coach has no berth {n}, so you have a window.', { n: b ?? 0 }));
      if (date.i.value && !w.runs) say.push(tr('This timetable does not show the train leaving on that day. Check your date.')); else if (date.i.value && !w.live) say.push(tr('Your train leaves {s} at {t} on {d}. This is that moment, estimated.', { s: at.name, t: istTime(w.boardMs), d: dayText(day) }));
      setGetOff(t.no, got?.train === t.no ? got.to : null); const ride = d.ride(), here = ride?.ctx.route.trainNo === t.no; d.setTime(w.live || !date.i.value ? null : w.boardMs - 60000); root.remove();
      if (here) { if (seat) sit(d, seat.coach, seat.berth); if (say.length) d.bus.emit('toast', { text: say.join(' ') }); return; }
      giveIntent({ train: t.no, coach: seat?.coach, berth: seat?.berth, say: say.join(' ') }); await d.openRide(t.no);
    } catch { d.bus.emit('toast', { text: tr('This train could not be loaded. Check your connection and try again.') }); go.disabled = false; go.textContent = tr('Take me to my seat'); }
  }
  const root = sheet(tr('Go to my seat'), tr('Read on this phone only. The PNR and names are never kept or sent.'), el('div.k-list.k-form', {}, area, clip, msg, el('h2', {}, tr('Or fill it in')), el('div.k-two', {}, no.node, date.node, coach.node, berth.node)), found, go); root.firstElementChild!.classList.add('k-high'); void list.then(check); return root;
}
