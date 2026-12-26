import type { Stop, TrainSummary } from '../core/contracts';
import { typicalConsist } from '../data/consists';
import type { Network } from '../data/network';
import { coachStrip } from './coaches';
import { el, hm, istMin, memory, num, runDays, spanMin, type Kid } from './dom';
import { GENERATED, qualityOf, timetableNote } from './honesty';
import { icon } from './icons';
import type { UIDeps } from './index';
import { createMap, MAP_CREDITS, type MapView } from './map';
/** Stands in for the map on a browser without WebGL, so search and timetables still work. */
const flatMap = (): MapView => ({ show() {}, hide() {}, update() {}, focusTrain: () => Promise.resolve(), clear() {}, setInsets() {}, follow() {}, home() {}, setFilter() {}, flyTo() {}, running: () => 0, ready: Promise.resolve(), dispose() {} });
import { Directory, type Call, type Place } from './places';
import { whereNow } from './running';
import { tr } from './i18n';
import { beforeRide, dataLine, keepSheet } from './keep';
import { tidyName } from './names';
import { timetable } from './net';
import { canKeep } from './offline';
import { seatSheet } from './seat';
import { creditsSheet, languageSheet } from './sheets';
import { ticketSheet } from './ticket';

const FEATURED = ['22102', '12123', '26401', '10103', '12779', '12301', '22436', '12951'], WIDE = 760;
const tidy = tidyName;
type Tab = 'featured' | 'saved' | 'near';

