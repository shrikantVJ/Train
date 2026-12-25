import type { Coach, Consist, TrainType } from '../../core/contracts';
import type { VehicleDims } from './motion';

/** Sizes mirror blender/lib/specs.py. */
const LHB: VehicleDims = { length: 24.0, pivot: 7.45, height: 4.039, width: 3.24, floor: 1.303 };
const WAP7: VehicleDims = { length: 20.562, pivot: 6.0, height: 4.255, width: 3.152, floor: 1.4 };
const BOXN: VehicleDims = { length: 10.713, pivot: 3.2625, height: 3.225, width: 3.2, floor: 1.27 };
/** ICF coach over buffers, suburban unit over couplers, twin cab diesel over buffers. Sizes mirror blender/assets/{icf_common,emu_common,wdp4d}.py. */
const ICF: VehicleDims = { length: 22.297, pivot: 7.3915, height: 4.085, width: 3.245, floor: 1.313 };
const EMU: VehicleDims = { length: 21.336, pivot: 7.315, height: 4.0, width: 3.658, floor: 1.2 };
const WDP4D: VehicleDims = { length: 21.24, pivot: 6.35, height: 4.2, width: 3.2, floor: 1.72 };
interface Kit { dims: VehicleDims; bogie: string; radius: number }
/** Body size, bogie and wheel of a vehicle, by the start of its asset name. */
const KITS: [string, Kit][] = [
  ['wap7', { dims: WAP7, bogie: 'bogie_wap7', radius: 0.546 }], ['wdp4d', { dims: WDP4D, bogie: 'bogie_wap7', radius: 0.546 }], ['icf_', { dims: ICF, bogie: 'icf_bogie', radius: 0.4575 }],
  ['emu_', { dims: EMU, bogie: 'icf_bogie', radius: 0.4575 }], ['wagon', { dims: BOXN, bogie: 'bogie_wagon', radius: 0.5 }], ['', { dims: LHB, bogie: 'bogie_fiat', radius: 0.4575 }],
];
const kitOf = (c: Coach): Kit => KITS.find(([k]) => c.asset.startsWith(k))![1];
export const dimsOf = (c: Coach): VehicleDims => kitOf(c).dims;
export const bogieOf = (c: Coach): string => kitOf(c).bogie;
export const wheelRadius = (c: Coach): number => kitOf(c).radius;
export const isBogie = (asset: string): boolean => /bogie/.test(asset);
/** Engines keep their own paint whatever the coaches wear. */
export const ownPaint = (asset: string): boolean => asset === 'wap7' || asset === 'wdp4d';
/** Roof current collector: electric engines and the motor coaches of a multiple unit. */
export const hasPanto = (asset: string): boolean => asset === 'wap7' || asset === 'emu_motor' || asset === 'emu_mid';
export const isUnit = (asset: string): boolean => asset.startsWith('emu_');
/** Seats by the windows, for the people we show there: x of each bay, half the gap between facing seats, distance of the seat from the middle. */
export interface Bays { x: number[]; half: number; side: number }
const row = (n: number, x0: number, pitch: number) => Array.from({ length: n }, (_, i) => x0 + i * pitch), BAYS: [string, Bays][] = [
  ['icf_', { x: row(9, -6.8, 1.7), half: 0.48, side: 1.2 }], ['emu_trailer', { x: [-9.4, -5.58, -4.48, -0.55, 0.55, 4.48, 5.58, 9.4], half: 0.32, side: 1.36 }], ['emu_mid', { x: [-9.4, -5.6, -4.5, -0.6, 0.5, 4.2], half: 0.32, side: 1.36 }], ['emu_motor', { x: [-9.45, -5.8, -4.7, -1.2, -0.1, 3.4], half: 0.32, side: 1.36 }], ['', { x: row(10, -8.1, 1.8), half: 0.5, side: 1.2 }],
];
export const baysOf = (asset: string): Bays => BAYS.find(([k]) => asset.startsWith(k))![1];

