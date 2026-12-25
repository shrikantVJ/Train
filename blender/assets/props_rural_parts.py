"""Reusable building pieces: windows, doors, roofs, tanks, stairs, clothes lines, pots."""
from props_rural_lib import *
PI = math.pi
PAL.update({
 'T_painted_metal__galv': ('#a3a8a8', .5, 0, {}),
 'T_concrete__rur': ('#d8d4ca', .85, 0, {}), 'T_concrete_worn__rur': ('#cfc9bc', .9, 0, {}), 'T_concrete__redoxide': ('#96503f', .45, 0, {}), 'T_brick_red__rur': ('#f0e4dc', .9, 0, {}), 'T_stone_masonry__rur': ('#e6dccb', .9, 0, {}), 'T_concrete__slate': ('#9a9a92', .75, 0, {}),
 'T_thatch__rur': ('#b9ab94', .95, 0, {}), 'T_thatch__blades': ('#b8a688', .95, 0, {'two': 1}), 'T_thatch__straw': ('#fff0c4', .95, 0, {'two': 1}), 'T_thatch__palm': ('#a89880', .95, 0, {'two': 1}), 'T_wood_planks__rur': ('#b99a7a', .85, 0, {}), 'T_bark_tree__pole': ('#c9b395', .9, 0, {}),
 'T_plaster__terracotta': ('#a4593f', .85, 0, {}), 'T_plaster__terradark': ('#7d4836', .9, 0, {}), 'T_plaster__white': ('#dcd7c8', .85, 0, {}), 'T_plaster__int': ('#b9d3c2', .85, 0, {}), 'T_plaster__mud': ('#a07a54', .95, 0, {}),
 'T_steel_worn__galv': ('#b9bcbc', .5, .9, {}), 'T_rust__rur': ('#b8aca2', .8, .3, {}), 'T_painted_metal__black': ('#262626', .5, 0, {}), 'T_painted_metal__grey': ('#8e9391', .5, 0, {}), 'T_painted_metal__blue': ('#2c5f8e', .5, 0, {}), 'T_corrugated_metal__rur': ('#c9c4bb', .6, .5, {}),
 'T_rock_granite__rur': ('#e2d2bd', .9, 0, {}), 'T_soil_red__rur': ('#e6d6c4', .95, 0, {}), 'T_paddy_mud__rur': ('#d8cdbd', .9, 0, {}), 'T_grass_dry__rur': ('#e0d6b8', .95, 0, {}), 'T_asphalt__rur': ('#d2cec8', .9, 0, {}), 'T_gravel__rur': ('#d6c8b0', .95, 0, {}),
 'WATER_rural': ('#1d2a26', .06, 0, {}), 'EMIT_tube': ('#dfe8ee', .4, 0, dict(emit=(.82, .92, 1.), emit_strength=5.)), 'EMIT_bulb': ('#f2e2c4', .4, 0, dict(emit=(1., .66, .32), emit_strength=9.)), 'EMIT_beacon': ('#7a1410', .3, 0, dict(emit=(1., .05, .02), emit_strength=14.)), 'EMIT_ember': ('#1c0d08', .9, 0, dict(emit=(1., .28, .05), emit_strength=3.)),
})
def tint(name, col, base='plaster'):
    k = f'T_{base}__{name}'; PAL[k] = (AT.calm(col, .2, .95), .85, 0, {}); return k
def two(up, lo, zc, band=None, bh=.05):
    """Upper wash, lower dado, thin painted line between them."""
    f = lambda z: band if band and zc < z < zc + bh else (lo if z < zc else up); f.cuts = [zc, zc + bh] if band else [zc]; return f
def one(m): f = lambda z: m; f.cuts = []; return f
COOL, WARM = (.80, .92, 1.), (1., .68, .36)
def light(b, at, W, col=COOL, r=.12): b.lamps.append((b.R @ np.array(at, float) + b.T, W, col, r))

def leaf(b, w, h, col='sw:green', x=0, t=.03, reg=None):
    """Panelled leaf hinged at y=0, extends +Y, base z=0."""
    if reg: b.box('sw:brown', (t, w, h), (x, w / 2, h / 2), .004); b.art(reg, .0, w, 0, h, x + t / 2 + .002); b.box('T_steel_worn__galv', (.02, .03, .12), (x + t / 2 + .012, w - .06, h * .48), .004); return
    b.box(col, (t * .5, w - .02, h - .02), (x, w / 2, h / 2)); s = .055
    for y in (s / 2, w - s / 2): b.box(col, (t, s, h), (x, y, h / 2), .004)
    for z in (s / 2, h * .5, h - s / 2): b.box(col, (t, w - 2 * s, s), (x, w / 2, z))
