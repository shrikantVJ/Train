/**
 * The sound of the ride. Three shared noise loops feed filtered layers; short sounds come from the bank; timing comes from real metres.
 *   outside sounds -> air -> window (filter + level) -> master      inside sounds -> cabin -> master
 * A silent layer is unplugged, so an idle phone does almost no work. Works the same in a live or an offline AudioContext.
 */
import type { BiomeId } from '../core/contracts';
import { clamp, lerp, mulberry, noise2, smooth } from '../core/rng';
import { Bank } from './bank';
import type { Bird } from './dsp';
import { Horn, SOUND } from './horn';
import type { Joint, JointFinder, Sense, Volume } from './types';

/** WAP-7 drive: 1.092 m wheels, 72:20 gears, three pole pairs. These give the true pitch of the motors at any speed. */
const WHEEL_TURN = Math.PI * 1.092, GEAR = 3.6, POLES = 3, COACH_TURN = Math.PI * 0.915;
/** Pulses per motor cycle: the inverter drops a step as speed rises, which is the falling and rising "gear change" at departure. */
const STEPS: [number, number][] = [[7, 21], [15, 15], [26, 9], [40, 7], [58, 5], [84, 3], [1e9, 1]];
export const inverterHz = (v: number) => { const f = (v / WHEEL_TURN) * GEAR * POLES; return f < 7 ? 150 : f * STEPS.find(([top]) => f < top)![1]; };
const BIRDS: Partial<Record<BiomeId, Bird[]>> & { all: Bird[] } = { all: ['myna', 'bulbul', 'dove', 'crow', 'parakeet'], urban: ['crow', 'crow', 'kite', 'sparrow'], mumbai_urban: ['crow', 'crow', 'kite', 'sparrow'], tn_delta_paddy: ['egret', 'myna', 'crow', 'dove'], palar_lakes: ['egret', 'kite', 'bulbul'], tn_coast_plain: ['crow', 'myna', 'parakeet'], konkan: ['bulbul', 'myna', 'crow', 'kite'], ghats: ['bulbul', 'bulbul', 'myna', 'parakeet'], rayalaseema: ['dove', 'dove', 'parakeet', 'kite'], black_cotton: ['dove', 'myna', 'sparrow'], bhima_sugarcane: ['myna', 'sparrow', 'egret'] };

/** Noise through filters into a level. Unplugs itself after a second of silence. */
class Layer {
  readonly gain: GainNode; private on = false; private want = 0; private quietAt = 0;
  constructor(private ac: BaseAudioContext, private src: AudioNode, private head: AudioNode, tail: AudioNode, outs: AudioNode[]) { this.gain = ac.createGain(); this.gain.gain.value = 0; tail.connect(this.gain); for (const o of outs) this.gain.connect(o); }
  get active() { return this.on; } get level() { return this.want; }
  set(g: number, tc = 0.12) { const t = this.ac.currentTime; if (g < 4e-4) g = 0; if (g > 0 && !this.on) { this.src.connect(this.head); this.on = true; } if (Math.abs(g - this.want) > this.want * 0.02 || (g === 0 && this.want > 0)) { this.gain.gain.setTargetAtTime(g, t, tc); if (g === 0) this.quietAt = t + tc * 8 + 0.3; this.want = g; } if (this.on && this.want === 0 && t > this.quietAt) { this.src.disconnect(this.head); this.on = false; } }
}

