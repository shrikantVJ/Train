import { tr } from './i18n';
type Props = Record<string, unknown>;
export type Kid = Node | string | null | undefined | false;
/** Tiny element builder: el('button.k-soft', { onclick }, 'text', child). */
export function el<T extends HTMLElement = HTMLElement>(spec: string, props: Props = {}, ...kids: Kid[]): T {
  const [tag, ...cls] = spec.split('.'), e = document.createElement(tag || 'div') as T;
  if (cls.length) e.className = cls.join(' ');
  if (tag === 'button') (e as unknown as HTMLButtonElement).type = 'button';
  for (const [k, v] of Object.entries(props)) if (k.startsWith('on')) e.addEventListener(k.slice(2), v as EventListener); else if (k in e) (e as never as Props)[k] = v; else e.setAttribute(k, String(v));
  e.append(...(kids.filter((x) => x || x === '') as (Node | string)[]));
  return e;
}
const DAY = 1440, wrap = (m: number) => ((m % DAY) + DAY) % DAY;
/** 24-hour clock from minutes. */
export const hm = (min: number) => { const m = wrap(Math.round(min)); return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
export const istMin = (ms: number) => ms / 60000 + 330;
export const istTime = (ms: number) => hm(Math.floor(istMin(ms)));
export const spanMin = (min: number) => { const m = Math.max(0, Math.round(min)); const h = Math.floor(m / 60); return m < 60 ? tr('{m} min', { m }) : m % 60 ? tr('{h} h {m} min', { h, m: m % 60 }) : tr('{h} h', { h }); };
export const span = (ms: number) => spanMin(ms / 60000);
export const num = (n: number) => Math.round(n).toLocaleString('en-IN');
const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
/** bit 0 = Sunday; 0 means the timetable does not say. */
export const runDays = (mask: number) => (mask === 0 ? tr('Running days not known') : mask === 127 ? tr('Runs every day') : tr('Runs {d}', { d: DAYS.filter((_, i) => mask & (1 << i)).map((x) => tr(x)).join(', ') }));

/** Small remembered choices. Storage may be blocked, so failure is silent. */
export const memory = {
  get<T>(k: string, or: T): T { try { const v = localStorage.getItem(`khidki.${k}`); return v === null ? or : (JSON.parse(v) as T); } catch { return or; } },
  set(k: string, v: unknown) { try { localStorage.setItem(`khidki.${k}`, JSON.stringify(v)); } catch { /* private mode */ } },
};
