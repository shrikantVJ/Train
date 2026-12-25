#!/usr/bin/env bash
# Contact sheet: tools/sheet.sh out.jpg a.png b.png ... (4 across)
o=$1; shift; node -e '
const s=require("sharp"),[o,...f]=process.argv.slice(1),W=412,n=Math.min(4,f.length);(async()=>{const im=await Promise.all(f.map(x=>s(x).resize({width:W}).toBuffer({resolveWithObject:true})));const H=Math.max(...im.map(i=>i.info.height)),r=Math.ceil(f.length/n);await s({create:{width:W*n,height:H*r,channels:3,background:"#000"}}).composite(im.map((i,k)=>({input:i.data,left:(k%n)*W,top:Math.floor(k/n)*H}))).jpeg({quality:88}).toFile(o)})()' "$o" "$@"
