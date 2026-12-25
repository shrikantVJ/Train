// Packs blender/out/veg_trees.lod{0,1,2}.glb into public/assets. Level 1 (phones, near) carries the spray atlas; level 2 has no leaf picture of its own and reads level 1's; it carries the far-tree atlas. Usage: tools/slot.sh node blender/assets/veg_trees_pack.mjs
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune, weld, dedup, reorder, meshopt } from '@gltf-transform/functions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs'; import { addFar } from './veg_far_atlas.mjs';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const T = 'blender/out/veg_trees_tex/', tint = JSON.parse(fs.readFileSync(T + 'mats.json')), id = 'veg_trees', out = { id, lods: [] };
const SIZE = [{ leaf: 1536, leafN: 768, spray: 2048, sprayN: 1024, bark: 512, barkN: 512 }, { spray: 1280, sprayN: 640, bark: 256, barkN: 0 }, {}];
for (const i of [0, 1, 2]) {
  const d = await io.read(`blender/out/${id}.lod${i}.glb`), root = d.getRoot(), buf = {}, s = SIZE[i];
  const tex = async (f, size, q, alpha) => buf[f] ??= d.createTexture(f).setMimeType('image/webp').setImage(new Uint8Array(await sharp(T + f + '.png').resize(size, size, { kernel: 'lanczos3', premultiplied: false }).webp({ quality: q, alphaQuality: 90, exact: true, effort: 5, smartSubsample: alpha }).toBuffer()));
  for (const m of root.listMaterials()) {
    const n = m.getName(); m.setMetallicFactor(0).setBaseColorFactor([...(tint[n] ?? [1, 1, 1]), 1].map((x) => Math.min(x, 1)));
    if (n.startsWith('LEAF')) { const k = n === 'LEAF_spray' ? 'spray' : 'leaf'; m.setAlphaMode('MASK').setAlphaCutoff(k === 'spray' ? 0.5 : 0.36).setDoubleSided(true).setRoughnessFactor(k === 'spray' ? 0.72 : 0.68); if (s[k]) m.setBaseColorTexture(await tex(k + '_a', s[k], 82, true)); if (s[k + 'N']) m.setNormalTexture(await tex(k + '_n', s[k + 'N'], 78)).setNormalScale(k === 'spray' ? 1.2 : 0.7); }
    else { const b = 'bark_' + n.split('_')[1]; m.setBaseColorTexture(await tex(b + '_a', s.bark, 78)).setRoughnessFactor(0.92).setDoubleSided(false); if (s.barkN) m.setNormalTexture(await tex(b + '_n', s.barkN, 78)); }
  }
  for (const n of [...root.listNodes()]) { const m = n.getMesh(); if (m) { n.setMesh(null); n.addChild(d.createNode(n.getName() + '_mesh').setMesh(m)); } }   // keeps the named node free of the quantisation transform, so library.part() can zero its position
  await d.transform(dedup(), weld(), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  if (i === 2 && fs.existsSync('blender/out/veg_far_tiles/ids.json')) console.log(await addFar(d));
  let tris = 0; const per = {}; for (const n of root.listNodes()) { const m = n.getMesh(); if (m && !/^\d/.test(n.getName())) { const k = m.listPrimitives().reduce((a, p) => a + p.getIndices().getCount() / 3, 0); tris += k; per[n.getName().replace('_mesh', '')] = k; } }
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); out.lods.push({ file: `assets/${f}`, tris, bytes: fs.statSync(`public/assets/${f}`).size }); console.log(f, tris, (out.lods[i].bytes / 1024) | 0, 'KB', JSON.stringify(per));
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out));
