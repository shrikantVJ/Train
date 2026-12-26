// Packs blender/out/veg_palms_lod{0,1,2}.glb (hand-built LODs) into public/assets/veg_palms.lod{0,1,2}.glb + veg_palms.json, same format as tools/asset.mjs. Usage: tools/slot.sh node blender/assets/veg_palms_pack.mjs
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const id = 'veg_palms', texDir = `blender/out/${id}_tex`; await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const count = (d) => { let n = 0; for (const node of d.getRoot().listNodes()) { const m = node.getMesh(); if (m) for (const p of m.listPrimitives()) n += p.getIndices().getCount() / 3; } return Math.round(n); };
const SIZE = { leaf_a: [1024, 512], leaf_n: [512, 256], bark_a: [1024, 512], bark_n: [1024, 256], card_a: [0, 0], card_n: [0, 0] };
const out = { id, lods: [] }; fs.mkdirSync('public/assets', { recursive: true });
for (const i of [0, 1, 2]) { // level 2 comes from veg_palms_low.py and reads the pictures of level 1; far palms come from the atlas in veg_trees level 2
  const d = await io.read(`blender/out/${id}_lod${i}.glb`); await d.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld());
  for (const m of d.getRoot().listMaterials()) { m.setMetallicFactor(0); if (m.getName() === 'LEAF_palmcard') m.setAlphaMode('MASK').setAlphaCutoff(0.32).setDoubleSided(false); else m.setAlphaMode('OPAQUE').setDoubleSided(m.getName().startsWith('LEAF')); }
  if (i === 2) for (const m of d.getRoot().listMaterials()) m.setBaseColorTexture(null).setNormalTexture(null).setMetallicRoughnessTexture(null); if (i === 2) await d.transform(prune({ keepAttributes: true, keepLeaves: true }));
  for (const t of d.getRoot().listTextures()) { const k = Object.keys(SIZE).find((x) => (t.getName() + t.getURI()).includes(x)); if (!k) { console.warn('unknown texture', t.getName(), t.getURI()); continue; } let s = sharp(`${texDir}/${k}.png`); const w = SIZE[k][i ? 1 : 0]; if (w) s = s.resize(w, w); const nrm = k.endsWith('_n'); t.setName(k).setMimeType('image/webp').setImage(new Uint8Array(await s.webp({ quality: nrm ? 80 : 84, alphaQuality: 90, exact: true, smartSubsample: true }).toBuffer())); }
  const { EXTTextureWebP } = await import('@gltf-transform/extensions'); d.createExtension(EXTTextureWebP).setRequired(true);
  await d.transform(reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); out.lods.push({ file: `assets/${f}`, tris: count(d), bytes: fs.statSync(`public/assets/${f}`).size });
  if (process.argv.includes('-v')) for (const n of d.getRoot().listNodes()) console.log(i, n.getName(), n.getMesh() ? n.getMesh().listPrimitives().map((p) => `${p.listSemantics()} ${p.getMaterial().getName()} ${p.getIndices().getCount() / 3}`).join(';') : '');
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out)); console.log(id, out.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | '));