def window(b, y0, y1, z0, z1, t, shut='open', col='sw:green', fr='sw:lwood', chajja=.5, grille=0, slab='T_concrete__rur', stain=True, edge=None):
    w, h, yc = y1 - y0, z1 - z0, (y0 + y1) / 2; f = .055
    for y in (y0 + f / 2, y1 - f / 2, yc): b.box(fr, (.07, f if y != yc else .04, h), (-.06, y, (z0 + z1) / 2), .006)
    for z in (z0 + f / 2, z1 - f / 2): b.box(fr, (.07, w - 2 * f, f), (-.06, yc, z), .006)
    n = max(4, int(w / .125))
    for i in range(1, n): b.rod('sw:dgrey', (-.045, y0 + w * i / n, z0 + f), (-.045, y0 + w * i / n, z1 - f), .0075, 4)
    for k in (.33, .67): b.box('sw:dgrey', (.006, w - 2 * f, .022), (-.037, yc, z0 + h * k))
    if grille:   # decorative diamonds welded on the bars
        for i in range(int(w / .3)): c = y0 + w * (i + .5) / int(w / .3); b.tube('sw:dgrey', [(-.03, c + dy * .1, z0 + h * .5 + dz * .13) for dy, dz in ((0, 1), (1, 0), (0, -1), (-1, 0))], .006, 4, closed=True)
    b.box(slab, (.13, w + .16, .05), (.035, yc, z0 - .02), .008)
    ang = {'open': (2.75, 2.5), 'half': (1.5, 2.8), 'ajar': (.45, .7), 'closed': (.02, .02), 'none': None}[shut]
    if ang:
        lw, lh = w / 2 - .01, h - .04
        with b.at(.0, y0 + .01, z0 + .02, rz=0):
            with b.at(rz=-ang[0]): leaf(b, lw, lh, col)
        with b.at(.0, y1 - .01, z0 + .02):
            with b.at(rz=ang[1]):
                with b.at(0, -lw, 0): leaf(b, lw, lh, col)
    if chajja:
        b.box(slab, (chajja, w + .44, .07), (chajja / 2, yc, z1 + .14), .012); b.box(slab, (.05, w + .44, .04), (chajja - .025, yc, z1 + .09), .006)
        if edge: b.box(edge, (.012, w + .46, .09), (chajja + .003, yc, z1 + .14), .003)
        b.grime('s2', y0 - .3, y1 + .3, z1 - .35, z1 + .1, .018)
    if stain: b.grime('s0', y0 - .06, y1 + .06, z0 - .75, z0 - .04, .017)
def door(b, y0, y1, z0, z1, t, reg='door0', ang=1.25, fr='sw:yellow', thoranam=True, no=True, dots=True):
    w, h, yc = y1 - y0, z1 - z0, (y0 + y1) / 2; f = .09
    for y in (y0 + f / 2, y1 - f / 2): b.box(fr, (.12, f, h), (-.03, y, (z0 + z1) / 2), .008)
    b.box(fr, (.14, w + .06, .11), (-.02, yc, z1 - .055), .01); b.box(fr, (.16, w, .07), (-.03, yc, z0 + .035), .012)
    if dots: [b.box('sw:red', (.006, .035, .035), (.045, y0 + w * (i + .5) / 7, z0 + .037), .003) for i in range(7)]
    with b.at(-.09, y0 + f, z0 + .07, rz=ang): leaf(b, w - 2 * f, h - .19, reg=reg)
    if thoranam:
        ys = np.linspace(y0, y1, 13); zs = z1 - .02 - .10 * (1 - ((ys - yc) / (w / 2)) ** 2); b.tube('sw:lwood', np.c_[np.full(13, .06), ys, zs], .006, 4)
        P = np.c_[np.full(39, .065), np.interp(np.linspace(0, 12, 39), range(13), ys), np.interp(np.linspace(0, 12, 39), range(13), zs)]; D = np.c_[np.random.uniform(-.01, .05, 39), np.random.uniform(-.02, .02, 39), -np.random.uniform(.12, .19, 39)]; b.blades('s2:leaf', P, D, .045, 0, 0, 2)
        for i in range(7): b.add('sw:orange', *[(ico(1)[0] * .024 + [.075, y0 + w * (i + .5) / 7, z1 - .115]), ico(1)[1]], smooth=True)
    if no: b.art('house_no', y1 + .1, y1 + .32, z0 + 1.62, z0 + 1.73, .02)
