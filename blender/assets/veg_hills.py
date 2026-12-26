"""veg_hills: trees of the Himalaya, the Kashmir valley and the wet forests, two levels each (near and mid; far pictures are baked by veg_far_bake.mjs --hills).
Reuses the growth and mesh code of veg_trees.py with the atlas of veg_hills_spray.py. Usage: tools/slot.sh python3 blender/assets/veg_hills.py [names,comma] [--draft LEVEL]; then veg_hills_pack.mjs"""
import sys, json; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import veg_trees as T; from veg_trees import *
TEX = f'{OUT}/veg_hills_tex'; CELL.clear(); CELL.update(json.load(open(f'{TEX}/sprays.json')))
def sprays(t, names, a, b, droop, up, spread, low, back=.5, curl=.14, nmix=.86, rmax=.04):
    for l, (n, z), sg in ((1, a, 2), (2, b, 1)): t.spray(l, names, n, z, droop, up, spread, seg=sg, low=low, back=back, curl=curl if sg > 1 else 0, nmix=nmix, rmax=rmax)
def conifer(seed, H, z0, W, R0, names, a, b, tiers=(.75, 1.1), per=(4, 7), rise=(.1, .75), tip=.1, skip=.2, shape=.75, belly=4, lean=0., droop=0., up=1., bark='plate', open_top=0., gap=.0, nmix=.8):
    """Straight trunk with whorls. rise: slope of low and high limbs; tip: how the ends turn; shape: outline (1 cone, .5 dome)."""
    t = Tree(seed); R = t.R; w = R.normal(0, .012 * H, 6) * (1 + lean); t.curve([(0, 0, -.2), (w[0] * .4, w[1] * .4, H * .3), (w[2] * .7, w[3] * .7, H * .62), (w[4], w[5], H * .85), (w[4], w[5], H)], step=.42, jit=.012); T_ = np.array(t.P); z = z0; C = []
    while z < H * (1 - open_top) - .4:
        u = (z - z0) / (H - z0); n = R.integers(*per); a0 = R.uniform(0, 6.28); L0 = W * (1 - u) ** shape * (.6 + .4 * min(1, u * belly)) + .45; i0 = int(np.argmin(abs(T_[:, 2] - z)))
        for k in range(n):
            if R.random() < skip * (1 - .6 * u): continue
            q = a0 + k * 6.283 / n + R.normal(0, .25); L = L0 * R.uniform(.55, 1.15); r = rise[0] + (rise[1] - rise[0]) * u + R.normal(0, .06); c = np.array([math.cos(q), math.sin(q), 0]); s_ = np.array([-c[1], c[0], 0]); b0 = t.P[i0]; e = t.curve([b0, b0 + c * L * .33 + Z * L * r * .38, b0 + c * L * .7 + Z * L * r * .75 + s_ * R.normal(0, .06) * L, b0 + c * L + Z * L * (r * .85 + tip)], i0, step=.5, jit=.03)
            j = [x for x in range(e - max(2, int(L / .5)), e + 1) if x > 0]
            if L > 1.3:       # side limbs spread each branch into a flat fan
                for f_, sd in ((.35, 1), (.5, -1), (.65, 1), (.8, -1)): x = j[min(len(j) - 1, int(f_ * len(j)))]; l2 = L * (1.02 - f_) * R.uniform(.45, .8); t.curve([t.P[x], t.P[x] + (c * .75 + s_ * sd * .8) * l2 * .55 + Z * l2 * .05, t.P[x] + (c * .95 + s_ * sd * .85) * l2 + Z * l2 * tip], x, step=.55, jit=.02)
            C.append((*(b0 + c * L * .7 + Z * L * r * .7), max(.7, L * .4)))
        z += R.uniform(*tiers) * (1 + gap * R.random())
    t.clump = np.array(C); t.finish(R0, .010, smooth=1, collar=False); t.crown(); t.tile = (.8, 1.); wood(t, .014, .026, .06, (.35, .5, 5, .03, 0.)); sprays(t, names, a, b, droop, up, .22, z0 * .8, nmix=nmix); return t, bark
