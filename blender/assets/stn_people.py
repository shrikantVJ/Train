"""stn_people: everyone who waits, sleeps, sells and works on an Indian platform, plus crows, pigeons and a street dog.
Run: tools/slot.sh python3 blender/assets/stn_people.py   then: tools/slot.sh node blender/assets/stn_people_pack.mjs
Options as props_life.py (--only, --noexport, --samples, --sheets). Reuses the skeleton and garment code of props_life_people.
Palette: cloth colours (rough >= .8) go to the upper half of the palette, so the app can shift their hue per person with one material."""
import sys, time, traceback; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
import props_life_lib as LIB
from props_life_lib import *
import props_life_people as PP
from props_life_people import *
import props_life_animals as AN
A_ = sys.argv; opt = lambda k, d=None: A_[A_.index(k) + 1] if k in A_ else d
only = opt('--only'); only = only.split(',') if only else None; T0 = time.time(); reset(7)

# ---------------------------------------------------------------- two-part palette
LIB._cells.extend([(np.array([.3, .3, .3]), .7, 0., 1.)] * 256); IDX = dict(plain=0, cloth=128); FIXED = [False]
def col(h, rough=.55, metal=0., dusty=1.):
    cl = rough >= .8 and not metal and not FIXED[0]; k = (h if isinstance(h, str) else tuple(h), rough, metal, dusty, cl)
    if k not in LIB._keys:      # near enough to one we have: share the cell
        c0 = lin(h); lo = 128 if cl else 0
        for i in range(lo, IDX['cloth' if cl else 'plain']):
            c1, r1, m1, d1 = LIB._cells[i]
            if m1 == metal and abs(r1 - rough) < .13 and np.abs(np.sqrt(c1) - np.sqrt(c0)).max() < .03: LIB._keys[k] = i; return i
    if k not in LIB._keys: q = 'cloth' if cl else 'plain'; i = IDX[q]; IDX[q] += 1; assert i < (256 if cl else 128), 'palette half full'; LIB._keys[k] = i; LIB._cells[i] = (lin(h), rough, metal, dusty)
    return LIB._keys[k]
PP.col = col; LIB.col = col; AN.col = col
class fixed:      # uniforms keep their colour
    def __enter__(s): FIXED[0] = True
    def __exit__(s, *a): FIXED[0] = False

W = lambda *a: np.array(a, float)
def turn(objs, eul, t):
    """Move finished pieces as one body."""
    R = Matrix.Translation(Vector(t)) @ Euler(eul).to_matrix().to_4x4(); out = []
    for o in objs:
        if not o: continue
        o = apply(o); o.matrix_world = R @ o.matrix_world; out.append(apply(o))
    return out
def mat_sheet(name, size, c, fold=.006, h=.012, seed=1, at=(0, 0)):
    n, m = 26, 14; x = np.linspace(-size[0] / 2, size[0] / 2, n); y = np.linspace(-size[1] / 2, size[1] / 2, m); P = np.array([[(a + at[0] + .012 * math.sin(7 * b), b + at[1] + .02 * math.sin(3 * a + seed), h) for a in x] for b in y]); q = P.reshape(-1, 3); q[:, 2] += fold * (noise3(q, 1.6, seed) + .5); o = grid(name, q.reshape(P.shape), uv=lambda u, v: np.stack([u * 2, v], 1), thick=.006); return cloth_(o, c)
def cloth_(o, c):
    if isinstance(c, int): return paint(o, c)
    o.data.materials.clear(); o.data.materials.append(c); return o
DOWN = ((W(.12, .02, -1), W(0, -1, 0), .6), (W(.12, -.02, -1), W(0, 1, 0), .6))
def seat_legs(hz, x=.46): return dict(hz=hz, feet=((x, .12, .15), (x + .05, -.12, -.12)), knee=(W(.4, .1, 1), W(.4, -.1, 1)))
def dup(s, c, seed=0):
    k = s.k; Q = lambda L: [s.C + W(*p) * k for p in L]; return drape('dup', Q([(-.15, .13, -.52), (-.13, .12, -.22), (-.05, .115, -.03), (.05, .10, -.075), (.125, .03, -.22), (.125, -.03, -.22), (.05, -.10, -.075), (-.05, -.115, -.03), (-.13, -.12, -.22), (-.15, -.13, -.52)]), Q([(-.13, .22, -.54), (-.11, .20, -.24), (-.03, .165, -.06), (.07, .135, -.165), (.15, .03, -.34), (.15, -.03, -.34), (.07, -.135, -.165), (-.03, -.165, -.06), (-.11, -.20, -.24), (-.13, -.22, -.54)]), s.shirt, c, (60, 10), .009, .010, 3, (.16, .84), gather=.5, seed=seed)
