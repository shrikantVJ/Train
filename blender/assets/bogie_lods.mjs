// Packs blender/out/<id>_l{1,2}.glb as public/assets/<id>.lod{1,2}.glb and updates <id>.json. Usage (from the repo root): node blender/assets/bogie_lods.mjs <id> [lod1 texture px]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const [id, px = 1024] = process.argv.slice(2); await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const meta = JSON.parse(fs.readFileSync(`public/assets/${id}.json`));
for (const i of [1, 2]) {
  const d = await io.read(`blender/out/${id}_l${i}.glb`), size = i === 1 ? +px : +px / 4; let n = 0; await d.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld());
  for (const node of d.getRoot().listNodes()) for (const p of node.getMesh()?.listPrimitives() ?? []) { n += p.getIndices().getCount() / 3; if (!p.getAttribute('COLOR_0')) throw new Error('no baked light'); }
  await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: i === 1 ? 78 : 72 }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); meta.lods[i] = { file: `assets/${f}`, tris: Math.round(n), bytes: fs.statSync(`public/assets/${f}`).size };
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(meta)); console.log(id, meta.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | '));