export class Soundscape {
  readonly out: GainNode; readonly bank: Bank; readonly horn: Horn; private vol: Record<Volume, number> = { master: 0.85, ambience: 1, effects: 1 }; private rnd = mulberry(2210); private joints: Joint[] = [];
  private air: GainNode; private win: BiquadFilterNode; private winGain: GainNode; private cabin: GainNode; private fxAir: GainNode; private fxIn: GainNode; private amb: GainNode; private ambIn: GainNode; private ear: BiquadFilterNode; private verb: ConvolverNode | null = null; private verbIn: GainNode; private verbOn = false; private pa: AudioNode;
  private L: Record<'rumble' | 'roll' | 'sing' | 'wind' | 'bridge' | 'bridge2' | 'squeal' | 'motor' | 'gear' | 'hum' | 'blower' | 'pass' | 'passLow' | 'fan' | 'fanHum' | 'rain' | 'roof' | 'passEng' | 'river' | 'crickets' | 'crowd', Layer>; private F: Record<string, BiquadFilterNode> = {}; private O: Record<string, OscillatorNode> = {}; private srcs: AudioScheduledSourceNode[] = [];
  private bedNode: Partial<Record<'crickets' | 'crowd' | 'roofrain', GainNode>> = {}; private done = 0; private passDone = 0; private voices = 0; private was = { passing: 0, gap: Infinity, tunnel: 0, speed: 0, accel: 0, moving: false, crossing: Infinity }; private at = { bird: 0, dog: 0, chime: 0, gong: 0, puff: 0 }; private passNose = 0; private started = false; private fresh = true;

