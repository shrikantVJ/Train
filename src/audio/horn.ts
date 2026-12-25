/**
 * Two-tone air horn. Pitches follow the UIC 644 pair (370 Hz low, 660 Hz high) used on the European design the WAP-7 descends from;
 * no open RDSO figure was found, so treat them as approximate. Doppler and distance come from the real geometry.
 */
import type { Sense } from './types';
export const HORN_LOW = 370, HORN_HIGH = 660, SOUND = 343;
const TONES: [number, number][] = [[HORN_LOW, 1], [HORN_HIGH, 0.8]];
export const dopplerCents = (rate: number) => 1200 * Math.log2(SOUND / (SOUND + Math.max(-120, Math.min(120, rate))));

export class Horn {
  private wave: PeriodicWave; private lp: BiquadFilterNode; private level: GainNode; private live: { oscs: OscillatorNode[]; end: number }[] = []; private until = 0;
  constructor(private ac: BaseAudioContext, out: AudioNode, private breath: AudioBuffer) {
    // A trumpet-like bell: strong 2nd to 7th partials, then a steady fall.
    const n = 26, re = new Float32Array(n), im = new Float32Array(n); for (let h = 1; h < n; h++) im[h] = (h === 1 ? 0.62 : h < 8 ? 1 / (1 + Math.abs(h - 3) * 0.33) : 5.2 / (h * h * 0.2)) * (h > 14 ? 14 / h : 1) * 0.5; this.wave = ac.createPeriodicWave(re, im);
    this.lp = ac.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.Q.value = 0.3; this.level = ac.createGain(); this.level.gain.value = 0; this.lp.connect(this.level).connect(out);
  }
  get busy() { return this.ac.currentTime < this.until; }
  play(kind: 'short' | 'long' | 'double', s: Sense, length = kind === 'long' ? 2.8 : 0.55) {
    if (this.busy) return; const t = this.ac.currentTime + 0.03; this.place(s, true); this.blast(t, length, s); this.until = t + length + 0.3; if (kind === 'double') { this.blast(t + length + 0.35, length, s); this.until += length + 0.35; }
  }
  private blast(t: number, len: number, s: Sense) {
    const ac = this.ac, cents = s.inside ? 0 : dopplerCents(s.locoRate), oscs: OscillatorNode[] = [];
    for (const [f, g] of TONES) { const o = ac.createOscillator(), a = ac.createGain(); o.setPeriodicWave(this.wave); o.detune.value = cents; // The reed starts flat, pulls up as pressure builds, and sags when the valve shuts.
      o.frequency.setValueAtTime(f * 0.93, t); o.frequency.exponentialRampToValueAtTime(f * 1.004, t + 0.13); o.frequency.setTargetAtTime(f, t + 0.2, 0.2); o.frequency.setTargetAtTime(f * 0.95, t + len, 0.09);
      a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g * 0.32, t + 0.07); a.gain.linearRampToValueAtTime(g * 0.4, t + 0.25); a.gain.setTargetAtTime(0, t + len, 0.055); o.connect(a).connect(this.lp); o.start(t); o.stop(t + len + 0.5); o.onended = () => a.disconnect(); oscs.push(o); }
    const b = ac.createBufferSource(), bg = ac.createGain(); b.buffer = this.breath; b.loop = true; bg.gain.setValueAtTime(0, t); bg.gain.linearRampToValueAtTime(0.16, t + 0.03); bg.gain.linearRampToValueAtTime(0.05, t + 0.2); bg.gain.setTargetAtTime(0, t + len, 0.09); b.connect(bg).connect(this.lp); b.start(t); b.stop(t + len + 0.5); b.onended = () => bg.disconnect();
    this.live = this.live.filter((l) => l.end > ac.currentTime); this.live.push({ oscs, end: t + len + 0.5 });
  }
  /** Follow the loco while a blast is sounding. */
  place(s: Sense, now = false) {
    const t = this.ac.currentTime; if (!now && !this.busy) return; const g = s.cab ? 0.5 : 1.2 / (1 + s.locoDist / 85), f = 700 + 8500 * Math.exp(-s.locoDist / 260), set = (p: AudioParam, v: number) => (now ? p.setValueAtTime(v, t) : p.setTargetAtTime(v, t, 0.06)); set(this.level.gain, g); set(this.lp.frequency, f);
    const cents = s.inside ? 0 : dopplerCents(s.locoRate); for (const l of this.live) if (l.end > t) for (const o of l.oscs) o.detune.setTargetAtTime(cents, t, 0.06);
  }
}
