"""signal_kit: lineside signalling for Indian Railways. Owner: trackkit.

All parts stand on their own ground (z = 0) except `axle_counter`, which is track-centred with z = 0 at rail top.
Signals face -X (a train moving towards +X sees them). Lamp nodes and lamp materials are both called EMIT_<aspect>: set the
material's emissive level per signal; lamps off show dark tinted glass. Order from the top: yellow2, green, yellow, red.
`level_crossing_gate`: hinge post at the origin, boom lies along +X over the road at 1 m; open it with boom.rotation.z = +1.45 rad (glTF).
Sources: signal chapter 14 of the Railway Board manual (boom bands 300 mm black/yellow, 600 mm red disc, 0.8 to 1 m above the
road, 80 to 90 deg open); four-aspect order and post banding from general practice, approximate.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trackkit_common import *
soft(__file__)

BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
reset(23)
galv = T('steel_worn', 'galv', (.40, .415, .43), (.96, .98, 1), .48, .65); boltm = T('steel_worn', 'bolt', (.30, .30, .30), (.7, .7, .7), .5, .7)
conc = T('concrete_worn', 'footing', (.42, .40, .36), (.95, .92, .88), .9); rust = T('rust', 'casting', (.12, .07, .048), (.55, .5, .48), .8)
white = paint('sig_white', (.72, .71, .67)); blk = paint('sig_black', (.020, .020, .022), .5); yel = paint('sig_yellow', (.80, .52, .03)); red = paint('sig_red', (.52, .03, .025)); alup = paint('sig_aluminium', (.46, .475, .48), .38); grey = paint('sig_grey', (.30, .33, .34))
hoodi = mat('hood_inner', (.008, .008, .009), .85)
BODY = isec(.152, .152, .0066, .0106)


def lampmat(name, base, col): return mat(f'EMIT_{name}', base, .12, emit=col, emit_strength=8)


LED = dict(red=lampmat('red', (.16, .006, .006), (1, .035, .02)), yellow=lampmat('yellow', (.20, .085, .004), (1, .50, .03)), yellow2=lampmat('yellow2', (.20, .085, .004), (1, .50, .03)), green=lampmat('green', (.004, .12, .07), (.03, 1, .45)))


def lens(at, r, m, face=(-1, 0, 0), rings=5):
    """Domed lens with shallow Fresnel ridges so it catches the sky even when dark."""
    p = [(0, r * .16)]
    for i in range(1, rings + 1):
        t = i / rings; z = r * .16 * (1 - t * t); p += [(r * (t - .5 / rings), r * .16 * (1 - (t - .5 / rings) ** 2) + r * .006), (r * t, z)]
    return lathe('lens', p, m, 40, at, Vector(at) + Vector(face))


def hood(at, r, L, face=(-1, 0, 0), seg=44):
    """Long signal hood: a sheet tube cut away underneath, rolled front edge, dark inside."""
    v, f, n = [], [], 7; at = Vector(at); F = Vector(face); U = V(0, 0, 1); S = U.cross(F)
    for shell, rr in ((0, r), (1, r - .003)):
        for i in range(seg + 1):
            t = math.radians(-215 + 250 * i / seg - 0) + math.radians(180); c, s = math.cos(t), math.sin(t); low = max(0, .35 - s) if s < .35 else 0; Li = L * (1 - .55 * min(1, low / 1.0))
            for k in range(n): v.append(at + S * (c * rr) + U * (s * rr) + F * (Li * k / (n - 1)))
    m = (seg + 1) * n
    for i in range(seg):
        for k in range(n - 1): a = i * n + k; f += [(a, a + n, a + n + 1, a + 1), (m + a, m + a + 1, m + a + n + 1, m + a + n)]
        a = i * n + n - 1; f.append((a, a + n, m + a + n, m + a))
    for i in (0, seg): f += [(i * n + k, i * n + k + 1, m + i * n + k + 1, m + i * n + k)[::1 if i == 0 else -1] for k in range(n - 1)]
    o = obj('hood', v, f, blk, True); o.data.materials.append(hoodi); recalc(o)
    q = seg * (n - 1) * 2 + seg
    for p in o.data.polygons:
        if p.index < q and all(i >= m for i in p.vertices): p.material_index = 1
    return o


def ladder(P, x, y, z0, z1, w=.32, tilt=0.):
    """Steel ladder with flat stiles, round rungs and stand-off stays."""
    f = lambda z: x + tilt * (1 - (z - z0) / (z1 - z0))
    for s in (1, -1): P.append(plate('stile', (f(z0), y + s * w / 2, z0), (f(z1), y + s * w / 2, z1), .045, .009, galv, (0, 1, 0)))
    for i in range(int((z1 - z0) / .29)): z = z0 + .22 + i * .29; P.append(rod('rung', (f(z), y - w / 2, z), (f(z), y + w / 2, z), .010, galv, 8))


def cable(P, pts, r=.014): P.append(sweep('cb', catmull(pts, 5), r, hoodi, 8))


# ---------- four-aspect colour light signal ----------
def signal_4aspect():
    P = [box('ft', (.85, .85, .5), (0, 0, -.13), conc, .03, 2), box('bp', (.36, .36, .020), (0, 0, .13), galv, .003, 1)]
    P += [bolt((a, b, .14), (0, 0, 1), boltm, .036, .022, .030) for a in (-.14, .14) for b in (-.14, .14)] + [plate('gus', (.07 * math.cos(t), .07 * math.sin(t), .21), (.165 * math.cos(t), .165 * math.sin(t), .21), .14, .010, blk, (-math.sin(t), math.cos(t), 0)) for t in (.785, 2.356, 3.927, 5.498)]
    R = .070; ztop = 5.95; zb = .14; n = 15; h = .30
    for i in range(n): P.append(rod('po', (0, 0, zb + i * h), (0, 0, zb + (i + 1) * h), R, white if i % 2 else blk, 28))
    P.append(rod('po', (0, 0, zb + n * h), (0, 0, ztop), R, blk, 28)); P.append(lathe('cap', [(R + .006, 0), (R + .006, .02), (R * .7, .05), (0, .062)], blk, 28, (0, 0, ztop), (0, 0, 9)))
    # head: backboard with rounded ends, four cast units with hinged doors behind
    zs = (3.98 + .0, 4.38, 4.78, 5.18); zs = [z + .28 for z in zs]; bx = -.155; zc = sum(zs) / 4; W, HH = .54, 1.86; r0 = W / 2
    pr = [(r0 * math.cos(t), HH / 2 - r0 + r0 * math.sin(t)) for t in np.linspace(0, math.pi, 21)] + [(r0 * math.cos(t), -HH / 2 + r0 + r0 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 21)]
    bb = extrude('bb', pr, .003, blk, 'X'); bb.location = (bx, 0, zc); P.append(bb); rim = [(bx - .004, a * .985, zc + b * .995) for a, b in pr]; P.append(sweep('rim', rim, .006, white, 6, True))
    L = {}
    for nme, z in zip(('red', 'yellow', 'green', 'yellow2'), zs):
        P += [box('unit', (.17, .33, .36), (bx + .088, 0, z), blk, .018, 3), box('door', (.022, .30, .33), (bx + .184, 0, z), blk, .010, 2), box('latch', (.018, .03, .07), (bx + .200, .12, z), galv, .004, 1)] + [rod('hg', (bx + .190, -.158, z + e * .10 - .025), (bx + .190, -.158, z + e * .10 + .025), .009, blk, 10) for e in (1, -1)]
        P += [lathe('bez', [(.105, 0), (.140, 0), (.140, .014), (.126, .022), (.112, .022), (.105, .014), (.105, 0)], blk, 40, (bx - .002, 0, z), (-9, 0, z)), hood((bx - .012, 0, z), .122, .30)] + [bolt((bx - .012, .131 * math.cos(t), z + .131 * math.sin(t)), (-1, 0, 0), boltm, .010, .005, 0, False) for t in np.linspace(.4, 6.68, 6, endpoint=False)]
        L[nme] = lens((bx - .006, 0, z), .104, LED[nme])
    # brackets from post to head
    for z in (zs[0] - .10, zs[1] + .20, zs[3] + .10): P += [box('br', (.05, .20, .07), (-.045, 0, z), galv, .005, 1), box('br2', (.016, .20, .07), (.076, 0, z), galv, .004, 1)] + [rod('u', (-.05, s * .085, z), (.095, s * .085, z), .008, boltm, 8) for s in (1, -1)] + [bolt((.084, s * .085, z), (1, 0, 0), boltm, .022, .012, .012) for s in (1, -1)]
    # maintainer's ladder, landing and rails behind the head
    ladder(P, .62, 0, .0, 3.72, .32, .50); zf = 3.72
    P += [box('land', (.62, .66, .006), (.42, 0, zf), galv, .001, 1)] + [plate('le', (.11, s * .33, zf), (.73, s * .33, zf), .05, .006, galv, (0, 1, 0)) for s in (1, -1)] + [plate('le2', (x, -.33, zf), (x, .33, zf), .05, .006, galv, (1, 0, 0)) for x in (.11, .73)] + [plate('ls', (.06, s * .28, zf - .5), (.66, s * .28, zf - .02), .04, .008, galv, (0, 1, 0)) for s in (1, -1)]
    P += [rod('gl', (.13 + i * .058, -.32, zf + .006), (.13 + i * .058, .32, zf + .006), .005, galv, 6) for i in range(11)]
    for s in (1, -1): P += [rod('hr', (x, s * .33, zf), (x, s * .33, zf + 1.02), .014, galv, 10) for x in (.12, .72)] + [rod('hr2', (.12, s * .33, zf + z), (.72, s * .33, zf + z), .013, galv, 10) for z in (.52, 1.02)]
    P += [sweep('hoop', [(.72 + .10 * math.sin(t), .33 * math.cos(t), zf + 1.02) for t in np.linspace(0, math.pi, 12)], .013, galv, 8), rod('ref', (.72, .33, zf + .52), (.72, .18, zf + .52), .010, galv, 8)]
    # junction box, flexible conduit, cable up the post
    P += [box('jb', (.16, .30, .40), (.155, 0, 1.10), alup, .012, 2), box('jd', (.014, .28, .38), (.242, 0, 1.10), alup, .006, 2), box('jl', (.02, .02, .06), (.255, .11, 1.10), blk, .003, 1), lathe('pad', [(0, 0), (.018, 0), (.018, .012), (0, .012)], rust, 12, (.262, .11, 1.05), (9, .11, 1.05))]
    cable(P, [(.15, -.08, .92), (.15, -.09, .6), (.11, -.10, .3), (.16, -.14, .13), (.30, -.22, .0)], .020); cable(P, [(.12, .07, 1.28), (.090, .055, 1.6), (.080, .055, 2.6), (.080, .055, 3.6), (.06, .09, 4.1), (.04, .10, zs[0] - .15)], .013); cable(P, [(.06, .12, zs[0]), (.05, .18, zs[0] + .2), (.05, .18, zs[2]), (.05, .13, zs[3])], .010)
    # number plate, A marker (automatic) left to the runtime; plain white plate with a dark rim
    P += [box('np', (.004, .34, .24), (-.082, 0, 3.35), blk, .001, 1), box('np2', (.004, .315, .215), (-.085, 0, 3.35), white, .001, 1), text('S 12', .11, blk, (-.087, 0, 3.35), (-1, 0, 0), .0015, BOLD)] + [bolt((-.087, y, 3.35), (-1, 0, 0), boltm, .014, .007, .003, False) for y in (.142, -.142)] + [box('nb', (.02, .05, .03), (-.074, 0, 3.35), galv)]
    return P, L, zs, bx


P, L, zs, bx = signal_4aspect(); piv = {k: (bx - .006, 0, z) for k, z in zip(('red', 'yellow', 'green', 'yellow2'), zs)}
part('signal_4aspect', P, [(f'EMIT_{k}', [L[k]], piv[k]) for k in L], ground=0)
anchor('signal_4aspect', **{k: v for k, v in piv.items()}, numberPlate=(-.087, 0, 3.35), order='top to bottom yellow2, green, yellow, red')


# ---------- position-light shunt signal ----------
P = [box('ft', (.5, .5, .4), (0, 0, -.08), conc, .02, 2), rod('p', (0, 0, .1), (0, 0, .62), .048, blk, 24), box('bp', (.22, .22, .014), (0, 0, .127), galv, .002, 1)] + [bolt((a, b, .134), (0, 0, 1), boltm, .026, .016, .014) for a in (-.08, .08) for b in (-.08, .08)]
c = [(-.0, .165), (.165, -.115), (-.165, -.115)]; R = .125; pr = []
for (y, z), a0 in zip(((.150, -.105), (0, .155), (-.150, -.105)), (-90, 30, 150)): pr += [(y + R * math.cos(math.radians(a0 + t)), z + R * math.sin(math.radians(a0 + t))) for t in np.linspace(0, 120, 11)]
b = extrude('case', pr, .16, blk, 'X'); bevel(b, .014, 3, .7); b.location = (0, 0, .90); P.append(b); fp = extrude('fp', [(y * .93, z * .93) for y, z in pr], .006, white, 'X'); bevel(fp, .002, 1, .7); fp.location = (-.082, 0, .90); P.append(fp)
shunt = {}
for k, (y, z) in zip(('a', 'b', 'c'), ((-.150, -.105), (.150, -.105), (0, .155))):
    m = lampmat(f'shunt_{k}', (.12, .12, .115), (1, .93, .80)); at = (-.088, y, .90 + z); P += [lathe('bz', [(.060, 0), (.078, 0), (.078, .010), (.066, .016), (.060, .010), (.060, 0)], blk, 32, (-.084, y, .90 + z), (-9, y, .90 + z)), hood(at, .070, .13, seg=32)]; shunt[f'EMIT_shunt_{k}'] = (lens(at, .059, m), at)
P += [box('nk', (.10, .13, .16), (0, 0, .68), blk, .012, 2), box('bk', (.02, .24, .22), (.088, 0, .87), blk, .006, 2), box('bl', (.014, .02, .05), (.10, .09, .87), galv, .003, 1)]; cable(P, [(.06, -.03, .70), (.11, -.05, .5), (.09, -.06, .25), (.17, -.12, .1), (.28, -.2, 0)], .016)
P += [box('snp', (.004, .20, .11), (-.052, 0, .48), white, .001, 1), text('SH 7', .062, blk, (-.0545, 0, .48), (-1, 0, 0), .001, BOLD)]
part('signal_shunt', P, [(n, [o], a) for n, (o, a) in shunt.items()], ground=0); anchor('signal_shunt', note='stop: lamps a and b lit (horizontal); proceed: a and c lit. Lamp pairing approximate')


# ---------- apparatus case ----------
def relay_box():
    """Aluminium-painted location box, 1.22 x 0.62 x 1.85 m, on a brick and concrete plinth. Doors face +X and -X... front is -Y side of the track, turn as needed."""
    P = [box('pl', (1.50, .90, .22), (0, 0, .03), conc, .02, 2), box('br', (1.30, .70, .30), (0, 0, .28), T('brick_red', 'plinth', (.30, .11, .065), (1, 1, 1), .9), .006, 1), box('cp', (1.36, .76, .05), (0, 0, .455), conc, .012, 2)]
    z0, h, w, d = .48, 1.62, 1.22, .60; P += [box('cab', (w, d, h), (0, 0, z0 + h / 2), alup, .010, 2), box('plg', (w - .04, d - .04, .05), (0, 0, z0 + .005), blk, .003, 1)]
    # sheet roof with overhang and drip edge, lifting lugs
    rf = extrude('rf', [(-d / 2 - .07, 0), (d / 2 + .07, 0), (d / 2 + .07, .035), (0, .105), (-d / 2 - .07, .035)], w + .14, alup, 'X'); bevel(rf, .006, 2, .3); rf.location = (0, 0, z0 + h + .004); P.append(rf); P += [lathe('lug', [(.012, 0), (.022, 0), (.022, .012), (.012, .012), (.012, 0)], galv, 16, (s * .5, -.006, z0 + h + .12), (s * .5, 9, z0 + h + .12)) for s in (1, -1)]
    for f in (-1, 1):
        y = f * d / 2
        for s in (-1, 1):
            x = s * .30; P += [box('dr', (.575, .022, h - .12), (x, y + f * .010, z0 + h / 2), alup, .007, 2), box('pan', (.44, .008, h - .62), (x, y + f * .022, z0 + h / 2 - .08), alup, .004, 1)] + [rod('hi', (s * .592, y + f * .018, z), (s * .592, y + f * .018, z + .09), .010, galv, 10) for z in (z0 + .18, z0 + .78, z0 + 1.36)]
            for i in range(8): P.append(box('lv', (.36, .020, .012), (x, y + f * .026, z0 + h - .31 + i * .024), alup, .002, 1, (f * .6, 0, 0)))
        P += [box('hb', (.035, .012, .20), (-.045 * 1, y + f * .027, z0 + .80), galv, .003, 1), rod('hs', (-.045, y + f * .03, z0 + .80), (-.045, y + f * .065, z0 + .80), .010, galv, 10), plate('hl', (-.045, y + f * .062, z0 + .81), (-.045, y + f * .062, z0 + .66), .022, .010, galv, (0, f, 0)), box('hasp', (.09, .010, .03), (.01, y + f * .026, z0 + 1.02), galv, .002, 1), box('pk', (.042, .018, .038), (.01, y + f * .042, z0 + .985), rust, .005, 2), sweep('sh', [(.01 + .013 * math.cos(t), y + f * .042, z0 + 1.004 + .024 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .0032, galv, 6)]
        P += [box('tg', (.22, .003, .12), (-.30, y + f * .028, z0 + 1.10), yel, .001, 1), text('LB 04', .06, blk, (-.30, y + f * .030, z0 + 1.10), (0, f, 0), .001, BOLD)]
    for s in (1, -1): P += [box('sp', (.008, d - .16, h - .3), (s * (w / 2 + .002), 0, z0 + h / 2), alup, .004, 1)]
    for i, x in enumerate((-.40, -.28, -.16)): P += [rod('gp', (x, .36, .46), (x, .36, -.05), .030, blk, 16), sweep('gb', catmull([(x, .30, .60), (x, .345, .56), (x, .36, .46)], 4), .027, blk, 14)]
    P += [plate('ear', (.5, -.33, .60), (.5, -.40, -.02), .03, .005, galv, (1, 0, 0)), bolt((.5, -.335, .56), (0, -1, 0), boltm, .024, .013, .01)]; return P


part('relay_box', relay_box(), ground=0); anchor('relay_box', note='long side along the track, doors on both long sides')


# ---------- level crossing barrier ----------
BL, HZ = 7.5, 1.0


def gate():
    P = [box('ft', (1.05, .95, .4), (-.15, 0, -.07), conc, .03, 2)]
    # housing pedestal with side plates carrying the trunnion, winch and hand crank
    P += [box('ped', (.42, .40, .80), (-.02, 0, .54), grey, .014, 2), box('pdr', (.33, .014, .60), (-.02, -.205, .55), grey, .006, 2), box('pdl', (.03, .02, .08), (.10, -.216, .55), blk, .004, 1), box('ptp', (.46, .44, .03), (-.02, 0, .945), grey, .006, 2), box('pbs', (.52, .50, .03), (-.02, 0, .148), galv, .004, 1)] + [bolt((-.02 + a, b, .162), (0, 0, 1), boltm, .032, .02, .02) for a in (-.22, .22) for b in (-.21, .21)]
    P += [box('chk', (.24, .016, .28), (0, s * .135, HZ + .02), galv, .006, 2) for s in (1, -1)] + [rod('trn', (0, -.20, HZ), (0, .20, HZ), .026, boltm, 18)] + [bolt((0, s * .145, HZ), (0, s, 0), boltm, .055, .03, .02) for s in (1, -1)]
    # winch drum and crank on the far side
    P += [lathe('drum', [(.0, 0), (.13, 0), (.13, .012), (.075, .016), (.075, .10), (.13, .104), (.13, .116), (0, .116)], rust, 28, (-.02, .21, .62), (-.02, 9, .62)), lathe('gear', [(.03, 0)] + [(.095, 0), (.095, .02), (.03, .02)], rust, 28, (-.02, .335, .62), (-.02, 9, .62)), rod('cs', (-.02, .20, .62), (-.02, .43, .62), .014, boltm, 12), plate('ca', (-.02, .425, .62), (.20, .425, .74), .032, .012, galv, (0, 1, 0)), rod('ch', (.20, .425, .74), (.20, .56, .74), .015, red, 14)]
    P += [sweep('wr', [(-.02 - .078 * math.cos(t), .26, .62 + .078 * math.sin(t)) for t in np.linspace(0, 1.2, 5)] + [(-.10, .20, .85), (-.10, .165, .96)], .004, galv, 6)]
    # warning bell, road signal on its own post beside the pedestal: red and yellow lamps face the road (-Y)
    P += [lathe('bell', [(.0, .07), (.03, .066), (.075, .04), (.10, .008), (.104, 0), (.098, 0), (.07, .03), (0, .055)], rust, 28, (-.02, -.10, .965), (-.02, -.10, 9))]
    px = -.42; P += [rod('sp', (px, 0, .10), (px, 0, 2.55), .038, white, 20)] + [rod('spb', (px, 0, .40 + i * .6), (px, 0, .70 + i * .6), .0388, blk, 20) for i in range(3)] + [lathe('spc', [(.044, 0), (.044, .012), (0, .035)], blk, 20, (px, 0, 2.55), (px, 0, 9)), lathe('spf', [(.09, 0), (.09, .02), (.055, .03), (.05, .09), (.038, .10)], blk, 20, (px, 0, .13), (px, 0, 9))]
    # second lift: head box
    P += [box('hd', (.30, .15, .60), (px, -.10, 2.18), blk, .016, 3), box('hdb', (.46, .004, .78), (px, -.045, 2.18), blk, .001, 1), box('hdr', (.44, .003, .76), (px, -.0485, 2.18), yel, .001, 1), box('hdr2', (.40, .003, .72), (px, -.050, 2.18), blk, .001, 1)]
    L = {}
    for k, z, m in (('gate_red', 2.32, lampmat('gate_red', (.16, .006, .006), (1, .035, .02))), ('gate_yellow', 2.04, lampmat('gate_yellow', (.20, .085, .004), (1, .50, .03)))): at = (px, -.178, z); P += [hood((px, -.172, z), .100, .20, (0, -1, 0), 36), lathe('bz', [(.088, 0), (.108, 0), (.108, .010), (.096, .014), (.088, .008), (.088, 0)], blk, 36, (px, -.173, z), (px, -9, z))]; L[f'EMIT_{k}'] = (lens(at, .087, m, (0, -1, 0)), at)
    cable(P, [(-.20, .06, .5), (-.27, .05, .35), (-.34, .03, .30), (-.38, .02, .6), (-.385, .02, 1.4), (-.39, .03, 2.0)], .012)
    return P, L


def boom():
    """Tapered tube in 300 mm black and yellow bands, trussed with stays, hanging rods, red disc at the middle, cast balance weights."""
    P = []; r = lambda x: .062 - .027 * max(0, x) / BL; n = int(BL / .30)
    for i in range(n): a, b = .15 + i * (BL - .15) / n, .15 + (i + 1) * (BL - .15) / n; P.append(rod('bt', (a, 0, HZ), (b, 0, HZ), r(a), yel if i % 2 else blk, 22, r(b)))
    P += [rod('root', (-.95, 0, HZ), (.16, 0, HZ), .066, grey, 22), box('hub', (.24, .20, .19), (0, 0, HZ), grey, .016, 2), lathe('tip', [(.0355, 0), (.0375, .003), (.0375, .03), (.02, .045), (0, .048)], red, 20, (BL - .005, 0, HZ), (99, 0, HZ))]
    for i in range(5): x = -.92 + i * .105; P.append(box('cw', (.094, .30, .38), (x, 0, HZ - .06), rust, .010, 2))
    P += [rod('cwr', (-.99, s * .10, HZ - .15), (-.42, s * .10, HZ - .15), .010, boltm, 8) for s in (1, -1)] + [bolt((-.968, s * .10, HZ - .15), (-1, 0, 0), boltm, .028, .016, .014) for s in (1, -1)]
    # king post and stays
    P += [rod('kp', (1.0, 0, HZ + .04), (1.0, 0, HZ + .42), .016, grey, 12), lathe('kc', [(.02, 0), (.026, .004), (.026, .03), (0, .04)], grey, 12, (1.0, 0, HZ + .41), (1.0, 0, 9))] + [rod('sy', (1.0, 0, HZ + .42), b, .0045, galv, 6) for b in ((-.35, 0, HZ + .07), (4.2, 0, HZ + .05), (6.7, 0, HZ + .04))]
    for x in (4.2, 6.7): P.append(lathe('sc', [(r(x), 0), (r(x) + .008, 0), (r(x) + .008, .03), (r(x), .03)], galv, 18, (x, 0, HZ), (99, 0, HZ)))
    # stop disc with STOP lettering and a reflector rim, both faces
    m = BL / 2
    for f in (-1, 1): P += [lathe('disc', [(0, .0), (.282, 0), (.300, -.002), (.300, -.006)], red, 48, (m, f * .058, HZ), (m, f * 9, HZ)), lathe('drim', [(.268, .0005), (.268, .003), (.290, .003), (.290, .0005)], white, 48, (m, f * .058, HZ), (m, f * 9, HZ)), text('STOP', .165, white, (m, f * .0585, HZ), (0, f, 0), .002, BOLD), box('dbr', (.05, .05, .20), (m, f * .030, HZ), galv, .003, 1)]
    for x in (1.5, 2.6, 4.9, 6.0, 7.1): P += [lathe('rf', [(0, .008), (.030, .006), (.036, .002), (.036, 0)], red, 20, (x, f * (r(x) - .002), HZ), (x, f * 9, HZ)) for f in (-1, 1)]
    # hanging skirt: rods on eyes joined by a light bottom bar
    xs = [.55 + i * .27 for i in range(26) if .55 + i * .27 < BL - .15]
    for x in xs: P += [rod('hr', (x, 0, HZ - r(x) + .004), (x, 0, HZ - .60), .0065, white if int(x * 3.7) % 2 else red, 8)]
    P += [rod('hb', (xs[0] - .03, 0, HZ - .60), (xs[-1] + .03, 0, HZ - .60), .009, white, 8)]; return P


def rest():
    """Boom rest: forked post with a lock."""
    x = BL - .12; P = [box('rf', (.40, .40, .3), (x, 0, -.05), conc, .02, 2), rod('rp', (x, 0, .08), (x, 0, HZ - .12), .034, white, 18), rod('rpb', (x, 0, .30), (x, 0, .60), .0346, blk, 18), box('rb', (.09, .15, .016), (x, 0, HZ - .115), galv, .003, 1)]
    P += [plate('rk', (x, s * .068, HZ - .11), (x, s * .075, HZ + .10), .06, .010, galv, (0, 1, 0)) for s in (1, -1)] + [box('lk', (.07, .05, .10), (x, .11, HZ - .02), blk, .006, 2)]; return P


P, L = gate(); part('level_crossing_gate', P, [('boom', boom(), (0, 0, HZ)), ('gate_rest', rest(), (BL - .12, 0, 0))] + [(n, [o], a) for n, (o, a) in L.items()], ground=0)
anchor('level_crossing_gate', hinge=(0, 0, HZ), boomLength=BL, openRadians=1.45, note='road lamps face glTF +Z (Blender -Y): put the gate with +Z towards the oncoming road user')


# ---------- gate lodge ----------
def gate_lodge():
    """Gateman's cabin 3.6 x 3.0 m with a deep porch on +Y (track side): plastered brick, maroon band, flat RCC roof, barred windows."""
    cream = T('plaster', 'wall', (.70, .56, .33), (.88, .70, .42), .85); maroon = T('plaster', 'dado', (.25, .055, .04), (.34, .085, .06), .8); inner = T('plaster', 'inside', (.55, .60, .52), (.68, .76, .66), .85); roof = T('concrete_worn', 'roof', (.38, .36, .33), (.85, .82, .78), .9); green = paint('lodge_green', (.05, .16, .11), .45); wood = T('wood_varnished', 'bench', (.20, .10, .05), (1, 1, 1), .5); floor = T('concrete', 'floor', (.42, .39, .35), (.8, .74, .68), .7)
    P = []; X, Y, t, zf, zr = 3.6, 3.0, .23, .45, 3.25; y1, y0 = .4, .4 - Y
    P += [box('pl', (X + .24, Y + 1.75, .55), (0, y1 - Y / 2 + .72, .175), floor, .02, 2), box('st1', (1.3, .32, .30), (-.55, y1 + 1.72, .05), floor, .015, 2), box('st0', (1.3, .32, .16), (-.55, y1 + 2.02, -.02), floor, .015, 2)]
    def wall(a, b, openings, face, m_out=True):
        """Wall from a to b (plan), openings as (u0, u1, z0, z1); built from solid piers so reveals are real."""
        a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a).normalized(); L = (b - a).length; nrm = Vector(face); us = sorted({0, L, *[o[0] for o in openings], *[o[1] for o in openings]})
        for u0, u1 in zip(us, us[1:]):
            cut = [(z0, z1) for p, q, z0, z1 in openings if p <= u0 + .001 and q >= u1 - .001]; z = zf
            for z0, z1 in cut + [(zr, zr)]:
                for lo, hi, m in ((z, min(z0, zf + .9), maroon), (max(z, zf + .9), z0, cream)):
                    if hi - lo > .01: o = box('w', ((b - a).length and (u1 - u0), t, hi - lo), (0, 0, 0), m); c = a + d * (u0 + u1) / 2 - nrm * t / 2; o.matrix_world = Matrix.Translation((c.x, c.y, (lo + hi) / 2)) @ Matrix((d, V(0, 0, 1).cross(d), V(0, 0, 1))).transposed().to_4x4(); densify(o, .4); P.append(o)
                z = z1
    dw, win = (.62, 1.52, zf, zf + 2.05), (2.15, 3.15, zf + .92, zf + 2.05)
    wall((-X / 2, y1), (X / 2, y1), [dw, win], (0, 1, 0)); wall((X / 2, y0), (-X / 2, y0), [], (0, -1, 0)); wall((X / 2, y1 - t), (X / 2, y0 + t), [(.75, 1.75, zf + .92, zf + 2.05)], (1, 0, 0)); wall((-X / 2, y0 + t), (-X / 2, y1 - t), [(.75, 1.75, zf + .92, zf + 2.05)], (-1, 0, 0))
    P += [box('bnd', (X + .03, Y + .03, .05), (0, y1 - Y / 2, zf + .90), cream, .008, 1) if 0 else None]
    # inside skin, ceiling, desk, stool, telephone, tube light
    i = .235; P += [box('in', (X - 2 * i, .01, zr - zf), (0, y0 + i, (zr + zf) / 2), inner), box('fl', (X - 2 * i, Y - 2 * i, .01), (0, y1 - Y / 2, zf + .006), floor), box('ce', (X - 2 * i, Y - 2 * i, .01), (0, y1 - Y / 2, zr - .006), inner)]
    P += [box('dsk', (1.3, .55, .04), (.75, y0 + .56, zf + .76), wood, .006, 2)] + [box('dl', (.05, .05, .74), (.75 + a, y0 + .56 + b, zf + .37), wood, .004, 1) for a in (-.6, .6) for b in (-.23, .23)] + [box('tel', (.24, .20, .10), (.55, y0 + .50, zf + .83), blk, .02, 3), box('hs', (.22, .055, .04), (.55, y0 + .49, zf + .905), blk, .015, 2), box('pn', (.55, .12, .42), (1.0, y0 + .31, zf + 1.35), grey, .008, 2)] + [lathe('kn', [(0, .02), (.018, .018), (.022, 0)], red, 14, (.82 + .12 * k, y0 + .372, zf + 1.28), (.82 + .12 * k, 9, zf + 1.28)) for k in range(4)]
    tube_ = mat('EMIT_tube', (.8, .82, .8), .3, emit=(.86, .95, 1), emit_strength=9); E = [rod('tb', (-.55, y0 + i + .055, zr - .45), (.55, y0 + i + .055, zr - .45), .014, tube_, 14), lathe('blb', [(0, 0), (.022, .006), (.034, .028), (.034, .045), (.018, .075), (.014, .10)], tube_, 20, (-.05, y1 + .055 + .06, zf + 2.30), (-.05, y1 + .1155, 9))]
    P += [box('tbf', (1.24, .045, .06), (0, y0 + i + .022, zr - .45), white, .006, 2), rod('bh', (-.05, y1, zf + 2.44), (-.05, y1 + .115, zf + 2.44), .012, blk, 10), lathe('bs', [(.012, 0), (.02, -.01), (.10, -.045), (.11, -.06), (.105, -.06), (.02, -.02)], green, 28, (-.05, y1 + .115, zf + 2.445), (-.05, y1 + .115, 9))]
    # joinery: frames, plank door ajar, barred and shuttered windows
    x0 = -X / 2
    def frame(c, d, w, z0, z1, s=.07, sill=True):
        c = Vector((*c, 0)); d = Vector((*d, 0)); n = V(0, 0, 1).cross(d); out = []
        for a, b in ((c - d * w / 2 + V(0, 0, z0), c - d * w / 2 + V(0, 0, z1)), (c + d * w / 2 + V(0, 0, z0), c + d * w / 2 + V(0, 0, z1)), (c - d * w / 2 + V(0, 0, z1 - s / 2), c + d * w / 2 + V(0, 0, z1 - s / 2))) + (((c - d * w / 2 + V(0, 0, z0 + s / 2), c + d * w / 2 + V(0, 0, z0 + s / 2)),) if sill else ()): out.append(plate('fr', a, b, s, .09, green, n, .004))
        return out
    for c, d in (((x0 + 2.65, y1 - .10), (1, 0)), ((X / 2 - .10, y1 - t - 1.25), (0, 1)), ((-X / 2 + .10, y0 + t + 1.25), (0, 1))):
        P += frame(c, d, .95, zf + .92, zf + 2.05); D3 = Vector((*d, 0)); C3 = Vector((*c, 0)); P += [rod('bar', C3 + D3 * u + V(0, 0, zf + .95), C3 + D3 * u + V(0, 0, zf + 2.0), .007, blk, 8) for u in np.linspace(-.40, .40, 8)] + [plate('bh', C3 - D3 * .45 + V(0, 0, z), C3 + D3 * .45 + V(0, 0, z), .025, .006, blk, (0, 0, 1)) for z in (zf + 1.3, zf + 1.68)]
        n = V(0, 0, 1).cross(D3); n = n if n.dot(C3 - V(0, y1 - Y / 2, 0)) > 0 else -n
        for s in (1, -1):   # open shutters
            hx = C3 + D3 * s * .50 + n * .125; ex = hx + D3 * s * .46 + n * .10; P.append(plate('sht', hx + V(0, 0, zf + 1.485), ex + V(0, 0, zf + 1.485), 1.06, .028, green, (ex - hx).cross(V(0, 0, 1)), .004)); nn = (ex - hx).normalized().cross(V(0, 0, 1)); P += [plate('shl', hx.lerp(ex, .08) + V(0, 0, z) + nn * e * .017, hx.lerp(ex, .92) + V(0, 0, z) + nn * e * .017, .07, .012, green, nn, .003) for z in (zf + 1.05, zf + 1.485, zf + 1.92) for e in (1, -1)]
        P.append(box('chj', (.0, .0, .0) if 0 else ((1.35, .42, .07) if d == (1, 0) else (.42, 1.35, .07)), C3 + n * .30 + V(0, 0, zf + 2.20), roof, .010, 2))
    P += frame((x0 + 1.07, y1 - .10), (1, 0), .86, zf, zf + 2.05, sill=False); hp = V(x0 + .66, y1 - .10, 0); e = hp + V(.80 * math.cos(-1.15), .80 * math.sin(-1.15), 0); nn = (e - hp).normalized().cross(V(0, 0, 1)); P += [plate('dr', hp + V(0, 0, zf + 1.0), e + V(0, 0, zf + 1.0), 1.96, .035, green, nn, .004)] + [plate('drl', hp + V(0, 0, z) + nn * s * .022, e + V(0, 0, z) + nn * s * .022, .11, .012, green, nn, .003) for z in (zf + .2, zf + 1.0, zf + 1.8) for s in (1, -1)]
    # roof slab over room and porch, parapet, rainwater pipe, porch pillars
    P += [densify(box('rf', (X + .7, Y + 2.05, .13), (0, y1 - Y / 2 + .67, zr + .065), roof, .012, 2), .5), box('ds', (X + .72, .03, .17), (0, y1 + 1.70, zr + .06), maroon, .005, 1)] + [box('pp', s_, a, cream, .012, 2) for s_, a in (((X + .1, .12, .28), (0, y0 + .05, zr + .27)), ((X + .1, .12, .28), (0, y1 - .02, zr + .27)), ((.12, Y - .1, .28), (X / 2 - .01, y1 - Y / 2, zr + .27)), ((.12, Y - .1, .28), (-X / 2 + .01, y1 - Y / 2, zr + .27)))]
    for s in (1, -1): P += [densify(box('pc', (.23, .23, zr - zf - .9), (s * (X / 2 - .05), y1 + 1.40, (zr + zf + .9) / 2), cream, .014, 2), .5), box('pcb', (.235, .235, .9), (s * (X / 2 - .05), y1 + 1.40, zf + .45), maroon, .014, 2)]
    P += [rod('rw', (X / 2 + .06, y0 + .20, .02), (X / 2 + .06, y0 + .20, zr + .02), .045, grey, 16)] + [box('rwc', (.10, .13, .03), (X / 2 + .03, y0 + .20, z), galv, .003, 1) for z in (.6, 1.8, 2.9)]
    # board, bench, water pot, fire buckets, flags
    P += [box('nb', (1.15, .03, .40), (.86, y1 + .02, zf + 2.44), yel, .005, 1), box('nbr', (1.19, .022, .44), (.86, y1 + .015, zf + 2.44), blk, .005, 1), text('LC GATE', .15, blk, (.86, y1 + .036, zf + 2.52), (0, 1, 0), .002, BOLD), text('GATE LODGE', .085, blk, (.86, y1 + .036, zf + 2.35), (0, 1, 0), .002, BOLD)]
    P += [box('bn', (1.25, .11, .035), (.86, y1 + .24 + k * .13, zf + .44), wood, .006, 2) for k in range(3)] + [box('bnl', (.05, .36, .42), (.86 + s * .5, y1 + .37, zf + .21), wood, .005, 1) for s in (1, -1)]
    clay = mat('clay', (.32, .115, .055), .8); P += [lathe('mk', [(0, 0), (.07, 0), (.15, .07), (.175, .16), (.15, .25), (.07, .30), (.062, .33), (.085, .355), (.078, .357), (.05, .33)], clay, 36, (-1.45, y1 + .32, zf + .36), (-1.45, y1 + .32, 9)), lathe('ml', [(.095, 0), (.09, .012), (.02, .018), (.018, .04), (0, .045)], alup, 28, (-1.45, y1 + .32, zf + .715), (-1.45, y1 + .32, 9)), box('mst', (.42, .42, .04), (-1.45, y1 + .32, zf + .34), wood, .006, 2)] + [box('msl', (.045, .045, .33), (-1.45 + a, y1 + .32 + b, zf + .165), wood, .004, 1) for a in (-.17, .17) for b in (-.17, .17)]
    for k in range(3): x = X / 2 - .17; y = y1 - .25 - k * .0; P.append(None)
    P += [box('fbs', (.04, .9, .06), (-X / 2 - .02, y0 + .62, zf + 1.6), red, .004, 1)] if 0 else []
    for k in range(2): bx_ = -X / 2 + .34 + k * 0; P.append(None)
    P += [x for k in range(3) for x in (lathe('bk', [(0, 0), (.09, 0), (.135, .235), (.142, .24), (.142, .246), (.130, .244), (.086, .008), (0, .008)], red, 26, (.05 + k * .36 - 1.55 + 3.0 * 0, y0 - .16, .95), (.05 + k * .36 - 1.55, y0 - .16, 9)), sweep('bkh', [(.05 + k * .36 - 1.55 + .138 * math.cos(a), y0 - .16, 1.19 + .13 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .004, galv, 6), rod('bkp', (.05 + k * .36 - 1.55, y0, 1.325), (.05 + k * .36 - 1.55, y0 - .20, 1.325), .009, blk, 8))]
    for k, m in ((0, red), (1, bpy.data.materials['T_painted_metal__lodge_green'])):   # furled hand-signal flags in a wall clip
        x = -.33 + k * .09; P += [rod('fs', (x, y1 + .05, zf + 1.05), (x + .03, y1 + .06, zf + 1.85), .009, wood, 10), lathe('fl', [(.010, 0), (.026, .05), (.030, .2), (.024, .42), (.010, .48)], m, 12, (x + .012, y1 + .054, zf + 1.36), (x + .03, y1 + .06, zf + 1.85))]
    P.append(box('fc', (.20, .03, .04), (-.27, y1 + .02, zf + 1.25), blk, .004, 1))
    return [o for o in P if o], E, (y0, y1, zf, zr, X)


P, E, (y0, y1, zf, zr, X) = gate_lodge()
lamp('AREA', (0, y0 + .32, zr - .47), 26, (.86, .95, 1), 1.1, (0, 0, 0), .05); lamp('POINT', (-.05, y1 + .115, zf + 2.24), 14, (.95, .95, .88), .05)
part('gate_lodge', P, [('lodge_lamps', E, (0, 0, 0))], ground=0); anchor('gate_lodge', note='porch and door face Blender +Y (glTF -Z); lamp light is baked')


# ---------- axle counter ----------
P = []; RC, web = .874, .0083
for k, x in enumerate((-.10, .10)):
    # transmitter outside, receiver inside the rail, each clamped to the web
    P += [box('tx', (.13, .070, .075), (x, RC + .066, -.075), grey, .012, 3), box('txc', (.105, .020, .055), (x, RC + .036, -.080), galv, .005, 1), box('rx', (.13, .050, .060), (x, RC - .062, -.062), yel, .012, 3), box('rxc', (.105, .030, .045), (x, RC - .030, -.078), galv, .005, 1)]
    P += [rod('sk', (x + e * .036, RC - .10, -.084), (x + e * .036, RC + .11, -.084), .007, boltm, 8) for e in (1, -1)] + [bolt((x + e * .036, RC + s * a, -.084), (0, s, 0), boltm, .022, .012, .010) for e in (1, -1) for s, a in ((1, .101), (-1, .087))]
    cable(P, [(x, RC + .10, -.085), (x * 1.1, RC + .17, -.12), (x * .9, RC + .30, -.185), (x * .5 + .0, RC + .70, -.20), (x * .3, RC + 1.05, -.30), (x * .3, RC + 1.22, -.45)], .010); cable(P, [(x, RC - .087, -.066), (x, RC - .13, -.10), (x * .9, RC - .10, -.183), (x * .8, RC + .02, -.187), (x * .7, RC + .2, -.195), (x * .5, RC + .7, -.212), (x * .2, RC + 1.02, -.32), (x * .2, RC + 1.20, -.45)], .010)
yb = RC + 1.32; P += [box('jf', (.50, .42, .20), (0, yb, -.66), conc, .02, 2), rod('jp', (0, yb, -.60), (0, yb, -.22), .042, galv, 20), lathe('mush', [(.0, .0), (.155, 0), (.170, .012), (.172, .10), (.180, .105), (.180, .125), (.170, .13), (.165, .22), (.140, .262), (.085, .285), (0, .292)], yel, 40, (0, yb, -.24), (0, yb, 9)), lathe('clampb', [(.180, .108), (.186, .110), (.186, .121), (.180, .123)], galv, 40, (0, yb, -.24), (0, yb, 9))] + [box('ltc', (.03, .02, .07), (.186 * math.cos(t), yb + .186 * math.sin(t), -.122), galv, .004, 1, (0, 0, t + 1.5708)) for t in (.7, 2.8, 4.9)] + [text('AXC', .07, blk, (-.170, yb, -.185), (-1, 0, 0), .003, BOLD)]
part('axle_counter', P, ground=-.62); anchor('axle_counter', note='left rail (glTF -Z); ballast hides the cables from about -0.2 down')

if __name__ == '__main__':
    if not FAST: bake(32, lit=('gate_lodge',))
    ship('signal_kit')
    sheet('signal_kit_1', ['signal_4aspect', 'signal_shunt', 'relay_box'], (-5.6, 2.2, 3.0), (0, .1, 2.9), {'signal_shunt': (-1.0, 1.7, 0), 'relay_box': (1.5, 2.2, 0)}, lens=32, res=(560, 720))
    sheet('signal_kit_2', ['signal_4aspect'], (-1.7, .9, 4.3), (-.1, 0, 4.75), lens=35)
    sheet('signal_kit_3', ['level_crossing_gate'], (-1.6, -5.6, 1.9), (2.6, 0, 1.0), lens=28)
    sheet('signal_kit_4', ['gate_lodge'], (-4.6, 7.4, 2.4), (0, .4, 1.7), lens=32)
