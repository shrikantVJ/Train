from props_rural_parts import *
def flat_house(b, L, D, H, up, lo, line, zc=1.0, t=.23, z0=.45, front=(), left=(), right=(), back=(), dr=None, ver=1.9, over=.35, parapet=.75, col='sw:green', edge=None, inner_part=None, cols=4, colm=None, colstyle=0, slabm='T_concrete__rur', shut=('open', 'half', 'ajar'), par=0, W=130, steps=True, chaj=.5, frieze=None, dreg='door0', dfr='sw:yellow', grille=0):
    """Flat RCC-roofed village house. Openings are (y0,y1,z0,z1) above the plinth. Returns z of the terrace."""
    b.alias.update({'T_painted_metal__black': 'sw:black', 'T_steel_worn__galv': 'sw:steel', 'T_concrete_worn__rur': 'T_concrete__rur', 'T_plaster__int': 'T_plaster__white', 'GLASS_meter': 'sw:black', line: 'sw:cream', 'T_brick_red__rur': b.alias.get('T_brick_red__rur', 'T_concrete__rur' if par != 2 else 'T_brick_red__rur')})
    mo = two(up, lo, z0 + zc, line); sh = lambda ops: [(a, c, z0 + e, z0 + f) for a, c, e, f in ops]; ops = dict(front=sh(front) + ([(dr[0], dr[1], z0, z0 + dr[2])] if dr else []), left=sh(left), right=sh(right), back=sh(back))
    slab(b, slabm, -D / 2 - .06, D / 2 + ver, -L / 2 - .06, L / 2 + .06, 0, z0, .02, .7); b.box(slabm, (ver - .1, L, .012), (D / 2 + ver / 2 - .03, 0, z0 + .006)) if False else None
    if ver > .3: G = np.stack(np.meshgrid(np.linspace(D / 2, D / 2 + ver - .03, 5), np.linspace(-L / 2, L / 2, 14), indexing='ij'), -1); b.grid('T_concrete__redoxide', np.dstack([G, np.full(G.shape[:2], z0 + .008)]), None, False)
    walls4(b, L, D, H, t, ops, mo, 'T_plaster__int', z0); interior(b, L, D, H, z0, t, W=W, part=inner_part); k = 0
    for sd in ('front', 'left', 'right', 'back'):
        with face(b, sd, L, D):
            for o in ops[sd]:
                if o[2] == z0: door(b, *o, t, dreg, fr=dfr)
                else: window(b, *o, t, shut[k % len(shut)], col, chajja=chaj, grille=grille, edge=edge, slab=slabm); k += 1
            if frieze and sd in ('front', 'left', 'right'):
                n = L if sd == 'front' else D
                for a in np.arange(-n / 2, n / 2 - .01, 1.6): b.art(frieze, a, min(a + 1.6, n / 2), z0 + H - .42, z0 + H - .27, .011)
    zt = z0 + H; x1 = D / 2 + max(ver, over); slab(b, slabm, -D / 2 - over, x1, -L / 2 - over, L / 2 + over, zt, zt + .13, .02, .75, 'T_plaster__white')
    if edge: b.box(edge, (.014, L + 2 * over + .01, .10), (x1 + .002, 0, zt + .065), .003); [b.box(edge, (x1 + D / 2 + over, .014, .10), ((x1 - D / 2 - over) / 2, s * (L / 2 + over + .002), zt + .065), .003) for s in (-1, 1)]
    with b.at(x1, 0, 0): b.grime('streak', -L / 2 - over, L / 2 + over, zt - .02, zt + .13, .012, 3.1)
    zt += .13; px = [(-D / 2 - over + .08, x1 - .08)]
    if parapet:
        x0_, x1_ = -D / 2 - over + .07, x1 - .07; y_ = L / 2 + over - .07; mp = up if par != 2 else 'T_brick_red__rur'
        for (cx, cy, sx, sy) in ((x1_, 0, .11, 2 * y_ + .11), (x0_, 0, .11, 2 * y_ + .11), ((x0_ + x1_) / 2, y_, x1_ - x0_ - .1, .11), ((x0_ + x1_) / 2, -y_, x1_ - x0_ - .1, .11)):
            ln = max(sx, sy); alongy = sy > sx; ph = parapet
            if par == 1 and cx == x1_:   # open concrete lattice blocks along the front
                b.box(mp, (sx, sy, .22), (cx, cy, zt + .11), .01); b.box(mp, (sx + .06, sy, .09), (cx, cy, zt + ph - .045), .015); n = int(sy / .42)
                for i in range(n + 1): b.box(mp, (.11, .12, ph - .3), (cx, -sy / 2 + sy * i / n, zt + .22 + (ph - .3) / 2), .012)
                for i in range(n):
                    yc = -sy / 2 + sy * (i + .5) / n
                    for s in (-1, 1): b.box(lo, (.07, .045, .5), (cx, yc, zt + .22 + (ph - .31) / 2), .006, rx=s * .62)
            else:
                b.box(mp, (sx, sy, ph), (cx, cy, zt + ph / 2), .012); b.box(slabm if par == 2 else lo, (sx + .07, sy + .07, .06), (cx, cy, zt + ph), .015)
                n = max(1, int(ln / 1.4)); [b.box(mp, (.17, .2, ph + .02) if alongy else (.2, .17, ph + .02), (cx, cy - ln / 2 + ln * i / n, zt + ph / 2) if alongy else (cx - ln / 2 + ln * i / n, cy, zt + ph / 2), .015) for i in range(n + 1)]
        with b.at(x1_ + .057): b.grime('streak', -y_, y_, zt, zt + parapet - .03, .008, 4.1, off=1.3) if par != 1 else None
        for s, r in ((1, PI / 2), (-1, -PI / 2)):
            with b.at((x0_ + x1_) / 2, s * (y_ + .057), 0, rz=r): b.grime('streak', -(x1_ - x0_) / 2, (x1_ - x0_) / 2, zt, zt + parapet - .03, .008, 4.1, off=2.9 * s)
    if ver > .8 and cols:
        for i in range(cols):
            y = -L / 2 + .14 + (L - .28) * i / (cols - 1); x = D / 2 + ver - .2; cm = colm or up
            if colstyle == 0:
                b.box(lo, (.3, .3, .9), (x, y, z0 + .45), .02); b.box(cm, (.22, .22, H - .9), (x, y, z0 + .9 + (H - .9) / 2), .02); b.box(lo, (.34, .34, .08), (x, y, z0 + .92), .02); b.box(lo, (.32, .32, .1), (x, y, z0 + H - .05), .02); b.box(cm, (.27, .27, .07), (x, y, z0 + H - .16), .02)
            else: b.lathe(cm, [(.17, 0), (.17, .1), (.15, .14), (.125, .2), (.12, .9), (.135, .93), (.135, .98), (.12, 1.01), (.105, H - .4), (.12, H - .36), (.12, H - .3), (.105, H - .27), (.16, H - .1), (.18, H - .08), (.18, H)], 20, (x, y, z0), .8)
        slab(b, slabm, D / 2 + ver - .3, D / 2 + ver - .1, -L / 2, L / 2, z0 + H - .2, z0 + H, .01, 0)
    if steps and dr:
        yc = (dr[0] + dr[1]) / 2
        for i in range(2): b.box(slabm, (.32, 1.7 - i * .2, z0 * (i + 1) / 3), (D / 2 + ver + .48 - i * .3, yc, z0 * (i + 1) / 6), .02)
        b.floor_decal('dust', D / 2 + ver + .3, D / 2 + ver + 3.4, yc - 1.4, yc + 1.4, .02); b.floor_decal('kolam', D / 2 + ver + .8, D / 2 + ver + 2.5, yc - .85, yc + .85, .032)
    grime4(b, L, D, z0, H, off=L); 
    with b.at(D / 2 + ver): b.grime('splash', -L / 2 - .06, L / 2 + .06, 0, z0, .012, 4.) 
    for s, r in ((1, PI / 2), (-1, -PI / 2)):
        with b.at(ver / 2, s * (L / 2 + .06), 0, rz=r): b.grime('splash', -(D + ver) / 2, (D + ver) / 2, 0, z0, .012, 4.)
    tuft(b, [(x + (ver + .1 if x > 0 and abs(y) < L / 2 else 0), y, 0) for x, y, _ in ground_ring(L + .25, D + .25, 26, .2, b.rnd)], .22); return zt
