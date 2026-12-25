/** Keeping a ride on the phone. The worker in public/sw.js keeps whatever is fetched; this file knows which files one ride needs, how big they are, and which are here already. */
import type { Consist, Tier } from '../core/contracts';
import pack from '../../tools/pack.json';
import { qualityOf } from './honesty';
const FILES = 'khidki-files-1', BASE = import.meta.env.BASE_URL, PHONE = pack as Record<string, number[]>;
export interface Version { build: string; files: Record<string, [string, number]> }
let list: Promise<Version | null> | null = null;
export const versionList = (): Promise<Version | null> => (list ??= fetch(`${BASE}version.json`, { cache: 'no-cache' }).then((r) => (r.ok && (r.headers.get('content-type') ?? '').includes('json') ? r.json() : null)).then((v: Version | null) => (v?.files ? v : null)).catch(() => null));
export const canKeep = () => 'serviceWorker' in navigator && 'caches' in globalThis && isSecureContext && import.meta.env.PROD;
export function startWorker() { if (!canKeep() || !document.querySelector('link[rel=manifest]')) return; const go = () => void navigator.serviceWorker.register(`${BASE}sw.js`, { scope: BASE, updateViaCache: 'none' }).catch(() => 0); if (document.readyState === 'complete') go(); else addEventListener('load', go); }

const TRAIN = /^(wap|wag|wdp|wdg|lhb_|icf_|emu_|int_(?!people)|vande)/, OTHER = ['wap7', 'lhb_eog', 'lhb_general', 'lhb_sleeper', 'lhb_ac3', 'lhb_ac2', 'icf_general', 'icf_sleeper', 'icf_slr', 'icf_ac3', 'bogie_fiat', 'bogie_wap7', 'icf_bogie', 'coupler'];
const lowCopy = (f: string, t: Tier) => /_(a|n|orm)\.webp$/.test(f) && (t === 'low' || (t === 'medium' && f.endsWith('_orm.webp')));
/** Every file a ride opens at this picture setting: its coaches and those it meets, the land kit, textures and route data. */
export function rideFiles(v: Version, no: string, con: Consist, tier: Tier, detailed = qualityOf(no) === 'detailed'): string[] {
  const all = Object.keys(v.files), mine = new Set<string>(OTHER); for (const c of con.coaches) { mine.add(c.asset); if (c.interior) mine.add(c.interior); } const small = tier === 'low' || tier === 'medium';
  return all.filter((f) => {
    let m = /^assets\/([\w]+)\.lod(\d)\.glb/.exec(f); if (m) { const [, id, l] = m; if (TRAIN.test(id) && !mine.has(id)) return false; return !small || +l >= (PHONE[id]?.[0] ?? 0); } m = /^assets\/([a-z0-9_]+)\.json$/.exec(f); if (m) return !(PHONE[m[1]] && TRAIN.test(m[1])) || mine.has(m[1]);
    if (f.startsWith('texlow/')) return lowCopy(f, tier); // the same choice as `small` in assets/library.ts
    if (f.startsWith('textures/')) return !(`texlow/${f.slice(9)}` in v.files && lowCopy(f, tier)) && (!/ground_(\d+)_/.test(f) || f.includes(small ? 'ground_512_' : 'ground_1024_')); if (f.startsWith('fonts/')) return f.endsWith('.woff2'); if (f.startsWith('terrain/')) return f.includes(no);
    return detailed ? f === `data/route_${no}.json.gz` || f === `data/facts_${no}.json` : /^data\/(dem\.bin|rivers\.json|cities\.json)/.test(f);
  });
}
const key = (v: Version, f: string) => `${new URL(BASE, location.href).href}${f}?v=${v.files[f][0]}`;
/** Files still to come, in bytes. */
export async function missing(v: Version, files: string[]): Promise<{ files: string[]; bytes: number; all: number }> {
  const have = new Set<string>(); if (canKeep()) try { for (const r of await (await caches.open(FILES)).keys()) have.add(r.url); } catch { /* storage blocked */ } const left = files.filter((f) => !have.has(key(v, f))), sum = (l: string[]) => l.reduce((a, f) => a + v.files[f][1], 0); return { files: left, bytes: sum(left), all: sum(files) };
}
/** Fetches through the worker, which keeps each file. Resolves false when it was stopped, or the line dropped. */
export async function keep(v: Version, files: string[], on: (bytes: number) => void, stop: AbortSignal): Promise<boolean> {
  if (!navigator.serviceWorker.controller) await Promise.race([navigator.serviceWorker.ready, new Promise((r) => setTimeout(r, 6000))]); if (!navigator.serviceWorker.controller) return false; void navigator.storage?.persist?.().catch(() => 0);
  const todo = files.slice(); let got = 0, bad = false; const one = async () => { for (let f = todo.shift(); f && !bad && !stop.aborted; f = todo.shift()) { let ok = false; for (let i = 0; i < 3 && !ok && !stop.aborted; i++) try { const r = await fetch(BASE + f, { signal: stop }); if (r.ok) { await r.arrayBuffer(); ok = true; } } catch { await new Promise((r) => setTimeout(r, 800 * (i + 1))); } if (!ok) { bad = true; return; } got += v.files[f][1]; on(got); } };
  await Promise.all([one(), one(), one(), one()]); if (bad || stop.aborted) return false; return (await missing(v, files)).files.length === 0;
}
/** Bytes kept beyond the map itself, and a way to give them back. */
export async function forget(): Promise<void> { const c = await caches.open(FILES); for (const r of await c.keys()) if (/\/(assets\/[\w]+\.(lod\d\.glb|json)|textures\/|texlow\/|terrain\/|data\/route_)/.test(r.url)) await c.delete(r); }
export const mb = (b: number) => (b < 9.5e6 ? `${Math.max(0.1, b / 1e6).toFixed(1)} MB` : `${Math.round(b / 1e6)} MB`);

interface Net { saveData?: boolean; type?: string; effectiveType?: string }
const net = (): Net => (navigator as { connection?: Net }).connection ?? {};
export const saver = () => !!net().saveData;
/** True only when the phone says so: most browsers other than Chrome on Android do not tell. */
export const onMobileData = () => net().type === 'cellular' || saver();
/** Chrome offers to install; we keep the offer for a button of our own. Other browsers have it in their menu. */
let offer: (Event & { prompt(): Promise<unknown> }) | null = null;
if (typeof addEventListener === 'function') { addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); offer = e as never; }); addEventListener('appinstalled', () => { offer = null; }); }
export const canInstall = () => !!offer;
export const install = async () => { const o = offer; offer = null; await o?.prompt().catch(() => 0); };
