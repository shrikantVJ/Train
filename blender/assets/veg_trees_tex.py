"""Leaf atlas and bark sets for veg_trees. Models real leaves and twigs in 3D, then renders albedo+alpha and normals (Cycles, ortho).
Writes blender/out/veg_trees_tex/{leaf_a,leaf_n,bark_*_a,bark_*_n}.png and cells.json (atlas rects and real sizes)."""
import sys, json; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
from PIL import Image
TEX = f'{OUT}/veg_trees_tex'; os.makedirs(TEX, exist_ok=True); R = np.random.default_rng(7); ONLY = sys.argv[1] if len(sys.argv) > 1 else 'all'
V, F, C = [], [], []; NV = 0
def add(v, f, c):
    global NV; V.append(np.asarray(v, float)); F.extend([tuple(i + NV for i in q) for q in f]); C.append(np.broadcast_to(np.asarray(c, float), (len(v), 3)).copy()); NV += len(v)
def frame(d, up):
    d = d / np.linalg.norm(d); s = np.cross(d, up); s /= np.linalg.norm(s) + 1e-9; return d, s, np.cross(s, d)
Z = np.array([0, 0, 1.])
def leaf(p, d, L, W, col, up=Z, n=6, shape=(.8, .9), curl=.12, fold=.25, sickle=0., serr=0., rib=1.35, edge=None, brown=0., mid=None):
    """Folded blade: 5 verts across, real midrib crease. shape = (skew, blunt)."""
    d, s, u = frame(np.asarray(d, float), up); v, f, c = [], [], []; col = np.asarray(col, float) * R.uniform(.82, 1.18) * R.uniform(.93, 1.07, 3); edge = col * .9 if edge is None else np.asarray(edge)
    for i in range(n + 1):
        t = i / n; w = W * .5 * max(0, math.sin(math.pi * t ** shape[0])) ** shape[1] * (1 + (serr if i % 2 else -serr)); a = p + d * L * t + s * sickle * L * t * t - u * curl * L * t * t
        for k, q in enumerate((-1, -.5, 0, .5, 1)):
            v.append(a + s * w * q + u * abs(q) * w * fold * 2); b = col * (rib if k == 2 else 1.0 if k in (1, 3) else .92); m = brown * max(0, t - .45) * 1.8 * (1 if k in (0, 4) else .55); c.append(b * (1 - m) + np.array([.30, .17, .07]) * m)
        if i: 
            for k in range(4): j = (i - 1) * 5 + k; f.append((j, j + 1, j + 6, j + 5))
    add(v, f, c)
