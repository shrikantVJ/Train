"""track_kit: permanent-way parts for Indian broad gauge. Owner: trackkit.

Parts on the track have their origin on the centreline with z = 0 at RAIL TOP. `joint` is for one rail (y = 0 is that rail's
centre). Posts stand on the ground (z = 0) and show their face to a train moving towards +X (face normal -X).
Sources: UIC 60 rail (172 high, 72 head, 150 foot, 16.5 web); RDSO mono-block PSC sleeper 2.75 m; trackside sign handbook
(ircep.gov.in): km post 500 x 700 white, black 150 mm figures; W/L 300 mm letters, 300 mm bands; gradient post 381 x 760.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trackkit_common import *
soft(__file__)

RC, PAD, SEAT = .874, .006, -.178      # rail centre, pad thickness, top of concrete at the rail seat


# ---------- rail profile ----------
def rail_half():
    """Right half of UIC 60 in mm from the crown down to the foot centre."""
    p = [(0, 0), (5, -.04), (10.3, -.18)]
    for a in (5, 8, 11, 13.5): p.append((7.55 + 80 * math.sin(math.radians(a)), -80.13 + 80 * math.cos(math.radians(a))))
    for a in (25, 38, 51, 64, 76, 87): p.append((23.05 + 13 * math.sin(math.radians(a)), -15.0 + 13 * math.cos(math.radians(a))))
    p += [(36.3, -22), (36.9, -34), (36.6, -36), (35, -37.4), (26, -40.7), (17.5, -43.9), (13.2, -46.6), (10.6, -51), (9.2, -58), (8.4, -70), (8.25, -95),
          (8.6, -112), (9.8, -125), (12.4, -134), (17, -140), (24, -143.6), (38, -148.7), (56, -154.3), (73, -159.6), (74.6, -161), (75, -163), (75, -170.6), (74, -172)]
    return p


H = rail_half()
RAIL = [(y / 1000, z / 1000) for y, z in H] + [(-y / 1000, z / 1000) for y, z in H[:0:-1]]
os.makedirs(f'{ROOT}/public/assets', exist_ok=True)
json.dump({'units': 'm', 'about': 'UIC 60 / IR 60 kg rail. Closed outline as [y, z]; z = 0 at rail top, y = 0 at rail centre, starts at the crown and runs down the +y side.',
           'gauge': 1.676, 'railCentre': RC, 'headHalfWidth': .036, 'polishedHalfWidth': .0265, 'points': [[round(y, 5), round(z, 5)] for y, z in RAIL]}, open(f'{ROOT}/public/assets/rail_profile.json', 'w'))
LOWRAIL = [RAIL[i] for i in (0, 4, 8, 11, 14, 16, 18, 20, 23, 26, 29, 31, 33, 34)]; LOWRAIL += [(-y, z) for y, z in LOWRAIL[:0:-1]]

reset(7)
conc = T('concrete_worn', 'sleeper', (.36, .34, .30), (.86, .82, .76), .9)
concw = T('plaster', 'white_post', (.74, .73, .68), (.95, .97, .97), .75)
concg = T('concrete', 'base', (.42, .40, .37), (.95, .92, .88), .9)
iron = T('rust', 'insert', (.115, .066, .042), (.55, .5, .48), .8)
clipm = T('rust', 'clip', (.085, .06, .048), (.42, .42, .44), .62)
rub = T('rubber', 'pad', (.03, .03, .032), (1, 1, 1), .85)
liner = mat('liner_gfn', (.16, .17, .165), .55)
web = T('rust', 'rail_web', (.17, .085, .05), (.72, .66, .62), .85)
head = T('steel_worn', 'rail_head', (.55, .55, .56), (1, 1, 1), .22, 1.)
fish = T('rust', 'fishplate', (.14, .075, .048), (.6, .55, .52), .75)
boltm = T('rust', 'bolt', (.10, .065, .05), (.5, .47, .46), .6)
copper = mat('copper_bond', (.32, .15, .07), .45, 1.)
red = paint('signal_red', (.52, .03, .025)); white = paint('white', (.74, .73, .69)); yel = paint('yellow', (.80, .52, .03)); blk = paint('black', (.022, .022, .024))
galv = T('steel_worn', 'galv', (.42, .43, .44), (.95, .97, 1), .45, .7)
stoneA = T('rock_granite', 'stone_a', (.235, .225, .21), (.80, .77, .73), .92); stoneB = T('rock_granite', 'stone_b', (.15, .148, .145), (.52, .51, .51), .9); stoneC = T('rock_granite', 'stone_c', (.27, .20, .145), (.92, .70, .52), .95)
bed = T('ballast', 'bed', (.10, .092, .082), (.42, .39, .36), .95)


# ---------- sleeper ----------
def loft(rows, material, name='loft'):
    n = len(rows[0]); v = [p for r in rows for p in r]
    f = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)]
    f += [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))[::-1]]
    o = obj(name, v, f, material); recalc(o); return o


def concrete_body():
    """Mono-block body: 250 base, 154 at the top of the rail seat, waist lower in the middle; no underside (never seen)."""
    # y, top z, half width top, half width base, chamfer
    st = [(-1.375, SEAT - .038, .078, .118, .010), (-1.366, SEAT - .026, .083, .123, .013), (-1.33, SEAT - .021, .084, .125, .014), (-1.075, SEAT - .006, .080, .125, .013), (-1.035, SEAT, .077, .125, .008),
          (-.715, SEAT, .077, .125, .008), (-.67, SEAT - .007, .080, .125, .013), (-.42, SEAT - .028, .086, .115, .014), (-.15, SEAT - .033, .088, .110, .014)]
    st += [(-y, *r) for y, *r in st[::-1]]
    rows = []
    for y, z, ht, hb, c in st:
        zb = SEAT - .20; h = [(hb, zb), (hb, zb + .06), (ht + c * .55, z - c), (ht + c * .12, z - c * .28), (ht - c * .7, z)]
        rows.append([(a, y, b) for a, b in h] + [(-a, y, b) for a, b in h[::-1]])
    return loft(rows, conc, 'body')


def clip(cx, cy, s, out):
    """Elastic rail clip Mk III on one side of a rail. s mirrors along X, out = +1 on the +y side of the rail."""
    z = SEAT + .034; k = [(-.052, 0, 0), (-.01, 0, 0), (.040, 0, 0), (.068, .006, .003), (.082, .026, .010), (.074, .047, .017), (.048, .054, .021), (.016, .043, .026), (-.018, .012, .034), (-.047, -.018, .033), (-.057, -.040, .022), (-.044, -.055, .009), (-.016, -.058, .001), (.018, -.056, -.002), (.036, -.055, -.001)]
    return sweep('clip', catmull([(cx + s * a, cy + out * b, z + c) for a, b, c in k], 2), .0103, clipm, 7)


def fastening(ry):
    """Pad, cast inserts, liners and clips for one rail at y = ry."""
    P = [box('pad', (.150, .186, PAD), (0, ry, SEAT + PAD / 2), rub, .0015, 1)]
    P += [box('padrib', (.150, .006, PAD + .003), (0, ry + e * .0935, SEAT + PAD / 2 + .001), rub) for e in (-1, 1)]
    for o in (1, -1):
        cy = ry + o * .121
        # cast shoulder: foot plate on the concrete, block with the clip eye, stop against the rail foot
        P.append(box('ins', (.074, .058, .012), (0, cy, SEAT + .005), iron, .003, 1))
        b = lathe('eye', [(.0118, 0), (.0175, 0), (.0205, .003), (.0205, .057), (.0175, .060), (.0118, .060), (.0118, 0)], iron, 12); aim(b, (-.030, cy, SEAT + .034), (.030, cy, SEAT + .034)); P.append(b)
        P.append(box('neck', (.058, .031, .026), (0, cy, SEAT + .018), iron, .005, 1))
        P.append(box('stop', (.052, .014, .026), (0, ry + o * .087, SEAT + .017), iron, .003, 1)); P.append(box('ledge', (.05, .024, .009), (0, ry + o * .104, SEAT + .022), iron, .002, 1))
        # liner on the sloping rail foot
        P.append(plate('lin', (-.044, ry + o * .058, SEAT + .0265), (.044, ry + o * .058, SEAT + .0265), .038, .005, liner, (0, o * .3, 1), .001)); P.append(box('linv', (.088, .005, .020), (0, ry + o * .0785, SEAT + .014), liner))
        P.append(clip(0, cy, o, o))
    return P


part('sleeper', [concrete_body(), *fastening(RC), *fastening(-RC)], ground=-.20)
anchor('sleeper', railSeatLeft=(0, RC, SEAT + PAD), railSeatRight=(0, -RC, SEAT + PAD), spacing=.6)


# ---------- ballast ----------
def hull(n, seed, sq=(1, .85, .7)):
    """One crushed stone as a unit-size convex hull with n points."""
    rng = np.random.default_rng(seed); p = rng.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p = np.sign(p) * np.abs(p) ** .75; p /= np.linalg.norm(p, axis=1)[:, None] ** .6
    p *= (rng.uniform(.82, 1.1, n)[:, None] * np.array(sq) * rng.uniform(.9, 1.1, 3)) * .5
    bm = bmesh.new(); [bm.verts.new(q) for q in p]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in r['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); v = np.array([x.co for x in bm.verts]); f = np.array([[x.index for x in t.verts] for t in bm.faces]); bm.free(); return v, f


def hero_stone(name, seed, size, m):
    """Closely modelled stone: chipped planes, worn edges, fine pits."""
    v, f = hull(22, seed, (1, .82, .66)); o = obj(name, v * size, f.tolist(), m)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(16), verts=bm.verts, edges=bm.edges)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=size * .022, segments=2, profile=.6, affect='EDGES', clamp_overlap=True); bmesh.ops.triangulate(bm, faces=bm.faces)
    e = [x for x in bm.edges if x.calc_length() > size * .16]; bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces)
    from mathutils import noise
    for x in bm.verts:
        q = x.co / size * 3.1 + Vector((seed, 0, 0)); x.co += x.normal * size * (.035 * noise.noise(q) + .02 * noise.noise(q * 3.3))
    bm.to_mesh(o.data); bm.free(); return setuv(o, .3, True)


for i, (n, sz, m) in enumerate((('ballast_a', .064, stoneA), ('ballast_b', .055, stoneB), ('ballast_c', .048, stoneC), ('ballast_d', .070, stoneA))): part(n, [hero_stone(n, 11 + i * 7, sz, m)], ground=-sz * .32, deg=28)

CREST, FOOT, ZTOP, ZBASE = 1.74, 2.62, -.200, -.75


def heap(y):
    """Ballast surface height: flat crib, small shoulder heap, 1.5:1 slope with a rounded toe."""
    a = np.abs(y); z = ZTOP + .022 * np.exp(-((a - 1.52) / .16) ** 2) - .018 * np.exp(-(a / .5) ** 2)
    t = np.clip((a - CREST) / (FOOT - CREST), 0, 1.2); return np.where(a > CREST, ZTOP + (ZBASE - ZTOP) * (t * .9 + .1 * np.sin(np.clip(t, 0, 1) * math.pi / 2)), z)


def ballast_patch():
    """Periodic dart throwing: stones on a heap, clear of the two sleepers at x = +-0.3, tiling every 1.2 m."""
    rng = np.random.default_rng(5); L = 1.2; shapes = [hull(int(rng.integers(11, 15)), 100 + i, (1, rng.uniform(.75, .95), rng.uniform(.55, .8))) for i in range(40)]
    acc = [([], [], []) for _ in range(3)]; count = 0
    for layer, (pitch, dz, tries) in enumerate(((.050, -.020, 9000), (.043, .001, 26000))):
        pts = np.zeros((0, 3)); cell = {}
        for _ in range(tries):
            x, y = rng.uniform(-L / 2, L / 2), rng.uniform(-FOOT - .05, FOOT + .05); s = rng.uniform(.8, 1.25); r = pitch * s
            if abs(y) < 1.375 + .018 and min(abs(x - .3), abs(x + .3)) < (.094 if layer else .10) + r * .16: continue
            cx, cy = int((x + L / 2) / .06) % 20, int((y + 3) / .06); ok = True
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for (a, b, q) in cell.get(((cx + i) % 20, cy + j), ()):
                        dx = (x - a + L / 2) % L - L / 2
                        if dx * dx + (y - b) ** 2 < ((r + q) * .47) ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: continue
            cell.setdefault((cx, cy), []).append((x, y, r)); v, f = shapes[rng.integers(40)]
            slope = float((heap(y + .02) - heap(y - .02)) / .04); q = Euler((rng.normal(0, .42), rng.normal(0, .42), rng.uniform(0, 6.28))).to_matrix(); base = Matrix.Rotation(math.atan(slope), 3, 'X'); M = np.array(base @ q)
            size = r * rng.uniform(1.12, 1.4); w = (v * size) @ M.T + np.array([x, y, float(heap(np.array(y))) + dz - size * .22 + rng.normal(0, .0045)])
            if layer == 0 and w[:, 2].max() < float(heap(np.array(y))) - .03: continue
            k = 2 if (abs(abs(y) - RC) < .28 and rng.random() < .42) or rng.random() < .10 else (1 if rng.random() < .30 else 0)
            V_, F_, U_ = acc[k]; F_.append(f + sum(len(a) for a in V_)); V_.append(w); U_.append(np.full((len(v), 2), rng.random(2))); count += 1
    out = []
    for (V_, F_, _), m in zip(acc, (stoneA, stoneB, stoneC)): o = obj('stones', np.concatenate(V_), np.concatenate(F_).tolist(), m); setuv(o, .3); out.append(o)
    print('stones', count)
    ys = np.concatenate([np.linspace(-FOOT - .12, -1.4, 9), np.linspace(-1.2, 1.2, 9), np.linspace(1.4, FOOT + .12, 9)]); xs = np.linspace(-.6, .6, 5); v = [(x, y, float(heap(np.array(y))) - .038) for x in xs for y in ys]; n = len(ys)
    out.append(obj('bed', v, [(i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1) for i in range(4) for k in range(n - 1)], bed)); return out


if '--nopatch' not in sys.argv: part('ballast_patch', ballast_patch(), ground=ZBASE - .01, deg=20, weighted=False)
anchor('ballast_patch', sleeperX=[-.3, .3], length=1.2, crestHalfWidth=CREST, toeHalfWidth=FOOT, top=ZTOP, base=ZBASE)


# ---------- rail furniture ----------
def rail_piece(a, b, foot_up=(0, 0, 1), prof=RAIL):
    o = section('rail', prof, a, b, web, foot_up); o.data.materials.append(head)
    for p in o.data.polygons:
        c = p.center
        if len(p.vertices) == 4 and p.normal.dot(Vector(foot_up)) > .55 and (Vector(c) - Vector(a)).dot(Vector(foot_up)) > -.008: p.material_index = 1
    return o


def joint():
    """Four-bolt fishplated joint with gap, end chamfers and a copper track-circuit bond."""
    P = []; g = .004; fp = [(.0092, -.0475), (.0165, -.0455), (.0245, -.0430), (.0290, -.0445), (.0300, -.0500), (.0262, -.0580), (.0225, -.0700), (.0215, -.0950), (.0235, -.1180), (.0310, -.1290), (.0440, -.1360), (.0460, -.1400), (.0445, -.1445), (.0300, -.1415), (.0185, -.1370), (.0120, -.1290), (.0100, -.1180), (.0095, -.0700)]
    for s in (1, -1):
        P.append(section('fp', [(s * y, z) for y, z in fp], (-.305, 0, 0), (.305, 0, 0), fish)); bevel(P[-1], .002, 1, .9)
    for i, x in enumerate((-.232, -.066, .066, .232)):
        s = 1 if i % 2 else -1; P.append(rod('shank', (x, -s * .02, -.09), (x, s * .05, -.09), .0125, boltm, 10)); P.append(bolt((x, s * .0215, -.09), (0, s, 0), boltm, .041, .026, .014)); b = bolt((x, -s * .0215, -.09), (0, -s, 0), boltm, .041, .017, 0, False); P.append(b)
    for s in (-1, 1): P.append(box('end', (.003, .066, .032), (s * (g + .0015), 0, -.0185), web, .001, 1)); P.append(rod('stud', (s * .39, .006, -.085), (s * .39, .022, -.085), .010, copper, 10))
    P.append(box('gap', (g * 2, .060, .150), (0, 0, -.0835), blk))
    for dz in (0, .011): P.append(sweep('bond', catmull([(-.39, .021, -.085 + dz * .4), (-.34, .034, -.10), (-.31, .053, -.128 + dz), (-.15, .058, -.131 + dz), (0, .060, -.136 + dz), (.15, .058, -.131 + dz), (.31, .053, -.128 + dz), (.34, .034, -.10), (.39, .021, -.085 + dz * .4)], 3), .0045, copper, 6))
    return P


part('joint', joint(), ground=-.2)


def check_rail(L=6.0):
    """Pair of check rails as laid through a level crossing: 57 mm flangeway, flared ends, bolted distance blocks."""
    P = []; y0 = .838 - .057 - .0363
    for s in (1, -1):
        rows = [(-L / 2, y0 - .075), (-L / 2 + .45, y0 - .012), (-L / 2 + .75, y0), (0, y0), (L / 2 - .75, y0), (L / 2 - .45, y0 - .012), (L / 2, y0 - .075)]; pf = [(p, q - .004) for p, q in RAIL]; n = len(pf)
        v = [(x, s * y + p, z) for x, y in rows for p, z in pf]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)] + [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))]
        o = obj('cr', v, f, web); recalc(o); o.data.materials.append(head)
        for p in o.data.polygons:
            if len(p.vertices) == 4 and p.normal.z > .55 and p.center.z > -.014: p.material_index = 1
        P.append(o)
        for i in range(6):
            x = -2.25 + i * .9; P.append(box('blk', (.10, .052, .072), (x, s * (y0 + .046), -.094), iron, .008, 2)); P.append(rod('st', (x, s * (y0 - .05), -.092), (x, s * (y0 + .13), -.092), .0125, boltm, 10)); P.append(bolt((x, s * (y0 - .009), -.092), (0, -s, 0), boltm, .041, .026, .016))
            P.append(box('chair', (.17, .30, .014), (x, s * (y0 + .02), -.174), iron, .003, 1)); P += [bolt((x + e * .06, s * (y0 - .105), -.167), (0, 0, 1), boltm, .034, .02, .016) for e in (-1, 1)]
    return P


part('check_rail', check_rail(), ground=-.2); anchor('check_rail', length=6.0, flangeway=.057)


def buffer_stop():
    """Rail-built stop block: bent uprights and rakers of old rail, timber beam, two spring buffers, red lamp. Faces -X."""
    P = []; r = rail_piece
    for s in (1, -1):
        y = s * RC; P.append(r((-.25, y, 0), (3.4, y, 0)))
        P.append(section('up', LOWRAIL, (.0, y, -.16), (.0, y, 1.50), web, (-1, 0, 0))); P.append(section('rk', LOWRAIL, (2.55, y, -.02), (.10, y, 1.20), web, (.45, 0, .89))); P.append(section('rk2', LOWRAIL, (1.45, y, -.02), (.09, y, .62), web, (.4, 0, .9)))
        for (x, z) in ((.10, 1.12), (.09, .56), (2.42, .02), (1.36, .02)):
            for e in (-1, 1): P.append(box('gus', (.30, .012, .22), (x + .06, y + e * .045, z + .04), galv if 0 else fish, .003, 1)); P += [bolt((x + .06 + a, y + e * .051, z + .04 + b), (0, e, 0), boltm, .034, .02, .014) for a in (-.1, .1) for b in (-.07, .07)]
        # buffer: base plate, cylinder, plunger, dished head at IR buffer height 1.105 m and 1.956 m apart
        by = s * .978; a = (-.26, by, 1.105); P.append(box('bp', (.022, .34, .34), (-.268, by, 1.105), blk, .004, 1)); P += [bolt((-.279, by + p, 1.105 + q), (-1, 0, 0), boltm, .034, .018, .012) for p in (-.13, .13) for q in (-.13, .13)]
        P.append(lathe('cyl', [(.135, 0), (.135, .02), (.105, .035), (.105, .24), (.112, .245), (.112, .285), (.10, .29), (.078, .29)], blk, 28, (-.275, by, 1.105), (-1, by, 1.105))); P.append(lathe('pl', [(.075, .25), (.075, .40), (.10, .415)], head, 24, (-.275, by, 1.105), (-1, by, 1.105)))
        P.append(lathe('hd', [(.07, .405), (.20, .425), (.226, .432), (.23, .440), (.226, .450), (.17, .458), (.09, .463), (0, .465)], blk, 36, (-.275, by, 1.105), (-1, by, 1.105)))
        P.append(lathe('tie', [(0, 0), (.028, 0), (.028, 2.0), (0, 2.0)], fish, 10, (1.25, -1, .30), (1.25, 1, .30)) if s > 0 else None)
    # beam: red with white end panels, iron straps and through bolts
    P.append(box('beam', (.20, 1.30, .32), (-.155, 0, 1.105), red, .012, 2)); P += [box('beamw', (.20, .62, .32), (-.155, s * .962, 1.105), white, .012, 2) for s in (1, -1)]
    P.append(box('beam2', (.16, 2.3, .24), (-.135, 0, .52), red, .010, 2))
    for s in (1, -1):
        for y, z, h in ((.66, 1.105, .328), (1.255, 1.105, .328), (RC, .52, .248)): P.append(box('strap', (.212 if h > .3 else .172, .06, h), (-.155 if h > .3 else -.135, s * y, z), blk, .003, 1)); P.append(bolt((-.261 if h > .3 else -.221, s * y, z), (-1, 0, 0), boltm, .04, .022, .014))
    # stop lamp on a bracket
    P += [rod('lp', (-.12, 0, 1.26), (-.12, 0, 1.62), .02, blk, 12), box('lb', (.15, .20, .22), (-.12, 0, 1.72), blk, .012, 2), lathe('hood', [(.080, 0), (.084, 0), (.084, .10), (.080, .10), (.080, 0)], blk, 28, (-.19, 0, 1.72), (-1, 0, 1.72))]
    lampm = mat('EMIT_red_stop', (.30, .01, .01), .15, emit=(1, .03, .02), emit_strength=6)
    return P, lathe('lens', [(.078, 0), (.074, .012), (.05, .022), (0, .028)], lampm, 28, (-.196, 0, 1.72), (-1, 0, 1.72))


b, lens = buffer_stop(); part('buffer_stop', b, [('buffer_lamp', [lens], (-.19, 0, 1.72))], ground=-.2)

# ---------- lineside posts ----------
BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


def slab(w, h, t, z0, m, round_r=.05, bev=.008, arch=0.):
    """Precast slab in the YZ plane with rounded top corners; arch lifts the middle of the top edge."""
    p = [(-w / 2, z0), (w / 2, z0)]
    if arch: p += [(w / 2 * math.cos(a), z0 + h - arch + arch * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    else: p += [(w / 2 - round_r + round_r * math.cos(a), z0 + h - round_r + round_r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)] + [(-w / 2 + round_r - round_r * math.sin(a), z0 + h - round_r + round_r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 6)]
    o = extrude('slab', p, t, m, 'X'); return bevel(o, bev, 2, .7)


FACES = ((-1, 0, 0), (1, 0, 0))
P = [slab(.50, .95, .09, -.25, concw, arch=.16), box('foot', (.26, .66, .30), (0, 0, -.13), concg, .015, 2), slab(.505, .10, .096, .02, blk, .001, .004)]
for f in FACES: P += [text('KM', .085, blk, (f[0] * .046, 0, .585), f, .003, BOLD, space=1.1), plate('rule', (f[0] * .046, -.17, .535), (f[0] * .046, .17, .535), .010, .003, blk, f, 0)]
part('km_post', P, ground=0); anchor('km_post', textFront=(-.047, 0, .33), textBack=(.047, 0, .33), textWidth=.44, textHeight=.16)
for d in '0123456789': part(f'digit_{d}', [text(d, .205, blk, (0, 0, 0), (-1, 0, 0), .003, BOLD)])
anchor('digit_0', note='digits 0-9: 150 mm high, centred, facing -X; turn 180 deg about up for the back face', advance=.114)

# whistle board: 600 mm yellow board, black W/L 300 high class letters, post banded in 300 mm black and white
P = [box('conc', (.36, .36, .34), (0, 0, -.09), concg, .02, 2)]
for i in range(6): P.append(section('post', angle(.075, .006), (.0, .0375, .08 + i * .30), (.0, .0375, .08 + (i + 1) * .30), white if i % 2 == 0 else blk, (1, 0, 0)))
P.append(section('post', angle(.075, .006), (.0, .0375, 1.88), (.0, .0375, 2.42), blk, (1, 0, 0)))
P += [box('bd', (.003, .62, .62), (-.0085, 0, 2.12), yel, .0012, 1), box('bdback', (.002, .61, .61), (-.006, 0, 2.12), galv)]
P += [plate('rim', (-.0105, a, b), (-.0105, c, d), .016, .002, blk, (-1, 0, 0), 0) for a, b, c, d in ((-.29, 1.83, .29, 1.83), (-.29, 2.41, .29, 2.41), (-.29, 1.83, -.29, 2.41), (.29, 1.83, .29, 2.41))]
P.append(text('W/L', .33, blk, (-.010, 0, 2.12), (-1, 0, 0), .002, BOLD, space=.94))
for z in (1.92, 2.32): P += [section('stf', angle(.025, .003), (-.004, .27, z), (-.004, -.27, z), galv, (0, 0, 1))] + [bolt((-.0105, y, z), (-1, 0, 0), galv, .017, .009, .004) for y in (-.24, -.02, .24)]
part('whistle_board', P, ground=0)

# gradient post: precast slab with sloping arms and arrow
P = [slab(.381, .92, .085, -.16, concw, .035), box('foot', (.24, .52, .26), (0, 0, -.11), concg, .015, 2)]
for f in FACES:
    q = f[0] * -1; x = f[0] * .044
    P += [text('200', .17, blk, (x, 0, .28), f, .003, BOLD), text('1 IN', .075, blk, (x, 0, .43), f, .003, BOLD), plate('ar', (x, .12 * q, .53), (x, -.12 * q, .64), .026, .003, blk, f, 0), plate('ah', (x, -.125 * q, .645), (x, -.055 * q, .665), .024, .003, blk, f, 0), plate('ah', (x, -.125 * q, .645), (x, -.095 * q, .575), .024, .003, blk, f, 0)]
part('gradient_post', P, ground=0)

# cable marker: squat pillar with a chamfered cap and lettering
P = [box('m', (.15, .15, .55), (0, 0, .175), concw, .012, 2), box('mc', (.17, .17, .05), (0, 0, .43), paint('marker_red', (.42, .05, .035)), .016, 2)]
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=.105, radius2=.02, depth=.035); o = from_bm('cap', bm, bpy.data.materials['T_painted_metal__marker_red']); o.rotation_euler.z = math.pi / 4; o.location = (0, 0, .47); P.append(o)
for f in FACES: P += [text('S&T', .062, blk, (f[0] * .0755, 0, .33), f, .002, BOLD), text('CABLE', .040, blk, (f[0] * .0755, 0, .265), f, .002, BOLD)]
part('cable_marker', P, ground=0)

if __name__ == '__main__':
    if not FAST: bake(32)
    ship('track_kit')
    sheet('track_kit_1', ['sleeper', 'ballast_patch'] if 'ballast_patch' in PARTS else ['sleeper'], (-.95, .25, .28), (-.05, .92, -.17), {'sleeper': (.3, 0, 0)}, ground=-.66, lens=40)
    sheet('track_kit_2', ['joint', 'ballast_a', 'ballast_b', 'ballast_c', 'ballast_d'], (-.5, .55, .30), (-.02, .06, -.10), {'ballast_a': (.12, .20, -.175), 'ballast_b': (.02, .23, -.18), 'ballast_c': (-.07, .22, -.18), 'ballast_d': (-.18, .20, -.175)}, ground=-.2, lens=40)
    sheet('track_kit_3', ['buffer_stop', 'check_rail'], (-3.6, 2.6, 1.9), (.4, .4, .55), {'check_rail': (4.5, 2.6, 0)}, ground=-.2)
    sheet('track_kit_4', ['km_post', 'whistle_board', 'gradient_post', 'cable_marker'], (-4.4, .6, 1.5), (0, 0, 1.05), {'km_post': (0, 1.1, 0), 'gradient_post': (0, -.75, 0), 'cable_marker': (-.3, -1.3, 0), 'whistle_board': (0, .2, 0)}, lens=45)
    r = rail_piece((-.5, RC, 0), (.5, RC, 0)); sheet('track_kit_5', ['sleeper'], (-.28, 1.30, .16), (0, RC, -.13), ground=-.2, lens=50); bpy.data.objects.remove(r)
