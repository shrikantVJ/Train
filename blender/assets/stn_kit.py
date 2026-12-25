"""stn_kit: modular Indian Railways platform kit. Owner: stnkit. Parts live in stn_kit_src/.
  tools/slot.sh python3 blender/assets/stn_kit.py            full build with baked light
  ... stn_kit.py --only roof_peb_12,plat_edge_12 --samples 8 quick look at some parts (writes stn_kit_test.glb)
Every part is an EMPTY root with a mesh child; boards have quads named screen__<part> and screen_b__<part> (UV 0..1, v up; use texture.flipY=false)."""
import sys, os, argparse, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/stn_kit_src')
from mb import *; import mats, structures as st, furniture as fu
ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--samples', type=int, default=56); ap.add_argument('--id', default=''); A = ap.parse_args(); only = set(filter(None, A.only.split(','))); want = lambda *n: not only or bool(only & set(n)); T0 = time.time()
reset(5); G = []; POS = {}                                      # G = bake groups that share one spot; POS = final layout spot
gm = mat('ground', (.22, .2, .17), .95); gx = [0]
def ground(x, z, r=30): o = obj('g', [(x - r, -r, z), (x + r, -r, z), (x + r, r, z), (x - r, r, z)], [(0, 1, 2, 3)], gm); return o
SP = 70.; parts = {}
def place(m, x): root, kids = m.build(mats.get); root.location = (x, 0, 0); parts[root.name] = (root, kids); return root, kids
GR = {}; seen = set()                                          # bake groups by spot, so each bake only loads its own corner of the scene
def tag():
    for o in bpy.context.scene.objects:
        if o.name not in seen: seen.add(o.name); GR.setdefault(gx[0], []).append(o)
def spot(): tag(); gx[0] += 1; return gx[0] * SP
def tube_lamps(x, L, w=11., col=(.93, .97, 1.)):
    for i, (lx, ly, lz) in enumerate(L):
        k = 1. if len(L) < 30 else (.95 if round((lx + 4.5) / 3) % 2 == 0 else .4)            # every other fitting is tired, so the floor has pools
        lamp('AREA', (x + lx, ly, lz), w * k, col, 1.1, size_y=.07); lamp('AREA', (x + lx, ly, lz + .06), w * k * .1, col, 1.1, rot=(math.pi, 0, 0), size_y=.07)
def ghosts(kids, dxs):                                         # neighbours so that light and shade continue across the joints
    out = []
    for k in kids:
        for d in dxs: g = link(bpy.data.objects.new('ghost', k.data)); g.location = (k.parent.location.x + d, 0, 0); out.append(g)
    return out
if want('plat_edge_12', 'plat_mid_12', 'roof_peb_12'):
    x = spot(); ground(x, -.76); K = []
    for f in (lambda: st.platform('plat_edge_12'), st.roof_peb): K += place(f(), x)[1]
    ghosts(K, (-12, 12)); hz = lambda y: min(st.arcz(y) - .5, 4.75) - .06; tube_lamps(x, [(lx + d, ly, hz(ly)) for d in (-12, 0, 12) for lx, ly in st.LED_PEB], 62)
    if want('plat_mid_12'):
        x2 = spot(); ground(x2, -.76); r, k = place(st.platform('plat_mid_12', False), x2)
        for o in K[1:2]: g = link(bpy.data.objects.new('ghost', o.data)); g.location = (x2, 0, 0); ghosts_ = [link(bpy.data.objects.new('ghost', o.data)) for _ in (0, 1)]; ghosts_[0].location = (x2 - 12, 0, 0); ghosts_[1].location = (x2 + 12, 0, 0)
        tube_lamps(x2, [(lx + d, ly, hz(ly)) for d in (-12, 0, 12) for lx, ly in st.LED_PEB], 62)
def post_lamps(x, dxs=(0,), y=5.2):
    for d in dxs:
        for s in (-1, 1): lamp('SPOT', (x + d, y + s * 1.4, 6.05), 420, (1, .95, .86), .15, spot=2.6)
