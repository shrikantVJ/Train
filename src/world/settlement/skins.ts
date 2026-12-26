/** Loads the painted pictures and the tiling sets into the shared texture array, and says which layer holds what. */
import type * as THREE from 'three';
import type { Ctx } from '../../core/contracts';
import type { Layers } from './kit';
import type { Skins } from './town';

export async function loadSkins(ctx: Ctx, layers: Layers): Promise<Skins> {
  const set = async (n: string) => { try { return layers.of(n, (await ctx.assets.texture(`${n}_a`, { srgb: true, read: true })).image as ImageBitmap); } catch { return 0; } };
  const pic = new Map<string, ImageBitmap>(); try { const h = await ctx.assets.load('props_urban'); h.lods[h.lods.length - 1].traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.map && m.name.startsWith('town_')) pic.set(m.name, m.map.image as ImageBitmap); }); } catch (e) { console.warn('[settlement] painted textures', e); }
  // A picture and its lamplit twin must sit side by side in the array.
  const [plaster, brick, stone, tile, tin, concrete, soil, wood, thatch] = [await set('plaster'), await set('brick_red'), await set('stone_masonry'), await set('roof_tile_clay'), await set('corrugated_metal'), await set('concrete_worn'), await set('soil_red'), await set('wood_planks'), await set('thatch')]; const at = (n: string) => layers.of(`town_${n}`, pic.get(`town_${n}`)); const pair = (n: string) => { const l = at(n); at(`${n}_e`); return l; };
  return { plain: 0, plaster, brick, stone, tile, tin, concrete, soil, wood, thatch, facA: pair('fac_a'), facB: pair('fac_b'), open: pair('open'), ads: at('ads'), cut: layers.of('town_cut', pic.get('town_cut'), pic.get('town_cut_m')) };
}