def AT_uv(reg, n):
    x, y, w, h = AT.REG[reg]; t = np.linspace(.01, .99, n); U, V = np.meshgrid(t, t, indexing='ij'); return np.stack([(x + U * w) / AT.S, 1 - (y + V * h) / AT.S], -1)
def meter(b, y, z, x=0.):   # call in a wall frame
    b.box('sw:grey', (.14, .3, .42), (x + .07, y, z), .012); b.box('GLASS_meter', (.01, .16, .12), (x + .145, y, z + .08)); b.tube('sw:white', [(x + .03, y, z + .2), (x + .03, y, z + 1.6)], .013, 6); b.tube('sw:white', [(x + .03, y - .08, z - .2), (x + .03, y - .08, z - .9), (x + .03, y - .7, z - .9)], .011, 6)
PAL['GLASS_meter'] = ('#aab4b4', .1, 0, dict(alpha=.3))
def mast(b, x, y, z, h=1.6): b.tube('T_steel_worn__galv', [(x, y, z), (x, y, z + h - .15), (x + .04, y, z + h), (x + .16, y, z + h + .03)], .025, 8); b.lathe('sw:porcelain', [(.02, 0), (.045, .02), (.03, .04), (.045, .06), (.02, .09)], 10, (x + .06, y, z + h - .4))

def house_tn_flat_a(b):
    up, lo, ln = tint('turq', '#66b7ab'), tint('maroon', '#7a2f2b'), tint('butter', '#e2cd8e'); L, D, H = 8.4, 6.8, 3.0; w = lambda y, a=1.2: (y - a / 2, y + a / 2, 1.0, 2.2)
    zt = flat_house(b, L, D, H, up, lo, ln, front=[w(-2.7), w(2.6)], dr=(-.55, .55, 2.15), left=[w(1.6), w(-1.7)], right=[w(1.9, .9)], back=[w(-2), w(2)], edge=lo, inner_part=-1.2, dreg='door0', grille=1, col='sw:green')
    with b.at(.2, -L / 2 - .92, 0): stairs(b, 17, zt / 17, .27, .95)
    b.box('T_concrete_worn__rur', (1.2, 1.25, .14), (-4.9 + .5, -L / 2 - .78, zt - .07), .015); b.box(up, (.25, .9, zt - .14), (-4.75, -L / 2 - .9, (zt - .14) / 2), .015)
    tank(b, -2.2, 2.4, zt); dish(b, -2.8, -.6, zt); mast(b, -.8, 4.1, zt - .4, 2.2); clothesline(b, (1.2, -3.6, zt + 1.85), (1.4, 3.4, zt + 1.85), [('cloth0', 1.15, 1.35), ('cloth1', 1.1, .9), ('cloth3', 1.2, 1.4), ('cloth2', .7, .75), ('cloth0', .5, .6)], 1, 'sw:lwood')
    with face(b, 'front', L, D):
        bulb(b, .02, 1.15, .45 + 2.45); meter(b, -1.35, .45 + 1.7); b.art('poster0', 1.12, 1.62, .45 + 1.15, .45 + 1.9, .013); b.grime('crack', -3.9, -3.0, 2.2, 3.3, .015); b.grime('damp', 2.8, 4.1, 1.2, 2.6, .0155)
    with face(b, 'left', L, D): b.art('ad_ta', -1.0, 0.9, 1.75, 2.7, .012); b.grime('peel', 1.2, 2.6, .9, 2.2, .015)
    with face(b, 'back', L, D): b.tube('sw:grey', [(.06, -.2, 0), (.06, -.2, 3.4)], .04, 8); b.grime('damp', -1.2, .8, .6, 2.6, .0155)
    b.box('T_concrete__redoxide', (.5, 1.9, .42), (D / 2 + .35, 3.1, .45 + .21), .03); [pot(b, D / 2 + 1.5, -3.5 + i * .4, .46, .17, m) for i, m in enumerate(('sw:steel', 'sw:orange', 'sw:turq'))]; tulsi(b, D / 2 + 3.4, 2.6)
    for i in range(3): b.lathe('sw:clay', [(.1, 0), (.15, .24), (.17, .25), (.17, .29), (.13, .29), (.12, .24), (0, .23)], 14, (D / 2 + 1.72, 1.6 + i * .55, .46)); tuft(b, [(D / 2 + 1.72, 1.6 + i * .55, .68)], .42, 's2:leaf', 22, .05)
def house_tn_flat_b(b):
    up, lo, ln = tint('rose', '#d89a9a'), tint('blue', '#3f6d9c'), tint('milk', '#e6e0cf'); L, D, H = 6.8, 6.2, 2.95; w = lambda y, a=1.1: (y - a / 2, y + a / 2, 1.0, 2.15)
    zt = flat_house(b, L, D, H, up, lo, ln, front=[w(1.9, 1.3)], dr=(-1.5, -.5, 2.1), left=[w(0)], right=[w(1.2), w(-1.5, .7)], back=[w(1.2)], ver=1.5, cols=3, colstyle=1, colm=ln, par=1, edge=ln, dreg='door1', dfr='sw:lwood', col='sw:blue', inner_part=.6, shut=('half', 'closed', 'open'))
    for x, y in ((-2.7, 2.9), (-2.7, -2.9), (0, 2.9), (0, -2.9)):   # columns left for a future floor, starter bars out
        b.box('T_concrete_worn__rur', (.24, .24, .95), (x, y, zt + .47), .012)
        for i in (-1, 1):
            for j in (-1, 1): b.tube('sw:rust', [(x + i * .08, y + j * .08, zt + .9), (x + i * .08, y + j * .08, zt + 1.55), (x + i * .13, y + j * .12, zt + 1.9)], .009, 5)
    tank(b, -1.2, 1.3, zt, .46, 1.0, 'sw:blue'); mast(b, 1.2, -3.35, zt - .5); dish(b, -2.3, -1.4, zt, -.4)
    b.box('T_brick_red__rur', (.9, 1.5, .5), (-1.5, -1.6, zt + .25), .01); [b.box('sw:clay', (.22, .11, .075), (-1.5 + b.rnd.uniform(-.3, .3), -1.6 + b.rnd.uniform(-.5, .5), zt + .54), .005, rz=b.rnd.random() * 3) for _ in range(9)]
    with face(b, 'front', L, D): bulb(b, .02, -.15, .45 + 2.4); b.art('poster1', -2.35, -1.85, 1.65, 2.4, .013); b.art('poster0', -2.9, -2.42, 1.6, 2.32, .0135); b.grime('peel', .1, 1.1, .7, 1.7, .015); meter(b, 3.0, 2.0)
    with face(b, 'right', L, D): b.art('ad_ta2', -1.0, .7, 1.75, 2.6, .012); b.tube('sw:white', [(.05, 2.7, 0), (.05, 2.7, 3.2)], .035, 8)
    clothesline(b, (3.9, 3.5, 1.9), (.4, 4.6, 1.9), [('cloth2', .7, .8), ('cloth3', 1.1, 1.3), ('cloth1', 1., .85)], 3, 'T_bark_tree__pole'); [pot(b, D / 2 + 1.0, 2.2 + i * .42, .46, .17, m, k) for i, (m, k) in enumerate((('sw:lime', 0), ('sw:steel', 0), ('sw:red', 1)))]
