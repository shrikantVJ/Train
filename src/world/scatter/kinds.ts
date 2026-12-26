/**
 * Plant catalogue. A "variant" is one model node with its own LODs and draw lists; the land rules pick variants by species name.
 * Species names are the ones used in src/world/biomes.ts.
 */
import { BIOMES, type LandId } from '../biomes';

export type Layer = 'tree' | 'ground';
export type Shape = 'coconut' | 'fan' | 'broad' | 'thorn' | 'tall' | 'cane' | 'banana' | 'conifer' | 'blades' | 'stalks' | 'bush' | 'rosette' | 'pads';

export interface Variant {
  id: string; asset: string; layer: Layer;
  /** height in metres: sizes the stand-in model and the wind bend */ height: number;
  /** stand-in look, used only while the real model is missing */ shape: Shape; color: string;
  /** 0..1 how much light passes through the leaves */ translucency: number;
  /** wind response: 1 = grass, 0.2 = stiff tree */ flex: number;
  /** patch edge in metres for ground cover */ patch: number;
  /** take this model instead of the one named like the variant, at this size */ from?: { asset: string; node: string; size: number };
  /** colour correction of the model's picture, linear */ gain?: [number, number, number];
}
const tree = (id: string, asset: string, height: number, shape: Shape, color: string, flex = 0.35, translucency = 0.5): Variant => ({ id, asset, layer: 'tree', height, shape, color, translucency, flex, patch: 0 });
const ground = (id: string, height: number, shape: Shape, color: string, flex = 1, translucency = 0.6, patch = 1.5): Variant => ({ id, asset: 'veg_ground', layer: 'ground', height, shape, color, translucency, flex, patch });
const P = 'veg_palms', T = 'veg_trees', H = 'veg_hills';
const thing = (id: string, height: number, patch = 1): Variant => ({ id, asset: 'veg_clutter', layer: 'ground', height, shape: 'bush', color: '#7d7468', translucency: 0, flex: 0, patch });

