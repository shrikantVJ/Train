/**
 * Plant catalogue. A "variant" is one model node with its own LODs and draw lists; the land rules pick variants by species name.
 * Species names are the ones used in src/world/biomes.ts.
 */
export type Layer = 'tree' | 'ground';
export type Shape = 'coconut' | 'fan' | 'broad' | 'thorn' | 'tall' | 'cane' | 'banana' | 'conifer' | 'blades' | 'stalks' | 'bush' | 'rosette' | 'pads';

export interface Variant {
  id: string; asset: string; layer: Layer;
  /** height in metres: sizes the stand-in model and the wind bend */ height: number;
  /** stand-in look, used only while the real model is missing */ shape: Shape; color: string;
  /** 0..1 how much light passes through the leaves */ translucency: number;
  /** wind response: 1 = grass, 0.2 = stiff tree */ flex: number;
  /** patch edge in metres for ground cover */ patch: number;
}
const tree = (id: string, asset: string, height: number, shape: Shape, color: string, flex = 0.35, translucency = 0.5): Variant => ({ id, asset, layer: 'tree', height, shape, color, translucency, flex, patch: 0 });
const ground = (id: string, height: number, shape: Shape, color: string, flex = 1, translucency = 0.6, patch = 1.5): Variant => ({ id, asset: 'veg_ground', layer: 'ground', height, shape, color, translucency, flex, patch });
const P = 'veg_palms', T = 'veg_trees';

export const VARIANTS: Variant[] = [
  tree('coconut_a', P, 13, 'coconut', '#66793a', 0.6), tree('coconut_b', P, 11, 'coconut', '#62773a', 0.6), tree('coconut_c', P, 15, 'coconut', '#6c7a3c', 0.6),
  tree('palmyra_a', P, 14, 'fan', '#66744a', 0.3), tree('palmyra_b', P, 11, 'fan', '#6a7550', 0.3), tree('banana_clump', P, 3.6, 'banana', '#6f8f35', 0.8, 0.9), tree('date_palm', P, 7, 'coconut', '#6d7a52', 0.4), tree('areca', P, 11, 'coconut', '#5f7f38', 0.6),
  tree('neem_a', T, 9, 'broad', '#5f6f37'), tree('neem_b', T, 7.5, 'broad', '#66733a'), tree('tamarind_a', T, 12, 'broad', '#566539'), tree('banyan', T, 14, 'broad', '#4f6233'), tree('gulmohar', T, 8, 'broad', '#66773c'),
  tree('prosopis_a', T, 4.5, 'thorn', '#7a7f50'), tree('prosopis_b', T, 3.4, 'thorn', '#7f7f55'), tree('teak_a', T, 12, 'broad', '#7d7a3f'), tree('eucalyptus_a', T, 16, 'tall', '#74825a', 0.5), tree('bamboo_clump', T, 9, 'cane', '#8b8f4a', 0.8), tree('pine_a', T, 16, 'conifer', '#4c5c38'),

  ground('paddy', 0.85, 'blades', '#8a9a3c', 1, 0.8), ground('paddy_gold', 0.85, 'blades', '#b0983f', 1, 0.8), ground('sugarcane', 2.6, 'stalks', '#8a9a4a', 0.8, 0.8, 2), ground('jowar', 1.9, 'stalks', '#a59a58', 0.8), ground('tur', 1.4, 'bush', '#74803c', 0.6), ground('cotton', 1, 'bush', '#7b7a48', 0.4), ground('wheat', 0.8, 'blades', '#9aa04a', 1), ground('mustard', 1.2, 'stalks', '#a8a03a', 0.9), ground('stubble', 0.22, 'blades', '#c0a568', 0.1, 0.3),
  ground('grass_dry_a', 0.6, 'blades', '#bb9f62', 1, 0.5), ground('grass_dry_b', 0.45, 'blades', '#b2955c', 1, 0.5), ground('grass_green_a', 0.5, 'blades', '#84904a', 1, 0.7), ground('grass_green_b', 0.38, 'blades', '#8b9450', 1, 0.7), ground('reeds', 2.1, 'stalks', '#a59c62', 1), ground('scrub_a', 1.1, 'bush', '#74764a', 0.4), ground('scrub_b', 0.8, 'bush', '#7e7a50', 0.4), ground('scrub_c', 1.5, 'bush', '#6c7044', 0.4),
  ground('agave', 1.2, 'rosette', '#7d9079', 0.05, 0.3), ground('lotus_patch', 0.35, 'pads', '#6a8a4c', 0.1), ground('weeds_track', 0.42, 'blades', '#8c8a50', 1), ground('marigold', 0.7, 'bush', '#c98a26', 0.4),
];
export const INDEX = new Map(VARIANTS.map((v, i) => [v.id, i]));

/** Species name to variant ids. */
const SPECIES: Record<string, string[]> = {
  coconut: ['coconut_a', 'coconut_b', 'coconut_c'], palmyra: ['palmyra_a', 'palmyra_b'], banana: ['banana_clump'], date: ['date_palm'], areca: ['areca'], neem: ['neem_a', 'neem_b'], tamarind: ['tamarind_a'], banyan: ['banyan'], gulmohar: ['gulmohar'],
  prosopis: ['prosopis_a', 'prosopis_b'], teak: ['teak_a'], eucalyptus: ['eucalyptus_a'], bamboo: ['bamboo_clump'], pine: ['pine_a'], scrub: ['scrub_a', 'scrub_b', 'scrub_c'], grass_dry: ['grass_dry_a', 'grass_dry_b'], grass_green: ['grass_green_a', 'grass_green_b'],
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
