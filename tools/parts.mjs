import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.read(process.argv[2]);const walk=(n,o)=>{const m=n.getMesh();if(m)for(const p of m.listPrimitives()){o.t+=p.getIndices().getCount()/3;o.m.add(p.getMaterial()?.getName());}n.listChildren().forEach(c=>walk(c,o));return o};
for(const s of d.getRoot().listScenes())for(const n of s.listChildren()){const o=walk(n,{t:0,m:new Set()});console.log(n.getName(),o.t,[...o.m].join(','));}