export const VARIANTS: Variant[] = [
  tree('coconut_a', P, 13, 'coconut', '#66793a', 0.6), tree('coconut_b', P, 11, 'coconut', '#62773a', 0.6), tree('coconut_c', P, 15, 'coconut', '#6c7a3c', 0.6),
  tree('palmyra_a', P, 14, 'fan', '#66744a', 0.3), tree('palmyra_b', P, 11, 'fan', '#6a7550', 0.3), tree('banana_clump', P, 3.6, 'banana', '#6f8f35', 0.8, 0.9), tree('date_palm', P, 7, 'coconut', '#6d7a52', 0.4), tree('areca', P, 11, 'coconut', '#5f7f38', 0.6),
  tree('neem_a', T, 11.5, 'broad', '#5f6f37'), tree('neem_b', T, 8.2, 'broad', '#66733a'), tree('neem_c', T, 9.6, 'broad', '#66733a'), tree('mango_a', T, 10, 'broad', '#4b5c30'), tree('mango_b', T, 7.6, 'broad', '#4b5c30'), tree('tamarind_a', T, 13.5, 'broad', '#566539'), tree('tamarind_b', T, 10.5, 'broad', '#566539'),
  tree('banyan', T, 14, 'broad', '#4f6233'), tree('peepal_a', T, 13, 'broad', '#66773c'), tree('gulmohar', T, 7.6, 'broad', '#66773c'), tree('babul_a', T, 6.8, 'thorn', '#66703f'), tree('babul_b', T, 4.6, 'thorn', '#66703f'),
  tree('prosopis_a', T, 5, 'thorn', '#7a7f50'), tree('prosopis_b', T, 3.3, 'thorn', '#7f7f55'), tree('prosopis_c', T, 2.3, 'thorn', '#7f7f55'), tree('teak_a', T, 14.6, 'broad', '#7d7a3f'), tree('teak_b', T, 11.5, 'broad', '#8d7a4f'), tree('eucalyptus_a', T, 20, 'tall', '#74825a', 0.5), tree('eucalyptus_b', T, 16.5, 'tall', '#74825a', 0.5),
  tree('bamboo_clump', T, 11, 'cane', '#8b8f4a', 0.8), tree('bare_a', T, 7.4, 'thorn', '#7d6a50', 0.3, 0.1), tree('pine_a', T, 17, 'conifer', '#4c5c38'),
  tree('deodar_a', H, 25, 'conifer', '#3f4d3a', 0.25, 0.2), tree('deodar_b', H, 16, 'conifer', '#3f4d3a', 0.25, 0.2), tree('bluepine_a', H, 23, 'conifer', '#4c5c44', 0.3, 0.3), tree('chir_a', H, 22, 'conifer', '#5a6a3c', 0.35, 0.35), tree('chir_b', H, 14, 'conifer', '#5a6a3c', 0.35, 0.35),
  tree('chinar_a', H, 21, 'broad', '#7d6a50', 0.2, 0.1), tree('poplar_a', H, 20, 'tall', '#8a7c62', 0.5, 0.1), tree('willow_a', H, 8.5, 'tall', '#8a7140', 0.7, 0.1), tree('apple_a', H, 4.2, 'thorn', '#6d6052', 0.2, 0.1),
  tree('ever_a', H, 23, 'broad', '#3f5228', 0.25, 0.35), tree('ever_b', H, 15, 'broad', '#42562a', 0.3, 0.35), tree('ever_c', H, 8.5, 'broad', '#4b602e', 0.35, 0.4), tree('sal_a', H, 21, 'broad', '#5a6a34', 0.3, 0.45), tree('sal_b', H, 13, 'broad', '#5a6a34', 0.35, 0.45),

  ground('paddy', 0.85, 'blades', '#8a9a3c', 1, 0.8), ground('paddy_gold', 0.85, 'blades', '#b0983f', 1, 0.8), ground('sugarcane', 2.6, 'stalks', '#8a9a4a', 0.8, 0.8, 2), ground('jowar', 1.9, 'stalks', '#a59a58', 0.8), ground('tur', 1.4, 'bush', '#74803c', 0.6), ground('cotton', 1, 'bush', '#7b7a48', 0.4), ground('wheat', 0.8, 'blades', '#9aa04a', 1), ground('mustard', 1.2, 'stalks', '#a8a03a', 0.9), ground('stubble', 0.22, 'blades', '#c0a568', 0.1, 0.3),
  ground('grass_dry_a', 0.6, 'blades', '#bb9f62', 1, 0.22), ground('grass_dry_b', 0.45, 'blades', '#b2955c', 1, 0.22), ground('grass_green_a', 0.5, 'blades', '#84904a', 1, 0.7), ground('grass_green_b', 0.38, 'blades', '#8b9450', 1, 0.7), ground('reeds', 2.1, 'stalks', '#a59c62', 1), ground('scrub_a', 1.1, 'bush', '#74764a', 0.4), ground('scrub_b', 0.8, 'bush', '#7e7a50', 0.4), ground('scrub_c', 1.5, 'bush', '#6c7044', 0.4),
  ground('agave', 1.2, 'rosette', '#7d9079', 0.05, 0.3), ground('lotus_patch', 0.35, 'pads', '#6a8a4c', 0.1), ground('weeds_track', 0.42, 'blades', '#8c8a50', 1, 0.3), ground('marigold', 0.7, 'bush', '#c98a26', 0.4),
  thing('egret', 0.75), thing('stones_a', 0.22), thing('stones_b', 0.3), thing('rock_a', 0.7), thing('rock_b', 1.1), thing('trench_lids', 0.2, 2), thing('old_sleeper', 0.3, 2.7), thing('rail_piece', 0.2, 5), thing('litter_a', 0.15), thing('litter_b', 0.2), { ...thing('sprout_rows', 0.16, 1.6), flex: 0.5, translucency: 0.6 }, { ...thing('thorn_pile', 0.8, 1.8), flex: 0.1 }, { ...thing('creeper', 1.3, 2.2), flex: 0.25, translucency: 0.5 }, { ...thing('drybush', 0.9, 1.2), flex: 0.3 }, { ...thing('saffron', 0.12, 1.6), flex: 0.3, translucency: 0.4 },
];
const GAIN: Record<string, [number, number, number]> = { coconut: [0.42, 0.66, 0.4], rock_: [0.62, 0.60, 0.57], stones: [0.72, 0.69, 0.65], chir: [0.52, 0.58, 0.56], ever: [0.56, 0.64, 0.54], sal_: [0.62, 0.66, 0.56], deodar: [0.8, 0.78, 0.74], bluepine: [0.82, 0.8, 0.74], areca: [0.45, 0.62, 0.42], banana: [0.62, 0.74, 0.55], grass_dry: [0.52, 0.56, 0.68], cotton: [0.70, 0.74, 0.60], scrub_b: [0.62, 0.7, 0.56], scrub_a: [0.8, 1.0, 0.72], scrub_c: [1.0, 0.92, 0.82], weeds_track: [0.55, 0.58, 0.5], grass_green: [0.72, 0.78, 0.62], stubble: [0.75, 0.68, 0.6], reeds: [0.78, 0.76, 0.66], bamboo: [0.74, 0.88, 0.66], teak: [0.74, 0.86, 0.72], paddy: [0.85, 0.88, 0.8] };
/** Low thorn scrub is a small prosopis: real branches read far better than crossed pictures. */
const FROM: Record<string, [string, number]> = { scrub_a: ['prosopis_c', 0.44], scrub_c: ['prosopis_c', 0.6] };
for (const v of VARIANTS) { const f = FROM[v.id]; if (f) v.from = { asset: T, node: f[0], size: f[1] }; }
for (const v of VARIANTS) for (const k in GAIN) if (v.id.startsWith(k)) v.gain = GAIN[k];
export const INDEX = new Map(VARIANTS.map((v, i) => [v.id, i]));

