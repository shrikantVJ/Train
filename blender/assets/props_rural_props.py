from props_rural_parts import *
from props_rural_houses import bamboo, AT_uv, grime4
GAL, RCC, STN, GRN, BRK, RUST = 'T_painted_metal__galv', 'T_concrete__rur', 'T_concrete__slate', 'T_rock_granite__rur', 'T_brick_red__rur', 'T_rust__rur'
def disc(b, m, r, z, n=24, rings=4, c=(0, 0)): a = np.linspace(0, 2 * PI, n + 1); q = np.linspace(0.001, r, rings + 1); R, A = np.meshgrid(q, a, indexing='ij'); b.grid(m, np.stack([c[0] + R * np.cos(A), c[1] + R * np.sin(A), np.full_like(R, z)], -1), None, False)
def well(b):
    m = 'T_stone_masonry__rur'; b.lathe(RCC, [(2.75, -.1), (2.7, .1), (2.65, .14), (1.9, .17)], 36, sharp=.9); b.lathe(m, [(1.95, .1), (1.92, .5), (1.9, .86)], 40, sharp=.5); b.lathe(RCC, [(1.98, .84), (2.0, .87), (2.0, .95), (1.96, .99), (1.52, .99), (1.5, .95), (1.5, .84)], 40, sharp=.9); b.lathe('T_stone_masonry__rur', [(1.5, .9), (1.5, .05)], 40); disc(b, 'WATER_rural', 1.5, .07, 32)
    with b.at(0, 0, 0):
        for s in (-1, 1):
            b.box(m, (.42, .42, 1.55), (0, s * 1.75, 1.6), .03); b.box(RCC, (.5, .5, .1), (0, s * 1.75, 2.42), .02); b.box('sw:wood', (.12, .12, .4), (0, s * 1.6, 2.2), .012)
        b.tube('T_bark_tree__pole', [(0, -1.9, 2.3), (0, 0, 2.33), (0, 1.9, 2.3)], .07, 10); b.box('sw:dgrey', (.03, .02, .22), (0, .05, 2.17), .004); b.box('sw:dgrey', (.03, .02, .22), (0, -.05, 2.17), .004)
    with b.at(0, 0, 2.02, rz=0, rx=PI / 2): b.lathe('sw:dgrey', [(.03, -.035), (.17, -.035), (.17, -.022), (.14, -.012), (.14, .012), (.17, .022), (.17, .035), (.03, .035)], 24, sharp=.8)
    b.tube('sw:lwood', [(.14, 0, 2.0), (.15, 0, 1.6), (.13, 0, 1.33)], .012, 6); b.tube('sw:lwood', [(-.14, 0, 2.0), (-.5, .2, 1.4), (-1.1, .5, 1.05), (-1.85, .8, 1.02), (-2.1, .9, .5), (-2.2, 1.0, .19)], .012, 6); [b.tube('sw:lwood', [(-2.2 + r * math.cos(t), 1.0 + r * math.sin(t), .2 + .01 * t) for t in np.linspace(0, 12.5, 30)], .012, 5) for r in (.2,)]
    with b.at(.13, 0, 1.03): b.lathe('sw:steel', [(0, 0), (.1, 0), (.14, .22), (.15, .23), (.14, .235), (.13, .22), (.09, .02), (0, .02)], 16); b.tube('sw:dgrey', [(0, -.14, .22), (0, -.09, .3), (0, 0, .33), (0, .09, .3), (0, .14, .22)], .006, 5)
    [pot(b, 2.2 * math.cos(t), 2.2 * math.sin(t), .16, .17, c) for t, c in ((.5, 'sw:steel'), (.7, 'sw:orange'), (.95, 'sw:turq'))]; b.box(STN, (.75, .5, .32), (2.3, -1.0, .3), .04, rz=-.4); [b.rock(GRN, (.2, .16, .12), (2.75 * math.cos(t), 2.75 * math.sin(t), .05), i, 2) for i, t in enumerate(np.linspace(1.8, 5.6, 9))]
    for i in range(16):   # stains run down the parapet
        with b.at(rz=i * PI / 8): b.grime('s0' if i % 2 else 's2', -.36, .36, .3, .86, 1.965)
    a = np.random.uniform(1.4, 5.4, 26); tuft(b, np.c_[2.8 * np.cos(a), 2.8 * np.sin(a), np.zeros(26)], .3, 's2:leaf'); a = np.random.uniform(0, 6.28, 16); tuft(b, np.c_[2.9 * np.cos(a), 2.9 * np.sin(a), np.zeros(16)], .35)
def pump_house(b):
    up, lo = tint('pumpwhite', '#cfd0bd'), tint('pumpblue', '#3f6d9c'); L, D, H = 2.9, 2.6, 2.5; ops = dict(front=[(-.95, -.05, .3, 2.25)], left=[(-.35, .35, 1.4, 2.0)], right=[(-.35, .35, 1.4, 2.0)]); b.box(RCC, (D + .3, L + .3, .3), (0, 0, .15), .02); walls4(b, L, D, H, .2, ops, two(up, lo, 1.0, 'sw:cream'), 'T_plaster__white', .3)
    with face(b, 'front', L, D): door(b, *ops['front'][0], .2, 'door1', ang=.55, fr='sw:dgrey', thoranam=False, no=False, dots=False); b.art('mill', .12, 1.38, 1.5, 2.13, .012); b.art('danger', .25, .6, .95, 1.3, .013); bulb(b, .02, .05, 2.4, 60, (.85, .93, 1.))
    for sd in ('left', 'right'):
        with face(b, sd, L, D): window(b, *ops[sd][0], .2, 'none', chajja=.35, fr='sw:dgrey')
    slab(b, RCC, -D / 2 - .4, D / 2 + .55, -L / 2 - .4, L / 2 + .4, .3 + H, .42 + H, .02, .7); grime4(b, L, D, .3, H, splash=.8)
    b.box('sw:green', (.5, .3, .4), (-.4, .5, .55), .03); b.lathe('sw:green', [(.14, 0), (.16, .02), (.16, .5), (.12, .54), (0, .54)], 16, (-.4, -.1, .3)); light(b, (.2, .2, 2.4), 45, WARM)
    # bore pipe, delivery and masonry tank with running water
    with b.at(D / 2 + 1.0, .75): b.lathe('sw:grey', [(.11, 0), (.11, .55), (.17, .56), (.17, .61), (.11, .62), (.11, .8), (0, .8)], 14); [b.lathe('sw:rust', [(.014, .61), (.02, .62), (.02, .645), (0, .65)], 6, (.14 * math.cos(t), .14 * math.sin(t), 0)) for t in np.linspace(0, 5.5, 6)]
    x0 = D / 2 + 1.0; b.tube('sw:blue', [(x0, .75, .7), (x0, .75, 1.35), (x0, .9, 1.5), (x0, 1.1, 1.52), (x0, 2.2, 1.52), (x0, 2.35, 1.46), (x0, 2.42, 1.3)], .065, 12); [b.lathe('sw:rust', [(.065, -.02), (.11, -.02), (.11, .02), (.065, .02)], 12, (x0, .75, z)) for z in (.98, 1.03)]; b.lathe('sw:red', [(.09, 0), (.1, .01), (.09, .02)], 14, (x0, .75, 1.72)); b.rod('sw:dgrey', (x0, .75, 1.5), (x0, .75, 1.73), .015, 6)
    with b.at(x0 + .3, 3.4):
        for (cx, cy, sx, sy) in ((1.35, 0, .2, 2.6), (-1.35, 0, .2, 2.6), (0, 1.2, 2.5, .2), (0, -1.2, 2.5, .2)): b.box(RCC, (sx, sy, .95), (cx, cy, .475), .02); b.box(lo, (sx + .05, sy + .05, .06), (cx, cy, .95), .015)
        X, Y = np.meshgrid(np.linspace(-1.25, 1.25, 26), np.linspace(-1.1, 1.1, 24), indexing='ij'); r = np.hypot(X + .3, Y + .85); b.grid('WATER_rural', np.stack([X, Y, .74 + .022 * np.sin(r * 17) * np.exp(-r * 1.6)], -1)); [b.at(1.45)]; 
        with b.at(1.452): b.grime('streak', -1.3, 1.3, .3, .93, .006, 2.9); b.grime('splash', -1.3, 1.3, 0, .5, .008, 3.1)
        P = np.array([(-.3, -.98, 1.28), (-.3, -.93, 1.1), (-.3, -.88, .75)]); b.tube('WATERFALL_rural', P, [.055, .065, .1], 10, False)
        b.tube('sw:white', [(1.3, .5, .3), (1.75, .5, .3), (1.8, .5, .05)], .05, 10)
    PAL['WATERFALL_rural'] = ('#cfe0e2', .12, 0, dict(alpha=.6)); mastp = (-D / 2 - .1, L / 2 + .1); b.tube('sw:steel', [(*mastp, .2), (*mastp, 3.6), (mastp[0] + .1, mastp[1], 3.75)], .025, 8)
    with b.at(-1.7, 1.4): b.box('sw:grey', (.25, .5, .7), (.15, -.5, 1.4), .015); [b.box('sw:dgrey', (.05, .05, 1.5), (.15, -.5 + s * .2, .75), .005) for s in (-1, 1)]
    tuft(b, ground_ring(3.4, 3, 18, .3, b.rnd), .3); tuft(b, [(x0 + .3 + b.rnd.uniform(-1.6, 2), 4.9 + b.rnd.random() * .3, 0) for _ in range(12)], .4, 's2:leaf')