def stem(pts, r0, r1, col, n=5):
    pts = [np.asarray(p, float) for p in pts]; v, f = [], []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d, s, u = frame(d, Z + 1e-3); r = r0 + (r1 - r0) * i / (len(pts) - 1)
        for k in range(n): a = 2 * math.pi * k / n; v.append(p + (s * math.cos(a) + u * math.sin(a)) * r)
        if i:
            for k in range(n): f.append(((i - 1) * n + k, (i - 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k))
    add(v, f, col)
def rot(d, a, ax=Z): return np.array(Matrix.Rotation(a, 3, Vector(ax)) @ Vector(d))
def arc(p, d, L, n, bend, lift=0.):
    """Curved line in the card plane with a little depth."""
    pts = [np.asarray(p, float)]; d = np.asarray(d, float); dirs = [d]
    for i in range(n): d = rot(d, bend / n); q = pts[-1] + (d + Z * lift * (1 - 2 * i / n)) * L / n; pts.append(q); dirs.append(d)
    return pts, dirs
def lerp(pts, t): x = t * (len(pts) - 1); i = min(int(x), len(pts) - 2); return pts[i] + (pts[i + 1] - pts[i]) * (x - i)
def pinnate(p, d, L, pairs, Ll, Wl, col, ang=1.1, bend=0., lift=.15, t0=.18, terminal=True, stemc=(.16, .15, .06), r=.0012, prof=lambda t: 1, leafkw={}, miss=0.):
    pts, dirs = arc(p, d, L, 6, bend, lift); stem(pts, r * 1.3, r * .6, stemc, 3)
    for i in range(pairs):
        t = t0 + (1 - t0) * (i + .5) / pairs; q = lerp(pts, t); dd = dirs[min(int(t * 6) + 1, 6)]
        for s in (-1, 1):
            if R.random() < miss: continue
            leaf(q + Z * .001, rot(dd, s * (ang - .35 * t) + R.normal(0, .1)) + Z * R.normal(-.05, .15), Ll * prof(t) * R.uniform(.85, 1.1), Wl * prof(t), col, up=Z + np.array([*R.normal(0, .25, 2), 0]), sickle=leafkw.get('sick', 0) * -s, **{k: v for k, v in leafkw.items() if k != 'sick'})
    if terminal: leaf(pts[-1], dirs[-1], Ll * prof(1), Wl * prof(1), col, **{k: v for k, v in leafkw.items() if k != 'sick'})
def bipinnate(p, d, L, pairs, Lp, nl, Ll, Wl, col, bend=0., ang=1.15, dry=0., r=.0016):
    pts, dirs = arc(p, d, L, 6, bend, .12); stem(pts, r * 1.3, r * .5, (.2, .19, .07), 3)
    for i in range(pairs):
        t = .15 + .85 * (i + .5) / pairs; q = lerp(pts, t); dd = dirs[min(int(t * 6) + 1, 6)]
        for s in (-1, 1): 
            c = np.asarray(col) * R.uniform(.85, 1.15); 
            if R.random() < dry: c = np.array([.36, .27, .08]) * R.uniform(.7, 1.1)
            pinnate(q, rot(dd, s * (ang - .5 * t) + R.normal(0, .08)) + Z * R.normal(0, .15), Lp * math.sin(math.pi * (.2 + .7 * t)) ** .7, nl, Ll, Wl, c, ang=1.25, bend=-s * R.uniform(.05, .4), lift=.05, t0=.04, terminal=False, r=.0007, leafkw=dict(n=2, fold=.1, curl=0, shape=(1, .5)))
UP = np.array([0, 1., 0]); O = np.zeros(3)
BR = (.13, .095, .06)   # dry twig wood

# ---- species twigs. Real lengths in metres; each is fitted to its cell and the real height is recorded.
def neem(cluster):
    g = [(.105, .135, .032), (.125, .15, .036), (.085, .115, .03), (.19, .18, .04)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 6, R.normal(0, .35), .1); stem(pts, .005, .0025, BR)
        for i in range(n):
            t = .3 + .7 * (i + .5) / n; s = 1 if i % 2 else -1; pinnate(lerp(pts, t) + Z * R.uniform(-.02, .05), rot(dirs[3], s * R.uniform(.35, 1.35)) + Z * R.uniform(-.1, .4), R.uniform(.2, .3), 6, .075, .021, g[R.choice(4, p=[.36, .34, .22, .08])], bend=-s * R.uniform(.1, .7), leafkw=dict(n=6, sick=.22, serr=.12, shape=(.75, .8), fold=.2), miss=.05)
        pinnate(pts[-1], dirs[-1], .24, 6, .075, .021, g[1], leafkw=dict(n=6, serr=.12, shape=(.75, .8)))
    if not cluster: tw(O, UP, .42, 9)
    else:
        for a, q, L in ((-.62, .12, .4), (.55, .2, .42), (-.15, .3, .42), (.2, .05, .5), (-1.1, .1, .28), (1.05, .12, .3)): tw(UP * q, rot(UP, a), L, 8)
        stem([O, UP * .4], .008, .004, BR)
def tamarind(cluster):
    g = [(.07, .105, .03), (.095, .125, .036), (.055, .085, .027), (.17, .15, .045)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 6, R.normal(0, .5), .1); stem(pts, .0035, .0015, BR)
        for i in range(n): t = .15 + .85 * (i + .5) / n; s = 1 if i % 2 else -1; pinnate(lerp(pts, t) + Z * R.uniform(-.015, .03), rot(dirs[3], s * R.uniform(.5, 1.1)) + Z * R.uniform(-.1, .3), R.uniform(.11, .15), 12, .021, .0085, g[R.choice(4, p=[.36, .32, .26, .06])], ang=1.25, bend=s * R.uniform(-.4, .3), t0=.08, terminal=False, r=.0009, leafkw=dict(n=2, fold=.1, curl=0, shape=(1, .4)))
    if not cluster:
        tw(O, UP, .46, 18); tw(UP * .1, rot(UP, .6), .25, 9); tw(UP * .16, rot(UP, -.65), .26, 9)
    else:
        for a, q, L in ((-.75, .06, .36), (.7, .1, .38), (-.25, .2, .4), (.28, .16, .42), (-1.2, .04, .24), (1.2, .06, .24), (0, .3, .34), (-.5, .3, .25), (.5, .32, .24)): tw(UP * q, rot(UP, a), L, 14)
        stem([O, UP * .4], .006, .003, BR)
BAN = dict(n=8, shape=(.72, .55), fold=.16, curl=.15, rib=1.9)
def banyan(cluster):
    g = [(.075, .12, .035), (.1, .145, .04), (.06, .095, .032), (.19, .18, .05)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 5, R.normal(0, .4), .1); stem(pts, .007, .004, (.2, .17, .12))
        for i in range(n):
            t = .2 + .8 * (i + .5) / n; s = 1 if i % 2 else -1; dd = rot(dirs[3], s * R.uniform(.3, 1.3)); q = lerp(pts, t) + Z * .02 * i / n; stem([q, q + dd * .035], .002, .002, (.2, .2, .08), 3); leaf(q + dd * .035, dd + Z * R.uniform(-.2, .5), R.uniform(.13, .19), R.uniform(.075, .105), g[R.choice(4, p=[.41, .33, .245, .015])], up=Z + np.array([*R.normal(0, .35, 2), 0]), **BAN)
        for _ in range(3): q = lerp(pts, R.uniform(.4, 1)); add(*ball(q + Z * .03 + UP * .01, .011), (.32, .09, .04))
    if not cluster: tw(O, UP, .5, 14); tw(UP * .15, rot(UP, .7), .28, 8); tw(UP * .1, rot(UP, -.7), .3, 8)
    else:
        for a, q, L in ((-.8, .1, .4), (.8, .1, .42), (-.3, .25, .45), (.3, .2, .5), (-1.3, .1, .25), (1.3, .1, .27), (0, .45, .4)): tw(UP * q, rot(UP, a), L, 12)
        stem([O, UP * .5], .014, .006, (.2, .17, .12))
def ball(p, r): 
    v = [p + r * np.array(x) for x in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.6, .6, .5), (-.6, .6, .5), (.6, -.6, .5), (-.6, -.6, .5))]
    return v, [(4, 6, 7), (4, 8, 6), (4, 9, 8), (4, 7, 9), (0, 6, 8), (1, 9, 7), (2, 7, 6), (3, 8, 9)]
