"""props_rural: village houses and countryside props for Khidki. Everything is scripted here (geometry in props_rural_*.py, painted atlas in props_rural_atlas.py).
Run: tools/slot.sh python3 blender/assets/props_rural.py [part ...] [--id props_rural_wip] [--samples 32]
Each part is an empty named after the part with one mesh child; front +X, origin on ground."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_rural_parts import *
from props_rural_houses import HOUSES
try: from props_rural_props import PROPS
except ImportError as e: PROPS = {}; print('no props', e)
a = sys.argv[1:]; opt = lambda k, d: (lambda i: (a.pop(i), a.pop(i))[1])(a.index(k)) if k in a else d
ID = opt('--id', 'props_rural'); SMP = int(opt('--samples', '32')); PARTS = {**HOUSES, **PROPS}; names = a or list(PARTS)
AT.build(); reset(3); g = box('GROUND_BAKE', (400, 400, .02), (0, 0, -.012), mat('gbake', (.23, .17, .11), .95)); done = []; x = y = 0; rowh = 0
for n in names:
    t0 = time.time(); np.random.seed(abs(hash_ := sum(ord(c) * (i + 7) for i, c in enumerate(n))) % 99991); b = B(); b.rnd = random.Random(hash_); PARTS[n](b); o = b.mesh(n + '_mesh'); L = [lamp('POINT', p, W, c, r) for p, W, c, r in b.lamps]; T = tris([o]); bake_light([o], SMP, bool(L) or n in ('cell_tower', 'brick_kiln', 'shrine_small'), True, smooth_iters=0); heal(o, not n.startswith(('rock', 'boulder', 'bund', 'road')))
    for l in L: bpy.data.objects.remove(l)
    o.hide_render = True; bb = np.array([v[:] for v in o.bound_box]); done.append((n, o, bb)); print(f'PART {n}: {T} tris, {len(o.data.materials)} mats, bbox {bb.min(0).round(1)} {bb.max(0).round(1)}, {time.time() - t0:.1f}s', flush=True)
objs = []
for n, o, bb in done:   # spread the parts on a sheet so the whole file can be viewed; part() ignores this offset
    e = link(bpy.data.objects.new(n, None)); s = bb.max(0) - bb.min(0)
    if x + s[0] > 90: x = 0; y -= rowh + 4; rowh = 0
    e.location = (x - bb.min(0)[0], y - bb.max(0)[1], 0); x += s[0] + 4; rowh = max(rowh, s[1]); o.parent = e; o.hide_render = False; objs += [e, o]
export(ID, objs)