def column(seed, H, W, R0, z0, names, a, b, nc=26, bark='smooth', trop=.9):
    """Poplar: many steep twigs hugging the trunk."""
    t = Tree(seed); R = t.R; k = R.normal(0, .12, 6); t.curve([(0, 0, -.15), (k[0], k[1], H * .3), (k[2], k[3], H * .65), (k[4], k[5], H)], step=.4, jit=.02); P = np.array(t.P); T_ = P; C = []; z = z0
    while z < H - .8:
        u = (z - z0) / (H - z0)
        for _ in range(3): q = R.uniform(0, 6.28); L = min(H - z, (2.6 + 1.6 * math.sin(math.pi * min(1, u + .2))) * R.uniform(.6, 1.1)); c = np.array([math.cos(q), math.sin(q), 0]); o = W * R.uniform(.45, 1.) * math.sin(math.pi * min(.95, .22 + u * .8)) ** .7; i0 = int(np.argmin(abs(T_[:, 2] - z))); b0 = t.P[i0]; t.curve([b0, b0 + c * o * .6 + Z * L * .3, b0 + c * o + Z * L * .65, b0 + c * o * .9 + Z * L], i0, step=.45, jit=.03); C.append((*(b0 + c * o * .8 + Z * L * .6), .7))
        z += R.uniform(.45, .8)
    t.clump = np.array(C); t.finish(R0, .007, smooth=1, collar=False); t.crown(); t.tile = (.6, 1.); wood(t, .012, .02, .05, (.3, .4, 5, .03, 0.)); sprays(t, names, a, b, -.9, .1, .16, z0, back=.4, nmix=.6); return t, bark
def willow(seed, H=8.5):
    """Pollarded willow of the Jhelum banks: stout bole cut at head height, a brush of long yellow-brown shoots."""
    t = Tree(seed); R = t.R; t.curve([(0, 0, -.15), (.1, .05, 1.3), (.18, .1, 2.6)], step=.35, jit=.03); e = len(t.P) - 1; C = []
    for k in range(26): q = k * 2.4; o = R.uniform(.5, 3.); L = (H - 2.6) * R.uniform(.65, 1.); c = np.array([math.cos(q), math.sin(q), 0]); b0 = t.P[e]; t.curve([b0, b0 + c * o * .35 + Z * L * .4, b0 + c * o * .8 + Z * L * .8, b0 + c * o * 1.15 + Z * L], e, step=.45, jit=.04); C.append((*(b0 + c * o * .8 + Z * L * .7), .9))
    t.clump = np.array(C); t.finish(.34, .008, smooth=1, collar=False); t.crown(); wood(t, .012, .02, .04, (.4, .4, 5, .08, 0.)); sprays(t, ('barewillow',), (230, .85), (84, 1.25), -.35, .2, .3, 2.8, back=.35, nmix=.6); return t, 'fissure'
def leafy(seed, H, W, bole, R0, names, a, b, **k):
    t, bark = broad(seed, 'ever', H, W, bole, R0, **{**dict(names=names, n=(*a, *b), bark='fissure', gaps=2, gapw=.25, amp=.24, cs=.2, nc=56, sep=.84, zr=.5, zc=.5, zmin=-.6, droop=.22, up=.6, shell=(.7, 1.), inner=.05, step=.5, per=14, rtip=.011), **k}); return t, bark