def kid(H, k, **a): s = pose(H, **a); s.k = k; return s
def floor_skirt(s, c, spread=.25, h=.0125):
    """Cloth over folded legs of someone sitting on the ground."""
    f = S().add(chain([s.P + [0, 0, .08], s.P - [0, 0, .02]], [.165, .20], [.135, .17])).add(ell(tuple(s.P + W(.20, 0, -.04)), (.27, spread, .085)), .06)
    for i in (0, 1): f.add(chain([s.hip[i], s.knee[i]], [.105, .08]), .06).add(chain([s.knee[i], s.ank[i]], [.078, .062]), .05); f.disp(folds(s.hip[i], s.knee[i], .013, 5, .6, .5, 1.3, 60 + i))
    f.disp(lambda P: .010 * ((.5 + .5 * np.sin(np.arctan2(P[:, 1], P[:, 0] + .05) * 15 + 3 * noise3(P, 2, 3, 2))) ** 2 - .3)).cut(lambda P: .006 - P[:, 2]); o = sculpt('lap', f, (-.35, -.65, 0), (.75, .65, s.P[2] + .22), h, 4600, c if isinstance(c, int) else None)
    return o if isinstance(c, int) else cloth(o, c, .5)
def blouse(s, bl, sleeve=.58):
    bf = torso(s, .009, neck=False); k = s.k; zb = s.C[2] - .235 * k
    for i in (0, 1): a, e = s.sh[i], s.elb[i]; bf.add(S().add(chain([a, a + (e - a) * .7], [.050 * k, .050 * k])).cut(plane(a + (e - a) * sleeve, e - a)), .018)
    bf.cut(lambda P: zb - P[:, 2]).sub(ell(s.C + s.fwd * .085 + [0, 0, .015], (.075, .085, .075)), .01); return sculpt('blouse', bf, s.C - [.2, .3, .3], s.C + [.2, .3, .1], .0088, 2400, bl)
def pallu(s, fb, seated=True):
    body = torso(s, .012).add(chain([s.P + [0, 0, .06], s.P - [0, 0, .10]], [.165, .192], [.130, .158]), .02); k = s.k
    for i in (0, 1): body.add(chain([s.sh[i], s.elb[i]], [.056 * k, .046 * k]), .015)
    C = s.C; q = lambda *a: [C + W(*p) for p in a]; z = .42 if seated else .86
    up = q((-.15, -.07, -.34), (-.03, -.175, -.34), (.11, -.125, -.26), (.14, -.02, -.16), (.095, .055, -.055), (.02, .085, .035), (-.06, .085, .015), (-.115, .07, -.13), (-.15, .05, -.26), (-.17, .03, -.34), (-.18, .02, -z)); lo = q((-.15, -.09, -.44), (-.02, -.20, -.44), (.15, -.12, -.42), (.165, .06, -.34), (.12, .135, -.19), (.03, .165, -.02), (-.06, .165, -.025), (-.12, .20, -.17), (-.155, .22, -.28), (-.17, .23, -.36), (-.175, .23, -z + .02)); return drape('pallu', up, lo, body, fb, (62, 15), .009, .010, 4, (0, .78), .004, gather=.55)
def turban(s, c, big=False):
    R = (.128, .112, .098) if big else (.118, .099, .084); t = S().add(ell((-.012, 0, .060), R)).cut(lambda P: .026 + P[:, 0] * .22 - P[:, 2]).disp(lambda P: .012 * ((.5 + .5 * np.sin((P[:, 2] + (.55 * np.abs(P[:, 1]) if big else .35 * P[:, 1]) + .2 * P[:, 0]) * 180 + 2 * noise3(P, 5, 2, 2))) ** 1.5)); t = sculpt('turban', t, (-.18, -.15, -.06), (.16, .15, .19), .0078, 1500, c); t.matrix_world = s.HM; return t
def cup(at): return lathe('cup', [(0, 0), (.022, 0), (.032, .066), (.034, .068), (.030, .066), (.0, .05)], col('#cfc6b4', .7), tuple(at), 16)
def trolley_bag(at, c, tilt=.5):
    O = suitcase((0, 0, .36), (.40, .25, .60), c); O += [paint(tube('pull', [(-.0 + x, -.0 + y * .1, z) for x, y, z in ((-.17, -1, .60), (-.17, -1, 1.02), (-.17, 1, 1.02), (-.17, 1, .60))], .008, seg=6), col('#8d8f92', .3, 1))]; return turn(O, (0, tilt, 0), at)

def b_sleep_sheet():
    # wrapped head to foot in a bedsheet, bag for a pillow: every Indian platform has a row of them
    f = S().add(chain([(-.80, .02, .15), (-.62, .02, .12), (-.46, 0, .15), (-.15, 0, .16), (.12, .02, .15), (.40, .05, .20), (.62, .03, .16), (.82, .03, .10), (.90, .03, .15)], [.10, .10, .22, .20, .19, .14, .12, .11, .09], [.115, .09, .12, .12, .115, .11, .09, .07, .12])).add(ell((.15, .02, .02), (.55, .27, .05)), .06)
    f.disp(lambda P: .020 * noise3(P * [1, 1, .6], 1.5, 5, 2) + .011 * (.5 + .5 * np.sin(P[:, 0] * 26 + 7 * P[:, 1] + 5 * noise3(P, 1.3, 9, 2))) ** 2 + .008 * np.sin(P[:, 1] * 40 + 9 * P[:, 0])).cut(lambda P: .010 - P[:, 2]); o = cloth(sculpt('sheet', f, (-1.0, -.42, 0), (1.05, .42, .38), .0135, 5200), fab('bedsheet', check('#8d3f38', '#d9c9a4', '#2f3f63', 3, .16)), .7)
    O = [o, mat_sheet('mat', (2.0, .84), col('#3f6a58', .9), seed=3)] + bag_soft((-.86, .02, .075), (.34, .44, .16), col('#2f3a4a', .75), (0, .1, .1), col('#9a9484', .4)); O += turn(feet(pose(1.6, feet=((0, .05, 0), (0, -.05, 0))), '#1c2f4a', 'chappal', '#1c2f4a')[2:4] if 0 else [], (0, 0, 0), (0, 0, 0)); return O, .10, .25, .1