def house_tn_flat_c(b):
    up, lo, ln = tint('lemon', '#dcc65e'), tint('leaf', '#4f7f4d'), tint('milk', '#e6e0cf'); L, D, H = 7.6, 7.4, 3.0; w = lambda y, a=1.2: (y - a / 2, y + a / 2, 1.0, 2.2)
    zt = flat_house(b, L, D, H, up, lo, ln, front=[w(-2.3), w(2.5, 1.0)], dr=(.2, 1.3, 2.15), left=[w(1.8), w(-1.8)], right=[w(2.2)], back=[w(0)], ver=1.7, cols=3, edge=lo, dreg='door2', inner_part=-.6, col='sw:brown', grille=1, parapet=0)
    with b.at(-1.3, .0, zt - .02):   # first-floor room with a balcony in front
        L2, D2 = 7.0, 4.9; mo = two(up, lo, .75, ln); op = dict(front=[w(-1.9), (.9, 1.9, 0.02, 2.1)], left=[w(.2)], right=[w(.2)], back=[w(1.5)]); walls4(b, L2, D2, 2.8, .2, op, mo, 'T_plaster__int', 0); interior(b, L2, D2, 2.8, 0, .2, W=110, col=WARM)
        for i, sd in enumerate(('front', 'left', 'right', 'back')):
            with face(b, sd, L2, D2): [door(b, *o, .2, 'door2', fr='sw:lwood', thoranam=False, no=False, dots=False) if o[2] < .1 else window(b, *o, .2, ('open', 'closed', 'half', 'ajar')[i], 'sw:brown', grille=1, edge=lo) for o in op[sd]]
        slab(b, 'T_concrete__rur', -D2 / 2 - .4, D2 / 2 + .9, -L2 / 2 - .35, L2 / 2 + .35, 2.8, 2.92, .02, .8, 'T_plaster__white'); grime4(b, L2, D2, 0, 2.8, splash=.5)
        b.box(lo, (.014, L2 + .71, .1), (D2 / 2 + .902, 0, 2.86), .003); [b.box(up, (.1, L2 + .6, .35), (s, 0, 3.09), .012) for s in (-D2 / 2 - .32, D2 / 2 + .82)]; [b.box(up, (D2 + 1.2, .1, .35), (.25, s * (L2 / 2 + .27), 3.09), .012) for s in (-1, 1)]; tank(b, -1.2, -1.8, 2.92); dish(b, 1.2, 2.2, 2.92)
        with face(b, 'front', L2, D2): bulb(b, .02, .3, 2.25, 40)
        with face(b, 'left', L2, D2): b.art('ad_ta', -1.9, -.6, 1.3, 1.95, .012)
    x1 = D / 2 + 1.7
    for y in np.linspace(-L / 2 - .25, L / 2 + .25, 46): b.lathe('T_plaster__white', [(.045, 0), (.045, .04), (.03, .07), (.055, .25), (.05, .34), (.028, .5), (.045, .62), (.045, .66)], 8, (x1 - .1, y, zt)) if abs(y * 6 % 1) < 2 else None
    b.box(lo, (.16, L + .7, .09), (x1 - .1, 0, zt + .7), .02); b.box(lo, (.13, L + .7, .06), (x1 - .1, 0, zt + .02), .01); [b.box(up, (.2, .2, .9), (x1 - .1, y, zt + .45), .02) for y in (-L / 2 - .25, 0, L / 2 + .25)]
    for s in (-1, 1): b.box(up, (3.0, .11, .7), (x1 - 1.6, s * (L / 2 + .28), zt + .35), .012); b.box(lo, (3.0, .17, .07), (x1 - 1.6, s * (L / 2 + .28), zt + .72), .015)
    clothesline(b, (2.9, -3.7, zt + 1.75), (2.9, .5, zt + 1.75), [('cloth3', 1.2, 1.35), ('cloth0', 1.1, 1.4), ('cloth2', .7, .8)], 5, 'sw:blue')
    with face(b, 'front', L, D): bulb(b, .02, 0, .45 + 2.45); b.art('poster1', -1.35, -.85, 1.6, 2.35, .013); meter(b, 3.4, 2.1)
    with b.at(-.2, -L / 2 - .9, 0): stairs(b, 17, zt / 17, .26, .9, rail='sw:maroon')
    b.box('T_concrete_worn__rur', (1.2, 1.2, .14), (-5.1, -L / 2 - .7, zt - .07), .015); b.box(up, (.22, .85, zt - .14), (-5.5, -L / 2 - .85, zt / 2 - .07), .015); tulsi(b, x1 + 1.6, -2.4)

def mud_house(b, L, D, H, up, lo, zc, ops, z0=.4, t=.32, W=70, m2='T_plaster__mud', reg='door2'):
    G = b; slab(b, m2, -D / 2 - .5, D / 2 + 1.0, -L / 2 - .4, L / 2 + .4, 0, z0, .05, .6); mo = two(up, lo, z0 + zc, tint('ochre', '#b8763a'), .06); o2 = {k: [(a, c, z0 + e, z0 + f) for a, c, e, f in v] for k, v in ops.items()}; walls4(b, L, D, H, t, o2, mo, 'T_plaster__mud', z0, .55)
    x, y = D / 2 - t, L / 2 - t; g = np.stack(np.meshgrid(np.linspace(-x, x, 5), np.linspace(-y, y, 6), indexing='ij'), -1); b.grid(m2, np.dstack([g, np.full(g.shape[:2], z0 + .005)]), None, False)
    with b.at(-x, 0): b.box('sw:dgrey', (.4, .8, .5), (.25, -.8, z0 + .25), .02); [pot(b, .3, .3 + i * .36, z0, .15, 'sw:clay') for i in range(3)]; light(b, (1.2, 0, z0 + H - .3), W, WARM, .1); V, F = ico(1); b.add('EMIT_bulb', V * .04 + [1.2, 0, z0 + H - .15], F, smooth=True)
    for sd, v in o2.items():
        with face(b, sd, L, D):
            for o in v:
                if abs(o[2] - z0) < .01: door(b, *o, t, reg, fr='sw:wood', thoranam=False, no=False, ang=1.1)
                else: window(b, *o, t, 'none', chajja=0, fr='sw:wood', slab=m2)
    b.box('sw:brown', (D - .04, L - .04, .04), (0, 0, z0 + H + .0))
    grime4(b, L, D, z0, H, streak=0, splash=.6)
