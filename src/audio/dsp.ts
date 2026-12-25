/** Offline maths that fills AudioBuffers: noise beds, impacts, animal calls, voices. No files and no recordings: every sound here is computed. */
import { clamp, mulberry } from '../core/rng';

export type Rnd = () => number;
const TAU = Math.PI * 2;
export const env = (t: number, a: number, d: number) => (t < 0 ? 0 : t < a ? t / a : Math.exp(-(t - a) / d));
/** 0 at both ends, 1 in the middle, with short ramps. */
const gate = (t: number, len: number, a: number, r = a) => (t <= 0 || t >= len ? 0 : Math.min(1, t / a, (len - t) / r));

export function toBuffer(ac: BaseAudioContext, channels: Float32Array[], rate: number): AudioBuffer { const b = ac.createBuffer(channels.length, channels[0].length, rate); channels.forEach((c, i) => b.getChannelData(i).set(c)); return b; }
export function normalise(a: Float32Array, peak = 0.9): Float32Array { let m = 0; for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i])); if (m > 0) for (let i = 0; i < a.length; i++) a[i] *= peak / m; return a; }
/** Same loudness for every noise bed, so layer gains mean the same thing. */
function toRms(a: Float32Array, rms: number) { let m = 0, e = 0; for (const v of a) m += v; m /= a.length; for (let i = 0; i < a.length; i++) { a[i] -= m; e += a[i] * a[i]; } const k = rms / Math.sqrt(e / a.length); for (let i = 0; i < a.length; i++) a[i] *= k; return a; }
/** Cross-fades the tail over the head so the loop has no seam; returns the shorter loop. */
export function seamless(a: Float32Array, fade: number): Float32Array { const n = a.length - fade, o = a.slice(0, n); for (let i = 0; i < fade; i++) { const k = i / fade; o[i] = a[i] * Math.sqrt(k) + a[n + i] * Math.sqrt(1 - k); } return o; }

export function noise(kind: 'white' | 'pink' | 'brown', seconds: number, rate: number, seed: number): Float32Array {
  const r = mulberry(seed), fade = Math.floor(rate * 0.25), a = new Float32Array(Math.floor(seconds * rate) + fade); let b0 = 0, b1 = 0, b2 = 0, br = 0;
  for (let i = 0; i < a.length; i++) { const w = r() * 2 - 1; if (kind === 'white') a[i] = w; else if (kind === 'pink') { b0 = 0.99765 * b0 + w * 0.099046; b1 = 0.963 * b1 + w * 0.2965164; b2 = 0.57 * b2 + w * 1.0526913; a[i] = b0 + b1 + b2 + w * 0.1848; } else { br = br * 0.9965 + w * 0.06; a[i] = br; } }
  return toRms(seamless(a, fade), 0.2);
}

/** Two-pole resonator, the building block for formants and struck metal. */
class Reso { private y1 = 0; private y2 = 0; private a = 0; private b = 0; private g = 0; constructor(private rate: number) {} set(f: number, bw: number) { const r = Math.exp((-Math.PI * bw) / this.rate); this.a = 2 * r * Math.cos((TAU * f) / this.rate); this.b = -r * r; this.g = (1 - r) * Math.sqrt(1 - 2 * r * Math.cos((2 * TAU * f) / this.rate) + r * r); } run(x: number) { const y = this.g * x + this.a * this.y1 + this.b * this.y2; this.y2 = this.y1; this.y1 = y; return y; } }

/** Sum of decaying partials [Hz, gain, decay s] plus a short noise tick. */
export function struck(rate: number, len: number, modes: [number, number, number][], tick: { gain: number; decay: number; tone: number }, seed: number, attack = 0.0006): Float32Array {
  const r = mulberry(seed), a = new Float32Array(Math.floor(len * rate)), n = new Reso(rate); n.set(tick.tone, tick.tone * 0.7);
  for (let i = 0; i < a.length; i++) { const t = i / rate; let v = 0; for (const [f, g, d] of modes) v += g * Math.sin(TAU * f * t) * Math.exp(-t / d); a[i] = v * Math.min(1, t / attack) + n.run(r() * 2 - 1) * tick.gain * Math.exp(-t / tick.decay); }
  const f = Math.floor(rate * 0.01); for (let i = 0; i < f; i++) a[a.length - 1 - i] *= i / f; return normalise(a);
}