/** Map screen: search, pick a train, read its sheet, board it. */
export function createHome(d: UIDeps) {
  const root = el('div.k-home'), host = el('div.k-map'), panel = el('section.k-sheet.k-main', { ariaLabel: tr('Trains') }), body = el('div.k-body'), count = el('small', { role: 'status' }, tr('Finding trains'));
  let map: MapView | null = null, trains: TrainSummary[] = [], dir: Directory | null = null, open: string | null = null, back: () => void = home, last = 0, on = false, tab: Tab = 'featured', redraw: (() => void) | null = null, from: Place | null = null, to: Place | null = null;
  const minute = () => istMin(d.now()) % 1440, saved = () => memory.get<string[]>('saved', []);

  // ---------- panel: three heights on a phone, dragged by its grip ----------
  type Size = 'peek' | 'half' | 'tall'; let size: Size = 'half'; const setSize = (s: Size) => { size = s; panel.dataset.size = s; panel.style.height = ''; grip.setAttribute('aria-expanded', String(s === 'tall')); };
  const grip = el('button.k-grip', { ariaLabel: tr('Make this panel taller or shorter'), onclick: () => { if (!moved) setSize(size === 'tall' ? 'half' : 'tall'); } }); let y0 = 0, h0 = 0, moved = false;
  grip.addEventListener('pointerdown', (e) => { y0 = e.clientY; h0 = panel.offsetHeight; moved = false; grip.setPointerCapture(e.pointerId); });
  grip.addEventListener('pointermove', (e) => { if (!h0) return; if (Math.abs(e.clientY - y0) > 6) moved = true; if (moved) panel.style.height = `${Math.max(110, Math.min(innerHeight - 70, h0 + y0 - e.clientY))}px`; });
  const drop = () => { if (!h0) return; h0 = 0; if (moved) { const f = panel.offsetHeight / innerHeight; setSize(f < 0.3 ? 'peek' : f < 0.68 ? 'half' : 'tall'); } }; grip.addEventListener('pointerup', drop); grip.addEventListener('pointercancel', drop);
  panel.append(grip, body); root.append(host, el('header.k-top', {}, el('div.k-brand', {}, 'Khidki', count), el('button.k-ib.k-glass', { ariaLabel: tr('Language'), onclick: () => root.append(languageSheet(d)) }, icon('globe')), el('button.k-ib.k-glass', { ariaLabel: tr('About and credits'), onclick: () => root.append(creditsSheet()) }, icon('info'))), panel); d.root.append(root); setSize('half');
  const place = (s: string, code: string) => dir?.short(code) ?? s, route = (t: TrainSummary) => tr('{a} to {b}', { a: place(t.from, t.from), b: place(t.to, t.to) });

  // ---------- rows ----------
  const trainRow = (t: TrainSummary, time: Kid, sub = route(t)) => el('button.k-row', { onclick: () => void pick(t.no) }, el('div', {}, el('b', {}, tidy(t.name)), el('span', {}, el('em', {}, t.no), sub)), time);
  const depRow = (t: TrainSummary) => trainRow(t, el('time', {}, hm(t.depMin)));
  const callRow = (c: Call) => trainRow(c.t, c.to === undefined ? el('time', {}, hm(c.at)) : el('time', {}, tr('{a} to {b}', { a: hm(c.at), b: hm(c.to) }), el('span', {}, spanMin(c.to - c.at))), tr('{a} to {b}', { a: c.from, b: c.dest }));
  const placeRow = (p: Place, f: () => void, end?: string) => el('button.k-row', { onclick: f }, icon('stations', 20), el('div', {}, el('b', {}, p.label), el('span', {}, p.sub)), end ? el('time', {}, end) : null);
  const note = (t: string) => el('p.k-note', {}, tr(t)), head = (t: string) => el('h2', {}, tr(t));
  const title = (h: string, sub: string, f: () => void, end?: Kid) => el('div.k-h', {}, el('button.k-ib', { ariaLabel: tr('Back'), onclick: f }, icon('back')), el('div', {}, el('h1', {}, tr(h)), sub ? el('p.k-sub', {}, sub) : null), end ?? null);
  const set = (...k: Kid[]) => { body.replaceChildren(...(k.filter(Boolean) as Node[])); body.scrollTop = 0; };
  const field = (value: string, placeholder: string, label: string) => el<HTMLInputElement>('input.k-input', { type: 'text', value, placeholder: tr(placeholder), ariaLabel: tr(label), autocomplete: 'off', spellcheck: false, enterKeyHint: 'search', onfocus: () => { if (size !== 'tall' && innerWidth < WIDE) setSize('tall'); } });

  // ---------- search ----------
  let query = '';
  function home() {
    open = null; back = home; map?.clear(); if (size === 'peek') setSize('half');
    const input = field(query, 'Train, station or city', 'Search trains, stations and cities'), list = el('div.k-list'); input.type = 'search';
    const quick = el('div.k-two.k-quick', {}, el('button.k-soft', { onclick: () => root.append(ticketSheet(d)) }, icon('ticket', 20), tr('I have a ticket')), el('button.k-soft', { onclick: () => between() }, icon('swap', 20), tr('Between stations')));
    const tabs = el('div.k-tabs', { role: 'group', ariaLabel: tr('Lists') }), draw = () => {
      query = input.value; const q = query.trim(); tabs.hidden = quick.hidden = !!q; tabs.replaceChildren(...([['featured', 'Good rides'], ['saved', 'Saved'], ['near', 'Near me']] as [Tab, string][]).map(([k, l]) => el(`button${k === tab ? '.on' : ''}`, { 'aria-pressed': String(k === tab), onclick: () => { tab = k; draw(); } }, tr(l))));
      if (!trains.length) { list.replaceChildren(note('Reading the timetable')); return; }
      if (q) { const P = dir?.places(q, /^\d/.test(q) ? 0 : 5) ?? [], T = dir?.trains(q) ?? []; list.replaceChildren(...(P.length ? [head('Stations'), ...P.map((p) => placeRow(p, () => station(p)))] : []), ...(T.length ? [P.length ? head(tr('Trains')) : '', ...T.map(depRow)] : []), ...(P.length || T.length ? [] : [note('Nothing matches. Try a train number, or a city such as Nagpur.')])); return; }
      if (tab === 'near') { near(list); return; }
      const want = tab === 'saved' ? saved() : FEATURED, r = want.map((n) => trains.find((t) => t.no === n)).filter((t): t is TrainSummary => !!t); list.replaceChildren(...(r.length ? r.map(depRow) : [note('No saved trains yet. Open a train and tap the star.')]));
    };
    input.addEventListener('input', draw); redraw = draw; set(el('div.k-find', {}, icon('search', 20), input), quick, tabs, list); draw();
  }
  let here: { place: Place; km: number }[] | null = null;
  function near(list: HTMLElement) {
    if (here) { list.replaceChildren(...here.map((x) => placeRow(x.place, () => station(x.place), `${x.km < 10 ? x.km.toFixed(1) : Math.round(x.km)} km`))); return; }
    const say = note('Your location is used once, on this phone, to list the closest stations.');
    list.replaceChildren(say, el('button.k-soft', { onclick: () => { if (!navigator.geolocation) { say.textContent = tr('This browser cannot share a location.'); return; } say.textContent = tr('Looking for you'); navigator.geolocation.getCurrentPosition((p) => { here = dir?.near(p.coords.latitude, p.coords.longitude) ?? null; if (tab === 'near' && list.isConnected) near(list); }, () => { say.textContent = tr('No location came back. You can search for your station instead.'); }, { timeout: 15000, maximumAge: 300000 }); } }, tr('Find stations near me')));
  }
  function station(p: Place) { open = null; redraw = null; map?.clear(); const calls = dir?.at(p, minute()) ?? []; const i = dir && p.st.length ? p.st[0] : -1; if (i >= 0 && net) map?.flyTo(net.lat[i], net.lon[i], 3.2); back = () => station(p); set(title(p.label, p.sub, home), el('button.k-soft', { onclick: () => { from = p; to = null; between(); } }, tr('Trains from here to another station')), head('Next trains, by timetable'), el('div.k-list', {}, ...(calls.length ? calls.map(callRow) : [note('No trains stop here in this timetable.')]), note('From an open timetable of about 2016. Not every train runs every day.'))); }
  function between() {
    open = null; redraw = null; map?.clear(); back = between; const list = el('div.k-list'), a = field(from?.label ?? '', tr('From'), 'From station or city'), b = field(to?.label ?? '', 'To', 'To station or city');
    const result = () => { if (!from || !to || !dir) { list.replaceChildren(note(from ? 'Now choose where you are going.' : 'Choose where you start. A city covers all its main stations.')); return; } const r = dir.between(from, to, minute()); list.replaceChildren(head(r.length ? tr('{n} direct trains, next first', { n: `${r.length}${r.length === 60 ? '+' : ''}` }) : 'No direct train in this timetable'), ...r.map(callRow), note('From an open timetable of about 2016. Not every train runs every day.')); };
    const wire = (i: HTMLInputElement, put: (p: Place | null) => void, then: () => void) => i.addEventListener('input', () => { put(null); const P = dir?.places(i.value, 8) ?? []; list.replaceChildren(...(P.length ? P.map((p) => placeRow(p, () => { put(p); i.value = p.label; then(); })) : [note(i.value.length < 2 ? 'Type a station or a city.' : 'No station matches.')])); });
    wire(a, (p) => { from = p; }, () => { result(); if (!to) b.focus(); }); wire(b, (p) => { to = p; }, () => { result(); b.blur(); });
    set(title('Between two stations', '', () => { query = ''; home(); }), el('div.k-pair', {}, a, b, el('button.k-ib', { ariaLabel: tr('Swap from and to'), onclick: () => { [from, to] = [to, from]; between(); } }, icon('swap'))), list); result();
  }

  // ---------- one train ----------
  async function pick(no: string) {
    const t = trains.find((x) => x.no === no); if (!t) return; if (open === no) return; open = no; redraw = null; void map?.focusTrain(no); if (innerWidth < WIDE) setSize('half'); set(title(tidy(t.name), `${t.no}, ${route(t)}`, leave), note('Reading its stops'));
    let stops: Stop[] = []; try { stops = await d.store.stops(no); } catch { /* the sheet can still board */ } if (open === no) sheetFor(t, stops);
  }
  function leave() { const b = back; back = home; open = null; map?.clear(); b(); }
  function sheetFor(t: TrainSummary, stops: Stop[]) {
    const star = el('button.k-ib.k-star', { onclick: () => { const s = saved(), had = s.includes(t.no); memory.set('saved', had ? s.filter((x) => x !== t.no) : [t.no, ...s]); mark(); } }, icon('star')), mark = () => { const v = saved().includes(t.no); star.classList.toggle('on', v); star.setAttribute('aria-pressed', String(v)); star.setAttribute('aria-label', v ? tr('Remove from saved') : tr('Save this train')); }; mark();
    const A = stops[0], Z = stops[stops.length - 1], bar = el('i'), stat = el('div.k-stats'), list = el('div.k-line'), say = el('p.k-note', { hidden: true }, tr(timetableNote(t.no))), badge = el('button.k-badge', { 'aria-expanded': 'false', onclick: () => { say.hidden = !say.hidden; badge.setAttribute('aria-expanded', String(!say.hidden)); } }, el('i'), el('span'), icon('info', 16)), con = typicalConsist(t.type, t), strip = el('div', {}, coachStrip(con.coaches, { note: 'Usual order for this kind of train, not confirmed.' })), go = el<HTMLButtonElement>('button.k-go', { onclick: () => void beforeRide(d, t.no, root, () => { go.disabled = true; void d.openRide(t.no).catch(() => d.bus.emit('toast', { text: tr('This train could not be loaded. Check your connection and try again.') })).finally(() => { go.disabled = false; }); }) }, tr('Board this train'));
    const box = (big: string, small: string) => el('div', {}, el('b', {}, big), el('span', {}, small));
    const draw = () => {
      const w = whereNow(stops, t.days, d.now()), run = w?.state === 'running'; badge.children[1].textContent = run ? tr('Estimated position') : tr('Not running now'); badge.classList.toggle('off', !run); bar.style.width = `${(w?.frac ?? 0) * 100}%`;
      stat.replaceChildren(...(!w ? [] : run ? [box(w.halted ? tr('Stopped') : `${Math.round(w.kmh)} ${tr('km/h')}`, w.halted ? tr('by timetable') : tr('average here')), box(w.halted ? stops[w.prev].name : stops[w.next].name, w.halted ? tr('At station') : tr('Next stop')), box(w.halted ? spanMin(w.inMin) : hm(stops[w.next].arr ?? 0), w.halted ? tr('until it leaves') : tr('in {t}', { t: spanMin(w.inMin) }))] : [box(hm(t.depMin), tr('Leaves')), box(A?.name ?? '', tr('From')), box(w.inMin > 1440 ? tr('{d} d {h} h', { d: Math.floor(w.inMin / 1440), h: Math.round((w.inMin % 1440) / 60) }) : spanMin(w.inMin), tr('until it leaves'))]));
      [...list.children].forEach((r, i) => { r.classList.toggle('past', !!run && i <= w!.prev && !(w!.halted && i === w!.prev)); r.classList.toggle('on', !!run && i === (w!.halted ? w!.prev : w!.next)); });
    };
    list.append(...stops.map((s) => { const m = s.arr ?? s.dep ?? 0, day = Math.floor(m / 1440), wait = s.arr !== null && s.dep !== null ? s.dep - s.arr : 0; return el('div.k-row', {}, el('div', {}, el('b', {}, s.name), el('span', {}, `${num(s.km)} km${wait > 1 ? `, ${tr('stops {m} min', { m: wait })}` : ''}`)), el('time', {}, hm(m), day ? el('span', {}, tr('day {n}', { n: day + 1 })) : null)); }));
    if (qualityOf(t.no) === 'detailed') void d.store.route(t.no).then((r) => { if (open === t.no) strip.replaceChildren(coachStrip(r.consist.coaches, { note: r.consist.approx ? 'Usual order for this train, not confirmed.' : 'Coach order from public listings, December 2026. Front first.' })); }).catch(() => 0);
    draw(); redraw = draw; const data = el('button.k-data', { hidden: true, onclick: () => root.append(keepSheet(d, t.no)) }, icon('save', 18), el('span')); if (canKeep()) void dataLine(d, t.no).then((x) => { if (x && open === t.no) { data.lastElementChild!.textContent = x; data.hidden = false; } });
    set(title(tidy(t.name), '', leave, star), el('div.k-lead', {}, el('em', {}, t.no), badge), say, A && Z ? el('div.k-trip', {}, el('div', {}, el('b', {}, hm(A.dep ?? 0)), el('span', {}, dir?.short(A.code) ?? A.name)), el('div', {}, el('span', {}, `${spanMin(t.durMin)}, ${num(Z.km)} km`), el('div.k-bar', {}, bar)), el('div', {}, el('b', {}, hm(Z.arr ?? 0)), el('span', {}, dir?.short(Z.code) ?? Z.name))) : null, stat, el('div.k-act', {}, go, el('button.k-soft', { onclick: () => root.append(seatSheet(d, t.no)) }, tr('Choose seat'))), data, qualityOf(t.no) === 'generated' ? note(GENERATED) : null, head('Coaches'), strip, head(tr('{n} stops', { n: stops.length })), note(runDays(t.days)), list);
  }

  let net: Network | null = null;
  return {
    async show() {
      on = true; root.hidden = false;
      if (!map) {
        try { map = createMap({ root: host, bus: d.bus, store: d.store, now: d.now, insets: () => (innerWidth < WIDE ? { bottom: Math.min(panel.offsetHeight, innerHeight * 0.62), top: 70 } : { left: panel.offsetWidth + 30, top: 20 }), onSelect: (no) => { if (no) { back = home; void pick(no); } else leave(); }, onStation: (code) => { const p = dir?.byCode(code); if (p) station(p); } }); } catch (e) { console.error('[map]', e); map = flatMap(); d.bus.emit('toast', { text: tr('This browser has no 3D graphics, so the map and rides will not show here. Search still works.') }); }
        home(); map.show();
        try { trains = await d.store.trains(); } catch { count.textContent = tr('The timetable did not load. Check your connection.'); return; } redraw?.();
        try { net = await timetable(); dir = new Directory(net); redraw?.(); } catch (e) { console.warn('station search is off', e); } return;
      }
      map.show(); if (open) void map.focusTrain(open);
    },
    hide() { on = false; root.hidden = true; map?.hide(); },
    update() { if (!on || !map) return; map.update(); const n = performance.now(); if (n - last < 2000) return; last = n; const c = map.running(); if (c) count.textContent = tr('{n} trains now, estimated', { n: num(c) }); if (open) redraw?.(); },
    credits: MAP_CREDITS,
  };
}