def bamboo(b, a, c, r=.035, m='T_bark_tree__pole'):
    a, c = np.array(a, float), np.array(c, float); n = 5; P = a + (c - a) * np.linspace(0, 1, n)[:, None]; P[1:-1] += np.random.randn(n - 2, 3) * .012; b.tube(m, P, np.linspace(r, r * .75, n), 7)
def house_thatch_a(b):
    up, lo = tint('lime', '#d9d2bd'), tint('redband', '#8a3b2b'); L, D, H = 7.2, 4.4, 2.15; mud_house(b, L, D, H, up, lo, .5, dict(front=[(-.5, .45, 0, 1.75), (1.5, 2.1, .9, 1.5)], left=[(-.3, .3, .9, 1.5)], back=[(-.3, .3, 1., 1.5)]))
    z = .4 + H - .35; ex, ey = D / 2 + 1.25, L / 2 + .8; r = 1.6; zr = z + 2.5; T = 4
    thatch(b, (ex, -ey, z - .25), (ex, ey, z - .25), (.0, r, zr), (.0, -r, zr), n=1300, seed=1, nu=22); thatch(b, (-ex, ey, z), (-ex, -ey, z), (0, -r, zr), (0, r, zr), n=1000, seed=2, nu=22); thatch(b, (ex, ey, z - .25), (-ex, ey, z), (0, r, zr), (0, r, zr), n=700, seed=3); thatch(b, (-ex, -ey, z), (ex, -ey, z - .25), (0, -r, zr), (0, -r, zr), n=700, seed=4)
    b.tube('T_thatch__rur', [(0, -r - .15, zr + .12), (0, -r * .4, zr + .24), (0, r * .4, zr + .22), (0, r + .15, zr + .1)], [.14, .2, .2, .14], 12); n = 420; P = np.c_[np.random.randn(n) * .06, np.random.uniform(-r - .2, r + .2, n), zr + .3 + np.random.rand(n) * .06]; sd = np.random.choice((-1, 1), n); b.blades('T_thatch__blades', P, np.c_[sd * np.random.uniform(.3, .6, n), np.random.randn(n) * .08, -np.random.uniform(.15, .45, n)], .025, .1, 1)
    for sx in (-1, 1):   # straw rolls laid over the hips where two roof planes meet
        for sy in (-1, 1):
            e = np.array([sx * (ex + .04), sy * (ey + .04), z - (.25 if sx > 0 else 0) + .1]); q = np.array([0, sy * r, zr + .17]); t = np.linspace(0, 1, 9)[:, None]; P = e + (q - e) * t; P[1:-1] += np.random.randn(7, 3) * .018; b.tube('T_thatch__rur', P, np.linspace(.13, .17, 9), 10); k = 230; u = np.random.rand((k))[:, None]; d = nrm(e - q); sd = nrm(np.cross(d, Z_)) * np.random.choice((-1, 1), k)[:, None]
            b.blades('T_thatch__blades', e + (q - e) * u + Z_ * .13 + np.random.randn(k, 3) * .02, (sd * np.random.uniform(.25, .55, (k, 1)) + d * np.random.uniform(.2, .5, (k, 1)) - Z_ * np.random.uniform(.05, .22, (k, 1))), .025, .12, 1)
    for y in np.linspace(-2.9, 2.9, 7): bamboo(b, (0, y * .5, zr - .05), (ex + .12, y, z - .2), .03)
    for s in (-1, 1): bamboo(b, (s * .75, -2.4, z + 1.9), (s * .75, 2.4, z + 1.9), .028); bamboo(b, (s * 1.75, -3.1, z + 1.02), (s * 1.75, 3.1, z + 1.0), .028)
    for y in (-3.3, -1.2, 1.2, 3.3): bamboo(b, (D / 2 + .85, y, .35), (D / 2 + .85, y, z + .25), .06)
    bamboo(b, (D / 2 + .85, -3.6, z + .12), (D / 2 + .85, 3.6, z + .12), .05)
    with face(b, 'front', L, D): bulb(b, .02, .9, .4 + 1.75, 35, arm=.2); b.art('poster2', -1.4, -.95, 1.2, 1.85, .013); b.grime('soot', -3.3, -1.7, 1.0, 2.5, .015)
    b.box('T_plaster__mud', (.55, 2.2, .3), (D / 2 + .38, -2.3, .55), .06); [pot(b, D / 2 + .7, 2.0 + i * .4, .4, .17, m) for i, m in enumerate(('sw:clay', 'sw:steel', 'sw:clay'))]; b.lathe('sw:grey', [(.0, 0), (.34, .0), (.36, .28), (.25, .3), (.12, .16), (0, .14)], 18, (D / 2 + 2.1, 2.7, 0)); bamboo(b, (D / 2 + 2.05, 2.7, .15), (D / 2 + 1.0, 3.4, 1.9), .035)
    clothesline(b, (3.9, -4.6, 1.75), (.6, -5.0, 1.75), [('cloth1', 1.1, .9), ('cloth0', 1.1, 1.25)], 6, 'T_bark_tree__pole'); tuft(b, ground_ring(L + 1.2, D + 2.2, 30, .3, b.rnd), .25); b.floor_decal('kolam', D / 2 + 1.25, D / 2 + 2.45, -.65, .55, .032)
def house_thatch_b(b):
    up, lo = tint('skywash', '#8fb4c4'), tint('indigo', '#38506f'); L, D, H = 8.0, 4.2, 2.1; mud_house(b, L, D, H, up, lo, .55, dict(front=[(.6, 1.5, 0, 1.75), (-2.6, -1.9, .85, 1.5)], right=[(-.3, .3, .9, 1.5)]), W=65, reg='door1')
    z = .4 + H - .3; ex, y1 = D / 2 + 1.1, L / 2 + .55; zr = z + 2.35
    for s, sd in ((1, 11), (-1, 12)): thatch(b, (s * ex, -s * y1, z - .1), (s * ex, s * y1, z - .1), (0, s * y1, zr), (0, -s * y1, zr), m='T_thatch__rur', mb='T_thatch__palm', n=1500, ln=.75, w=.03, seed=sd, nu=24, courses=4)
    n = 520; P = np.c_[np.random.randn(n) * .07, np.random.uniform(-y1, y1, n), zr + .2 + np.random.rand(n) * .08]; sd = np.random.choice((-1, 1), n); b.blades('T_thatch__palm', P, np.c_[sd * np.random.uniform(.35, .75, n), np.random.randn(n) * .1, -np.random.uniform(.25, .6, n)], .035, .1, 1)
    for s in (-1, 1):   # gable ends: mud triangle and plaited palm-leaf screen
        yy = s * (L / 2 - .16); b.extrude(up, [(-D / 2, .4 + H - .02), (D / 2, .4 + H - .02), (0, zr - .1)], yy - .15, yy + .15, 'y'); [bamboo(b, (q * ex, s * (y1 - .08), z - .1), (0, s * (y1 - .08), zr + .02), .035) for q in (-1, 1)]
    for y in np.linspace(-3.8, 3.8, 9): [bamboo(b, (0, y, zr), (s * (ex + .08), y, z - .16), .028) for s in (-1, 1)]
    for s in (-1, 1): [bamboo(b, (s * q, -y1, zr - q * 1.0 + .24), (s * q, y1, zr - q * 1.0 + .22), .026) for q in (.7, 1.9)]
    for y in (-3.8, -1.3, 1.3, 3.8): bamboo(b, (D / 2 + .8, y, .35), (D / 2 + .8, y, z + .35), .055)
    bamboo(b, (D / 2 + .8, -4.1, z + .28), (D / 2 + .8, 4.1, z + .28), .045)
    P = []; [P.append((D / 2 + .84, y, zz)) for y in np.linspace(-3.75, -1.35, 40) for zz in (1.95, 1.45, .95)]; P = np.array(P); b.blades('T_thatch__palm', P, np.c_[np.random.randn(len(P)) * .02, np.random.choice((-.35, .35), len(P)), -np.full(len(P), .62)], .075, 0, .2, 2); [b.rod('T_bark_tree__pole', (D / 2 + .86, -3.8, zz), (D / 2 + .86, -1.3, zz), .018, 6) for zz in (.5, 1.2, 1.95)]
    with face(b, 'front', L, D): bulb(b, .02, 2.0, 2.15, 35, arm=.2); b.art('poster0', 2.3, 2.75, 1.25, 1.9, .013)
    with b.at(D / 2 + 1.9, -2.6): b.box('sw:wood', (.75, 1.8, .05), (0, 0, .42), .01); [b.rod('T_bark_tree__pole', (i * .33, j * .85, 0), (i * .33, j * .85, .5), .035, 7, True) for i in (-1, 1) for j in (-1, 1)]; [b.rod('sw:lwood', (-.33, y, .46), (.33, y + .12, .46), .008, 4) for y in np.linspace(-.8, .7, 18)]
    [pot(b, D / 2 + .75, 2.4 + i * .4, .4, .17, m) for i, m in enumerate(('sw:steel', 'sw:clay'))]; tuft(b, ground_ring(L + 1.2, D + 2.2, 30, .3, b.rnd), .25); clothesline(b, (3.6, 4.9, 1.75), (.2, 5.1, 1.75), [('cloth3', 1.1, 1.3), ('cloth2', .7, .8)], 8, 'T_bark_tree__pole')

