// Packs veg_ground hand-made LODs into public/assets in the same format as tools/asset.mjs. Usage: node blender/assets/veg_ground_pack.mjs
import { Document, NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, textureCompress, meshopt } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'node:fs';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]); const id = 'veg_ground', out = { id, lods: [], parts: {} };
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const RAW = process.argv.includes('--raw') ? 'blender/assets/veg_ground_src/raw' : null;
/** Geometry straight from the script's arrays (used for quick looks before the Blender bake). */
function raw(i) {
  const d = new Document(), b = d.createBuffer(), s = d.createScene(), bin = fs.readFileSync(`${RAW}/lod${i}.bin`), ab = bin.buffer.slice(bin.byteOffset, bin.byteOffset + bin.length); const m = d.createMaterial(`LEAF_ground${i || ''}`).setBaseColorTexture(d.createTexture('c').setImage(fs.readFileSync(`${RAW}/tex${i}.png`)).setMimeType('image/png'));
  if (!i) m.setNormalTexture(d.createTexture('n').setImage(fs.readFileSync(`${RAW}/nrm0.png`)).setMimeType('image/png')).setNormalScale(0.8);
  for (const e of JSON.parse(fs.readFileSync(`${RAW}/lod${i}.json`))) { let o = e.at; const p = d.createPrimitive().setMaterial(m), a = (n, t, k) => { p.setAttribute(n, d.createAccessor().setType(t).setArray(new Float32Array(ab, o, e.nv * k)).setBuffer(b)); o += e.nv * k * 4; }; a('POSITION', 'VEC3', 3); a('NORMAL', 'VEC3', 3); a('TEXCOORD_0', 'VEC2', 2); a('TEXCOORD_1', 'VEC2', 2); a('COLOR_0', 'VEC4', 4); p.setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(ab, o, e.ni)).setBuffer(b)); s.addChild(d.createNode(e.name).setMesh(d.createMesh(e.name).addPrimitive(p))); }
  return d;
}
/** Colour gains judged in the real app: these leaves read too pale beside the ground. Only atlas texels that no other plant uses are changed. */
const GAIN = { scrub_b: [0.78, 0.76, 0.65], agave: [0.86, 0.87, 0.78] };
async function tone(d) {
  const t = d.getRoot().listMaterials()[0].getBaseColorTexture(), { data, info } = await sharp(t.getImage()).ensureAlpha().raw().toBuffer({ resolveWithObject: true }), W = info.width, H = info.height, own = new Uint8Array(W * H), names = Object.keys(GAIN), u = [0, 0];
  const mark = (n, v) => { const p = n.getMesh().listPrimitives()[0], ix = p.getIndices().getArray(), U = p.getAttribute('TEXCOORD_0'); for (let k = 0; k < ix.length; k += 3) { let a = 9, b = 9, c = -9, e = -9; for (let j = 0; j < 3; j++) { U.getElement(ix[k + j], u); a = Math.min(a, u[0]); b = Math.min(b, u[1]); c = Math.max(c, u[0]); e = Math.max(e, u[1]); } for (let y = Math.max(0, Math.floor(b * H) - 3); y < Math.min(H, e * H + 3); y++) own.fill(v, y * W + Math.max(0, Math.floor(a * W) - 3), y * W + Math.min(W, Math.ceil(c * W) + 3)); } };
  const nodes = d.getRoot().listNodes().filter((n) => n.getMesh()); for (const n of nodes) if (GAIN[n.getName()]) mark(n, names.indexOf(n.getName()) + 1); for (const n of nodes) if (!GAIN[n.getName()]) mark(n, 0);
  for (let i = 0; i < own.length; i++) if (own[i]) { const g = GAIN[names[own[i] - 1]]; for (let c = 0; c < 3; c++) data[i * 4 + c] *= g[c]; } t.setImage(await sharp(data, { raw: { width: W, height: H, channels: 4 } }).png().toBuffer()).setMimeType('image/png');
}
for (const [i, size] of [2048, 2048, 1024].entries()) {
  const d = RAW ? raw(i) : await io.read(`blender/out/${id}_lod${i}.glb`);
  for (const m of d.getRoot().listMaterials()) { m.setAlphaMode('MASK').setAlphaCutoff([0.42, 0.38, 0.34][i]).setDoubleSided(true).setMetallicFactor(0).setRoughnessFactor(i ? 0.8 : 0.62); }
  await tone(d); let tris = 0; for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; let t = 0; for (const p of m.listPrimitives()) t += (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3; tris += t; (out.parts[n.getName()] ??= []).push(t); }
  await d.transform(dedup(), weld(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: 84, slots: /baseColor/ }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 80, slots: /normal/ }), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeTexcoord: 14, quantizeNormal: 10, quantizeColor: 8 }));
  const f = `${id}.lod${i}.glb`; await io.write(`public/assets/${f}`, d); out.lods.push({ file: `assets/${f}`, tris, bytes: fs.statSync(`public/assets/${f}`).size });
}
fs.writeFileSync(`public/assets/${id}.json`, JSON.stringify(out)); console.log(id, out.lods.map((l) => `${l.tris} tris ${(l.bytes / 1024) | 0} KB`).join(' | ')); console.table(out.parts);
