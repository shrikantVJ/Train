"""int_people: passengers for the coach interiors, made for a 0.45 m seat. Facing +X, origin on the floor under the hips (lie_sleep: on the mattress, head at +Y).
Uses the sculpting kit of props_life. Run: tools/slot.sh python3 blender/assets/int_people.py ; then tools/slot.sh node blender/assets/int_lod.mjs int_people"""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import props_life_lib as PL
from props_life_people import *
reset(7); W = V3; only = [a for a in sys.argv[1:] if not a.startswith('--')]; want = lambda k: not only or k in only
KN = (W(1, .10, 1), W(1, -.10, 1))
def asleep(O):
    """Closed eyes: the lids are already painted, only the irises go."""
    for q in [q for q in O if q.name.startswith('iris')]: O.remove(q); bpy.data.objects.remove(q)
    return O
def sitter(H, fem=False, lean=-.10, feet=((.42, .12, .12), (.47, -.12, -.10)), **kw): return pose(H, fem, hz=.535, lean=lean, feet=feet, knee=KN, **kw)

if want('sit_phone'):   # young man, grey tee and jeans, phone in both hands at chest height, chin down
    s = sitter(1.70, lean=-.05, hands=(W(.33, .055, .93), W(.33, -.055, .93)), poles=(W(-.4, .9, -.9), W(-.4, -.9, -.9)))
    o = man(s, SKIN['c'], .05, .42, tash=False, hands=((W(.45, -.35, .55), W(-.6, -.5, .5), .75), (W(.45, .35, .55), W(-.6, .5, .5), .75)), foot=('shoe', '#8f8b84'), t=.35)
    o += trousers(s, col('#26344a', .88), (.092, .070, .064, .060), .04, 4600, folds_amp=1.35); o += shirt(s, fab('tee_grey', stripes('#6e747a', '#5e646b', 26, .3)), .56, -.055, collar=False, placket=False, belly=.01, target=5600)
    ph = box('phone', (.009, .074, .155), (0, 0, 0), None, .004, 2); ph.matrix_world = Matrix.Translation((.424, 0, 1.012)) @ Euler((0, -.72, 0)).to_matrix().to_4x4(); o.append(paint(ph, col('#0e0f12', .15)))
    o.append(paint(lathe('cr', [(.058, -.006), (.064, 0), (.066, .008), (.060, .010)], col('#5e646b', .9), tuple(s.C + W(.004, 0, .012)), 28), col('#5e646b', .9)))
    ear = [tuple(s.C + W(.055, .062, .115)), tuple(s.C + W(.085, .055, .02)), tuple(s.C + W(.125, .03, -.12)), (.24, .02, .93), (.37, .01, .95)]; o.append(paint(tube('wire', [tuple(p) for p in spline(ear, 24)], .0016, seg=4), col('#d8d6cf', .5)))
    pack('sit_phone', o, .05, .25, .15)
if want('sit_doze'):   # older man asleep upright, head fallen forward and to one side, arms folded over the belly
    s = sitter(1.66, lean=-.14, side=.03, feet=((.44, .14, .25), (.40, -.13, -.2)), hands=(W(.25, .055, .675), W(.27, -.045, .69)), poles=(W(-.5, 1, -.5), W(-.5, -1, -.5)))
    o = man(s, SKIN['b'], .28, .40, '#77726c', beard='#8a857d', hands=((W(.55, -.8, -.12), W(-.1, -.2, -1), .5), (W(.55, .8, -.05), W(-.1, .2, -1), .6)), foot=('chappal', '#2c1c14'), t=.35)
    asleep(o); o += trousers(s, col('#4b4a45', .9), (.098, .078, .074, .066), .05, 4600, loose=.003, folds_amp=1.4); o += shirt(s, fab('fine_check', check('#b7b9b2', '#8794a3', '#a48f77', 9, .10)), .68, -.05, belly=.038, loose=.005, target=6400, amp=1.25)
    pack('sit_doze', o, .06, .25, .15)
