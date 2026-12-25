"""ohe_kit: 25 kV overhead line for Indian broad gauge. Owner: trackkit.

z = 0 is RAIL TOP and x = y = 0 the mast centre; the mast foot runs below rail level into the formation.
Cantilevers reach along +Y (Blender left, glTF -Z): the track centre is 3.1 m away. Turn the part 180 deg about up for a mast
on the left of the track. `cantilever` pulls the contact wire 0.2 m towards the far side (y = 3.3), `cantilever_b` towards the
mast (y = 2.9): alternate them to get the stagger. Catenary at 7.0 m, contact at 5.6 m, encumbrance 1.4 m.
Sources: OHE technology notes (stay and register tube 33.7 mm, bracket tube 49 mm, catenary 10.5 mm, contact 12.24 mm, dropper
5 mm, 1.4 m encumbrance, 200 mm stagger); mast 152 x 152 BFB or fabricated K-series; portal lattice uprights 450 mm.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trackkit_common import *
soft(__file__)

BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
D, ZC, ZM, GL = TRACK['mast_d'], TRACK['contact_wire_h'], TRACK['catenary_h'], -.75   # track centre, contact, catenary, formation level

reset(11)
galv = T('steel_worn', 'galv', (.40, .415, .43), (.96, .98, 1), .48, .65)
galvd = T('steel_worn', 'galv_dull', (.27, .28, .285), (.66, .68, .69), .62, .5)
rust = T('rust', 'casting', (.12, .07, .048), (.55, .5, .48), .8)
boltm = T('steel_worn', 'bolt', (.30, .30, .30), (.7, .7, .7), .5, .7)
conc = T('concrete_worn', 'footing', (.42, .40, .36), (.95, .92, .88), .9)
brown = mat('porcelain_brown', (.105, .030, .014), .12, coat=.6)
alu = T('aluminium', 'tube', (.52, .53, .54), (.95, .95, .97), .38, .9)
copper = mat('copper_wire', (.24, .115, .06), .42, .9)
green = mat('copper_aged', (.10, .085, .06), .55, .5)
yel = paint('ohe_yellow', (.80, .52, .03)); red = paint('ohe_red', (.52, .03, .025)); white = paint('ohe_white', (.74, .73, .69)); blk = paint('ohe_black', (.022, .022, .024)); grey = paint('ohe_grey', (.33, .36, .37)); mesh_ = T('steel_worn', 'fence', (.33, .34, .34), (.8, .82, .84), .55, .6)


def footing(w=.70, d=.70, sleeve=.21):
    """Block footing with chamfered top, sloped grout muff round the mast."""
    P = [box('ft', (d, w, .62), (0, 0, GL - .13), conc, .025, 2)]
    P.append(aim(lathe('muff', [(sleeve * 1.42, 0), (sleeve * 1.38, .05), (sleeve * 1.12, .16), (sleeve * .95, .18), (0, .18)], conc, 4), (0, 0, GL + .17), (0, 0, 9))); P[-1].rotation_euler.rotate_axis('Z', math.pi / 4); return P


def danger_plate(x, y, z, face):
    """Enamelled 25 kV warning plate, bolted on a strap."""
    f = Vector(face); c = Vector((x, y, z)); s = f.cross(V(0, 0, 1)); P = []
    def pl(w, h, t, m, off, dz=0): o = box('dp', (t, w, h), (0, 0, 0), m, .0008, 1); o.matrix_world = Matrix.Translation(c + f * off + V(0, 0, dz)) @ Matrix((f, V(0, 0, 1).cross(f), V(0, 0, 1))).transposed().to_4x4(); return o
    P += [pl(.25, .20, .002, yel, .004), pl(.25, .052, .001, red, .0055, .070), text('DANGER', .046, white, c + f * .006 + V(0, 0, .070), f, .001, BOLD), text('25000', .062, blk, c + f * .005 + V(0, 0, -.008), f, .001, BOLD), text('VOLTS', .040, blk, c + f * .005 + V(0, 0, -.062), f, .001, BOLD)]
    # small lightning flashes left and right of the word VOLTS
    for e in (-1, 1):
        q = [(0, .03), (.012, .004), (.004, .004), (.010, -.03), (-.008, -.002), (.001, -.002), (-.006, .03)]; o = obj('fl', [c + f * .0062 + s * (e * .095 + a) + V(0, 0, -.060 + b) for a, b in q], [tuple(range(7))], red); P.append(o)
        P.append(bolt(c + f * .005 + s * (e * .11) + V(0, 0, .088), f, boltm, .013, .006, .003))
    return P


def number_plate(x, y, z, face, w=.17, h=.24):
    f = Vector(face); c = Vector((x, y, z)); P = []
    for m, a, off in ((blk, 1, .003), (white, .90, .0042)): o = box('np', (.002, w * (1 if a == 1 else 1) - (0 if a == 1 else .018), h - (0 if a == 1 else .018)), (0, 0, 0), m, .0006, 1); o.matrix_world = Matrix.Translation(c + f * off) @ Matrix((f, V(0, 0, 1).cross(f), V(0, 0, 1))).transposed().to_4x4(); P.append(o)
    P.append(plate('npr', c + f * .0056 + f.cross(V(0, 0, 1)) * -.062, c + f * .0056 + f.cross(V(0, 0, 1)) * .062, .006, .001, blk, f, 0)); return P


def band(z, w, d, m=None):
    """Clamp straps round a mast with four bolts, for brackets."""
    m = m or galvd; P = []
    for s in (1, -1):
        P.append(box('band', (w + .10, .010, .065), (0, s * (d / 2 + .006), z), m, .002, 1))
        for e in (1, -1): P.append(rod('bs', (e * (w / 2 + .028), -s * .01, z), (e * (w / 2 + .028), s * (d / 2 + .02), z), .008, boltm, 8)); P.append(bolt((e * (w / 2 + .028), s * (d / 2 + .011), z), (0, s, 0), boltm, .026, .014, .012))
    return P


def earth(d=.09):
    """Structure bond: flat strip and cable from the mast foot down to the rail."""
    return [plate('es', (.05, d, GL + .75), (.05, d + .004, GL + .30), .035, .005, galvd, (0, 1, 0)), bolt((.05, d + .004, GL + .62), (0, 1, 0), boltm, .026, .014, .01), bolt((.05, d + .004, GL + .52), (0, 1, 0), boltm, .026, .014, .01), sweep('ec', catmull([(.05, d + .01, GL + .57), (.05, d + .10, GL + .42), (.06, d + .16, GL + .22), (.07, d + .24, GL + .06), (.08, d + .40, GL - .03)], 4), .010, blk, 7)]


def earth_wire(z=7.9):
    """Aerial earth wire bracket and clamp near the mast top."""
    return [section('ew', angle(.05, .006), (-.03, -.08, z), (-.03, -.30, z), galvd, (0, 0, 1)), box('ewc', (.10, .035, .03), (0, -.27, z + .022), rust, .006, 1), bolt((0, -.25, z + .037), (0, 0, 1), boltm, .02, .012, .008), bolt((0, -.29, z + .037), (0, 0, 1), boltm, .02, .012, .008)]


# ---------- masts ----------
IP = isec(.152, .152, .0066, .0106)
P = [section('m', IP, (0, 0, GL + .05), (0, 0, 8.25), galv, (0, 1, 0), cuts=11), *footing()]
P += danger_plate(0, .077, 1.55, (0, 1, 0)) + number_plate(0, .077, 2.35, (0, 1, 0)) + earth(.080) + earth_wire(7.95)
P += [box('capm', (.17, .17, .006), (0, 0, 8.253), galv, .002, 1)]
for z in (5.72, 7.45): P += band(z, .152, .152)
part('mast', P, ground=GL)
anchor('mast', numberFront=(0, .083, 2.40), numberSize=.09, cantilever=(0, 0, 0), earthWire=(0, -.27, 7.99))


def lattice(h0, h1, w, d, ch, lace, m, pitch=.42):
    """Two channels (webs outwards along Y) laced on both open faces."""
    P = [section('ch', channel(ch[0], ch[1], .006, .009), (0, s * w / 2, h0), (0, s * w / 2, h1), m, (s * 1., 0, 0), cuts=9) for s in (1, -1)]
    n = int((h1 - h0 - .5) / pitch)
    for i in range(n):
        z = h0 + .5 + i * pitch
        for f in (1, -1):
            s = 1 if (i + (f > 0)) % 2 else -1; x = f * (ch[0] / 2 + .003)
            P.append(plate('l', (x, -s * (w / 2 - .018), z), (x, s * (w / 2 - .018), z + pitch), lace, .006, m, (f, 0, 0), .001))
            P.append(bolt((x + f * .003, -s * (w / 2 - .022), z + .02), (f, 0, 0), boltm, .020, .010, .006, False))
    for z in (h0 + .30, h1 - .10): P += [box('bt', (.006, w - .01, .20), (f * (ch[0] / 2 + .003), 0, z), m, .001, 1) for f in (1, -1)]
    return P


P = lattice(GL + .05, 8.25, .23, .15, (.150, .075), .045, galv) + footing(.8, .8, .25)
P += danger_plate(.082 * 0, .118, 1.55, (0, 1, 0)) + number_plate(0, .118, 2.35, (0, 1, 0)) + earth(.118) + earth_wire(7.95)
for z in (5.72, 7.45): P += band(z, .152, .24)
part('mast_lattice', P, ground=GL); anchor('mast_lattice', numberFront=(0, .124, 2.40), numberSize=.09)


# ---------- cantilever ----------
def clamp(at, r, m=rust, w=.055, axis=(0, 1, 0)):
    """Two-part tube clamp with an ear and bolt."""
    a = Vector(at); d = Vector(axis).normalized(); u = V(1, 0, 0); P = [lathe('cl', [(r, 0), (r + .007, 0), (r + .010, .003), (r + .010, w - .003), (r + .007, w), (r, w)], m, 18, a - d * w / 2, a + d * w / 2)]
    for s in (1, -1): P.append(box('ear', (.028, w * .8, .012), a + u * s * (r + .016), m, .003, 1)); P.append(bolt(a + u * s * (r + .018) + V(0, 0, .006), (0, 0, 1), boltm, .019, .010, .008, False)); P.append(bolt(a + u * s * (r + .018) - V(0, 0, .006), (0, 0, -1), boltm, .019, .008, 0, False))
    return P


def hinge(z, y0, tip):
    """Mast bracket: bolted plate, two lugs, swivel pin and eye."""
    P = [box('hb', (.17, .012, .15), (0, y0 + .006, z), rust, .003, 1)] + [bolt((a, y0 + .012, z + b), (0, 1, 0), boltm, .024, .013, .01) for a in (-.06, .06) for b in (-.05, .05)]
    P += [box('lug', (.055, .075, .012), (0, y0 + .048, z + e * .038), rust, .003, 1) for e in (1, -1)] + [lathe('pin', [(0, 0), (.018, 0), (.018, .008), (.011, .010), (.011, .11), (.016, .112), (.016, .12), (0, .12)], boltm, 14, (0, y0 + .065, z + .06), (0, y0 + .065, z - 1))]
    P += [lathe('sw', [(.012, 0), (.026, 0), (.026, .05), (.012, .05)], rust, 16, (0, y0 + .065, z - .025), (0, y0 + .065, 9)), rod('neck', (0, y0 + .085, z), tip, .019, rust, 12)]; return P


def cantilever(yc):
    """Tubular swivelling cantilever. yc = contact wire position. Pull-off when yc > D (arm from mast side), push-off otherwise."""
    P = []; y0 = .076; pull = yc > D
    zb, zt = 5.72, 7.45; H = Vector((0, y0 + .065, zb)); S = Vector((0, y0 + .065, zt)); C = Vector((0, D, ZM + .055))   # hinge bottom, hinge top, catenary support
    tb = (C - H).normalized(); ts = (C + V(0, .0, .05) - S).normalized(); Eb = C + tb * .24
    # bracket tube (compression) and stay arm (tension), each behind its solid-core insulator
    b1, b2 = H + tb * .10, H + tb * .62; s1, s2 = S + ts * .10, S + ts * .60
    P += hinge(zb, y0, b1) + insulator(b1, b2, brown, rust, 11, .092, .040) + [rod('br', b2 - tb * .02, Eb, .0245, galv, 18, bev=.003)]
    P += hinge(zt, y0, s1) + insulator(s1, s2, brown, rust, 11, .080, .034)
    se = C + V(0, -.12, .062); adj = s2 + ts * .20
    P += [rod('st', s2 - ts * .02, se, .0168, galv, 14), lathe('turn', [(.017, 0), (.026, .004), (.026, .05), (.021, .06), (.021, .14), (.026, .15), (.026, .20), (.017, .204)], rust, 14, s2, adj)]
    # stay to bracket joint: fork end with bolt over a tube clamp
    P += clamp(C - tb * .12, .0245, rust, .07, tb) + [box('fork', (.045, .13, .014), se + V(e * 0, -.0, e * .02), rust, .003, 1) for e in (1, -1)] + [bolt(se + V(0, .02, .027), (0, 0, 1), boltm, .024, .013, .01), rod('fkp', se + V(0, .02, -.04), se + V(0, .02, .03), .010, boltm, 10)]
    # catenary suspension: saddle with keeper, wire goes along X
    P += clamp(C + tb * .06, .0245, rust, .06, tb) + [box('sus', (.030, .036, .07), (0, D, ZM + .035), rust, .006, 2), box('sad', (.15, .034, .022), (0, D, ZM - .012), rust, .006, 2), box('kp', (.085, .036, .016), (0, D, ZM + .010), galvd, .004, 1), rod('stub', (-.13, D, ZM), (.13, D, ZM), .0058, green, 8)] + [bolt((e * .032, D, ZM + .018), (0, 0, 1), boltm, .018, .010, .01, False) for e in (1, -1)]
    # register arm, slightly rising outwards, hung from the bracket tube
    zr0 = 6.02; q = (zr0 + .02 - H.z) / tb.z; J = H + tb * (q + .06); ye = D + (.86 if not pull else .10); R0, R1 = J + V(0, .02, -.045), Vector((0, ye, zr0 + .10)); rd = (R1 - R0).normalized()
    P += clamp(J, .0245, rust, .07, tb) + [box('rk', (.030, .05, .07), J + V(0, .012, -.03), rust, .006, 2)] + [rod('reg', R0, R1, .0168, galv, 14), lathe('rcap', [(.017, 0), (.021, .002), (.021, .025), (.012, .032), (0, .033)], rust, 14, R1 - rd * .012, R1 + rd)]
    yw = min(ye - .1, D - .25); Rw = R0.lerp(R1, (yw - R0.y) / (R1.y - R0.y)); Bw = H + tb * ((yw - .25 - H.y) / tb.y)
    P += clamp(Rw, .0168, rust, .035, rd) + clamp(Bw, .0245, rust, .035, tb) + [sweep('wind', [Bw + V(0, 0, -.03), Rw + V(0, 0, .02)], .0026, galvd, 6)]
    # steady arm: light alloy channel from a drop bracket to the contact clip
    ya = yc - .98 if pull else yc + .92; A = R0.lerp(R1, (ya - R0.y) / (R1.y - R0.y)); drop = A + V(0, 0, -.16)
    P += clamp(A, .0168, rust, .05, rd) + [plate('db', A + V(e * .016, 0, -.01), drop + V(e * .016, 0, -.02), .030, .006, rust, (1, 0, 0)) for e in (1, -1)] + [rod('dp', drop + V(-.03, 0, 0), drop + V(.03, 0, 0), .008, boltm, 10)]
    W = Vector((0, yc, ZC)); s = 1 if pull else -1; pts = [drop, drop + V(0, s * .10, .004), W + V(0, -s * .42, .125), W + V(0, -s * .10, .055), W + V(0, -s * .012, .034)]
    pr = [(-.016, -.0155), (.016, -.0155), (.016, -.011), (.003, -.010), (.003, .010), (.016, .011), (.016, .0155), (-.016, .0155), (-.016, .011), (-.003, .010), (-.003, -.010), (-.016, -.011)]
    c = catmull(pts, 5); n = len(pr); v, f = [], []
    for i, p in enumerate(c):
        t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); u = V(1, 0, 0); w = u.cross(t); v += [p + u * a + w * b for a, b in pr]
    for i in range(len(c) - 1): f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    o = obj('steady', v, f + [tuple(range(n))[::-1], tuple(range((len(c) - 1) * n, len(c) * n))], alu); recalc(o); P.append(o)
    P += [box('cc', (.052, .018, .040), W + V(0, 0, .022), copper, .004, 2), box('cc2', (.052, .010, .018), W + V(0, -s * .012, .034), rust, .003, 1), rod('cw', W + V(-.13, 0, 0), W + V(.13, 0, 0), .0061, copper, 8)] + [bolt(W + V(e * .016, s * .009, .026), (0, s, 0), boltm, .013, .008, .005, False) for e in (1, -1)]
    P += [sweep('jump', catmull([Bw + V(.03, .3, .02 + .3 * tb.z / tb.y), Bw + V(.05, .3, -.10), Rw + V(.05, .28, .12), Rw + V(.02, .30, .03)], 4), .004, copper, 6)]
    return P


part('cantilever', cantilever(D + .2)); part('cantilever_b', cantilever(D - .2))
for n, y in (('cantilever', D + .2), ('cantilever_b', D - .2)): anchor(n, contact=(0, y, ZC), catenary=(0, D, ZM))

# ---------- portal ----------
PW, PH, PB = .45, .30, 8.55      # upright depth along Y, width along X, centre height of the beam


def box_lattice(a, b, w, h, leg, lace, up, pitch, m=galv, ends=True):
    """Four corner angles laced on all four sides between a and b."""
    a, b = Vector(a), Vector(b); x = (b - a).normalized(); z = Vector(up); y = z.cross(x); L = (b - a).length; P = []; n = max(1, round(L / pitch)); pt = L / n
    for sy in (1, -1):
        for sz in (1, -1):
            c = y * sy * w / 2 + z * sz * h / 2; q = [(-sy * p, -sz * r) for p, r in angle(leg, leg * .1)]; o = section('leg', q, a + c, b + c, m, z, cuts=n - 1); P.append(o)
    for i in range(n):
        t0, t1 = a + x * (i * pt + .02), a + x * ((i + 1) * pt - .02)
        for nrm, off, e, half in ((z, h / 2, y, w / 2), (-z, h / 2, y, w / 2), (y, w / 2, z, h / 2), (-y, w / 2, z, h / 2)):
            s = 1 if i % 2 else -1; o = nrm * (off + .0035); P.append(plate('lc', t0 + o + e * s * (half - .025), t1 + o - e * s * (half - .025), lace, .006, m, nrm, 0)); P.append(bolt(t0 + o + nrm * .003 + e * s * (half - .025) + x * .012, nrm, boltm, .02, .010, .006, False))
        if ends and i in (0, n - 1): p = a if i == 0 else b; s = 1 if i == 0 else -1; P += [plate('bt', p + x * s * .07 - e * (half - .003) + nrm * (off + .0072), p + x * s * .07 + e * (half - .003) + nrm * (off + .0072), .12, .006, m, nrm, .001) for nrm, off, e, half in ((z, h / 2, y, w / 2), (-z, h / 2, y, w / 2), (y, w / 2, z, h / 2), (-y, w / 2, z, h / 2))]
    return P


P = box_lattice((0, 0, GL + .10), (0, 0, PB + .26), PH, PW, .075, .05, (0, 1, 0), .46) + [box('ft', (1.0, 1.15, .66), (0, 0, GL - .12), conc, .03, 2), box('gr', (.62, .72, .10), (0, 0, GL + .25), conc, .04, 2)]
P += danger_plate(0, .235, 1.55, (0, 1, 0)) + number_plate(0, .235, 2.35, (0, 1, 0))
part('portal_upright', P, ground=GL); anchor('portal_upright', beamCentreHeight=PB, numberFront=(0, .241, 2.40))
P = box_lattice((0, -1.325, PB), (0, 1.325, PB), .30, .45, .065, .045, (0, 0, 1), .44); P += [box('spl', (.008, .20, .10), (e * .158, s * 1.325, PB + g * .19), galvd, .001, 1) for e in (1, -1) for s in (1,) for g in (1, -1)] + [bolt((e * .163, 1.325 + a, PB + g * .19 + b), (e, 0, 0), boltm, .022, .011, .008) for e in (1, -1) for g in (1, -1) for a in (-.07, -.025, .025, .07) for b in (-.025, .025)]
part('portal_beam', P); anchor('portal_beam', length=2.65, axis='across the track, centred, tile every 2.65 m (two per 5.3 m track pitch)', centreHeight=PB)
P = box_lattice((0, .20, PB), (0, 1.05, PB), .30, .45, .065, .045, (0, 0, 1), .425) + [plate('kn', (e * .165, .16, PB - 1.0), (e * .165, .95, PB - .20), .09, .009, galvd, (e, 0, 0)) for e in (1, -1)] + [box('gp', (.010, .42, .55), (e * .16, .12, PB), galvd, .002, 1) for e in (1, -1)]
P += [bolt((e * .166, .12 + a, PB + b), (e, 0, 0), boltm, .026, .013, .01) for e in (1, -1) for a in (-.16, .16) for b in (-.22, -.11, 0, .11, .22)] + [bolt((e * .170, y, z), (e, 0, 0), boltm, .026, .013, .01) for e in (1, -1) for y, z in ((.18, PB - .98), (.93, PB - .22))]
part('portal_end', P); anchor('portal_end', note='knee between an upright and the first beam piece, beam starts at 1.05 m')
P = [section('da', IP, (0, 0, PB - .22), (0, 0, 5.30), galv, (0, 1, 0), cuts=4), box('dac', (.17, .17, .006), (0, 0, 5.297), galv, .001, 1), box('dt', (.34, .30, .014), (0, 0, PB - .232), galvd, .002, 1)] + [bolt((a, b, PB - .239), (0, 0, -1), boltm, .026, .014, .012) for a in (-.135, .135) for b in (-.11, .11)]
for z in (5.72, 7.45): P += band(z, .152, .152)
part('drop_arm', P); anchor('drop_arm', note='mast stub hung under the portal beam; takes a cantilever at the same origin as a mast')

# ---------- line fittings ----------
ey = lambda x, s: [lathe('ey', [(.011, 0), (.024, 0), (.026, .004), (.026, .014), (.024, .018), (.011, .018), (.011, 0)], rust, 18, (x, -.009, 0), (x, 9, 0)), rod('ens', (x + s * .02, 0, 0), (x + s * .075, 0, 0), .014, rust, 12)]
part('insulator', insulator((-.36, 0, 0), (.36, 0, 0), brown, rust, 15, .088, .034, cap=.085) + ey(-.42, 1) + ey(.42, -1)); anchor('insulator', ends=[-.42, .42], note='9 tonne tension insulator, axis along the wire')
P = [rod('dw', (0, 0, .03), (0, 0, .97), .0026, copper, 6)]
for z, s, r in ((0, 1, .0061), (1, -1, .0053)):
    P += [box('dc', (.030, .015, .036), (0, 0, z + s * .012), copper, .0035, 2), bolt((0, .0075, z + s * .018), (0, 1, 0), boltm, .012, .007, .004, False), sweep('loop', [(.008 * math.cos(t), 0, z + s * (.042 + .012 * math.sin(t))) for t in np.linspace(0, 6.283, 12, endpoint=False)], .0026, copper, 5, True)]
    P += [lathe('fer', [(.0026, 0), (.005, .001), (.005, .022), (.0026, .023)], copper, 8, (0, 0, z + s * .055), (0, 0, z + s * 9))]
part('dropper', P); anchor('dropper', length=1.0, note='from contact wire (0) up to catenary (1); scale along up')


def tension_weights():
    """Automatic tensioner: 3:1 pulley block on a strut, wire rope, guide rod and a stack of cast iron weights. Wires leave towards +X."""
    P = []; zt = 6.35; wx = -.34
    P += band(zt, .152, .152) + [box('arm', (.50, .012, .16), (-.12, e * .095, zt), galvd, .004, 1) for e in (1, -1)]
    def pulley(x, z, R, w=.05): return [lathe('pu', [(.02, 0), (R * .30, 0), (R * .30, .010), (R * .80, .012), (R * .82, .004), (R, 0), (R, .006), (R * .90, .018), (R * .90, w - .018), (R, w - .006), (R, w), (R * .82, w - .004), (R * .80, w - .012), (R * .30, w - .010), (R * .30, w), (.02, w)], rust, 36, (x, -w / 2, z), (x, 9, z)), rod('ax', (x, -.12, z), (x, .12, z), .016, boltm, 12), bolt((x, .10, z), (0, 1, 0), boltm, .036, .02, .012), bolt((x, -.10, z), (0, -1, 0), boltm, .036, .02, .012)]
    P += pulley(wx + .10, zt, .16) + pulley(.95, zt + .02, .12) + [plate('yo', (.86, e * .034, zt + .02), (1.32, e * .034, zt + .02), .06, .008, galvd, (0, 1, 0)) for e in (1, -1)] + [rod('yp', (1.27, -.05, zt + .02), (1.27, .05, zt + .02), .012, boltm, 10)]
    rope = [((.95 - .0, .0, zt + .13), (wx + .10, 0, zt + .15)), ((.95, 0, zt - .09), (.12, .0, zt - .10))]
    P += [rod('rp', a, b, .006, galvd, 7) for a, b in rope] + [rod('rpv', (wx - .05, 0, zt), (wx - .05, 0, 3.12), .006, galvd, 7), sweep('rpa', [(wx + .10 - .15 * math.cos(t), 0, zt + .15 * math.sin(t)) for t in np.linspace(0, 1.57, 8)], .006, galvd, 7), sweep('rpb', [(.95 + .108 * math.sin(t), 0, zt + .02 + .108 * math.cos(t)) for t in np.linspace(0, 3.14, 12)], .006, galvd, 7), bolt((.12, .0, zt - .10), (-1, 0, 0), rust, .04, .03, .02)]
    # double strain plate: catenary and contact wire tails with tension insulators
    x0 = 1.27; P += [box('eq', (.05, .014, .52), (x0 + .02, 0, zt + .02), galvd, .003, 1)]
    for e in (1, -1): z = zt + .02 + e * .22; P += insulator((x0 + .10, 0, z), (x0 + .82, 0, z), brown, rust, 13, .085, .034, cap=.08) + [rod('t', (x0 + .03, 0, z), (x0 + .11, 0, z), .012, rust, 10), rod('t2', (x0 + .80, 0, z), (x0 + 1.05, 0, z), .010, rust, 10), rod('w', (x0 + 1.0, 0, z), (x0 + 1.6, 0, z), .006, green if e > 0 else copper, 7)]
    # weights: 13 slotted cast discs on a hanger rod, held by a guide tube with rings
    wxx = wx - .05; P += [rod('hr', (wxx, 0, 1.55), (wxx, 0, 3.12), .014, boltm, 10), lathe('hb', [(0, 0), (.10, 0), (.10, .018), (.02, .022)], rust, 20, (wxx, 0, 1.55), (wxx, 0, 9)), lathe('eyeb', [(0, 0), (.022, 0), (.026, .02), (.02, .05), (0, .055)], rust, 12, (wxx, 0, 3.10), (wxx, 0, 9))]
    for i in range(13):
        z = 1.572 + i * .098; o = lathe('wt', [(.018, 0), (.155, 0), (.165, .006), (.168, .012), (.168, .078), (.164, .086), (.152, .092), (.060, .092), (.055, .086), (.018, .086)], rust, 36, (0, 0, z), (0, 0, 9)); o.location.x = wxx; o.rotation_euler.z = i * 2.4; P.append(o); sl = box('slot', (.15, .030, .0945), (0, 0, z + .047), blk); a = i * 2.4 + (0 if i % 2 else 3.14); sl.location = (wxx + .095 * math.cos(a), .095 * math.sin(a), z + .047); sl.rotation_euler.z = a; P.append(sl)
    P += [rod('gt', (wxx, .24, .55), (wxx, .24, 4.4), .021, galv, 14)] + [plate('gb', (.0, .085, z), (wxx, .24, z), .05, .008, galvd, (0, 0, 1)) for z in (.60, 4.35)] + [plate('gr', (wxx, .05, z), (wxx, .22, z), .035, .008, rust, (0, 0, 1)) for z in (1.545, 2.86)] + [lathe('grr', [(.022, 0), (.034, 0), (.034, .02), (.022, .02), (.022, 0)], rust, 16, (wxx, .24, z), (wxx, .24, 9)) for z in (1.535, 2.85)]
    for z in (.60, 4.35): P += band(z, .152, .152)
    return P


part('tension_weights', tension_weights(), ground=GL); anchor('tension_weights', catenary=(2.87, 0, 6.59), contact=(2.87, 0, 6.15), note='fits a mast at the same origin; line runs to +X')


# ---------- sectioning post ----------
def louvre(P, x, y, z, w, h, n, m, f):
    for i in range(n): o = box('lv', (.020, w, .010), (x + f * .006, y, z - h / 2 + (i + .5) * h / n), m, .001, 1, (0, f * .6, 0)); P.append(o)


def sectioning_post():
    """Small switching station (SSP type): bus gantry, three interrupters on pedestals, auxiliary transformer, control kiosk, fence. Local ground z = 0."""
    P = []; tops = 5.2
    for y in (-2.6, 0, 2.6):
        P += [section('g', IP, (1.2, y, 0), (1.2, y, tops + .6), galv, (1, 0, 0), cuts=5), box('gf', (.55, .55, .3), (1.2, y, .02), conc, .02, 2)]
    P += [section('b', isec(.20, .10, .006, .009), (1.2, -2.9, tops + .7), (1.2, 2.9, tops + .7), galv, (0, 0, 1), cuts=7), section('b2', isec(.15, .08, .006, .009), (1.2, -2.7, 4.0), (1.2, 2.7, 4.0), galv, (0, 0, 1), cuts=7)]
    for i, y in enumerate((-1.7, 0, 1.7)):
        # interrupter: pedestal frame, steel tank, two porcelain bushings, cable up to the bus
        P += [section('pl', angle(.06, .006), (a, y + b, .0), (a, y + b, 1.95), galv, (1, 0, 0)) for a in (-.32, .26) for b in (-.27, .27)] + [plate('pbr', (a, y - .27, .35), (a, y + .27, 1.7), .045, .005, galv, (1, 0, 0)) for a in (-.29, .29)] + [box('pbase', (.95, .95, .22), (-.02, y, .05), conc, .02, 2)]
        P += [box('ptop', (.72, .66, .05), (-.02, y, 1.97), galvd, .004, 1), box('tank', (.46, .46, .62), (-.02, y, 2.31), grey, .02, 2), box('mech', (.18, .36, .46), (-.33, y, 2.27), grey, .01, 2), box('mdoor', (.012, .30, .40), (-.424, y, 2.27), grey, .004, 1), box('hnd', (.02, .02, .09), (-.436, y - .11, 2.27), blk, .004, 1)]
        for e in (1, -1): a, b = (-.02 + e * .13, y, 2.62), (-.02 + e * .19, y, 3.22); P += insulator(a, b, brown, rust, 9, .098, .042, 24) + [rod('ter', b, (-.02 + e * .195, y, 3.32), .012, copper, 10)]
        P += [sweep('jp', catmull([(.175, y, 3.31), (.45, y, 3.62), (.90, y, 3.80), (1.12, y, 4.30)], 5), .008, green, 7), sweep('jp2', catmull([(-.215, y, 3.31), (-.35, y, 3.8), (.2, y, 4.9), (1.0, y + .1, 5.45)], 5), .008, green, 7)]
        P += insulator((1.2, y + .25, 4.08), (1.2, y + .25, 4.62), brown, rust, 8, .088, .038, 24) + insulator((1.2, y + .25, tops + .60), (1.2, y + .25, tops + .06), brown, rust, 8, .088, .038, 24)
        P += [sweep('ctrl', catmull([(-.33, y + .1, 2.04), (-.34, y + .12, 1.2), (-.34, y + .12, .5), (-.45, y + .12, .05)], 4), .018, blk, 8)] + text_plate(-.427, y, 1.72, f'BM/{i + 1}')
    P += [rod('bus', (1.2, -2.4, 4.66), (1.2, 2.4, 4.66), .019, alu, 14), rod('bus2', (1.2, -2.4, tops + .02), (1.2, 2.4, tops + .02), .019, alu, 14)]
    # auxiliary transformer on the end mast
    P += [box('atb', (.5, .5, .04), (.86, 2.6, 2.6), galvd, .004, 1), lathe('at', [(0, 0), (.17, 0), (.19, .02), (.19, .50), (.205, .51), (.205, .54), (.17, .56), (0, .58)], grey, 28, (.82, 2.6, 2.62), (.82, 2.6, 9))] + [box('fin', (.05, .008, .36), (.82 + .20 * math.cos(t), 2.6 + .20 * math.sin(t), 2.86), grey, .001, 1, (0, 0, t)) for t in np.linspace(0, 6.283, 18, endpoint=False)] + insulator((.82, 2.6, 3.18), (.82, 2.6, 3.62), brown, rust, 7, .08, .034, 22)
    # control kiosk
    kx, ky = -1.35, -1.9; P += [box('kb', (1.5, 2.2, .35), (kx, ky, .1), conc, .02, 2), box('kiosk', (1.2, 1.9, 2.15), (kx, ky, 1.35), T('painted_metal', 'kiosk', (.60, .59, .50), (.60, .59, .50), .5), .015, 2), box('kr', (1.42, 2.12, .06), (kx, ky, 2.47), grey, .02, 2), box('kr2', (1.1, 1.8, .06), (kx, ky, 2.53), grey, .025, 2)]
    for e in (1, -1):
        P += [box('kd', (.022, .86, 1.86), (kx - .606, ky + e * .445, 1.33), grey, .006, 2), box('kh', (.03, .025, .16), (kx - .63, ky + e * .07, 1.30), blk, .005, 1)] + [rod('hg', (kx - .615, ky + e * .885, z), (kx - .615, ky + e * .885, z + .12), .012, boltm, 8) for z in (.55, 1.25, 1.98)]; louvre(P, kx - .617, ky + e * .445, 1.95, .60, .22, 7, grey, -1); louvre(P, kx - .617, ky + e * .445, .70, .60, .22, 7, grey, -1)
    P += danger_plate(kx - .618, ky + .445, 1.42, (-1, 0, 0))
    # chain-link fence: posts, top rail and a real woven panel on the track side
    X0, X1, Y0, Y1 = -2.9, 2.3, -3.6, 3.6; F = []
    pts = [(X0, y) for y in np.linspace(Y0, Y1, 4)] + [(X1, y) for y in np.linspace(Y0, Y1, 4)] + [(x, y) for x in np.linspace(X0, X1, 3)[1:-1] for y in (Y0, Y1)]
    for x, y in pts: P += [section('fp', angle(.05, .006), (x, y, -.1), (x, y, 1.95), galv, (1, 0, 0)), box('fpf', (.26, .26, .16), (x, y, .0), conc, .015, 1)]
    for a, b in (((X0, Y0), (X0, Y1)), ((X1, Y0), (X1, Y1)), ((X0, Y0), (X1, Y0)), ((X0, Y1), (X1, Y1))):
        a3, b3 = Vector((*a, 0)), Vector((*b, 0)); L = (b3 - a3).length; d = (b3 - a3) / L; P += [rod('fr', a3 + V(0, 0, z), b3 + V(0, 0, z), .008, mesh_, 6) for z in (.12, 1.0, 1.85)]; st = .17; h = 1.73; k = -h
        while k < L:
            for e in (0, 1):
                p, q = max(0, k), min(L, k + h); zp, zq = p - k, q - k
                if e: zp, zq = h - zp, h - zq
                if q - p > .02: F.append(sweep('ln', [a3 + d * p + V(0, 0, .12 + zp), a3 + d * q + V(0, 0, .12 + zq)], .0032, mesh_, 3))
            k += st
    return P + F


def text_plate(x, y, z, s): return [box('tp', (.003, .22, .10), (x, y, z), yel, .001, 1), text(s, .06, blk, (x - .002, y, z), (-1, 0, 0), .001, BOLD)]


part('sectioning_post', sectioning_post(), ground=0); anchor('sectioning_post', note='origin on local ground, centre of a 5.2 x 7.2 m compound; place about 9 m from the track')

if __name__ == '__main__':
    if not FAST: bake(32)
    ship('ohe_kit')
    sheet('ohe_kit_1', ['mast', 'cantilever', 'cantilever_b', 'mast_lattice'], (-4.2, 5.6, 4.6), (.4, 1.4, 5.9), {'cantilever_b': (3.0, 0, 0), 'mast_lattice': (3.0, 0, 0)}, ground=GL, lens=32)
    sheet('ohe_kit_3', ['tension_weights', 'mast'], (-1.6, 5.2, 3.0), (.7, 0, 4.0), {}, ground=GL, lens=32)
    sheet('ohe_kit_4', ['sectioning_post'], (-8.5, 5.0, 3.6), (-.2, 0, 1.9), {}, ground=0, lens=35)
    sheet('ohe_kit_6', ['portal_upright', 'portal_end', 'portal_beam', 'drop_arm', 'cantilever'], (-6, 5.5, 5.0), (0, 1.6, 6.6), {'portal_beam': (0, 2.375, 0), 'drop_arm': (0, 2.6, 0), 'cantilever': (0, 2.6, 0)}, ground=GL, lens=32)