def prosopis(cluster):
    g = [(.125, .145, .055), (.15, .16, .06), (.1, .12, .05), (.24, .2, .08)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 8, R.normal(0, .6), .1); stem(pts, .004, .0018, (.17, .11, .07))
        for i in range(n):
            t = .1 + .9 * (i + .5) / n; q = lerp(pts, t)
            for s in (-1, 1): 
                leaf(q, rot(dirs[4], s * 1.0), .026, .004, (.42, .34, .2), n=2, shape=(.35, .8), fold=0)     # paired axillary thorns
                if R.random() < .72:
                    dd = rot(dirs[4], s * R.uniform(.5, 1.3)); m = q + dd * .03; stem([q, m], .0009, .0008, (.2, .19, .08), 3)
                    for k in (-1, 1): pinnate(m, rot(dd, k * R.uniform(.25, .55)), R.uniform(.09, .13), 15, .015, .0044, g[R.choice(4, p=[.4, .3, .22, .08])], ang=1.3, bend=k * R.uniform(-.2, .5), t0=.05, terminal=False, r=.0008, leafkw=dict(n=1, fold=0, curl=0, shape=(.6, .3)) if 0 else dict(n=2, fold=0, curl=0, shape=(1, .4)))
    if not cluster: tw(O, UP, .5, 12); tw(UP * .15, rot(UP, .6), .3, 7); tw(UP * .2, rot(UP, -.6), .28, 7)
    else:
        for a, q, L in ((-.8, .05, .45), (.75, .1, .45), (-.3, .2, .5), (.3, .15, .5), (0, .3, .45), (-1.2, .05, .3), (1.2, .05, .3)): tw(UP * q, rot(UP, a), L, 13)
        stem([O, UP * .4], .007, .003, (.17, .11, .07))
TK = dict(n=9, shape=(.74, .62), fold=.13, curl=.2, rib=1.7)
def teak_leaf(p, d, L, dry, up=Z):
    c = np.array([.12, .148, .04]) * (1 - dry) + np.array([.25, .165, .062]) * dry; leaf(p, d, L, L * .58, c, up=up, brown=.15 + .65 * dry, **TK)
    dd, s, u = frame(np.asarray(d, float), up)   # raised lateral veins
    for i in range(7):
        t = .14 + .1 * i; w = L * .29 * math.sin(math.pi * t ** .74) ** .62
        for k in (-1, 1): a = p + dd * L * t - u * .2 * L * t * t + u * .002; b = a + (s * k * .86 + dd * .42) * w + u * (.13 * 2 * w * .86 + .002); stem([a, b], .0022, .0008, c * 1.45, 3)