def house_ap_flat_a(b):
    up, lo, ln = tint('apblue', '#79a9cf'), tint('white2', '#dfdacb'), tint('brickband', '#9a3e2c'); L, D, H = 8.8, 6.4, 3.1; w = lambda y, a=1.1: (y - a / 2, y + a / 2, .95, 2.15)
    zt = flat_house(b, L, D, H, up, lo, ln, front=[w(-2.6), w(2.6)], dr=(-.55, .55, 2.2), left=[w(1.4), w(-1.6)], right=[w(0)], back=[w(-2), w(2)], zc=.75, ver=1.7, colstyle=1, colm=lo, edge=ln, parapet=.55, dreg='door2', dfr='sw:yellow', col='sw:brown', inner_part=1.3, frieze='frieze', z0=.6, slabm='T_concrete__slate')
    for y in (-1.0, 1.0): b.box(lo, (1.1, .55, .5), (D / 2 + .95, y * 2.6, .6 + .25), .03)
    tank(b, -1.8, -2.6, zt, .5, 1.1); mast(b, 0, 4.4, zt - .5); dish(b, -1.5, 2.7, zt)
    # shade of dry palm over part of the terrace, on poles
    [bamboo(b, (x, y, zt), (x, y, zt + 2.1), .05) for x in (-.2, 2.6) for y in (-.9, 2.2)]; thatch(b, (2.9, -1.2, zt + 1.95), (2.9, 2.5, zt + 1.95), (-.6, 2.5, zt + 2.3), (-.6, -1.2, zt + 2.3), th=.1, mb='T_thatch__palm', n=380, ln=.6, w=.035, seed=5, nu=8, nv=4, courses=3)
    with face(b, 'front', L, D): bulb(b, .02, 1.0, .6 + 2.45); b.art('poster2', -1.35, -.85, 1.75, 2.5, .013); meter(b, 3.7, 2.2); b.grime('peel', -4.2, -3.3, 1.2, 2.1, .015)
    with face(b, 'left', L, D): b.art('ad_te', -.95, .75, 1.85, 2.7, .012)
    [pot(b, D / 2 + 1.35, -4.0 + i * .4, .61, .17, m) for i, m in enumerate(('sw:copper', 'sw:steel', 'sw:steel'))]; tulsi(b, D / 2 + 3.2, -2.4, 'sw:yellow', 'sw:red')
def house_ap_flat_b(b):
    up, lo, ln = tint('pista', '#b9cf97'), tint('ochre2', '#b56a33'), tint('milk', '#e6e0cf'); L, D, H = 7.4, 5.6, 3.0; w = lambda y, a=1.0: (y - a / 2, y + a / 2, .95, 2.1)
    zt = flat_house(b, L, D, H, up, lo, ln, front=[w(-1.9, 1.2), w(2.9, .7)], dr=(.6, 1.6, 2.1), left=[w(0)], right=[w(1)], back=[w(1.6)], zc=.9, ver=.9, cols=0, over=.3, edge=ln, parapet=.45, par=2, dreg='door0', col='sw:turq', frieze='frieze', z0=.5, slabm='T_concrete__slate', shut=('ajar', 'open', 'closed'), inner_part=-.2)
    # timber-post awning of old corrugated sheet
    for y in (-3.5, -.9, 1.0, 3.5): b.rod('T_bark_tree__pole', (D / 2 + 2.3, y, 0), (D / 2 + 2.25, y, 2.42), .05, 8, True)
    bamboo(b, (D / 2 + 2.27, -3.8, 2.42), (D / 2 + 2.27, 3.8, 2.42), .045); a = .17
    with b.at(D / 2 + .05, 0, 2.95, ry=a): corrugated(b, 7.7, 2.6, 'T_rust__rur', .1, .013, .86, 3, nx=4)
    for k in range(5): b.rock('T_rock_granite__rur', (.13, .1, .07), (D / 2 + .5 + k * .35, -3.2 + k * 1.6, 2.95 - k * .06), k, 2)
    tank(b, -1.4, 2.2, zt, .45, .95); mast(b, 1.6, -3.7, zt - .5, 1.3); clothesline(b, (-1.8, -3.2, zt + 1.7), (1.6, -2.9, zt + 1.7), [('cloth0', 1.2, 1.3), ('cloth1', 1., .8)], 9, 'sw:lwood')
    with face(b, 'front', L, D): bulb(b, .02, 0.1, 2.75, arm=.25); b.art('poster2', -3.2, -2.72, 1.5, 2.2, .013); meter(b, 2.15, 2.15)
    with face(b, 'right', L, D): b.art('ad_te', -2.2, -.5, 1.7, 2.55, .012); b.grime('damp', -.2, 1.8, .7, 2.2, .0155)
    b.box('T_concrete__slate', (.5, 2.0, .09), (D / 2 + 1.5, -2.2, .46), .02); [b.box('T_concrete__slate', (.45, .12, .42), (D / 2 + 1.5, -2.2 + s * .75, .21), .02) for s in (-1, 1)]; [pot(b, D / 2 + .6, 3.0 - i * .38, .51, .16, m, k) for i, (m, k) in enumerate((('sw:red', 1), ('sw:steel', 0), ('sw:copper', 0)))]