def bulb(b, x, y, z, W=45, col=WARM, arm=.28):
    b.box('sw:black', (.02, .09, .09), (x + .01, y, z + .12), .006); b.tube('sw:dgrey', [(x + .02, y, z + .12), (x + arm * .6, y, z + .16), (x + arm, y, z + .12), (x + arm, y, z + .05)], .009, 6)
    b.lathe('sw:white', [(.02, .06), (.05, .05), (.13, .0), (.125, -.004), (.045, .04)], 14, (x + arm, y, z)); V, F = ico(2); b.add('EMIT_bulb', V * [.032, .032, .042] + [x + arm, y, z - .005], F, smooth=True); light(b, (x + arm + .02, y, z - .1), W, col, .05)
def tubelight(b, y, z, W=130, x=.0, col=COOL):
    b.box('sw:white', (.05, 1.24, .05), (x + .03, y, z), .008); b.rod('EMIT_tube', (x + .075, y - .58, z), (x + .075, y + .58, z), .016, 8, True); light(b, (x + .5, y, z - .1), W, col, .3)
def tank(b, x, y, z, r=.52, h=1.15, m='T_painted_metal__black', stand=True):
    if stand:
        for i in (-1, 1): b.box('T_brick_red__rur', (r * 2.1, .23, .32), (x, y + i * r * .55, z + .16), .008)
        b.box('T_concrete__slate', (r * 2.3, r * 2.2, .06), (x, y, z + .35), .01); z += .38
    p = [(0, 0), (r * .96, 0), (r, .03)]
    for k in range(5): q = .1 + (h * .72 - .1) * k / 5; d = (h * .72 - .1) / 5; p += [(r, q), (r * 1.035, q + d * .2), (r * 1.035, q + d * .55), (r, q + d * .75)]
    p += [(r, h * .72), (r * .9, h * .82), (r * .55, h * .9), (r * .36, h * .92), (r * .36, h * .97), (r * .39, h * .975), (r * .39, h), (0, h * 1.03)]; b.lathe(m, p, 28, (x, y, z), .6)
    b.art('house_no', 0, .001, 0, .001) if False else None
    b.tube('sw:white', [(x + r * .9, y + .1, z + .08), (x + r + .16, y + .1, z + .08), (x + r + .16, y + .1, z - .34), (x + r + .9, y + .1, z - .34)], .02, 8); b.tube('sw:white', [(x - r * .2, y + r * .9, z + h * .66), (x - r * .2, y + r + .1, z + h * .66), (x - r * .2, y + r + .1, z - .36)], .016, 8)
def clothesline(b, p0, p1, regs, seed=0, post=None):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    if post:
        for p in (p0, p1): b.tube(post, [(p[0], p[1], p[2] - 1.75), (p[0] + .02, p[1], p[2] - .8), (p[0], p[1], p[2] + .08)], [.035, .03, .025], 7)
    t = np.linspace(0, 1, 17); L = np.linalg.norm(p1 - p0); f = lambda u: p0 + (p1 - p0) * np.asarray(u)[..., None] - np.array([0, 0, 1]) * (.05 * L * 4 * np.asarray(u) * (1 - np.asarray(u)) * .5)[..., None]; b.tube('sw:lwood', f(t), .006, 4); rs = random.Random(seed); u = .06
    for i, (r, w, d) in enumerate(regs):
        if u + w / L > .97: break
        b.cloth(r, f(u), f(u + w / L), d, max(5, int(w * 9)), 7, .05, seed * 7 + i, fold=d * rs.uniform(.35, .9)); [b.box('sw:red', (.02, .012, .06), f(v) + [0, 0, .0]) for v in (u + .02, u + w / L - .02)]; u += w / L + rs.uniform(.03, .08)
def pot(b, x, y, z=0, r=.17, m='sw:steel', kind=0):
    P = {0: [(0, 0), (.45, 0), (.8, .25), (1, .7), (.95, 1.1), (.62, 1.45), (.42, 1.55), (.42, 1.7), (.6, 1.82), (.58, 1.86), (.36, 1.72), (.3, 1.5)], 1: [(0, 0), (.7, 0), (.86, 1.5), (.94, 1.52), (.94, 1.6), (.82, 1.6), (.66, .08), (0, .06)]}[kind]; b.lathe(m, [(p * r, q * r) for p, q in P], 14 if r > .1 else 8, (x, y, z), .5)
    if kind: b.tube('sw:steel', [(x, y - r * .9, z + r * 1.5), (x + r * .7, y - r * .5, z + r * 1.35), (x + r * .95, y, z + r * 1.2), (x + r * .7, y + r * .5, z + r * 1.35), (x, y + r * .9, z + r * 1.5)], .006, 4)
