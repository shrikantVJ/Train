import { crop } from './crop';
import { el } from './dom';
import { icon } from './icons';
import type { UIDeps } from './index';
import { sheet } from './sheets';
const FRAMES: [string, number][] = [['Full', 0], ['4:5', 4 / 5], ['Square', 1], ['16:9', 16 / 9]];

/** Frame the view, press once, then save or share. The world stays draggable behind it. */
export function photoMode(d: UIDeps, done: () => void): HTMLElement {
  let ratio = 0; const frame = el('div.k-frame', { 'aria-hidden': 'true' }, el('i'), el('i'), el('i'), el('i')), flash = el('div.k-flash'), picks = el('div.k-tabs', { role: 'group', ariaLabel: 'Frame' }), root = el('div.k-photo', { onkeydown: (e: Event) => { if ((e as KeyboardEvent).key === 'Escape') leave(); } });
  const lay = () => { const c = crop(innerWidth, innerHeight, ratio); Object.assign(frame.style, { left: `${c.x}px`, top: `${c.y}px`, width: `${c.w}px`, height: `${c.h}px` }); picks.replaceChildren(...FRAMES.map(([l, r]) => el(`button${r === ratio ? '.on' : ''}`, { 'aria-pressed': String(r === ratio), onclick: () => { ratio = r; lay(); } }, l))); };
  const leave = () => { removeEventListener('resize', lay); root.remove(); done(); }; addEventListener('resize', lay);
  async function take() {
    flash.classList.remove('go'); void flash.offsetWidth; flash.classList.add('go'); const raw = await d.photo().catch(() => null); if (!raw) { d.bus.emit('toast', { text: 'The photo did not work. Try again.' }); return; }
    const bmp = await createImageBitmap(raw), c = crop(bmp.width, bmp.height, ratio), cv = document.createElement('canvas'); cv.width = Math.round(c.w); cv.height = Math.round(c.h); cv.getContext('2d')!.drawImage(bmp, c.x, c.y, c.w, c.h, 0, 0, cv.width, cv.height); bmp.close(); const blob = await new Promise<Blob | null>((r) => cv.toBlob(r, 'image/jpeg', 0.94)); if (blob) preview(blob);
  }
  function preview(b: Blob) {
    const url = URL.createObjectURL(b), file = new File([b], 'khidki.jpg', { type: 'image/jpeg' }), can = !!navigator.canShare?.({ files: [file] });
    const s = sheet('Your photo', '', el('img.k-shot', { src: url, alt: 'The photo you just took' }), el('div.k-two', {}, el('a.k-go', { href: url, download: 'khidki.jpg' }, 'Save'), can ? el('button.k-soft', { onclick: () => void navigator.share({ files: [file] }).catch(() => 0) }, 'Share') : el('button.k-soft', { onclick: () => s.remove() }, 'Take another'))); root.append(s);
    const t = setInterval(() => { if (!s.isConnected) { clearInterval(t); URL.revokeObjectURL(url); } }, 3000);
  }
  root.append(frame, flash, el('button.k-ib.k-glass.k-leave', { ariaLabel: 'Close photo mode', onclick: leave }, icon('close')), el('div.k-shoot', {}, picks, el('button.k-shutter', { ariaLabel: 'Take the photo', onclick: () => void take() }))); lay(); return root;
}