def teak(cluster):
    if not cluster:
        stem([O, UP * .5], .009, .006, (.2, .16, .11))
        for i, (q, a, L, dr) in enumerate(((.15, 1.35, .34, .85), (.15, -1.3, .36, .35), (.33, .8, .38, .15), (.33, -.8, .36, .45), (.48, .25, .4, .0), (.48, -.35, .33, .2))): teak_leaf(UP * q + Z * .02 * i, rot(UP, a) + Z * R.uniform(-.1, .25), L, dr, Z + np.array([*R.normal(0, .3, 2), 0]))
    else:
        stem([O, UP * .7], .012, .006, (.2, .16, .11))
        for i in range(16): t = .1 + .62 * i / 15; a = (1 if i % 2 else -1) * R.uniform(.2, 1.5) * (1.1 - .6 * i / 15); teak_leaf(UP * t + Z * .015 * i, rot(UP, a) + Z * R.uniform(-.15, .3), R.uniform(.28, .4), R.choice([0, .1, .15, .35, .8]), Z + np.array([*R.normal(0, .35, 2), 0]))
def euc(cluster):
    g = [(.12, .145, .065), (.14, .165, .075), (.1, .12, .058), (.2, .17, .075)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 6, R.normal(0, .5), .1); stem(pts, .0035, .0015, (.27, .15, .08))
        for i in range(n):
            t = .1 + .9 * (i + .5) / n; s = 1 if i % 2 else -1; dd = rot(dirs[min(6, int(t * 6))], s * R.uniform(.1, .75)); q = lerp(pts, t); stem([q, q + dd * .018], .001, .0009, (.3, .2, .08), 3)
            leaf(q + dd * .018 + Z * R.uniform(-.01, .04), dd + Z * R.uniform(-.2, .2), R.uniform(.13, .2), R.uniform(.018, .026), g[R.choice(4, p=[.36, .34, .22, .08])], up=rot(Z, R.normal(0, .8), dd), n=7, shape=(.7, 1.05), sickle=s * R.uniform(-.05, .25), fold=.12, rib=1.4)
    if not cluster: tw(O, UP, .5, 18); tw(UP * .1, rot(UP, .5), .36, 12); tw(UP * .15, rot(UP, -.45), .36, 12)
    else:
        for a, q, L in ((-.65, .05, .5), (.62, .08, .5), (-.25, .15, .6), (.28, .2, .55), (0, .35, .5), (-.95, .02, .32), (.95, .02, .34), (.1, .05, .4)): tw(UP * q, rot(UP, a), L, 19)
        stem([O, UP * .4], .006, .003, (.27, .15, .08))
def bamboo(cluster):
    g = [(.17, .19, .055), (.2, .21, .06), (.13, .16, .048), (.36, .29, .1)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 6, R.normal(0, .5), .1); stem(pts, .0028, .0012, (.28, .25, .1))
        for i in range(n):
            t = .15 + .85 * (i + .5) / n; s = 1 if i % 2 else -1; dd = rot(dirs[min(6, int(t * 6))], s * R.uniform(.25, .9)); leaf(lerp(pts, t) + Z * R.uniform(-.01, .03), dd + Z * R.uniform(-.2, .3), R.uniform(.11, .18), R.uniform(.013, .02), g[R.choice(4, p=[.34, .3, .2, .16])], up=rot(Z, R.normal(0, .6), dd), n=6, shape=(.5, .85), fold=.12, curl=.25, brown=.25)
    if not cluster:
        stem([O, UP * .55], .004, .002, (.3, .27, .11))
        for a, q, L in ((0, .4, .26), (.6, .1, .26), (-.6, .16, .28), (.5, .3, .24), (-.5, .36, .22)): tw(UP * q, rot(UP, a), L, 9)
    else:
        stem([O, UP * .6], .006, .003, (.3, .27, .11))
        for i in range(17): tw(UP * (.03 + .55 * i / 16), rot(UP, (1 if i % 2 else -1) * R.uniform(.1, 1.2) * (1.1 - .6 * i / 16)), R.uniform(.22, .34), 10)
