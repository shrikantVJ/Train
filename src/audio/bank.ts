/** Every short sound, computed once, a little at a time so the first tap never stalls the page. */
import * as D from './dsp';
type Maker = () => { data: Float32Array[]; rate: number };
/** Long ones are made in slices. */
interface Slow { rate: number; run: () => Generator<void, Float32Array[]> }
const mono = (rate: number, f: (r: number) => Float32Array): Maker => () => ({ data: [f(rate)], rate });
const BIRDS: D.Bird[] = ['crow', 'myna', 'bulbul', 'dove', 'parakeet', 'sparrow', 'kite', 'egret'];
const LO = 24000, HI = 44100, VOICE = 16000;

export class Bank {
  private have = new Map<string, AudioBuffer>(); private todo: [string, Maker | Slow][] = []; private slow: Generator<void, Float32Array[]> | null = null;
  constructor(private ac: BaseAudioContext) {
    for (const [k, s] of [['white', 1], ['pink', 2], ['brown', 3]] as const) this.make(k, () => ({ data: k === 'pink' ? [D.noise(k, 4.3, 32000, s), D.noise(k, 4.3, 32000, s + 9)] : [D.noise(k, k === 'white' ? 3.1 : 6.7, k === 'white' ? HI : LO, s)], rate: k === 'pink' ? 32000 : k === 'white' ? HI : LO }));
    for (let v = 0; v < 3; v++) this.make(`hit${v}`, mono(LO, (r) => D.wheelHit(r, v)));
    const q = (k: string, m: Maker | Slow) => this.todo.push([k, m]);
    q('click', mono(HI, D.click)); q('latch', mono(LO, D.latch)); q('glass', mono(HI, (r) => D.slide(r, false))); q('metal', mono(HI, (r) => D.slide(r, true))); q('air', mono(HI, (r) => D.airRelease(r, 1.9))); q('puff', mono(HI, (r) => D.airRelease(r, 0.5))); q('whump', mono(LO, D.whump));
    q('frog', mono(LO, D.frog)); q('farhorn', mono(LO, D.farHorn)); q('roofrain', { rate: LO, run: () => D.roofRain(LO, 5, 31) }); q('crickets', { rate: 32000, run: () => D.crickets(32000, 4, 21) }); q('tunnel', () => ({ data: D.impulse(this.ac.sampleRate, 1.4, 0.6, [0.011, 0.019, 0.034], 5), rate: this.ac.sampleRate /* a convolver takes nothing else */ }));
    for (let i = 0; i < 2; i++) q(`clink${i}`, mono(HI, (r) => D.clink(r, i))); q('pour', mono(HI, D.pour)); q('sip', mono(HI, D.sip)); q('gong', mono(HI, D.gong)); q('call', mono(LO, D.vendorCall)); q('chime', mono(LO, D.chime));
    for (let i = 0; i < 3; i++) q(`dog${i}`, mono(VOICE, (r) => D.dog(r, 300 + i))); for (const b of BIRDS) for (let i = 0; i < 2; i++) q(`${b}${i}`, mono(b === 'dove' || b === 'egret' || b === 'crow' ? LO : HI, (r) => D.bird(b, r, 500 + i * 17)));
    q('speech', mono(VOICE, (r) => D.babble(r, 7, 208, 404, 0.12, 1.13))); q('crowd', { rate: VOICE, run: () => D.crowd(VOICE, 7, 16, 60) });
  }
  get(k: string): AudioBuffer | null { return this.have.get(k) ?? null; }
  private make(k: string, m: Maker) { const { data, rate } = m(); this.have.set(k, D.toBuffer(this.ac, data, rate)); }
  /** Builds one more sound. Returns false when everything is ready. */
  step(): boolean { const n = this.todo[0]; if (!n) return false; const [k, m] = n; if (typeof m === 'function') { this.make(k, m); this.todo.shift(); return true; } this.slow ??= m.run(); const r = this.slow.next(); if (r.done) { this.have.set(k, D.toBuffer(this.ac, r.value, m.rate)); this.todo.shift(); this.slow = null; } return true; }
}