/** One wheel over one rail joint: rail knock, sleeper thump, a trace of ballast crunch. */
export const wheelHit = (rate: number, v: number) => struck(rate, 0.3, [[58 + v * 5, 0.5, 0.05], [97 + v * 7, 0.55, 0.04], [214 + v * 16, 0.72, 0.028], [455 + v * 31, 0.42, 0.018], [930 + v * 60, 0.34, 0.013], [1730 + v * 90, 0.16, 0.008]], { gain: 1.1, decay: 0.011, tone: 1350 }, 11 + v, 0.0012);

/** Wheel dropping across the gap of a turnout: the knock of a joint with the long ring of manganese steel over it. */
export const frog = (rate: number) => struck(rate, 0.55, [[71, 0.5, 0.06], [128, 0.6, 0.05], [342, 0.55, 0.06], [617, 0.5, 0.09], [1093, 0.34, 0.11], [1762, 0.2, 0.09], [2690, 0.09, 0.05]], { gain: 1, decay: 0.014, tone: 1700 }, 37, 0.001);
/** Rain on a coach roof: thousands of soft taps on sheet steel, each a tiny damped drum, over a dull wash. Loops. */
export function* roofRain(rate: number, seconds: number, seed: number): Generator<void, Float32Array[]> {
  const r = mulberry(seed), n = Math.floor(rate * seconds), out = [new Float32Array(n), new Float32Array(n)], tap = Array.from({ length: 64 }, () => { const f = 230 * 7 ** r(), len = Math.floor(rate * 0.045), a = new Float32Array(len); for (let k = 0; k < len; k++) { const t = k / rate; a[k] = (Math.sin(TAU * f * t) * Math.exp(-t / 0.009) + 0.45 * Math.sin(TAU * f * 2.63 * t) * Math.exp(-t / 0.004)) * Math.min(1, t / 0.0007); } return a; });
  const drops = Math.floor(seconds * 620); for (let d = 0; d < drops; d++) { const a = tap[Math.floor(r() * 64)], i0 = Math.floor(r() * n), g = 0.05 + 0.95 * r() ** 5, pan = r(), gl = g * Math.sqrt(1 - pan), gr = g * Math.sqrt(pan); for (let k = 0; k < a.length; k++) { const j = (i0 + k) % n; out[0][j] += a[k] * gl; out[1][j] += a[k] * gr; } if (d % 700 === 699) yield; }
  return out.map((o) => toRms(o, 0.14));
}
/** Another engine's two-tone horn, heard once as it goes by; the player bends its pitch. */
export function farHorn(rate: number): Float32Array { const len = 1.9, a = new Float32Array(Math.floor(rate * len)), ph = new Float64Array(2); for (let i = 0; i < a.length; i++) { const t = i / rate, e = Math.min(1, t / 0.09) * Math.min(1, (len - t) / 0.28), bend = 1 - 0.06 * Math.exp(-t / 0.05); [376, 652].forEach((f, k) => { ph[k] += (TAU * f * bend) / rate; for (let h = 1; h < 9; h++) a[i] += (Math.sin(ph[k] * h) * e * (k ? 0.8 : 1)) / (1 + Math.abs(h - 3) * 0.6 + h * 0.18); }); } return normalise(a, 0.8); }

