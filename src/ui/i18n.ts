/** Words in four languages. The English sentence is the key, so code stays readable and a missing line simply shows in English. Tables are in ./lang, one file each. */
import { memory } from './dom';
import { hi } from './lang/hi'; import { mr } from './lang/mr'; import { ta } from './lang/ta';
export type Lang = 'en' | 'hi' | 'mr' | 'ta';
export type Table = Record<string, string>;
export const LANGS: [Lang, string][] = [['en', 'English'], ['hi', 'हिन्दी'], ['mr', 'मराठी'], ['ta', 'தமிழ்']];
export const TABLES: Record<Exclude<Lang, 'en'>, Table> = { hi, mr, ta };
let cur: Lang | null = null;
/** The phone's own order of languages decides, until the person picks one. */
export function pickLang(want: readonly string[]): Lang { for (const w of want) { const k = w.slice(0, 2).toLowerCase(); if (LANGS.some(([l]) => l === k)) return k as Lang; } return 'en'; }
export function lang(): Lang { return (cur ??= memory.get<Lang | null>('lang', null) ?? pickLang((globalThis.navigator as Navigator | undefined)?.languages ?? [])); }
export function setLang(l: Lang) { cur = l; memory.set('lang', l); }
export const locale = () => `${lang()}-IN-u-nu-latn`;
/** 25 Dec 2026, in the chosen language. ms is any moment of that day in India. */
export const dayName = (ms: number) => new Date(ms + 198e5).toLocaleDateString(locale(), { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
/** tr('Leaves at {t}', { t: '16:00' }) */
export function tr(s: string, p?: Record<string, string | number>): string { const l = lang(), t = l === 'en' ? s : (TABLES[l][s] ?? s); return p ? t.replace(/\{(\w+)\}/g, (m, k: string) => (k in p ? String(p[k]) : m)) : t; }