def stairs(b, n, rise, run, w, m='T_concrete_worn__rur', rail='sw:blue', waist=.14):
    """Climbs along -X from x=0 (local), centred on y."""
    for i in range(n): b.box(m, (run + .03, w, rise), (-(i + .5) * run, 0, (i + .5) * rise), .012)
    b.extrude(m, [(0, 0), (-n * run, n * rise - rise), (-n * run, n * rise - rise - waist * 1.6), (-waist * 2.2, 0)], -w / 2 + .02, w / 2 - .02, 'y')
    for i in range(0, n + 1, 3): b.rod(rail, (-i * run - .05, w / 2 - .05, i * rise + .0), (-i * run - .05, w / 2 - .05, i * rise + .95), .012, 6)
    for h in (.5, .95): b.tube(rail, [(-.05, w / 2 - .05, h), (-n * run, w / 2 - .05, n * rise + h)], .015 if h > .6 else .008, 6)
def dish(b, x, y, z, rz=.5):
    with b.at(x, y, z, rz=rz):
        b.tube('sw:dgrey', [(0, 0, 0), (0, 0, .5)], .022, 8)
        with b.at(.03, 0, .55, ry=.85): r = np.linspace(0, .33, 6); pr = [(q, .55 * q * q) for q in r]; b.lathe('sw:steel', pr[::-1], 24); b.lathe('sw:grey', [(q, z - .008) for q, z in pr], 24)
        b.tube('sw:dgrey', [(.2, 0, .3), (.5, 0, .72)], .009, 6); b.box('sw:cream', (.12, .05, .05), (.5, 0, .75), .01)
def tulsi(b, x, y, m1='sw:maroon', m2='sw:white'):
    with b.at(x, y):
        for i, (s, h, z) in enumerate(((.8, .18, 0), (.62, .14, .18), (.44, .5, .32), (.56, .08, .82), (.5, .18, .9))): b.box(m1 if i % 2 == 0 else m2, (s, s, h), (0, 0, z + h / 2), .015)
        b.art('kolam', -.18, .18, .4, .76, .223); n = 70; a = np.random.rand(n) * 6.28; P = np.c_[np.cos(a) * .05, np.sin(a) * .05, np.full(n, 1.06) + np.random.rand(n) * .3]; b.blades('s2:leaf', P, np.c_[np.cos(a) * .16, np.sin(a) * .16, np.random.uniform(.06, .26, n)], .05, .2, .5, 2)
def tuft(b, pts, h=.25, m='s2:straw', n=9, w=.012):
    pts = np.repeat(np.asarray(pts, float), n, 0); k = len(pts); a = np.random.rand(k) * 6.28; s = np.random.uniform(.15, .55, k); hh = h * np.random.uniform(.5, 1.2, k); b.blades(m, pts + np.c_[np.random.randn(k, 2) * h * .12, np.zeros(k)], np.c_[np.cos(a) * s * hh, np.sin(a) * s * hh, hh], w, .22, .8, 2)
def ground_ring(L, D, n, m=.15, rs=random):
    o = []
    for _ in range(n):
        q = rs.random(); s = rs.choice((-1, 1))
        o.append((s * (D / 2 + rs.random() * m), (q - .5) * L, 0) if rs.random() < L / (L + D) else ((q - .5) * D, s * (L / 2 + rs.random() * m), 0))
    return o
def walls4(b, L, D, H, t, ops, mo, mi, z0, cell=.6, inner=True):
    for side, (x, y, r, n) in dict(front=(D / 2, 0, 0, L), left=(0, L / 2, PI / 2, D), back=(-D / 2, 0, PI, L), right=(0, -L / 2, -PI / 2, D)).items():
        with b.at(x, y, 0, rz=r): b.wall(n, H, t, ops.get(side, []), mo, mi, cell, z0, inner)
@contextmanager
def face(b, side, L, D):
    x, y, r = dict(front=(D / 2, 0, 0), left=(0, L / 2, PI / 2), back=(-D / 2, 0, PI), right=(0, -L / 2, -PI / 2))[side]
    with b.at(x, y, 0, rz=r): yield b