// ---------- animals ----------
/** [start, length, Hz from, Hz to, gain, trill Hz, roughness 0..1] */
type Note = [number, number, number, number, number, number?, number?];
function sing(rate: number, notes: Note[], harm: number[], seed: number): Float32Array {
  const r = mulberry(seed), end = Math.max(...notes.map((n) => n[0] + n[1])) + 0.05, a = new Float32Array(Math.floor(end * rate));
  for (const [t0, len, f0, f1, g, trill = 0, rough = 0] of notes) { let ph = 0, jit = 0; const i0 = Math.floor(t0 * rate), n = Math.floor(len * rate); for (let i = 0; i < n; i++) { const t = i / rate, u = t / len; jit += ((r() * 2 - 1) - jit) * 0.12; const f = (f0 + (f1 - f0) * u) * (1 + (trill ? 0.05 * Math.sin(TAU * trill * t) : 0) + rough * 0.35 * jit); ph += (TAU * f) / rate; let v = 0; for (let h = 0; h < harm.length; h++) v += harm[h] * Math.sin(ph * (h + 1)); a[i0 + i] += v * g * gate(t, len, Math.min(0.02, len * 0.25), len * 0.4) * (1 - rough * 0.5 + rough * jit); } }
  return normalise(a);
}
export type Bird = 'crow' | 'myna' | 'bulbul' | 'dove' | 'parakeet' | 'sparrow' | 'kite' | 'egret';
export function bird(kind: Bird, rate: number, seed: number): Float32Array {
  const r = mulberry(seed), v = (a: number, b: number) => a + (b - a) * r(), n: Note[] = []; let t = 0;
  switch (kind) {
    case 'crow': for (let i = 0; i < 2 + Math.floor(r() * 3); i++) { n.push([t, v(0.24, 0.34), v(620, 700), v(480, 540), 1, 0, 0.75]); t += v(0.42, 0.6); } return sing(rate, n, [0.5, 0.9, 1, 0.7, 0.4, 0.2], seed);
    case 'myna': for (let i = 0; i < 6; i++) { const f = v(1500, 3000); n.push([t, v(0.07, 0.18), f, f * v(0.75, 1.3), v(0.5, 1), v(20, 60), 0.12]); t += v(0.12, 0.3); } return sing(rate, n, [1, 0.35, 0.12], seed);
    case 'bulbul': for (const f of [1900, 2350, 2050, 2600]) { n.push([t, v(0.09, 0.15), f * v(0.97, 1.03), f * v(0.86, 1.12), v(0.7, 1)]); t += v(0.13, 0.19); } return sing(rate, n, [1, 0.18, 0.04], seed);
    case 'dove': for (const [d, f, g] of [[0.2, 520, 0.7], [0.16, 560, 0.8], [0.42, 505, 1], [0.3, 490, 0.8]]) { n.push([t, d, f * 0.94, f, g, 22]); t += d + 0.13; } return sing(rate, n, [1, 0.12], seed);
    case 'parakeet': for (let i = 0; i < 5; i++) { n.push([t, v(0.08, 0.14), v(3000, 3500), v(2500, 2900), v(0.6, 1), 70, 0.35]); t += v(0.13, 0.22); } return sing(rate, n, [1, 0.5, 0.15], seed);
    case 'sparrow': for (let i = 0; i < 7; i++) { n.push([t, v(0.05, 0.09), v(3600, 4600), v(3000, 5200), v(0.5, 1)]); t += v(0.17, 0.42); } return sing(rate, n, [1, 0.2], seed);
    case 'kite': n.push([0, 0.5, 2900, 2500, 1]); for (let i = 0; i < 9; i++) n.push([0.52 + i * 0.085, 0.07, 2650 - i * 25, 2350 - i * 25, 0.9 - i * 0.07]); return sing(rate, n, [1, 0.15], seed);
    case 'egret': for (let i = 0; i < 3; i++) { n.push([t, v(0.14, 0.22), v(420, 520), v(330, 380), 1, 0, 0.9]); t += v(0.3, 0.55); } return sing(rate, n, [0.6, 1, 0.9, 0.6, 0.3], seed);
  }
}
/** A village dog a long way off: voiced, falling pitch, already dulled by distance. */
export function dog(rate: number, seed: number): Float32Array {
  const r = mulberry(seed), n: Note[] = []; let t = 0; const f = 380 + r() * 170; for (let i = 0; i < 3 + Math.floor(r() * 5); i++) { const k = f * (0.93 + r() * 0.14); n.push([t, 0.13 + r() * 0.06, k * 1.35, k * 0.8, 0.7 + r() * 0.3, 0, 0.45]); t += r() < 0.25 ? 0.7 + r() * 0.5 : 0.26 + r() * 0.12; }
  const a = sing(rate, n, [0.8, 1, 0.65, 0.3, 0.14], seed); let y = 0; const e1 = Math.floor(rate * 0.19), o = new Float32Array(a.length + Math.floor(rate * 0.6)); for (let i = 0; i < o.length; i++) { const x = (a[i] ?? 0) + 0.24 * (a[i - e1] ?? 0) + 0.12 * (a[i - 2 * e1 - 311] ?? 0); y += (x - y) * 0.22; o[i] = y; } return normalise(o);
}
/** Night field: several crickets with their own pitch and beat, over a thin steady insect tone. Loops. */
export function* crickets(rate: number, seconds: number, seed: number): Generator<void, Float32Array[]> {
  const r = mulberry(seed), n = Math.floor(rate * seconds), out = [new Float32Array(n), new Float32Array(n)];
  for (let c = 0; c < 9; c++) {
    const f = Math.round((3900 + r() * 1700) * seconds) / seconds, chirps = Math.max(2, Math.round(seconds * (0.9 + r() * 1.7))), pulses = 3 + Math.floor(r() * 3), pr = 26 + r() * 16, g = 0.25 + r() * r() * 0.9, pan = r(), off = r(), steady = c > 6;
    for (let i = 0; i < n; i++) { const t = i / rate; let e: number; if (steady) e = 0.18 * (0.6 + 0.4 * Math.sin((TAU * Math.round(seconds * 45) * t) / seconds)); else { const u = ((t * chirps) / seconds + off) % 1, tt = (u * seconds) / chirps; e = tt < pulses / pr ? Math.max(0, Math.sin(Math.PI * ((tt * pr) % 1))) ** 1.5 : 0; } if (e) { const v = e * g * Math.sin(TAU * f * (steady ? 1.21 : 1) * t); out[0][i] += v * Math.sqrt(1 - pan); out[1][i] += v * Math.sqrt(pan); } }
    yield;
  }
  const m = Math.max(...out.map((o) => o.reduce((x, v) => Math.max(x, Math.abs(v)), 0))); out.forEach((o) => { for (let i = 0; i < n; i++) o[i] *= 0.8 / m; }); return out;
}

