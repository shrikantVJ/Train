"""props_life: vehicles, animals and people for villages, roads and platforms.
Run: tools/slot.sh python3 blender/assets/props_life.py   then: tools/slot.sh node tools/asset.mjs props_life
Options: --only a,b   --noexport   --samples 24   --sheets "name|part,part|gap|rot|ex,ey,ez|tx,ty,tz|lens;..." (Cycles stills to blender/preview/props_life_<name>.png before the bake)
Every part is an empty (origin on the ground, facing +X) with one mesh child. Modules: _lib (SDF sculpting, palette, packing), _animals, _people, _vehicles."""
import sys, time, traceback; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from props_life_lib import *
import importlib
A = sys.argv; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
only = opt('--only'); only = only.split(',') if only else None; T = time.time(); LAMPS = {}; reset(7)
NAMES = dict(props_life_animals='cow cow_graze buffalo goat dog_sleeping egret_stand', props_life_people='person_stand_a person_stand_b person_stand_c person_stand_d person_walk_a person_walk_b person_sit_a person_sit_b person_vendor person_porter person_saree_a person_saree_b', props_life_vehicles='auto_rickshaw auto_rickshaw_mh bus_state truck_lorry motorbike scooter bicycle motorbike_rider bicycle_rider tractor_trolley bullock_cart car_hatch')
for m, names in NAMES.items():
    M = importlib.import_module(m); fn = getattr(M, 'build_' + m.rsplit('_', 1)[1])
    for n in names.split():
        if only and n not in only: continue
        t = time.time(); before = set(bpy.data.objects)
        try: r = fn(lambda x: x == n); LAMPS.update(r or {})
        except Exception:
            traceback.print_exc(); print('FAILED', n, flush=True)
            for o in [o for o in bpy.data.objects if o not in before]: bpy.data.objects.remove(o)
        print(f'  {n} {time.time() - t:.1f}s', flush=True)
print('built in', round(time.time() - T, 1), 's; total', tris([o for _, o in PARTS]), 'tris,', len(PARTS), 'parts', flush=True); R = finish_palette(); link_orm(R)
if opt('--sheets'):
    g = box('ground', (400, 400, .1), (0, 0, -.052), mat('gnd', (.32, .27, .2), .9))
    for sh in opt('--sheets').split(';'):
        nm, ps, gap, rot, e, t, lens = sh.split('|'); ps = ps.split(','); vis = [n for n in ps if n in dict(PARTS)]
        for n, o in PARTS:
            o.hide_render = n not in vis
            if n in vis: i = vis.index(n); o.parent.location = (0, (i - (len(vis) - 1) / 2) * float(gap), 0); o.parent.rotation_euler = (0, 0, math.radians(float(rot)))
        bpy.context.view_layer.update(); preview('props_life_' + nm, [float(v) for v in e.split(',')], [float(v) for v in t.split(',')], 'day', float(lens), (1200, 620), 16, (52, 0, 120))
    bpy.data.objects.remove(g)
if '--noexport' not in A: finish('props_life', R, int(opt('--samples', 20)), lamps=LAMPS)
print('total', round(time.time() - T, 1), 's')