D = ('deodar1', 'deodar2'); B = ('bluepine1', 'bluepine2'); E = ('ever1', 'ever2'); SA = ('sal1', 'sal2')
SPECIES = dict(
    deodar_a=lambda: conifer(3, 25., 2.6, 5.4, .42, D, (560, .92), (190, 1.55), rise=(-.05, .35), tip=-.10, droop=.12, up=1.3, skip=.16), deodar_b=lambda: conifer(14, 16., 1.4, 3.7, .26, D, (380, .8), (130, 1.35), rise=(.0, .5), tip=-.08, droop=.1, up=1.2, skip=.1, shape=.9),
    bluepine_a=lambda: conifer(8, 23., 4.5, 4.3, .34, B, (430, .8), (150, 1.35), rise=(.05, .8), tip=.14, droop=.25, up=.8, skip=.3, shape=.65, tiers=(.8, 1.3)), chir_a=lambda: conifer(21, 22., 8., 4.2, .33, ('chir1',), (330, .85), (120, 1.4), rise=(.2, 1.), tip=.2, droop=-.2, up=.7, skip=.35, shape=.5, tiers=(.9, 1.5), gap=.5, lean=1.), chir_b=lambda: conifer(33, 14., 3.6, 3.2, .22, ('chir1',), (250, .78), (90, 1.25), rise=(.2, .9), tip=.2, droop=-.2, up=.7, skip=.3, shape=.6, tiers=(.8, 1.2), gap=.4, lean=.8),
    chinar_a=lambda: leafy(5, 21., 8.6, 3.6, .8, ('barechinar',), (460, .85), (160, 1.45), limbs=5, nc=62, cs=.17, amp=.3, gaps=4, zc=.5, zr=.52, droop=.0, up=.2, bark='smooth', rtip=.012), poplar_a=lambda: column(6, 20., 1.35, .2, 1.8, ('barepoplar',), (250, .8), (90, 1.3)), willow_a=lambda: willow(9), apple_a=lambda: leafy(12, 4.2, 2.3, .8, .12, ('bareapple',), (120, .62), (46, 1.), limbs=4, nc=18, cs=.26, step=.3, per=26, droop=-.1, up=.3, rtip=.006),
    ever_a=lambda: leafy(7, 23., 6.6, 10., .5, E, (640, .92), (210, 1.65), limbs=5, zr=.52, zc=.56, amp=.3, flat=.7), ever_b=lambda: leafy(18, 15., 5.6, 4.6, .32, E, (560, .8), (180, 1.42), limbs=5, amp=.28), ever_c=lambda: leafy(29, 8.5, 4.2, 1.2, .2, ('ever2', 'ever1'), (380, .72), (124, 1.28), nc=36, limbs=5, amp=.34, lean=.6, step=.4),
    sal_a=lambda: leafy(4, 21., 4.3, 7.5, .33, SA, (470, .92), (155, 1.6), limbs=4, amp=.34, gaps=4, gapw=.35, zr=.52, zc=.5, wide=.9, droop=.35, up=.45), sal_b=lambda: leafy(17, 13., 3.1, 4., .2, SA, (300, .8), (100, 1.4), nc=34, limbs=4, amp=.34, gaps=3, wide=.9, droop=.35, up=.45))
TINT = dict(deodar=(.72, .72, .74), bluepine=(.8, .76, .74), chir=(1.08, .82, .66), chinar=(1.15, 1.12, 1.02), poplar=(1.12, 1.1, 1.), willow=(.85, .76, .64), apple=(.78, .72, .7), ever=(.8, .8, .76), sal=(.62, .56, .5))
if __name__ == '__main__':
    import time
    only = [a for a in ARG if not a.startswith('-') and not a.isdigit()]; names = only[0].split(',') if only else list(SPECIES); reset(1); sprm = tex_mat('LEAF_spray', f'{TEX}/spray_a.png', None, rough=.7, alpha=True); lods = [[], []]; x = 0
    for n in names:
        t0 = time.time(); t, bark = SPECIES[n](); k = n.split('_')[0]; bm_ = tex_mat(f'BARK_{bark}_{k}', f'{TEX}/bark_{bark}_a.png', f'{TEX}/bark_{bark}_n.png', TINT.get(k, (1, 1, 1)), .92); half = np.abs(np.vstack([p[0] for p in t.spr[1]])[:, 0]).max() + .6; x += half; msg = []
        for l in (0, 1): o = mesh(f'{n}__{l}', [(t.wood[1], bm_), (t.spr[1], sprm)] if l == 0 else [(t.spr[2], sprm)], None, lambda p, q, i: sky_vis(t, p, q, l == 1 or i > 0), (x, 0, 0)); lods[l].append(o); msg.append(tris([o]))
        x += half; print(f'{n}: tris {msg} height {max(p[0][:, 2].max() for p in t.spr[1]):.1f} width {half * 2:.1f} {time.time() - t0:.1f}s', flush=True)
    if '--draft' in ARG:
        W = bpy.data.worlds.new('w'); g = box('g', (600, 600, .1), (0, 0, -.05), mat('g', (.3, .22, .15), .95)); L = int(ARG[ARG.index('--draft') + 1])
        for l in (0, 1):
            for o in lods[l]: o.hide_render = l != L
        preview('veg_hills_draft', (x * .5, -x * .95, 6), (x * .5, 0, 9.5), res=(1700, 460), samples=16, lens=36); sys.exit()
    json.dump({m.name: list(m['tint']) for m in bpy.data.materials if 'tint' in m}, open(f'{TEX}/mats.json', 'w'))
    for l in (0, 1):
        for k in (0, 1):
            for o, n in zip(lods[k], names): o.name = f'{n}__tmp{k}'
        for o, n in zip(lods[l], names): o.name = n
        select(lods[l]); p = f'{OUT}/veg_hills.lod{l}.glb'; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='NONE', export_extras=False); print('EXPORT', p, tris(lods[l]), os.path.getsize(p) // 1024, 'KB')