// ---------- voices without words ----------
const VOWELS: [number, number, number][] = [[730, 1190, 2540], [530, 1840, 2480], [300, 2250, 2950], [560, 860, 2410], [320, 880, 2300], [640, 1200, 2400]];
/** Speech-shaped murmur: glottal pulses through moving formants, with syllables and pauses. Not a language, not a recording. */
export function babble(rate: number, seconds: number, f0: number, seed: number, pause = 0.25, scale = 1): Float32Array {
  const r = mulberry(seed), a = new Float32Array(Math.floor(rate * seconds)), F = [new Reso(rate), new Reso(rate), new Reso(rate)], hiss = new Reso(rate); hiss.set(Math.min(3900, rate * 0.42), 1400); let ph = r(), i = 0, cur = VOWELS[0].slice(), phrase = 0;
  while (i < a.length) { if (phrase <= 0) { phrase = 4 + Math.floor(r() * 9); i += Math.floor(rate * (0.15 + r() * 2.4 * pause)); } phrase--; const len = Math.floor(rate * (0.1 + r() * 0.13)), tgt = VOWELS[Math.floor(r() * VOWELS.length)], g = 0.55 + r() * 0.45, p = f0 * (0.9 + r() * 0.22) * (1 + phrase * 0.012), cons = r() < 0.45 ? Math.floor(len * 0.22) : 0;
    for (let k = 0; k < len && i < a.length; k++, i++) { if (k % 32 === 0) for (let q = 0; q < 3; q++) { cur[q] += (tgt[q] * scale - cur[q]) * 0.09; F[q].set(cur[q], 70 + q * 45); } ph += p / rate; if (ph > 1) ph -= 1; const glot = ph < 0.6 ? 3 * ph * ph - 1.6 * ph * ph * ph - 0.4 : -0.4, e = gate(k, len, len * 0.2, len * 0.35) * g, w = r() * 2 - 1; const x = (glot + w * 0.05) * e; a[i] += F[0].run(x) + F[1].run(x) * 0.6 + F[2].run(x) * 0.3 + (k < cons ? hiss.run(w) * 0.16 * g : 0); } }
  return a;
}
/** Platform crowd: many murmurs, some near, some far, looped. Yields between voices so the page never hitches. */
export function* crowd(rate: number, seconds: number, voices: number, seed: number): Generator<void, Float32Array[]> {
  const r = mulberry(seed), fade = Math.floor(rate * 0.5), out = [0, 1].map(() => new Float32Array(Math.floor(rate * seconds) + fade));
  for (let v = 0; v < voices; v++) { const high = r() < 0.45, b = babble(rate, seconds + 0.5, high ? 185 + r() * 90 : 95 + r() * 55, seed * 31 + v, 0.3 + r() * 0.8, high ? 1.12 : 1); normalise(b, 1); const near = r() ** 2, g = 0.25 + near * 0.75, pan = r(), lp = 0.18 + near * 0.55; let y = 0; for (let i = 0; i < out[0].length; i++) { y += ((b[i] ?? 0) - y) * lp; out[0][i] += y * g * (1 - pan * 0.8); out[1][i] += y * g * (0.2 + pan * 0.8); } yield; }
  return out.map((o) => toRms(seamless(o, fade), 0.14));
}
/** The tea seller's call as a sung vowel glide, far down the aisle. */
export function vendorCall(rate: number): Float32Array {
  const r = mulberry(77), a = new Float32Array(Math.floor(rate * 1.75)), F = [new Reso(rate), new Reso(rate), new Reso(rate)], fr = new Reso(rate); fr.set(3100, 1500); let ph = 0;
  for (const [t0, len, p0, p1] of [[0, 0.62, 185, 214], [0.86, 0.72, 208, 172]]) for (let i = 0; i < len * rate; i++) { const t = i / rate, u = t / len, k = clamp((u - 0.45) / 0.4, 0, 1), p = (p0 + (p1 - p0) * u) * (1 + 0.012 * Math.sin(TAU * 5.4 * t)); if (i % 32 === 0) { F[0].set(760 - 400 * k, 90); F[1].set(1240 + 900 * k, 110); F[2].set(2560 + 300 * k, 160); } ph = (ph + p / rate) % 1; const gl = ph < 0.55 ? 3.4 * ph * ph - 2.2 * ph ** 3 - 0.35 : -0.35, x = gl * gate(t - 0.06, len - 0.06, 0.05, 0.2), w = r() * 2 - 1; a[Math.floor(t0 * rate) + i] += F[0].run(x) + F[1].run(x) * 0.7 + F[2].run(x) * 0.4 + fr.run(w) * 0.55 * gate(t, 0.085, 0.012, 0.05); }
  return normalise(a);
}