def haystack(b):
    # loaf-shaped paddy-straw stack on a stone bed, topped with a thatch cap and ropes weighed by stones
    A, C, Hh = 3.3, 1.75, 3.3; u = np.linspace(0, 2 * PI, 49); v = np.linspace(0, 1, 23); U, W = np.meshgrid(u, v, indexing='ij'); pr = np.interp(W, [0, .12, .35, .6, .8, .93, 1], [.86, .98, 1.06, .97, .7, .36, .0]); ps = np.sign(np.cos(U)) * np.abs(np.cos(U)) ** .7; qs = np.sign(np.sin(U)) * np.abs(np.sin(U)) ** .7; P = np.stack([C * pr * qs, A * (pr * .85 + .15 * (W < .99)) * ps, .25 + (Hh - .25) * W], -1); f = (fbm(P * 1.3, 4) - .5); P += np.stack([qs, ps, W * 0], -1) * (f * .5 + .05 * np.sin(W * 34 + f * 6))[..., None]; b.grid('T_thatch__straw', P, None, True, True)
    n = 7600; rs = np.random; ui = rs.randint(0, 48, n); vi = np.minimum((rs.rand(n) ** .8 * 22).astype(int), 21); fu, fv = rs.rand(n, 1), rs.rand(n, 1); p = (P[ui, vi] * (1 - fu) + P[ui + 1, vi] * fu) * (1 - fv) + (P[ui, vi + 1] * (1 - fu) + P[ui + 1, vi + 1] * fu) * fv; o = nrm(np.c_[p[:, 0] / C, p[:, 1] / A, np.zeros(n)]); top = np.clip((p[:, 2:3] - 1.9) / 1.2, 0, 1); o = nrm(o + Z_ * np.clip((p[:, 2:3] - 1.6) / 1.2, 0, 1.6)); d = o * rs.uniform(.12, .5, (n, 1)) + np.c_[rs.randn(n, 2) * .5, -rs.uniform(.1, .9, n)] * (1 - .3 * top); d = nrm(d) * rs.uniform(.18, .55, (n, 1)); b.blades('T_thatch__straw', p + o * .015, d, .02, .18, .9)
    m = 1300; t = rs.uniform(-A * .8, A * .8, m); s = rs.choice((-1, 1), m); P2 = np.c_[rs.randn(m) * .12, t, Hh - .1 - .95 * (t / A) ** 2 + rs.rand(m) * .1]; b.blades('T_thatch__straw', P2, np.c_[s * rs.uniform(.5, .95, m), rs.randn(m) * .12, -rs.uniform(.25, .8, m)], .028, .15, .9)
    for y in (-1.7, 0, 1.7):
        q = np.linspace(-1, 1, 15); x = np.sign(q) * np.interp(np.abs(q), [0, .35, .7, 1], [0, .95, 1.72, 1.86]); z = np.interp(np.abs(q), [0, .35, .7, 1], [Hh + .02 - .1 * abs(y), 2.75, 1.9, 1.05]); b.tube('sw:lwood', np.c_[x, np.full(15, y), z], .02, 6); [b.rock(GRN, (.13, .1, .15), (s * 1.88, y, .95), int(y * 3 + s + 9), 2) for s in (-1, 1)]
    for i in range(15): b.rock(GRN, (.32, .3, .2), (b.rnd.uniform(-1.4, 1.4), -3 + i * .43, .1), i, 2)
    P = np.c_[rs.randn(700) * .9 + 2.0, rs.randn(700) * 1.8, np.full(700, .02)]; a = rs.rand(700) * 6.28; b.blades('T_thatch__straw', P, np.c_[np.cos(a), np.sin(a), rs.uniform(0, .35, 700)] * rs.uniform(.15, .4, (700, 1)), .016, .1, 1.5); bamboo(b, (2.7, -2.6, 0), (1.55, -2.1, 3.1), .035)
def cattle_shed(b):
    L, D = 8.4, 4.6; X = np.stack(np.meshgrid(np.linspace(-D / 2 - .5, D / 2 + .5, 8), np.linspace(-L / 2 - .4, L / 2 + .4, 12), indexing='ij'), -1); b.grid(RCC, np.dstack([X, np.full(X.shape[:2], .08)]), None, False); b.box(RCC, (D + 1, L + .8, .12), (0, 0, .015), .02)
    for y in np.linspace(-L / 2, L / 2, 5): bamboo(b, (-D / 2, y, 0), (-D / 2, y, 2.35), .075); bamboo(b, (D / 2, y, 0), (D / 2, y, 2.05), .075); bamboo(b, (0, y, 0), (0, y, 3.15), .08); [bamboo(b, (0, y, 3.15), (s * (D / 2 + .75), y, 3.15 - (D / 2 + .75) * (.8 if s < 0 else 1.0) / (D / 2) - .02), .05) for s in (-1, 1)]
    for s, sl in ((1, 1.0), (-1, .8)):
        th = math.atan(sl / (D / 2)); [bamboo(b, (s * q, -L / 2 - .4, 3.2 - q * sl / (D / 2) + .06), (s * q, L / 2 + .4, 3.2 - q * sl / (D / 2) + .06), .035) for q in (.2, 1.1, 2.0, 2.8)]
        with b.at(0, 0, 3.32, rz=0 if s > 0 else PI, ry=0):
            with b.at(ry=th): corrugated(b, L + 1.0, (D / 2 + .85) / math.cos(th), GAL, .1, .014, .95, 4 + s, nx=5)
    b.tube(GAL, [(0, -L / 2 - .5, 3.36), (0, L / 2 + .5, 3.36)], .08, 10)
    # manger along the back, low brick wall, tether rail
    b.box(BRK, (.16, L, 1.05), (-D / 2 + .02, 0, .6), .01); b.extrude(RCC, [(-D / 2 + .1, .08), (-D / 2 + .85, .08), (-D / 2 + .85, .62), (-D / 2 + .75, .66), (-D / 2 + .68, .36), (-D / 2 + .3, .36), (-D / 2 + .2, .66), (-D / 2 + .1, .66)], -L / 2 + .1, L / 2 - .1, 'y'); bamboo(b, (-D / 2 + .95, -L / 2, 1.1), (-D / 2 + .95, L / 2, 1.1), .045); rs = np.random; n = 1100
    P = np.c_[rs.randn(n) * .1 - D / 2 + .5, rs.uniform(-L / 2 + .3, L / 2 - .3, n), rs.uniform(.38, .66, n)]; a = rs.rand(n) * 6.28; b.blades('T_thatch__straw', P, np.c_[np.cos(a) * .5, np.sin(a), rs.uniform(-.2, .5, n)] * rs.uniform(.15, .4, (n, 1)), .016, .15, 1); P = np.c_[rs.uniform(-1.4, 2.6, 500), rs.uniform(-4, 4, 500), np.full(500, .095)]; a = rs.rand(500) * 6.28; b.blades('T_thatch__straw', P, np.c_[np.cos(a), np.sin(a), rs.uniform(0, .15, 500)] * .22, .014, .05, 2)
    [b.tube('sw:lwood', [(-D / 2 + .95, y, 1.1), (-D / 2 + 1.0, y + .05, .5), (-D / 2 + 1.3, y + .1, .12), (-D / 2 + 1.6, y + .3, .11)], .012, 5) for y in (-3, -1, 1, 3)]; b.lathe('sw:grey', [(0, .08), (.42, .08), (.46, .5), (.47, .52), (.42, .52), (.38, .14), (0, .14)], 20, (1.9, 3.6, 0)); [pot(b, 2.1, -3.7 + i * .45, .08, .17, m, k) for i, (m, k) in enumerate((('sw:steel', 0), ('sw:steel', 1), ('sw:blue', 1)))]
    with b.at(0, -4.4): b.rod('sw:dgrey', (0, .2, 3.05), (0, .2, 2.75), .008, 5)
    for y in (-2.1, 2.1): b.rod('sw:black', (0, y, 3.1), (0, y, 2.75), .006, 5); b.lathe('sw:white', [(.02, .06), (.05, .05), (.14, 0), (.13, -.004), (.045, .04)], 14, (0, y, 2.68)); V, F = ico(1); b.add('EMIT_bulb', V * .035 + [0, y, 2.67], F, smooth=True); light(b, (0, y, 2.55), 60, WARM, .05)
    tuft(b, ground_ring(L + 1, D + 1.2, 26, .3, b.rnd), .3)
def lattice_x(b, m, a0, a1, c0, c1, w, t, horiz=True, k=False):
    """X-bracing of one panel between two legs a0->a1 and c0->c1."""
    b.ell(m, a0, c1, w, t); b.ell(m, c0, a1, w, t, side=-1)
    if horiz: b.ell(m, a1, c1, w, t)