def slab(b, m, x0, x1, y0, y1, z0, z1, bev=.015, step=.8, under=None):
    b.box(m, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bev)
    if step:   # finer top and underside so the baked light has samples
        nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step)); G = np.stack(np.meshgrid(np.linspace(x0 + bev, x1 - bev, nx + 1), np.linspace(y0 + bev, y1 - bev, ny + 1), indexing='ij'), -1)
        b.grid(m, np.dstack([G, np.full(G.shape[:2], z1 + .003)]), None, False); b.grid(under or m, np.dstack([G, np.full(G.shape[:2], z0 - .003)]), None, False, True)
def grime4(b, L, D, z0, H, sides=('front', 'left', 'back', 'right'), splash=.95, streak=.9, off=0):
    for i, sd in enumerate(sides):
        with face(b, sd, L, D):
            n = L if sd in ('front', 'back') else D; b.grime('splash', -n / 2, n / 2, z0, z0 + splash, .013, 5.3, off=off + i * 1.7)
            if streak: b.grime('streak', -n / 2, n / 2, z0 + H - streak, z0 + H, .014, 4.7, off=off + i * 2.3)
def tiles(b, W, S, m1='T_plaster__terracotta', m2='T_plaster__terradark', tw=.275, tl=.36, dark=.16, seed=0):
    """Interlocking Mangalore-type tiles modelled one by one. Local: y across [-W/2,W/2], x runs DOWN the slope 0..S in the x-y plane, z out."""
    rs = np.random.RandomState(seed); nx, ny = int(S / tl), int(W / tw); i, j = [q.ravel() for q in np.meshgrid(range(nx), range(ny), indexing='ij')]; n = len(i); wav = .02 * np.sin(j * .31 + seed) + .012 * np.sin(i * .9 + j * .17); py = np.array([0, .22, .5, .78, .985]); ph = np.array([.012, .042, .010, .042, .0]); x0 = i * S / nx; y0 = -W / 2 + j * W / ny; yaw = rs.randn(n) * .008; dz = rs.randn(n) * .004 + wav; dx = rs.randn(n) * .008
    V = np.zeros((n, 15, 3)); wy = py * W / ny
    for r, (x, h) in enumerate(((-.02, .0), (S / nx + .025, .034), (S / nx + .025, .012))): V[:, r * 5:r * 5 + 5, 0] = x0[:, None] + x + dx[:, None] + yaw[:, None] * wy * 3; V[:, r * 5:r * 5 + 5, 1] = y0[:, None] + wy; V[:, r * 5:r * 5 + 5, 2] = ph * (1 if r < 2 else .9) + h + dz[:, None]
    q = np.array([[r * 5 + k, r * 5 + k + 5, r * 5 + k + 6, r * 5 + k + 1] for r in (0, 1) for k in range(4)]); tr = np.array([[0, .18], [.7, .7]]); N = np.zeros((15, 3)); sl = np.gradient(ph, wy); N[:, 1] = np.tile(-sl * .8, 3); N[:, 2] = 1; N[10:] = [1, 0, .1]; N = nrm(N); LN = np.concatenate([N[q[k]] if k < 4 else np.tile([1., 0, 0], (4, 1)) for k in range(8)])
    dk = rs.rand(n) < dark
    for m, sel in ((m1, ~dk), (m2, dk)):
        k = sel.sum()
        if k: v = V[sel].reshape(-1, 3); F = (np.arange(k)[:, None, None] * 15 + q).reshape(-1, 4); ofs = np.repeat(rs.rand(k, 2) * 3, 32, 0); L = F.ravel(); b.add(m, v, F, np.tile(LN, (k, 1)), v[L][:, :2] + ofs)
def corrugated(b, W, S, m='T_rust__rur', pitch=.076, amp=.010, sheet=.8, seed=0, two=True, nx=None):
    """Corrugated sheets with overlaps; local frame as tiles()."""
    rs = np.random.RandomState(seed); ns = max(1, round(W / sheet)); w = W / ns
    for k in range(ns):
        c = round(w / pitch); ny = c * 3; y = np.linspace(-.02, w + .02, ny + 1); x = np.linspace(rs.uniform(-.03, .03), S + rs.uniform(-.02, .07), nx or max(3, round(S / .8))); X, Y = np.meshgrid(x, y, indexing='ij'); Zz = amp * np.sin(Y / w * c * 2 * PI) + (k % 2) * .007 + .006 * np.sin(X * 2 + k) + (rs.rand() * .01); P = np.stack([X, Y - W / 2 + k * w, Zz], -1); b.grid(m, P)
        if two: b.grid(m, P - [0, 0, .003], flip=True)
        for xx in np.linspace(.15, S - .1, 3): [b.lathe('sw:steel', [(.014, 0), (.012, .008), (0, .012)], 4, (xx, -W / 2 + k * w + yy, amp + .004)) for yy in (w * .5,)]
