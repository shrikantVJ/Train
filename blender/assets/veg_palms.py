"""veg_palms: eight tropical palms / plants for Khidki. Original scripted geometry. Owner: veg_palms.
Run:  tools/slot.sh python3 blender/assets/veg_palms.py [--quick]   then  tools/slot.sh node blender/assets/veg_palms_pack.mjs
Nodes (each an empty at the plant's foot, children <name>_leaf / <name>_bark, or <name>_card in LOD2):
  coconut_a coconut_b coconut_c palmyra_a palmyra_b banana_clump date_palm areca
UVMap = atlas; UV2 (TEXCOORD_1) = (bend 0 at leaf base .. 1 at tip, random phase per leaf). COLOR_0.a = sky visibility.
Sizes follow published ranges (nparks.gov.sg, TNAU, Wikipedia, thailsugarpalms.myspecies.info); individual plants are artistic."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
from kit import *
import veg_palms_tex as T
from mathutils.bvhtree import BVHTree
QUICK = '--quick' in sys.argv; ONLY = next((a[7:].split(',') for a in sys.argv if a.startswith('--only=')), None)
ID = 'veg_palms'; UP = np.array([0, 0, 1.]); TAU = 2 * math.pi
nrm = lambda v: v / (math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]) + 1e-9)
def cross(a, b): return np.array([a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]])
def rot(v, k, a): c, s = math.cos(a), math.sin(a); return v * c + cross(k, v) * s + k * (float(k @ v) * (1 - c))

class Geo:
    """Vertex/face soup for one material."""
    def __init__(g): g.v = []; g.uv = []; g.w = []; g.f = []
    def add(g, p, uv, w): g.v.append(p); g.uv.append(uv); g.w.append(w); return len(g.v) - 1
    def face(g, *i): g.f.append(i)
    def count(g): return sum(len(f) - 2 for f in g.f)

COL = dict(coco=0, coco2=1, dry=2, coco_r=3, palmy=4, palmy_r=5, date=6, date_r=7, areca=8, areca_r=9, ban=10, bandry=14)
def leaf_uv(col, var, u, v, wide=1):
    pad = .06 if wide == 1 else .015; return ((COL[col] + wide * (pad + (1 - 2 * pad) * u)) / 16, (var + .02 + .96 * v) / 4)
def swatch(k, u=.5, v=.5): return ((960 + 6 + 52 * u) / 1024, (k * 128 + 6 + 116 * v) / 1024)

def blade(g, p, d, up, L, prof, droop, fold, col, var, w0, w1, ph, curl=0.):
    """A folded leaflet strip. prof: list of (t, half width). fold > 0 is a roof (midrib high), < 0 a gutter. Last station may be a point (0 width)."""
    prev = None; pt = 0.; p = np.array(p, float); d = nrm(np.array(d, float))
    for (t, hw) in prof:
        p = p + d * (L * (t - pt)); d = nrm(d - UP * droop * (t - pt)); pt = t; s = cross(d, up); s = nrm(s); n = cross(s, d)
        if curl: s = rot(s, d, curl * t); n = cross(s, d)
        w = (w0 + (w1 - w0) * t, ph)
        if hw < 1e-4: cur = (g.add(p, leaf_uv(col, var, .5, t), w),)
        else:
            dz = n * (hw * fold); a = g.add(p - s * hw - dz, leaf_uv(col, var, 0, t), w); m = g.add(p + dz * .2, leaf_uv(col, var, .5, t), w); b = g.add(p + s * hw - dz, leaf_uv(col, var, 1, t), w); cur = (a, m, b)
        if prev:
            if len(prev) == 3 and len(cur) == 3: g.face(prev[0], prev[1], cur[1], cur[0]); g.face(prev[1], prev[2], cur[2], cur[1])
            elif len(cur) == 1 and len(prev) == 1: pass
            elif len(prev) == 3: g.face(prev[0], prev[1], cur[0]); g.face(prev[1], prev[2], cur[0])
            else: g.face(prev[0], cur[1], cur[0]); g.face(prev[0], cur[2], cur[1])
        prev = cur
    return p

def sweep(g, pts, radii, sides, uvf, wf, up=UP, flat=1., cap=True, start_cap=False):
    """Tube along points. radii scalars; flat squashes the 'up' axis. uvf(u, k), wf(k)."""
    pts = [np.array(p, float) for p in pts]; n = len(pts); prev = None; s = None
    for k, p in enumerate(pts):
        t = nrm(pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)])
        if s is None: r = up if abs(t @ up) < .95 else np.array([1., 0, 0]); s = nrm(cross(t, r))
        else: s = nrm(s - t * float(s @ t))
        b = cross(t, s); ring = []
        for j in range(sides + 1): a = TAU * j / sides; ring.append(g.add(p + (s * math.cos(a) + b * math.sin(a) * flat) * radii[k], uvf(j / sides, k), wf(k)))
        if prev:
            for j in range(sides): g.face(prev[j], prev[j + 1], ring[j + 1], ring[j])
        prev = ring
        if (k == n - 1 and cap) or (k == 0 and start_cap): c = g.add(p, uvf(.5, k), wf(k)); [g.face(*((ring[j], ring[j + 1], c) if k else (ring[j + 1], ring[j], c))) for j in range(sides)]

def blob(g, c, r, axis, sw, seg=10, rings=6, w=(0, 0), ridge=0., taper=0.):
    """Ellipsoid fruit; axis points to the tip."""
    c = np.array(c, float); a = nrm(np.array(axis, float)); s = nrm(cross(a, np.array([.3, .9, .2]))); b = cross(a, s); prev = None
    for i in range(rings + 1):
        th = math.pi * i / rings; row = []
        for j in range(seg + 1):
            ph = TAU * j / seg; rr = r[0] * math.sin(th) * (1 + ridge * math.cos(3 * ph)) * (1 + taper * math.cos(th)); row.append(g.add(c + (s * math.cos(ph) + b * math.sin(ph)) * rr - a * math.cos(th) * r[1], swatch(sw, j / seg, 1 - i / rings), w))
        if prev:
            for j in range(seg):
                if i == 1: g.face(prev[j], row[j + 1], row[j])
                elif i == rings: g.face(prev[j], prev[j + 1], row[j])
                else: g.face(prev[j], prev[j + 1], row[j + 1], row[j])
        prev = row

def rachis(az, e0, bend, L, n, power=1.5, side=0., twist=0.):
    """Curved leaf stalk: returns points and frames (t, u, s). Elevation falls from e0 by `bend` (radians)."""
    P = [np.zeros(3)]; F = []
    for k in range(n + 1):
        f = k / n; e = e0 - bend * f ** power; a = az + side * f * f; t = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); u = np.array([-math.sin(e) * math.cos(a), -math.sin(e) * math.sin(a), math.cos(e)]); s = cross(t, u)
        if twist: q = twist * f ** 1.4; s = rot(s, t, q); u = cross(s, t)
        F.append((t, u, s))
        if k < n: P.append(P[-1] + t * L / n)
    return P, F
def along(P, F, f):
    x = f * (len(P) - 1); i = min(int(x), len(P) - 2); r = x - i; return P[i] * (1 - r) + P[i + 1] * r, *(nrm(F[i][j] * (1 - r) + F[i + 1][j] * r) for j in range(3))

def trunk(g, pts, rad, sides, strip, rep, jit=0., rng=None, circ=True, sub=1):
    """Bark tube on strip (x0, x1 px) of the bark atlas; v in repeats of `rep` metres."""
    x0, x1 = strip; L = [0.]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + float(np.linalg.norm(np.array(b) - np.array(a))))
    R = [r * (1 + (rng.uniform(-jit, jit) if rng else 0)) for r in rad]; sweep(g, pts, R, sides, lambda u, k: ((x0 + 3 + (x1 - x0 - 6) * u) / 1024, L[k] / rep), lambda k: (0., 0.), up=np.array([1., 0, 0]), cap=True)
def spine(H, lean, az, n, wob=0., s0=1.8):
    """Trunk centre line: leans out first and then turns up towards the light."""
    out = []
    for k in range(n + 1): f = k / n; r = lean * (1 - (1 - f) ** s0); out.append(np.array([math.cos(az) * r + wob * math.sin(f * 5), math.sin(az) * r + wob * math.cos(f * 4) - wob, f * H]))
    return out

# ------------------------------------------------------------------ species
def feather(g, base, az, e0, bend, L, q, rng):
    """One pinnate frond. q: dict of species and LOD settings."""
    lod = q['lod']; n = q['rn'][lod]; twist = rng.uniform(-1, 1) * q['twist']; P, F = rachis(az, e0, bend, L, n, q.get('pow', 1.5), rng.uniform(-.35, .35), twist); P = [p + base for p in P]; ph = rng.random(); var = q['var']; pet = q['petiole']; r0 = q['r0']
    sides = (6, 3)[lod]; rr = [r0 * (1 - .9 * (k / n) ** .8) * (1.7 if k == 0 else 1) for k in range(n + 1)]
    sweep(g, P, rr, sides, lambda u, k: leaf_uv(q['rcol'], var, u, min(1, k / n)), lambda k: ((k / n) ** 1.6 * .7, ph), flat=.6, cap=False)
    N = q['n'][lod]; prof = q['prof'][lod]; wmul = q['wmul'][lod]
    for i in range(N):
        f = pet + (1 - pet) * ((i + .5) / N) ** .94; h = (f - pet) / (1 - pet); p, t, u, s = along(P, F, f)
        ln = q['len'] * min(1, (.45 + 2.6 * h)) * (1 - .62 * max(0, h - .45) / .55) ** 1.0; wd = q['wid'] * wmul * (.75 + .5 * math.sin(math.pi * min(1, h * .9 + .1))); ang = math.radians(q['a0'] + (q['a1'] - q['a0']) * h ** 1.3)
        for sd in (-1, 1):
            if rng.random() < q['miss'] * (1 if lod == 0 else .5): continue
            a = ang + rng.uniform(-.07, .07) * q['mess']; dih = q['dih'] + rng.uniform(-.12, .12) * q['mess'] + (q['ranks'][(i * 2 + (sd > 0)) % len(q['ranks'])] if q.get('ranks') else 0); d = t * math.cos(a) + (s * sd * math.cos(dih) + u * math.sin(dih)) * math.sin(a)
            pp = p + s * sd * r0 * .5 * (1 - f) + t * rng.uniform(-.01, .01); w0 = f ** 1.6 * .7
            blade(g, pp, d, u, ln * rng.uniform(.9, 1.08), [(x, y * wd) for x, y in prof], q['droop'] * rng.uniform(.7, 1.3), q['fold'], q['col'] if rng.random() > .22 else q.get('col2', q['col']), var if rng.random() > .2 else min(3, var + 1), w0, w0 + .3, ph, rng.uniform(-.5, .5) * q['mess'])
    p, t, u, s = along(P, F, 1.); blade(g, p, t, u, q['len'] * .4, [(x, y * q['wid'] * wmul * .8) for x, y in prof], .3, q['fold'], q['col'], var, .7, 1., ph)

COCO_P = [(0, .3), (.2, 1.), (.62, .92), (1, 0)]; COCO_P1 = [(0, 0), (.4, 1.), (1, 0)]
def coconut(name, lod, seed, H, lean, laz, nf, L, r=.14, nuts=14, dead=2, age=1.):
    leaf, bark = Geo(), Geo(); rng = random.Random(seed); n = (int(H * 5), 9)[lod]; sp = spine(H, lean, laz, n, .05 * H / 12); rad = [r * (1 - .28 * k / n) + r * 1.15 * math.exp(-(k / n * H) / .42) + .015 * math.exp(-((k / n * H - H + .3) / .3) ** 2) for k in range(n + 1)]
    trunk(bark, sp, rad, (14, 6)[lod], (0, 256), 1.6, .018 if lod == 0 else 0, rng); top = sp[-1]; ax = nrm(sp[-1] - sp[-2 if lod else -4])
    for i in range(nf):
        q = i / (nf - 1); R = random.Random(seed * 1000 + i); az = i * 2.39996 + R.uniform(-.2, .2); e0 = math.radians(86 - 100 * q ** 1.12 * age + R.uniform(-5, 5)); bend = math.radians(24 + 40 * math.sin(math.pi * min(1, q * 1.1)) ** .8 + R.uniform(-8, 10)); ll = L * (.72 + .28 * min(1, q * 3.5)) * R.uniform(.93, 1.04)
        base = top + ax * (.35 - .62 * q) + np.array([math.cos(az), math.sin(az), 0]) * (.05 + .11 * q)
        feather(leaf, base, az, e0, bend, ll, dict(lod=lod, rn=(11, 4), twist=.9, var=min(3, int(q * 3.6 + R.uniform(-.4, .5))) if q > .1 else 0, petiole=.2, r0=.042, rcol='coco_r', n=(46, 15), prof=(COCO_P, COCO_P1), wmul=(1, 2.6), len=.92, wid=.031, a0=78, a1=26, dih=.12 - .75 * q, droop=.5 + 1.1 * q, fold=.55, col='coco', col2='coco2', miss=.015 + .05 * q, mess=1.), R)
    for i in range(dead):
        R = random.Random(seed * 2000 + i); az = R.uniform(0, TAU); base = top - ax * .45 + np.array([math.cos(az), math.sin(az), 0]) * .16
        feather(leaf, base, az, math.radians(-38 - 16 * i), math.radians(44), L * .82, dict(lod=lod, rn=(9, 4), twist=.8, var=i % 4, petiole=.2, r0=.038, rcol='dry', n=(30, 11), prof=(COCO_P, COCO_P1), wmul=(.9, 2.1), len=.78, wid=.026, a0=60, a1=20, dih=-.8, droop=2.4, fold=.8, col='dry', miss=.22, mess=2.4), R)
    # fibrous sheath between leaf bases
    for i in range((9, 4)[lod]):
        a = i * 2.4; b = a + 1.3; z = -.5 + .09 * i; o = lambda t, h, rr: top + ax * h + np.array([math.cos(t), math.sin(t), 0]) * rr
        for t0, t1 in ((a, (a + b) / 2), ((a + b) / 2, b)):
            v = [leaf.add(o(t0, z, .15), leaf_uv('bandry', i % 4, .1, 0), (0, 0)), leaf.add(o(t1, z, .15), leaf_uv('bandry', i % 4, .9, 0), (0, 0)), leaf.add(o(t1, z + .55, .2), leaf_uv('bandry', i % 4, .9, 1), (0.02, 0)), leaf.add(o(t0, z + .55, .2), leaf_uv('bandry', i % 4, .1, 1), (0.02, 0))]; leaf.face(*v)
    # flower stalks and nut bunches in the lower leaf axils
    R = random.Random(seed * 3000); k = 0; bunch = 0
    while k < nuts:
        az = 1.1 + bunch * 2.05 + R.uniform(-.3, .3); m = min(nuts - k, R.randint(4, 7)); P, _ = rachis(az, .5, 1.7, .62, 4); P = [p + top - ax * (.2 + .07 * bunch) for p in P]
        sweep(leaf, P, [.022, .02, .018, .015, .01], (5, 3)[lod], lambda u, j: swatch(1, u, j / 4), lambda j: (0, 0))
        for j in range(m): a = j * 2.2 + bunch; c = P[2 + (j % 3)] + np.array([math.cos(a) * .115, math.sin(a) * .115, -.10 - .05 * (j % 2)]); blob(leaf, c, (.092 * R.uniform(.88, 1.08), .122), np.array([math.cos(a) * .4, math.sin(a) * .4, -1.]), (0, 0, 1, 4)[(bunch + j) % 4 if j % 3 == 0 else bunch % 2], (10, 5)[lod], (7, 4)[lod], ridge=.06)
        k += m; bunch += 1
    for i in range((3, 0)[lod]):
        az = R.uniform(0, TAU); P, F = rachis(az, 1.1, .9, .75, 5); P = [p + top + ax * .12 for p in P]
        for b in range(14): f = .35 + .045 * b; p, t, u, s = along(P, F, f); d = t + s * (.7 if b % 2 else -.7) + u * R.uniform(-.3, .3); d = nrm(d); sweep(leaf, [p, p + d * .16, p + d * .28 - UP * .04], [.008, .007, .003], 3, lambda q, j: swatch(7, q, j / 2 * .8), lambda j: (.05 * j, .3))
        sweep(leaf, P, [.02, .018, .016, .012, .009, .005], 4, lambda q, j: swatch(7, q, j / 6), lambda j: (0, 0))
    return leaf, bark

def fan(g, base, az, e0, R0, pet, q, rng, dry=False, age=1.):
    """Costapalmate palmyra leaf: petiole, pleated disc of fused segments, free drooping tips."""
    lod = q; ph = rng.random(); var = rng.choice([0, 0, 1, 1, 2, 3]) if not dry else rng.randint(0, 3); P, F = rachis(az, e0, math.radians((6 + 14 * age) if not dry else 30), pet, 4); P = [p + base for p in P]; rc = 'palmy_r' if not dry else 'dry'
    sweep(g, P, [.075, .042, .032, .028, .024], (5, 3)[lod], lambda u, k: leaf_uv(rc, var, u, k / 4), lambda k: (.25 * (k / 4) ** 1.5, ph), flat=.5, cap=False)
    p = P[-1]; t, u, s = F[-1]; roll = rng.uniform(-.75, .75); s = rot(s, t, roll); u = cross(s, t); tilt = rng.uniform(-.42, -.02) * (.25 + .75 * age) if not dry else rng.uniform(-1.2, -.6); t = nrm(t * math.cos(tilt) + u * math.sin(tilt)); u = cross(s, t)
    N = ((46, 15), (26, 10))[dry][lod]; span = math.radians(rng.uniform(292, 325) if not dry else rng.uniform(150, 250)); dl = span / N; split = rng.uniform(.40, .54); cup = rng.uniform(.18, .38) if not dry else rng.uniform(.5, .9); col = 'dry' if dry else 'palmy'; fus = [(.04, 1.), (split, 1.), (.8, .5), (1., 0)] if lod == 0 else [(.04, 1.), (split, 1.), (1., 0)]
    for i in range(N):
        a = -span / 2 + dl * (i + .5); ln = R0 * (.86 + .14 * math.cos(a * .5)) * rng.uniform(.93, 1.04); r = t * math.cos(a) + s * math.sin(a); r = nrm(r + u * cup * (.35 + .65 * abs(math.sin(a / 2)))); side = nrm(cross(r, u)); nn = cross(side, r); prev = None; d = r; c = p; pr = 0.
        dp = rng.uniform(.1, .45) * (.4 + .9 * age) + (rng.uniform(.8, 1.8) if rng.random() < .07 + .12 * age else 0) + (.0 if not dry else 1.5); hw0 = math.tan(dl / 2) * (1.0 if not dry else .8); tw = rng.uniform(-.25, .25)
        for x, m in fus:
            c = c + d * ln * (x - pr); 
            if x > split: d = nrm(d - UP * dp * (x - pr) * 2.2)
            pr = x; hw = hw0 * (min(x, split + .06) * ln) * m; w = (.25 + .45 * x + (.3 * (x - split) / (1 - split) if x > split else 0), ph); sd = rot(side, d, tw * max(0, x - split) * 2)
            if m == 0: cur = (g.add(c, leaf_uv(col, var, .5, 1), w),)
            else: cur = (g.add(c - sd * hw + nn * hw * .5, leaf_uv(col, var, 0, x), w), g.add(c - nn * hw * .5, leaf_uv(col, var, .5, x), w), g.add(c + sd * hw + nn * hw * .5, leaf_uv(col, var, 1, x), w))
            if prev:
                if len(cur) == 3: g.face(prev[0], prev[1], cur[1], cur[0]); g.face(prev[1], prev[2], cur[2], cur[1])
                else: g.face(prev[0], prev[1], cur[0]); g.face(prev[1], prev[2], cur[0])
            prev = cur

def palmyra(name, lod, seed, H, lean, laz, nl, skirt, r=.24, fruit=0):
    leaf, bark = Geo(), Geo(); rng = random.Random(seed); n = (int(H * 5), 9)[lod]; sp = spine(H, lean, laz, n, .02); rad = [r * (1 - .16 * k / n) + r * .75 * math.exp(-(k / n * H) / .7) + r * .14 * math.exp(-((k / n - .62) / .2) ** 2) for k in range(n + 1)]
    trunk(bark, sp, rad, (18, 7)[lod], (256, 512), 1.6, .02 if lod == 0 else 0, rng); top = sp[-1]
    # split petiole bases left on the upper trunk
    if lod == 0:
        for i in range(46): az = i * 2.39996; h = H - 1.5 + 1.45 * i / 46; b = sp[min(n, int(h / H * n))] * np.array([1, 1, 0]) + UP * h; o = np.array([math.cos(az), math.sin(az), 0]); P = [b + o * rad[-1] * .9, b + o * (rad[-1] + .07) + UP * .13, b + o * (rad[-1] + .13) + UP * (.26 + rng.uniform(0, .14))]; sweep(leaf, P, [.075, .055, .03], 4, lambda u, k: leaf_uv('dry', i % 4, u, k / 2), lambda k: (0, 0), flat=.4)
    for i in range(nl):
        q = i / (nl - 1); R = random.Random(seed * 1000 + i); az = i * 2.39996 + R.uniform(-.2, .2); e0 = math.radians(86 - 122 * q ** .95 + R.uniform(-8, 8)); base = top + UP * (.25 - .5 * q) + np.array([math.cos(az), math.sin(az), 0]) * .12
        fan(leaf, base, az, e0, R.uniform(1.0, 1.2) * (.8 + .2 * min(1, q * 4)), R.uniform(1.12, 1.5) * (.72 + .28 * min(1, q * 4)), lod, R, False, q)
    for i in range(skirt):
        R = random.Random(seed * 2000 + i); az = i * 2.39996 + .7; fan(leaf, top - UP * (.3 + .055 * i) + np.array([math.cos(az), math.sin(az), 0]) * .16, az, math.radians(R.uniform(-66, -40)), R.uniform(.72, .95), R.uniform(.7, 1.), lod, R, True)
    R = random.Random(seed * 3000)
    for b in range(fruit):
        az = b * 2.1 + .4; P, _ = rachis(az, .1, 1.5, .55, 3); P = [p + top - UP * .15 for p in P]; sweep(leaf, P, [.03, .028, .025, .02], (5, 3)[lod], lambda u, j: swatch(1, u, j / 3), lambda j: (0, 0))
        for j in range(6): a = j * 1.9 + b; blob(leaf, P[1 + j % 3] + np.array([math.cos(a) * .12, math.sin(a) * .12, -.08 - .03 * j]), (.082, .078), (math.cos(a), math.sin(a), -.8), 3, (10, 5)[lod], (7, 4)[lod])
    return leaf, bark

def banana_leaf(g, base, az, e0, bend, L, W, var, lod, R, dry=False):
    n = ((26, 8), (14, 5))[dry][lod]; pet = .16; P, F = rachis(az, e0, bend, L, n, 1.35, R.uniform(-.3, .3), R.uniform(-.5, .5)); P = [p + base for p in P]; ph = R.random(); rc = 'areca_r' if not dry else 'dry'; rr = [.036 * (1 - .88 * (k / n) ** .7) for k in range(n + 1)]
    sweep(g, P[::1] if lod == 0 else P, rr, (5, 3)[lod], lambda u, k: leaf_uv(rc, var, u, k / n), lambda k: ((k / n) ** 1.5 * .75, ph), flat=.8, cap=False)
    k0 = max(1, round(pet * n)); hw = lambda x: W * (max(0, math.sin(math.pi * min(1, max(0, x)) ** .82)) ** .55)
    for sd in (-1, 1):
        k = k0
        while k < n:
            m = min(n - k, R.choice([1, 1, 2, 2, 3, 5] if not dry else [1, 1, 2]) if lod == 0 else R.choice([1, 2, 3])); dr = R.uniform(.05, .5) + (.9 if dry else .0); gap = R.uniform(.0, .10) if m < 5 else 0; sk = R.uniform(-.1, .1); prev = None
            for j in range(m + 1):
                x = (k + j) / n; p, t, u, s = along(P, F, min(1, x)); h = (x - k0 / n) / (1 - k0 / n); w = hw(.03 + .955 * h); lift = .30 if not dry else -.2; row = []
                for a, f in enumerate((0, .5, 1.) if lod else (0, .34, .68, 1.)):
                    sh = t * ((sk + (gap * (1 - 2 * j / m) if m else 0)) * f * f * W + .22 * w * f * f); dn = u * (lift * f - (.55 * f * f)) * w - UP * dr * f * f * w * .9; wob = u * .018 * math.sin(x * 90 + f * 4 + ph * 9) * f
                    row.append(g.add(p + s * sd * w * f * (1 - .22 * dr * f) + sh + dn + wob, leaf_uv('ban', var, f, h, 4) if not dry else leaf_uv('bandry', var, f, h), (x ** 1.5 * .75 + .25 * f * f, (ph + .13 * k / n) % 1)))
                if prev:
                    for a in range(len(row) - 1): g.face(*((prev[a], prev[a + 1], row[a + 1], row[a]) if sd > 0 else (prev[a + 1], prev[a], row[a], row[a + 1])))
                prev = row
            k += m
def banana(name, lod, seed):
    leaf, bark = Geo(), Geo(); R0 = random.Random(seed); stems = [(0, 0, 2.7, .115, 9, .12), (.62, .28, 2.2, .10, 8, .2), (-.5, .52, 2.45, .105, 8, .22), (-.28, -.62, 1.7, .085, 7, .3), (.5, -.58, .95, .06, 5, .2), (-.85, -.1, .55, .045, 4, .25)]
    for si, (x, y, H, r, nl, ln) in enumerate(stems):
        R = random.Random(seed * 100 + si); az0 = math.atan2(y, x) + R.uniform(-.4, .4); n = (10, 3)[lod]; sp = [p + np.array([x, y, 0]) for p in spine(H, ln * H * .5, az0, n, .02)]; rad = [r * (1.25 - .62 * k / n + .25 * math.exp(-k / n * 9)) for k in range(n + 1)]; trunk(bark, sp, rad, (12, 6)[lod], (512, 704), 2.2); top = sp[-1]; sc = .45 + .55 * min(1, H / 2.3)
        for i in range(nl): q = i / max(1, nl - 1); L = 2.25 * sc * (.82 + .18 * math.sin(math.pi * q)); banana_leaf(leaf, top - UP * (.10 + .22 * q), az0 + i * 2.4 + R.uniform(-.3, .3), math.radians(84 - 50 * q + R.uniform(-5, 5)), math.radians(38 + 68 * q + R.uniform(-8, 8)), L, .31 * sc * R.uniform(.92, 1.08), min(3, int(q * 3.2)), lod, R)
        for i in range((3, 2)[lod] if H > 1.5 else 1): banana_leaf(leaf, top - UP * (.35 + .15 * i), R.uniform(0, TAU), math.radians(-20), math.radians(66), 1.5 * sc, .17 * sc, i % 4, lod, R, True)
        # loose dry sheaths at the foot
        for i in range((5, 0)[lod]): a = R.uniform(0, TAU); o = np.array([math.cos(a), math.sin(a), 0]); b = sp[0] + o * r * 1.35; blade(leaf, b + UP * R.uniform(.3, .8), o * .5 - UP, o, .5, [(0, .05), (.5, .045), (1, .02)], .4, .3, 'dry', i % 4, 0, .1, .2)
        if si == 0:
            P, F = rachis(az0 + .6, .9, 2.35, 1.25, (10, 5)[lod], .9); P = [p + top for p in P]; m = len(P) - 1; sweep(leaf, P, [.032 - .012 * k / m for k in range(m + 1)], (6, 4)[lod], lambda u, k: swatch(4, u, .5), lambda k: (.05 * k / m, .5))
            for hnd in range(6):
                p, t, u, s = along(P, F, .5 + .062 * hnd); nn = (11, 5)[lod]
                for j in range(nn): a = TAU * j / nn * .86 + hnd * .5; o = nrm(s * math.cos(a) + u * math.sin(a)); q0 = p + o * .03; f0 = .15 * (1 - .05 * hnd); sweep(leaf, [q0, q0 + (o * .7 + t * .1) * f0 * .5, q0 + (o * 1.05 - t * .45) * f0 * .8, q0 + (o * 1.1 - t * .95) * f0 * 1.05], [.009, .021 * (1 if lod == 0 else 1.6), .02 * (1 if lod == 0 else 1.6), .006], (5, 3)[lod], lambda c, k: swatch(4, c, .1 + k * .22), lambda k: (.03, .5))
            blob(leaf, P[-1] - UP * .1, (.062, .15), (0, 0, -1), 5, (10, 6)[lod], (8, 5)[lod], (.06, .5), taper=-.25)
    return leaf, bark

DATE_P = [(0, .35), (.4, 1.), (1, 0)]; DATE_P1 = [(0, 0), (.4, 1.), (1, 0)]
def date_palm(name, lod, seed, H=5.6):
    leaf, bark = Geo(), Geo(); rng = random.Random(seed); n = (18, 6)[lod]; r = .19; sp = spine(H, .55, 2.2, n, .03); rad = [r * (1 + .5 * math.exp(-(k / n * H) / .35) - .1 * k / n) for k in range(n + 1)]; trunk(bark, sp, rad, (12, 7)[lod], (704, 896), 1.2, .02, rng); top = sp[-1]
    per = (13, 0)[lod]; rows = int(H / .092)
    if per:
        for k in range(rows * per // 2):
            az = k * TAU * .381966; h = .15 + (H - .1) * k / (rows * per // 2); x = h / H * n; i = min(int(x), n - 1); c = sp[i] + (sp[i + 1] - sp[i]) * (x - i); c[2] = h; rr = rad[i] * .97; o = np.array([math.cos(az), math.sin(az), 0]); s = np.array([-o[1], o[0], 0]); hw = .062 * rng.uniform(.85, 1.1); out = .055 * rng.uniform(.6, 1.3) + .06 * max(0, (h - H + 1.2)); ht = .15; u0 = 704 + 20 + rng.random() * 100; v0 = rng.random()
            uv = lambda a, b: ((u0 + a * 40) / 1024, v0 + b * .12)
            pts = [(c + o * rr - UP * .03, .5, 0), (c + o * (rr + .02) + s * hw + UP * ht * .5, 1, .5), (c + o * (rr + out) + s * hw * .62 + UP * ht, .85, 1), (c + o * (rr + out) - s * hw * .62 + UP * ht, .15, 1), (c + o * (rr + .02) - s * hw + UP * ht * .5, 0, .5), (c + o * (rr + out * .7) + UP * ht * .55, .5, .5), (c + o * rr * .9 + UP * (ht + .01), .5, 1.2)]
            v = [bark.add(p, uv(a, b), (0, 0)) for p, a, b in pts]; [bark.face(*f) for f in ((v[0], v[1], v[5]), (v[1], v[2], v[5]), (v[2], v[3], v[5]), (v[3], v[4], v[5]), (v[4], v[0], v[5]), (v[2], v[6], v[3]))]
    nf = 62
    for i in range(nf):
        q = i / (nf - 1); R = random.Random(seed * 1000 + i); az = i * 2.39996 + R.uniform(-.2, .2); e0 = math.radians(88 - 122 * q ** 1.0 + R.uniform(-6, 6)); bend = math.radians(18 + 34 * math.sin(math.pi * min(1, q * 1.15)) + R.uniform(-6, 8)); dead = q > .93
        feather(leaf, top + UP * (.3 - .5 * q) + np.array([math.cos(az), math.sin(az), 0]) * .1, az, e0, bend, 2.35 * (.75 + .25 * min(1, q * 4)) * R.uniform(.92, 1.05), dict(lod=lod, rn=(6, 2), twist=.6, var=min(3, int(q * 3.4 + R.uniform(-.3, .5))), petiole=.2, r0=.028, rcol='date_r' if not dead else 'dry', n=(31, 8), prof=(DATE_P, DATE_P1), wmul=(1, 2.9), len=.42, wid=.018, a0=58, a1=22, dih=.05, ranks=(.75, -.35, .15, .15, -.35, .75, .45, -.1), droop=.08 if not dead else .6, fold=-.7, col='date' if not dead else 'dry', miss=.02, mess=1.1), R)
    R = random.Random(9)
    for b in range((5, 3)[lod]):
        az = b * 1.3; P, F = rachis(az, .7, 1.5, .8, 5); P = [p + top for p in P]; sweep(leaf, P, [.018, .016, .014, .012, .01, .008], (5, 3)[lod], lambda u, j: swatch(2, u, .4), lambda j: (.02 * j, .2))
        for j in range((12, 5)[lod]): p, t, u, s = along(P, F, .6 + .033 * j if lod == 0 else .6 + .08 * j); d = nrm(t * .4 + s * R.uniform(-.7, .7) - UP * .8); sweep(leaf, [p, p + d * .17, p + d * .3 - UP * .05], [.007, .014, .006], 3, lambda c, k: swatch(2, c, k / 2 * .8), lambda k: (.06 * k, .2))
    return leaf, bark

ARE_P = [(0, .3), (.18, 1.), (.55, 1.05), (.92, .8), (1, .3)]; ARE_P1 = [(0, .5), (.5, 1.05), (1, .5)]
def areca(name, lod, seed, H=8.6):
    leaf, bark = Geo(), Geo(); rng = random.Random(seed); n = (34, 7)[lod]; r = .072; sp = spine(H, .35, .6, n, .03); rad = [r * (1 - .22 * k / n + .9 * math.exp(-(k / n * H) / .22)) for k in range(n + 1)]; trunk(bark, sp, rad, (12, 6)[lod], (896, 1024), 1.6, .02 if lod == 0 else 0, rng); top = sp[-1]; ax = nrm(sp[-1] - sp[-2])
    cs = [(0, .062), (.06, .086), (.3, .088), (.65, .074), (.95, .055), (1.08, .03)]; cs = cs if lod == 0 else cs[::2] + cs[-1:]; sweep(leaf, [top + ax * h for h, _ in cs], [w for _, w in cs], (12, 6)[lod], lambda u, k: leaf_uv('areca_r', 0, u, cs[k][0] / 1.1), lambda k: (0, 0))
    nf = 10
    for i in range(nf):
        q = i / (nf - 1); R = random.Random(seed * 1000 + i); az = i * 2.39996 + R.uniform(-.2, .2); e0 = math.radians(84 - 62 * q + R.uniform(-5, 5)); bend = math.radians(30 + 62 * q ** .7 + R.uniform(-8, 8))
        feather(leaf, top + ax * (1.02 - .2 * q) + np.array([math.cos(az), math.sin(az), 0]) * .045, az, e0, bend, 2.0 * (.75 + .25 * min(1, q * 4)) * R.uniform(.94, 1.05), dict(lod=lod, rn=(10, 5), twist=.5, var=min(3, int(q * 3.0 + R.uniform(-.3, .4))), petiole=.12, r0=.024, rcol='areca_r', n=(26, 10), prof=(ARE_P, ARE_P1), wmul=(1, 1.9), len=.62, wid=.034, a0=62, a1=24, dih=.25 - .35 * q, droop=.35 + .5 * q, fold=.42, col='areca', miss=.01, mess=.8), R)
    R = random.Random(4)
    for b in range(3):
        az = b * 2.1; o = np.array([math.cos(az), math.sin(az), 0])
        for j in range((9, 4)[lod]):
            a = az + R.uniform(-.7, .7); d = np.array([math.cos(a), math.sin(a), 0]); ln = R.uniform(.25, .48); P = [top - ax * (.03 + .08 * b), top - ax * (.03 + .08 * b) + d * ln * .6 + UP * .03, top - ax * .1 + d * ln - UP * .16]; sweep(leaf, P, [.009, .007, .004], 3, lambda u, k: swatch(0 if b else 7, u, k / 2 * .8), lambda k: (.03 * k, .4))
            if b < 2:
                for m in range((4, 2)[lod]): blob(leaf, P[1] + (P[2] - P[1]) * (m + .5) / (4, 2)[lod] + np.array([R.uniform(-.03, .03), R.uniform(-.03, .03), -.02]), (.021 if lod == 0 else .035, .03 if lod == 0 else .045), (0, 0, -1), 2 if b == 0 else 0, (6, 4)[lod], (5, 3)[lod])
    return leaf, bark

SPECIES = dict(
    coconut_a=lambda n, l: coconut(n, l, 11, 11.5, 1.7, .5, 28, 4.7, .145, 15, 2), coconut_b=lambda n, l: coconut(n, l, 23, 16.5, 3.6, 2.6, 26, 4.5, .135, 11, 3, 1.08), coconut_c=lambda n, l: coconut(n, l, 37, 6.2, .5, 4.2, 29, 4.9, .165, 18, 1, .92),
    palmyra_a=lambda n, l: palmyra(n, l, 41, 11.5, .35, 1., 34, 16, .235, 3), palmyra_b=lambda n, l: palmyra(n, l, 57, 16.5, .7, 3.7, 32, 6, .215, 0),
    banana_clump=lambda n, l: banana(n, l, 61), date_palm=lambda n, l: date_palm(n, l, 71), areca=lambda n, l: areca(n, l, 83))
NAMES = list(SPECIES); POS = {n: Vector(((i % 4) * 13 - 19.5, 7 - (i // 4) * 14, 0)) for i, n in enumerate(NAMES)}

def visibility(P, bvh, nr, rng):
    """Sky visibility for foliage: cosine-weighted rays over the upper half sky; each leaf passes some light (translucent), so crowns get a dark heart but never go black."""
    k = np.arange(nr) + .5; z = np.sqrt(1 - k / nr * .97); ph = k * 2.39996; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); out = np.empty(len(P)); D = [Vector(d) for d in D]
    for i, p in enumerate(P):
        v = Vector(p); acc = 0.
        for d in D:
            o = v + d * .02; tr = 1.
            for _ in range(3):
                h = bvh.ray_cast(o, d, 7.)
                if h[0] is None: break
                tr *= .42; o = h[0] + d * .03
            acc += tr
        out[i] = acc / nr
    return out

def material(name, kind):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, (1, 1, 1), .52 if kind == 'leaf' else .88, spec=.35 if kind == 'leaf' else .3); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def img(f, cs): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T.OUT}/{f}.png', check_existing=True); t.image.colorspace_settings.name = cs; return t
    nt.links.new(img(f'{kind}_a', 'sRGB').outputs[0], b.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .8 if kind == 'leaf' else 1.; nt.links.new(img(f'{kind}_n', 'Non-Color').outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); m.use_backface_culling = kind != 'leaf'; return m

def mesh(name, g, material, vis, parent):
    o = obj(name, g.v, g.f, material, True); me = o.data; assert len(me.vertices) == len(g.v), name
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    for ln, d in (('UVMap', g.uv), ('UV2', g.w)): l = me.uv_layers.new(name=ln); l.data.foreach_set('uv', np.clip(np.array(d, np.float32), None, None)[li].ravel())
    a = me.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; c = np.zeros((len(g.v), 4), np.float32); c[:, 3] = vis; a.data.foreach_set('color', c.ravel()); o.parent = parent; return o

def build_lod(lod, names):
    objs = {}
    for n in names:
        leaf, bark = SPECIES[n](n, lod); V = np.array(leaf.v + bark.v); nl = len(leaf.v); F = leaf.f + [tuple(i + nl for i in f) for f in bark.f]; bvh = BVHTree.FromPolygons(V.tolist(), F)
        vis = np.clip(visibility(V, bvh, 8 if QUICK else 26, None) * 1.12, .12, 1); vb = vis[nl:]; vb[:] = np.minimum(vb, 1) * (.62 + .38 * np.clip(V[nl:, 2] / .5, 0, 1)); e = bpy.data.objects.new(n, None); link(e); e.location = POS[n]
        objs[n] = [e, mesh(f'{n}_leaf', leaf, material('LEAF_palm', 'leaf'), vis[:nl], e), mesh(f'{n}_bark', bark, material('BARK_palm', 'bark'), vb, e)]; print('LOD', lod, n, leaf.count() + bark.count(), 'tris', len(V), 'verts', 'h %.1f' % V[:, 2].max(), flush=True)
    bpy.context.view_layer.update(); return objs

# ------------------------------------------------------------------ LOD2: impostor cards rendered from the LOD0 models
AW, AH, CELL = 2048, 1152, 256; IN = 4
def shot(objs, eye, right, up, half, mode):
    """Orthographic unlit still of objs; returns float RGBA (bottom row first). mode 'albedo' (texture x soft sky visibility) or 'normal' (camera space)."""
    s = bpy.context.scene; key = f'_{mode}'
    saved = [(o, list(o.data.materials)) for o in objs]
    for o in objs:
        kind = 'leaf' if o.name.endswith('_leaf') else 'bark'; m = bpy.data.materials.get(key + kind)
        if not m:
            m = bpy.data.materials.new(key + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
            if mode == 'albedo':
                t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T.OUT}/{kind}_a.png', check_existing=True); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = BAKE_ATTR; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .1; r.inputs[2].default_value = .85; r.inputs[3].default_value = .5; r.inputs[4].default_value = 1.05; nt.links.new(a.outputs['Alpha'], r.inputs[0]); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(r.outputs[0], em.inputs[1])
            else:
                g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorTransform'); v.vector_type = 'NORMAL'; v.convert_from = 'WORLD'; v.convert_to = 'CAMERA'; ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = (.5, .5, -.5); ma.inputs[2].default_value = (.5, .5, .5); nt.links.new(g.outputs['Normal'], v.inputs[0]); nt.links.new(v.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], em.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m)
    for o in s.objects: o.hide_render = o.type == 'MESH' and o not in objs
    n = CELL - 2 * IN; s.render.film_transparent = True; s.cycles.samples = 32; s.cycles.use_denoising = False; s.render.resolution_x = s.render.resolution_y = n; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard' if mode == 'albedo' else 'Raw'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.file_format = 'PNG'
    c = bpy.data.cameras.new('O'); c.type = 'ORTHO'; c.ortho_scale = 2 * half; co = link(bpy.data.objects.new('O', c)); z = Vector(right).cross(Vector(up)); M = Matrix((Vector(right), Vector(up), z)).transposed().to_4x4(); M.translation = Vector(eye); co.matrix_world = M; s.camera = co; c.clip_end = 200
    s.render.filepath = f'{T.OUT}/_cell.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co)
    for o, ms in saved: o.data.materials.clear(); [o.data.materials.append(x) for x in ms]
    for o in s.objects: o.hide_render = False
    s.render.film_transparent = False; s.view_settings.view_transform = 'AgX'
    return np.asarray(T.Image.open(f'{T.OUT}/_cell.png').convert('RGBA'), np.float32)[::-1] / 255
def dilate(rgb, a, it=24):
    rgb = rgb.copy(); k = a > .25
    for _ in range(it):
        acc = np.zeros_like(rgb); cnt = np.zeros(k.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1)): m = np.roll(k, (dy, dx), (0, 1)); acc += np.roll(rgb, (dy, dx), (0, 1)) * m[..., None]; cnt += m
        new = ~k & (cnt > 0); rgb[new] = acc[new] / cnt[new][:, None]; k = k | new
    return rgb

def wedge(o, c, t, half, core):
    """Copy of o holding only faces whose azimuth about c lies within +-half of the card plane (or in the core)."""
    bm = bmesh.new(); bm.from_mesh(o.data); kill = []
    for f in bm.faces:
        p = f.calc_center_median(); x, y = p.x - c[0], p.y - c[1]; a = (math.atan2(y, x) - t + math.pi / 2) % math.pi - math.pi / 2
        if x * x + y * y > core * core and abs(a) > half: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES'); n = from_bm('_w' + o.name, bm, o.data.materials[0], True); n.parent = o.parent; bpy.context.view_layer.update(); return n

TRUNKS = dict(coconut_a=((0, 256), 1.6), coconut_b=((0, 256), 1.6), coconut_c=((0, 256), 1.6), palmyra_a=((256, 512), 1.6), palmyra_b=((256, 512), 1.6), date_palm=((704, 896), 1.2), areca=((896, 1024), 1.6))
def cards(lod0, names):
    A = np.zeros((AH, AW, 4), np.float32); Nn = np.ones((AH, AW, 3), np.float32) * np.array([.5, .5, 1.], np.float32); bark = np.asarray(T.Image.open(f'{T.OUT}/bark_a.png'), np.float32)[::-1] / 255; out = {}
    m = mat('LEAF_palmcard', (1, 1, 1), .75, spec=.2)
    for ni, n in enumerate(NAMES):
        if n not in names: continue
        e, lo, bo = lod0[n]; org = np.array(e.location); objs = [lo, bo] if n == 'banana_clump' else [lo]; V = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in objs]); lo_, hi = V.min(0), V.max(0); c = (lo_ + hi) / 2; h = float((hi - lo_).max() / 2 * 1.01); cw = c + org; g = Geo(); nor = []; ao = []; cur = [objs]
        def put(cx, cy, right, up, eye):
            al, no = (shot(cur[0], eye, right, up, h, k) for k in ('albedo', 'normal')); a = np.clip(al[..., 3] * 1.25, 0, 1); y, x = cy * CELL + IN, cx * CELL + IN; k = CELL - 2 * IN; A[y:y + k, x:x + k, :3] = dilate(al[..., :3], al[..., 3]); A[y:y + k, x:x + k, 3] = a; Nn[y:y + k, x:x + k] = dilate(no[..., :3], no[..., 3])
        def card(cx, cy, right, up, off=np.zeros(3), dome=0.):
            right, up = np.array(right, float), np.array(up, float); fw = cross(right, up)
            for side in (1, -1):
                ids = []
                for j in range(3):
                    for i in range(3):
                        a, b = i - 1, j - 1; rr = a * a + b * b; p = c + off + right * a * h + up * b * h + fw * dome * h * (1 - rr / 2); rad = nrm((p - c) + UP * h * .45 + fw * side * h * .55); u = (cx * CELL + IN + (CELL - 2 * IN) * i / 2) / AW; v = (cy * CELL + IN + (CELL - 2 * IN) * j / 2) / AH; ids.append(g.add(p, (u, v), (.12 + .22 * rr, .37))); nor.append(rad); ao.append(.8 + .2 * j / 2)
                for j in range(2):
                    for i in range(2): q = (ids[j*3+i], ids[j*3+i+1], ids[j*3+i+4], ids[j*3+i+3]); g.face(*(q if side > 0 else q[::-1]))
        for k in range(3): t = math.radians(20 + 60 * k); r = np.array([math.cos(t), math.sin(t), 0]); fw = cross(r, UP); sub = [wedge(o, c, t, math.radians(36), h * .16) for o in objs]; cur[0] = sub; put(ni, k, r, UP, cw + fw * 60); cur[0] = objs; [bpy.data.objects.remove(o) for o in sub]; card(ni, k, r, UP)
        r, u = np.array([1., 0, 0]), np.array([0, 1., 0]); put(ni, 3, r, u, cw + UP * 60); card(ni, 3, r, u, UP * h * (.05 if n != 'banana_clump' else .2), .28)
        if n in TRUNKS:   # lower trunk: a tapering 5-sided tube with its own strip of the atlas
            (x0, x1), rep = TRUNKS[n]; b = np.array([v.co for v in bo.data.vertices]); H = b[:, 2].max(); st = [0, .035, .2, .5, .8, 1.]; st = [st[0]] + st[1:]; ring = []; W = CELL - 8; tall = np.concatenate([bark[:, x0 + 2:x1 - 2]] * int(np.ceil(H / rep)), 0)[:int(H / rep * 1024)]; ti = T.Image.fromarray((tall * 255).astype(np.uint8)).resize((112, W), T.Image.BOX); strip = np.asarray(ti, np.float32) / 255; strip = strip * np.linspace(.95, .72, W)[:, None, None]; X, Y = ni * CELL + 4, 4 * CELL + 8; A[Y:Y + 112, X:X + W, :3] = strip.transpose(1, 0, 2); A[Y - 8:Y + 120, X - 4:X + W + 4, 3] = 1; A[Y - 8:Y, X:X + W, :3] = A[Y:Y + 1, X:X + W, :3]; A[Y + 112:Y + 120, X:X + W, :3] = A[Y + 111:Y + 112, X:X + W, :3]
            for s_ in st:
                z = s_ * H; near = b[np.abs(b[:, 2] - z) < max(.22, H * .035)]; ctr = (near.min(0) + near.max(0)) / 2; rd = float(np.median(np.linalg.norm(near[:, :2] - ctr[:2], axis=1))) * (1.04 if s_ else 1.35); rd = max(rd, .06); row = []
                for j in range(6): t = TAU * j / 5; o = np.array([math.cos(t), math.sin(t), 0]); row.append(g.add(np.array([ctr[0], ctr[1], z]) + o * rd, ((X + 1 + (W - 2) * s_) / AW, (Y + 1 + 110 * j / 5) / AH), (0, 0))); nor.append(nrm(o + UP * .1)); ao.append(.5 + .35 * min(1, s_ * 6))
                if ring: [g.face(ring[j], ring[j + 1], row[j + 1], row[j]) for j in range(5)]
                ring = row
        en = bpy.data.objects.new(n + '_L2', None); link(en); en.location = e.location; o = mesh(f'{n}_card', g, m, np.array(ao), en); o.data.normals_split_custom_set_from_vertices([tuple(x) for x in nor]); out[n] = [en, o]; print('LOD 2', n, g.count(), 'tris', flush=True)
    b = Nn * 2 - 1; b[..., 2] = np.maximum(b[..., 2], .25); b = b * .75 + np.array([0, 0, .55]); b /= np.linalg.norm(b, axis=-1, keepdims=True)
    T.Image.fromarray((np.clip(A[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{T.OUT}/card_a.png'); T.Image.fromarray((np.clip(b[::-1] * .5 + .5, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{T.OUT}/card_n.png')
    nt = m.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T.OUT}/card_a.png'); nt.links.new(t.outputs[0], bs.inputs['Base Color']); nt.links.new(t.outputs[1], bs.inputs['Alpha']); nn = nt.nodes.new('ShaderNodeNormalMap'); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(f'{T.OUT}/card_n.png'); tn.image.colorspace_settings.name = 'Non-Color'; nt.links.new(tn.outputs[0], nn.inputs['Color']); nt.links.new(nn.outputs[0], bs.inputs['Normal']); m.use_backface_culling = True
    return out

def run(names, look=lambda lod, objs: None):
    reset(5); T.build(); L0 = build_lod(0, names); export(f'{ID}_lod0'); look(0, L0); L2 = cards(L0, names); [bpy.data.objects.remove(o) for v in L0.values() for o in v]
    for n, v in L2.items(): v[0].name = n
    export(f'{ID}_lod2', [o for v in L2.values() for o in v]); look(2, L2); [bpy.data.objects.remove(o) for v in L2.values() for o in v]
    L1 = build_lod(1, names); export(f'{ID}_lod1'); look(1, L1)
if __name__ == '__main__': run(ONLY or NAMES)