def stones(b, n, w, h, z0, ops, m='T_stone_masonry__rur', seed=0, mats=('T_concrete__slate', 'T_stone_masonry__rur')):
    """Proud irregular blocks over a masonry skin, call inside a wall frame."""
    rs = random.Random(seed)
    for _ in range(n):
        y, z, sy, sz = rs.uniform(-w / 2 + .2, w / 2 - .2), z0 + rs.uniform(.1, h - .1), rs.uniform(.2, .52), rs.uniform(.12, .26)
        if any(a - sy / 2 - .1 < y < c + sy / 2 + .1 and e - .25 < z < f + .3 for a, c, e, f in ops): continue
        b.box(mats[rs.random() < .35], (.12, sy, sz), (rs.uniform(-.045, -.02), y, z), .025, rx=rs.uniform(-.05, .05), rz=rs.uniform(-.05, .05), ry=rs.uniform(-.06, .06))
def house_stone_a(b):
    L, D, H, z0, t = 9.0, 5.6, 2.9, .5, .45; m = 'T_stone_masonry__rur'; b.alias.update({'T_steel_worn__galv': 'sw:steel'}); ops = dict(front=[(-.5, .5, z0, z0 + 1.95), (2.0, 2.7, z0 + 1.0, z0 + 1.9), (-2.8, -2.1, z0 + 1.0, z0 + 1.9)], left=[(-.3, .3, z0 + 1.2, z0 + 1.9)], back=[(1.0, 1.6, z0 + 1.2, z0 + 1.9)]); slab(b, m, -D / 2 - .15, D / 2 + 1.6, -L / 2 - .15, L / 2 + .15, 0, z0, .03, .8)
    walls4(b, L, D, H, t, ops, one(m), 'T_plaster__white', z0); interior(b, L, D, H, z0, t, m='T_plaster__white', floor='T_concrete__slate', W=90, col=WARM, part=1.4)
    for i, sd in enumerate(('front', 'left', 'right', 'back')):
        with face(b, sd, L, D):
            n = L if sd in ('front', 'back') else D; stones(b, 62 if n == L else 38, n, H, z0, ops.get(sd, []), seed=i)
            for o in ops.get(sd, []):
                if o[2] == z0: door(b, *o, t, 'door0', fr='sw:green', thoranam=True)
                else: window(b, *o, t, 'none' if i else 'open', 'sw:green', fr='sw:green', chajja=0, slab='T_concrete__slate', stain=False)
                b.box('T_concrete__slate', (.22, o[1] - o[0] + .6, .2), (-.03, (o[0] + o[1]) / 2, o[3] + .1), .025)
            for z in np.arange(z0 + .14, z0 + H - .1, .29): k = round((z - z0) / .29) % 2; [b.box('T_concrete__slate', (.3 if k else .16, .3 if k else .45, .26), (-.12, s * (n / 2 - (.12 if k else .2)), z), .025) for s in (-1, 1)]
    # roof of Cuddapah stone slabs carrying lime-earth, projecting eave slabs
    zt = z0 + H; rs = b.rnd
    for sd in ('front', 'left', 'right', 'back'):
        with face(b, sd, L, D):
            n = L if sd in ('front', 'back') else D; y = -n / 2 - (.45 if n == L else 0)
            while y < n / 2 + (.4 if n == L else 0): w = rs.uniform(.5, .85); b.box('T_concrete__slate', (1.05 + rs.uniform(-.08, .1), w - .015, .06), (.05, y + w / 2, zt + .05 + rs.uniform(0, .02)), .012, ry=rs.uniform(-.01, .02)); y += w
    G = np.stack(np.meshgrid(np.linspace(-D / 2, D / 2, 9), np.linspace(-L / 2, L / 2, 13), indexing='ij'), -1); hz = zt + .2 + .08 * fbm(np.dstack([G, G[..., :1]]), 3); b.grid('T_soil_red__rur', np.dstack([G, hz]), None, True)
    for sd in ('front', 'left', 'right', 'back'):
        with face(b, sd, L, D): n = L if sd in ('front', 'back') else D; b.box(m, (.3, n, .32), (-.15, 0, zt + .22), .04)
    # verandah: slab roof on dressed stone posts
    for y in (-4.2, -2.1, 0 - 1.0, 1.0, 2.1, 4.2): b.box('T_concrete__slate', (.2, .2, 2.25), (D / 2 + 1.4, y, z0 + 1.12), .02); b.box('T_concrete__slate', (.45, .28, .12), (D / 2 + 1.4, y, z0 + 2.3), .02)
    b.box('T_concrete__slate', (.2, L + .2, .18), (D / 2 + 1.4, 0, z0 + 2.45), .02); y = -L / 2 - .25
    while y < L / 2 + .2: w = rs.uniform(.55, .8); b.box('T_concrete__slate', (1.95, w - .02, .065), (D / 2 + .82, y + w / 2, z0 + 2.6 + rs.uniform(0, .015)), .012, ry=.04); y += w
    [b.box('T_concrete__slate', (.34, 2.0 - i * .3, .17 * (i + 1)), (D / 2 + 2.1 - i * .32, 0, .085 * (i + 1)), .025) for i in range(2)]
    with face(b, 'front', L, D): bulb(b, .02, 1.1, z0 + 2.1, 40); b.art('poster2', -1.4, -.95, z0 + 1.1, z0 + 1.8, .03); b.grime('splash', -L / 2, L / 2, z0, z0 + .6, .035, 5.)
    b.box('T_soil_red__rur', (.9, .9, .5), (-1.2, -2.6, zt + .4), .1); [pot(b, D / 2 + .5, 3.0 + i * .4, z0, .17, m) for i, m in enumerate(('sw:clay', 'sw:copper', 'sw:clay'))]; tuft(b, [(-1 + rs.uniform(-1.5, 1.5), rs.uniform(-4, 4), zt + .24) for _ in range(14)], .22); tuft(b, ground_ring(L + .5, D + .4, 24, .2, rs), .25); tank(b, -1.5, 2.6, zt + .2, .4, .85, 'sw:blue')