if want('sit_look'):   # woman in a cotton kurta and dupatta, turned to the window, hands in her lap over a bag
    s = sitter(1.57, True, lean=-.06, twist=.10, feet=((.40, .085, .1), (.42, -.085, -.05)), hands=(W(.24, .06, .69), W(.25, -.05, .70)), poles=(W(-.5, 1, -.4), W(-.5, -1, -.4)))
    o = man(s, SKIN['a'], .62, .02, style='braid', tash=False, hands=((W(.55, -.8, -.1), W(-.1, -.2, -1), .55), (W(.55, .8, -.1), W(-.1, .2, -1), .55)), foot=('chappal', '#5a2c1c'), t=.3)
    o += trousers(s, col('#c9b98f', .92), (.095, .086, .082, .056), .045, 4200, .008, 1.4); o += shirt(s, fab('kurta_teal', dots('#255a5c', '#c8a24c', '#d8cda8', 7)), .95, long=None, hem=.06, flare=.02, collar=False, placket=False, target=6200, loose=.004, amp=1.2)
    k = sculpt('kurta_lap', S().add(chain([s.P + W(-.02, .07, .055), s.knee[0] * .72 + s.P * .28 + W(0, 0, .045)], [.115, .088])).add(chain([s.P + W(-.02, -.07, .055), s.knee[1] * .72 + s.P * .28 + W(0, 0, .045)], [.115, .088]), .06).disp(lambda P: .007 * noise3(P * [1, 3, 1], 4, 5, 2)).cut(lambda P: .455 - P[:, 2]), s.P - W(.18, .26, .12), s.P + W(.44, .26, .25), .0125, 2200, col('#255a5c', .9)); o.append(cloth(k, fab('kurta_teal', None), .3))
    c = s.C; o.append(drape('dup', [tuple(c + W(*p)) for p in ((-.15, .13, -.42), (-.13, .12, -.16), (-.05, .115, .01), (.05, .10, -.03), (.125, .03, -.16), (.125, -.03, -.16), (.05, -.10, -.03), (-.05, -.115, .01), (-.13, -.12, -.16), (-.15, -.13, -.42))], [tuple(c + W(*p)) for p in ((-.13, .21, -.44), (-.11, .19, -.18), (-.03, .165, -.02), (.07, .135, -.12), (.15, .03, -.28), (.15, -.03, -.28), (.07, -.135, -.12), (-.03, -.165, -.02), (-.11, -.19, -.18), (-.13, -.21, -.44))], s.shirt, fab('dup_sand', saree_tex('#cdbd92', '#8a3a3f', '#b98b36', '#cdbd92', 1)), (64, 10), .009, .010, 3, (.16, .84), gather=.5))
    pack('sit_look', o, .05, .25, .15)
if want('sit_read'):   # man with a paperback on his knee, reading glasses, half sleeves
    s = sitter(1.68, lean=-.02, feet=((.45, .13, .2), (.36, -.12, -.1)), hands=(W(.32, .10, .78), W(.35, -.07, .80)), poles=(W(-.4, .9, -.8), W(-.4, -.9, -.8)))
    o = man(s, SKIN['a'], -.05, .46, hands=((W(.75, -.45, .15), W(-.1, -.3, 1), .5), (W(.7, .5, .2), W(-.1, .3, 1), .5)), foot=('chappal', '#1f1a17'), t=.35)
    o += trousers(s, col('#5a5140', .9), (.096, .074, .070, .064), .045, 4600, folds_amp=1.35); o += shirt(s, fab('cream_line', stripes('#c3b79c', '#8f6b52', 9, .06)), .66, -.05, belly=.028, loose=.003, target=6000, amp=1.15)
    for y in (1, -1):
        P_ = np.array([[(.40 + .085 * (v - .5) * 1.6, y * (.004 + .105 * u), .845 + .10 * (v - .5) + .018 * math.sin(math.pi * u) + .03 * u) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 9)]); g = grid('page', P_, material=None, uv=lambda u, v: np.stack([u, v], 1), thick=.006); g.data.materials.clear(); g.data.materials.append(fab('page', (lambda u, v: np.where(((v * 22) % 1 < .45)[..., None] & ((u > .1) & (u < .9))[..., None], lin('#8e897c'), lin('#cfc9b8'))) if y > 0 else None, 128, 128)); o.append(g)
        gl = paint(tube('rim', [tuple(np.array((.108, y * .032, -.002)) + np.array((0, .021 * math.cos(t), .0165 * math.sin(t)))) for t in np.linspace(0, 2 * math.pi, 15)[:-1]], .0014, seg=4, closed=True), col('#1b1a1a', .3)); gl.matrix_world = s.HM; o.append(gl); arm_ = paint(tube('arm', [(.106, y * .053, .002), (.05, y * .080, .004), (-.01, y * .083, .0)], .0014, seg=4), col('#1b1a1a', .3)); arm_.matrix_world = s.HM; o.append(arm_)
    pack('sit_read', o, .06, .25, .15)
