"""The urban props themselves. Each function takes a level of detail (0,1,2) and returns a mesh builder. Origin on the ground, front +X, metres."""
from parts import *
def G(x, y, z=0): return Fr((x, y, z), (1, 0, 0), (0, 0, 1), (0, -1, 0))  # box frame: a = +x, b = up, c = -y
def bx(m, x0, x1, y0, y1, z0, z1, P, ch=0., skip='', front=None): m.box(G(0, 0), x0, x1, z0, z1, -y1, -y0, P, ch, skip, front)
def apron(m, L, D, e=1.1, z=.14, P=None):
    """Plinth protection slab; its top is a grid at LOD0 so baked light pools and contact shadow show on it."""
    P = P or conc(); X, Y = D / 2 + e, L / 2 + e; bx(m, -X, X, -Y, Y, -.3, z, P, ch=.03, skip='d' if m.lv else 'dU'); f = Fr((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    if m.lv == 0:
        X -= .03; Y -= .03; xs = sorted({-X, X, *np.linspace(D / 2 - 1.5, X, 4), *np.linspace(-X, -D / 2 + 1.5, 4)}); ny = int(2 * Y / 1.6); ys = np.linspace(-Y, Y, ny + 1)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]): m.quad(f, a, b, c, d, 0, conc())
def porch(m, fr, uc, B, W, lamp=True, d=2.6, w=3.4):
    if m.lv < 2:
        m.box(fr, uc - w / 2, uc + w / 2, 2.6, 2.85, 0, d, B, ch=.03, skip='b'); [m.box(fr, a - .13, a + .13, .1, 2.6, d - .35, d - .09, W, ch=.02, skip='ud') for a in (uc - w / 2 + .2, uc + w / 2 - .2)]
        for i in range(3): m.box(fr, uc - 1.2, uc + 1.2, .1 if i == 0 else .1 + i * .15, .1 + (i + 1) * .15, 0, 1.1 - i * .32, conc(), ch=.012, skip='bd')
        m.box(fr, uc - .3, uc + .3, 2.5, 2.56, d * .5 - .04, d * .5 + .04, glow('tube'))
    if lamp: m.lamps.append(('POINT', fr.p(uc, 2.3, d * .5), 60, (.9, .95, 1)))
def basic_sides(L, D, H, z0, floors, m, key, st, front, back, sides, gf=None, gb=None, gs=None):
    facade(m, side(D / 2, 0, '+x'), front, z0, H, (*key, 'f'), st, gf) if False else facade(m, side(D / 2, 0, '+x'), front, floors, z0, H, (*key, 'f'), st, gf)
    facade(m, side(-D / 2, 0, '-x'), back, floors, z0, H, (*key, 'b'), st, gb)
    for d, s_ in (('+y', 1), ('-y', -1)): facade(m, side(0, s_ * L / 2, d), sides, floors, z0, H, (*key, d), st, gs)

def apt_mumbai_a(lv):
    """Ground plus seven, 1980s housing society slab: 26 m x 12.5 m."""
    m = MB(lv); L, D, H, n = 26., 12.5, 2.95, 8; st = dict(wall='W_cream', band=band('W_brown'), lit=.6, grille=.72, ac=.34, rows=(5, 3, 1), row0='dado', dishes=5, bw=2.6, bd=1.15, balw='W_white'); z0 = .15; key = ('apta',); apron(m, L, D)
    fs = [(-13, -8.2, 0, [(-10.6, 'W')]), (-8.2, -4.8, .9, [(-6.5, 'E')]), (-4.8, -1.9, 0, [(-3.3, 'w')]), (-1.9, 1.9, 1.5, [(0, 'J')]), (1.9, 4.8, 0, [(3.3, 'w')]), (4.8, 8.2, .9, [(6.5, 'E')]), (8.2, 13, 0, [(10.6, 'W')])]
    gf = [[(-10.6, 'W')], [(-6.5, 'W')], [(-3.3, 'w')], [(0, 'D')], [(3.3, 'w')], [(6.5, 'W')], [(10.6, 'W')]]
    bs = [(-13, -5, 0, [(-11, 'W'), (-7.8, 'w'), (-5.9, 't')]), (-5, 5, .7, [(-3.4, 'w'), (-1.6, 't'), (1.6, 't'), (3.4, 'w')]), (5, 13, 0, [(5.9, 't'), (7.8, 'w'), (11, 'W')])]
    sd = [(-6.25, 6.25, 0, [(-3.6, 'W'), (.2, 't'), (3.4, 'W')])]; st['segst'] = {3: {}}
    basic_sides(L, D, H, z0, n, m, key, st, fs, bs, sd, gf); T = z0 + n * H; corners(m, L, D, z0, T, st['band']); roof(m, L, D, T, key, st, 6)
    f = side(D / 2, 0, '+x'); porch(m, f.at(0, 0, 1.5), 0, st['band'], wall('W_cream', 'clean')); b = side(-D / 2, 0, '-x')
    for a, c in ((-5.3, .1), (5.3, .1), (-2.4, .82), (2.4, .82), (-9.4, .1), (9.4, .1)): pipe(m, b, a, .1, T + .6, H, c + .02, .06, 'pvc' if a < 0 else 'pvc2')
    for a in (-8.6, 8.6): pipe(m, f, a, .1, T, H, .12, .05, 'pvc')
    for d in ('+y', '-y'): pipe(m, side(0, L / 2 * (1 if d == '+y' else -1), d), 1.2, .1, T, H, .1, .055, 'rust2')
    if lv < 2: m.box(f, -12.3, -11.2, 1.1, 2.0, 0, .16, sw('grey'), ch=.015, front=cell('meter'))
    return m
def apt_mumbai_b(lv):
    """Ground plus thirteen rehabilitation block: small flats, tight windows, everything on show: 30 m x 14 m."""
    m = MB(lv); L, D, H, n = 30., 14., 2.85, 14; st = dict(wall='W_peach', band=band('W_teal'), lit=.66, grille=.8, ac=.2, rows=(6, 3, 1), row0='dado', dishes=9, bw=2.3, bd=.95, balw='W_white'); z0 = .15; key = ('aptb',); apron(m, L, D)
    u = [-13.2, -10.6, -7.8, -4.9, -2.6]; fs = [(-15, -9.2, 0, [(-13.4, 'w'), (-10.7, 'W')]), (-9.2, -6.2, .8, [(-7.7, 'W')]), (-6.2, -1.7, 0, [(-4.8, 'w'), (-2.7, 't')]), (-1.7, 1.7, 1.1, [(0, 'J')]), (1.7, 6.2, 0, [(2.7, 't'), (4.8, 'w')]), (6.2, 9.2, .8, [(7.7, 'W')]), (9.2, 15, 0, [(10.7, 'W'), (13.4, 'w')])]
    fs = [(a, b, o, [(q, 'E') if t == 'W' and o == 0 and abs(q) > 10 else (q, t) for q, t in ba]) for a, b, o, ba in fs]; st['segst'] = {1: dict(wall='W_teal2'), 5: dict(wall='W_teal2'), 3: dict(wall='W_white')}
    gf = [[(-13.2, 'w'), (-10.8, 'w')], [(-7.7, 'W')], [(-4.8, 'w')], [(0, 'D')], [(4.8, 'w')], [(7.7, 'W')], [(10.8, 'w'), (13.2, 'w')]]
    bs = [(-15, -8, .6, [(-13, 'w'), (-10.4, 'w')]), (-8, -5.6, 0, [(-6.8, 't')]), (-5.6, 5.6, .6, [(-4.2, 'w'), (-2, 'w'), (2, 'w'), (4.2, 'w')]), (5.6, 8, 0, [(6.8, 't')]), (8, 15, .6, [(10.4, 'w'), (13, 'w')])]; sd = [(-7, -1.2, 0, [(-5.2, 'w'), (-2.6, 'w')]), (-1.2, 1.2, .5, [(0, 't')]), (1.2, 7, 0, [(2.6, 'w'), (5.2, 'w')])]
    basic_sides(L, D, H, z0, n, m, key, st, fs, bs, sd, gf); T = z0 + n * H; corners(m, L, D, z0, T, band('W_teal')); st['room'] = (.5, 0); roof(m, L, D, T, key, st, 9)
    f = side(D / 2, 0, '+x'); porch(m, f.at(0, 0, 1.1), 0, st['band'], wall('W_white', 'clean')); b = side(-D / 2, 0, '-x')
    for a in (-7.6, -6.9, -6.1, 6.1, 6.9, 7.6): pipe(m, b, a, .1, T + .5, H, .1, .06, 'pvc' if a % 1 else 'rust2')
    for a in (-3.7, 3.7, -5.9, 5.9): pipe(m, f, a, .1, T, H, .1, .055, 'pvc2')
    for d, s_ in (('+y', 1), ('-y', -1)):
        g = side(0, s_ * L / 2, d); [pipe(m, g, a, .1, T, H, .1, .055, 'pvc') for a in (-1.5, 1.5)]
    return m