def water_tower(b):
    n = 8; R0, R1, Hs = 3.3, 2.9, 13.0; blue = tint('tankblue', '#3e78a6'); wt = tint('tankwhite', '#d6d3c4')
    for i in range(n):
        a = 2 * PI * i / n + PI / 8; p = lambda z: np.array([math.cos(a), math.sin(a), 0]) * (R0 + (R1 - R0) * z / Hs) + [0, 0, z]; b.tube(RCC, [p(z) for z in np.linspace(-.1, Hs, 12)], .23, 14); b.lathe(RCC, [(.6, 0), (.6, .18), (.3, .35), (.24, .5)], 14, p(0))
        a2 = 2 * PI * (i + 1) / n + PI / 8; p2 = lambda z: np.array([math.cos(a2), math.sin(a2), 0]) * (R0 + (R1 - R0) * z / Hs) + [0, 0, z]
        for z in (3.3, 6.6, 9.9): q, r = p(z), p2(z); mid = (q + r) / 2; b.box(RCC, (.26, np.linalg.norm(r - q) - .2, .36), mid, .02, rz=(a + a2) / 2)
    b.lathe(RCC, [(2.5, 12.7), (3.15, 12.7), (3.2, 12.75), (3.2, 13.2), (3.15, 13.25)], 40); b.lathe(wt, [(0.0, 13.0), (2.4, 13.0), (3.9, 14.3), (3.95, 14.4), (3.95, 14.75), (4.0, 14.8)], 48, sharp=.7)
    b.lathe(RCC, [(3.9, 14.42), (4.75, 14.42), (4.78, 14.45), (4.78, 14.55), (4.75, 14.58), (3.9, 14.58)], 48); b.lathe(wt, [(3.95, 14.58), (3.95, 15.5), (3.95, 16.6), (3.95, 17.6)], 48); b.lathe(blue, [(3.98, 14.7), (3.98, 15.05)], 48); b.lathe(blue, [(3.98, 17.1), (3.98, 17.6)], 48); b.lathe(wt, [(4.15, 17.58), (4.2, 17.62), (4.2, 17.75), (4.1, 17.8), (3.3, 18.35), (2.0, 18.85), (.6, 19.05), (0, 19.07)], 48, sharp=.8); b.lathe(RCC, [(.5, 19.0), (.5, 19.35), (.65, 19.4), (.62, 19.5), (0, 19.62)], 20)
    for h in (.5, 1.0): b.tube(blue, [(4.68 * math.cos(t), 4.68 * math.sin(t), 14.58 + h) for t in np.linspace(0, 2 * PI, 49)[:-1]], .022, 6, closed=True)
    for t in np.linspace(0, 2 * PI, 33)[:-1]: b.rod(blue, (4.68 * math.cos(t), 4.68 * math.sin(t), 14.55), (4.68 * math.cos(t), 4.68 * math.sin(t), 15.58), .02, 6)
    for k in range(2):   # curved lettering
        t = np.linspace(-.62, .62, 15) + k * PI; z = np.linspace(15.25, 16.95, 3); T, Zg = np.meshgrid(t, z, indexing='ij'); b.grid('ATLAS_rural', np.stack([4.0 * np.cos(T), 4.0 * np.sin(T), Zg], -1), b.uvreg('tank_ta', (T - t[0]) / 1.24, (Zg - 15.25) / 1.7), True)
    for k in range(12):
        t = np.linspace(-.27, .27, 5) + k * PI / 6 + .1; T, Zg = np.meshgrid(t, np.linspace(15.1, 17.55, 3), indexing='ij'); b.grid('DECAL_rural_grime', np.stack([4.03 * np.cos(T), 4.03 * np.sin(T), Zg], -1), b.uvreg('s0' if k % 2 else 's2', (T - t[0]) / .54, (Zg - 15.1) / 2.45), True); b.grid('DECAL_rural_grime', np.stack([(2.45 + (Zg - 15.1) / 2.45 * 1.47) * np.cos(T), (2.45 + (Zg - 15.1) / 2.45 * 1.47) * np.sin(T), 13.0 + (Zg - 15.1) / 2.45 * 1.29], -1), b.uvreg('s2', (T - t[0]) / .54, (Zg - 15.1) / 2.45), True)
    # spiral stair with railing, rising pipe, valve chamber
    N = 74
    for i in range(N): t = i * .075 - 1.0; z = .2 + i * 14.3 / N; r = 4.15; b.box(RCC, (.95, .33, .07), (r * math.cos(t), r * math.sin(t), z), .0, rz=t)
    for h, r, w in ((.0, 4.62, .05), (.95, 4.6, .02), (.0, 3.68, .05)): b.tube(blue if h else GAL, [(r * math.cos(i * .075 - 1), r * math.sin(i * .075 - 1), .12 + h + i * 14.3 / N) for i in range(N)], w, 6)
    for i in range(0, N, 3): t = i * .075 - 1; b.rod(blue, (4.6 * math.cos(t), 4.6 * math.sin(t), .2 + i * 14.3 / N), (4.6 * math.cos(t), 4.6 * math.sin(t), 1.1 + i * 14.3 / N), .014, 5)
    for i in range(0, N, 12): t = i * .075 - 1; z = .1 + i * 14.3 / N; q = 2.9; b.ell(GAL, (q * math.cos(t), q * math.sin(t), z), (4.65 * math.cos(t), 4.65 * math.sin(t), z), .08, .01)
    for k, (x, y) in enumerate(((.5, .3), (-.3, .5), (.1, -.5))): b.tube('sw:grey' if k else 'sw:blue', [(x, y, 0), (x, y, 13.1)], .1 if k < 2 else .07, 10); [b.lathe('sw:rust', [(.1, -.02), (.16, -.02), (.16, .03), (.1, .03)], 12, (x, y, z)) for z in (2.5, 5.5, 8.5, 11.5)]
    b.box(RCC, (1.6, 1.8, .9), (0, 0, .45), .03); b.tube('sw:blue', [(.5, .3, .5), (3.8, .3, .5), (4.4, .3, .1)], .1, 10)
    b.box('sw:dgrey', (.3, .14, .1), (4.2, 0, 14.25), .01); b.box('EMIT_tube', (.22, .1, .015), (4.25, 0, 14.195)); light(b, (4.3, 0, 14.0), 500, COOL, .1); light(b, (0, 0, 12.2), 160, COOL, .1); tuft(b, [(3.6 * math.cos(t), 3.6 * math.sin(t), 0) for t in np.random.rand(26) * 6.28], .3)
def psc_pole(b, h=8.0, x=0, y=0):
    with b.at(x, y): V = []; b.extrude(RCC, [(-.10, -.02), (-.085, -.05), (.085, -.05), (.10, -.02), (.1, .02), (.085, .05), (-.085, .05), (-.1, .02)], 0, .001, 'z') if False else None
    a, c = np.array([.10, .16]), np.array([.07, .095]); V = np.array([(x + sx * d[0] / 1, y + sy * d[1], z) for z, d in ((-.1, a), (h * .5, (a + c) / 2), (h, c)) for sx, sy in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8))]); F = [[i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k] for i in range(2) for k in range(8)]; b.add(RCC, V, F); b.add(RCC, V, [list(range(16, 24))])
def insulator(b, x, y, z, s=1., m='sw:porcelain'): b.lathe(m, [(.02 * s, 0), (.035 * s, .02 * s), (.08 * s, .04 * s), (.085 * s, .055 * s), (.045 * s, .085 * s), (.07 * s, .1 * s), (.072 * s, .115 * s), (.035 * s, .14 * s), (.032 * s, .17 * s), (.05 * s, .185 * s), (.045 * s, .21 * s), (0, .215 * s)], 14, (x, y, z), .5); b.rod('sw:dgrey', (x, y, z - .12 * s), (x, y, z + .01), .012 * s, 6)
def power_pole(b):
    """8 m prestressed-concrete pole, 11 kV on a V cross-arm above a low-tension rack. Line runs along X."""
    psc_pole(b, 8.0); z = 7.35; [b.ell(GAL, (.09, 0, z - .15), (.09, s * .78, z + .32), .075, .008, side=s) for s in (-1, 1)]; [insulator(b, .1, s * .74, z + .43) for s in (-1, 1)]; insulator(b, 0, 0, 8.12, 1.1); b.box('sw:dgrey', (.24, .24, .05), (0, 0, z - .16), .006); b.box('sw:dgrey', (.2, .2, .05), (0, 0, 7.88), .006)
    b.ell(GAL, (.11, 0, z - .62), (.11, .52, z + .13), .04, .006); b.ell(GAL, (.11, 0, z - .62), (.11, -.52, z + .13), .04, .006, side=-1)
    b.box(GAL, (.06, .05, 1.15), (.13, 0, 5.55), .006); [(b.rod('sw:dgrey', (.12, 0, zz), (.24, 0, zz), .01, 6), b.lathe('sw:porcelain', [(.02, -.04), (.045, -.035), (.045, -.012), (.028, 0), (.045, .012), (.045, .035), (.02, .04)], 12, (.22, 0, zz))) for zz in (5.1, 5.4, 5.7, 6.0)]
    b.art('danger', -.14, .14, 2.75, 3.03, .118) if False else None
    b.box('sw:dgrey', (.012, .28, .28), (.115, 0, 2.7)); b.art('danger', -.13, .13, 2.57, 2.83, .124); [b.tube('sw:dgrey', [(.085 * math.cos(t) * 1.35, .14 * math.sin(t) * 1.3, 2.25 + .05 * k + .02 * (i % 2)) for i, t in enumerate(np.linspace(0, 2 * PI, 17)[:-1])], .006, 4, closed=True) for k in range(5)]
    b.tube('sw:steel', [(-.11, .02, 7.6), (-.115, .02, 4), (-.12, .02, .0)], .006, 4); b.rod('sw:steel', (0, -.1, 6.6), (0, -2.6, .1), .008, 5); b.lathe('sw:porcelain', [(.02, -.07), (.04, -.05), (.04, .05), (.02, .07)], 10, (0, -.98, 4.24)); b.tube('sw:yellow', [(0, -2.6, .05), (0, -1.95, 1.78)], .03, 8); b.box(RCC, (.35, .35, .12), (0, -2.63, .03), .02)
    b.box(RCC, (.6, .6, .22), (0, 0, .06), .05); b.box('sw:black', (.1, .16, .22), (-.15, 0, 4.7), .01); b.tube('sw:black', [(-.13, 0, 4.8), (-.1, .13, 5.1), (.1, .13, 5.3), (.22, .02, 5.4)], .01, 5); tuft(b, [(.35 * math.cos(t), .4 * math.sin(t), 0) for t in np.random.rand(9) * 6.28], .3)
    with b.at(.1): b.grime('s0', -.11, .11, 4.2, 7.1, .003)