def gulm(cluster):
    g = (.135, .165, .045)
    if not cluster:
        stem([O, UP * .12], .009, .007, (.25, .21, .15))
        for i, a in enumerate((-1.35, 1.3, -.8, .85, -.35, .38, 0)): bipinnate(UP * (.04 + .015 * i) + Z * .01 * i, rot(UP, a) + Z * .1, R.uniform(.38, .5), 13, .085, 13, .0095, .0042, np.array(g) * R.uniform(.8, 1.15), bend=-a * .25, dry=.05 + .25 * (i < 2))
    else:
        stem([O, UP * .3], .014, .008, (.25, .21, .15))
        for i in range(15): a = (1 if i % 2 else -1) * R.uniform(.05, 1.5) * (1.1 - .5 * i / 14); bipinnate(UP * (.02 + .3 * i / 14) + Z * .012 * i, rot(UP, a) + Z * R.uniform(-.1, .2), R.uniform(.38, .52), 12, .09, 11, .012, .0055, np.array(g) * R.uniform(.72, 1.18), bend=-a * .3, dry=.12)
def pine(cluster):
    g = [(.095, .125, .04), (.12, .15, .045), (.075, .1, .034), (.24, .17, .07)]
    def tuft(p, d, L, n, ln):
        pts, dirs = arc(p, d, L, 5, R.normal(0, .3), .05); stem(pts, .008, .005, (.2, .12, .07))
        for i in range(n):
            t = i / n; q = lerp(pts, t ** .6); a = R.normal(0, .55) * (1.35 - .6 * t); dd = rot(dirs[min(5, int(t * 5))], a) + Z * R.uniform(-.35, .7); dd /= np.linalg.norm(dd); l = ln * R.uniform(.75, 1.1); c = np.array(g[R.choice(4, p=[.36, .33, .25, .06])]); m = q + dd * l * .55; e = m + (dd - UP * R.uniform(0, .45)) * l * .45; stem([q, m, e], .0011, .0005, c * R.uniform(.85, 1.2), 3)
    if not cluster: tuft(O, UP, .35, 330, .22)
    else:
        stem([O, UP * .5], .012, .006, (.2, .12, .07))
        for a, q in ((-.9, .05), (.9, .1), (-.45, .25), (.5, .28), (0, .4)): tuft(UP * q, rot(UP, a), .3, 260, .22)