def apt_mumbai_c(lv):
    """Podium parking plus nineteen floors, newer tower: 24 m x 19 m, 66 m."""
    m = MB(lv); L, D, H, n = 24., 19., 3.0, 19; st = dict(wall='W_white', band=band('W_slate'), lit=.55, grille=.22, ac=.42, rows=(1, 2, 6), row0='clean', dishes=4, rail='glass', bw=3.0, bd=1.5, bandd=.05, chajja=1); z0 = 6.6; key = ('aptc',); apron(m, L + 6, D + 6)
    # podium with parking slots
    for d, x, y, l in (('+x', D / 2 + 2, 0, L + 4), ('-x', -D / 2 - 2, 0, L + 4), ('+y', 0, L / 2 + 2, D + 4), ('-y', 0, -L / 2 - 2, D + 4)):
        f = side(x, y, d); k = int(l // 3.4)
        for fl in range(2):
            z = .15 + fl * 3.2; hs = [(-l / 2 + .7 + i * (l - 1.0) / k, -l / 2 + .1 + (i + 1) * (l - 1.0) / k, z + (1.0 if fl or i != k // 2 else .02), z + 2.6) for i in range(k)]; m.holes(f, -l / 2, l / 2, z, z + 3.2, hs, wall('W_slate2', 'patch', fl * 3, z), .3)
            for h in hs: m.quad(f, *h, -.3 if lv < 2 else 0, sw('tank')); lv < 2 and m.quad(f, h[0], h[1], h[2], h[2] + .9 if h[2] > z + .5 else h[3], -.04, cell('krail' if h[2] > z + .5 else 'kmesh', 'K', 0))
            if lv == 0: [m.box(f, h[0] + .8, h[1] - .8, z + 2.45, z + 2.5, -.28, -.22, glow('tube')) for h in hs[::2]]
        m.box(f, -l / 2 - .1, l / 2 + .1, 6.35, 7.3, -.2, .12, wall('W_white', 'heavy', 1, 4.3), ch=.03)
    slab(m, L + 4, D + 4, 6.6)
    if lv < 2:
        for k in range(18): r = rng('pod', k); s_ = r.choice((-1, 1)); pot(m, G(0, 0), r.uniform(-10, 10), 6.6, -s_ * (L / 2 + 1), ('pod', k), 2.4)
    fs = [(-12, -7.4, 0, [(-9.7, 'W')]), (-7.4, -3.4, .6, [(-5.4, 'B')]), (-3.4, 3.4, 0, [(-1.9, 'w'), (0, 't'), (1.9, 'w')]), (3.4, 7.4, .6, [(5.4, 'B')]), (7.4, 12, 0, [(9.7, 'W')])]; st['segst'] = {1: dict(wall='W_ochre'), 3: dict(wall='W_ochre')}
    bs = [(-12, -4, 0, [(-9.8, 'W'), (-6, 'w')]), (-4, 4, .8, [(-2.4, 'w'), (0, 'J'), (2.4, 'w')]), (4, 12, 0, [(6, 'w'), (9.8, 'W')])]; sd = [(-9.5, -2, 0, [(-6.8, 'W'), (-3.6, 'w')]), (-2, 2, .5, [(0, 'w')]), (2, 9.5, 0, [(3.6, 'w'), (6.8, 'W')])]
    basic_sides(L, D, H, z0, n, m, key, st, fs, bs, sd); T = z0 + n * H; corners(m, L, D, z0, T, wall('W_slate2', 'clean'), .5, .12); st['room'] = (0, 0); roof(m, L, D, T, key, st, 3, ph=1.2)
    # crown: portal frames over the front bays
    B = wall('W_ochre', 'clean', 0, T + 1)
    for u_ in (-5.4, 5.4): [m.box(side(D / 2, 0, '+x'), u_ + a, u_ + a + .5, T, T + 3.7, -1.2, .75, B, ch=.04) for a in (-2.2, 1.7)]; m.box(side(D / 2, 0, '+x'), u_ - 2.2, u_ + 2.2, T + 3.7, T + 4.3, -1.2, .75, B, ch=.04)
    b = side(-D / 2, 0, '-x'); [pipe(m, b, a, 6.7, T, H, .1, .06, 'pvc') for a in (-4.4, 4.4)]; bx(m, -.1, .1, 1, 1.2, T + 5, T + 9, sw('galv'), skip='d'); bx(m, -.18, .18, .92, 1.28, T + 9, T + 9.4, glow('red'), ch=.05); return m
def chawl_a(lv):
    """Three storeyed chawl with common galleries on the front, timber posts and a clay tile roof: 32 m x 9.5 m."""
    m = MB(lv); L, D, H, n = 32., 7.6, 3.1, 4; gal = 1.9; key = ('chawl',); st = dict(wall='W_blue', band=band('W_cream'), lit=.65, grille=.5, ac=.06, rows=(4, 5, 1), row0='dado', chajja=1); z0 = .3; apron(m, L, D + 2 * gal, .5, .3); T = z0 + n * H; nb = 9; pw = L / nb; fr = side(D / 2, 0, '+x'); wd = sw('wood')
    for k in range(n):
        z = z0 + k * H; r = rng('ch', k); W = wall('W_blue', ('dado', 'patch', 'heavy', 'patch')[k], k * 5, z); hs = []
        for i in range(nb):
            u = -L / 2 + (i + .5) * pw; key2 = ('ch', k, i); hs += [(u - 1.35, u - .4, z + .02, z + 2.15), (u + .1, u + 1.3, z + .9, z + 2.1)]; dp = -.14 if lv < 2 else 0; q = r.random()
            m.quad(fr, u - 1.35, u - .4, z + .02, z + 2.15, dp, cell(f'door{r.randrange(8)}') if q < .6 else cell(f'slide{r.choice((0, 1, 3))}', 'E')); m.pane(fr, u + .1, u + 1.3, z + .9, z + 2.1, pane_name(key2, .65), .14, 'wood' if lv == 0 else None)
            if lv == 0:
                grille(m, fr, u + .1, u + 1.3, z + .9, z + 2.1, 0, k < 3); m.box(fr, u - 1.42, u - 1.35, z, z + 2.2, 0, .04, wd, skip='b'); m.box(fr, u - .4, u - .33, z, z + 2.2, 0, .04, wd, skip='b'); m.box(fr, u - 1.45, u - .3, z + 2.15, z + 2.24, 0, .05, wd, ch=.01, skip='b')
                if r.random() < .45: m.rev(fr.p(u + 1.55, z, .3), [(.24, 0), (.28, .1), (.28, .42), (.3, .45), (.28, .5), (.28, .8), (.26, .85), (.02, .86)], 12, sw(r.choice(['bluedrum', 'bluedrum', 'black', 'tank'])))
                if r.random() < .4: m.box(fr, u - .15, u + .4, z, z + .45, .1, .5, sw(r.choice(['wood', 'red', 'cream', 'green'])), ch=.015)
                if r.random() < .5: m.box(fr, u - .3, u + .3, z + 2.45, z + 2.49, .02, .07, glow('tube' if r.random() < .6 else 'bulb'))
        m.holes(fr, -L / 2, L / 2, z, z + H, hs, W, .14)
        if k: # gallery floor, beam, brackets, railing, washing
            m.box(fr, -L / 2, L / 2, z - .16, z + .02, 0, gal, conc(off=k * 3), ch=.02, skip='b'); m.box(fr, -L / 2, L / 2, z - .36, z - .1, gal - .16, gal + .03, wd, ch=.015, skip='u')
            for i in range(nb): u0 = -L / 2 + i * pw; railing(m, fr, u0 + .08, u0 + pw - .08, z + .02, z + 1.0, gal - .06, k < 3 and lv == 0, ('green', 'wood', 'brown')[k % 3])
            for i in range(nb):
                u0 = -L / 2 + i * pw; washing(m, fr, u0 + .15, u0 + pw - .15, z + (1.02 if r.random() < .45 else 2.35), gal + .06, ('chw', k, i), .72, True) if r.random() < .72 else None
                if r.random() < .3: [pot(m, fr, u0 + .4 + j * .35, z + .02, gal - .3, ('chp', k, i, j)) for j in range(3)]
            for s_ in (-1, 1): railing(m, Fr(fr.p(s_ * (L / 2 - .05), 0, 0), fr.w, fr.v, fr.u * s_), 0, gal - .1, z + .02, z + 1., 0, k < 3 and lv == 0, 'wood')
        m.lamps += [('POINT', fr.p(-L / 2 + (i + .5) * pw * 1.8, z + 2.4, .7), 22, (1, .85, .6) if (i + k) % 3 else (.85, .95, 1)) for i in range(5)]
        for i in range(nb + 1): # posts with capitals
            u = max(-L / 2 + .1, min(L / 2 - .1, -L / 2 + i * pw)); m.box(fr, u - .08, u + .08, z + .02, z + H - .36, gal - .15, gal + .01, wd, ch=.02, skip='ud')
            if lv == 0:
                m.box(fr, u - .12, u + .12, z + .02, z + .25, gal - .19, gal + .05, wd, ch=.015); m.box(fr, u - .13, u + .13, z + H - .52, z + H - .36, gal - .2, gal + .06, wd, ch=.02)
                for s_ in (-1, 1): m.bar(fr.p(u, z + H - .85, gal - .07), fr.p(u + s_ * .5, z + H - .36, gal - .07), .035, wd)
    # rear and ends
    st2 = dict(st, wall='W_blue'); facade(m, side(-D / 2, 0, '-x'), [(-16, -9, 0, [(-14, 'w'), (-10.8, 'w')]), (-9, 9, 0, [(-7, 'w'), (-3.5, 'w'), (0, 'w'), (3.5, 'w'), (7, 'w')]), (9, 16, 1.6, [(10.6, 't'), (12, 't'), (13.2, 't'), (14.6, 't')])], n, z0, H, ('chb',), st2)
    for d, s_ in (('+y', 1), ('-y', -1)): facade(m, side(0, s_ * L / 2, d), [(-D / 2, D / 2, 0, [(-1.6, 'w'), (1.6, 'w')])], n, z0, H, ('chs', d), st2)
    b = side(-D / 2, 0, '-x'); [pipe(m, b.at(0, 0, 1.6), a, .1, T, H, .09, .06, 'rust2') for a in (9.6, 11.3, 13.9, 15.4)]; [pipe(m, b, a, .1, T, H) for a in (-12.4, -5.2, 5.2)]
    # pitched tile roof with overhang over the gallery
    x0, x1, xr = -D / 2 - .7, D / 2 + gal + .55, .6; zr = T + 2.5; tl = tile('T_roof_tile_clay__urb'); y0, y1 = -L / 2 - .5, L / 2 + .5; ny = (16, 6, 1)[lv]; ze = T - .12
    for xa, xb in ((x1, xr), (x0, xr)):
        for j in range(ny):
            ya, yb = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny; p = [(xa, ya, ze), (xa, yb, ze), (xb, yb, zr), (xb, ya, zr)]; sl = math.hypot(xa - xb, zr - ze); n_ = np.array(((zr - ze) * (1 if xa > xb else -1), 0, abs(xa - xb))) / sl
            m.free(p, tl, n_, uvs=[(ya, 0), (yb, 0), (yb, sl), (ya, sl)]); lv < 2 and m.free([np.array(q) - n_ * .1 for q in p], sw('wood'), -n_)
        m.box(Fr((xa, 0, ze), (0, 1, 0), (0, 0, 1), (1, 0, 0)), y0, y1, -.16, .06, -.02, .02, wd, ch=.008)
        if lv == 0: [m.bar((xa - (xa - xb) * .02, y, ze - .1), (xa - (xa - xb) * .35, y, ze + (zr - ze) * .35 - .1), .04, wd) for y in np.arange(y0 + .3, y1, .8)]
    if lv == 0:
        for y in np.arange(y0, y1, .36): m.bar((xr, y, zr + .02), (xr, y + .4, zr + .035), .13, sw('terra'), 6)
    for s_ in (-1, 1): y = s_ * L / 2; m.free([(-D / 2, y, T), (D / 2, y, T), (xr, y, zr - .15)], wall('W_blue', 'heavy', 0, T), (0, s_, 0), uvs=[((a + 9) / 16, 1 - (3.1 - b) / 16) for a, b in ((-D / 2, 0), (D / 2, 0), (xr, zr - .15 - T))])
    for i in range(4): dish(m, (x1 - 1.2 - i * .3, -12 + i * 7.5, T + .5), 1.9)
    for i in range(3): btank(m, (-D / 2 - .9, 10.6 + i * 1.6, T + .05), 1.1)
    m.quad(Fr((-D / 2 - 1.6, 9, T + .02), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 1.6, 0, 7, 0, conc()); return m
def shopfronts(m, fr, a0, a1, key, idx, z0=.35, h=3.0, wallm='W_cream', lit=.75):
    """A run of ground-floor shops: open interiors or rolling shutters, signs, awnings, steps, stock outside."""
    n = len(idx); w = (a1 - a0) / n; P = wall(wallm, 'dado', key[-1] * 3., z0 - .3); lv = m.lv; hs = []
    for i, si in enumerate(idx):
        r = rng(*key, i); u0, u1 = a0 + i * w + .22, a0 + (i + 1) * w - .22; t = z0 + 2.45; o = r.random() < lit; hs.append((u0, u1, z0, t)); uc = (u0 + u1) / 2
        if o:
            d = 1.5 if lv == 0 else .5 if lv == 1 else 0; nm = r.randrange(4); m.quad(fr, u0, u1, z0, t, -d, cell(f'shop{nm}', 'E'))
            if lv < 2:
                L_ = Fr(fr.p(u0, 0, 0), -fr.w, fr.v, fr.u); R_ = Fr(fr.p(u1, 0, -d), fr.w, fr.v, -fr.u); g = cell('goods'); m.quad(L_, 0, d, z0, t, 0, g); m.quad(R_, 0, d, z0, t, 0, g); m.quad(Fr(fr.p(u0, z0, 0), fr.u, -fr.w, fr.v), 0, u1 - u0, 0, d, 0, sw('cream')); m.quad(Fr(fr.p(u0, t, -d), fr.u, fr.w, -fr.v), 0, u1 - u0, 0, d, 0, sw('white'))
                m.box(fr, u0, u1, t - .28, t, -.3, -.02, sw('dgrey'), ch=.03); m.box(fr, uc - .6, uc + .6, t - .06, t - .02, -d * .5 - .03, -d * .5 + .03, glow('tube'))
                if lv == 0:
                    m.box(fr, u0 + .15, u1 - .9, z0, z0 + .95, -.75, -.3, sw(r.choice(['wood', 'cream', 'teal', 'red'])), ch=.02, front=None); m.box(fr, u0 + .1, u1 - .85, z0 + .95, z0 + 1., -.8, -.25, sw('cream'), ch=.01)
                    for k in range(5): m.rev(fr.p(u0 + .3 + k * .25, z0 + 1., -.5), [(.07, 0), (.08, .02), (.08, .17), (.05, .2), (.055, .23), (.01, .24)], 8, sw(r.choice(['red', 'yellow', 'orange', 'plast', 'green'])))
            m.lamps.append(('AREA', fr.p(uc, t - .15, -.35), 38, r.choice([(1, .82, .6), (.88, .95, 1)]), fr))
        else:
            m.quad(fr, u0, u1, z0, t, -.12 if lv < 2 else 0, cell(f'shut{r.randrange(8)}')); lv < 2 and m.box(fr, u0, u1, t - .02, t + .2, -.05, .16, sw('dgrey'), ch=.04)
        if lv == 0: [m.box(fr, a - .04, a + .04, z0, t, -.1, .02, sw('iron')) for a in (u0 + .02, u1 - .02)]
        s0, s1 = t + .2, t + .2 + (u1 - u0 + .3) * .235; tl = r.uniform(-.0, .1)
        if lv < 2: m.box(fr.at(0, s0, .1).pitch(-tl), u0 - .13, u1 + .13, 0, s1 - s0, 0, .14, sw(r.choice(['iron', 'alu', 'maroon', 'navy'])), ch=.015, front=cell(f'sign{si}'))
        else: m.quad(fr, u0 - .13, u1 + .13, s0, s1, .18, cell(f'sign{si}'))
        if lv == 0:
            for a in (u0 + .5, u1 - .5): m.path([fr.p(a, s1 + .02, .12), fr.p(a, s1 + .22, .35), fr.p(a, s1 + .16, .62)], .012, sw('iron')); m.rev(fr.p(a, s1 + .02, .64), [(.11, 0), (.09, .06), (.03, .12), (.01, .14)], 8, sw('white')); m.box(fr, a - .05, a + .05, s1 + .0, s1 + .03, .59, .69, glow('bulb'))
        m.lamps.append(('AREA2', fr.p(uc, s1 + .1, .75), 14, (1, .9, .72), fr))
        r = rng(*key, i, 'aw')
        if r.random() < .6 and lv < 2: # sloping awning: tarpaulin or tin
            c = r.choice(['tarp', 'tarp2', 'green', 'red', 'galv']); q = 6 if lv == 0 else 2; A = lambda k, e: fr.p(u0 - .1 + (u1 - u0 + .2) * k / q, t + .12 - e * .38 - (.05 * math.sin(k * 2.1) + (.04 if k % 2 else 0)) * e, .12 + e * 1.35)
            for k in range(q): m.free([A(k, 1), A(k + 1, 1), A(k + 1, 0), A(k, 0)], sw(c), two=True); lv == 0 and m.free([A(k, 1) - (0, 0, .16), A(k + 1, 1) - (0, 0, .16), A(k + 1, 1), A(k, 1)], sw('white' if k % 2 else c), two=True)
            if lv == 0: [m.bar(fr.p(a, t - .5, .02), fr.p(a, t - .3, 1.42), .014, sw('iron')) for a in (u0, u1)]
        if lv == 0:
            for k in range(r.randint(0, 3)): e = u0 + .3 + k * .62; col = r.choice(['wood', 'bluedrum', 'red', 'green', 'yellow']); m.box(fr, e, e + .5, .16, .16 + .32, .35, .75, sw(col), ch=.012); r.random() < .6 and m.box(fr, e + .03, e + .47, .48, .8, .37, .73, sw(r.choice(['cream', 'orange', 'yellow', 'leaf2'])), ch=.05)
            if r.random() < .5: m.quad(fr, u0 - .19, u0 + .0, z0 + 1.1, z0 + 1.4, .012, cell(f'bill{r.randrange(6)}'))
    m.holes(fr, a0, a1, 0.05, z0 + h, hs, P, .14)
    if lv < 2: m.box(fr, a0, a1, .02, z0 - .16, 0, .9, conc(), ch=.02, skip='b'); m.box(fr, a0, a1, z0 - .17, z0, 0, .5, conc(off=3), ch=.02, skip='b')
def shop_row_a(lv):
    """Six single-storey shops under one slab: 21 m x 6.5 m."""
    m = MB(lv); L, D = 21., 6.5; fr = side(D / 2, 0, '+x'); apron(m, L, D, .6, .08); shopfronts(m, fr, -L / 2, L / 2, ('sa', 1), [0, 2, 9, 5, 12, 10], h=3.65); T = 4.0; st = dict(wall='W_mint', band=conc(), lit=.4, grille=.5, ac=.1, dishes=2, chajja=1, wash=1, rows=(5, 3, 1)); W = wall('W_mint', 'heavy', 2, T - 2)
    for d, x, y, l in (('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)): f = side(x, y, d); storey(m, f, -l / 2, l / 2, .05, T - .05, [(q, 'D' if i % 3 == 1 else 't') for i, q in enumerate(np.arange(-l / 2 + 1.7, l / 2 - 1, 3.4))] if l > 9 else [], ('sab', d), dict(st, row0='patch'))
    m.box(fr, -L / 2, L / 2, T - .02, T + .16, -.1, 1.0, conc(), ch=.025); roof(m, L, D, T, ('sa',), st, 3, room=False, ph=.75)
    f = fr.at(0, 0, 0)
    if lv == 0: # rebar left for the next floor, wires
        for i in range(7):
            for dx in (-.1, .1):
                for dy in (-.1, .1): m.bar((D / 2 - .4 + dx, -L / 2 + .3 + i * (L - .6) / 6 + dy, T + .7), (D / 2 - .4 + dx * 1.3, -L / 2 + .3 + i * (L - .6) / 6 + dy * 1.4, T + 1.6 + .1 * (i % 3)), .009, sw('rust'))
            bx(m, D / 2 - .57, D / 2 - .23, -L / 2 + .13 + i * (L - .6) / 6, -L / 2 + .47 + i * (L - .6) / 6, T, T + .85, conc(), ch=.015)
    return m
def shop_row_b(lv):
    """Market building: five shops with two residential floors above: 20 m x 9 m."""
    m = MB(lv); L, D, H = 20., 9., 3.; fr = side(D / 2, 0, '+x'); apron(m, L, D, .8, .08); shopfronts(m, fr, -L / 2, L / 2, ('sb', 2), [4, 8, 1, 6, 15], h=3.8, wallm='W_ochre'); z0 = 4.15; st = dict(wall='W_ochre', band=band('W_maroon'), lit=.65, grille=.6, ac=.35, rows=(4, 4, 1), dishes=4, bw=2.8, bd=1.3, rail='bars', railc='white')
    bays = [(-8, 'W'), (-4, 'B'), (0, 'W'), (4, 'B'), (8, 'W')]; facade(m, fr, [(-10, 10, 0, bays)], 2, z0, H, ('sbf',), st)
    for d, x, y, l, ba in (('-x', -D / 2, 0, L, [(-7.5, 'W'), (-4, 't'), (-1.5, 'w'), (2, 'w'), (4.5, 't'), (7.6, 'W')]), ('+y', 0, L / 2, D, [(-2.4, 'w'), (2, 'w')]), ('-y', 0, -L / 2, D, [(-2.4, 'w'), (2, 'w')])): f = side(x, y, d); facade(m, f, [(-l / 2, l / 2, 0, ba)], 2, z0, H, ('sbb', d), st); storey(m, f, -l / 2, l / 2, .05, 4.1, [(q, 'D' if i == 2 else 'w') for i, (q, _) in enumerate(ba)] if l > 9 else [], ('sbg', d), dict(st, row0='patch'))
    T = z0 + 2 * H; corners(m, L, D, z0, T, st['band']); m.box(fr, -L / 2 - .1, L / 2 + .1, z0 - .2, z0 + .02, 0, 1.45, st['band'], ch=.03, skip='b'); st['room'] = (-1.5, 6); roof(m, L, D, T, ('sb',), st, 4); b = side(-D / 2, 0, '-x'); [pipe(m, b, a, .1, T, H) for a in (-4.8, 3.6, 5.3)]
    m.box(fr, -9.7, -9.2, z0 + .6, z0 + 4.4, .1, 1.1, sw('maroon'), ch=.02) if lv < 2 else None
    for s_, fl in ((1, 0), (-1, 1)): m.lv < 2 and m.free([fr.p(-9.45 + s_ * .26, z0 + .7, .15 if s_ < 0 else 1.05), fr.p(-9.45 + s_ * .26, z0 + 4.3, .15 if s_ < 0 else 1.05), fr.p(-9.45 + s_ * .26, z0 + 4.3, 1.05 if s_ < 0 else .15), fr.p(-9.45 + s_ * .26, z0 + .7, 1.05 if s_ < 0 else .15)], cell('sign14')) # vertical blade sign
    return m
def town_house_a(lv):
    """Two storeys, coloured plaster, outside stair, verandah: 9.5 m x 10 m."""
    m = MB(lv); L, D, H = 9.5, 10., 3.1; z0 = .5; st = dict(wall='W_pink', band=band('W_maroon'), lit=.7, grille=.7, ac=.2, rows=(2, 3, 4), row0='dado', rail='wall', bw=4.2, bd=1.5, dishes=1, balw='W_white'); fr = side(D / 2, 0, '+x'); apron(m, L, D, .7, .5)
    basic_sides(L, D, H, z0, 2, m, ('tha',), st, [(-4.75, 4.75, 0, [(-2.2, 'B'), (2.6, 'W')])], [(-4.75, 4.75, 0, [(-3, 'w'), (0, 't'), (2.6, 'w')])], [(-5, 5, 0, [(-3, 'W'), (.4, 'w'), (3.4, 't')])], [[(-2.2, 'D'), (.2, 'w'), (2.8, 'W')]]); T = z0 + 2 * H; corners(m, L, D, z0, T, st['band'], .3)
    for a in (-4.2, -.3): m.rev(fr.p(a, z0, 1.35), [(.2, 0), (.2, .12), (.13, .16), (.12, 2.6), (.2, 2.72), (.2, 2.98)], (16, 8, 5)[lv], wall('W_white', 'clean'))
    m.lamps.append(('POINT', fr.p(-1.2, 2.9, .5), 40, (1, .75, .45))); m.box(fr, -1.25, -1.13, 2.72, 2.84, .0, .12, glow('bulb')); f = side(0, -L / 2, '-y'); W = wall('W_pink', 'patch', 3, 0)
    if lv < 2: # outside stair up the side wall
        k = 18
        for i in range(k): u0 = -4.6 + i * .29; m.box(f, u0, u0 + .33, z0 + i * H / k - .15, z0 + (i + 1) * H / k, .0, 1.1, conc(), ch=.01 if lv == 0 else 0, skip='b')
        a, b = f.p(-4.6, z0 + .95, 1.05), f.p(-4.6 + k * .29, z0 + H + .95, 1.05); m.bar(a, b, .03, sw('maroon'), 6); [m.bar(f.p(-4.5 + i * .58, z0 + i * 2 * H / k + .1, 1.05), f.p(-4.5 + i * .58, z0 + i * 2 * H / k + 1., 1.05), .012, sw('maroon')) for i in range(k // 2)]; m.box(f, .6, 1.9, z0 + H - .15, z0 + H, 0, 1.1, conc(), ch=.02)
    st['room'] = (-1.5, -2); roof(m, L, D, T, ('tha',), st, 2); [pipe(m, side(-D / 2, 0, '-x'), a, .4, T, H) for a in (-.8, .8)]
    for i in range(4): pot(m, fr, .3 + i * .5, .5, .5, ('thp', i), 1.4)
    return m
def town_house_b(lv):
    """Narrow three-storey shop-house, shop below and balconies above: 6.6 m x 12 m."""
    m = MB(lv); L, D, H = 6.6, 12., 3.1; z0 = 4.0; st = dict(wall='W_mint', band=band('W_white'), lit=.65, grille=.6, ac=.4, rows=(4, 4, 1), rail='bars', railc='brown', bw=4.6, bd=1.25, dishes=2); fr = side(D / 2, 0, '+x'); apron(m, L, D, .5, .08); shopfronts(m, fr, -3.3, 3.3, ('thb', 1), [3, 7], h=3.65, wallm='W_mint', lit=1.)
    facade(m, fr, [(-3.3, 3.3, 0, [(-.6, 'B'), (2.35, 'w')])], 2, z0, H, ('thbf',), st); T = z0 + 2 * H
    for d, x, y, l, ba in (('-x', -D / 2, 0, L, [(-1.8, 'w'), (0, 't'), (1.8, 'w')]), ('+y', 0, L / 2, D, [(-4, 'w'), (0, 'w')]), ('-y', 0, -L / 2, D, [(3, 't')])): f = side(x, y, d); facade(m, f, [(-l / 2, l / 2, 0, ba)], 2, z0, H, ('thbb', d), dict(st, wall='W_mint' if d == '-x' else 'W_cement', rows=(1, 6, 1))); storey(m, f, -l / 2, l / 2, .05, 3.95, [(0, 'D')] if d == '-x' else [], ('thbg', d), dict(st, row0='patch', wall='W_mint' if d == '-x' else 'W_cement'))
    corners(m, L, D, z0, T, st['band'], .28); m.box(fr, -3.3, 3.3, z0 - .18, z0 + .03, 0, 1.35, st['band'], ch=.03, skip='b'); st['room'] = (-2.5, .3); roof(m, L, D, T, ('thb',), st, 2)
    P = wall('W_mint', 'clean', 0, T); m.free([fr.p(-1.6, T + 1.08, -.06), fr.p(1.6, T + 1.08, -.06), fr.p(1.1, T + 1.75, -.06), fr.p(0, T + 2.1, -.06), fr.p(-1.1, T + 1.75, -.06)], P, fr.w, True, uvs=[P.uv(a, T + b, 1, 1) for a, b in ((-1.6, .1), (1.6, .1), (1.1, .7), (0, 1.), (-1.1, .7))]); return m
def town_house_c(lv):
    """Four-storey recent flat block with tile-clad frame and glass rails: 11.5 m x 12 m, stilt parking."""
    m = MB(lv); L, D, H = 11.5, 12., 3.05; z0 = 2.9; st = dict(wall='W_white', band=band('W_slate'), lit=.6, grille=.35, ac=.5, rows=(1, 2, 5), rail='glass', bw=4.0, bd=1.5, dishes=2, bandd=.04); fr = side(D / 2, 0, '+x'); apron(m, L, D, .6, .12)
    basic_sides(L, D, H, z0, 3, m, ('thc',), st, [(-5.75, -.6, .5, [(-3.2, 'B')]), (-.6, 1.9, 0, [(.65, 'w')]), (1.9, 5.75, .3, [(3.8, 'W')])], [(-5.75, 5.75, 0, [(-4, 'w'), (-1.6, 't'), (1.4, 'J'), (4, 'w')])], [(-6, 6, 0, [(-3.8, 'W'), (0, 't'), (3.6, 'W')])]); T = z0 + 3 * H
    m.quad(Fr((-D / 2, -L / 2, z0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, D, 0, L, 0, conc(), back=True)
    for x in (-5.6, -1.8, 2, 5.7):
        for y in (-5.4, -.6, 1.9, 5.4): bx(m, x - .2, x + .2, y - .2, y + .2, .1, z0, conc(off=x + y), ch=.025, skip='ud')
    bx(m, -5.6, -1.8, -5.5, 5.5, .1, z0, wall('W_white', 'dado', 0, 0), skip='ud'); f = wall('W_ochre', 'clean', 0, z0); q = fr.at(0, 0, .5) # projecting frame around the balconies
    for a, b, c, d in ((-6., -5.5, z0 - .2, T + .1), (-.9, -.4, z0 - .2, T + .1)): m.box(q, a, b, c, d, -.5, 1.65, f, ch=.03)
    m.box(q, -6., -.4, T + .1, T + .6, -.5, 1.65, f, ch=.03); m.lamps += [('POINT', (0, y, z0 - .3), 45, (.9, .95, 1)) for y in (-3, 3)]; [bx(m, -.6, .6, y - .04, y + .04, z0 - .07, z0 - .02, glow('tube')) for y in (-3, 3)]
    if lv < 2: # a scooter-high clutter: covered car
        bx(m, 1.4, 5.4, -4.6, -2.9, .35, .95, sw('grey'), ch=.22); bx(m, 2.1, 4.6, -4.5, -3., .9, 1.5, sw('grey'), ch=.25); [m.bar((x, -4.62, .43), (x, -2.88, .43), .31, sw('black'), 14, True) for x in (2.2, 4.6)] if lv == 0 else None
    st['room'] = (-2, 1); roof(m, L, D, T, ('thc',), st, 2); [pipe(m, side(-D / 2, 0, '-x'), a, .1, T, H) for a in (-.9, -2.4)]; return m
def town_house_d(lv):
    """Older two-storey house, timber balcony, clay tile roof: 11 m x 8.5 m."""
    m = MB(lv); L, D, H = 11., 8., 3.0; z0 = .6; st = dict(wall='W_lime', band=band('W_brown'), lit=.6, grille=.5, ac=0, rows=(4, 5, 1), row0='patch', dishes=1, chajja=0); fr = side(D / 2, 0, '+x'); apron(m, L, D, 1.3, .6, wall('W_stone', 'brick')); wd = sw('brown')
    basic_sides(L, D, H, z0, 2, m, ('thd',), st, [(-5.5, 5.5, 0, [(-4, 'w'), (-2, 'D'), (0, 'w'), (2, 'D'), (4, 'w')])], [(-5.5, 5.5, 0, [(-3.6, 'w'), (0, 'D'), (3.6, 'w')])], [(-4, 4, 0, [(-1.9, 'w'), (1.9, 'w')])]); T = z0 + 2 * H; z = z0 + H; g = 1.25
    m.box(fr, -5.5, 5.5, z - .12, z + .02, 0, g, wd, ch=.02, skip='b')
    for i in range(6):
        u = -5.4 + i * 2.16; m.box(fr, u - .07, u + .07, z0, z - .12, g - .14, g, wd, ch=.02, skip='ud'); m.box(fr, u - .06, u + .06, z, T, g - .13, g - .01, wd, ch=.02, skip='ud'); i < 5 and railing(m, fr, u + .07, u + 2.09, z, z + .95, g - .07, lv == 0, 'brown')
        if lv == 0: [m.bar(fr.p(u, zz - .55, g - .07), fr.p(u + s_ * .4, zz - .12, g - .07), .03, wd) for zz in (z, T) for s_ in (-1, 1)]; [m.box(fr, u - .11, u + .11, zz, zz + .16, g - .18, g + .04, wd, ch=.015) for zz in (z0, z)]
    washing(m, fr, -5, -1.2, z + .95, g + .03, ('thd', 1), .7); washing(m, fr, 1.4, 5, z + 2.3, g * .6, ('thd', 2), .7); tl = tile('T_roof_tile_clay__urb'); ov = .8; X0, X1, Y0, Y1 = -D / 2 - ov, D / 2 + g + .5, -L / 2 - ov, L / 2 + ov; ze = T - .1; zr = T + 2.2; xm = (X0 + X1) / 2; hp = 2.6
    for pts in ([(X1, Y0, ze), (X1, Y1, ze), (xm, Y1 - hp, zr), (xm, Y0 + hp, zr)], [(X0, Y1, ze), (X0, Y0, ze), (xm, Y0 + hp, zr), (xm, Y1 - hp, zr)], [(X1, Y1, ze), (X0, Y1, ze), (xm, Y1 - hp, zr)], [(X0, Y0, ze), (X1, Y0, ze), (xm, Y0 + hp, zr)]): m.free(pts, tl); lv < 2 and m.free([np.array(p) - (0, 0, .12) for p in pts][::-1], sw('wood'))
    for a, b in (((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((X0, Y0), (X1, Y0))): m.free([(*a, ze - .16), (*b, ze - .16), (*b, ze + .03), (*a, ze + .03)], wd)
    if lv == 0:
        for a, b in (((xm, Y0 + hp, zr), (xm, Y1 - hp, zr)), ((X1, Y0, ze), (xm, Y0 + hp, zr)), ((X1, Y1, ze), (xm, Y1 - hp, zr)), ((X0, Y0, ze), (xm, Y0 + hp, zr)), ((X0, Y1, ze), (xm, Y1 - hp, zr))):
            a, b = np.array(a), np.array(b); k = int(np.linalg.norm(b - a) / .36); [m.bar(a + (b - a) * i / k + (0, 0, .02), a + (b - a) * (i + 1.1) / k + (0, 0, .045), .12, sw('terra'), 6) for i in range(k)]
    for i in range(3): m.box(fr, -2.9, -1.1, .02 + i * .19, .21 + i * .19, 1.3, 2.3 - i * .3, conc(), ch=.015, skip='b')
    m.lamps.append(('POINT', fr.p(-1, z0 + 2.5, .6), 35, (1, .7, .4))); m.box(fr, -1.06, -.94, z0 + 2.3, z0 + 2.42, .02, .14, glow('bulb')); dish(m, (X1 - 1, 3, T + .4), 1.9); [pot(m, fr, 2.6 + i * .5, z0, .9, ('thdp', i), 1.4) for i in range(4)]; bx(m, -D / 2 - 2.2, -D / 2 - .3, -5, -3.2, 0, 2.6, wall('W_lime', 'patch', 2), ch=.02, skip='d'); btank(m, (-D / 2 - 1.2, -4.1, 2.6), 1.15); return m
def curtain(m, f, a0, a1, z0, H, floors, nb, key, spand='acp2', fin='alu', lit=.6, dep=.22, vfin=True):
    w = (a1 - a0) / nb
    for k in range(floors):
        z = z0 + k * H; r = rng(*key, k); fl = r.random()
        for i in range(nb):
            q = r.random(); nm = 'off0' if q > (lit if fl > .25 else .12) else r.choices(('off1', 'off2', 'off3'), (6, 2, 2))[0]; m.quad(f, a0 + i * w, a0 + (i + 1) * w, z + .7, z + H, 0, cell(nm, 'E', 2))
        if m.lv == 2: m.quad(f, a0, a1, z, z + .7, 0, sw(spand))
        else: m.box(f, a0, a1, z, z + .7, 0, .07, sw(spand), ch=.015, skip='b')
        if m.lv == 0: m.box(f, a0, a1, z + 2.35, z + 2.41, 0, .06, sw(fin), skip='blr')
    for i in range(nb + 1):
        u = a0 + i * w
        if m.lv == 2: continue
        if vfin and m.lv == 0: m.box(f, u - .035, u + .035, z0, z0 + floors * H, 0, dep, sw(fin), ch=.012, skip='b')
        else: m.box(f, u - .035, u + .035, z0, z0 + floors * H, 0, dep, sw(fin), skip='bud')
def acp(m, f, a0, a1, z0, z1, c, col, key=0):
    """Aluminium composite panel wall with real joints."""
    if m.lv: m.quad(f, a0, a1, z0, z1, c, sw(col)); return
    m.quad(f, a0, a1, z0, z1, c - .03, sw('iron')); nu = max(1, round((a1 - a0) / 1.5)); nv = max(1, round((z1 - z0) / 1.8)); w, h = (a1 - a0) / nu, (z1 - z0) / nv
    for i in range(nu):
        for j in range(nv): m.box(f, a0 + i * w + .012, a0 + (i + 1) * w - .012, z0 + j * h + .012, z0 + (j + 1) * h - .012, c - .03, c + .01, sw(col), ch=.01, skip='b')
def office_glass(lv):
    """Ten-storey business park block: curtain wall, ACP core, double-height lobby: 34 m x 22 m, 42 m."""
    m = MB(lv); L, D, H, n = 34., 22., 3.8, 9; z0 = 5.6; T = z0 + n * H; apron(m, L, D, 3, .2); 
    for d, x, y, l in (('+x', D / 2, 0, L), ('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)):
        f = side(x, y, d); core = 5.5 if l > 30 else 4.; curtain(m, f, -l / 2 + core, l / 2, z0, H, n, round((l - core) / 2.05), ('off', d)); acp(m, f, -l / 2 - .0, -l / 2 + core, z0, T + 2.2, .5, 'acp1' if l > 30 else 'acp3'); m.quad(Fr(f.p(-l / 2 + core, 0, .5), -f.w, f.v, f.u), 0, .5, z0, T + 2.2, 0, sw('acp1')); m.quad(Fr(f.p(-l / 2, 0, 0), f.w, f.v, -f.u), 0, .5, z0, T + 2.2, 0, sw('acp1'))
        g = f.at(0, 0, -2.2); k = round(l / 4); w = (l - 4.4) / k
        for i in range(k): u = -l / 2 + 2.2 + i * w; m.quad(g, u, u + w, .2, z0 - .4, 0, cell('off1' if i % 3 else 'off3', 'E')); lv < 2 and m.box(g, u - .05, u + .05, .2, z0, 0, .15, sw('acp2'), skip='b')
        for i in range(k + 1): u = -l / 2 + .5 + i * (l - 1) / k; m.bar(f.p(u, .2, -.5), f.p(u, z0, -.5), .32, conc(), (18, 8, 5)[lv])
        m.box(f, -l / 2 - .15, l / 2 + .15, z0 - .55, z0, -2.4, .2, sw('acp2'), ch=.03); m.box(f, -l / 2 + core, l / 2 + .1, T, T + 1.3, -.2, .28, sw('acp3'), ch=.03); lv == 0 and [m.box(f, u, u + 1.2, z0 - .6, z0 - .55, -1.4, -1.1, glow('tube')) for u in np.arange(-l / 2 + 1.5, l / 2 - 2, 3.2)]; m.lamps += [('AREA', f.p(u, z0 - .65, -1.2), 160, (.92, .96, 1), f) for u in np.arange(-l / 2 + 3, l / 2, 6)]
    slab(m, L, D, T + .2); f = side(D / 2, 0, '+x'); m.box(f, 1.5, 9.5, 4.1, 4.4, 0, 5, sw('acp4'), ch=.04); [m.bar(f.p(a, .2, 4.6), f.p(a, 4.1, 4.6), .12, sw('silver'), 12 if lv == 0 else 5) for a in (2, 9)]
    m.box(f, 6, 15.5, T + .15, T + 1.15, .3, .42, sw('acp3'), front=cell('sign14')) if 0 else None
    for i in range(5): # chillers with fans
        x, y = -6 + (i % 3) * 5, -10 + (i // 3) * 6; bx(m, x - 1.8, x + 1.8, y - 1.1, y + 1.1, T + .6, T + 2.5, sw('galv'), ch=.04); [m.rev((x + q, y, T + 2.5), [(.7, 0), (.72, .22), (.62, .24), (.6, .06), (.05, .05)], (16, 8, 5)[lv], sw('dgrey')) for q in (-.9, .9)]; lv == 0 and [bx(m, x + q - .1, x + q + .1, y - .9, y + .9, T + .2, T + .6, sw('iron')) for q in (-1.4, 1.4)]
    for i, d in enumerate(('+x', '-x', '+y', '-y')): f = side({0: 3.5, 1: -3.5}.get(i, 0), 9 + {2: 5, 3: -5}.get(i, 0), d); acp(m, f, *((-5, 5) if i < 2 else (-3.5, 3.5)), T + .2, T + 4.2, 0, 'acp3')
    slab_ = m.quad(Fr((-3.5, 4, T + 4.2), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 7, 0, 10, 0, conc()); lv < 2 and [m.bar((-2 + i * 2, 8, T + 4.2), (-2 + i * 2, 8, T + 8 - i), .05, sw('galv'), 6) for i in range(3)]; bx(m, -2.15, -1.85, 7.85, 8.15, T + 8, T + 8.3, glow('red'), ch=.05); return m
def tower_modern(lv):
    """Thirty-floor glass-railed residential tower: 27 m x 20 m, 104 m."""
    m = MB(lv); L, D, H, n = 27., 20., 3.2, 30; z0 = 7.; T = z0 + n * H; apron(m, L + 8, D + 8, .5, .2); Wh = wall('W_white', 'clean')
    for d, x, y, l in (('+x', D / 2 + 3, 0, L + 6), ('-x', -D / 2 - 3, 0, L + 6), ('+y', 0, L / 2 + 3, D + 6), ('-y', 0, -L / 2 - 3, D + 6)): f = side(x, y, d); curtain(m, f, -l / 2, l / 2, .2, 3.4, 2, round(l / 2.6), ('pod', d), 'acp4', 'acp2', .8); m.box(f, -l / 2 - .2, l / 2 + .2, z0 - .1, z0 + 1.1, -.25, .25, Wh, ch=.04)
    slab(m, L + 6, D + 6, z0)
    for d, x, y, l in (('+x', D / 2, 0, L), ('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)):
        f = side(x, y, d); nb = 7 if l > 22 else 5; w = l / nb
        for k in range(n):
            z = z0 + k * H; r = rng('tm', d, k); 
            for i in range(nb):
                u = -l / 2 + i * w; bal = (i % 2 == 1); c = -1.4 if bal and lv < 2 else 0; lit = r.random() < .5; nm = f'slide{r.choice((0, 1, 3))}' if lit else 'slide2'
                if i % 2 == 0 and i not in (0, nb - 1): m.quad(f, u, u + w, z + .3, z + H, 0, cell('off3' if lit else 'off0', 'E'))
                elif bal:
                    m.quad(f, u, u + w, z + .3, z + H, c, cell(nm, 'E'))
                    if lv < 2: [m.free([f.p(a, z, 0), f.p(a, z, c), f.p(a, z + H, c), f.p(a, z + H, 0)], Wh, f.u * s_, uvs=[Wh.uv(0, .2, 1, 1), Wh.uv(1.4, .2, 1, 1), Wh.uv(1.4, 3, 1, 1), Wh.uv(0, 3, 1, 1)]) for a, s_ in ((u, 1), (u + w, -1))]; m.quad(Fr(f.p(u, z + .3, 0), f.u, -f.w, f.v), 0, w, 0, 1.4, 0, sw('grey')); m.box(f, u + .02, u + w - .02, z + .4, z + 1.35, .06, .075, sw('sky')); m.box(f, u, u + w, z + 1.33, z + 1.38, .04, .1, sw('silver'), skip='lr')
                    if lv == 0 and r.random() < .35: washing(m, f, u + .4, u + w - .4, z + 2.3, -.7, ('tmw', d, k, i), .5)
                    if lv == 0 and r.random() < .3: pot(m, f, u + .5, z + .3, -.3, ('tmp', d, k, i), 1.4)
                else: hs = [(u + .8, u + w - .8, z + .9, z + 2.7)]; m.holes(f, u, u + w, z, z + H, hs, wall('W_slate2' if d in '+x-x' else 'W_white', 'clean', k * 2., z), .15); m.pane(f, *hs[0], pane_name(('tmp', d, k, i), .5), .15)
            m.box(f, -l / 2 - .1, l / 2 + .1, z - .02, z + .3, 0, .22, Wh, ch=.03, skip='b' if lv < 2 else 'bud')
        for i in range(1, nb): u = -l / 2 + i * w; m.box(f, u - .16, u + .16, z0, T + (3.5 if i in (nb // 2, nb // 2 + 1) else 1.2), 0, .5, Wh if 0 else wall('W_white', 'clean', i, T - 3), ch=.04, skip='b')
        m.box(f, -l / 2 - .1, l / 2 + .1, T - .02, T + 1.3, -.2, .25, Wh, ch=.04)
    slab(m, L, D, T); acore = [('+x', 4, 0, 10), ('-x', -4, 0, 10), ('+y', 0, 5, 8), ('-y', 0, -5, 8)]
    for d, x, y, l in acore: acp(m, side(x, y, d), -l / 2, l / 2, T, T + 6, 0, 'acp2')
    m.quad(Fr((-4, -5, T + 6), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 8, 0, 10, 0, conc()); m.bar((0, 0, T + 6), (0, 0, T + 12), .08, sw('galv'), 6); bx(m, -.25, .25, -.25, .25, T + 12, T + 12.5, glow('red'), ch=.08)
    for s_ in (-1, 1): bx(m, D / 2 - .6, D / 2 - .2, s_ * 9 - 3, s_ * 9 + 3, T + 1.3, T + 1.6, glow('bulb')) if 0 else None
    return m
def slum_cluster(lv):
    """Dense informal housing along a lane: about 30 rooms, one or two levels, tin and tarpaulin roofs: 26 m x 13 m."""
    m = MB(lv); fr0 = side(6.5, 0, '+x'); cols = ['W_blue', 'W_mint', 'W_pink', 'W_ochre', 'W_cement', 'W_teal2']; tins = ['T_corrugated_metal__urbgalv', 'T_corrugated_metal__urbrust', 'T_corrugated_metal__urbblue']; bx(m, -7.3, 7.8, -13.8, 13.8, -.3, .12, conc(), ch=.03, skip='d')
    def tin(c, hw, hl, z, tilt, ty, mt, key, ov=.35):
        r = rng(*key, 'tin'); W, Lh = hw + ov, hl + ov; F = Fr((c[0], c[1], z), (0, 1, 0), (-1, 0, 0), (0, 0, 1)).pitch(tilt); n = max(2, int(Lh * 2 / .9)) if lv == 0 else 1; P = tile(mt)
        for i in range(n):
            a0, a1 = -Lh + 2 * Lh * i / n, -Lh + 2 * Lh * (i + 1) / n + (.04 if n > 1 else 0); rs_ = rng(*key, 'sheet', i); d = rs_.uniform(-.0, .03) + .012 * (i % 2); e = rs_.uniform(-.12, .12) if lv == 0 else 0; m.box(F, a0, a1, -W + e, W + e, d, d + .02, P)
        if lv < 2:
            for k in range(r.randint(2, 5)): a, b = r.uniform(-Lh * .8, Lh * .8), r.uniform(-W * .8, W * .8); q = r.random(); G_ = F.at(a, b, .05).roll(r.random()); m.box(G_, -.14, .14, -.1, .1, 0, .13, wall('W_brick', 'brick', k), ch=.02) if q < .55 else m.box(G_, -.9, .9, -.04, .04, 0, .08, sw('wood'), ch=.01)
            if r.random() < .35: # tyre
                p = F.p(r.uniform(-1, 1), 0, .05); m.rev(p, [(.2, 0), (.32, .02), (.34, .09), (.32, .16), (.2, .18), (.19, .09), (.2, 0)], 12 if lv == 0 else 6, sw('black'))
            if r.random() < .3: # blue tarpaulin tied over the sheets
                h = [(a, b) for a, b in ((-Lh * .9, -W * 1.02), (Lh * .3, -W * 1.05), (Lh * .4, W * .7), (-Lh * .8, W * .8))]; m.free([F.p(a, b, .07) for a, b in h], sw(r.choice(['tarp', 'tarp', 'tarp2'])), two=True); m.free([F.p(h[0][0], h[0][1], .07), F.p(h[0][0] + .1, h[0][1] - .05, -.45), F.p(h[1][0] - .1, h[1][1] - .03, -.4), F.p(h[1][0], h[1][1], .07)], sw('tarp'), two=True)
        return F
    nY, nX = 7, 3; y = -13.2
    for j in range(nY):
        wy = [3.6, 4.1, 3.4, 3.9, 3.5, 4.2, 3.6][j]; x = 6.3
        for i in range(nX):
            r = rng('hut', i, j); dx = [4.1, 4.0, 4.2][i]; jx = r.uniform(-.25, .25); X1, X0 = x + jx, x - dx + .1; Y0, Y1 = y + .04, y + wy - r.uniform(.05, .22); two = r.random() < (.62 if i else .5); h = r.uniform(2.35, 2.7); zz = .12; lev = 2 if two else 1; W_ = r.choice(cols)
            for k in range(lev):
                if k: X1b = X1 + (r.uniform(0, .55) if i == 0 else 0); hh = r.uniform(2.1, 2.45); bx(m, X0, X1b, Y0, Y1, zz - .1, zz + .06, sw('wood') if r.random() < .5 else conc(), ch=.015)
                else: X1b, hh = X1, h
                kind = r.choices(('plaster', 'brick', 'tin'), (5, 3, 4 if k else 1))[0]; xm, ym = (X0 + X1b) / 2, (Y0 + Y1) / 2; lx, ly = X1b - X0, Y1 - Y0
                for d, cx, cy, l in (('+x', X1b, ym, ly), ('-x', X0, ym, ly), ('+y', xm, Y1, lx), ('-y', xm, Y0, lx)):
                    if (d == '+x' and i > 0 and not k) or (d == '-x' and i < nX - 1 and not k) or (d == '+y' and j < nY - 1 and not k) or (d == '-y' and j > 0 and not k): 
                        if lv: continue
                    f = side(cx, cy, d); hs = []; fk = ('hut', i, j, k, d); q_ = rng(*fk, 'f'); qd = rng(*fk, 'detail')
                    if d == '+x' or (d == '-x' and i == nX - 1) or (d == '+y' and j == nY - 1) or (d == '-y' and j == 0) or k:
                        q = q_.random()
                        if not k and d in ('+x', '-x'): a = -l / 2 + .75; hs.append((a - .42, a + .42, zz + .03, zz + 1.95)); m.quad(f, *hs[-1], -.08 if lv < 2 else 0, cell(f'door{q_.randrange(8)}') if q < .55 else cell(f'cloth{q_.randrange(16)}') if q < .75 else cell(f'slide{q_.choice((0, 3))}', 'E'))
                        if l > 2.6: a = .55 if hs else q_.uniform(-.4, .4); b = (a - .45, a + .45, zz + 1., zz + 1.8); hs.append(b); m.pane(f, *b, pane_name(fk, .7), .08); lv == 0 and grille(m, f, *b, 0, True, 'rust')
                    if kind == 'tin': Q = tile(tins[q_.randrange(3)]); 
                    else: Q = wall(W_, ('dado' if k == 0 and q_.random() < .3 else 'patch'), q_.uniform(0, 16), zz) if kind == 'plaster' else None
                    if kind == 'brick': Q = Paint('W_brick', (lambda zz, o: lambda a, b, *_: ((a + o) / 16, 1 - (14.4 + 1.57 - min(abs(b - zz - 3 * round((b - zz) / 3)), 1.52)) / 16))(zz, q_.uniform(0, 16))); Q.per = (zz, 1.5)
                    m.holes(f, -l / 2, l / 2, zz, zz + hh + .25, hs, Q, .08)
                    if d == '+x' and i == 0:
                        if lv < 2: m.box(f.at(0, zz + 2.05, 0).pitch(-1.25), -l / 2, l / 2, -.02, .9, 0, .03, sw(q_.choice(['tarp', 'galv', 'rust2', 'tarp2']))); washing(m, f, -l / 2 + .2, l / 2 - .2, zz + 1.95, .55, fk, .55)
                        if lv == 0:
                            if not k and qd.random() < .8: m.rev(f.p(l / 2 - .4, zz, .4), [(.24, 0), (.28, .1), (.28, .42), (.3, .45), (.28, .5), (.28, .82), (.02, .86)], 12, sw('bluedrum' if qd.random() < .7 else 'black'))
                            if k: ladder(m, f.p(-l / 2 + 1.5, .12, .95), f.p(-l / 2 + 1.5, zz + .9, .1), .4, .28, 'wood')
                            m.box(f, l / 2 - .9, l / 2 - .6, zz + 2.2, zz + 2.24, .02, .08, glow(qd.choice(['bulb', 'tube'])))
                        if not k: m.lamps.append(('POINT', f.p(l / 2 - .8, zz + 2., .5), 14, qd.choice([(1, .7, .4), (.85, .95, 1)])))
                zz += hh
            F = tin(((X0 + X1b) / 2, (Y0 + Y1) / 2), (X1b - X0) / 2, (Y1 - Y0) / 2, zz + .14, r.uniform(-.09, .09), 0, tins[r.choices((0, 1, 2), (4, 4, 2))[0]], ('hut', i, j))
            if r.random() < .5: dish(m, F.p(r.uniform(-1, 1), r.uniform(-1, 1), .03), 1.9, .3)
            if r.random() < .28: btank(m, F.p(.6, .4, .05), .75, r.choice(['tank', 'bluedrum']))
            x -= dx
        y += wy + .02
    if lv == 0:
        for k in range(9): r = rng('wire', k); a = np.array((r.uniform(-6, 6), r.uniform(-12, 0), r.uniform(4.6, 5.8))); b = a + (r.uniform(-4, 4), r.uniform(6, 12), r.uniform(-.5, .5)); q = [a + (b - a) * t - (0, 0, 1.2 * t * (1 - t)) for t in np.linspace(0, 1, 7)]; m.path(q, .012, sw('black'), 3)
    return m
def factory_shed(lv):
    """Gabled industrial shed: steel portal, corrugated cladding on a brick plinth, ridge vent, turbo ventilators: 42 m x 22 m."""
    m = MB(lv); L, D, e, ap = 42., 22., 7.2, 10.4; apron(m, L, D, 1., .15); tn = tile('T_corrugated_metal__urbgalv'); tb = tile('T_corrugated_metal__urbblue'); br = wall('W_brick', 'brick', 0, .15)
    for d, x, y, l in (('+x', D / 2, 0, L), ('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)):
        f = side(x, y, d); door = [(-3, 3)] if d == '+x' else [(-2.6, 2.6)] if l < 30 else []; hs = [(a, b, .15, 5.2) for a, b in door]
        P = Paint('W_brick', lambda a, b, *_: ((a + 2) / 16, 1 - (14.4 + 1.57 - min(max(b - .15, 0), 1.5)) / 16)); m.holes(f, -l / 2, l / 2, .15, 1.65, [(a, b, .15, 1.65) for a, b in door], P, .2); ws = []
        n = int(l // 5.2); ws = [(-l / 2 + (i + .5) * l / n - 1.6, -l / 2 + (i + .5) * l / n + 1.6, 4.6, 5.7) for i in range(n)]; ws = [w for w in ws if not any(w[0] < b + .3 and w[1] > a - .3 for a, b in door)]
        m.holes(f.at(0, 0, .05), -l / 2, l / 2, 1.65, e, ws + [(a, b, 1.65, 5.2) for a, b in door], tb if l < 30 else tn, .12); r = rng('fac', d)
        for w in ws:
            nm = 'off1' if r.random() < .55 else 'off0'; [m.quad(f.at(0, 0, .05), w[0] + i * .8, w[0] + (i + 1) * .8, w[2], w[3], -.12 if lv < 2 else 0, cell(nm, 'E')) for i in range(4 if lv < 2 else 1)] if lv < 2 else m.quad(f.at(0, 0, .05), *w, 0, cell(nm, 'E'))
        for a, b in door:
            m.quad(f, a, b, .15, 5.2, -.15 if lv < 2 else 0, cell('shut1')); m.box(f, a - .2, b + .2, 5.2, 5.75, 0, .45, sw('dgrey'), ch=.05); m.box(f, a - .7, b + .7, 5.95, 6.1, 0, 1.8, sw('galv'), ch=.02); lv < 2 and [m.box(f, q - .15, q + .15, .15, 5.3, -.1, .16, sw('marky'), ch=.02) for q in (a - .15, b + .15)]
            m.box(f, -.7, .7, 6.3, 6.5, .1, .5, glow('sodium')); m.lamps.append(('POINT', f.p(0, 5.7, 1.6), 260, (1, .66, .34)))
        if lv < 2: # portal columns, girts, downpipes
            for i in range(n + 1): u = -l / 2 + i * l / n; m.box(f, u - .11, u + .11, .15, e, .05, .2, sw('dgrey'), ch=.012, skip='b') if abs(u) < l / 2 else None
            m.box(f, -l / 2, l / 2, 1.62, 1.78, 0, .13, conc(), ch=.02, skip='b')
            if l > 30: [pipe(m, f, u, .2, e, 3, .28, .07, 'galv') for u in (-14.8, -4.5, 4.5, 14.8)]; m.box(f, -l / 2 - .2, l / 2 + .2, e - .12, e + .1, .1, .4, sw('galv'), ch=.03)
        if l < 30: q = [(-l / 2, 0), (l / 2, 0), (0, ap - e)]; m.free([f.p(a, e + b, .05) for a, b in q], tb, f.w, uvs=[(a, b) for a, b in q]); lv < 2 and m.box(f, -1.2, 1.2, e + .6, e + 1.6, .05, .12, sw('dgrey'), ch=.02)
    ny = (12, 4, 1)[lv]
    for s_ in (-1, 1):
        xe = s_ * (D / 2 + .5); ze = e - .02; sl = math.hypot(D / 2 + .5, ap - ze); nn = np.array((s_ * (ap - ze), 0, D / 2 + .5)) / sl
        for i in range(ny):
            ya, yb = -L / 2 - .4 + (L + .8) * i / ny, -L / 2 - .4 + (L + .8) * (i + 1) / ny; m.free([(xe, ya, ze), (xe, yb, ze), (0, yb, ap), (0, ya, ap)], tn, nn, uvs=[(ya, 0), (yb, 0), (yb, sl), (ya, sl)]); 
            if lv < 2: m.free([(xe, ya, ze - .06), (xe, yb, ze - .06), (0, yb, ap - .06), (0, ya, ap - .06)], sw('dgrey'), -nn)
            if lv == 0 and i % 2: F = Fr((xe, (ya + yb) / 2, ze), (0, 1, 0), np.array((-xe, 0, ap - ze)) / sl, nn); m.box(F, -.5, .5, 2.5, sl - 3, .02, .05, sw('mint'), ch=.01) # translucent sheets
        for y in np.arange(-L / 2 + 4, L / 2 - 2, 6.4): # turbo ventilators
            z = ap - (ap - ze) * .35; p = (xe * .35, y, z - .1); m.rev(p, [(.3, 0), (.3, .35)], (14, 8, 5)[lv], sw('galv')); m.rev(np.array(p) + (0, 0, .35), [(.3, 0), (.46, .12), (.5, .28), (.42, .45), (.2, .55), (.02, .58)], (18, 8, 5)[lv], sw('silver'))
            if lv == 0: [m.bar(np.array(p) + (.47 * math.cos(t), .47 * math.sin(t), .4), np.array(p) + (.5 * math.cos(t + .3), .5 * math.sin(t + .3), .8), .012, sw('grey')) for t in np.arange(0, 6.28, .42)]
    bx(m, -1.1, 1.1, -L / 2 + 4, L / 2 - 4, ap - .1, ap + .75, sw('galv'), ch=.03); bx(m, -1.5, 1.5, -L / 2 + 3.6, L / 2 - 3.6, ap + .75, ap + .85, tn if 0 else sw('silver'), ch=.02)
    f = side(D / 2, 0, '+x'); m.box(f, 6.5, 12.5, 5.75, 7.2, .22, .3, sw('navy'), ch=.02, front=cell('sign7')); m.bar((-D / 2 - 2, 9, 0), (-D / 2 - 2, 9, 21), .55, wall('W_brick', 'conc'), (20, 10, 6)[lv], r2=.42); lv < 2 and [m.rev((-D / 2 - 2, 9, z), [(.56 - z * .006, 0), (.6 - z * .006, .05), (.6 - z * .006, .15), (.56 - z * .006, .2)], 20 if lv == 0 else 10, sw('rust')) for z in (4, 9, 14, 19, 20.6)]; m.bar((-D / 2, 9, 4), (-D / 2 - 2, 9, 5), .35, sw('rust2'), 12 if lv == 0 else 6); ladder(m, (-D / 2 - 2.65, 9, .3), (-D / 2 - 2.5, 9, 20.5))
    for i in range(3): acunit(m, f, -18 + i * 2.2, 2.2, ('fac', i))
    return m
def overhead_tank(lv):
    """Reinforced concrete elevated reservoir on eight braced columns, 24 m high."""
    m = MB(lv); n = 8; R = 3.9; zt = 15.; key = ('oht',); cp = wall('W_sky', 'heavy', 0, zt + 1.2); C = [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]; bx(m, -5.6, 5.6, -5.6, 5.6, -.3, .3, conc(), ch=.04, skip='d')
    for i, (x, y) in enumerate(C):
        m.bar((x, y, .3), (x, y, zt), .27, Paint('W_conc', lambda a, b, *_: ((a + i) / 16, 1 - (13.35 + b * .06) / 16)), (16, 8, 5)[lv]); x2, y2 = C[(i + 1) % n]
        for z in (4., 7.7, 11.4): d = np.array((x2 - x, y2 - y, 0)); l = np.linalg.norm(d); d /= l; m.box(Fr((x, y, z), d, (0, 0, 1), np.cross(d, (0, 0, 1))), 0, l, -.22, .22, -.15, .15, conc(off=i), ch=.02, skip='lr')
        if lv == 0: [m.rev((x, y, z - .25), [(.29, 0), (.31, .03), (.31, .47), (.29, .5)], 16, conc()) for z in (4., 7.7, 11.4)]
    P = Paint('W_sky', lambda a, b, *_: (a / 16, 1 - (.05 + max(0, min(3.05, 6.5 - b * .75))) / 16)); s = (48, 24, 12)[lv]
    m.rev((0, 0, zt), [(3.2, .0), (4.2, .0), (4.3, .15), (4.3, .55), (4.2, .6)], s, conc()); m.rev((0, 0, zt), [(0.01, .9), (2, .55), (3.3, .1)], s, conc()); m.rev((0, 0, zt), [(4.1, .55), (5.9, 2.1), (6.05, 2.35)], s, P); m.rev((0, 0, zt), [(6.05, 2.35), (6.2, 2.36), (6.2, 2.7), (6., 2.75)], s, band('W_white')); m.rev((0, 0, zt), [(6., 2.75), (6., 6.6)], s, P); m.rev((0, 0, zt), [(6., 6.6), (6.75, 6.62), (6.75, 6.85), (6., 6.9)], s, band('W_white')); m.rev((0, 0, zt), [(6., 6.88), (5., 7.55), (3.4, 8.2), (1.6, 8.55), (.9, 8.6)], s, Paint('W_sky', lambda a, b, *_: (a / 16, 1 - (6.8 + b * .3) / 16))); m.rev((0, 0, zt), [(.9, 8.55), (.9, 9.2), (1.15, 9.25), (1.1, 9.4), (.01, 9.75)], (20, 10, 6)[lv], conc())
    # gallery rail, stairs winding inside, pipes
    if lv < 2:
        k = 32 if lv == 0 else 16; Q = [np.array((6.65 * math.cos(2 * math.pi * i / k), 6.65 * math.sin(2 * math.pi * i / k), zt + 6.85)) for i in range(k + 1)]
        for a, b in zip(Q, Q[1:]): [m.bar(a + (0, 0, h), b + (0, 0, h), .02, sw('white')) for h in ((1.0, .5) if lv == 0 else (1.,))]; m.bar(a, a + (0, 0, 1.), .02, sw('white'))
        for fl in range(4): # four flights, zig-zag
            z0, z1 = .3 + fl * 3.7, .3 + (fl + 1) * 3.7; x0, x1 = (-1.9, 1.9) if fl % 2 == 0 else (1.9, -1.9); y = -.6 if fl % 2 == 0 else .6; k = 14
            for i in range(k) if lv == 0 else (): xa = x0 + (x1 - x0) * (i + .5) / k; bx(m, xa - .15, xa + .15, y - .45, y + .45, z0 + (z1 - z0) * i / k + .1, z0 + (z1 - z0) * i / k + .16, sw('grey'))
            for q in (-.47, .47): m.bar((x0, y + q, z0), (x1, y + q, z1), .06, sw('dgrey')); m.bar((x0, y + q, z0 + 1), (x1, y + q, z1 + 1), .022, sw('yellow')); lv == 0 and [m.bar((x0 + (x1 - x0) * t, y + q, z0 + (z1 - z0) * t), (x0 + (x1 - x0) * t, y + q, z0 + (z1 - z0) * t + 1), .015, sw('yellow')) for t in np.linspace(.03, .97, 6)]
            xe = 1.9 if fl % 2 == 0 else -1.9; bx(m, min(xe, xe * 1.5), max(xe, xe * 1.5), -1.1, 1.1, z1 - .1, z1, conc(), ch=.015)
        for i, (x, y) in enumerate(((2.6, 2.4), (2.2, 2.9), (-2.7, 2.4))): m.bar((x, y, .3), (x, y, zt + .5), .16, sw('teal' if i < 2 else 'galv'), 14 if lv == 0 else 6); lv == 0 and [m.rev((x, y, z), [(.17, 0), (.26, .01), (.26, .09), (.17, .1)], 14, sw('teal' if i < 2 else 'galv')) for z in np.arange(2, 15, 3.)]
        ladder(m, (6.12, 0, zt + 2.6), (6.12, 0, zt + 7)); bx(m, 6.0, 9, 3.4, 5.6, 0, 2.7, wall('W_sky', 'patch', 0, 0), ch=.02, skip='d'); f = side(9, 4.5, '+x'); m.quad(f, -.45, .45, .1, 2.1, .02, cell('door2')); bx(m, 5.8, 9.2, 3.2, 5.8, 2.7, 2.85, conc(), ch=.02)
    return m
def deck_pts(m, prof, x0, x1, P, seg=1, smooth=False):
    """Extrude a closed (y, z) outline along x."""
    n = len(prof); c = np.mean(prof, axis=0)
    ar = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n)); prof = prof if ar > 0 else prof[::-1]; run = 0.
    for i in range(n):
        (ya, za), (yb, zb) = prof[i], prof[(i + 1) % n]; l = math.hypot(yb - ya, zb - za); nn = (0, (zb - za) / l, -(yb - ya) / l); vert = abs(zb - za) > abs(yb - ya)
        for k in range(seg): xa, xb = x0 + (x1 - x0) * k / seg, x0 + (x1 - x0) * (k + 1) / seg; m.free([(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)], P, nn, uvs=[P.uv(x, b, 1, 1) for x, b in ((xa, za if vert else run), (xb, za if vert else run), (xb, zb if vert else run + l), (xa, zb if vert else run + l))])
        run += l
    for x, s_ in ((x0, -1), (x1, 1)): pass
def flyover_seg_24(lv):
    """24 m span along X (instance every 24 m), 17 m deck, box girder. Pier under the -X end, road surface at z = 8.6."""
    m = MB(lv); c = conc(); X = 11.985; H = 8.6; sg = (8, 3, 1)[lv]
    out = [(-8.5, H - .12), (-8.5, H - .38), (-5.2, H - .62), (-3.7, H - 2.1), (-3.5, H - 2.2), (3.5, H - 2.2), (3.7, H - 2.1), (5.2, H - .62), (8.5, H - .38), (8.5, H - .12)]; deck_pts(m, out, -X, X, c, sg); [m.free([(s_ * X, y, z) for y, z in out], c, (s_, 0, 0), uvs=[c.uv(y, z, 1, 1) for y, z in out]) for s_ in (-1, 1)]; f = Fr((0, 0, H), (1, 0, 0), (0, 1, 0), (0, 0, 1)); asph = tile('T_asphalt__urb')
    for a, b in ((-7.7, -.45), (.45, 7.7)): [m.quad(f, -X + 2 * X * k / sg, -X + 2 * X * (k + 1) / sg, a, b, 0, asph) for k in range(sg)]
    for y in (-4.1, 4.1): # lane marks
        for k in range(4): m.quad(f, -11 + k * 6, -8 + k * 6, y - .06, y + .06, .008, sw('mark')) if lv < 2 else None
    for y in (-7.5, 7.5, -.7, .7): lv < 2 and m.quad(f, -12, 12, y - .06, y + .06, .008, sw('marky' if abs(y) < 1 else 'mark'))
    for s_ in (-1, 1): # crash barriers, New Jersey section, with a rail
        o = [(s_ * y, H + z) for y, z in ((7.7, -.1), (7.7, .08), (7.92, .32), (8.0, .85), (8.03, .9), (8.27, .9), (8.3, .85), (8.42, -.45), (8.2, -.45))]; deck_pts(m, o, -X, X, wall('W_conc', 'conc', 0, H - .5), sg)
        if lv == 0: [m.bar((x, s_ * 8.15, H + .88), (x, s_ * 8.15, H + 1.25), .035, sw('galv')) for x in np.arange(-11, 12, 2.)]; m.bar((-12, s_ * 8.15, H + 1.25), (12, s_ * 8.15, H + 1.25), .045, sw('galv'), 8); [bx(m, x - .5, x + .5, s_ * 7.95 - .08, s_ * 7.95 + .06, H + .35, H + .6, sw('marky' if int(x) % 2 else 'black')) for x in np.arange(-11, 11.5, 2)] if 0 else None
        if lv < 2: [m.path([(x, s_ * 7.9, H - .4), (x, s_ * 7.9, H - .75), (x, s_ * 5.2, H - 1.1), (x, s_ * 3.9, H - 2.3)], .06, sw('pvc2'), 6 if lv == 0 else 4) for x in (-6, 6)]
    m1 = [(-.45, H - .05), (-.45, H + .3), (.45, H + .3), (.45, H - .05)]; k = 24 if lv < 2 else 4
    for i in range(k): xa = -X + i * 2 * X / k; bx(m, xa, xa + 2 * X / k, -.45, .45, H - .05, H + .28, sw(('black', 'marky')[i % 2]), skip='dlr')
    m.quad(Fr((0, 0, H + .285), (1, 0, 0), (0, 1, 0), (0, 0, 1)), -X, X, -.36, .36, 0, sw('soil'))
    if lv < 2: [pot(m, G(0, 0), x, H + .22, 0, ('fly', i), 1.7) for i, x in enumerate(np.arange(-11, 11.5, 1.6))]
    # pier and hammerhead at the -X end
    px = -12.; pr = [(px - .95, 1.6), (px + .95, 1.6)]; r = 1.0; sg2 = (28, 12, 8)[lv]
    m.bar((px, 0, -.4), (px, 0, H - 3.6), 1.05, Paint('W_conc', lambda a, b, *_: (a / 16, 1 - (14.4 - .05 - (b % 1.5)) / 16)), sg2); cap = [(-1.05, H - 4.3), (-4.4, H - 3.1), (-4.4, H - 2.5), (4.4, H - 2.5), (4.4, H - 3.1), (1.05, H - 4.3)]; deck_pts(m, cap, px - 1.15, px + 1.15, c)
    for s_ in (-1, 1): m.free([(px + s_ * 1.15, y, z) for y, z in cap], c, (s_, 0, 0), uvs=[c.uv(y, z, 1, 1) for y, z in cap])
    for y in (-2.4, 2.4):
        for x in (px - .6, px + .6): bx(m, x - .35, x + .35, y - .35, y + .35, H - 2.5, H - 2.32, sw('black'), ch=.02); lv < 2 and bx(m, x - .45, x + .45, y - .45, y + .45, H - 2.32, H - 2.2, conc(), ch=.01)
    if lv < 2: # painted hazard band and bills on the pier
        for i in range(8 if lv == 0 else 4): a = i * math.pi / 4 * (1 if lv == 0 else 2); m.rev((px, 0, .3 + .32 * i), [(1.065, 0), (1.065, .32)], sg2, sw(('black', 'marky')[i % 2])) if i < 4 else None
    m.bar((px, 0, -.3), (px, 0, .3), 1.35, c, sg2, True); [m.box(G(0, 0), px - .5, px + .5, 1.8, 3.2, 1.04, 1.07, sw('white'), front=cell('bill1'))] if 0 else None
    return m
def metro_pier(lv):
    """Metro pier at the origin with one 25 m twin U-girder span running to +X (instance every 25 m). Trough deck at z about 10."""
    m = MB(lv); H = 10.; c = conc(); sg = (8, 3, 1)[lv]; s2 = (32, 14, 8)[lv]
    for s_ in (-1, 1): # two precast U girders, 2.15 m deep
        y0 = s_ * 2.55; U = [(-2.3, .0), (2.3, .0), (2.45, .25), (2.35, 1.75), (2.75, 1.85), (2.75, 2.15), (2.0, 2.15), (2.0, 1.95), (2.02, .45), (1.8, .28), (-1.8, .28), (-2.02, .45), (-2.0, 1.95), (-2.0, 2.15), (-2.75, 2.15) if s_ < 0 else (-2.4, 2.15), (-2.75, 1.85) if s_ < 0 else (-2.4, 1.85), (-2.35, 1.75), (-2.45, .25)]
        U = [(y0 + (y if s_ > 0 else y), H + z) for y, z in U]; deck_pts(m, U, .02, 24.98, conc('W_white', s_ * 4), sg)
        if lv < 2:
            for y in (-.72, .72): bx(m, 0, 25, y0 + y - .3, y0 + y + .3, H + .28, H + .42, conc(), ch=.015); bx(m, 0, 25, y0 + y - .035, y0 + y + .035, H + .42, H + .6, sw('rust2'), ch=.01)
            xs = (2.5, 22.5) if lv else (1.5, 6, 12.5, 19, 23.5)
            y1 = y0 + s_ * 2.4; [m.bar((x, y1, H + 2.15), (x, y1, H + 3.1), .025, sw('galv')) for x in np.arange(1, 25, 2 if lv == 0 else 6)]; [m.bar((0, y1, H + z), (25, y1, H + z), .025, sw('galv')) for z in (2.6, 3.1)]
        if lv == 0: [m.path([(x, y0 + 2.1, H + .1), (x, y0 + 2.1, H - .15)], .05, sw('pvc2'), 6) for x in (6, 18)]
    m.bar((0, 0, -.4), (0, 0, H - 2.6), .95, Paint('W_conc', lambda a, b, *_: (a / 16, 1 - (14.4 - .05 - (b % 1.5)) / 16)), s2); m.bar((0, 0, -.4), (0, 0, .35), 1.3, c, s2, True)
    for z0, z1, w0, w1 in ((H - 2.6, H - 1.9, .95, 2.2), (H - 1.9, H - 1.15, 2.2, 4.3), (H - 1.15, H - .32, 4.3, 4.7)): # flared cap
        for s_ in (-1, 1):
            m.free([(s_ * (.95 + (z0 - H + 2.6) * .12), -w0, z0), (s_ * (.95 + (z0 - H + 2.6) * .12), w0, z0), (s_ * (.95 + (z1 - H + 2.6) * .12), w1, z1), (s_ * (.95 + (z1 - H + 2.6) * .12), -w1, z1)], c, (s_, 0, -.12), uvs=[c.uv(a, b, 1, 1) for a, b in ((-w0, z0), (w0, z0), (w1, z1), (-w1, z1))]); d = np.array((0, s_ * (z1 - z0), -(w1 - w0))); q0, q1 = .95 + (z0 - H + 2.6) * .12, .95 + (z1 - H + 2.6) * .12; m.free([(-q0, s_ * w0, z0), (q0, s_ * w0, z0), (q1, s_ * w1, z1), (-q1, s_ * w1, z1)], c, d / np.linalg.norm(d), uvs=[c.uv(a, b, 1, 1) for a, b in ((-1, z0), (1, z0), (1, z1), (-1, z1))])
    m.quad(Fr((0, 0, H - .32), (1, 0, 0), (0, 1, 0), (0, 0, 1)), -1.22, 1.22, -4.7, 4.7, 0, c)
    for y in (-4.1, -1.1, 1.1, 4.1):
        for x in (-.55, .55): bx(m, x - .3, x + .3, y - .3, y + .3, H - .32, H - .1, sw('dgrey'), ch=.02); lv < 2 and bx(m, x - .24, x + .24, y - .24, y + .24, H - .1, H + .02, sw('black'))
    if lv < 2: [m.rev((0, 0, .4 + .3 * i), [(.965, 0), (.965, .3)], s2, sw(('marky', 'black')[i % 2])) for i in range(5)]; f = side(.96, 0, '+x'); m.box(f, -.35, .35, 2.6, 3.3, 0, .05, sw('navy'), ch=.01); m.box(f, -.2, .2, 2.75, 3.15, .05, .055, sw('white')); m.path([(0, 1.0, H - 2.6), (0, 1.0, .3)], .06, sw('pvc2'), 8 if lv == 0 else 4)
    return m
def wall_piece(lv, faces, key, wire=True, brick=False, broken=False):
    """6 m of trackside boundary wall. Length along Y, painted face +X, 2.3 m high."""
    m = MB(lv); r = rng('wall', key); bays = 3; W = 6. / bays
    for i in range(bays):
        y0, y1 = -3 + i * W, -3 + (i + 1) * W; f = side(.07, (y0 + y1) / 2, '+x'); b = side(-.07, (y0 + y1) / 2, '-x'); top = 2.1 - (r.uniform(.3, .9) if broken and i == 1 else 0)
        for g, back in ((f, 0), (b, 1)):
            nm = faces[back]
            if nm.startswith('mur'):
                x, y, w, h = CELLS[nm]; u0, u1 = (i / bays, (i + 1) / bays) if not back else ((bays - 1 - i) / bays, (bays - i) / bays); P = Paint('X', lambda a, b_, *_: ((x + 2 + (w - 4) * (u0 + (u1 - u0) * a / W)) / 2048, 1 - (y + h - 2 - (h - 4) * b_ / 2.1) / 2048))
            else: P = wall(nm.split(':')[0], nm.split(':')[1], key * 3. + i * 2 + back, -.5 if 'brick' not in nm else 0)
            nu, nv = (4, 3) if lv == 0 else (1, 1)
            for a in range(nu):
                for c in range(nv): 
                    a0, a1, c0, c1 = a * W / nu, (a + 1) * W / nu, c * top / nv, (c + 1) * top / nv; m.poly([g.p(-W / 2 + q, z, 0) for q, z in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], [P.uv(q, z if P.mat == 'X' else min(z, 1.55) if 'brick' in nm else z, 1, 1) for q, z in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], P.mat, [g.w] * 4)
        P = wall('W_conc', 'conc', i + key, .6)
        bx(m, -.16, .16, y0, y1, top, top + .1, P, ch=.02, skip=''); bx(m, -.13, .13, y0 - .1 if i else y0, y0 + .1, -.1, 2.35 if not broken or i != 1 else 2.2, P, ch=.02, skip='d')
        if lv == 0:
            for k in range(int(W / .16)): # broken glass on the coping
                if wire == 'glass' : a = y0 + .1 + k * .16 + r.uniform(-.04, .04); h = r.uniform(.05, .12); m.free([(r.uniform(-.05, 0), a - .03, top + .09), (r.uniform(0, .05), a + .03, top + .09), (0, a + r.uniform(-.02, .02), top + .1 + h)], sw(r.choice(['green', 'sky', 'brown'])), two=True)
            if wire is True: m.bar((0, y0, 2.3), (.16, y0, 2.7), .02, sw('iron'))
            for g in (f, b):
                if r.random() < (.12 if faces[0].startswith('mur') and g is f else .5): a = r.uniform(-.8, .0); z = r.uniform(.6, 1.2); [m.box(g.at(a + q * .36, z + r.uniform(-.05, .05), 0).roll(r.uniform(-.06, .06)), 0, .33, 0, .48, 0, .006, sw('cream'), skip='b', front=cell(f'bill{r.randrange(6)}')) for q in range(r.randint(1, 3))]
    bx(m, -.22, .22, -2.996, 2.996, -.35, .14, conc(off=key), ch=.03, skip='d')
    if wire is True and lv < 2: # three strands of barbed wire
        for k in range(3):
            q = .3 + .35 * k; p = lambda y: (.16 * q, y, 2.3 + .4 * q - .03 * math.sin((y + 3) / W * math.pi) ** 2); ys = np.linspace(-3, 3, 13 if lv == 0 else 4); m.path([p(y) for y in ys], .006, sw('galv'), 3); lv == 0 and [m.bar(np.array(p(y)) + (-.02, -.02, -.025), np.array(p(y)) + (.02, .02, .025), .004, sw('galv'), 3) for y in np.arange(-2.9, 3, .2)]
    if lv == 0: # litter and weeds at the foot
        for k in range(10): s_ = r.choice((-1, 1)); y = r.uniform(-2.8, 2.8); K = cell('kleaf', 'K', 0); h = r.uniform(.2, .45); q = np.array((s_ * r.uniform(.25, .5), y, .1)); [m.free([q - d * h * .6, q + d * h * .6, q + d * h * .6 + (0, 0, h), q - d * h * .6 + (0, 0, h)], K, n=(0, 0, 1.)) for d in (np.array((0, 1, 0)), np.array((1, 0, 0)))]
    return m
def wall_railway_6(lv): return wall_piece(lv, ('mur0', 'W_lime:patch'), 0)
def wall_railway_6_b(lv): return wall_piece(lv, ('mur1', 'W_lime:heavy'), 1)
def wall_railway_6_c(lv): return wall_piece(lv, ('W_lime:patch', 'W_ochre:patch'), 2, 'glass')
def wall_railway_6_d(lv): return wall_piece(lv, ('W_brick:brick', 'W_brick:brick'), 3, False, True, True)
def wall_railway_6_e(lv): return wall_piece(lv, ('mur2', 'W_conc:patch'), 4)
def billboard(lv):
    """12 m x 6 m hoarding on a lattice frame, catwalk and lamps: 15 m high. Front +X."""
    m = MB(lv); f = side(.35, 0, '+x'); b = side(-.35, 0, '-x'); z0, z1 = 8., 14.; st = sw('rust2'); ir = sw('dgrey')
    for g, nm in ((f, 'bb0'), (b, 'bb1')):
        k = (6, 3, 1)[lv]; P = cell(nm)
        for i in range(k):
            for j in range(3 if lv == 0 else 1): n3 = 3 if lv == 0 else 1; a0, a1, c0, c1 = i / k, (i + 1) / k, j / n3, (j + 1) / n3; m.poly([g.p(-6 + 12 * a, z0 + 6 * c, 0) for a, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], [P.uv(a, c, 1, 1) for a, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], 'X', [g.w] * 4)
        for q in ((-6.12, -6, z0 - .1, z1 + .1), (6, 6.12, z0 - .1, z1 + .1), (-6.1, 6.1, z0 - .12, z0), (-6.1, 6.1, z1, z1 + .12)): m.box(g, *q, -.06, .07, sw('grey'), ch=.012)
        m.lamps += [('AREA2', g.p(u, z0 - .5, 1.6), 190, (.95, .97, 1), Fr(g.o, g.u, -g.v, g.w)) for u in (-4.5, -1.5, 1.5, 4.5)]
        if lv < 2:
            m.box(g, -6, 6, z0 - .6, z0 - .55, .05, .95, sw('iron')); [m.bar(g.p(-6, z0 - .55 + h, .93), g.p(6, z0 - .55 + h, .93), .018, st) for h in (.5, 1.)] if lv == 0 else None
            for u in (-4.5, -1.5, 1.5, 4.5): m.path([g.p(u, z0 - .55, .9), g.p(u, z0 - .62, 1.6)], .022, ir); m.box(g.at(u, z0 - .6, 1.65).pitch(.6), -.2, .2, -.05, .1, -.12, .12, ir, ch=.02); m.box(g.at(u, z0 - .6, 1.65).pitch(.6), -.16, .16, .1, .11, -.09, .09, glow('tube'))
    m.box(f, -6, 6, z0, z1, -.7, -.001, ir, skip='f') if lv == 0 else None
    for y in (-4.2, 0, 4.2):
        L_ = [(-.27, y - .35), (.27, y - .35), (.27, y + .35), (-.27, y + .35)]
        for x, yy in L_: m.box(G(x, yy), -.05, .05, 0, z0 + 5.8 if lv == 0 else z0, -.05, .05, st, ch=.008, skip='ud')
        if lv < 2:
            for k in range(int(z0 / .9)):
                z = .2 + k * .9
                for (xa, ya), (xb, yb) in zip(L_, L_[1:] + L_[:1]): m.bar((xa, ya, z), (xb, yb, z + .9), .022, st); lv == 0 and m.bar((xa, ya, z), (xb, yb, z), .018, st)
        bx(m, -.8, .8, y - .7, y + .7, -.3, .25, conc(), ch=.03, skip='d')
    if lv < 2:
        for a, b_ in ((-4.2, 0), (0, 4.2)): m.bar((0, a, 1), (0, b_, 7.4), .035, st, 6); m.bar((0, a, 7.4), (0, b_, 1), .035, st, 6)
    ladder(m, (-.5, -3.8, .3), (-.5, -3.8, 8)); return m
def street_light(lv, led=False):
    """9 m tapered octagonal pole with an outreach arm to +X."""
    m = MB(lv); s = (12, 8, 5)[lv]; P = sw('galv'); m.bar((0, 0, 0), (0, 0, 8.6), .095, P, s, r2=.05)
    arm = [(0, 0, 8.4), (.12, 0, 8.75), (.45, 0, 9.), (1., 0, 9.12), (1.7, 0, 9.18)] if lv == 0 else [(0, 0, 8.6), (.45, 0, 9.), (1.7, 0, 9.18)]; m.path(arm, .032, P, 8 if lv == 0 else 4)
    f = Fr((1.6, 0, 9.18), (1, 0, 0), (0, 0, 1), (0, -1, 0)).roll(.1); m.box(f, 0, .72, -.03, .07, -.15, .15, sw('dgrey' if led else 'grey'), ch=.03); m.box(f, .12, .66, -.045, -.03, -.11, .11, glow('tube' if led else 'sodium'))
    m.lamps.append(('SPOT', (1.95, 0, 9.05), 420, (.9, .95, 1) if led else (1, .62, .3)))
    if lv < 2:
        m.box(G(0, 0), -.2, .2, 0, .025, -.2, .2, sw('rust2'), ch=.006); [m.bar((x, y, .02), (x, y, .09), .016, sw('iron'), 6, True) for x in (-.15, .15) for y in (-.15, .15)]; m.box(side(.085, 0, '+x'), -.07, .07, .7, 1.1, 0, .03, sw('dgrey'), ch=.01)
        for z in (2.2, 2.5, 5.6): m.rev((0, 0, z), [(.098 - z * .004, 0), (.105 - z * .004, .01), (.105 - z * .004, .05), (.098 - z * .004, .06)], s, sw('iron'))
        for i in range(2): m.box(side(.09, 0, '+x').at(0, 2.7 + i * .5), -.2, .2, 0, .42, 0, .02, sw('white'), front=cell(f'bill{i * 2}'))
        if lv == 0: m.box(Fr((0, 0, 1.6), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), -.16, .16, 0, .4, .08, .24, sw('grey'), ch=.015); m.path([(-.16, 0, 1.6), (-.12, 0, .8), (-.1, 0, 0)], .02, sw('black'), 6)
    bx(m, -.32, .32, -.32, .32, -.4, .0, conc(), ch=.02, skip='d'); return m
def street_light_led(lv): return street_light(lv, True)
ALL = ['apt_mumbai_a', 'apt_mumbai_b', 'apt_mumbai_c', 'chawl_a', 'shop_row_a', 'shop_row_b', 'town_house_a', 'town_house_b', 'town_house_c', 'town_house_d', 'office_glass', 'tower_modern', 'slum_cluster', 'factory_shed', 'overhead_tank', 'flyover_seg_24', 'wall_railway_6', 'wall_railway_6_b', 'wall_railway_6_c', 'wall_railway_6_d', 'wall_railway_6_e', 'metro_pier', 'billboard', 'street_light', 'street_light_led']
