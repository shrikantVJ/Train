/**
 * Sound for the ride. Silent until the first tap, muted in the background, and off costs nothing.
 *   setVolume(0.6)  setVolume(0.4, 'ambience')  getVolume()  isSoundOn()  setSound(false)
 *   bus 'interact' {id:'sound', value?: boolean}      no value = toggle
 *   bus 'interact' {id:'announcements', value?: boolean}   next station spoken by the phone's own voice, English then Hindi; off at first
 *   bus 'horn' {kind} or 'interact' {id:'horn'}       sound the horn
 */
import type { Ctx, System } from '../core/contracts';
import { hash2 } from '../core/rng';
import { jointFinder, Senses } from './sense';
import { Soundscape } from './soundscape';
import type { Volume } from './types';
export type { Volume } from './types';

const KEY = 'khidki.sound', prefs = { on: true, words: false, master: 0.85, ambience: 1, effects: 1 }; try { Object.assign(prefs, JSON.parse(localStorage.getItem(KEY) ?? '{}')); } catch { /* private mode: defaults */ }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch { /* not kept */ } };
let live: Audio | null = null;
export const getVolume = (bus: Volume = 'master') => prefs[bus];
export function setVolume(v: number, bus: Volume = 'master') { prefs[bus] = Math.min(1, Math.max(0, v)); save(); live?.sound?.setVolume(bus, prefs[bus]); }
export const isSoundOn = () => prefs.on;
export function setSound(on: boolean) { prefs.on = on; save(); live?.wake(on); }
export const announcementsOn = () => prefs.words;
export function setAnnouncements(on: boolean) { prefs.words = on; save(); if (!on && typeof speechSynthesis !== 'undefined') speechSynthesis.cancel(); }
/** For the switch in the interface and for tests. level = loudness of the last moment, 0..1. */
export const getSoundStatus = () => ({ on: prefs.on, state: live?.status ?? 'none', ...live?.sound?.stats(), sense: live?.brief });
export const createAudioSystem = (): System => new Audio();