def gable_house(b, L, D, H, z0, t, ops, mo, mg, pitch, over=.6, gover=.45, ver=1.5, roof='tile', seed=0, W=120, wall_in='T_plaster__int', inner_part=None, floor='T_concrete__redoxide', slabm='T_concrete_worn__rur', col=COOL):
    """Ridge along Y. Returns ridge height."""
    b.alias.update({'T_painted_metal__black': 'sw:black', 'T_steel_worn__galv': 'sw:steel', 'T_plaster__int': 'T_plaster__white', 'GLASS_meter': 'sw:black', 'T_wood_planks__rur': 'sw:brown', 'T_concrete__rur': 'T_concrete__slate', tint('milk', '#e6e0cf'): 'sw:cream', tint('brickband', '#9a3e2c'): 'sw:clay'})
    slab(b, slabm, -D / 2 - .1, D / 2 + ver, -L / 2 - .1, L / 2 + .1, 0, z0, .02, .8); o2 = {k: [(a, c, z0 + e, z0 + f) for a, c, e, f in v] for k, v in ops.items()}; walls4(b, L, D, H, t, o2, mo, wall_in, z0); interior(b, L, D, H, z0, t, W=W, part=inner_part, floor=floor, m=wall_in, col=col)
    ze = z0 + H; tp = math.tan(pitch); zr = ze + tp * D / 2
    for s in (-1, 1): b.extrude(mg, [(-D / 2, ze - .01), (D / 2, ze - .01), (0, zr - .02)], s * (L / 2 - t / 2) - t / 2, s * (L / 2 - t / 2) + t / 2, 'y')
    for s in (1, -1):
        ov = (ver + .35) if s > 0 else over; S = (D / 2 + ov) / math.cos(pitch); 
        with b.at(0, 0, zr + .1, rz=0 if s > 0 else PI):
            with b.at(ry=pitch):
                Wd = L + 2 * gover; b.grid('T_wood_planks__rur', [[(x, y, -.07) for y in np.linspace(-Wd / 2, Wd / 2, 10)] for x in np.linspace(0, S - .03, 7)], None, False, True)
                for y in np.linspace(-Wd / 2 + .08, Wd / 2 - .08, 13): b.box('sw:brown', (S - .05, .06, .1), (S / 2, y, -.12), .006)
                if roof == 'tile': [b.box('sw:brown', (.04, Wd, .03), (x, 0, -.05)) for x in np.arange(.3, S, .66)]; tiles(b, Wd, S, seed=seed + s)
                else: corrugated(b, Wd, S, 'T_rust__rur', .11, .015, .9, seed + s, two=False, nx=5)
                b.box('sw:brown', (.03, Wd, .16), (S - .02, 0, -.09), .006)
                for q in (-1, 1): b.box('sw:brown', (S, .03, .2), (S / 2, q * (Wd / 2 + .01), -.06), .006)
    if roof == 'tile':
        n = int((L + 2 * gover) / .36)
        for i in range(n): y = -(L + 2 * gover) / 2 + (i + .5) * (L + 2 * gover) / n; a = np.linspace(-.25, PI + .25, 8); q = np.stack([np.c_[np.cos(a) * r, np.full(8, y + dy), np.sin(a) * r * .8 + zr + .1] for dy, r in ((-.2, .13), (.19, .15), (.19, .125))], 1); b.grid('T_plaster__terradark' if b.rnd.random() < .3 else 'T_plaster__terracotta', q, None, True, True)
    else: b.tube('T_steel_worn__galv', [(0, -L / 2 - gover, zr + .1), (0, L / 2 + gover, zr + .1)], .09, 10)
    return zr, o2
def house_mh_tile_a(b):
    up, lo, ln = tint('mhblue', '#5f97b8'), tint('mhochre', '#a65f35'), tint('milk', '#e6e0cf'); L, D, H = 9.2, 5.8, 2.7; ver = 1.8
    ops = dict(front=[(-.5, .5, 0, 2.05), (-3.1, -2.1, .9, 2.0), (2.1, 3.1, .9, 2.0)], left=[(-.5, .5, .95, 2.0)], right=[(-.5, .5, .95, 2.0)], back=[(-2.5, -1.7, 1., 1.9), (1.7, 2.5, 1., 1.9)]); z0 = .5; zr, o2 = gable_house(b, L, D, H, z0, .3, ops, two(up, lo, z0 + .8, ln), up, .52, ver=ver, seed=3, inner_part=-1.3)
    for i, sd in enumerate(('front', 'left', 'right', 'back')):
        with face(b, sd, L, D):
            for o in o2[sd]: door(b, *o, .3, 'door1', fr='sw:lwood') if o[2] == z0 else window(b, *o, .3, ('open', 'half', 'closed', 'ajar')[i], 'sw:blue', chajja=.35 if i else 0, slab='T_concrete__slate')
    zb = zr - math.tan(.52) * (D / 2 + ver - .25) - .12
    for y in (-4.4, -2.2, -.95, .95, 2.2, 4.4):
        x = D / 2 + ver - .2; b.box('T_concrete__slate', (.26, .26, .28), (x, y, z0 + .14), .03); b.box('sw:wood', (.13, .13, zb - z0 - .28), (x, y, (zb + z0 + .28) / 2), .015); [b.box('sw:wood', (.07, .62, .07), (x, y + s * .2, zb - .24), .01, rx=s * .78) for s in (-1, 1)]; b.box('sw:wood', (.17, .7, .09), (x, y, zb - .04), .015)
    b.box('sw:wood', (.13, L + .4, .15), (D / 2 + ver - .2, 0, zb + .06), .015); [b.box('sw:wood', (.05, 1.95, .05), (D / 2 + ver - .2, s * 3.3, z0 + h), .008) for s in (-1, 1) for h in (.45, .8)]; [b.box('sw:wood', (.04, .04, .8), (D / 2 + ver - .2, s * 3.3 + q, z0 + .4), .006) for s in (-1, 1) for q in np.linspace(-.85, .85, 9)]
    grime4(b, L, D, z0, H, streak=.5); [b.box('T_concrete__slate', (.36, 1.9, .25 * (i + 1) * .66), (D / 2 + ver + .5 - i * .34, 0, .083 * (i + 1)), .025) for i in range(2)]
    with face(b, 'front', L, D): bulb(b, .02, .95, z0 + 2.15); b.art('poster3', -1.45, -.95, z0 + 1.1, z0 + 1.85, .013); meter(b, 3.8, 2.0)
    with face(b, 'left', L, D): b.art('ad_mr', -2.6, -.9, 1.7, 2.55, .012); b.grime('damp', .8, 2.6, .8, 2.4, .0155)
    tulsi(b, D / 2 + ver + 1.9, 1.9, 'sw:maroon', 'sw:orange'); [pot(b, D / 2 + .5, -4.1 + i * .4, z0, .17, m) for i, m in enumerate(('sw:copper', 'sw:steel', 'sw:copper'))]; b.box('sw:wood', (.4, 1.6, .06), (D / 2 + .5, 1.9, z0 + .42), .01); [b.box('sw:wood', (.36, .06, .4), (D / 2 + .5, 1.9 + s * .65, z0 + .2), .008) for s in (-1, 1)]; tuft(b, ground_ring(L + .5, D + 2.5, 26, .3, b.rnd), .25)