if want('plat_edge_12_open', 'plat_mid_12_open', 'plat_ramp'):
    for n, f in (('plat_edge_12_open', lambda: st.platform('plat_edge_12_open')), ('plat_mid_12_open', lambda: st.platform('plat_mid_12_open', False)), ('plat_ramp', lambda: st.platform('plat_ramp', ramp=True))):
        if want(n): x = spot(); ground(x, -.76 if n != 'plat_ramp' else -.77); r, k = place(f(), x); ghosts(k, (-12, 12) if n != 'plat_ramp' else ()); post_lamps(x, (-12, 0, 12) if n != 'plat_ramp' else (-12, 0))
if want('wall_12'): x = spot(); ground(x, 0); r, k = place(st.wall(), x); ghosts(k, (-12, 12)); tube_lamps(x, [(a, -1.0, 4.2) for a in np.arange(-16.5, 17, 3)], 62)
if want('roof_shelter_6'): x = spot(); ground(x, 0); r, k = place(st.roof_shelter(), x); ghosts(k, (-6, 6)); tube_lamps(x, [(a + d, b, 3.55 + abs(b - 5) * .2 - .24) for a, b in st.LED_SH for d in (-6, 0, 6)], 62)
if want('roof_heritage_12'):
    x = spot(); ground(x, 0); r, k = place(st.roof_heritage(), x); ghosts(k, (-12, 12))
    for a, b in st.LED_HER:
        for d in (-12, 0, 12): lamp('POINT', (x + a + d, b - .1, 3.29), 230, (1, .8, .52), .05)
if want('fob_span'): x = spot(); ground(x, -.76); r, k = place(st.fob_span(), x); ghosts(k, (-12, 12)); tube_lamps(x, [(a, 0, st.FZ + 2.98) for a in np.arange(-16, 17, 4.)], 80)
if want('fob_stairs'): x = spot(); ground(x, 0); mm = st.fob_stairs(); r, k = place(mm, x); [lamp('AREA', (x + a, 0, z + .15), 80, (.93, .97, 1), .07, size_y=1.1) for a, z in mm.lamps]; tube_lamps(x, [(4, 3.2, 4.5), (10, 3.2, 4.5), (4, -3.2, 4.5), (10, -3.2, 4.5)], 40)
if want('fob_tower'): x = spot(); ground(x, 0); r, k = place(st.fob_tower(), x); tube_lamps(x, [(0, -.9, st.FZ + 2.98), (0, .9, st.FZ + 2.98)], 60); tube_lamps(x, [(a, b, 4.6) for a in (-4, 4) for b in (-4, 4)], 60); lamp('POINT', (x + 3.55, 0, 6.2), 40, (.95, .98, 1), .2); lamp('POINT', (x + 3.55, 0, 2.6), 50, (.95, .98, 1), .2)
if want('column_clad'): x = spot(); ground(x, 0); place(st.column_clad(), x); tube_lamps(x, [(a, b, 4.5) for a in (-1.5, 1.5) for b in (-1.7, 1.7)], 90)
names = 'fire_buckets weighing_machine bench_steel bench_granite water_tap bin_pair lamp_post highmast fan_ceiling clock_digital cib_board train_board name_board name_board_f4 name_board_lit trolley luggage_pile parcel cctv speaker foot_over_sign exit_sign ad_panel'.split()
for n, f in zip(names, fu.FURN):
    if not want(n): continue
    x = spot(); hung = n in ('fan_ceiling', 'clock_digital', 'cib_board', 'train_board', 'name_board_lit', 'foot_over_sign', 'exit_sign', 'cctv', 'speaker'); ground(x, 0 if not hung else -3.9); place(f(), x)
    if n == 'lamp_post': post_lamps(x, y=0.)
    elif n == 'highmast': [lamp('SPOT', (x + 1.3 * math.cos(a), 1.3 * math.sin(a), 19.3), 900, (1, .96, .88), .3, spot=2.6) for a in np.arange(4) * math.pi / 2]
    else: tube_lamps(x, [(a, b, .5 if hung else 4.5) for a in (-1.5, 1.5) for b in (-1.6, 1.8)], 90 if not hung else 40)
    if n == 'name_board': [lamp('AREA', (x + a, -.45, 2.98), 5, (.93, .97, 1), .4, rot=(math.radians(38), 0, 0), size_y=.05) for a in (-.75, .75)]
    if n == 'water_tap': lamp('AREA', (x, -.2, 2.45), 20, (.93, .97, 1), 1.2, size_y=.05)