if want('lie_sleep'):   # on the side under a railway-type sheet, head on a folded bag; along Y, head at +Y
    s = pose(1.68); H_ = head(s, SKIN['b'], HAIR, 0, 0, 'man', True); bpy.context.view_layer.update(); c = Vector((-.06, 1, .10)).normalized(); f_ = Vector((.86, 0, .50)); f_ = (f_ - c * f_.dot(c)).normalized(); l_ = c.cross(f_); R = Matrix((f_, l_, c)).transposed().to_4x4(); R.translation = (.02, .69, .175); inv = s.HM.inverted()
    for h in H_: h.matrix_world = R @ inv @ h.matrix_world
    o = asleep(list(H_)); f = S().add(chain([(.03, .52, .12), (.02, .30, .135), (.0, .02, .125), (-.04, -.22, .13), (.10, -.46, .105), (.0, -.72, .085), (.02, -.86, .095)], [.17, .20, .175, .165, .13, .10, .09], [.115, .135, .12, .125, .10, .075, .085])).add(ell((.14, -.30, .10), (.13, .15, .095)), .08).add(ell((.0, 0, .012), (.27, .92, .022)), .05)
    f.disp(lambda P: .016 * ((.5 + .5 * np.sin((P[:, 1] * 1.4 + P[:, 0] * 2.2) * 21 + 4.5 * noise3(P, 2.4, 6, 2))) ** 1.6 - .3) * np.clip(P[:, 2] / .06, .25, 1)).disp(lambda P: .008 * noise3(P, 7, 9, 2)).cut(lambda P: .004 - P[:, 2])
    sh = sculpt('sheet', f, (-.36, -1.0, -.01), (.36, .72, .34), .0125, 6500, None); o.append(cloth(sh, fab('sheet_blue', stripes('#8f9aa6', '#5d6f86', 5, .06)), .45)); b = S().add(ell((-.02, .74, .055), (.21, .155, .058))).disp(lambda P: .010 * noise3(P, 6, 3, 2)); o.append(sculpt('pillow', b, (-.27, .54, -.02), (.24, .93, .14), .012, 1100, col('#b8ad98', .92)))
    pack('lie_sleep', o, .03, .1, .1)
R_ = finish_palette(); link_orm(R_)
sb = box('sb', (.45, 5.5, .43), (-.10, -.3, .215), mat('sb', '#20407a', .5)); g = box('g', (6, 9, .02), (0, 0, -.012), mat('gg', '#8c8a84', .8))
for i, (n, o) in enumerate(PL.PARTS): o.parent.location = (0, i * .85 - 1.9, 0) if n != 'lie_sleep' else (.0, 1.5, .43)
bpy.context.view_layer.update(); preview('int_people_a', (3.3, -.9, 1.35), (0, -.35, .72), 'day', 44, (1200, 640), 20, (52, 0, 100)); preview('int_people_b', (1.5, -1.55, 1.25), (0, -1.45, .95), 'day', 40, (900, 700), 20, (52, 0, 100)); preview('int_people_c', (1.7, -.05, 1.25), (0, .2, .92), 'day', 40, (900, 700), 20, (52, 0, 100))
for o in (sb, g): bpy.data.objects.remove(o)
if '--noexport' not in sys.argv: PL.finish('int_people', R_, samples=16)