  constructor(private ac: BaseAudioContext, dest: AudioNode, private jointsIn: JointFinder, private low = false) {
    const g = (v = 1) => { const n = ac.createGain(); n.gain.value = v; return n; }, bq = (type: BiquadFilterType, f: number, q = 0.7) => { const n = ac.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; return n; }; this.bank = new Bank(ac);
    this.out = g(this.vol.master); const lim = ac.createDynamicsCompressor(); lim.threshold.value = -13; lim.knee.value = 14; lim.ratio.value = 5; lim.attack.value = 0.004; lim.release.value = 0.22; this.ear = bq('lowpass', 18000, 0.2); const hp = bq('highpass', 44, 0.5), clip = ac.createWaveShaper(), curve = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = (i / 512 - 1), a = Math.abs(x); curve[i] = Math.sign(x) * (a < 0.6 ? a : 0.6 + 0.36 * Math.tanh((a - 0.6) / 0.36)); } clip.curve = curve; /* last guard: rounds peaks the limiter is too slow for */ this.ear.connect(hp).connect(lim).connect(this.out).connect(clip).connect(dest);
    this.air = g(); this.win = bq('lowpass', 9000, 0.3); this.winGain = g(); this.cabin = g(); this.air.connect(this.win).connect(this.winGain).connect(this.ear); this.cabin.connect(this.ear); this.fxAir = g(); this.fxAir.connect(this.air); this.fxIn = g(); this.fxIn.connect(this.cabin); this.amb = g(); this.amb.connect(this.air); this.ambIn = g(); this.ambIn.connect(this.cabin); this.verbIn = g(0);
    const loop = (k: string) => { const s = ac.createBufferSource(); s.buffer = this.bank.get(k); s.loop = true; this.srcs.push(s); return s; }, osc = (k: string, type: OscillatorType, f: number) => { const o = ac.createOscillator(); o.type = type; o.frequency.value = f; this.O[k] = o; this.srcs.push(o); return o; }; const white = loop('white'), pink = loop('pink'), brown = loop('brown');
    const layer = (src: AudioNode, outs: AudioNode[], ...chain: AudioNode[]) => { for (let i = 1; i < chain.length; i++) chain[i - 1].connect(chain[i]); return new Layer(ac, src, chain[0], chain[chain.length - 1], outs); }; const f = (k: string, type: BiquadFilterType, hz: number, q?: number) => (this.F[k] = bq(type, hz, q)); const lfo = (k: string, hz: number, depth: number) => { const am = g(1), d = g(depth); osc(k, 'sine', hz).connect(d).connect(am.gain); return am; };
    this.L = {
      rumble: layer(brown, [this.fxIn], f('rumble', 'bandpass', 110, 0.5), lfo('wheel', 5, 0.22)), roll: layer(pink, [this.fxAir], f('roll', 'bandpass', 620, 0.45)), sing: layer(white, [this.fxAir], f('sing', 'bandpass', 2100, 0.9)), wind: layer(pink, [this.fxIn], f('wind', 'bandpass', 420, 0.55)),
      bridge: layer(brown, [this.fxAir, this.fxIn], f('b1', 'bandpass', 92, 1.6), lfo('panel', 4, 0.4)), bridge2: layer(pink, [this.fxAir], f('b2', 'bandpass', 310, 1.1), lfo('panel2', 4, 0.55)), squeal: layer(white, [this.fxAir], f('sq1', 'bandpass', 2600, 60), f('sq2', 'peaking', 2600, 25)),
      motor: layer(osc('motor', 'sawtooth', 150), [this.fxAir], f('motor', 'lowpass', 1100, 0.4)), gear: layer(osc('gear', 'triangle', 100), [this.fxAir], g()), hum: layer(osc('hum', 'sawtooth', 100), [this.fxAir], f('hum', 'lowpass', 420, 0.8)), blower: layer(pink, [this.fxAir], f('blower', 'bandpass', 900, 0.6)),
      pass: layer(pink, [this.fxAir], f('pass', 'bandpass', 800, 0.4), lfo('gaps', 2, 0.3)), passLow: layer(brown, [this.fxAir, this.fxIn], f('passLow', 'bandpass', 105, 0.5)), fan: layer(pink, [this.fxIn], f('fan', 'bandpass', 330, 0.9), lfo('blade', 19, 0.16)), fanHum: layer(osc('fanHum', 'triangle', 57), [this.fxIn], g()),
      rain: layer(white, [this.ambIn, this.amb], f('rain', 'bandpass', 2600, 0.35)), roof: layer((this.bedNode.roofrain = g()), [this.ambIn], f('roof', 'lowpass', 2400, 0.4)), passEng: layer(osc('passEng', 'sawtooth', 100), [this.fxAir], f('passEng', 'lowpass', 520, 0.7)), river: layer(pink, [this.amb], f('river', 'bandpass', 950, 0.5)), crickets: layer((this.bedNode.crickets = g()), [this.amb], g()), crowd: layer((this.bedNode.crowd = g()), [this.amb], f('crowd', 'highpass', 280, 0.6)),
    };
    this.F.sq2.gain.value = 16;
    const paHp = bq('highpass', 480), paLp = bq('peaking', 1500, 0.8), d1 = ac.createDelay(0.5), fb = g(0.33); paLp.gain.value = 7; d1.delayTime.value = 0.17; paHp.connect(paLp).connect(this.amb); paLp.connect(d1).connect(fb).connect(d1); fb.connect(this.amb); this.pa = paHp;
    this.horn = new Horn(ac, this.fxAir, this.bank.get('white')!);
  }
  start() { if (this.started) return; this.started = true; const t = this.ac.currentTime; for (const s of this.srcs) s.start(t); this.done = this.passDone = t; this.at = { bird: t + 1, dog: t + 4, chime: t + 2.5, gong: t, puff: t + 6 }; }
  setVolume(k: Volume, v: number) { this.vol[k] = clamp(v, 0, 1); const t = this.ac.currentTime, to = (n: GainNode, x: number) => n.gain.setTargetAtTime(x, t, 0.04); if (k === 'master') to(this.out, this.vol.master); if (k === 'effects') { to(this.fxAir, v); to(this.fxIn, v); } if (k === 'ambience') { to(this.amb, v); to(this.ambIn, v); } }
  stats() { return { voices: this.voices, layers: Object.entries(this.L).filter(([, l]) => l.active).map(([k, l]) => `${k} ${l.level.toFixed(3)}`), reverb: this.verbOn }; }
  dispose() { for (const s of this.srcs) { try { s.stop(); } catch { /* never started */ } s.disconnect(); } this.out.disconnect(); }

  // ---------- short sounds ----------
  /** where: air = outside, in = inside the coach, amb = ambience outside, ambIn = people inside, pa = station speakers */
  shot(name: string, gain: number, o: { t?: number; rate?: number; where?: 'air' | 'in' | 'amb' | 'ambIn' | 'pa' | 'both'; pan?: number; lp?: number } = {}) {
    const b = this.bank.get(name); if (!b || gain < 0.003 || this.voices > (this.low ? 18 : 34)) return; const ac = this.ac, s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.playbackRate.value = o.rate ?? 1; g.gain.value = gain; let head: AudioNode = s; const made: AudioNode[] = [g];
    if (o.lp) { const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.lp; head.connect(f); head = f; made.push(f); } head.connect(g); let tail: AudioNode = g; if (o.pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = clamp(o.pan, -1, 1); g.connect(p); tail = p; made.push(p); }
    const w = o.where ?? 'air'; for (const n of w === 'both' ? [this.fxAir, this.fxIn] : [{ air: this.fxAir, in: this.fxIn, amb: this.amb, ambIn: this.ambIn, pa: this.pa }[w]]) tail.connect(n); this.voices++; s.onended = () => { this.voices--; made.forEach((n) => n.disconnect()); }; s.start(Math.max(ac.currentTime, o.t ?? 0));
  }
  /** Something in the coach was touched. */
  touch(id: string, value?: unknown) {
    const t = this.ac.currentTime + 0.01;
    switch (id) {
      case 'glass': case 'blind': return this.shot('glass', 0.34, { where: 'in' }); case 'shutter': return this.shot('metal', 0.42, { where: 'in' }); case 'door': return this.shot('latch', 0.6, { where: 'in', rate: 0.72 }); case 'berth': this.shot('latch', 0.4, { where: 'in', rate: 0.85 }); return this.shot('latch', 0.3, { where: 'in', rate: 1.05, t: t + 0.32 });
      case 'table': return this.shot('latch', 0.2, { where: 'in', rate: 1.25 }); case 'light': case 'nightlamp': case 'reading': case 'fan': return this.shot('click', 0.26, { where: 'in' }); case 'charger': return this.shot('click', 0.12, { where: 'in', rate: 0.7 }); case 'curtain': case 'towel': case 'bag': return this.shot('puff', 0.05, { where: 'in', rate: 0.5, lp: 1800 }); case 'bottle': return this.shot('pour', 0.1, { where: 'in', rate: 0.8 });
      case 'chai': if (value === 'served') { this.shot('pour', 0.24, { where: 'ambIn' }); this.shot('clink0', 0.13, { where: 'ambIn', t: t + 1.75 }); } return; case 'sipped': this.shot('sip', 0.13, { where: 'in' }); return this.shot('clink1', 0.05, { where: 'in', t: t + 1.5, lp: 4000 });
      case 'vendor': if (value === 'coming') this.shot('call', 0.07, { where: 'ambIn', lp: 1500, pan: 0.5 }); if (value === 'here') { this.shot('call', 0.15, { where: 'ambIn', lp: 3200, pan: 0.2 }); this.shot('clink0', 0.1, { where: 'ambIn', t: t + 1.9 }); this.shot('clink1', 0.08, { where: 'ambIn', t: t + 2.08 }); } return;
    }
  }
  /** Chime and an unintelligible loudspeaker voice. Real words are optional and spoken by the phone itself. */
  announce(level: number, voice = true) { const t = this.ac.currentTime + 0.05; this.shot('chime', 0.15 * level, { where: 'pa', t }); if (voice) this.shot('speech', 0.36 * level, { where: 'pa', t: t + 3.1 }); this.at.chime = t + 34 + this.rnd() * 25; }

  // ---------- the tick ----------
  /** Call 10 to 20 times a second. `ahead` = seconds of wheel hits to queue, longer when frames are slow. */
  update(s: Sense, ahead = 0.3) {
    if (!this.started) return; const ac = this.ac, now = ac.currentTime, L = this.L, F = this.F, O = this.O, v = Math.abs(s.speed), V = v / 27.8 /* 1 at 100 km/h */, w = s.inside ? s.window : 1; const to = (p: AudioParam, x: number, tc = 0.15) => p.setTargetAtTime(x, now, tc);
    if (this.fresh) { this.was.moving = v > 0.15; this.was.tunnel = s.tunnel; this.fresh = false; }
    // Window: a shut pane leaves the low end and takes the top; an open one lets everything in.
    to(this.win.frequency, s.inside ? 450 * Math.pow(31, Math.pow(w, 0.6)) : 16000, 0.1); to(this.winGain.gain, s.inside ? 0.14 + 0.86 * Math.sqrt(w) : 1, 0.1);
    const near = 1 / (1 + Math.hypot(Math.max(0, s.side - 2), s.beyond) / 11), body = s.inside ? 1 : 0, loose = 0.88 + 0.12 * noise2(s.nose / 90, 3) + 0.1 * noise2(s.nose / 17, 8), tun = s.tunnel, open = s.inside ? 0.35 + 0.65 * w : 1;
    // Turnouts: rails with gaps and guard rails on both sides hiss and clatter under the coach.
    this.joints.length = 0; this.jointsIn(s.ear - 26, s.ear + 26, this.joints); let pts = 0; for (const j of this.joints) if (j.frog) pts = Math.max(pts, smooth(26, 6, Math.abs(j.s - s.ear)));
    // Rolling noise rises about 9 dB for each doubling of speed; tunnels throw it back at the window.
    const roll = Math.pow(V, 1.3) * loose; to(F.rumble.frequency, 85 + 60 * V); to(O.wheel.frequency, Math.max(0.3, v / COACH_TURN)); L.rumble.set(body * (0.46 * Math.pow(V, 1.0) * loose) * (1 + 0.25 * tun)); to(F.roll.frequency, (380 + 420 * V) * (1 + 0.35 * pts)); L.roll.set(roll * near * 0.43 * (1 + 1.1 * tun + 0.45 * pts)); to(F.sing.frequency, 1300 + 1100 * V + 500 * pts); L.sing.set(roll * near * 0.085 * (1 + 0.8 * tun + 1.1 * pts));
    const gust = 0.72 + 0.28 * noise2(now * 0.9, 1) + 0.22 * noise2(now * 3.1, 5); to(F.wind.frequency, 260 + 330 * V + 120 * gust); L.wind.set(gust * (s.inside ? 0.006 + V * V * 0.36 * w * w * (s.cab ? 0.35 : 1) : 0.012 + 0.012 * Math.min(8, s.wind) * (s.side > 25 ? 1.6 : 1)));
    // Bridges: open steel roars and beats with its cross-girders; masonry and concrete only thicken the sound.
    const steel = s.bridgeKind === 'steel'; to(O.panel.frequency, Math.max(0.2, v / 6.1)); to(O.panel2.frequency, Math.max(0.2, v / 6.1)); L.bridge.set(s.bridge * Math.pow(V, 0.8) * near * (steel ? 1.05 : 0.4), 0.09); L.bridge2.set(s.bridge * Math.pow(V, 0.9) * near * (steel ? 0.72 : 0.16), 0.09);
    // Flange squeal on tight curves; the same voice groans as the brakes finish a stop.
    const tight = smooth(1 / 520, 1 / 260, Math.abs(s.curvature)) * smooth(3, 9, v) * smooth(-0.25, 0.5, noise2(s.nose / 34, 21)), groan = s.accel < -0.12 && v < 4.5 && v > 0.25 ? smooth(4.5, 1.6, v) * 0.8 : 0, sq = groan > tight ? 1180 + 110 * noise2(now * 2, 4) + v * 60 : 2550 + 260 * noise2(s.nose / 60, 33); if (groan > 0 || tight > 0) { to(F.sq1.frequency, sq, 0.08); to(F.sq2.frequency, sq, 0.08); to(F.sq1.Q, groan > tight ? 22 : 60, 0.05); } L.squeal.set(Math.max(tight * 1.5, groan * 0.6 * (0.7 + 0.5 * noise2(now * 5, 12))) * near);
    // Loco: inverter steps, gear mesh, transformer hum and blowers, all by distance to the machine room.
    const ln = s.cab ? 0.55 : 1 / (1 + (s.locoDist / 13) ** 1.6), effort = s.accel > 0.03 ? 0.55 + Math.min(0.6, s.accel * 1.6) : s.accel < -0.05 ? 0.55 : 0.28, moving = v > 0.15, dop = s.inside ? 1 : SOUND / (SOUND + clamp(s.locoRate, -90, 90)); to(O.motor.frequency, inverterHz(v) * dop, 0.035); to(O.gear.frequency, Math.max(20, (v / WHEEL_TURN) * 72 * dop), 0.06); L.motor.set(moving ? ln * effort * 0.075 * (1 - 0.45 * smooth(12, 30, v)) : 0, 0.07); L.gear.set(moving ? ln * effort * 0.05 * smooth(1, 14, v) : 0); L.hum.set(ln * 0.028); L.blower.set(ln * (0.16 + 0.24 * effort * (moving ? 1 : 0.4)));
    // Passing train: pressure thud, broad roar gated by the coach gaps, its own wheel beat.
    // Each part of it comes at us, passes and leaves, so the whole sound drops in pitch as the nose and then the tail go by.
    const p = s.passing, pv = Math.max(6, s.passingSpeed), gap = s.passGap ?? (p > 1e-4 ? -14 * Math.log(p) : Infinity), coming = s.coming ?? p > this.was.passing, reach = gap < 260 ? 1 / (1 + (gap / 17) ** 1.5) : 0, rel = (coming ? 1 : -1) * pv * smooth(0, 16, gap), bend = SOUND / (SOUND - clamp(rel, -110, 110)), pk = Math.max(reach, p) * Math.min(1.5, pv / 45);
    to(O.gaps.frequency, pv / 24); to(F.pass.frequency, (420 + 9 * pv) * bend ** 2, 0.12); L.pass.set(pk * 0.56, 0.06); L.passLow.set(pk * 0.36, 0.06); to(O.passEng.frequency, 100 * bend, 0.05); L.passEng.set(coming || gap < 1 ? pk * 0.045 * (this.passNose > 0 ? this.passNose : 1) : 0, 0.12); this.passNose = gap < 1 ? Math.max(0, this.passNose - pv * 0.0022) : coming ? 1 : 0;
    if (p > 0.25 && this.was.passing <= 0.25 && coming !== false) this.shot('whump', 0.5 * Math.min(1.3, pv / 45), { where: 'both' }); if (coming && gap < 150 && this.was.gap >= 150 && this.rnd() < 0.55) this.sweep('farhorn', 0.2, pv, gap);
    L.fan.set(body * (s.ac ? 0.22 : s.fan ? 0.24 : 0), 0.7); to(O.fanHum.frequency, s.fan && !s.ac ? 57 : 34, 0.8); L.fanHum.set(body * (s.ac ? 0.01 : s.fan ? 0.014 : 0), 0.6); const roof = body * (s.roof ?? 1); L.rain.set(s.rain * (0.1 + 0.07 * V + (1 - body) * 0.06) * (1 - tun)); L.roof.set(s.rain * roof * 0.42 * (1 - tun), 0.4);
    this.nature(s, now, v, tun, open); this.tunnel(s, now, w); this.wheels(s, now, ahead, V, near); if (p > 0.2) this.passingWheels(p, pv, now, ahead); else this.passDone = now;
    // Brakes: air as the train settles, a short puff as it frees them.
    if (this.was.moving && !moving) { this.shot('air', 0.24 * Math.max(0.3, near), { where: s.inside ? 'both' : 'air' }); this.at.puff = now + 7 + this.rnd() * 9; } if (!this.was.moving && moving) this.shot('puff', 0.2 * Math.max(0.3, near), { where: s.inside ? 'both' : 'air' }); if (!moving && now > this.at.puff) { this.shot('puff', 0.16 * near + 0.03, { rate: 0.9 + this.rnd() * 0.3 }); this.at.puff = now + 9 + this.rnd() * 16; }
    this.horn.place(s); this.was = { passing: p, gap, tunnel: tun, speed: v, accel: s.accel, moving, crossing: s.crossing };
  }
  /** One long sound from a moving source: pitch and level follow its distance along the other line. */
  private sweep(name: string, gain: number, v: number, gap: number) { const b = this.bank.get(name); if (!b) return; const ac = this.ac, t = ac.currentTime + 0.02, s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; g.gain.setValueAtTime(0, t); for (let i = 0; i <= 24; i++) { const u = (i / 24) * 2.6, x = gap - v * u, d = Math.hypot(x, 5), q = SOUND / (SOUND - (v * x) / d); if (i) { s.playbackRate.linearRampToValueAtTime(q, t + u); g.gain.linearRampToValueAtTime(gain / (1 + d / 28), t + u); } else s.playbackRate.setValueAtTime(q, t); } s.connect(g).connect(this.fxAir); this.voices++; s.onended = () => { this.voices--; g.disconnect(); }; s.start(t); }
  private nature(s: Sense, now: number, v: number, tun: number, open: number) {
    const L = this.L, hush = (1 - tun) * (1 - 0.72 * smooth(2, 24, v)); for (const k of ['crickets', 'crowd', 'roofrain'] as const) { const g = this.bedNode[k], b = this.bank.get(k); if (g && b) { const n = this.ac.createBufferSource(); n.buffer = b; n.loop = true; n.connect(g); n.start(); this.srcs.push(n); delete this.bedNode[k]; } }
    const town = s.biome === 'urban' || s.biome === 'mumbai_urban' ? 0.35 : 1; L.crickets.set(s.night * hush * town * (1 - 0.6 * s.crowd) * (1 - s.rain * 0.7) * (0.085 + 0.02 * noise2(now * 0.13, 2)), 0.4); L.river.set(s.river * hush * 0.3 * (0.85 + 0.15 * noise2(now * 0.7, 9)), 0.4); L.crowd.set(s.crowd * (1 - tun) * (1 - 0.6 * smooth(4, 18, v)) * (0.5 - 0.22 * s.night), 0.5);
    const r = this.rnd, day = 1 - s.night; if (now > this.at.bird) { const dawn = Math.exp(-((s.hour - 6.6) ** 2) / 1.5) + 0.7 * Math.exp(-((s.hour - 17.7) ** 2) / 1.2), rate = day * (0.35 + dawn) * (1 - 0.6 * s.crowd) * hush; if (rate > 0.05) { const set = BIRDS[s.biome] ?? BIRDS.all, far = r(); this.shot(`${set[Math.floor(r() * set.length)]}${r() < 0.5 ? 0 : 1}`, (0.03 + 0.12 * (1 - far) ** 2) * (0.4 + 0.6 * hush) * open, { where: 'amb', rate: 0.93 + r() * 0.14, pan: r() * 1.6 - 0.8, lp: 9000 - 6000 * far }); } this.at.bird = now + (0.8 + r() * 4.5) / Math.max(0.2, rate); }
    if (now > this.at.dog) { if (s.night > 0.4 && s.village > 0.05) this.shot(`dog${Math.floor(r() * 3)}`, (0.03 + 0.07 * r()) * s.village * hush, { where: 'amb', rate: 0.9 + r() * 0.2, pan: r() * 1.4 - 0.7 }); this.at.dog = now + 5 + r() * 19; }
    if (now > this.at.chime && s.crowd > 0.3 && v < 6) this.announce(s.crowd * (1 - 0.35 * s.night));
    // Gate gong at a level crossing, pitched by our own approach.
    if (Math.abs(s.crossing) < 170 && now > this.at.gong) { const d = Math.hypot(s.crossing, 9), rate = SOUND / (SOUND - (v * s.crossing) / d); this.shot('gong', 0.5 / (1 + d / 14), { where: 'amb', rate, lp: 9000 - 40 * d }); this.at.gong = now + 0.44; }
  }
  /** Reverb is only in the graph while there is a tunnel around us. */
  private tunnel(s: Sense, now: number, w: number) {
    const on = s.tunnel > 0.02, b = this.bank.get('tunnel'); if (on && !this.verbOn && b) { if (!this.verb) { this.verb = this.ac.createConvolver(); this.verb.normalize = false; this.verb.buffer = b; this.verbIn.connect(this.verb).connect(this.win); } this.air.connect(this.verbIn); this.verbOn = true; } if (!on && this.verbOn && this.was.tunnel <= 0.02) { this.air.disconnect(this.verbIn); this.verbOn = false; } this.verbIn.gain.setTargetAtTime(s.tunnel * 0.85, now, 0.15);
    // Pressure at the mouth: a thud, then a second of dulled ears.
    const inn = s.tunnel > 0.35 && this.was.tunnel <= 0.35, outt = s.tunnel < 0.35 && this.was.tunnel >= 0.35; if ((inn || outt) && s.speed > 6) { const k = Math.min(1.2, s.speed / 25); this.shot('whump', (inn ? 0.6 : 0.3) * k, { where: 'both' }); if (inn && s.inside) { const f = this.ear.frequency; f.cancelScheduledValues(now); f.setTargetAtTime(1500 + 1500 * w, now, 0.08); f.setTargetAtTime(18000, now + 0.7, 0.5); } }
  }
  /** Each axle meets each joint at the moment its real position does: da-dak (2.56 m), da-dak (14.9 m on), then the next coach. */
  private wheels(s: Sense, now: number, ahead: number, V: number, near: number) {
    const v = s.speed; if (v < 0.4 || near < 0.05) { this.done = now; return; } const t0 = Math.max(this.done, now), t1 = now + ahead; if (t1 <= t0) return; this.done = t1; const n0 = s.nose + v * (t0 - now), n1 = s.nose + v * (t1 - now), reach = s.inside ? 21 : 30, drift = s.inside ? v * ahead : 0; this.joints.length = 0; this.jointsIn(s.ear - reach, s.ear + reach + drift, this.joints);
    const force = Math.min(1.25, 0.3 + 0.75 * V) * (s.cab ? 0.6 : 1); for (const j of this.joints) for (let i = 0; i < s.axles.length; i++) { const o = s.axles[i]; if (o < n0 - j.s) continue; if (o >= n1 - j.s) break; const t = now + (j.s + o - s.nose) / v, ear = s.inside ? s.ear + v * (t - now) : s.ear, d = Math.hypot(j.s - ear, Math.max(0, s.side - 1.5)), g = j.g * force * 0.8 / (1 + (d / 8) ** 2); if (g > 0.012) { const k = (i * 7 + Math.round(j.s)) % 3; if (j.frog) this.shot('frog', g * 0.55, { t, rate: 0.94 + 0.1 * this.rnd(), where: 'air' }); this.shot(`hit${k}`, g * (0.9 + 0.2 * this.rnd()), { t, rate: (i & 1 ? 1.05 : 0.95) * (0.97 + 0.06 * this.rnd()), where: s.inside ? 'both' : 'air' }); } }
  }
  private passingWheels(k: number, v: number, now: number, ahead: number) { const t0 = Math.max(this.passDone, now), t1 = now + ahead; this.passDone = t1; const pat = [2.8, 5.36, 17.7, 20.26]; for (let c = Math.floor((t0 * v) / 24); c <= Math.ceil((t1 * v) / 24); c++) for (const x of pat) { const t = (c * 24 + x) / v; if (t >= t0 && t < t1) this.shot(`hit${c % 3 < 0 ? 0 : c % 3}`, 0.28 * k * lerp(0.8, 1.1, this.rnd()), { t, rate: 1.12, where: 'air' }); } }
}