def transformer(b):
    """11 kV / 433 V pole-mounted transformer on a double-pole structure (approx. REC layout)."""
    P = 1.25; [psc_pole(b, 9.0, 0, s * P) for s in (-1, 1)]; [b.box(RCC, (.7, .7, .25), (0, s * P, .08), .05) for s in (-1, 1)]
    chan = lambda z, w=.15, l=3.1: [(b.box(GAL, (.008, l, w), (s * .15, 0, z)), b.box(GAL, (.06, l, .008), (s * .18, 0, z + w / 2)), b.box(GAL, (.06, l, .008), (s * .18, 0, z - w / 2))) for s in (-1, 1)]
    for z in (2.7, 5.4, 6.6, 8.55): chan(z, .15 if z < 3 else .1, 3.1)
    [b.box(GAL, (.9, .1, .05), (0, y, 2.8), .004) for y in (-.45, .45)]
    with b.at(0, 0, 2.83):   # tank with corrugated radiator fins, conservator, bushings
        g = 'T_painted_metal__grey'; b.box(g, (.62, .95, .85), (0, 0, .47), .03); b.box(g, (.72, 1.05, .05), (0, 0, .915), .01); [b.box('sw:dgrey', (.02, .02, .06), (sx * .34, y, .93), .004) for sx in (-1, 1) for y in np.linspace(-.48, .48, 8)]; b.box(g, (.66, .99, .06), (0, 0, .03), .01)
        for s in (-1, 1): [b.box(g, (.2, .014, .62), (s * .42, y, .47), .004) for y in np.linspace(-.4, .4, 15)]; b.tube(g, [(s * .5, -.42, .75), (s * .5, .42, .75)], .028, 8); b.tube(g, [(s * .5, -.42, .19), (s * .5, .42, .19)], .028, 8)
        with b.at(0, .62, 1.12, rx=PI / 2): pass
        b.tube(g, [(-.33, .62, 1.17), (-.32, .62, 1.17), (.32, .62, 1.17), (.33, .62, 1.17)], [.11, .14, .14, .11], 16); b.tube(g, [(0, .55, 1.05), (0, .45, .95)], .025, 8); [b.box(g, (.03, .05, .3), (s * .2, .58, 1.02), .004) for s in (-1, 1)]
        for y in (-.3, 0, .3): b.lathe('sw:porcelain', [(.045, 0), (.05, .03)] + [q for k in range(4) for q in ((.075, .05 + k * .06), (.04, .08 + k * .06))] + [(.03, .3), (.012, .31), (.012, .38), (0, .38)], 14, (-.16, y, .94), .3); b.tube('sw:dgrey', [(-.16, y, 1.3), (-.18, y * 1.4, 1.8), (-.15, y * 2, 2.5), (-.1, y * 2.6, 2.75)], .007, 5)
        for y in (-.33, -.11, .11, .33): b.lathe('sw:porcelain', [(.03, 0), (.045, .03), (.025, .06), (.04, .09), (.012, .11), (.012, .15), (0, .15)], 10, (.2, y, .94), .3); b.tube('sw:black', [(.2, y, 1.08), (.45, y, 1.1), (.62, y * .5, .7), (.62, y * .3, .1), (.35, y * .3 - 1.05, -.6), (.3, y * .3 - 1.12, -.9)], .013, 6)
        with b.at(.525): b.art('plate', -.1, .1, .55, .7, .004)
        [b.grime('s1', -.45, .45, .1, .8, .535)]; b.rod('sw:red', (0, -.7, .3), (0, -.48, .3), .03, 8, True)
    # AB switch, horn-gap fuses, lightning arresters on the upper channels
    for y in (-.8, 0, .8):
        for x in (-.2, .2): insulator(b, x, y, 6.75, .95)
        b.tube('sw:copper', [(-.2, y, 6.97), (0, y, 7.02), (.2, y, 6.97)], .012, 6); b.tube('sw:copper', [(.2, y, 6.97), (.28, y, 7.1), (.36, y, 7.35)], .008, 5); b.tube('sw:copper', [(-.2, y, 6.97), (-.02, y, 7.15), (.1, y, 7.4)], .008, 5)
        for x in (-.16, .16): insulator(b, x, y, 5.53, .8)
        b.tube('sw:steel', [(-.16, y, 5.7), (0, y, 5.8), (.16, y, 5.7)], .007, 5); insulator(b, 0, y, 8.72, 1.1); b.tube('sw:steel', [(0, y, 8.95), (.1, y, 8.2), (.2, y, 7.0)], .006, 4); b.tube('sw:steel', [(-.2, y, 6.97), (-.25, y, 6.3), (-.16, y, 5.72)], .006, 4); b.lathe('sw:grey', [(.03, 0)] + [q for k in range(5) for q in ((.055, .03 + k * .05), (.03, .055 + k * .05))] + [(0, .3)], 10, (.3, y * .8, 5.0), .3)
    b.rod('sw:rust', (.24, -P, 1.3), (.24, -P, 6.7), .02, 8); b.tube('sw:rust', [(.24, -P, 1.35), (.3, -P + .1, 1.3), (.45, -P + .3, 1.3)], .02, 8)
    b.box('T_painted_metal__grey', (.35, .75, 1.0), (.32, -P + .1, 1.6), .015); b.box('sw:dgrey', (.012, .006, .9), (.5, -P + .1, 1.6)); [b.box('sw:dgrey', (.03, .02, .1), (.51, -P + .1 + s * .06, 1.6), .004) for s in (-1, 1)]; b.box('sw:dgrey', (.42, .85, .03), (.34, -P + .1, 2.12), .006)
    with b.at(.5, -P + .1): b.art('danger', -.33, -.09, 1.75, 1.99, .004); b.grime('s1', -.36, .36, 1.12, 1.8, .006)
    b.box('sw:dgrey', (.012, .42, .42), (.2, .2, 2.3)); b.art('danger', 0, .4, 2.1, 2.5, .21); [b.tube('sw:steel', [(-.12, s * P, 8.3), (-.13, s * P, 4), (-.13, s * P, 0)], .007, 4) for s in (-1, 1)]
    for s in (-1, 1): b.rod('sw:steel', (0, s * (P + .1), 8.1), (0, s * (P + 2.9), .1), .009, 5); b.tube('sw:yellow', [(0, s * (P + 2.9), .05), (0, s * (P + 2.3), 1.8)], .03, 8)
    # barbed-wire guard fence
    for x in (-1.6, 1.6):
        for y in (-2.4, 0, 2.4): b.box(STN, (.12, .12, 1.35), (x, y, .65), .012)
    [b.tube('sw:rust', [(-1.6, -2.4, z), (1.6, -2.4, z), (1.6, 2.4, z), (-1.6, 2.4, z)], .006, 4, closed=True) for z in (.35, .65, .95, 1.2)]; tuft(b, [(b.rnd.uniform(-1.5, 1.5), b.rnd.uniform(-2.3, 2.3), 0) for _ in range(40)], .32); tuft(b, [(b.rnd.uniform(-1.5, 1.5), b.rnd.uniform(-2.3, 2.3), 0) for _ in range(14)], .4, 's2:leaf')
def pylon_ht(b):
    """132 kV double-circuit suspension tower, about 29 m, 5.5 m base. Conductors run along X; cross-arms along Y (3 per side, 4 m apart)."""
    S = GAL; hw = lambda z: np.interp(z, [0, 15.5, 28.0], [2.75, .85, .6]); C = lambda z, sx, sy: np.array([sx * hw(z), sy * hw(z), z]); Z = [0, 3.6, 6.8, 9.6, 12.0, 14.0, 15.5, 16.9, 18.3, 19.5, 20.9, 22.3, 23.5, 24.9, 26.3, 28.0]; cor = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for sx, sy in cor:
        for i in range(len(Z) - 1): b.ell(S, C(Z[i], sx, sy), C(Z[i + 1], sx, sy), .15 if Z[i] < 15 else .11, .014, up=(-sx, 0, 0.001))
        b.lathe(RCC, [(.5, -.1), (.5, .3), (.42, .38), (.0, .4)], 12, (C(0, sx, sy)[0], C(0, sx, sy)[1], 0)); [b.lathe('sw:dgrey', [(.02, .39), (.02, .43), (0, .44)], 6, C(0, sx, sy) + [i * .12, j * .12, 0]) for i in (-1, 1) for j in (-1, 1)]
    for f in range(4):
        p, q = cor[f], cor[(f + 1) % 4]
        for i in range(len(Z) - 1):
            a, c = Z[i], Z[i + 1]; w = .07 if a < 15 else .055; big = c - a > 2.3; lattice_x(b, S, C(a, *p), C(c, *p), C(a, *q), C(c, *q), w, .008, True)
            if big:   # redundant members
                m = (a + c) / 2; X = (C(a, *p) + C(c, *q)) / 2 * .5 + (C(a, *q) + C(c, *p)) / 2 * .5; [b.ell(S, C(m, *r), X, .05, .006) for r in (p, q)]; [b.ell(S, C(a + (c - a) * .25, *r), C(a, *r) * .75 + C(c, *t) * .25, .045, .005) for r, t in ((p, q), (q, p))]; [b.ell(S, C(a + (c - a) * .75, *r), C(c, *r) * .75 + C(a, *t) * .25, .045, .005) for r, t in ((p, q), (q, p))]
            g = C(c, *p); b.box(S, (.22, .02, .3) if f % 2 == 0 else (.02, .22, .3), g + (C(c, *q) - g) * .06, 0)
    for z in (15.5, 19.5, 23.5): b.ell(S, C(z, 1, 1), C(z, -1, -1), .06, .007); b.ell(S, C(z, -1, 1), C(z, 1, -1), .06, .007)
    for z, l in ((16.9, 3.55), (20.9, 3.9), (24.9, 3.35)):
        for s in (-1, 1):
            tip = np.array([0, s * (l + hw(z)), z + .1]); lo = [C(z, sx, s) for sx in (-1, 1)]; hi = [C(z + 1.4, sx, s) for sx in (-1, 1)]; [b.ell(S, q, tip, .09, .01) for q in lo]; [b.ell(S, q, tip, .07, .008) for q in hi]
            for k in range(1, 5):
                t, t0 = k / 5, (k - 1) / 5; L = lambda sx, t: lo[sx] * (1 - t) + tip * t; U = lambda sx, t: hi[sx] * (1 - t) + tip * t; [b.ell(S, L(i, t), U(i, t), .045, .005) for i in (0, 1)]; [b.ell(S, U(i, t0), L(i, t), .045, .005) for i in (0, 1)]; b.ell(S, L(0, t), L(1, t), .045, .005); b.ell(S, L(0, t0), L(1, t), .045, .005)
            y, zt = tip[1], tip[2]; b.rod('sw:dgrey', (0, y, zt), (0, y, zt - .25), .02, 6); pr = [(.012, -1.75)] + [q for k in range(10) for q in ((.03, -1.72 + k * .146), (.127, -1.70 + k * .146), (.115, -1.665 + k * .146), (.035, -1.63 + k * .146))] + [(.02, -.24)]; b.lathe('sw:porcelain', pr, 12, (0, y, zt), .5); b.box('sw:steel', (.34, .05, .09), (0, y, zt - 1.8), .012)
    top = np.array([0, 0, 30.2]); [b.ell(S, C(28, *p), top, .09, .01) for p in cor]; b.box('sw:dgrey', (.3, .06, .12), (0, 0, 30.2), .01)
    with b.at(hw(3.4) + .05): b.box('sw:dgrey', (.02, .75, .6), (0, 0, 3.6)); b.art('danger', -.28, .28, 3.32, 3.88, .014)
    for z in np.arange(3.0, 27.5, .42): p = C(z, 1, 1); b.rod('sw:dgrey', p, p + [.0, .17, 0], .009, 5)
    [b.tube('sw:rust', [C(3.0 + k * .12, sx, sy) * [1.08, 1.08, 1] for sx, sy in cor], .008, 4, closed=True) for k in range(4)]; tuft(b, [(b.rnd.uniform(-3, 3), b.rnd.uniform(-3, 3), 0) for _ in range(34)], .45)
