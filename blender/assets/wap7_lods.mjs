// Far LODs for wap7. Same method as lm_deccan_lods.mjs (team tool): lamps, lettering and body paint are always kept.
// Run after tools/asset.mjs:  tools/slot.sh node blender/assets/wap7_lods.mjs <id> [thin1 small1 thin2 small2]   (metres)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, simplify, reorder, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
const [id = 'wap7', t1 = .03, s1 = .09, t2 = .075, s2 = .42] = process.argv.slice(2).map((v, i) => (i ? +v : v)); await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder }); const meta = JSON.parse(fs.readFileSync(`public/assets/${id}.json`));
for (const [lod, thin, small, ratio, err] of [[1, t1, s1, .55, .0008], [2, t2, s2, .28, .004]]) {
  const d = await io.read(`blender/out/${id}.glb`); await d.transform(dedup(), weld());
  for (const mesh of d.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    if (/^(EMIT|DECAL|CARBON|WAP_)/.test(p.getMaterial()?.getName() ?? '')) continue;
    const ix = p.getIndices().getArray(), P = p.getAttribute('POSITION'), n = P.getCount(), par = new Int32Array(n), key = new Map(), v = [0, 0, 0]; const find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
    for (let i = 0; i < n; i++) { par[i] = i; P.getElement(i, v); const k = `${Math.round(v[0] * 500)},${Math.round(v[1] * 500)},${Math.round(v[2] * 500)}`; if (key.has(k)) par[i] = find(key.get(k)); else key.set(k, i); }
    for (let i = 0; i < ix.length; i += 3) { const a = find(ix[i]); par[find(ix[i + 1])] = a; par[find(ix[i + 2])] = find(a); }
    const box = new Map(); for (let i = 0; i < n; i++) { const r = find(i); P.getElement(i, v); let b = box.get(r); if (!b) box.set(r, (b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9])); for (let k = 0; k < 3; k++) { if (v[k] < b[k]) b[k] = v[k]; if (v[k] > b[k + 3]) b[k + 3] = v[k]; } }
    const keep = new Map(); for (const [r, b] of box) { const e = [b[3] - b[0], b[4] - b[1], b[5] - b[2]].sort((x, y) => y - x); keep.set(r, e[1] >= thin && e[0] >= small); }
    const out = []; for (let i = 0; i < ix.length; i += 3) if (keep.get(find(ix[i]))) out.push(ix[i], ix[i + 1], ix[i + 2]);
    if (!out.length) { p.dispose(); continue; } p.setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(out)).setBuffer(d.getRoot().listBuffers()[0]));
  }
  const size = 2048 >> lod; await d.transform(prune({ keepAttributes: true, keepLeaves: true }), weld(), simplify({ simplifier: MeshoptSimplifier, ratio, error: err }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: 74 }), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `public/assets/${id}.lod${lod}.glb`; await io.write(f, d); let tr = 0; const per = {}; for (const nd of d.getRoot().listNodes()) { const m = nd.getMesh(); if (!m) continue; let t = 0; for (const p of m.listPrimitives()) t += p.getIndices().getCount() / 3; tr += t; let q = nd; while (q.getParentNode?.()) q = q.getParentNode(); per[q.getName()] = (per[q.getName()] ?? 0) + Math.round(t); }
  meta.lods[lod] = { file: `assets/${id}.lod${lod}.glb`, tris: Math.round(tr), bytes: fs.statSync(f).size }; console.log(`LOD${lod}`, id, Math.round(tr), (fs.statSync(f).size / 1024) | 0, 'KB', JSON.stringify(per));
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(meta));