objs = [k for r, ks in parts.values() for k in ks]; print('BUILT', len(objs), 'objects', tris(objs), 'tris', f'{time.time() - T0:.0f}s'); [print(f'  {n}: {tris(ks)}') for n, (r, ks) in parts.items()]
tag(); bpy.context.view_layer.update(); root = bpy.context.scene.collection; COL = {}
for g, os_ in GR.items():
    c = bpy.data.collections.new(f'g{g}'); root.children.link(c); COL[g] = c
    for o in os_: c.objects.link(o); root.objects.unlink(o)
lay = bpy.context.view_layer.layer_collection.children
for g in GR:
    for h in GR: lay[f'g{h}'].exclude = h != g
    mine = [o for o in GR[g] if o in objs]
    if mine: bake_light(mine, A.samples, smooth_iters=2); print('  baked', [o.name for o in mine][:2], f'{time.time() - T0:.0f}s', flush=True)
for h in GR: lay[f'g{h}'].exclude = False
bpy.context.view_layer.update(); print('BAKED', f'{time.time() - T0:.0f}s')
AUTO = dict(plat_edge_12_open=1.3, plat_mid_12_open=1.3, plat_ramp=1.3)
def post(o):
    """Share light between touching vertices of separate tiles, then dirty the corners and the foot of things."""
    me = o.data; n = len(me.vertices); c = np.empty(n * 4, np.float32); at = me.color_attributes[BAKE_ATTR]; at.data.foreach_get('color', c); c = c.reshape(-1, 4); p = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    up = nr[:, 2] > .9; name = o.name
    if name.startswith('plat_') or name.startswith('fob'):
        f = up & (np.abs(p[:, 2]) < .02) if name.startswith('plat_') and 'ramp' not in name else up; idx = np.where(f)[0]
        if len(idx):
            key = np.round(p[idx] / .03).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); k = inv.max() + 1; cnt = np.bincount(inv, minlength=k); av = np.stack([np.bincount(inv, c[idx, j], k) / cnt for j in range(4)], 1)
            c[idx] = av[inv]
    if name.startswith('plat_'):
        g = .5 + .5 * np.sin(p[:, 0] * 2.1 + 3 * np.sin(p[:, 1] * 1.3)) * np.sin(p[:, 1] * 2.7 + 2 * np.sin(p[:, 0] * .9)); e = np.minimum(1, np.minimum(np.abs(p[:, 0]), 6 - np.abs(p[:, 0])) * 0 + 1); g = 1 - .16 * g * e * up; edge = np.exp(-np.maximum(0, 9.7 - p[:, 1]) / .25) * up * .25; c *= (g * (1 - edge))[:, None]
    if name[:-2] in AUTO and up.any():                     # single-part groups: set the lamp level from the light that lands on top faces
        l = (c[:, :3] ** 2 * 4).mean(1)[up]; q = np.percentile(l, 88); c[:, :3] = np.minimum(1, c[:, :3] * math.sqrt(AUTO[name[:-2]] / max(q, .01)))
    at.data.foreach_set('color', c.ravel()); lum = (c[:, :3] ** 2 * 4).mean(1); return lum[up].mean() if up.any() else 0, lum[up].max() if up.any() else 0, c[up, 3].mean() if up.any() else 0
for o in objs: print('  light %-22s mean %.2f max %.2f sky %.2f' % (o.name, *post(o)))
mats.finish()
# layout for the whole-file view: big modules in one row, furniture in another. part() ignores these offsets.
bx = 0.; fx = 0.
for n, (r, ks) in parts.items():
    if n in names or n == 'column_clad': r.location = (fx, -14, 4.2 if any(n == h for h in ('fan_ceiling', 'clock_digital', 'cib_board', 'train_board', 'name_board_lit', 'foot_over_sign', 'exit_sign', 'cctv', 'speaker')) else 0); fx += 4
    elif n == 'roof_peb_12' and 'plat_edge_12' in parts: r.location = parts['plat_edge_12'][0].location
    else: r.location = (bx, 0, 0); bx += 18
def tree(o): return [o] + [y for c in o.children for y in tree(c)]
export(A.id or ('stn_kit_test' if only else 'stn_kit'), [q for r, ks in parts.values() for q in tree(r)]); print('DONE', f'{time.time() - T0:.0f}s')
