// Turns blender/out/<id>.glb into streamed LODs: public/assets/<id>.lod{0,1,2}.glb plus <id>.json. Usage: node tools/asset.mjs <id> [ratio1] [ratio2] [--tex 1024] [--err 0.004]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { cloneDocument, dedup, prune, weld, simplify, reorder, quantize, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf(k); return i < 0 ? d : Number(a.splice(i, 2)[1]); };
const tex = opt('--tex', 1024), err = opt('--err', 0.004), [id, r1 = 0.35, r2 = 0.08] = a;
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const src = await io.read(`blender/out/${id}.glb`), out = { id, lods: [] }; await src.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld());
const count = (d) => { let n = 0; for (const node of d.getRoot().listNodes()) { const m = node.getMesh(); if (m) for (const p of m.listPrimitives()) n += (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3; } return Math.round(n); };
fs.mkdirSync('public/assets', { recursive: true });
for (const [i, r] of [1, +r1, +r2].entries()) {
  const d = cloneDocument(src), size = Math.max(128, tex >> i);
  if (r < 1) await d.transform(simplify({ simplifier: MeshoptSimplifier, ratio: r, error: err * (i === 2 ? 6 : 1), lockBorder: false }));
  await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: i ? 72 : 82 }), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); out.lods.push({ file: `assets/${f}`, tris: count(d), bytes: fs.statSync(`public/assets/${f}`).size });
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out)); console.log(id, out.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | '));
