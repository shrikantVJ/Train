import type { Coach, Consist, TrainType } from '../../core/contracts';
import type { VehicleDims } from './motion';

/** Sizes mirror blender/lib/specs.py. */
const LHB: VehicleDims = { length: 24.0, pivot: 7.45, height: 4.039, width: 3.24, floor: 1.303 };
const WAP7: VehicleDims = { length: 20.562, pivot: 6.0, height: 4.255, width: 3.152, floor: 1.4 };
const BOXN: VehicleDims = { length: 10.713, pivot: 3.2625, height: 3.225, width: 3.2, floor: 1.27 };
export const dimsOf = (c: Coach): VehicleDims => (c.kind === 'loco' ? WAP7 : c.asset.startsWith('wagon') ? BOXN : LHB);
export const bogieOf = (c: Coach): string => (c.kind === 'loco' ? 'bogie_wap7' : c.asset.startsWith('wagon') ? 'bogie_wagon' : 'bogie_fiat');
export const wheelRadius = (c: Coach): number => (c.kind === 'loco' ? 0.546 : c.asset.startsWith('wagon') ? 0.5 : 0.4575);

/** Livery colours in sRGB: a = main side colour, b = band, roof tint. The LHB red and grey scheme is the default. */
export interface Livery { a: string; b: string }
const LIVERIES: Record<string, Livery> = {
  lhb_red: { a: '#9c1f22', b: '#a9aaa7' }, icf_blue: { a: '#1d4f8f', b: '#8fb6cf' }, rajdhani: { a: '#a01e20', b: '#c9c6bd' }, shatabdi: { a: '#2f6fae', b: '#c4c8c9' }, duronto: { a: '#8fae2c', b: '#d9b21f' },
  tejas: { a: '#c9791d', b: '#5b4a3e' }, garibrath: { a: '#2f7d4a', b: '#c8b23a' }, humsafar: { a: '#2a4f86', b: '#c8742a' }, vandebharat: { a: '#dfe3e6', b: '#23528f' }, vandebharat_orange: { a: '#d4591f', b: '#55585b' }, amrit: { a: '#c4581c', b: '#6b6e70' }, suburban: { a: '#d9d9dc', b: '#6a3f94' }, passenger: { a: '#27528a', b: '#b9c1c4' }, freight: { a: '#6b2c20', b: '#3b3431' },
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
  else if (type === 'shatabdi' || type === 'vandebharat') { run(1, 'EOG', 'eog', 'lhb_eog'); run(11, 'C', 'chair', 'lhb_ac3'); run(1, 'EOG', 'eog', 'lhb_eog'); }
  else if (type === 'passenger' || type === 'suburban') { run(10, 'GS', 'general', 'lhb_general'); }
  else { run(1, 'EOG', 'eog', 'lhb_eog'); run(2, 'GS', 'general', 'lhb_general'); run(7, 'S', 'sleeper', 'lhb_sleeper'); run(4, 'B', 'ac3', 'lhb_ac3'); run(2, 'A', 'ac2', 'lhb_ac2'); run(1, 'EOG', 'eog', 'lhb_eog'); }
  return { coaches, livery, source: 'simulated', approx: true, vmaxKmh: 110 };
}