def house_mh_tile_b(b):
    up, lo, ln = tint('mhcream', '#d9c9a0'), tint('mhgreen', '#5d8a6a'), tint('brickband', '#9a3e2c'); L, D, H = 7.4, 5.0, 2.6; ver = 1.4; z0 = .45; ops = dict(front=[(.5, 1.45, 0, 2.0), (-2.3, -1.3, .9, 1.95)], left=[(-.5, .5, .95, 1.95)], right=[(-.45, .45, .95, 1.95)], back=[(-.4, .4, 1., 1.9)])
    zr, o2 = gable_house(b, L, D, H, z0, .3, ops, two(up, lo, z0 + .85, ln), 'T_brick_red__rur', .5, ver=ver, seed=8, inner_part=None, col=WARM, W=170)
    for i, sd in enumerate(('front', 'left', 'right', 'back')):
        with face(b, sd, L, D):
            for o in o2[sd]: door(b, *o, .3, 'door0', fr='sw:turq') if o[2] == z0 else window(b, *o, .3, ('half', 'open', 'ajar', 'closed')[i], 'sw:turq', chajja=.3 if i else 0, slab='T_concrete__slate')
    zb = zr - math.tan(.5) * (D / 2 + ver - .2) - .1
    for y in (-3.5, -1.2, 1.2, 3.5): b.box('sw:wood', (.12, .12, zb - z0), (D / 2 + ver - .15, y, (zb + z0) / 2), .012); [b.box('sw:wood', (.06, .5, .06), (D / 2 + ver - .15, y + s * .17, zb - .2), .01, rx=s * .78) for s in (-1, 1)]
    b.box('sw:wood', (.12, L + .3, .14), (D / 2 + ver - .15, 0, zb + .03), .012)
    with b.at(-.2, L / 2 + .1, 0):   # lean-to with firewood and water tank
        with b.at(0, 0, 2.5, rz=PI / 2, ry=0):
            with b.at(ry=.28): corrugated(b, 3.4, 2.1, 'T_rust__rur', .1, .013, .85, 5, nx=4)
        [b.rod('T_bark_tree__pole', (x, 1.85, 0), (x, 1.85, 2.0), .05, 8, True) for x in (-1.5, 1.5)]; b.rod('T_bark_tree__pole', (-1.7, 1.85, 1.97), (1.7, 1.85, 1.97), .045, 8, True); rs = b.rnd
        for k in range(70): zz = .08 + (k // 10) * .13; b.rod('T_bark_tree__pole', (-1.4 + (k % 10) * .15 + rs.uniform(-.02, .02), .25, zz + rs.uniform(-.02, .02)), (-1.4 + (k % 10) * .15 + rs.uniform(-.05, .05), 1.15 + rs.uniform(-.1, .1), zz + rs.uniform(-.02, .02)), rs.uniform(.045, .07), 6, True)
        tank(b, .95, .8, 0, .42, .95, 'sw:blue')
    grime4(b, L, D, z0, H, streak=.5); [b.box('T_concrete__slate', (.34, 1.5, .15 * (i + 1)), (D / 2 + ver + .45 - i * .32, 1.0, .075 * (i + 1)), .02) for i in range(2)]
    with face(b, 'front', L, D): bulb(b, .02, 0.05, z0 + 2.1); b.art('poster3', -.75, -.3, z0 + 1.1, z0 + 1.78, .013); b.grime('peel', -3.6, -2.5, .9, 2.1, .015)
    tuft(b, ground_ring(L + .5, D + 2.3, 26, .3, b.rnd), .25); clothesline(b, (4.4, -4.6, 1.8), (.6, -4.4, 1.8), [('cloth1', 1.1, .9), ('cloth0', 1.2, 1.3), ('cloth2', .7, .7)], 4, 'T_bark_tree__pole'); dish(b, 0.3, -3.5, zr - .15); [pot(b, D / 2 + .4, 2.4 + i * .4, z0, .16, m, k) for i, (m, k) in enumerate((('sw:steel', 0), ('sw:orange', 1)))]
def house_brick_a(b):
    L, D, H = 8.0, 5.4, 2.8; z0 = .4; m = 'T_brick_red__rur'; ops = dict(front=[(-.9, .1, 0, 2.05), (1.4, 2.6, .95, 2.05)], left=[(-.5, .5, .95, 2.0)], right=[(-.5, .5, .95, 2.0)], back=[(-.5, .5, 1., 1.9)]); zr, o2 = gable_house(b, L, D, H, z0, .23, ops, one(m), m, .24, ver=1.3, over=.4, gover=.3, roof='sheet', seed=2, W=130, wall_in=m, inner_part=.5, floor='T_concrete_worn__rur', col=WARM)
    c = 'T_concrete_worn__rur'
    for x in (-1, 1): [b.box(c, (.24, .24, H), (x * (D / 2 - .1), y, z0 + H / 2), .012) for y in (-L / 2 + .1, .75, L / 2 - .1)]
    for zz in (z0 + 2.16, z0 + H - .08): [b.box(c, (.25, L + .02, .16), (x * (D / 2 - .1), 0, zz), .012) for x in (-1, 1)]; [b.box(c, (D, .25, .16), (0, y * (L / 2 - .1), zz), .012) for y in (-1, 1)]
    for i, sd in enumerate(('front', 'left', 'right', 'back')):
        with face(b, sd, L, D):
            for o in o2[sd]: door(b, *o, .23, 'door1', fr='sw:dgrey', thoranam=False) if o[2] == z0 else window(b, *o, .23, ('open', 'none', 'half', 'closed')[i], 'sw:grey', fr='sw:dgrey', chajja=0, slab=c)
            n = L if sd in ('front', 'back') else D; b.grime('splash', -n / 2, n / 2, z0, z0 + .7, .03, 5.1, off=i); b.grime('s1', -n / 2 + .3, -n / 2 + 1.6, z0 + 1.2, z0 + 2.0, .02)
            rs = b.rnd   # mortar squeeze and stepped bricks give the skin real depth
            for _ in range(46):
                y, q = rs.uniform(-n / 2 + .4, n / 2 - .4), z0 + .0775 * rs.randint(1, 26)
                if any(a - .2 < y < e + .2 and f - .1 < q < g + .25 for a, e, f, g in o2[sd]): continue
                b.box(m, (.03, .22, .068), (.004, round(y / .23) * .23, q), .006, rz=rs.uniform(-.04, .04))
    for s in (-1, 1): b.box('T_steel_worn__galv', (.07, .07, 2.45), (D / 2 + 1.35, s * 3.4, 1.4), .008); b.box('T_steel_worn__galv', (.07, .07, 2.4), (D / 2 + 1.35, s * 1.1, 1.4), .008)
    rs = b.rnd
    for k in range(14): x = rs.uniform(-2.7, 3.6); b.rock('T_rock_granite__rur', (rs.uniform(.12, .2), .13, .08), (x, rs.uniform(-3.8, 3.8), zr + .2 - abs(x) * math.tan(.24)), k, 2)
    for i in range(6):
        for j in range(5):
            for k in range(6 - (i == 5) * 3 - (j == 4)): b.box('sw:clay', (.105, .225, .07), (D / 2 + 2.6 + i * .115, -3.6 + j * .235 + rs.uniform(-.008, .008), .035 + k * .075), 0, rz=rs.uniform(-.03, .03))
    G = np.stack(np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15), indexing='ij'), -1); r = np.linalg.norm(G, axis=-1); b.grid('T_gravel__rur', np.dstack([G[..., 0] * 1.3 + D / 2 + 3.2, G[..., 1] * 1.3 + 2.9, np.maximum(.75 * (1 - r) + .12 * fbm(np.dstack([G * 3, r]), 3), -.03)]))
    with face(b, 'front', L, D): bulb(b, .02, .45, z0 + 2.0); b.art('poster1', -1.6, -1.12, z0 + 1.1, z0 + 1.8, .02); b.art('ad_mr', -3.5, -1.9, z0 + 1.15, z0 + 1.95, .018)
    b.lathe('sw:blue', [(.0, 0), (.29, 0), (.29, .28), (.305, .3), (.29, .32), (.29, .58), (.305, .6), (.29, .62), (.29, .88), (.27, .88), (.26, .8), (0, .8)], 22, (D / 2 + 1.7, 3.3, 0)); [pot(b, D / 2 + .5, 2.2 + i * .4, z0, .16, m_, k_) for i, (m_, k_) in enumerate((('sw:steel', 0), ('sw:turq', 1)))]
    clothesline(b, (D / 2 + 1.3, -3.3, 2.15), (D / 2 + 1.3, -1.2, 2.15), [('cloth2', .7, .75), ('cloth3', .9, 1.2)], 12); tuft(b, ground_ring(L + .5, D + 2.3, 26, .3, rs), .25)
HOUSES = {f.__name__: f for f in (house_tn_flat_a, house_tn_flat_b, house_tn_flat_c, house_thatch_a, house_thatch_b, house_ap_flat_a, house_ap_flat_b, house_stone_a, house_mh_tile_a, house_mh_tile_b, house_brick_a)}