const TICK = 0.06, GESTURES = ['pointerdown', 'pointerup', 'touchend', 'keydown'] as const;
class Audio implements System {
  readonly name = 'audio'; sound: Soundscape | null = null; private ac: AudioContext | null = null; private ctx!: Ctx; private senses!: Senses; private offs: (() => void)[] = []; private last = 0; private gap = TICK; private boards: { s: number; len: number }[] = []; private headAt = NaN; private touched: Record<string, number> = {}; private tapped = false;
  init(ctx: Ctx) {
    this.ctx = ctx; live = this; this.senses = new Senses(ctx); this.boards = hornBoards(ctx);
    for (const g of GESTURES) document.addEventListener(g, this.gesture, { capture: true, passive: true }); document.addEventListener('visibilitychange', this.seen);
    this.offs.push(ctx.bus.on('interact', (e) => this.interact(e.id, e.value)), ctx.bus.on('horn', (e) => this.honk(e.kind)), ctx.bus.on('station:arrive', () => this.sound?.announce(this.senses.out.crowd)), ctx.bus.on('station:approach', (e) => this.speak(e.stop)));
  }
  get status() { return this.ac?.state ?? 'waiting for a tap'; }
  get brief() { const { axles: _a, ...o } = this.senses?.out ?? {}; return o; }
  /** Browsers allow sound only after a touch, so the graph is built inside the first one. */
  private gesture = (e: Event) => { if (!e.isTrusted) return; this.tapped = true; if (prefs.on) this.wake(true); };
  private seen = () => { if (document.hidden) void this.ac?.suspend(); else if (prefs.on && this.tapped) void this.ac?.resume(); };
  wake(on: boolean) {
    if (!on) { void this.ac?.suspend(); if (typeof speechSynthesis !== 'undefined') speechSynthesis.cancel(); return; } if (!this.tapped) return;
    if (!this.ac) { const AC = window.AudioContext ?? (window as never as { webkitAudioContext: typeof AudioContext }).webkitAudioContext; if (!AC) return; const ac = (this.ac = new AC({ latencyHint: 'balanced' })), s = (this.sound = new Soundscape(ac, ac.destination, jointFinder(this.ctx.route), this.ctx.quality.tier === 'low')); for (const b of ['master', 'ambience', 'effects'] as const) s.setVolume(b, prefs[b]); s.start(); }
    if (this.ac.state !== 'running' && !document.hidden) void this.ac.resume();
  }
  private interact(id: string, value: unknown) {
    if (id === 'sound') return setSound(typeof value === 'boolean' ? value : !prefs.on); if (id === 'announcements') return setAnnouncements(typeof value === 'boolean' ? value : !prefs.words); if (id === 'horn') return this.honk('long');
    this.senses.refresh(); if (!this.sound) return; const t = this.ac!.currentTime, k = id === 'chai' || id === 'vendor' ? `${id}:${value}` : id; if (t - (this.touched[k] ?? -9) < 0.15) return; this.touched[k] = t; this.sound.touch(id, value); /* The request and the coach's answer both arrive here; one sound is enough. */
  }
  private honk(kind: 'short' | 'long' | 'double', len?: number) { this.sound?.horn.play(kind, this.senses.out, len); }
  update(ctx: Ctx) {
    const s = this.sound, ac = this.ac; if (!s || !ac || ac.state !== 'running') { this.headAt = ctx.visualS; return; } const now = ac.currentTime; if (now - this.last < TICK) return; this.gap = Math.max(now - this.last < 3 ? now - this.last : TICK, this.gap * 0.9); this.last = now; s.bank.step();
    const o = this.senses.read(now); s.update(o, Math.min(1.4, 0.16 + this.gap * 2.2)); // Whistle boards: sound when the loco passes one, never after a jump in time.
    const h = ctx.visualS, moved = h - this.headAt; if (moved > 0 && moved < 160) for (const b of this.boards) if (b.s > this.headAt && b.s <= h && ctx.speed > 4) { s.horn.play('long', o, b.len); break; } if (this.wasHalted && ctx.speed > 0.15) s.horn.play('long', o, 1.7); this.wasHalted = ctx.speed <= 0.15; this.headAt = h;
  }
  private wasHalted = false;
  /** Real words, only if asked for, by the voice already on the phone. */
  private speak(stop: number) { if (!prefs.words || !prefs.on || !this.tapped || typeof speechSynthesis === 'undefined') return; const q = this.ctx.route.stops[stop], n = this.ctx.route.stations[q.code]?.names; const say = (text: string, lang: string) => { const u = new SpeechSynthesisUtterance(text); u.lang = lang; u.rate = 0.92; u.volume = prefs.master * 0.8; speechSynthesis.speak(u); }; say(`The next station is ${q.name.replace(/\bJn\b\.?/i, 'Junction')}.`, 'en-IN'); if (n?.hi) say(`अगला स्टेशन ${n.hi.replace('जं.', 'जंक्शन')}.`, 'hi-IN'); }
  dispose() { this.offs.forEach((f) => f()); for (const g of GESTURES) document.removeEventListener(g, this.gesture, { capture: true }); document.removeEventListener('visibilitychange', this.seen); this.sound?.dispose(); void this.ac?.close(); this.sound = this.ac = null; if (live === this) live = null; }
}
/** Whistle boards: 600 m and again near a level crossing, once before run-through stations and tunnels. Boards closer than 350 m merge. */
function hornBoards(ctx: Ctx) { const b: { s: number; len: number }[] = []; for (const f of ctx.route.features) { if (f.type === 'levelcrossing') b.push({ s: f.s0 - 600, len: 2.8 }, { s: f.s0 - 170, len: 1.5 }); if (f.type === 'tunnel' && f.s1 - f.s0 > 120) b.push({ s: f.s0 - 260, len: 1.9 }); } for (const p of ctx.route.passing) b.push({ s: p.s - 750, len: 2.1 + hash2(Math.round(p.s), 3) }); b.sort((x, y) => x.s - y.s); return b.filter((x, i) => i === 0 || x.s - b[i - 1].s > 350); }