def single(k):
    if k == 'neem': pinnate(O, UP, .28, 7, .075, .022, (.115, .145, .034), leafkw=dict(n=8, sick=.22, serr=.12, shape=(.75, .8), fold=.2))
    if k == 'tamarind': pinnate(O, UP, .14, 14, .021, .0085, (.085, .115, .033), ang=1.25, t0=.08, terminal=False, r=.0009, leafkw=dict(n=3, fold=.1, curl=0, shape=(1, .4)))
    if k == 'banyan': stem([O, UP * .035], .002, .002, (.22, .22, .08)); leaf(UP * .035, UP, .17, .1, (.09, .13, .038), **BAN); [stem([UP * (.035 + .17 * t) + Z * .003, UP * (.035 + .17 * t + .02) + np.array([s * .04 * math.sin(math.pi * t ** .7), 0, .006])], .0007, .0003, (.17, .2, .07), 3) for t in (.15, .27, .39, .51, .63, .75) for s in (-1, 1)]
    if k == 'prosopis': 
        for s in (-1, 1): pinnate(O, rot(UP, s * .3), .12, 16, .014, .004, (.13, .15, .056), ang=1.3, bend=s * .2, t0=.05, terminal=False, r=.0008, leafkw=dict(n=2, fold=0, curl=0, shape=(1, .4)))
    if k == 'teak': teak_leaf(O, UP, .4, .3)
    if k == 'eucalyptus': stem([O, UP * .018], .001, .001, (.3, .2, .08), 3); leaf(UP * .018, UP, .18, .024, (.13, .155, .07), n=9, shape=(.7, 1.05), sickle=.15, fold=.12, rib=1.4)
    if k == 'bamboo':
        stem([O, UP * .12], .0015, .001, (.3, .26, .1))
        for a, q in ((-.7, .02), (.6, .05), (-.4, .08), (.35, .1), (0, .12)): leaf(UP * q, rot(UP, a), .15, .018, (.18, .195, .056), n=7, shape=(.5, .85), brown=.3)
    if k == 'gulmohar': bipinnate(O, UP, .48, 16, .09, 15, .0095, .0042, (.135, .165, .045), dry=.06)
    if k == 'pine': 
        for i in range(70): a = R.normal(0, .3); d = rot(UP, a) + Z * R.uniform(-.3, .3); stem([O, d * .12, d * .22 - UP * abs(a) * .05], .0011, .0005, np.array((.105, .135, .042)) * R.uniform(.8, 1.2), 3)
    if k == 'panicle':   # teak: dry branching flower/fruit head
        def br(p, d, L, lv):
            q = p + d * L; stem([p, q], .0028 * (lv + 1) * .6, .002 * (lv + .6) * .6, (.26, .19, .11), 3)
            if lv == 0: 
                for _ in range(4): add(*ball(q + R.normal(0, .009, 3), R.uniform(.005, .009)), np.array((.33, .25, .14)) * R.uniform(.7, 1.2)); 
                return
            br(q, d, L * .7, lv - 1); [br(p + d * L * f, rot(d, s * .85) + Z * R.uniform(-.3, .3), L * .62, lv - 1) for s in (-1, 1) for f in (.55, 1)]
        br(O, UP, .16, 3)
    if k == 'tam_pod':
        for a, x in ((-.12, -.02), (.1, .015), (.02, 0)): pts, _ = arc(np.array([x, 0, 0]), rot(UP, a), .13, 9, a * 4, 0); [add(*ball(p, .0095 * (1 + .25 * (i % 2))), np.array((.2, .12, .065)) * R.uniform(.8, 1.15)) for i, p in enumerate([lerp(pts, t) for t in np.linspace(.12, 1, 17)])]; stem(pts, .006, .008, (.19, .115, .06), 6); stem([UP * -.004, pts[0]], .001, .001, BR, 3)
    if k == 'gul_pod':
        for a, x in ((-.1, -.02), (.12, .03)): leaf(np.array([x, 0, .01 * (x > 0)]), rot(UP, a), .48, .05, (.055, .034, .022), n=14, shape=(.55, .3), fold=.1, curl=.02, sickle=-a, rib=1.5, serr=.03)

SPEC = [('neem', neem), ('tamarind', tamarind), ('banyan', banyan), ('prosopis', prosopis), ('teak', teak), ('eucalyptus', euc), ('bamboo', bamboo), ('gulmohar', gulm), ('pine', pine)]
CW, CH = .8, 1.; cells = {}
def place(name, fn, x, y, w, h):
    """Fit what fn builds into the atlas rect (x, y from top-left, units of 1 = 512 px)."""
    a, na = len(V), NV; fn(); P = np.concatenate(V[a:]); lo, hi = P.min(0), P.max(0); m = .012; s = min((w - 2 * m) / (2 * max(-lo[0], hi[0])), (h - 2 * m) / (hi[1] - lo[1])); ox = x + w / 2; oy = 4 - (y + h) + m
    for k in range(a, len(V)): V[k] = (V[k] - [0, lo[1], 0]) * s + [ox, oy, 0]
    uw = min(w, 2 * max(-lo[0], hi[0]) * s + .02); uh = min(h, (hi[1] - lo[1]) * s + .02)
    cells[name] = dict(u0=(ox - uw / 2) / 4, u1=(ox + uw / 2) / 4, v0=(oy - .01) / 4, v1=(oy - .01 + uh) / 4, w=uw / s, h=uh / s)   # Blender UV (v up); w, h real metres