def thatch(b, A, Bb, C, Dd, th=.22, m='T_thatch__rur', mb='T_thatch__blades', n=700, ln=.5, w=.022, seed=0, nu=14, nv=8, fringe=1., courses=5):
    """One roof plane: eave A->B, ridge D->C. Lumpy stepped courses, loose straws, thick ragged eave."""
    A, Bb, C, Dd = [np.asarray(q, float) for q in (A, Bb, C, Dd)]; U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv * courses // 2 * 2 + 1), indexing='ij'); f = lambda u, v: (A * (1 - u)[..., None] + Bb * u[..., None]) * (1 - v)[..., None] + (Dd * (1 - u)[..., None] + C * u[..., None]) * v[..., None]; nn = nrm(np.cross(Bb - A, (Dd + C - A - Bb) / 2)); nn = nn if nn[2] > 0 else -nn; dn = nrm((A + Bb - Dd - C) / 2); P = f(U, V); L = np.linalg.norm((A + Bb - Dd - C) / 2)
    st = 1 - ((V * courses) % 1); h = th * (.72 + .28 * st) + (fbm(P * 2.3 + seed, 4) - .5) * .16; P1 = P + h[..., None] * nn; P1[:, 0] += dn * (.03 + .1 * vnoise(P[:, 0] * 5))[:, None]; fl = np.dot(np.cross(Bb - A, Dd - A), nn) < 0; b.grid(m, P1, None, True, fl); lo = P - nn * .01; b.grid(m, lo, None, True, not fl); e = np.stack([P1[:, 0], P1[:, 0] * .5 + lo[:, 0] * .5 + dn * .03, lo[:, 0]], 1); b.grid(m, e, None, True, not fl)
    rs = np.random.RandomState(seed); k = n; u, v = rs.rand(k), rs.rand(k); v = (np.floor(v * courses) + rs.rand(k) * .35) / courses + .02; p = f(u, v) + nn * (th * .95 + rs.rand(k) * .03)[:, None]; al = nrm(Bb - A); d = dn + al * rs.randn(k)[:, None] * .22 + nn * rs.uniform(-.02, .16, k)[:, None]; np.random.seed(seed); b.blades(mb, p, d * (ln * rs.uniform(.5, 1.2, k))[:, None], w, .06, 1.2)
    k = int(n * .8 * fringe); u = rs.rand(k); p = f(u, np.full(k, .03)) + nn * (rs.rand(k) * th * 1.05)[:, None]; d = dn * .9 - Z_ * .35 + al * rs.randn(k)[:, None] * .16; b.blades(mb, p, d * (ln * rs.uniform(.45, 1., k))[:, None], w, .15, .8)
def interior(b, L, D, H, z0, t, m='T_plaster__int', floor='T_concrete__redoxide', W=130, part=None, col=COOL):
    b_ = b; x, y = D / 2 - t, L / 2 - t; n = 6; G = np.stack(np.meshgrid(np.linspace(-x, x, n + 1), np.linspace(-y, y, n + 3), indexing='ij'), -1); b.grid(floor, np.dstack([G, np.full(G.shape[:2], z0 + .004)]), None, False); b.grid('T_plaster__white', np.dstack([G, np.full(G.shape[:2], z0 + H - .004)]), None, False, True)
    if part is not None: b.box(m, (2 * x, .1, H - .01), (0, part, z0 + H / 2))
    cs = [((part if part is not None else -y) + y) / 2] + ([(-y + part) / 2] if part is not None else [])
    for i, yc in enumerate(cs):
        with b.at(-x, yc): tubelight(b, 0, z0 + H - .55, W, .0, col if i == 0 else WARM); b.art('calendar', .75, 1.0, z0 + 1.5, z0 + 1.9, .01); b.box('sw:dgrey', (.4, .9, .5), (.22, -.6, z0 + .25), .02); b.box('sw:wood', (.25, 1.3, .03), (.13, -.4, z0 + 1.45), .004); [pot(b, .13, -.9 + k * .22, z0 + 1.465, .07, ['sw:steel', 'sw:copper'][k % 2]) for k in range(5)]
