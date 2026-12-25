"""Build everything, pack, and render looks in one slot. argv: names lod [close]  (names = close-ups to render)"""
import sys, traceback, subprocess, time
from veg_palms import *
CL=sys.argv[1].split(','); t0=time.time()
def row(lod,O):
    if CL==['-']: return
    try:
        g=box('gr',(400,400,.02),(0,0,-.01),mat('gr','#8d8068',.95)); print('built',lod,time.time()-t0,flush=True)
        preview(f'vp_row_{lod}',(2,-46,3),(0,0,7.5),lens=30,res=(1100,560),samples=12,sun=(48,0,40))
        if lod==0:
            for n in ([] if CL==['-'] else CL):
                p=POS[n]; H=max(v.co.z for v in O[n][1].data.vertices); ow=[o for m in O if m!=n for o in O[m]]
                for o in ow:o.hide_render=True
                tall=H>5; top=O[n][2].data; tz=max(v.co.z for v in top.vertices); tx=max(top.vertices,key=lambda v:v.co.z).co
                c=(p.x+tx.x,p.y+tx.y,tz+.3) if tall else (p.x,p.y,1.9); preview(f'vp_{n}_0c',(c[0]+5.5,c[1]-5.5,c[2]-1.6 if tall else 1.8),c,lens=30,res=(800,620),samples=14,sun=(48,0,60))
                for o in ow:o.hide_render=False
        bpy.data.objects.remove(g)
    except Exception: traceback.print_exc()
try: run(NAMES,row)
except Exception: traceback.print_exc()
print('time',time.time()-t0,flush=True)
subprocess.run(['node','blender/assets/veg_palms_pack.mjs','-v'],cwd=ROOT,stderr=subprocess.STDOUT)