/** Livery colours in sRGB: a = main side colour, b = band, roof tint. The LHB red and grey scheme is the default. */
export interface Livery { a: string; b: string }
const LIVERIES: Record<string, Livery> = {
  lhb_red: { a: '#9c1f22', b: '#a9aaa7' }, icf_blue: { a: '#1d4a86', b: '#8ab4cc' }, rajdhani: { a: '#a01e20', b: '#c9c6bd' }, shatabdi: { a: '#2f6fae', b: '#c4c8c9' }, duronto: { a: '#8fae2c', b: '#d9b21f' },
  tejas: { a: '#c9791d', b: '#5b4a3e' }, garibrath: { a: '#2f7d4a', b: '#c8b23a' }, humsafar: { a: '#2a4f86', b: '#c8742a' }, vandebharat: { a: '#dfe3e6', b: '#23528f' }, vandebharat_orange: { a: '#d4591f', b: '#55585b' }, amrit: { a: '#c4581c', b: '#6b6e70' }, suburban: { a: '#d3d4d6', b: '#5b3a86' }, memu: { a: '#cfc4a0', b: '#7a2430' }, passenger: { a: '#1d4a86', b: '#8ab4cc' }, freight: { a: '#6b2c20', b: '#3b3431' },
};
export const liveryOf = (id: string): Livery | null => LIVERIES[id] ?? null;
export const DEFAULT_LIVERY = 'lhb_red';
export function liveryFor(t: TrainType | 'freight' | string): string { return ({ rajdhani: 'rajdhani', shatabdi: 'shatabdi', duronto: 'duronto', tejas: 'tejas', garibrath: 'garibrath', vandebharat: 'vandebharat', suburban: 'suburban', passenger: 'passenger', freight: 'freight', superfast: 'lhb_red', express: 'icf_blue', special: 'lhb_red' } as Record<string, string>)[t] ?? DEFAULT_LIVERY; }

const C = (label: string, kind: Coach['kind'], asset: string): Coach => ({ label, kind, asset });
/** Coach order for the simulated trains we meet. Typical makeup, not a real roster. */
export function simulatedConsist(type: string, seed: number): Consist {
  const livery = liveryFor(type), coaches: Coach[] = [C('ENG', 'loco', 'wap7')];
  if (type === 'freight') { for (let i = 0; i < 27 + Math.floor(seed * 18); i++) coaches.push(C('', 'general', 'wagon_boxn')); return { coaches, livery, source: 'simulated', approx: true, vmaxKmh: 75 }; }
  const run = (n: number, l: string, k: Coach['kind'], a: string) => { for (let i = 1; i <= n; i++) coaches.push(C(`${l}${n > 1 || l.length === 1 ? i : ''}`, k, a)); };
  if (type === 'rajdhani' || type === 'duronto' || type === 'tejas' || type === 'garibrath') { run(1, 'EOG', 'eog', 'lhb_eog'); run(9, 'B', 'ac3', 'lhb_ac3'); run(4, 'A', 'ac2', 'lhb_ac2'); run(1, 'EOG', 'eog', 'lhb_eog'); }
  else if (type === 'shatabdi' || type === 'vandebharat') { run(1, 'EOG', 'eog', 'lhb_eog'); run(11, 'C', 'chair', 'lhb_chair'); run(1, 'EOG', 'eog', 'lhb_eog'); }
  else if (type === 'suburban') { coaches.length = 0; coaches.push(C('M1', 'loco', 'emu_motor')); for (const k of 'TTTMTTMTTT') coaches.push(C('', 'general', k === 'M' ? 'emu_mid' : 'emu_trailer')); coaches.push(C('M4', 'general', 'emu_motor')); }
  else if (type === 'passenger') { run(10, 'GS', 'general', 'icf_general'); }
  else if (type === 'express') { run(2, 'GS', 'general', 'icf_general'); run(9, 'S', 'sleeper', 'icf_sleeper'); run(2, 'B', 'ac3', 'icf_ac3'); run(1, 'A', 'ac2', 'icf_ac3'); run(2, 'GS', 'general', 'icf_general'); }
  else { run(1, 'EOG', 'eog', 'lhb_eog'); run(2, 'GS', 'general', 'lhb_general'); run(7, 'S', 'sleeper', 'lhb_sleeper'); run(4, 'B', 'ac3', 'lhb_ac3'); run(2, 'A', 'ac2', 'lhb_ac2'); run(1, 'EOG', 'eog', 'lhb_eog'); }
  return { coaches, livery, source: 'simulated', approx: true, vmaxKmh: 110 };
}
