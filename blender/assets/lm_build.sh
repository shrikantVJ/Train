#!/usr/bin/env bash
# Builds lm_bridges and lm_tunnels with hand-made LODs (the generic simplifier can not reduce riveted steel or cut stone).
# Usage: tools/slot.sh bash blender/assets/lm_build.sh [lm_bridges] [lm_tunnels]
cd /home/user/work/khidki || exit 1
[ $# -eq 0 ] && set -- lm_bridges lm_tunnels
for id in "$@"; do
  for L in 0 1 2; do LM_LOD=$L python3 blender/assets/$id.py | grep -E "irr|baked|EXPORT" || exit 1; done
  node tools/asset.mjs $id 1 1 --tex 512 | tail -1; node tools/asset.mjs ${id}_l1 1 1 --tex 256 | tail -1; node tools/asset.mjs ${id}_l2 1 1 --tex 128 | tail -1
  node -e "const fs=require('fs'),p='public/assets/',id='$id',m=JSON.parse(fs.readFileSync(p+id+'.json'));for(const l of [1,2]){const n=JSON.parse(fs.readFileSync(p+id+'_l'+l+'.json'));fs.renameSync(p+id+'_l'+l+'.lod0.glb',p+id+'.lod'+l+'.glb');m.lods[l]={...n.lods[0],file:'assets/'+id+'.lod'+l+'.glb'};for(const f of [id+'_l'+l+'.lod1.glb',id+'_l'+l+'.lod2.glb',id+'_l'+l+'.json'])fs.unlinkSync(p+f);}fs.writeFileSync(p+id+'.json',JSON.stringify(m));console.log(id,m.lods.map(l=>l.tris+' tris '+(l.bytes/1024|0)+' KB').join(' | '))"
done