// ---------- small things you touch ----------
export const clink = (rate: number, s: number) => struck(rate, 0.55, [[2380 + s * 170, 0.8, 0.11], [3910 + s * 240, 0.7, 0.08], [6120 + s * 90, 0.45, 0.05], [8450, 0.2, 0.03]], { gain: 0.35, decay: 0.004, tone: 5200 }, 60 + s);
export const click = (rate: number) => struck(rate, 0.09, [[1650, 0.6, 0.007], [2900, 0.4, 0.005], [410, 0.5, 0.012]], { gain: 1, decay: 0.004, tone: 3400 }, 71);
export const latch = (rate: number) => struck(rate, 0.4, [[132, 1, 0.05], [286, 0.7, 0.045], [610, 0.5, 0.05], [1240, 0.3, 0.06], [2210, 0.18, 0.04]], { gain: 0.9, decay: 0.012, tone: 1800 }, 72);
/** Window shutter: rattling slide in its channel, then the stop. */
export function slide(rate: number, metal: boolean): Float32Array { const len = metal ? 0.62 : 0.5, l = latch(rate), a = new Float32Array(Math.floor((len + 0.4) * rate)), r = mulberry(metal ? 81 : 82), b = new Reso(rate), c = new Reso(rate); b.set(metal ? 940 : 620, 420); c.set(metal ? 2450 : 1700, 700); for (let i = 0; i < len * rate; i++) { const t = i / rate, w = (r() * 2 - 1) * (r() < 0.02 ? 6 : 1); a[i] = (b.run(w) * 1.4 + c.run(w)) * gate(t, len, 0.06, 0.05) * (0.7 + 0.3 * Math.sin(TAU * 31 * t)) * 0.55; } const o = Math.floor((len - 0.02) * rate); for (let i = 0; i < l.length && o + i < a.length; i++) a[o + i] += l[i] * (metal ? 1 : 0.65); return normalise(a); }
/** Tea poured into a paper cup: bubbles that rise in pitch as it fills. */
export function pour(rate: number): Float32Array { const a = new Float32Array(Math.floor(rate * 1.7)), r = mulberry(91), w = new Reso(rate); for (let k = 0; k < 170; k++) { const t0 = r() * 1.5, f = (620 + 900 * (t0 / 1.5)) * (0.7 + r() * 0.8), d = 0.006 + r() * 0.016, g = 0.2 + r() * 0.8, i0 = Math.floor(t0 * rate); for (let i = 0; i < rate * 0.07 && i0 + i < a.length; i++) { const t = i / rate; a[i0 + i] += g * Math.sin(TAU * f * (1 + t * 3) * t) * Math.exp(-t / d) * Math.min(1, t / 0.001); } } for (let i = 0; i < a.length; i++) { const t = i / rate; if (i % 64 === 0) w.set(1300 + 900 * (t / 1.7), 900); a[i] = a[i] * 0.5 * gate(t, 1.7, 0.05, 0.2) + w.run(r() * 2 - 1) * 0.5 * gate(t, 1.6, 0.05, 0.15); } return normalise(a); }
export function sip(rate: number): Float32Array { const a = new Float32Array(Math.floor(rate * 0.75)), r = mulberry(93), b = new Reso(rate); for (let i = 0; i < a.length; i++) { const t = i / rate; if (i % 64 === 0) b.set(1500 + 1500 * Math.min(1, t / 0.4), 700); a[i] = b.run(r() * 2 - 1) * gate(t, 0.5, 0.16, 0.05) * (0.7 + 0.3 * Math.sin(TAU * 38 * t)); } return normalise(a); }
/** Pressurised air leaving the brake pipe. */
export function airRelease(rate: number, len: number): Float32Array { const a = new Float32Array(Math.floor(rate * len)), r = mulberry(95), b = new Reso(rate), c = new Reso(rate); b.set(3100, 2600); c.set(6200, 3400); for (let i = 0; i < a.length; i++) { const t = i / rate, w = r() * 2 - 1; a[i] = (b.run(w) + c.run(w) * 0.7) * Math.min(1, t / 0.012) * Math.exp((-t / len) * 5.2) * Math.min(1, (len - t) / 0.05); } return normalise(a); }
/** Air pushed ahead of a train or squeezed at a tunnel mouth: a soft pressure thud with no click. */
export function whump(rate: number): Float32Array { const a = new Float32Array(Math.floor(rate * 0.9)), r = mulberry(97); let y = 0, z = 0, ph = 0; for (let i = 0; i < a.length; i++) { const t = i / rate; ph += (TAU * (52 - 22 * Math.min(1, t / 0.4))) / rate; y += (r() * 2 - 1 - y) * 0.05; z += (y - z) * 0.05; a[i] = (Math.sin(ph) * 0.8 + z * 6) * Math.min(1, t / 0.035) * Math.exp(-t / 0.2); } return normalise(a); }
/** Original four-note station chime (rising sixth, then home), struck bars with a soft hall. */
export function chime(rate: number): Float32Array { const notes: [number, number][] = [[0, 587.33], [0.42, 987.77], [0.84, 880], [1.36, 739.99]], a = new Float32Array(Math.floor(rate * 4)); for (const [t0, f] of notes) for (let i = 0; i < rate * 2.5; i++) { const t = i / rate, j = Math.floor(t0 * rate) + i; if (j >= a.length) break; a[j] += (Math.sin(TAU * f * t) * Math.exp(-t / 0.7) + 0.28 * Math.sin(TAU * f * 2.756 * t) * Math.exp(-t / 0.16) + 0.16 * Math.sin(TAU * f * 2 * t) * Math.exp(-t / 0.4)) * Math.min(1, t / 0.004); } return normalise(a); }
/** Level-crossing gate gong. */
export const gong = (rate: number) => struck(rate, 0.5, [[1130, 0.8, 0.13], [1755, 0.6, 0.1], [2890, 0.4, 0.06], [4310, 0.2, 0.03]], { gain: 0.3, decay: 0.004, tone: 3000 }, 99);

/** Tunnel or hall response: dense decaying noise, darker as it dies, with early slaps from the lining. */
export function impulse(rate: number, len: number, bright: number, slaps: number[], seed: number): Float32Array[] {
  return [0, 1].map((c) => { const r = mulberry(seed + c * 7), a = new Float32Array(Math.floor(rate * len)); let y = 0; for (let i = 0; i < a.length; i++) { const t = i / rate, k = bright * Math.exp(-t * 2.2 / len) + 0.03; y += (r() * 2 - 1 - y) * k; a[i] = y * Math.exp((-t / len) * 5) * Math.min(1, t / 0.006) / Math.sqrt(k); } for (const s of slaps) { const i = Math.floor(s * (1 + c * 0.07) * rate); if (i < a.length) a[i] += 1.4 * Math.exp((-s / len) * 4); } let e = 0; for (const v of a) e += v * v; const g = 1 / Math.sqrt(e); for (let i = 0; i < a.length; i++) a[i] *= g; return a; });
}
