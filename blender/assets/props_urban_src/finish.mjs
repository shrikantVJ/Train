// Assembles props_urban LODs: hand-authored meshes (blender/out/props_urban.lodN.glb) + the shared atlases. Run from the repo root: node blender/assets/props_urban_src/finish.mjs
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, KHRMaterialsEmissiveStrength } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, meshopt } from '@gltf-transform/functions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]); const D = 'blender/assets/props_urban_src', id = 'props_urban', tint = JSON.parse(fs.readFileSync(`${D}/atlas/tints.json`));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder }), out = { id, lods: [] };
for (const i of [0, 1, 2]) {
  const d = await io.read(`blender/out/${id}.lod${i}.glb`), cache = {};
  const tex = async (n, scale, q) => (cache[n] ??= await (async () => { const im = sharp(`${D}/atlas/${n}.png`), m = await im.metadata(); return d.createTexture(n).setImage(await im.resize(Math.round(m.width * scale), Math.round(m.height * scale)).webp({ quality: q, alphaQuality: 95 }).toBuffer()).setMimeType('image/webp'); })());
  d.createExtension(ALL_EXTENSIONS.find((e) => e.EXTENSION_NAME === 'EXT_texture_webp')).setRequired(true); const es = d.createExtension(KHRMaterialsEmissiveStrength), k = [1, 0.5, 0.25][i];
  for (const m of d.getRoot().listMaterials()) {
    const n = m.getName(); m.setDoubleSided(false).setMetallicFactor(0).setEmissiveFactor([0, 0, 0]).setExtension('KHR_materials_emissive_strength', null);
    const T = { galv: [1, 1, 1], rust: [1, 0.72, 0.52], blue: [0.42, 0.68, 0.95] }[n.split('__urb')[1]]; if (n.startsWith('T_')) m.setBaseColorFactor([...(T ?? (n.includes('tile') ? [1, 0.86, 0.78] : [0.8, 0.8, 0.8])), 1]); // shared tiling sets carry the colour
    if (n === 'URB_wallx') m.setBaseColorTexture(await tex('wallx_a', i === 1 ? 1 : 0.5, 80)).setBaseColorFactor([1, 1, 1, 1]).setRoughnessFactor(0.88);
    else if (n.startsWith('URB_W_')) m.setBaseColorTexture(await tex('wall_a', 1, 80)).setNormalTexture(await tex('wall_n', 1, 82)).setMetallicRoughnessTexture(await tex('wall_orm', 1, 80)).setMetallicFactor(1).setRoughnessFactor(1).setBaseColorFactor([...tint[n.slice(4)], 1]);
    else if (n === 'URB_X') m.setBaseColorTexture(await tex('misc_a', k, 84)).setRoughnessFactor(0.62).setBaseColorFactor([1, 1, 1, 1]);
    else if (n === 'URB_K') m.setBaseColorTexture(await tex('mask_a', i === 2 ? 0.5 : 1, 90)).setAlphaMode('MASK').setAlphaCutoff(0.4).setDoubleSided(true).setRoughnessFactor(0.7).setBaseColorFactor([1, 1, 1, 1]);
    else if (n === 'EMIT_window') m.setBaseColorTexture(await tex('win_a', k, 84)).setEmissiveTexture(await tex('win_e', k, 84)).setEmissiveFactor([1, 1, 1]).setExtension('KHR_materials_emissive_strength', es.createEmissiveStrength().setEmissiveStrength(1.1)).setRoughnessFactor(0.09).setBaseColorFactor([1, 1, 1, 1]);
    for (const t of [m.getBaseColorTextureInfo(), m.getNormalTextureInfo(), m.getEmissiveTextureInfo()]) t?.setWrapS(10497).setWrapT(10497);
  }
  // quantizing puts a decode offset on the mesh's node; a named empty parent keeps each part's ground origin intact for library.part()
  for (const n of d.getRoot().listNodes()) if (n.getMesh()) { const c = d.createNode(n.getName() + '_mesh').setMesh(n.getMesh()); n.setMesh(null).addChild(c); }
  await d.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld(), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 15, quantizeTexcoord: 16, quantizeNormal: 10, quantizeColor: 8 }));
  let tris = 0; const per = {}; for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (m) for (const p of m.listPrimitives()) { const t = p.getIndices().getCount() / 3; tris += t; const k = n.getName().replace(/_mesh$/, ''); per[k] = (per[k] ?? 0) + t; } }
  const f = `assets/${id}.lod${i}.glb`; fs.mkdirSync('public/assets', { recursive: true }); await io.write(`public/${f}`, d); out.lods.push({ file: f, tris: Math.round(tris), bytes: fs.statSync(`public/${f}`).size }); if (process.argv[2] === '-v') console.log(i, JSON.stringify(per));
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out)); console.log(id, out.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | '));