def cell_tower(b):
    """40 m self-supporting angular tower with sector antennas and an equipment pad."""
    S = GAL; H = 40.; hw = lambda z: np.interp(z, [0, 28, 40], [2.4, .75, .75]); cor = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; C = lambda z, sx, sy: np.array([sx * hw(z), sy * hw(z), z]); Z = [0.]; 
    while Z[-1] < H - .1: Z.append(min(H, Z[-1] + max(1.5, hw(Z[-1]) * 1.65)))
    red, wht = 'sw:red', 'sw:white'
    for i in range(len(Z) - 1):
        a, c = Z[i], Z[i + 1]; m = red if int((a + c) / 2 // 5.72) % 2 == 0 else wht
        for f in range(4): p, q = cor[f], cor[(f + 1) % 4]; b.ell(m, C(a, *p), C(c, *p), .13, .014, up=(-p[0], 0, .001)); lattice_x(b, m, C(a, *p), C(c, *p), C(a, *q), C(c, *q), .06, .007)
    [b.lathe(RCC, [(.45, -.1), (.45, .35), (.0, .4)], 12, (*C(0, *p)[:2], 0)) for p in cor]
    for y in (-.2, .2): b.rod('sw:steel', (hw(0) * .1 - .3, y, .2), (.0 - .3, y, H - .5), .02, 5)
    for z in np.arange(.5, H - .6, .33): b.rod('sw:steel', (-.3, -.2, z), (-.3, .2, z), .011, 4)
    [b.rod('sw:black', (.2, -.25 + k * .07, .5), (.2, -.25 + k * .07, 35 + k * .5), .022, 5) for k in range(7)]
    for z in (28.0, 33.0, 38.0):   # platforms
        b.box(S, (2.6, 2.6, .05), (0, 0, z), .01); [b.tube(S, [(1.3, 1.3, z + h), (-1.3, 1.3, z + h), (-1.3, -1.3, z + h), (1.3, -1.3, z + h)], .022, 6, closed=True) for h in (.5, 1.0)]; [b.rod(S, (x, y, z), (x, y, z + 1), .02, 5) for x in (-1.3, 0, 1.3) for y in (-1.3, 0, 1.3) if x or y]
    for z, r in ((36.5, 1.5), (31.5, 1.55)):
        for k in range(3):
            with b.at(0, 0, z, rz=k * 2 * PI / 3 + (z > 34) * .5):
                b.rod(S, (.6, -.8, -.6), (r, -.8, -.6), .03, 6); b.rod(S, (.6, .8, -.6), (r, .8, -.6), .03, 6); b.rod(S, (r, -1.0, -.6), (r, 1.0, -.6), .03, 6); b.rod(S, (r, -1.0, .8), (r, 1.0, .8), .03, 6); b.rod(S, (.6, 0, .8), (r, 0, .8), .03, 6)
                for y in (-.8, 0, .8): b.rod(S, (r + .06, y, -1.0), (r + .06, y, 1.3), .035, 8, True); b.box('sw:white', (.13, .3, 2.0), (r + .2, y, .15), .035, ry=.05); b.box('sw:grey', (.14, .26, .4), (r - .1, y, -.1), .02); b.tube('sw:black', [(r + .18, y, -.86), (r + .1, y, -1.2), (r - .1, y + .05, -.7), (r - .1, y, -.3)], .012, 5)
    for z, a, rr in ((26.0, .4, .6), (24.2, 2.6, .45), (29.6, 3.9, .6), (27.0, 5.3, .3)):
        with b.at(0, 0, z, rz=a): b.rod(S, (.7, 0, -.5), (1.15, 0, -.5), .03, 6); b.rod(S, (1.15, 0, -.7), (1.15, 0, .7), .045, 8); 
        with b.at(1.3 * math.cos(a), 1.3 * math.sin(a), z, rz=a, ry=PI / 2): b.lathe('sw:white', [(.06, -.12), (rr * .6, -.1), (rr, 0), (rr, .22), (rr * .96, .25), (rr * .5, .3), (0, .32)], 24, sharp=.8)
    b.rod('sw:steel', (0, 0, H - .2), (0, 0, H + 2.4), .025, 6, True)
    for x, y, z in ((.75, .75, H + .2), (-.75, -.75, H + .2), (.95, -.95, 20.2), (-.95, .95, 20.2)): h = hw(min(z, H)) / .75; p = (np.sign(x) * hw(min(z, H)) * 1.05, np.sign(y) * hw(min(z, H)) * 1.05, z); b.lathe('EMIT_beacon', [(.09, 0), (.1, .06), (.1, .2), (.06, .27), (0, .28)], 14, p, .7); b.lathe('sw:dgrey', [(.12, -.08), (.12, 0), (0, 0)], 12, p); light(b, (p[0] * 1.15, p[1] * 1.15, z + .1), 55, (1, .05, .02), .1)
    # compound: shelter cabinets, DG set, chain-link
    slab(b, RCC, -5.5, 5.5, -5.5, 5.5, 0, .12, .02, 1.6); 
    with b.at(-4.0, 2.6, .12): [b.box('sw:white', (.8, .75, 1.7), (0, i * .85, 1.0), .02) or b.box('sw:grey', (.02, .5, .9), (.41, i * .85, 1.1), .005) or [b.box('sw:dgrey', (.02, .5, .02), (.42, i * .85, .35 + k * .05)) for k in range(6)] for i in range(3)]; b.box(GAL, (1.6, 3.2, .05), (0, .85, 2.5), .01); [b.rod(GAL, (x, y, 0), (x, y, 2.5), .03, 6) for x in (-.7, .7) for y in (-.6, 2.3)]; light(b, (.7, .8, 2.3), 60, COOL); b.box('EMIT_tube', (.05, .5, .04), (.6, .8, 2.45))
    with b.at(-3.6, -3.4, .12): b.box('sw:green', (1.3, 2.4, 1.3), (0, 0, .85), .04); [b.box('sw:black', (.02, .7, .04), (.655, -.6, .5 + k * .09)) for k in range(9)]; b.tube('sw:rust', [(0, .8, 1.5), (0, .8, 2.0), (0, 1.0, 2.2)], .05, 8); b.box('sw:dgrey', (1.1, 2.6, .2), (0, 0, .1), .02)
    n = 5
    for i in range(4 * n):
        s, k = divmod(i, n); t = -5.3 + 10.6 * k / n
        x, y = [(5.3, t), (-t, 5.3), (-5.3, -t), (t, -5.3)][s]; b.rod(GAL, (x, y, 0), (x, y, 2.3), .035, 6, True)
    for h in np.arange(.25, 2.3, .22): b.tube('sw:steel', [(5.3, -5.3, h), (5.3, 5.3, h), (-5.3, 5.3, h), (-5.3, -5.3, h)], .006, 3, closed=True)
    for i in range(4):
        with b.at(rz=i * PI / 2): [b.rod('sw:steel', (5.3, y, .1), (5.3, y, 2.2), .005, 3) for y in np.arange(-5.2, 5.3, .26)]
    with b.at(5.32): b.box('sw:dgrey', (.02, .6, .6), (0, 1.2, 1.5)); b.art('danger', .92, 1.48, 1.22, 1.78, .013)
def fence_stone_4(b):
    """4 m run of upright limestone slabs, along Y, faces +X. Repeats end to end."""
    y = -2.; rs = b.rnd; ws = [rs.uniform(.38, .66) for _ in range(8)]; k = 4 / sum(ws)
    for i, w in enumerate(ws):
        w *= k; h = rs.uniform(1.05, 1.5); j = lambda q=.05: rs.uniform(-q, q); pr = [(-w / 2 + .012, -.15), (w / 2 - .012, -.15), (w / 2 - .02 + j(.02), h * .55), (w / 2 - .03 - abs(j(.05)), h - abs(j(.12))), (j(.1), h + rs.uniform(0, .08)), (-w / 2 + .03 + abs(j(.05)), h - abs(j(.16))), (-w / 2 + .02 + j(.02), h * .5)]
        t = rs.uniform(.05, .085)
        with b.at(j(.03), y + w / 2, 0, ry=j(.07), rz=j(.05), rx=j(.025)):
            c = np.mean(pr, 0); pi = [tuple(c + (np.array(p) - c) * .93) for p in pr]; n = len(pr); V = np.array([(-t / 2, *p) for p in pi] + [(-t / 2 + .014, *p) for p in pr] + [(t / 2 - .014, *p) for p in pr] + [(t / 2, *p) for p in pi]); V[:, 0] += (fbm(V * 4 + i, 2) - .5) * .02; F = [[r * n + a, r * n + (a + 1) % n, r * n + n + (a + 1) % n, r * n + n + a] for r in range(3) for a in range(n)]; b.add(STN, V, np.array(F)); b.add(STN, V, [list(range(n))[::-1], list(range(3 * n, 4 * n))])
            b.grime('splash', -w / 2 + .03, w / 2 - .03, 0, .5, t / 2 + .012, 3., off=i)
            if i % 3 == 0: b.grime('damp', -w / 2 + .05, w / 2 - .05, .4, h - .15, t / 2 + .012)
        y += w
    for i in range(14): b.rock(GRN, (rs.uniform(.08, .2), rs.uniform(.08, .18), rs.uniform(.06, .12)), (rs.choice((-1, 1)) * rs.uniform(.1, .3), rs.uniform(-1.9, 1.9), .03), i, 2)
    tuft(b, [(rs.choice((-1, 1)) * rs.uniform(.08, .35), rs.uniform(-2, 2), 0) for _ in range(34)], .36); tuft(b, [(rs.choice((-1, 1)) * rs.uniform(.08, .3), rs.uniform(-2, 2), 0) for _ in range(10)], .3, 's2:leaf'); [b.tube('sw:rust', [(.02, -2, z), (.05, -.7, z - .03), (.02, .6, z + .02), (.02, 2, z)], .006, 4) for z in (1.28,)]
def bund_4(b):
    """4 m of paddy-field bund along X; ends match so pieces chain."""
    x = np.linspace(-2, 2, 33); s = np.linspace(-1, 1, 19); Xg, Sg = np.meshgrid(x, s, indexing='ij'); per = lambda k, ph: np.sin(2 * PI * k * Xg / 4 + ph); Y = Sg * .95 + .05 * per(1, .4) + .02 * per(3, 1) * Sg; h = np.interp(np.abs(Sg), [0, .3, .5, .85, 1], [.42, .40, .27, .02, -.12]); q = np.stack([np.cos(2 * PI * Xg / 4) * .64, np.sin(2 * PI * Xg / 4) * .64, Sg], -1); h = h + (fbm(q * 5, 4) - .5) * .11 + (fbm(q * 14, 2) - .5) * .035; b.grid('T_paddy_mud__rur', np.stack([Xg, Y, h], -1))
    rs = np.random; n = 420; i = rs.randint(0, 33, n); j = np.clip((9 + rs.randn(n) * 5).astype(int), 1, 17); P = np.stack([Xg[i, j], Y[i, j], h[i, j] - .02], -1) + np.c_[rs.randn(n, 2) * .05, np.zeros(n)]; tuft(b, P[:230], .2, 's2:leaf', 7, .011); tuft(b, P[230:], .24, 's2:straw', 7, .01); tuft(b, P[:26], .42, 's2:dleaf', 12, .016)
def shrine_small(b):
    """Small wayside shrine; composition and emblem are an artistic mix of common Tamil village forms."""
    red, wh, och = tint('shred', '#a63a28'), tint('shwhite', '#dfdacb'), tint('shochre', '#d09a3c')
    for i, (w, h, z) in enumerate(((3.6, .22, 0), (3.1, .22, .22), (2.7, .3, .44))): b.box((STN, wh, red)[i], (w, w, h), (0, 0, z + h / 2), .025)
    for i in range(3): b.box(STN, (.32, 1.2, .15 * (i + 1) + .06), (2.35 - i * .3, 0, .075 * (i + 1) + .03), .02)
    for sy in (-1, 1): b.extrude(red, [(1.35, .3), (2.5, 0), (2.5, .3), (1.35, .9)], sy * .7 - .06, sy * .7 + .06, 'y')
    z0, L, H = .74, 2.1, 1.9; ops = dict(front=[(-.45, .45, z0 + .05, z0 + 1.5)]); st = lambda z: red if False else wh; walls4(b, L, L, H, .2, ops, one(wh), och, z0, .4)
    for sd in ('front', 'left', 'back', 'right'):
        with face(b, sd, L, L):
            for a, c in (((-L / 2, -.55), (.55, L / 2)) if sd == 'front' else ((-L / 2, 0), (0, L / 2))): b.art('stripe', a, c, z0, z0 + H - .1, .006)
            for y in (-L / 2 + .09, L / 2 - .09): b.box(och, (.2, .22, .16), (-.02, y, z0 + .08), .02); b.lathe(wh, [(.085, .16), (.085, .3), (.1, .32), (.075, .36), (.07, 1.3), (.1, 1.36), (.07, 1.42), (.12, 1.56), (.14, 1.6), (.14, 1.66)], 14, (.02, y, z0), .8); b.box(och, (.3, .34, .1), (.0, y, z0 + 1.72), .02)
            b.grime('splash', -L / 2, L / 2, z0, z0 + .5, .012, 3.)
    # arch and bell in the doorway
    for sy in (-1, 1): b.box(och, (.1, .09, 1.5), (L / 2 + .02, sy * .48, z0 + .8), .012)
    a = np.linspace(0, PI, 15); b.tube(och, np.c_[np.full(15, L / 2 + .03), np.cos(a) * .5, z0 + 1.42 + np.sin(a) * .28], .055, 8); b.lathe('sw:copper', [(.085, 0), (.075, .02), (.055, .08), (.05, .12), (.02, .15), (0, .155)], 16, (L / 2 + .02, 0, z0 + 1.3), .5); b.rod('sw:dgrey', (L / 2 + .02, 0, z0 + 1.44), (L / 2 + .02, 0, z0 + 1.7), .006, 5)
    b.box(STN, (.6, .9, .35), (-.45, 0, z0 + .2), .03); b.art('shrine', -.42, .42, z0 + .4, z0 + 1.65, -.80); G = b.rnd
    with b.at(-.4, 0, z0 + .37): b.lathe('sw:black', [(.24, 0), (.24, .06), (.16, .1), (.15, .34), (.12, .42), (.0, .45)], 18, sharp=.7); [b.add('sw:orange' if i % 2 else 'sw:white', ico(1)[0] * .028 + [.19 * math.cos(t), .19 * math.sin(t), .13 - .05 * math.cos(t)], ico(1)[1], smooth=True) for i, t in enumerate(np.linspace(0, 6, 20))]
    for y in (-.32, .32): b.lathe('sw:copper', [(.09, 0), (.09, .02), (.02, .05), (.02, .4), (.07, .43), (.07, .45), (0, .44)], 14, (.35, y, z0 + .04)); V, F = ico(1); b.add('EMIT_bulb', V * [.014, .014, .035] + [.35, y, z0 + .53], F, smooth=True)
    light(b, (.35, 0, z0 + .75), 38, (1., .6, .25), .1); light(b, (.0, 0, z0 + 1.6), 25, WARM, .1); bx = L / 2 + .3
    # stepped vimana: cornice, three talas with corner turrets, octagonal dome, kalasam
    zz = z0 + H; b.box(wh, (2.5, 2.5, .1), (0, 0, zz + .05), .02); b.box(red, (2.7, 2.7, .08), (0, 0, zz + .14), .03); zz += .18
    for k, (w, h) in enumerate(((2.1, .5), (1.62, .44), (1.2, .38))):
        cz = (och, 'sw:turq', wh)[k]; b.box(cz, (w - .2, w - .2, h), (0, 0, zz + h / 2), .01); b.box(red, (w + .06, w + .06, .07), (0, 0, zz + h), .025); b.box(wh, (w, w, .06), (0, 0, zz + .03), .012)
        for sx in (-1, 1):
            for sy in (-1, 1): b.lathe(('sw:pink', 'sw:yellow', 'sw:sky')[k], [(.11, .05), (.11, .22), (.15, .24), (.14, .32), (.07, .4), (.02, .43), (.02, .5), (0, .52)], 10, (sx * (w / 2 - .12), sy * (w / 2 - .12), zz), .6)
        for q in range(4):
            with b.at(rz=q * PI / 2):
                n = 3 - k // 2
                for i in range(n): y = (i - (n - 1) / 2) * (w - .5) / max(1, n - .5); a = np.linspace(0, PI, 9); b.box('sw:maroon', (.02, .16, h * .5), (w / 2 - .09, y, zz + h * .4), .004); b.tube('sw:yellow', np.c_[np.full(9, w / 2 - .06), y + np.cos(a) * .11, zz + h * .55 + np.sin(a) * .12], .025, 6); V, F = ico(1); b.add(('sw:sky', 'sw:pink', 'sw:lime')[k], V * [.04, .045, .1] + [w / 2 - .06, y, zz + h * .36], F, smooth=True); b.add('sw:lwood', V * .035 + [w / 2 - .05, y, zz + h * .36 + .12], F, smooth=True)
        zz += h + .04
    b.lathe(och, [(.42, 0), (.44, .06), (.38, .1), (.38, .2), (.56, .24), (.6, .34), (.56, .52), (.4, .7), (.2, .8), (.12, .82)], 8, (0, 0, zz), .3); [b.tube(red, [(.6 * math.cos(t), .6 * math.sin(t), zz + .34), (.565 * math.cos(t), .565 * math.sin(t), zz + .52), (.4 * math.cos(t), .4 * math.sin(t), zz + .71), (.15 * math.cos(t), .15 * math.sin(t), zz + .83)], .025, 6) for t in np.arange(8) * PI / 4]
    b.lathe('sw:copper', [(.14, 0), (.1, .03), (.05, .07), (.12, .14), (.15, .22), (.11, .3), (.05, .34), (.07, .38), (.03, .44), (.0, .58)], 16, (0, 0, zz + .81), .5)
    # string of tube bulbs, flags, trident row, lamp pillar
    for sy in (-1, 1): b.rod('sw:steel', (3.1, sy * 1.7, 0), (3.1, sy * 1.7, 2.3), .02, 6); [b.tube('sw:steel', [(3.1, sy * 1.7 - .14, 2.3 + .22), (3.1, sy * 1.7 - .13, 2.1), (3.1, sy * 1.7, 2.05), (3.1, sy * 1.7 + .13, 2.1), (3.1, sy * 1.7 + .14, 2.52)], .012, 5)]; b.rod('sw:steel', (3.1, sy * 1.7, 2.3), (3.1, sy * 1.7, 2.65), .012, 5); b.add('sw:lime', ico(2)[0] * .06 + [3.1, sy * 1.7, 2.6], ico(2)[1], smooth=True)
    p0, p1 = np.array([1.4, -1.35, 2.85]), np.array([3.1, 1.7, 2.35])
    for q0, q1 in (((1.35, -1.3, 2.8), (3.1, -1.7, 2.3)), ((3.1, -1.7, 2.3), (3.1, 1.7, 2.3)), ((3.1, 1.7, 2.3), (1.35, 1.3, 2.8))):
        t = np.linspace(0, 1, 12); q0, q1 = np.array(q0), np.array(q1); P = q0 + (q1 - q0) * t[:, None] - Z_ * (.3 * 4 * t * (1 - t))[:, None]; b.tube('sw:black', P, .006, 4)
        for i, q in enumerate(P[1:-1]): b.add('s2:' + ('red', 'yellow', 'green', 'pink')[i % 4], np.array([q + [0, 0, 0], q + nrm(q1 - q0) * .17, q + nrm(q1 - q0) * .085 - Z_ * .2]), np.array([[0, 1, 2]]))
    b.floor_decal('kolam', 2.8, 4.3, -.75, .75, .03); tuft(b, ground_ring(3.7, 3.7, 26, .2, b.rnd), .25); [pot(b, 1.6, 1.2 + i * .0, .66, .1, 'sw:clay') for i in range(1)]
def hoarding(b):
    """9 x 4.5 m field hoarding facing +X on a braced angle-iron frame."""
    W, Hh, z0 = 9.0, 4.5, 3.0; X, Y = -.0, 0; b.rect('ATLAS_rural', -W / 2, W / 2, z0, z0 + Hh, .05, .75, 'hoarding'); b.box('sw:grey', (.05, W + .06, Hh + .06), (.018, 0, z0 + Hh / 2), .008); fr = 'T_rust__rur'
    for y0, y1, za, zb in ((-W / 2, W / 2, z0, z0), (-W / 2, W / 2, z0 + Hh, z0 + Hh), (-W / 2, -W / 2, z0, z0 + Hh), (W / 2, W / 2, z0, z0 + Hh)): b.box('sw:dgrey', (.09, abs(y1 - y0) + .1, abs(zb - za) + .1), (.03, (y0 + y1) / 2, (za + zb) / 2), .012)
    for y in np.linspace(-W / 2 + .3, W / 2 - .3, 5):
        b.ell(fr, (-.06, y, -.1), (-.06, y, z0 + Hh), .1, .01, up=(1, 0, 0)); b.ell(fr, (-2.6, y, 0), (-.1, y, z0 + Hh * .85), .075, .008); b.ell(fr, (-2.6, y, .05), (-.08, y, .3), .06, .006); b.ell(fr, (-1.75, y, 2.35), (-.08, y, .4), .05, .006); b.ell(fr, (-1.75, y, 2.35), (-.08, y, 3.0), .05, .006); b.ell(fr, (-1.0, y, 4.5), (-.08, y, 3.1), .05, .006); b.ell(fr, (-1.0, y, 4.5), (-.08, y, 5.0), .05, .006); b.box(RCC, (.5, .5, .35), (-.06, y, .05), .03); b.box(RCC, (.5, .5, .3), (-2.6, y, .05), .03)
    for z in np.linspace(z0 + .5, z0 + Hh - .5, 5): b.ell(fr, (-.06, -W / 2, z), (-.06, W / 2, z), .05, .006)
    ys = np.linspace(-W / 2 + .3, W / 2 - .3, 5)
    for i in range(4): b.ell(fr, (-.09, ys[i], .3), (-.09, ys[i + 1], 2.9), .05, .006); b.ell(fr, (-.1, ys[i + 1], .3), (-.1, ys[i], 2.9), .05, .006, side=-1); b.ell(fr, (-1.75, ys[i], 2.35), (-1.0, ys[i + 1], 4.5), .05, .006)
    slab(b, fr, .12, .72, -W / 2, W / 2, z0 - .42, z0 - .38, .004, 0); [b.ell(fr, (0, y, z0 - .4), (.72, y, z0 - .4), .05, .006) for y in ys]
    for y in (-3.2, 0, 3.2):   # floodlights on arms
        b.tube('sw:dgrey', [(.7, y, z0 - .4), (1.3, y, z0 - .5), (1.65, y, z0 - .35)], .022, 7)
        with b.at(1.65, y, z0 - .28, ry=-2.35): b.box('sw:dgrey', (.12, .34, .24), (0, 0, 0), .02); b.box('EMIT_tube', (.01, .29, .19), (.066, 0, 0))
        light(b, (1.55, y, z0 - .1), 620, (1., .93, .8), .12)
    with b.at(.055): b.grime('streak', -W / 2, W / 2, z0 + Hh - 1.6, z0 + Hh - .05, .012, 7.1); b.grime('splash', -W / 2, W / 2, z0, z0 + .5, .012, 6.3)
    tuft(b, [(b.rnd.uniform(-2.9, .4), b.rnd.uniform(-4.6, 4.6), 0) for _ in range(46)], .4); tuft(b, [(b.rnd.uniform(-2.9, .4), b.rnd.uniform(-4.6, 4.6), 0) for _ in range(14)], .5, 's2:leaf')
def bricks(b, x, y, nx, ny, nz, rz=0, m='sw:clay', seed=0):
    rs = random.Random(seed)
    with b.at(x, y, rz=rz):
        for k in range(nz):
            for i in range(nx):
                for j in range(ny):
                    if 0 < i < nx - 1 and 0 < j < ny - 1 and k < nz - 1: continue
                    if k == nz - 1 and rs.random() < .25: continue
                    b.box(m if rs.random() < .7 else 'sw:dclay', (.23, .105, .072) if k % 2 == 0 else (.225, .108, .072), (i * .245, j * .118, .036 + k * .076), 0, rz=rs.uniform(-.04, .04))
def brick_kiln(b):
    """Fixed-chimney trench kiln, shortened to 20 m so it fits as a prop (real ones are longer). Artistic size."""
    A, C, Hk = 10., 5.2, 2.3; t = np.linspace(0, 2 * PI, 97); nr = nrm(np.c_[np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * A, np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8 * C, 0 * t]); ov = lambda k, z: np.c_[C * k * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .62, A * (1 - (1 - k) * C / A) * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .62, np.full(97, z)]
    b.grid(BRK, np.stack([ov(1.06, z) if z < .3 else ov(1.0 - .02 * z, z) for z in (-.1, .28, .3, 1.0, 1.7, Hk)]), None, False, True); b.grid(BRK, np.stack([ov(k, Hk) for k in (.954, .9)]), None, False, True); q = np.stack([ov(k, Hk - .02) for k in (.9, .8, .7, .55, .4, .2, .02)]); q[..., 2] += (fbm(q * 1.2, 3) - .5) * .28 - .1; b.grid('T_soil_red__rur', q, None, True, True)
    for i in range(26):   # buttress piers and wickets round the wall
        k = int(i * 96 / 26); p, p2 = ov(.985, 0)[k], ov(.985, 0)[k + 1]; rz = math.atan2(-(p2 - p)[0], (p2 - p)[1])
        with b.at(*p, rz=rz):
            if i % 4 == 2:
                b.box('sw:black', (.06, 1.0, 1.35), (.02, 0, .68)); a = np.linspace(0, PI, 8); [b.box(BRK, (.16, .1, .24), (.05, math.cos(u) * .56, 1.35 + math.sin(u) * .3), .01, rx=u - PI / 2) for u in a]; b.box('EMIT_ember', (.03, .7, .5), (.05, 0, .35)); light(b, (.75, 0, .45), 45, (1., .32, .08), .3)
                [b.box('sw:dclay', (.1, .23, .075), (.07, -.38 + (n % 4) * .25, .04 + (n // 4) * .08), .005) for n in range(9)]
            else: b.box(BRK, (.42, .5, 1.95), (.05, 0, .95), .02); b.box(BRK, (.32, .42, .3), (.02, 0, 2.02), .02)
    b.grime('soot', -1, 1, 0, .01, .1) if False else None
    zz = np.linspace(0, 23, 24); rr = np.interp(zz, [0, 2.4, 3.2, 23], [1.75, 1.55, 1.32, .72]); b.lathe(BRK, list(zip(rr, Hk - .3 + zz)), 28, sharp=.3); top = Hk - .3 + 23; b.lathe(BRK, [(.72, -1.0), (.86, -.92), (.86, -.7), (.76, -.6), (.76, -.3), (.92, -.2), (.92, .04), (.55, .05), (.52, -.9)], 28, (0, 0, top), .7); [b.lathe('sw:rust', [(np.interp(z, zz, rr) + .012, Hk - .3 + z), (np.interp(z + .1, zz, rr) + .022, Hk - .3 + z + .02), (np.interp(z + .1, zz, rr) + .02, Hk - .3 + z + .1)], 28) for z in np.arange(4, 21, 2.6)]
    for z in np.arange(3.4, 22.6, .45): r = np.interp(z, zz, rr); b.tube('sw:dgrey', [(r, -.2, Hk - .3 + z), (r + .16, -.2, Hk - .3 + z), (r + .16, .2, Hk - .3 + z), (r, .2, Hk - .3 + z)], .012, 4)
    for k in range(8):
        T = np.linspace(-.38, .38, 4) + k * PI / 4; Zg = np.linspace(17, 23, 4); T, Zg = np.meshgrid(T, Zg, indexing='ij'); R = np.interp(Zg, zz, rr) + .03; b.grid('DECAL_rural_grime', np.stack([R * np.cos(T), R * np.sin(T), Zg + Hk - .35], -1), b.uvreg('s0', (T - T.min()) / .76, (Zg - 17) / 6), True)
    for i in range(3): bricks(b, 7.0 + (i % 2) * 1.9, -6 + i * 3.4, 5, 7, 11, .1 * i, seed=i)
    bricks(b, 7.2, 5.4, 6, 8, 7, -.2, 'sw:mud', 9); G = np.stack(np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 17), indexing='ij'), -1); r = np.linalg.norm(G, axis=-1)
    for x, y, s, h, m in ((7.8, 9.2, 2.2, 1.2, 'sw:black'), (-7.6, 3.5, 2.8, 1.5, 'T_soil_red__rur')): b.grid(m, np.dstack([G[..., 0] * s + x, G[..., 1] * s + y, np.maximum(h * (1 - r) + .16 * (fbm(np.dstack([G * 4, r]), 4) - .3), -.05)]))
    with b.at(-1.4, 6.6, Hk): [b.rod('T_bark_tree__pole', (x, y, -.2), (x, y, 2.3 - .25 * (x > 0)), .05, 7) for x in (-1.6, 1.6) for y in (-1.5, 1.5)]; 
    with b.at(-3.2, 6.6, Hk + 2.42, ry=.08): corrugated(b, 3.8, 3.8, RUST, .1, .014, .95, 6, nx=5)
    for k in range(26): u = k / 26 * 2 * PI; b.lathe('sw:rust', [(.16, 0), (.16, .1), (.05, .13), (0, .14)], 10, (C * .72 * math.cos(u), A * .8 * math.sin(u), Hk - .05), .5)
    b.extrude('T_soil_red__rur', [(C - .3, Hk - .05), (C + 4.2, -.05), (C - .3, -.05)], -2.2, -.2, 'y'); tuft(b, [(b.rnd.uniform(-9, -6), b.rnd.uniform(-10, 10), 0) for _ in range(30)], .4)
def road_seg_12(b):
    """12 m of two-lane village-district road along X: 5.5 m bitumen, worn edges, earth shoulders. x ends match."""
    x = np.linspace(-6, 6, 49); w2 = 2.75; per = lambda k, p: np.sin(2 * PI * k * x / 12 + p); eL = w2 + .07 * per(2, .5) + .05 * per(5, 2) + .035 * per(11, 1); eR = -(w2 + .06 * per(3, 1.5) + .05 * per(7, .2) + .03 * per(13, 3)); f = np.array([0, .07, .25, .5, .75, .93, 1.])
    Y = eR[:, None] * (1 - f) + eL[:, None] * f; Xg = np.repeat(x[:, None], 7, 1); cyc = lambda X, Y, s: np.stack([np.cos(2 * PI * X / 12) * 1.9 * s, np.sin(2 * PI * X / 12) * 1.9 * s, Y * s], -1); Zr = .17 - .022 * np.abs(Y) + (fbm(cyc(Xg, Y, 1.1), 3) - .5) * .02; b.grid('T_asphalt__rur', np.stack([Xg, Y, Zr], -1))
    for s, e in ((1, eL), (-1, eR)):
        d = np.array([0, .04, .16, .5, 1.0, 1.5, 2.0, 2.7]); hz = np.array([0, -.035, -.05, -.05, -.075, -.12, -.2, -.42]); Ys = e[:, None] + s * d; Xs = np.repeat(x[:, None], 8, 1); Zs = Zr[:, [6 if s > 0 else 0]] + hz + (fbm(cyc(Xs, Ys, 1.7), 4) - .5) * np.minimum(d * .35, .13); b.grid('T_asphalt__rur', np.stack([Xs, Ys, Zs], -1)[:, :2], None, True, s < 0); b.grid('T_gravel__rur', np.stack([Xs, Ys, Zs], -1)[:, 1:5], None, True, s < 0); b.grid('T_soil_red__rur', np.stack([Xs, Ys, Zs], -1)[:, 4:], None, True, s < 0)
        for k in range(8): xx, yy = b.rnd.uniform(-5.8, 5.8), s * b.rnd.uniform(3.0, 4.3); b.rock(GRN, (.07, .06, .045), (xx, yy, .06), k, 1)
        tuft(b, np.c_[np.random.uniform(-6, 6, 36), s * np.random.uniform(3.7, 5.0, 36), np.full(36, -.02)], .3); tuft(b, np.c_[np.random.uniform(-6, 6, 12), s * np.random.uniform(3.9, 5.0, 12), np.full(12, -.03)], .32, 's2:leaf')
    zf = lambda X, Y: np.interp(np.abs(Y), [0, 3], [.17, .104]) + (fbm(cyc(X, Y, 1.1), 3) - .5) * .02 + .012
    def line(x0, x1, y, w, m='LINE_rural'):
        X, Yy = np.meshgrid(np.linspace(x0, x1, max(2, int((x1 - x0) / .5))), [y - w / 2, y + w / 2], indexing='ij'); b.grid(m, np.stack([X, Yy, zf(X, Yy)], -1), None, True)
    PAL['LINE_rural'] = ('#c9c5b6', .7, 0, {}); [line(x0, x0 + 3, 0, .1) for x0 in (-6 + 1.5, 1.5)]; [line(-6, 6, s * 2.45, .1) for s in (-1, 1)]
    for k, (px, py, a, c) in enumerate(((-3.2, 1.3, .7, .45), (2.4, -1.5, 1.0, .5), (4.6, .9, .4, .35))): t = np.linspace(0, 2 * PI, 17); r = np.linspace(.001, 1, 3); R, T = np.meshgrid(r, t, indexing='ij'); X, Yy = px + R * np.cos(T) * a * (1 + .15 * np.sin(3 * T + k)), py + R * np.sin(T) * c; b.grid('PATCH_rural', np.stack([X, Yy, zf(X, Yy) - .004], -1), None, True)
    PAL['PATCH_rural'] = ('#2b2a29', .8, 0, {})
def rk(r, seed, sub, rough=.05, planes=10, p=8, sink=.3):
    def f(b):
        b.rock(GRN, r, (0, 0, r[2] * (1 - sink) * .97), seed, sub, planes, p, rough, flat=.9, rz=0.); rs = b.rnd
        for k in range(5): t = rs.random() * 6.28; s = r[0] * rs.uniform(.08, .2); b.rock(GRN, (s, s * .8, s * .6), (r[0] * 1.02 * math.cos(t), r[1] * 1.02 * math.sin(t), s * .3), seed + k + 1, 3)
        t = np.random.rand(24) * 6.28; tuft(b, np.c_[r[0] * .93 * np.cos(t), r[1] * .93 * np.sin(t), np.zeros(24)], .22 + .05 * r[0], n=8)
    return f
rock_a, rock_b, rock_c, rock_d, rock_e = rk((.62, .5, .42), 3, 4), rk((1.05, .8, .62), 8, 5), rk((1.55, 1.25, 1.2), 14, 5, .045), rk((2.3, 1.7, 1.45), 21, 5, .055, 12, 7), rk((3.2, 2.5, 2.3), 33, 5, .045, 11, 9)
def pile(b, L):
    for i, (x, y, z, rx, ry, rz, sub, seed) in enumerate(L): b.rock(GRN, (rx, ry, rz), (x, y, z), seed, sub, 9 + seed % 4, 7 + seed % 4, .042)
def boulder_pile_a(b):
    """Tor about 11 m high: corestones stacked along old joints with one perched block."""
    pile(b, [(-2.2, -3.4, 1.6, 3.6, 3.0, 2.5, 5, 41), (2.6, -2.2, 1.2, 2.9, 3.2, 2.0, 5, 42), (.8, 3.2, 1.8, 3.9, 3.1, 2.7, 5, 43), (-4.2, 2.4, 1.1, 2.4, 2.6, 1.8, 4, 44), (-.9, -.6, 4.7, 3.4, 3.0, 2.0, 5, 45), (1.4, 2.4, 5.3, 1.7, 1.6, 1.2, 4, 46), (-1.2, -.4, 7.6, 1.5, 1.7, 1.25, 4, 47), (-.9, -.3, 9.55, 1.75, 1.35, 1.2, 4, 48), (5.4, 1.6, .7, 1.5, 1.2, 1.1, 4, 49), (4.6, -5.4, .6, 1.3, 1.1, .9, 4, 50), (-5.6, -2.0, .6, 1.4, 1.5, 1.0, 4, 51), (2.6, 6.8, .7, 1.4, 1.2, 1.0, 4, 52), (-3.2, -7.2, .5, 1.2, 1.0, .8, 4, 53)])
    rs = b.rnd; [b.rock(GRN, (s, s * .85, s * .7), (6.4 * math.cos(t), 7.2 * math.sin(t), s * .3), k + 60, 3) for k in range(16) for s, t in ((rs.uniform(.25, .7), rs.random() * 6.28),)]; t = np.random.rand(70) * 6.28; q = np.random.uniform(.75, 1.12, 70); tuft(b, np.c_[5.8 * q * np.cos(t), 7 * q * np.sin(t), np.zeros(70)], .5, n=10, w=.018); tuft(b, np.c_[5.8 * q * np.cos(t + 1), 7 * q * np.sin(t + 1), np.zeros(70)][:22], .6, 's2:dleaf', 14, .03)
def boulder_pile_b(b):
    """Tor about 18 m across and 15 m high with split blocks and a balanced capstone."""
    pile(b, [(-4.8, -3.6, 2.2, 4.4, 3.9, 3.4, 5, 71), (3.4, -4.4, 1.9, 4.0, 3.4, 2.9, 5, 72), (.6, 4.0, 2.4, 5.0, 4.0, 3.7, 5, 73), (-6.4, 3.6, 1.3, 2.9, 3.1, 2.2, 4, 74), (6.6, 1.6, 1.4, 2.7, 3.0, 2.2, 4, 75), (-2.6, -1.6, 6.4, 3.9, 3.3, 2.6, 5, 76), (2.8, .8, 6.3, 2.9, 3.2, 2.4, 5, 77), (-.6, 5.0, 6.9, 2.2, 1.9, 1.4, 4, 78), (-1.6, -.6, 9.75, 2.6, 2.9, 1.7, 5, 79), (2.9, 1.0, 9.6, 1.6, 1.4, 1.15, 4, 80), (-1.3, -.4, 12.45, 2.1, 1.7, 1.5, 5, 81), (8.6, -4.4, .9, 1.8, 1.5, 1.3, 4, 82), (-8.8, -1.6, .8, 1.7, 1.9, 1.3, 4, 83), (2.8, 9.0, .8, 1.9, 1.5, 1.2, 4, 84), (-4.4, 8.0, .7, 1.4, 1.6, 1.0, 4, 85), (0.6, -8.6, .8, 1.7, 1.4, 1.1, 4, 86)])
    rs = b.rnd; [b.rock(GRN, (s, s * .85, s * .7), (9 * math.cos(t), 9.4 * math.sin(t), s * .3), k + 90, 3) for k in range(22) for s, t in ((rs.uniform(.3, .95), rs.random() * 6.28),)]; t = np.random.rand(110) * 6.28; q = np.random.uniform(.8, 1.12, 110); P = np.c_[8.2 * q * np.cos(t), 9 * q * np.sin(t), np.zeros(110)]; tuft(b, P, .55, n=10, w=.02); tuft(b, P[:34] * [1.02, .97, 1], .75, 's2:dleaf', 14, .035)
PROPS = {k: globals()[k] for k in 'well pump_house haystack cattle_shed water_tower power_pole transformer pylon_ht cell_tower fence_stone_4 bund_4 shrine_small hoarding brick_kiln road_seg_12 rock_a rock_b rock_c rock_d rock_e boulder_pile_a boulder_pile_b'.split()}