def b_sleep_back():
    # on his back, knees up, arm across the forehead, on spread newspaper
    s = pose(1.68, hz=.70, lean=0, feet=((.40, .10, .1, -.05, -1.0), (.12, -.10, -.1, -.05, -.4)), hands=(W(.16, .06, 1.56), W(.15, -.06, .90)), poles=(W(.4, 1, .6), W(.1, -1, -.3)), knee=(W(1, .15, .5), W(1, -.15, .2))); o = man(s, SKIN['b'], .5, .0, hands=((W(-.1, -1, .1), W(-1, 0, 0), .5), (W(.1, 1, 0), W(-1, 0, 0), .5)), foot=('none', '')); o += trousers(s, col('#4a4437', .85), folds_amp=1.3); o += shirt(s, fab('check_green', check('#b9b48f', '#3d5a45', '#8a4b2a', 5, .13)), .66, .06, amp=1.3)
    o = turn(o, (0, -math.pi / 2 + .02, 0), (.86, 0, .155)); o.append(mat_sheet('mat', (1.95, .72), col('#a9a08c', .9), seed=5)); o += bag_soft((-.80, .02, .07), (.26, .40, .15), col('#5b2b2b', .75), (0, .1, .0)); return o, .08, .2, .1
def b_squat():
    s = pose(1.66, hz=.24, px=-.06, lean=.42, feet=((.08, .15, .35), (.10, -.15, -.35)), hands=(W(.52, .10, .52), W(.50, -.13, .46)), poles=(W(-.2, 1, -.2), W(-.2, -1, -.2)), knee=(W(1, .35, 1.6), W(1, -.35, 1.6))); o = man(s, SKIN['d'], -.35, -.25, '#5f5a55', hands=((W(.6, -.3, -.6), W(0, -.5, -1), .5), (W(.7, .2, -.6), W(0, .5, -1), .6)), foot=('chappal', '#2a3a5a')); o += trousers(s, col('#7b7466', .9), (.10, .08, .075, .062), .05, folds_amp=1.4); o += shirt(s, col('#8f9a92', .9), .70, .03, belly=.02, amp=1.3)
    o.append(drape('towel', [s.C + W(*p) for p in ((.13, -.06, -.24), (.11, -.075, -.10), (.02, -.085, .03), (-.07, -.085, .0), (-.13, -.08, -.16), (-.15, -.08, -.30))], [s.C + W(*p) for p in ((.10, -.17, -.24), (.09, -.17, -.12), (.02, -.17, -.02), (-.07, -.17, -.05), (-.12, -.18, -.18), (-.14, -.18, -.30))], s.shirt, col('#b8602f', .9), (40, 10), .010, .008, 2, (.1, .9))); return o, .08, .3, .15
def b_family():
    # mother on the trunk, small boy leaning on her knee, the girl beside; luggage around
    s = pose(1.57, True, lean=.10, **seat_legs(.52, .42), hands=(W(.36, .22, .74), W(.33, -.12, .68)), poles=(W(-.4, 1, -.6), W(-.4, -1, -.6))); o = man(s, SKIN['c'], .45, .15, style='braid', hands=((W(.8, .2, -.3), W(0, 0, -1), .4), (W(.8, .2, -.3), W(0, 0, -1), .4)), foot=('chappal', '#5a2c1c'), t=.3); o += trousers(s, col('#c9b88f', .9), (.092, .080, .076, .054), .04, 3000, .006, 1.3); o += shirt(s, fab('floral2', dots('#2c6a72', '#e0b24a', '#e9dcc0', 5)), .72, long=.20, flare=.04, collar=False, placket=False, target=4600); o.append(dup(s, col('#c98a3a', .9)))
    t = [paint(bevel(box('trunk', (.40, .78, .40), (-.02, 0, .205)), .02, 2), col('#38506a', .45, .3))] + [paint(box('rib', (.41, .03, .41), (-.02, y, .205)), col('#8f9193', .4, .8)) for y in (-.3, 0, .3)]; o += t
    b = kid(1.02, .74, px=.60, py=.34, lean=-.02, feet=((.60, .41, -1.3), (.66, .28, -1.9)), hands=(W(.50, .22, .62), W(.70, .18, .50)), poles=(W(.4, 1, 0), W(1, 0, 0)), twist=-1.6); q = man(b, SKIN['c'], .2, .05, tash=False, hands=DOWN, foot=('chappal', '#7a2a24'), t=.35); q += trousers(b, col('#2b3550', .85), (.078, .062, .058, .05), .03, 2600); q += shirt(b, col('#c9a02f', .9), .6, .06, collar=False, placket=False, target=3000); o += q
    g = kid(1.18, .80, fem=True, px=.10, py=-.72, lean=.0, feet=((.12, -.65, .3), (.06, -.80, -.1)), hands=(W(.22, -.60, .60), W(.12, -.92, .52)), twist=.35); q = man(g, SKIN['c'], .3, .05, style='braid', hands=DOWN, foot=('chappal', '#a02d4a'), t=.3); q += lower_legs(g, SKIN['c']); q += shirt(g, col('#b03a5b', .9), .55, long=.30, flare=.10, collar=False, placket=False, target=3400); o += q
    o += suitcase((-.45, .30, .34), (.42, .26, .62), col('#5b2333', .4), (0, 0, .2)); o += bag_soft((-.40, -.28, .17), (.36, .54, .32), col('#6b6a3a', .75), (0, 0, .15), col('#bdb6a0', .4)); return o, .07, .3, .2
