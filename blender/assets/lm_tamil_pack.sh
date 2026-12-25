#!/usr/bin/env bash
# Packs whatever levels exist in blender/out into public/assets/lm_tamil.lod{0,1,2}.glb. Run through tools/slot.sh.
# Uses the authored LODs (lm_tamil_l1, lm_tamil_l2) when present, otherwise simplified copies of level 0.
set -e; cd /home/user/work/khidki; A=public/assets; O=blender/out
T=blender/assets/lm_tamil_tone.py; python3 $T $O/lm_tamil.glb $O/lm_tamil_a.glb; node tools/asset.mjs lm_tamil_a 0.5 0.05 --tex 4096 --err 0.001; F0=lm_tamil_a.lod1; F1=; F2=
if [ -f $O/lm_tamil_l1.glb ]; then python3 $T $O/lm_tamil_l1.glb $O/lm_tamil_b.glb; node tools/asset.mjs lm_tamil_b 0.4 0.02 --tex 2048 --err 0.003; F1=lm_tamil_b.lod1; fi
if [ -f $O/lm_tamil_l2.glb ]; then python3 $T $O/lm_tamil_l2.glb $O/lm_tamil_c.glb; node tools/asset.mjs lm_tamil_c 0.5 0.02 --tex 2048 --err 0.006; F2=lm_tamil_c.lod1; fi
if [ -z "$F1" ] || [ -z "$F2" ]; then cp $O/lm_tamil_a.glb $O/lm_tamil_f.glb; node tools/asset.mjs lm_tamil_f 0.22 0.05 --tex 2048 --err 0.004; F1=${F1:-lm_tamil_f.lod1}; F2=${F2:-lm_tamil_f.lod2}; fi
node -e 'const fs=require("fs"),A="public/assets/",L=process.argv.slice(1).map((f,i)=>{const [id,l]=f.split(".lod");const tris=JSON.parse(fs.readFileSync(A+id+".json")).lods[+l].tris,o=`lm_tamil.lod${i}.glb`;fs.copyFileSync(A+f+".glb",A+o);return{file:"assets/"+o,tris,bytes:fs.statSync(A+o).size}});fs.writeFileSync(A+"lm_tamil.json",JSON.stringify({id:"lm_tamil",lods:L}));console.log(JSON.stringify(L))' $F0 $F1 $F2
for x in a b c f; do rm -f $A/lm_tamil_$x.* $O/lm_tamil_$x.glb; done
