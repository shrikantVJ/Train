// LOD builder for the coaches: same output as tools/asset.mjs, plus removal of tiny loose parts (bolts, bars, rungs) at distance.
// Usage: tools/slot.sh node blender/assets/lhb_lod.mjs <id>
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { cloneDocument, dedup, prune, weld, simplifyPrimitive, reorder, quantize, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const id = process.argv[2]; await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const simp = { ...MeshoptSimplifier, ready: MeshoptSimplifier.ready, simplify: (i, p, s, t, e, f) => MeshoptSimplifier.simplify(i, p, s, t, e, [...(f ?? []), 'Prune']) };
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const src = await io.read(`blender/out/${id}.glb`), out = { id, lods: [] }; await src.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld());
const count = (d) => { let n = 0; for (const node of d.getRoot().listNodes()) for (const p of node.getMesh()?.listPrimitives() ?? []) n += (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3; return Math.round(n); };
const L = [{ r: 1, tex: 2048, q: 84 }, { r: .36, err: .0011, tex: 1024, q: 74 }, { r: .09, err: .0045, tex: 512, q: 70 }]; fs.mkdirSync('public/assets', { recursive: true });
for (const [i, l] of L.entries()) {
  const d = cloneDocument(src); if (l.r < 1) for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
    // walls and roof keep their shape; fittings may lose much more
    const n = p.getMaterial()?.getName() ?? '', skin = /livery|roof|DECAL|BOARD|GLASS|TINT|FROST/.test(n); simplifyPrimitive(p, { simplifier: simp, ratio: skin ? Math.min(1, l.r * 1.6) : l.r * .7, error: skin ? l.err : l.err * 2.6, lockBorder: skin });
    if (!(p.getIndices()?.getCount() > 0)) p.dispose();
  }
  for (const m of d.getRoot().listMeshes()) if (!m.listPrimitives().length) m.dispose();
  await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [l.tex, l.tex], quality: l.q }), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); out.lods.push({ file: `assets/${f}`, tris: count(d), bytes: fs.statSync(`public/assets/${f}`).size });
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out)); console.log(id, out.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | '));