def b_sit_floor_f():
    s = pose(1.55, True, hz=.13, lean=.05, feet=((.18, -.34, -1.6, -.02, 0), (.05, -.50, -1.7, -.02, 0)), knee=(W(1, .8, .3), W(1, -.4, .35)), hands=(W(.33, .10, .27), W(.05, -.30, .16)), poles=(W(-.4, 1, -.3), W(-.8, -.6, 0))); fb = fab('sareec', saree_tex('#5c2f6e', '#c08a2e', '#d9b45a', '#74438a'), 256, 512, .7); o = man(s, SKIN['a'], -.25, .1, style='bun', hands=((W(.6, -.5, -.5), W(0, 0, -1), .5), (W(.2, -.2, -1), W(0, 1, 0), .4)), foot=('none', ''), t=.3, chest=True); o.append(blouse(s, col('#8a5a1f', .85))); o.append(floor_skirt(s, fb, .32)); o.append(pallu(s, fb)); o += bag_soft((-.12, .42, .17), (.34, .40, .32), col('#8f6a34', .9), (0, 0, .2)); return o, .07, .25, .15
def b_bench_phone():
    s = pose(1.72, lean=.02, px=-.05, **seat_legs(.555, .48), hands=(W(.30, .06, .92), W(.32, -.12, .66)), poles=(W(-.4, .8, -.9), W(-.4, -.8, -.8))); o = man(s, SKIN['c'], 0, .45, tash=False, hands=((W(.55, -.5, .55), W(-.6, -.2, .6), .75), (W(.8, .3, -.3), W(0, 0, -1), .5)), foot=('shoe', '#c9c4ba'), t=.3); o += trousers(s, col('#2e4058', .85), (.092, .070, .064, .058), .035, folds_amp=1.2); o += shirt(s, col('#3e6b52', .9), .55, .03, collar=False, placket=False)
    o.append(paint(box('phone', (.010, .074, .155), tuple(s.wri[0] + W(.085, -.045, .085)), None, .004, 2, (0, -.75, 0)), col('#101114', .15))); o += bag_soft((.18, .33, .22), (.22, .32, .44), col('#26323f', .75), (0, -.1, .3)); return o, .06, .25, .15
def b_bench_f():
    s = pose(1.56, True, lean=.03, px=-.04, **seat_legs(.545, .40), hands=(W(.26, .05, .74), W(.28, -.04, .72)), poles=(W(-.4, 1, -.5), W(-.4, -1, -.5))); fb = fab('sareed', saree_tex('#b5472f', '#24502f', '#d9b45a', '#c8623f'), 256, 512, .7); o = man(s, SKIN['b'], .3, .05, '#4a4440', style='bun', hands=((W(.5, -.8, -.2), W(0, 0, -1), .5), (W(.5, .8, -.2), W(0, 0, -1), .5)), foot=('chappal', '#4a2a1c'), t=.3, chest=True); o.append(blouse(s, col('#24502f', .85)))
    f = S().add(chain([s.P + [0, 0, .08], s.P - [0, 0, .02]], [.165, .19], [.135, .165]))
    for i in (0, 1): f.add(chain([s.hip[i], s.knee[i]], [.10, .085]), .07).add(chain([s.knee[i], s.ank[i] + [0, 0, .0]], [.088, .10]), .07); f.disp(folds(s.knee[i], s.ank[i], .012, 5, .4, .5, 1.3, 64 + i))
    f.disp(lambda P: .009 * np.sin(P[:, 1] * 90 + 3 * noise3(P, 2, 3, 2)) * (P[:, 2] < .5)).cut(lambda P: .05 - P[:, 2]); o.append(cloth(sculpt('lap', f, (-.3, -.36, 0), (.66, .36, .75), .0125, 4200), fb, .5)); o.append(pallu(s, fb)); o += bag_soft((.24, .0, .70), (.16, .34, .26), col('#4a2c20', .6), (0, .1, 0), col('#b9964a', .3, 1)); return o, .06, .25, .15
