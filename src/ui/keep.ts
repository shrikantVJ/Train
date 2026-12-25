/** "Save this ride for no signal", and the word of warning before a first ride on mobile data. */
import { el } from './dom';
import { tr } from './i18n';
import type { UIDeps } from './index';
import { canKeep, forget, keep, mb, missing, onMobileData, rideFiles, saver, versionList } from './offline';
import { sheet } from './sheet';
import type { Tier } from '../core/contracts';

async function need(d: UIDeps, no: string, tier: Tier = d.tier()) { const v = await versionList(); if (!v) return null; const r = await d.store.route(no), files = rideFiles(v, no, r.consist, tier); return { v, list: files, ...(await missing(v, files)) }; }
/** One line for the train sheet, or null when sizes are not known (local copy, old build). */
export async function dataLine(d: UIDeps, no: string): Promise<string | null> { const n = await need(d, no).catch(() => null); return !n ? null : n.bytes < 2e5 ? tr('This ride is on your phone. It works without signal.') : tr('Uses up to {s} of data the first time.', { s: mb(n.bytes) }); }

/** Runs `go`, or asks first when the phone says it is on mobile data and the ride is not here yet. */
export async function beforeRide(d: UIDeps, no: string, host: HTMLElement, go: () => void): Promise<void> {
  if (!onMobileData()) return go(); const n = await need(d, no).catch(() => null); if (!n || n.bytes < 3e6) return go(); const light = d.tier() === 'low' ? null : await need(d, no, 'low').catch(() => null);
  const box = sheet(tr('Uses up to {s} of data', { s: mb(n.bytes) }), tr(saver() ? 'Data saver is on. The ride is kept after the first time, so it is not downloaded again.' : 'You are on mobile data. The ride is kept after the first time, so it is not downloaded again.'), el('button.k-go', { onclick: () => { box.remove(); go(); } }, tr('Board now')), light && light.bytes < n.bytes * 0.85 ? el('button.k-soft.k-wide', { onclick: () => { d.setTier('low'); box.remove(); go(); } }, tr('Use the light picture, up to {s}', { s: mb(light.bytes) })) : null, el('button.k-soft.k-wide', { onclick: () => box.remove() }, tr('Wait for Wi-Fi'))); host.append(box);
}
export function keepSheet(d: UIDeps, no: string): HTMLElement {
  const say = el('p.k-note', { role: 'status' }, tr('Working out the size')), bar = el('i'), track = el('div.k-bar', { hidden: true, role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': 100 }, bar), go = el<HTMLButtonElement>('button.k-go', { disabled: true }, tr('Save this ride')), drop = el('button.k-soft.k-wide', { hidden: true, onclick: async () => { await forget(); void draw(); d.bus.emit('toast', { text: tr('Saved rides were removed from this phone.') }); } }, tr('Remove all saved rides')); let stop: AbortController | null = null;
  const box = sheet(tr('Save for no signal'), tr('Models, land and route are kept on this phone, so the ride works in tunnels and ghats.'), say, track, go, drop);
  async function draw() {
    const n = canKeep() ? await need(d, no).catch(() => null) : null; if (!n) { say.textContent = tr('Saving works in the installed or online version, with a connection for the first time.'); go.disabled = true; return; }
    const done = n.bytes < 2e5; drop.hidden = n.bytes >= n.all; go.disabled = false; go.textContent = tr(done ? 'Done' : 'Save this ride'); say.textContent = done ? tr('Saved. {s} on this phone. The map and this ride open without signal. Live updates need a connection.', { s: mb(n.all) }) : n.bytes < n.all ? tr('{a} to download, {b} is here already.', { a: mb(n.bytes), b: mb(n.all - n.bytes) }) : tr('{a} to download.', { a: mb(n.bytes) });
    go.onclick = done ? () => box.remove() : async () => {
      if (stop) { stop.abort(); return; } stop = new AbortController(); track.hidden = false; go.textContent = tr('Stop'); const at = (b: number) => { const p = Math.min(100, (b / n.bytes) * 100); bar.style.width = `${p}%`; track.setAttribute('aria-valuenow', String(Math.round(p))); say.textContent = tr('{a} of {b}', { a: mb(b), b: mb(n.bytes) }); }; at(0);
      const ok = await keep(n.v, n.files, at, stop.signal), quit = stop.signal.aborted; stop = null; track.hidden = true; await draw(); if (!ok && !quit) say.textContent = tr('It stopped before the end. What came so far is kept. Try again when the signal is better.');
    };
  }
  void draw(); const t = setInterval(() => { if (box.isConnected) return; clearInterval(t); stop?.abort(); }, 1000); return box;
}