/** Species name to variant ids. */
const SPECIES: Record<string, string[]> = {
  coconut: ['coconut_a', 'coconut_b', 'coconut_c'], palmyra: ['palmyra_a', 'palmyra_b'], banana: ['banana_clump'], date: ['date_palm'], areca: ['areca'], neem: ['neem_a', 'neem_b', 'neem_c'], mango: ['mango_a', 'mango_b'], tamarind: ['tamarind_a', 'tamarind_b'], peepal: ['peepal_a'], babul: ['babul_a', 'babul_b'], bare: ['bare_a'], thicket: ['prosopis_a', 'prosopis_b', 'prosopis_c', 'prosopis_b', 'babul_b'], banyan: ['banyan'], gulmohar: ['gulmohar'],
  prosopis: ['prosopis_a', 'prosopis_b'], teak: ['teak_a', 'teak_b'], eucalyptus: ['eucalyptus_a', 'eucalyptus_b'], bamboo: ['bamboo_clump'], pine: ['pine_a'], scrub: ['scrub_a', 'scrub_b', 'scrub_c'], grass_dry: ['grass_dry_a', 'grass_dry_b'], grass_green: ['grass_green_a', 'grass_green_b'],
  deodar: ['deodar_a', 'deodar_b', 'deodar_a'], bluepine: ['bluepine_a', 'bluepine_a', 'deodar_b'], chir: ['chir_a', 'chir_b', 'chir_a'], chinar: ['chinar_a'], poplar: ['poplar_a'], willow: ['willow_a'], apple: ['apple_a'], evergreen: ['ever_a', 'ever_b'], evergreen_low: ['ever_b', 'ever_c', 'ever_c'], sal: ['sal_a', 'sal_b', 'sal_a'], khejri: ['babul_a', 'babul_b'],
  wheat_young: ['sprout_rows'], stones: ['stones_a', 'stones_b'], litter: ['litter_a', 'litter_b'],
};
const lookup = new Map<string, number[]>();
/** Variant indexes of a species; r in 0..1 picks one. */
export function pick(species: string, r: number): number {
  let l = lookup.get(species); if (!l) lookup.set(species, (l = (SPECIES[species] ?? [species]).map((id) => INDEX.get(id) ?? -1).filter((i) => i >= 0)));
  return l.length ? l[Math.min(l.length - 1, Math.floor(r * l.length))] : -1;
}
/** Weighted choice from a biome list. */
export function choose(list: Record<string, number>, r: number): string {
  let sum = 0; for (const k in list) sum += list[k]; let t = r * sum, last = ''; for (const k in list) { last = k; t -= list[k]; if (t <= 0) return k; } return last;
}