def b_wave():
    s = pose(1.70, lean=.0, side=.02, feet=((.04, .11, .25), (-.02, -.10, -.2)), hands=(W(.12, .36, 1.86), W(.05, -.25, .84)), poles=(W(-.3, 1, -.4), W(-1, -.3, 0)), shrug=.02); o = man(s, SKIN['a'], .1, -.08, hands=((W(.1, .1, 1), W(1, 0, 0), .12), (W(.12, .05, -1), W(0, 1, 0), .6)), foot=('shoe', '#2a1c14'), t=.3); o += trousers(s, col('#6a6152', .85)); o += shirt(s, fab('check_blue', check('#a9bccb', '#2f4c73', '#7b2f2f')), .60, .10, amp=1.2); return o, .05, .3, .2
def b_police():
    with fixed():
        s = pose(1.76, lean=-.01, feet=((.0, .15, .3), (.0, -.15, -.3)), hands=(W(-.17, .04, .90), W(.16, -.28, .98)), poles=(W(-.5, 1, 0), W(-1, -.6, 0))); o = man(s, SKIN['b'], -.4, .02, hands=((W(-.05, -1, -.5), W(1, 0, 0), .8), (W(.7, .2, -.6), W(0, 1, 0), 1.6)), foot=('shoe', '#1a1310')); o += trousers(s, col('#6b5a38', .85), folds_amp=.8); o += shirt(s, col('#746240', .85), .66, .02, tuck=True, amp=.8)
        o.append(sculpt('belt', S().add(chain([s.P + W(.128 * math.cos(t), .168 * math.sin(t), .10) for t in np.linspace(0, 6.28, 18)], .012, .022, side=(0, 0, 1))), s.P - W(.2, .22, -.04), s.P + W(.2, .22, .16), .010, 500, col('#4a1c14', .45)))
        c = S().add(ell((-.012, .012, .075), (.122, .108, .050), (.18, 0, 0))).add(ell((-.012, 0, .048), (.104, .088, .030)), .01).cut(lambda P: .032 - P[:, 2]); c = sculpt('beret', c, (-.17, -.15, .0), (.15, .16, .16), .0078, 900, col('#5a1512', .9)); c.matrix_world = s.HM; o.append(c); w = s.wri[1] + W(.06, .0, -.05); o.append(paint(tube('lathi', [tuple(w + W(-.10, .0, -.86)), tuple(w), tuple(w + W(.05, 0, .42))], .013, seg=8), col('#8a6236', .5)))
    return o, .04, .25, .2
def b_tte():
    with fixed():
        s = pose(1.71, lean=.02, py=.015, feet=((.05, .10, .25), (-.02, -.10, -.2)), hands=(W(.27, .10, 1.06), W(.26, -.06, 1.10)), poles=(W(-.5, .9, -.8), W(-.5, -.9, -.8))); o = man(s, SKIN['a'], .1, .30, '#3a3632', hands=((W(.7, -.4, .1), W(0, -.3, 1), .5), (W(.6, .5, -.1), W(0, .2, -1), .9)), foot=('shoe', '#15100e'), t=.7); o += trousers(s, col('#b8b3a6', .85), folds_amp=.9); o += shirt(s, col('#17191d', .85), 1.50, .14, belly=.03, loose=.006, amp=.9)
        o.append(paint(box('pad', (.23, .17, .012), tuple((s.wri[0] + s.wri[1]) / 2 + W(.10, .03, .035)), None, .003, 1, (0, -.35, 0)), col('#7a5534', .6))); o.append(paint(box('paper', (.21, .15, .006), tuple((s.wri[0] + s.wri[1]) / 2 + W(.098, .03, .045)), None, .001, 1, (0, -.35, 0)), col('#d9d5c8', .7)))
        o.append(sculpt('front', S().add(chain([s.C + W(.05, 0, -.02), s.C + W(.105, 0, -.12), s.C + W(.118, 0, -.22)], [.040, .030, .006], [.020, .020, .014])), s.C + W(0, -.06, -.26), s.C + W(.16, .06, .02), .007, 260, col('#d2cec2', .8))); o.append(sculpt('tie', S().add(chain([s.C + W(.085, 0, -.05), s.C + W(.132, 0, -.14), s.C + W(.135, 0, -.24)], [.010, .016, .014], [.008, .008, .008])), s.C + W(.04, -.03, -.28), s.C + W(.17, .03, .0), .006, 200, col('#6a1a1c', .6)))
    return o, .03, .2, .2