if ONLY in ('all', 'leaf'):
    s = reset(7); k = 0
    for n, fn in SPEC:
        for c in (0, 1): place(f'{n}{"AB"[c]}', lambda: fn(c), (k % 5) * CW, (k // 5) * CH, CW, CH); k += 1
    for i, n in enumerate([x[0] for x in SPEC] + ['panicle', 'tam_pod', 'gul_pod']): c = 18 + i // 6; j = i % 6; place(f'{n}L', lambda: single(n), (c % 5) * CW + (j % 3) * CW / 3, 3 + (j // 3) * .5, CW / 3, .5)
    vv = np.concatenate(V); cc = np.concatenate(C); o = obj('atlas', vv, F); me = o.data; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(cc, 0, 1), np.ones(len(cc))].astype(np.float32).ravel()); print('atlas tris', tris([o])); me.shade_smooth()
    m = bpy.data.materials.new('A'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); at = N('ShaderNodeAttribute'); at.attribute_name = 'Col'; ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .06; ao.samples = 8
    noi = N('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 60; g = N('ShaderNodeNewGeometry'); mr = N('ShaderNodeMapRange'); mr.inputs[3].default_value = .85; mr.inputs[4].default_value = 1.15; L(noi.outputs[0], mr.inputs[0]); L(g.outputs['Position'], noi.inputs['Vector'])
    mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; L(at.outputs['Color'], mx.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ar = N('ShaderNodeMapRange'); ar.inputs[3].default_value = .42; L(ao.outputs['AO'], ar.inputs[0]); L(ar.outputs[0], mu.inputs[0]); L(mr.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs['Scale']); L(mx.outputs[0], em.inputs[0]); me.materials.append(m)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 4; co = link(bpy.data.objects.new('c', cam)); co.location = (2, 2, 5); s.camera = co; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 2048; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.2; world((0, 0, 0), 0); s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'
    s.view_settings.view_transform = 'Standard'; s.render.filepath = f'{TEX}/leaf_raw.png'; bpy.ops.render.render(write_still=True)
    # normals: camera looks down -Z so world normal is tangent-space normal
    vm = N('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (.5, .5, .5); vm.inputs[2].default_value = (.5, .5, .5); L(g.outputs['Normal'], vm.inputs[0]); L(vm.outputs[0], em.inputs[0]); s.view_settings.view_transform = 'Raw'; s.cycles.samples = 12; s.render.filepath = f'{TEX}/leafn_raw.png'; bpy.ops.render.render(write_still=True)
    def bleed(im, it=24):
        """Push edge colours outward under the transparent area so mipmaps do not get dark halos."""
        a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3:]; rgb = a[..., :3]; w = (al > .5).astype(np.float32); c = rgb * w
        for _ in range(it):
            cs = c.copy(); ws = w.copy()
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): cs += np.roll(c, d, ax); ws += np.roll(w, d, ax)
            n = w == 0; f = ws > 0; c = np.where(n & f, cs / np.maximum(ws, 1), c); w = np.where(n & f, 1, w)
        mean = (rgb * al).sum((0, 1)) / al.sum(); c = np.where(w == 0, mean, c); return np.concatenate([c, al], 2)
    A = bleed(Image.open(f'{TEX}/leaf_raw.png').convert('RGBA')); lin = A[..., :3] ** 2.2; g = lin.mean(2, keepdims=True); lin = (lin * .84 + g * .16) * .86 + np.array([.19, .155, .105]) * .11; A[..., :3] = lin ** (1 / 2.2)   # December dust
    Image.fromarray((A * 255 + .5).astype(np.uint8), 'RGBA').save(f'{TEX}/leaf_a.png')
    n = Image.open(f'{TEX}/leafn_raw.png').convert('RGBA'); n = bleed(n, 8); n[..., :3] = np.where(n[..., 3:] > .5, n[..., :3], [.5, .5, 1]); Image.fromarray((n[..., :3] * 255 + .5).astype(np.uint8), 'RGB').resize((1024, 1024), Image.LANCZOS).save(f'{TEX}/leaf_n.png')
    json.dump(cells, open(f'{TEX}/cells.json', 'w'), indent=0); [print(k, round(c['w'], 2), round(c['h'], 2)) for k, c in cells.items()]

# ---- bark: tiling height fields to albedo + normal
def noise(n, fx, fy, seed, oct=4, gain=.5):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0; yy, xx = np.mgrid[0:n, 0:n] / n
    for _ in range(oct):
        g = r.random((fy, fx)); x = xx * fx; y = yy * fy; i = x.astype(int); j = y.astype(int); a = x - i; b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); G = lambda jj, ii: g[jj % fy, ii % fx]
        out += amp * ((G(j, i) * (1 - a) + G(j, i + 1) * a) * (1 - b) + (G(j + 1, i) * (1 - a) + G(j + 1, i + 1) * a) * b); tot += amp; amp *= gain; fx *= 2; fy *= 2
    return out / tot