/** Crops that are trees: planted as real trees on a grid. spacing m, species, size, reach m. */
export const ORCHARD: Record<string, { gap: number; sp: string; size: number; reach: number }> = { banana: { gap: 3.1, sp: 'banana', size: 0.75, reach: 400 }, orchard: { gap: 5, sp: 'apple', size: 1, reach: 800 }, poplars: { gap: 5.2, sp: 'poplar', size: 0.72, reach: 1400 }, areca_garden: { gap: 3.4, sp: 'areca', size: 0.95, reach: 500 }, cashew: { gap: 8.5, sp: 'evergreen_low', size: 0.72, reach: 1100 }, mango_orchard: { gap: 10.5, sp: 'mango', size: 0.9, reach: 1600 } };

/** Tree mix of each region in late December, by share. Finer than the shared biome table: field and roadside trees people plant and keep, not only the wild ones. */
const TREES: Partial<Record<LandId, Record<string, number>>> = {
  tn_dry_plain: { palmyra: 0.24, coconut: 0.22, neem: 0.22, prosopis: 0.14, tamarind: 0.08, babul: 0.1 }, tn_delta_paddy: { coconut: 0.5, banana: 0.08, palmyra: 0.14, neem: 0.1, mango: 0.1, bamboo: 0.08 }, tn_coast_plain: { coconut: 0.28, palmyra: 0.24, neem: 0.18, eucalyptus: 0.12, mango: 0.12, tamarind: 0.06 }, palar_lakes: { palmyra: 0.3, coconut: 0.24, neem: 0.18, mango: 0.12, prosopis: 0.1, tamarind: 0.06 },
  seshachalam: { mango: 0.22, tamarind: 0.22, neem: 0.22, teak: 0.14, babul: 0.1, prosopis: 0.06, coconut: 0.04 }, rayalaseema: { neem: 0.36, babul: 0.24, prosopis: 0.2, tamarind: 0.08, palmyra: 0.07, bare: 0.05 }, black_cotton: { neem: 0.36, babul: 0.36, prosopis: 0.14, tamarind: 0.08, bare: 0.06 }, raichur_boulder: { neem: 0.32, babul: 0.26, prosopis: 0.16, palmyra: 0.14, tamarind: 0.08, bare: 0.04 },
  deccan_limestone: { neem: 0.38, babul: 0.34, tamarind: 0.12, prosopis: 0.1, bare: 0.06 }, deccan_plateau: { neem: 0.3, babul: 0.3, tamarind: 0.12, mango: 0.1, prosopis: 0.12, bare: 0.06 }, bhima_sugarcane: { neem: 0.26, babul: 0.22, mango: 0.18, tamarind: 0.12, coconut: 0.12, eucalyptus: 0.1 }, urban: { neem: 0.38, coconut: 0.16, gulmohar: 0.12, peepal: 0.12, mango: 0.12, tamarind: 0.1 },
  ghats: { evergreen: 0.24, evergreen_low: 0.28, teak: 0.2, bamboo: 0.12, mango: 0.1, bare: 0.06 }, konkan: { mango: 0.3, teak: 0.2, coconut: 0.2, bamboo: 0.14, tamarind: 0.1, bare: 0.06 }, mumbai_urban: { coconut: 0.26, gulmohar: 0.18, peepal: 0.16, mango: 0.16, tamarind: 0.12, neem: 0.12 },
  gangetic: { neem: 0.24, mango: 0.34, eucalyptus: 0.2, peepal: 0.06, babul: 0.08, bamboo: 0.08 }, thar: { khejri: 0.6, prosopis: 0.4 }, malwa: { neem: 0.28, mango: 0.18, teak: 0.2, babul: 0.2, tamarind: 0.08, bare: 0.06 }, assam: { bamboo: 0.4, coconut: 0.2, mango: 0.2, banana: 0.1, peepal: 0.1 }, odisha_coast: { coconut: 0.32, palmyra: 0.24, mango: 0.2, tamarind: 0.1, neem: 0.14 }, kerala: { coconut: 0.64, mango: 0.16, banana: 0.12, teak: 0.08 },
};
export const treesOf = (id: LandId): Record<string, number> => TREES[id] ?? BIOMES[id].trees;