def b_basket():
    s = pose(1.66, lean=.02, hz=.862, feet=((.21, .085, .05, 0, -.12), (-.18, -.09, -.08, .04, .38)), hands=(W(.05, .31, 1.72), W(.06, -.27, .84)), poles=(W(.2, 1, -.4), W(-1, -.3, 0))); o = man(s, SKIN['d'], .1, 0, style='cloth', hands=((W(.05, -.4, 1), W(0, -1, 0), .4), (W(.12, .02, -1), W(0, 1, 0), .6)), foot=('chappal', '#2b1d14'), t=.25); o += lower_legs(s, SKIN['d']) + shirt(s, col('#b9a37a', .92), .62, .04, amp=1.2, tuck=True)
    o += skirt(s, fab('lungi', check('#6a2636', '#2b2c4c', '#c9b27a', 6, .16)), s.P[2] + .055, .40, (.180, .142), (.186, .152), (.214, .19), None, .2, nz=24, wrap=1, amp=1.2, uvw=.4, tex_u=.4); T = s.C + W(.028, 0, .176) + [0, 0, .09]
    o.append(sculpt('ring', S().add(ell(T + W(-.012, 0, .0), (.115, .10, .05))).disp(lambda P: .008 * np.sin(P[:, 2] * 200 + P[:, 1] * 60)), T - W(.16, .15, .08), T + W(.15, .15, .08), .0085, 900, col('#7d2430', .92))); z = T[2] + .035; r = np.random.RandomState(8)
    o.append(lathe('bask', [(0, z), (.20, z + .005), (.29, z + .07), (.325, z + .13), (.335, z + .135), (.325, z + .14), (.29, z + .085), (0, z + .08)], col('#8a6232', .8), (.0, 0, 0), 30)); G = [col('#7da23a', .5), col('#94b04a', .5), col('#c98a2b', .5)]
    for i in range(44): a = r.rand() * 6.28; q = .27 * math.sqrt(r.rand()); o.append(lathe('g', [(0, -.042), (.034, -.022), (.044, .0), (.034, .026), (0, .040)], G[i % 7 // 3], (q * math.cos(a), q * math.sin(a), z + .125 + .075 * (1 - (q / .27) ** 2)), 9))
    return o, .08, .34, .22
def b_child():
    s = kid(1.20, .80, lean=.0, feet=((.04, .09, .3), (-.02, -.08, -.1)), hands=(W(.12, .20, .66), W(.05, -.22, .54))); o = man(s, SKIN['a'], -.3, -.10, tash=False, hands=DOWN, foot=('chappal', '#28456a'), t=.35); o += lower_legs(s, SKIN['a']); o += trousers(s, col('#39424f', .85), (.082, .072, .068, .06), .33, 2400); o += shirt(s, fab('stripe2', stripes('#c9b24a', '#2f5a7a', 6, .28)), .58, .07, collar=False, placket=False, target=3000); return o, .05, .25, .15
def b_walk_bag():
    s = pose(1.60, True, lean=.05, hz=.822, twist=.10, feet=((.28, .07, .03, .0, -.22), (-.24, -.07, -.08, .08, .60)), hands=(W(.12, .24, .82), W(-.16, -.27, .80)), poles=(W(-1, .3, 0), W(-1, -.3, 0))); o = man(s, SKIN['c'], .1, .02, style='braid', hands=((W(.15, 0, -1), W(0, -1, 0), .6), (W(-.1, 0, -1), W(.1, 1, 0), 1.6)), foot=('chappal', '#2a2422'), t=.3); o += trousers(s, col('#26304a', .85), (.088, .064, .058, .048), .04, 3000, .0, 1.1); o += shirt(s, fab('kurti', dots('#c9803a', '#6e2b34', '#ecd9b0', 6)), .74, long=.26, flare=.02, collar=False, placket=False, target=4600); o.append(dup(s, col('#dcd0b4', .9))); o += trolley_bag((-.42, -.28, -.03), col('#1f5a66', .4), -.42); return o, .05, .3, .2
def b_kurta():
    s = pose(1.72, lean=.015, py=-.015, feet=((.08, .13, .4), (-.02, -.08, -.1)), hands=(W(.05, .25, .82), W(.09, -.26, .84)), poles=(W(-1, .4, 0), W(-1, -.4, 0))); o = man(s, SKIN['c'], .5, -.03, tash=True, beard='#241c17', hands=DOWN, foot=('chappal', '#2a1a12'), t=.8); o += trousers(s, col('#bdb6a6', .92), (.10, .085, .080, .070), .06, loose=.006, folds_amp=1.3); o += shirt(s, col('#c4bca8', .92), 1.5, long=.34, flare=.02, loose=.008, amp=1.2, target=5200); o += bag_soft((.10, -.30, .55), (.44, .20, .30), col('#6b6248', .8), (0, 0, .05), col('#b3ab98', .4)); return o, .05, .3, .2
def b_turban():
    s = pose(1.76, lean=-.01, side=-.015, feet=((.02, .13, .35), (.08, -.12, -.3)), hands=(W(.02, .19, .98), W(.20, -.10, 1.08)), poles=(W(-.5, 1.4, .1), W(-.6, -1, -.7))); o = man(s, SKIN['c'], -.25, .16, style='cloth', beard='#1d1714', hands=((W(.6, -.5, -.6), W(-.3, -1, 0), .6), (W(.4, .8, .1), W(-.6, 0, .6), .8)), foot=('shoe', '#2a1c14'), t=.5); o += trousers(s, col('#39404a', .85)); o += shirt(s, col('#8fa3ad', .9), 1.1, .10, belly=.045, amp=1.); o.append(turban(s, col('#a63a1e', .9), True)); return o, .04, .3, .2
def b_arms():
    s = pose(1.69, lean=-.03, py=-.02, side=.02, feet=((.16, .08, .3), (-.02, -.09, -.2)), hands=(W(.19, -.10, 1.14), W(.20, .08, 1.10)), poles=(W(.2, 1, -.8), W(.2, -1, -.8))); o = man(s, SKIN['b'], -.55, .0, hands=((W(-.1, -1, .1), W(-1, 0, 0), .4), (W(-.1, 1, .1), W(-1, 0, 0), .4)), foot=('chappal', '#3a261a'), t=.3); o += trousers(s, col('#4d4a4e', .85)); o += shirt(s, fab('stripe', stripes('#c4c7c0', '#50647a', 7, .1)), .60, .11, belly=.02, amp=1.2); return o, .06, .3, .2
def b_tea():
    s = pose(1.68, lean=.02, py=.02, feet=((.02, .10, .2), (.05, -.13, -.45)), hands=(W(.24, .05, 1.36), W(.06, -.26, .84)), poles=(W(-.1, 1, -1), W(-1, -.4, 0))); o = man(s, SKIN['d'], .0, .05, '#6b655e', hands=((W(.2, -.7, .5), W(-1, -.2, 0), 1.1), (W(.12, .03, -1), W(0, 1, 0), .6)), foot=('chappal', '#5a3a22'), t=.35); o += trousers(s, col('#5d5140', .85), folds_amp=1.3); o += shirt(s, col('#9a5a3a', .9), .66, .10, belly=.03, amp=1.2); o.append(cup(s.wri[0] + W(.02, -.085, .02))); o += bag_soft((-.06, -.25, .55), (.30, .10, .34), col('#5a5236', .9), (0, 0, 0)); return o, .06, .3, .2
def b_porter_sit():
    with fixed():
        s = pose(1.68, lean=.12, **seat_legs(.555, .44), hands=(W(.38, .15, .70), W(.36, -.15, .70)), poles=(W(-.3, 1, -.8), W(-.3, -1, -.8))); o = man(s, SKIN['d'], .5, .05, '#8d8882', style='cloth', hands=((W(.8, -.3, -.4), W(0, -.2, -1), .5), (W(.8, .3, -.4), W(0, .2, -1), .5)), foot=('chappal', '#2b1d14'), t=.25); o += trousers(s, col('#b9b09c', .92), (.10, .084, .080, .070), .05, loose=.006, folds_amp=1.4); o += shirt(s, col('#8a1712', .9), .66, .05, loose=.006, amp=1.2); o.append(turban(s, col('#8f2620', .92)))
        o.append(lathe('badge', [(.0, .0), (.032, .0), (.034, .004), (.0, .005)], col('#c49a3c', .3, 1), tuple(surf(s.shirt, s.C - [0, 0, .16] + s.lat * .085, W(1, .1, 0))), 20, 'X'))
    return o, .08, .3, .2
def bird(L, body, neck, beakc, leg, wing, tail=.10, tilt=.35, look=0.):
    f = S().add(chain([(-.42 * L, 0, .30 * L), (-.10 * L, 0, .42 * L), (.18 * L, 0, .56 * L)], [.10 * L, .19 * L, .13 * L], [.09 * L, .20 * L, .15 * L])).add(chain([(.18 * L, 0, .56 * L), (.27 * L, 0, .74 * L), (.34 * L, look * L, .86 * L)], [.12 * L, .085 * L, .095 * L]), .03 * L); o = [sculpt('b', f, (-.55 * L, -.25 * L, .1 * L), (.5 * L, .25 * L, L), .035 * L, 520, body)]
    repaint(o[0], neck, lambda x, y, z: x > .12 * L and z > .60 * L); o.append(sculpt('beak', S().add(chain([(.40 * L, look * L, .87 * L), (.50 * L, look * L, .85 * L), (.60 * L, look * L, .82 * L)] if tail > .1 else [(.40 * L, look * L, .86 * L), (.47 * L, look * L, .84 * L), (.50 * L, look * L, .83 * L)], [.032 * L, .024 * L, .008 * L])), (.35 * L, -.1 * L, .7 * L), (.65 * L, .1 * L, .95 * L), .014 * L, 90, beakc))
    for y in (1, -1): w = sculpt('w', S().add(chain([(.12 * L, y * .15 * L, .52 * L), (-.15 * L, y * .19 * L, .42 * L), (-.55 * L, y * .07 * L, .28 * L)], [.03 * L, .035 * L, .012 * L], [.12 * L, .13 * L, .03 * L])), (-.65 * L, -.3 * L, .1 * L), (.3 * L, .3 * L, .75 * L), .032 * L, 220, wing); o.append(w); o.append(paint(tube('leg', [(.0, y * .07 * L, .26 * L), (-.02 * L, y * .075 * L, .12 * L), (.02 * L, y * .08 * L, .0)], .012 * L, seg=5), leg)); o.append(paint(box('toe', (.15 * L, .05 * L, .012 * L), (.05 * L, y * .08 * L, .008 * L)), leg))
    o.append(sculpt('tail', S().add(chain([(-.36 * L, 0, .32 * L), (-.80 * L, 0, .20 * L)], [.07 * L, .10 * L], [.03 * L, .012 * L])), (-.9 * L, -.15 * L, .1 * L), (-.25 * L, .15 * L, .45 * L), .028 * L, 140, wing)); return o
def b_crow(): return bird(.30, col('#101114', .45), col('#4a474c', .7), col('#0c0c0d', .4), col('#111112', .6), col('#0b0c10', .38), .15), .02, .05, .02
def b_pigeon(): return bird(.22, col('#5d656f', .6), col('#2c4a48', .35), col('#2a2826', .5), col('#8a3b34', .6), col('#7b838b', .65), .08), .02, .05, .02
def b_dog():
    c = col('#9a6a3c', .75); f = S().add(chain([(-.30, 0, .43), (-.05, 0, .42), (.20, 0, .44)], [.095, .10, .105], [.10, .12, .14])).add(chain([(.22, 0, .50), (.36, 0, .62)], [.07, .065], [.08, .07]), .04).add(ell((.42, 0, .66), (.085, .06, .062)), .03).add(chain([(.46, 0, .645), (.57, 0, .62)], [.036, .026]), .02)
    for y in (1, -1):
        f.add(chain([(.20, y * .07, .40), (.19, y * .075, .22), (.20, y * .075, .03), (.235, y * .075, .02)], [.045, .026, .020, .022]), .03).add(chain([(-.28, y * .065, .40), (-.24, y * .08, .26), (-.33, y * .08, .15), (-.31, y * .08, .03), (-.275, y * .08, .02)], [.065, .042, .022, .019, .022]), .03).add(chain([(.385, y * .045, .70), (.375, y * .062, .775)], [.026, .008], [.012, .005]), .008)
    f.add(chain([(-.36, 0, .47), (-.48, .02, .58), (-.44, .03, .70), (-.36, .03, .70)], [.030, .024, .020, .012]), .03).disp(lambda P: .003 * noise3(P * [1, 1, .5], 14, 4, 2)); o = sculpt('dog', f, (-.55, -.15, 0), (.62, .15, .82), .0095, 3800, c); repaint(o, col('#d8c8ac', .8), lambda x, y, z: z < .12 or (z < .34 and abs(x) < .16) or x > .53); O = [o, lathe('nose', [(0, 0), (.012, .003), (.009, .012), (0, .014)], col('#0e0c0b', .3), (.588, 0, .622), 10, 'X')]
    for y in (1, -1): O.append(lathe('eye', [(0, 0), (.009, .002), (0, .006)], col('#0d0908', .15), (.485, y * .034, .678), 8, 'X'))
    return O, .04, .2, .12

NEW = dict(person_sleep_sheet=b_sleep_sheet, person_sleep_back=b_sleep_back, person_squat=b_squat, person_family=b_family, person_floor_f=b_sit_floor_f, person_bench_phone=b_bench_phone, person_bench_f=b_bench_f, person_wave=b_wave, person_police=b_police, person_tte=b_tte, person_walk_basket=b_basket, person_child=b_child, person_walk_bag=b_walk_bag, person_kurta=b_kurta, person_turban=b_turban, person_arms=b_arms, person_tea=b_tea, person_porter_sit=b_porter_sit, crow=b_crow, pigeon=b_pigeon, dog_stand=b_dog)
OLD = 'person_stand_a person_stand_b person_stand_c person_stand_d person_walk_a person_walk_b person_sit_a person_sit_b person_vendor person_porter person_saree_a person_saree_b'.split()
for n in list(NEW) + OLD + ['dog_sleeping']:
    if only and n not in only: continue
    t = time.time(); before = set(bpy.data.objects)
    try:
        if n in NEW: o, dust, low, lh = NEW[n](); pack(n, o, dust, low, lh)
        elif n == 'dog_sleeping': AN.build_animals(lambda x: x == n)
        else:
            FIXED[0] = n in ('person_porter', 'person_vendor'); PP.build_people(lambda x: x == n); FIXED[0] = False
    except Exception:
        FIXED[0] = False; traceback.print_exc(); print('FAILED', n, flush=True)
        for o in [o for o in bpy.data.objects if o not in before]: bpy.data.objects.remove(o)
    print(f'  {n} {time.time() - t:.1f}s', flush=True)
PARTS = LIB.PARTS; print('built', round(time.time() - T0), 's', tris([o for _, o in PARTS]), 'tris', len(PARTS), 'parts, palette', IDX, flush=True); R = finish_palette(); link_orm(R)
if opt('--sheets'):
    g = box('ground', (400, 400, .1), (0, 0, -.052), mat('gnd', (.32, .30, .27), .9))
    for sh in opt('--sheets').split(';'):
        nm, ps, gap, rot, e, t, lens = sh.split('|'); ps = ps.split(','); vis = [n for n in ps if n in dict(PARTS)]
        for n, o in PARTS:
            o.hide_render = n not in vis
            if n in vis: i = vis.index(n); o.parent.location = (0, (i - (len(vis) - 1) / 2) * float(gap), 0); o.parent.rotation_euler = (0, 0, math.radians(float(rot)))
        bpy.context.view_layer.update(); preview('stn_people_' + nm, [float(v) for v in e.split(',')], [float(v) for v in t.split(',')], 'day', float(lens), (1200, 620), 16, (52, 0, 120))
    bpy.data.objects.remove(g)
if '--noexport' not in A_: finish('stn_people', R, int(opt('--samples', 20)))
print('total', round(time.time() - T0), 's')