def cellular(n, fx, fy, seed, wx=0., wy=0.):
    """Tiling Worley: returns F1, F2-F1, id."""
    r = np.random.default_rng(seed); px = (np.arange(fx)[None] + r.uniform(.1, .9, (fy, fx))); py = (np.arange(fy)[:, None] + r.uniform(.1, .9, (fy, fx))); yy, xx = np.mgrid[0:n, 0:n] / n; x = (xx + wx) * fx; y = (yy + wy) * fy; f1 = np.full((n, n), 9.); f2 = f1.copy(); idd = np.zeros((n, n)); rid = r.random((fy, fx))
    ci = np.floor(x).astype(int); cj = np.floor(y).astype(int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            i = ci + di; j = cj + dj; d = np.hypot(px[j % fy, i % fx] + (i - i % fx) - x, py[j % fy, i % fx] + (j - j % fy) - y); c = d < f1; f2 = np.where(c, f1, np.minimum(f2, d)); idd = np.where(c, rid[j % fy, i % fx], idd); f1 = np.where(c, d, f1)
    return f1, f2 - f1, idd
def save(name, h, col, strength):
    n = h.shape[0]; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength * n / 512; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength * n / 512; N = np.dstack([-dx, dy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).astype(np.uint8)).save(f'{TEX}/bark_{name}_n.png'); Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'{TEX}/bark_{name}_a.png')
mixc = lambda a, b, t: np.asarray(a)[None, None] * (1 - t[..., None]) + np.asarray(b)[None, None] * t[..., None]
if ONLY in ('all', 'bark'):
    n = 512; sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    rg = lambda fx, fy, sd, o=3: np.abs(2 * noise(n, fx, fy, sd, o) - 1)      # meandering vertical furrows are the zero lines of stretched noise
    f1 = sm(rg(9, 2, 1), .0, .22); f2 = sm(rg(17, 5, 2), .0, .2); cr = sm(rg(7, 12, 3), .0, .09); fine = noise(n, 40, 14, 4, 3); big = noise(n, 3, 3, 5); pl = noise(n, 12, 6, 6, 2)
    h = f1 * .62 + f2 * .3 + cr * .1 + fine * .22 + pl * .12; save('fissure', h, mixc((.05, .038, .029), (.285, .237, .183), np.clip(h * .95 - .22 + (fine - .5) * .35, 0, 1)) * (.78 + .44 * big[..., None]), 7)          # neem, tamarind, prosopis, teak (tinted)
    f = noise(n, 6, 20, 11); sp = noise(n, 40, 40, 12, 2); lent = sm(noise(n, 24, 48, 13, 2), .68, .8); ring = noise(n, 2, 26, 14, 3); h = f * .4 + ring * .3 + lent * .5 + sp * .1; lich = sm(noise(n, 5, 5, 15), .52, .66)
    save('smooth', h, mixc((.17, .14, .11), (.35, .31, .25), np.clip(f * .8 + ring * .5 - .15, 0, 1)) * (1 - .35 * lent[..., None]) * (1 - .15 * lich[..., None]) + lich[..., None] * np.array([.05, .055, .045]), 4)      # banyan, gulmohar
    w = (noise(n, 3, 2, 21) - .5) * .25; pat = noise(n, 5, 2, 22, 4) + w; a = sm(pat, .48, .5); b = sm(noise(n, 6, 2, 23, 4), .6, .62); st = noise(n, 48, 4, 24, 3); h = a * .5 + b * .4 + st * .1; c = mixc((.50, .44, .35), (.36, .31, .245), a); c = c * (1 - b[..., None]) + np.array([.30, .185, .115]) * b[..., None]; save('peel', h, c * (.8 + .4 * st[..., None]), 5)     # eucalyptus
    w = (noise(n, 5, 5, 31) - .5) * .08; w = w + (noise(n, 26, 26, 34, 3) - .5) * .05; f1, e, i = cellular(n, 7, 3, 32, w, w); q = noise(n, 14, 22, 33); fl = np.floor(q * 7) / 7; h = sm(e, .02, .3) * .8 + fl * .45; save('plate', h, mixc((.05, .034, .026), (.33, .2, .13), np.clip(sm(e, .02, .3) * (.4 + i * .3) + (fl - .45) * .9, 0, 1)), 7)       # chir pine
    yy = np.mgrid[0:n, 0:n][0] / n; st = noise(n, 60, 2, 41, 3); bl = noise(n, 4, 3, 42); d = np.abs(((yy + .5) % 1) - .5); node = np.exp(-(d / .012) ** 2); ringb = np.exp(-(d / .05) ** 2); h = node * 1.2 + st * .06; c = mixc((.19, .2, .06), (.38, .31, .12), np.clip(bl * 1.3 - .2 + (st - .5) * .3, 0, 1)); c = c * (1 - .55 * node[..., None]) + ringb[..., None] * np.array([.05, .05, .035]); save('bamboo', h, c, 6)
