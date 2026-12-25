/**
 * Plant catalogue. A "variant" is one model node with its own LODs and draw lists; the land rules pick variants by species name.
 * Species names are the ones used in src/world/biomes.ts.
 */
import type { BiomeId } from '../../core/contracts';
import { BIOMES } from '../biomes';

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
const P = 'veg_palms', T = 'veg_trees';

export const VARIANTS: Variant[] = [
  tree('coconut_a', P, 13, 'coconut', '#66793a', 0.6), tree('coconut_b', P, 11, 'coconut', '#62773a', 0.6), tree('coconut_c', P, 15, 'coconut', '#6c7a3c', 0.6),
  tree('palmyra_a', P, 14, 'fan', '#66744a', 0.3), tree('palmyra_b', P, 11, 'fan', '#6a7550', 0.3), tree('banana_clump', P, 3.6, 'banana', '#6f8f35', 0.8, 0.9), tree('date_palm', P, 7, 'coconut', '#6d7a52', 0.4), tree('areca', P, 11, 'coconut', '#5f7f38', 0.6),
  tree('neem_a', T, 11.5, 'broad', '#5f6f37'), tree('neem_b', T, 8.2, 'broad', '#66733a'), tree('neem_c', T, 9.6, 'broad', '#66733a'), tree('mango_a', T, 10, 'broad', '#4b5c30'), tree('mango_b', T, 7.6, 'broad', '#4b5c30'), tree('tamarind_a', T, 13.5, 'broad', '#566539'), tree('tamarind_b', T, 10.5, 'broad', '#566539'),
  tree('banyan', T, 14, 'broad', '#4f6233'), tree('peepal_a', T, 13, 'broad', '#66773c'), tree('gulmohar', T, 7.6, 'broad', '#66773c'), tree('babul_a', T, 6.8, 'thorn', '#66703f'), tree('babul_b', T, 4.6, 'thorn', '#66703f'),
  tree('prosopis_a', T, 5, 'thorn', '#7a7f50'), tree('prosopis_b', T, 3.3, 'thorn', '#7f7f55'), tree('prosopis_c', T, 2.3, 'thorn', '#7f7f55'), tree('teak_a', T, 14.6, 'broad', '#7d7a3f'), tree('teak_b', T, 11.5, 'broad', '#8d7a4f'), tree('eucalyptus_a', T, 20, 'tall', '#74825a', 0.5), tree('eucalyptus_b', T, 16.5, 'tall', '#74825a', 0.5),
  tree('bamboo_clump', T, 11, 'cane', '#8b8f4a', 0.8), tree('bare_a', T, 7.4, 'thorn', '#7d6a50', 0.3, 0.1), tree('pine_a', T, 17, 'conifer', '#4c5c38'),

  ground('paddy', 0.85, 'blades', '#8a9a3c', 1, 0.8), ground('paddy_gold', 0.85, 'blades', '#b0983f', 1, 0.8), ground('sugarcane', 2.6, 'stalks', '#8a9a4a', 0.8, 0.8, 2), ground('jowar', 1.9, 'stalks', '#a59a58', 0.8), ground('tur', 1.4, 'bush', '#74803c', 0.6), ground('cotton', 1, 'bush', '#7b7a48', 0.4), ground('wheat', 0.8, 'blades', '#9aa04a', 1), ground('mustard', 1.2, 'stalks', '#a8a03a', 0.9), ground('stubble', 0.22, 'blades', '#c0a568', 0.1, 0.3),
  ground('grass_dry_a', 0.6, 'blades', '#bb9f62', 1, 0.5), ground('grass_dry_b', 0.45, 'blades', '#b2955c', 1, 0.5), ground('grass_green_a', 0.5, 'blades', '#84904a', 1, 0.7), ground('grass_green_b', 0.38, 'blades', '#8b9450', 1, 0.7), ground('reeds', 2.1, 'stalks', '#a59c62', 1), ground('scrub_a', 1.1, 'bush', '#74764a', 0.4), ground('scrub_b', 0.8, 'bush', '#7e7a50', 0.4), ground('scrub_c', 1.5, 'bush', '#6c7044', 0.4),
  ground('agave', 1.2, 'rosette', '#7d9079', 0.05, 0.3), ground('lotus_patch', 0.35, 'pads', '#6a8a4c', 0.1), ground('weeds_track', 0.42, 'blades', '#8c8a50', 1), ground('marigold', 0.7, 'bush', '#c98a26', 0.4),
];
const GAIN: Record<string, [number, number, number]> = { coconut: [0.66, 0.84, 0.62], banana: [0.85, 0.85, 0.8], grass_dry: [0.62, 0.57, 0.5], scrub_b: [0.62, 0.7, 0.56], scrub_a: [0.8, 1.0, 0.72], scrub_c: [1.0, 0.92, 0.82], weeds_track: [0.7, 0.68, 0.6], grass_green: [0.72, 0.78, 0.62], stubble: [0.75, 0.68, 0.6], paddy: [0.85, 0.88, 0.8] };
/** Low thorn scrub is a small prosopis: real branches read far better than crossed pictures. */
const FROM: Record<string, [string, number]> = { scrub_a: ['prosopis_c', 0.44], scrub_c: ['prosopis_c', 0.6] };
for (const v of VARIANTS) { const f = FROM[v.id]; if (f) v.from = { asset: T, node: f[0], size: f[1] }; }
for (const v of VARIANTS) for (const k in GAIN) if (v.id.startsWith(k)) v.gain = GAIN[k];
export const INDEX = new Map(VARIANTS.map((v, i) => [v.id, i]));

/** Species name to variant ids. */
const SPECIES: Record<string, string[]> = {
  coconut: ['coconut_a', 'coconut_b', 'coconut_c'], palmyra: ['palmyra_a', 'palmyra_b'], banana: ['banana_clump'], date: ['date_palm'], areca: ['areca'], neem: ['neem_a', 'neem_b', 'neem_c'], mango: ['mango_a', 'mango_b'], tamarind: ['tamarind_a', 'tamarind_b'], peepal: ['peepal_a'], babul: ['babul_a', 'babul_b'], bare: ['bare_a'], thicket: ['prosopis_a', 'prosopis_b', 'prosopis_c', 'prosopis_b', 'babul_b'], banyan: ['banyan'], gulmohar: ['gulmohar'],
  prosopis: ['prosopis_a', 'prosopis_b'], teak: ['teak_a', 'teak_b'], eucalyptus: ['eucalyptus_a', 'eucalyptus_b'], bamboo: ['bamboo_clump'], pine: ['pine_a'], scrub: ['scrub_a', 'scrub_b', 'scrub_c'], grass_dry: ['grass_dry_a', 'grass_dry_b'], grass_green: ['grass_green_a', 'grass_green_b'],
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

/** Tree mix of each region in late December, by share. Finer than the shared biome table: field and roadside trees people plant and keep, not only the wild ones. */
const TREES: Partial<Record<BiomeId, Record<string, number>>> = {
  tn_dry_plain: { palmyra: 0.24, coconut: 0.22, neem: 0.22, prosopis: 0.14, tamarind: 0.08, babul: 0.1 }, tn_delta_paddy: { coconut: 0.5, banana: 0.08, palmyra: 0.14, neem: 0.1, mango: 0.1, bamboo: 0.08 }, tn_coast_plain: { coconut: 0.28, palmyra: 0.24, neem: 0.18, eucalyptus: 0.12, mango: 0.12, tamarind: 0.06 }, palar_lakes: { palmyra: 0.3, coconut: 0.24, neem: 0.18, mango: 0.12, prosopis: 0.1, tamarind: 0.06 },
  seshachalam: { mango: 0.22, tamarind: 0.22, neem: 0.22, teak: 0.14, babul: 0.1, prosopis: 0.06, coconut: 0.04 }, rayalaseema: { neem: 0.36, babul: 0.24, prosopis: 0.2, tamarind: 0.08, palmyra: 0.07, bare: 0.05 }, black_cotton: { neem: 0.36, babul: 0.36, prosopis: 0.14, tamarind: 0.08, bare: 0.06 }, raichur_boulder: { neem: 0.32, babul: 0.26, prosopis: 0.16, palmyra: 0.14, tamarind: 0.08, bare: 0.04 },
  deccan_limestone: { neem: 0.38, babul: 0.34, tamarind: 0.12, prosopis: 0.1, bare: 0.06 }, deccan_plateau: { neem: 0.3, babul: 0.3, tamarind: 0.12, mango: 0.1, prosopis: 0.12, bare: 0.06 }, bhima_sugarcane: { neem: 0.26, babul: 0.22, mango: 0.18, tamarind: 0.12, coconut: 0.12, eucalyptus: 0.1 }, urban: { neem: 0.38, coconut: 0.16, gulmohar: 0.12, peepal: 0.12, mango: 0.12, tamarind: 0.1 },
  ghats: { teak: 0.38, mango: 0.14, tamarind: 0.12, neem: 0.1, bamboo: 0.18, bare: 0.08 }, konkan: { mango: 0.3, teak: 0.2, coconut: 0.2, bamboo: 0.14, tamarind: 0.1, bare: 0.06 }, mumbai_urban: { coconut: 0.26, gulmohar: 0.18, peepal: 0.16, mango: 0.16, tamarind: 0.12, neem: 0.12 },
  gangetic: { neem: 0.26, mango: 0.36, eucalyptus: 0.2, tamarind: 0.06, babul: 0.06, bamboo: 0.06 }, thar: { babul: 0.6, prosopis: 0.4 }, malwa: { neem: 0.28, mango: 0.18, teak: 0.2, babul: 0.2, tamarind: 0.08, bare: 0.06 }, assam: { bamboo: 0.4, coconut: 0.2, mango: 0.2, banana: 0.1, peepal: 0.1 }, odisha_coast: { coconut: 0.32, palmyra: 0.24, mango: 0.2, tamarind: 0.1, neem: 0.14 }, kerala: { coconut: 0.64, mango: 0.16, banana: 0.12, teak: 0.08 },
};
export const treesOf = (id: BiomeId): Record<string, number> => TREES[id] ?? BIOMES[id].trees;
