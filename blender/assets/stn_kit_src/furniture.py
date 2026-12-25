"""Benches, taps, lights, boards, luggage. Boards are built with width along X and the front facing -Y. Owner: stnkit."""
from mb import *; from signs import RECT
rnd = random.Random(21); C, S, PI = math.cos, math.sin, math.pi
def smoothpath(P, n=6):
    P = [np.asarray(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def bench_steel():
    m = MB('bench_steel'); prof = [(-.27, .425), (-.255, .45), (-.2, .452), (-.05, .435), (.1, .425), (.17, .445), (.205, .52), (.235, .68), (.27, .84), (.285, .87), (.3, .872)]
    for i in range(4):
        x0 = (i - 1.5) * .56; pp = smoothpath([V(x0, y, z) for y, z in prof], 2); L = np.array(pp)
        sh = lambda u, v: None
        N = len(L); ns = 23                                                                     # each seat: a pressed sheet with real slots (rows of ribs between holes)
        for k in range(ns):
            dx = (k - (ns - 1) / 2) * .0232; w = .0135; R = []
            for j in range(N): t = unit(L[min(j + 1, N - 1)] - L[max(j - 1, 0)]); nn = np.cross(V(1, 0, 0), t); c = L[j] + (dx, 0, 0); R.append([c - (w / 2, 0, 0) + nn * .0015, c + (w / 2, 0, 0) + nn * .0015, c + (w / 2, 0, 0) - nn * .0015, c - (w / 2, 0, 0) - nn * .0015])
            m.loft(R, 'ss')
        for j in range(2, N - 2, 2): t = unit(L[j + 1] - L[j - 1]); m.bar(L[j] - (.262, 0, 0), L[j] + (.262, 0, 0), .016, .003, 'ss', up=np.cross(V(1, 0, 0), t), b=0)
        for s in (-1, 1): m.rod([p + (s * .268, 0, 0) for p in pp], .0105, 'ss', 8)
        for e in (0, -1): m.rod([pp[e] - (.268, 0, 0), pp[e] + (.268, 0, 0)], .0105, 'ss', 8)
        for s in (-1, 1): m.bar((x0 + s * .15, -.12, .425), (x0 + s * .15, .12, .418), .05, .012, 'galv')
    m.bar((-1.14, .0, .385), (1.14, .0, .385), .06, .06, 'ss', b=.008, n=6)
    for i in (-1.5, -.5, .5, 1.5, 2.5): 
        x = (i - .5) * .56; m.rod([(x, .2, .47), (x, .15, .62), (x, -.17, .625), (x, -.2, .58), (x, -.17, .44)], .012, 'ss', 10, fillet=.05); m.box((x, -.02, .638), (.05, .26, .022), 'plastic_k', b=.008)
    for x in (-.84, .84):
        m.bar((x, 0, .37), (x, .0, .1), .05, .07, 'ss', b=.006); m.rod([(x, -.27, .03), (x, -.2, .07), (x, 0, .11), (x, .2, .07), (x, .27, .03)], .022, 'ss', 12); [m.cyl((x, y, 0), (x, y, .035), .035, 'plastic_k', 14, b=.004) for y in (-.26, .26)]; [m.bolt((x + a, .0, .418), (0, 0, 1), .008) for a in (-.018, .018)]
    return m
def bench_granite():
    m = MB('bench_granite'); [m.box((x, .02, .2), (.12, .42, .4), 'granite_dk', b=.012, n=2) for x in (-.8, 0, .8)]; m.box((0, 0, .43), (2.1, .5, .05), 'granite', b=.012, n=8)
    [m.box((x, .245, .66), (.07, .05, .46), 'galv', b=.006, n=2) for x in (-.8, 0, .8)]; m.box((0, .21, .76), (2.1, .035, .3), 'granite', b=.012, n=8); [m.bolt((x, .191, z), (0, -1, 0), .009, 'chrome', .008) for x in (-.8, 0, .8) for z in (.68, .84)]
    m.box((0, .02, .035), (1.72, .3, .07), 'conc', b=.008, n=4); return m
def water_tap():
    m = MB('water_tap'); L = 2.4; m.box((0, .28, .04), (L + .5, 1.3, .08), 'granite', b=.012, n=5); m.box((0, .3, .44), (L, .5, .72), 'tile', b=.006, n=5); m.box((0, .3, .845), (L + .06, .58, .05), 'granite', b=.012, n=8)
    m.box((0, .33, 1.35), (L, .16, 1.0), 'white', b=.01, n=6); m.box((0, .245, 1.18), (L - .04, .012, .62), 'ss', b=.004, n=6)
    # trough
    y0, y1 = -.22, .06; P = [(y0, .8), (y0, .62), (y0 + .05, .57), (y1 - .02, .57), (y1 + .03, .62), (y1 + .03, .82), (y1 + .015, .82), (y1 + .015, .63), (y1 - .03, .585), (y0 + .06, .585), (y0 + .015, .63), (y0 + .015, .8)]; m.loft([[(x, a, b) for a, b in P] for x in np.linspace(-L/2, L/2, 9)], 'ss'); m.rod([(-L/2, y0 + .007, .803), (L/2, y0 + .007, .803)], .011, 'ss', 8); m.box((0, -.08, .592), (L - .04, .2, .003), 'water', b=0); m.cyl((.9, -.09, .57), (.9, -.09, .1), .03, 'plastic_g', 12); [m.box((x, -.2, .33), (.05, .04, .5), 'galv', b=.005) for x in (-1.1, 1.1)]
    m.rod([(-L/2 + .05, .22, 1.06), (L/2 - .05, .22, 1.06)], .013, 'chrome', 10)
    for k in range(6):
        x = -1.0 + k * .4; m.cyl((x, .24, 1.06), (x, .225, 1.06), .034, 'chrome', 18, b=.003); m.lathe([(.013, 0), (.013, .05), (.019, .055), (.021, .075), (.019, .095), (.012, .1), (.012, .13)], (x, .23, 1.06), 'brass' if k % 3 else 'chrome', 14, (0, -1, 0)); m.rod([(x, .11, 1.06), (x, .08, 1.06), (x, .072, 1.0)], .0115, 'brass' if k % 3 else 'chrome', 10, fillet=.02); m.cyl((x, .155, 1.08), (x, .155, 1.115), .007, 'chrome', 8); m.box((x, .155, 1.12), (.07, .014, .01), 'chrome', b=.003); [m.ball((x + s * .035, .155, 1.12), .009, 'chrome', 8) for s in (-1, 1)]
    m.box((0, .3, 1.89), (L + .1, .22, .02), 'white', b=.005); m.box((0, .205, 2.08), (1.72, .05, .36), 'blue', b=.008); m.sign((0, .178, 2.08), 1.66, .31, RECT['water'], 'sign_lit'); [m.bar((x, .3, 1.85), (x, .3, 2.62), .05, .05, 'galv') for x in (-1.1, 1.1)]
    for a, b in ((-.42, .1), (.1, .78)): pass
    f = lambda y: 2.62 + (y - .3) * .12; ribs2(m, f, -.55, .75, -1.35, 1.35); [m.bar((x, -.5, f(-.5) - .03), (x, .7, f(.7) - .03), .04, .05, 'galv') for x in (-1.1, 0, 1.1)]
    m.cyl((-.55, .34, 1.9), (-.55, .34, 1.95), .1, 'plastic_k', 16); return m
def ribs2(m, f, y0, y1, x0, x1):
    n = int(round((x1 - x0) / .1)); xs = np.linspace(x0, x1, n * 2 + 1); h = lambda i: .012 * (i % 2)
    for off, mt, fl in ((0, 'sheet_t', True), (-.006, 'sheet_u', False)): v = [(x, y, f(y) + h(i) + off) for y in np.linspace(y0, y1, 5) for i, x in enumerate(xs)]; k = len(xs); q = [(j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1) for j in range(4) for i in range(k - 1)]; m.add(v, [a[::-1] for a in q] if fl else q, mt)
def bin_pair():
    m = MB('bin_pair'); [m.rod([(s * .62, 0, 0), (s * .62, 0, 1.12), (0, 0, 1.12)] if False else [(s * .62, 0, 0), (s * .62, 0, 1.0)], .022, 'ss', 12) for s in (-1, 0, 1)]; m.rod([(-.62, 0, 1.0), (.62, 0, 1.0)], .022, 'ss', 12); m.rod([(-.62, 0, .12), (.62, 0, .12)], .014, 'ss', 10); [m.cyl((s * .62, 0, 0), (s * .62, 0, .012), .06, 'ss', 16, b=.002) for s in (-1, 0, 1)]
    for s, mt, k in ((-1, 'blue', 'dry'), (1, 'green', 'wet')):
        x = s * .31; R = .205; m.lathe([(R - .035, .2), (R - .03, .21), (R - .008, .23), (R, .26), (R + .006, .27), (R, .28), (R, .5), (R + .004, .51), (R, .52), (R, .76), (R + .008, .77), (R + .008, .785), (R - .004, .79), (R - .012, .785), (R - .016, .5), (R - .03, .26), (.02, .25)], (x, 0, 0), mt, 32)
        m.lathe([(R + .012, .79), (R + .014, .8), (R + .006, .815), (R * .75, .86), (R * .42, .888), (.02, .895)], (x, 0, 0), mt, 32); m.box((x, -R * .62, .848), (.2, .1, .012), 'plastic_k', b=.004, R=rotx(.62))
        [m.cyl((x + a * (R + .002), 0, .7), (x + a * (R + .045 if a * s < 0 else R + .095), 0, .7), .012, 'ss', 10) for a in (-1, 1)]
        n = 9; u0, v0, u1, v1 = RECT[k]; A = np.linspace(-.62, .62, n + 1); [m.quad(*[(x + (R + .0025) * S(t), -(R + .0025) * C(t), z) for t, z in ((A[i], .37), (A[i + 1], .37), (A[i + 1], .67), (A[i], .67))], 'sign', [(u0 + (u1 - u0) * a, b) for a, b in ((i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1))]) for i in range(n)]
    return m
def lamp_post():
    m = MB('lamp_post'); m.box((0, 0, .1), (.5, .5, .2), 'conc', b=.03); m.box((0, 0, .21), (.32, .32, .02), 'galv', b=.004); [m.bolt((a * .115, b * .115, .22), (0, 0, 1), .014, h=.05) for a in (-1, 1) for b in (-1, 1)]
    a = np.arange(8) * PI / 4 + PI / 8; ring = lambda r, z: np.stack([np.cos(a) * r, np.sin(a) * r, np.full(8, z)], 1); m.loft([ring(.085 - .042 * t, .22 + 5.9 * t) for t in np.linspace(0, 1, 9)], 'galv'); m.lathe([(.12, .22), (.115, .26), (.092, .3), (.088, .34)], (0, 0, 0), 'galv', 16); [m.box((c * .055, d * .055, .3), (.008 if c else .1, .008 if d else .1, .16), 'galv', b=0) for c, d in ((1.4, 0), (-1.4, 0), (0, 1.4), (0, -1.4))]
    m.box((0, -.079, .85), (.09, .012, .3), 'galv', b=.004); m.bolt((0, -.085, .96), (0, -1, 0), .006); m.lathe([(.046, 6.1), (.055, 6.12), (.055, 6.2), (.03, 6.24), (.004, 6.26)], (0, 0, 0), 'galv', 14)
    for s in (-1, 1):
        m.rod([(0, 0, 5.75), (0, s * .5, 6.05), (0, s * 1.15, 6.12)], .024, 'galv', 12, fillet=.3); m.rod([(0, 0, 5.4), (0, s * .5, 5.98)], .01, 'galv', 8)
        R = rotx(s * .06); y = s * 1.4; c = V(0, y, 6.13); m.box(c, (.24, .5, .05), 'plastic_g', b=.02, R=R); m.box(c - (0, 0, .03), (.2, .36, .018), 'flood', b=.006, R=R); [m.box(c + (x, 0, .034), (.006, .32, .026), 'plastic_g', b=0, R=R) for x in np.linspace(-.085, .085, 9)]; m.cyl((0, y - s * .33, 6.12), (0, y - s * .22, 6.125), .034, 'plastic_g', 14, b=.004)
    m.box((0, -.09, 2.6), (.34, .012, .34), 'alu', b=.003); m.sign((0, -.098, 2.6), .31, .31, RECT['notrack']); return m
def highmast():
    m = MB('highmast'); H = 20; m.box((0, 0, .15), (1.6, 1.6, .3), 'conc', b=.04, n=2); m.cyl((0, 0, .3), (0, 0, .33), .42, 'galv', 24, b=.004); [m.bolt((.34 * C(a), .34 * S(a), .33), (0, 0, 1), .02, h=.07) for a in np.arange(12) * PI / 6]
    a = np.arange(16) * PI / 8; m.loft([np.stack([np.cos(a) * r, np.sin(a) * r, np.full(16, z)], 1) for z, r in [(.33 + (H - .33) * t, .26 - .165 * t) for t in np.linspace(0, 1, 15)]], 'galv'); [m.lathe([(r + .001, z), (r + .008, z + .01), (r + .008, z + .04), (r + .001, z + .05)], (0, 0, 0), 'galv', 16) for z, r in ((7, .205), (13.6, .152))]
    m.box((0, -.26, 1.1), (.22, .05, .8), 'galv', b=.01); m.sign((0, -.2865, 1.25), .18, .09, RECT['panel']); [m.cyl((.09, -.29, z), (.09, -.3, z), .012, 'chrome', 10) for z in (.85, 1.35)]
    m.rod([(.95 * C(t), .95 * S(t), H - .4) for t in np.linspace(0, 2 * PI, 33)[:-1]], .04, 'galv', 10, closed=True); [m.bar((.12 * C(t), .12 * S(t), H - .35), (.95 * C(t), .95 * S(t), H - .4), .05, .07, 'galv') for t in np.arange(4) * PI / 2]; m.lathe([(.16, H - .05), (.2, H), (.18, H + .12), (.05, H + .2)], (0, 0, 0), 'galv', 20)
    for k in range(10):
        t = k * PI / 5; R = rotz(t) @ roty(.62); c = V(1.14 * C(t), 1.14 * S(t), H - .52); m.box(c, (.1, .52, .4), 'plastic_g', b=.02, R=R); m.box(c + R @ V(.052, 0, 0), (.012, .46, .34), 'flood', b=.004, R=R); [m.box(c + R @ V(-.065, y, 0), (.05, .01, .34), 'plastic_g', b=0, R=R) for y in np.linspace(-.2, .2, 9)]; m.rod([c + R @ V(0, -.27, 0), V(1.0 * C(t), 1.0 * S(t), H - .36), c + R @ V(0, .27, 0)], .012, 'galv', 8)
    m.rod([(0, 0, H + .2), (0, 0, H + 1.1)], .012, 'galv', 8); m.ball((.2, 0, H + .3), .06, 'ledr', 12); m.rod([(0, 0, H + .18), (.2, 0, H + .24)], .01, 'galv', 8); return m
def fan_ceiling():
    m = MB('fan_ceiling'); m.lathe([(.055, 0), (.052, -.03), (.02, -.075), (.014, -.08)], (0, 0, 0), 'cream', 20); m.cyl((0, 0, -.05), (0, 0, -.62), .012, 'cream', 12); m.lathe([(.016, -.55), (.03, -.565), (.055, -.62), (.056, -.63)], (0, 0, 0), 'cream', 20)
    b = MB('fan_ceiling_blades'); b.lathe([(.03, .04), (.07, .036), (.108, .02), (.115, .004), (.115, -.02), (.108, -.034), (.095, -.05), (.05, -.062), (.004, -.066)], (0, 0, 0), 'cream', 36); b.lathe([(.116, -.004), (.119, -.006), (.119, -.012), (.116, -.014)], (0, 0, 0), 'brass', 36)
    for k in range(3):
        R = rotz(k * 2 * PI / 3); b.at(M=R); b.sweep([(-.028, -.003), (.028, -.003), (.028, .003), (-.028, .003)], (.09, 0, -.03), (.22, 0, -.028), 'cream', n=3, s1=(1.9, 1)); [b.bolt((x, y, -.032), (0, 0, -1), .005) for x, y in ((.2, .022), (.2, -.022), (.225, 0))]
        Rr = []
        for x in np.linspace(.17, .7, 11):
            t = (x - .17) / .53; w = .062 + .012 * S(t * PI); tw = -.2 + .06 * t; e = (.35 if t == 1 else .8 if t == 0 else 1); Q = [(-w * e, -.0014), (0, .004), (w * e, -.0014), (w * e, .0004), (0, .006), (-w * e, .0004)]; Rr.append([(x, a * C(tw) - q * S(tw), a * S(tw) + q * C(tw) - .026) for a, q in Q])
        b.loft(Rr, 'cream')
    b.at(); m.subs = [(b, (0, 0, -.66))]; return m
def housing(m, w, h, t, z, mt='plastic_k', b=.012, bezel=.03):
    """Double-sided display case centred at z with a raised bezel on both faces."""
    m.box((0, 0, z), (w, t, h), mt, b=b, n=2)
    for s in (-1, 1):
        y = s * (t / 2 + .004)
        for p, q in (((0, h / 2 - bezel / 2), (w - .004, bezel)), ((0, -h / 2 + bezel / 2), (w - .004, bezel)), ((w / 2 - bezel / 2, 0), (bezel, h - .004)), ((-w / 2 + bezel / 2, 0), (bezel, h - .004))): m.box((p[0], y, z + p[1]), (q[0], .016, q[1]), mt, b=.004)
        [m.bolt((a * (w / 2 - bezel / 2), y + s * .008, z + c * (h / 2 - bezel / 2)), (0, s, 0), .005) for a in (-1, 1) for c in (-1, 1)]
def hang(m, xs, z0, z1, r=.012): 
    for x in xs: m.cyl((x, 0, z0), (x, 0, z1), r, 'galv', 10); m.box((x, 0, z1 - .006), (.1, .1, .012), 'galv', b=.003); [m.bolt((x + a, 0, z1 - .012), (0, 0, -1), .006) for a in (-.033, .033)]; m.cyl((x, 0, z0), (x, 0, z0 + .03), r * 1.9, 'galv', 6)
def clock_digital():
    m = MB('clock_digital'); housing(m, .86, .34, .13, -.62); m.screen((0, -.0665, -.62), .79, .27, 'screen'); m.screen((0, .0665, -.62), .79, .27, 'screen', PI, '_b'); hang(m, (-.3, .3), -.45, 0); m.rod([(.3, .02, -.03), (.33, .03, -.2), (.26, .02, -.36), (.24, 0, -.45)], .004, 'cable', 6); return m
def cib_board():
    m = MB('cib_board'); housing(m, .98, .28, .12, -.5, bezel=.026); m.screen((0, -.0615, -.5), .92, .222, 'screen'); m.screen((0, .0615, -.5), .92, .222, 'screen', PI, '_b'); hang(m, (-.35, .35), -.36, 0); m.rod([(-.35, .02, -.03), (-.31, .03, -.2), (-.37, .02, -.36)], .004, 'cable', 6); return m
def train_board():
    m = MB('train_board'); z = -1.05; housing(m, 2.7, 1.02, .2, z, 'plastic_k', .016, .05); m.screen((0, -.1025, z), 2.58, .9, 'screen'); m.screen((0, .1025, z), 2.58, .9, 'screen', PI, '_b')
    m.sweep(ibeam(.1, .1, .008, .006), (-1.45, 0, z + .6), (1.45, 0, z + .6), 'frame', n=4); [m.sweep(octo(.07, .07, .008), (x, 0, z + .62), (x, 0, 0), 'frame', up=(1, 0, 0), n=2) for x in (-1.0, 1.0)]; [m.box((x, 0, -.008), (.22, .22, .016), 'frame', b=.003) for x in (-1., 1.)]; [m.bolt((x + a * .075, b * .075, -.016), (0, 0, -1), .01) for x in (-1., 1.) for a in (-1, 1) for b in (-1, 1)]
    m.rod([(-1.0, 0, -.12), (1.0, 0, z + .66)], .008, 'galv', 6); m.rod([(1.0, 0, -.12), (-1.0, 0, z + .66)], .008, 'galv', 6)
    for x in (-.8, 0, .8): [m.box((x, 0, z + .515 + .012), (.3, .14, .012), 'plastic_k', b=.003)]; [m.box((x + k * .028, 0, z + .537), (.012, .12, .01), 'dark', b=0) for k in range(-4, 5)]
    return m
def name_board():
    m = MB('name_board'); W_, H_, z = 3.0, 1.6, 1.95                                                  # 3.0 x 1.6 m face, black frame, two posts, concrete feet
    m.box((0, 0, z), (W_ + .04, .05, H_ + .04), 'yel', b=0, n=8); m.screen((0, -.0265, z), W_, H_, 'face_y'); m.screen((0, .0265, z), W_, H_, 'face_y', PI, '_b')
    for s in (-1, 1): m.sweep(octo(.07, .1, .01), (-W_/2 - .07, 0, z + s * (H_/2 + .035)), (W_/2 + .07, 0, z + s * (H_/2 + .035)), 'blk', n=8, up=(0, 1, 0), end=.006); m.sweep(octo(.07, .1, .01), (s * (W_/2 + .035), 0, z - H_/2), (s * (W_/2 + .035), 0, z + H_/2), 'blk', n=5, up=(0, 1, 0))
    for x in (-1.1, 1.1):
        m.sweep(octo(.11, .11, .012), (x, .0, .3), (x, .0, z - H_/2 - .06), 'blk', up=(1, 0, 0), n=2); m.sweep(chan(.05, .1, .006, .012), (x - .02, .055, .3), (x - .02, .055, z + H_/2 + .1), 'blk', up=(0, 1, 0), n=5); m.box((x, 0, .13), (.42, .42, .34), 'conc', b=.035, n=2); m.box((x, 0, .306), (.26, .26, .014), 'blk', b=.003); [m.bolt((x + a * .095, b * .095, .313), (0, 0, 1), .011, h=.03) for a in (-1, 1) for b in (-1, 1)]
        for zz in (z - .62, z + .62): m.box((x, .06, zz), (.17, .02, .06), 'blk', b=.004); [m.bolt((x + a * .065, .07, zz), (0, 1, 0), .009) for a in (-1, 1)]
        m.rod([(x, .05, z - .5), (x, .75, .06)], .02, 'blk', 10); m.box((x, .78, .05), (.24, .24, .14), 'conc', b=.02)
    for x in (-.75, .75): m.rod([(x, 0, z + H_/2 + .06), (x, 0, z + H_/2 + .2), (x, -.42, z + H_/2 + .26)], .012, 'blk', 8, fillet=.08); m.box((x, -.45, z + H_/2 + .25), (.5, .1, .05), 'white', b=.012); m.box((x, -.45, z + H_/2 + .222), (.44, .06, .014), 'tube', b=.004)
    return m
def name_board_f4():
    m = MB('name_board_f4'); s = .6; c = V(0, 0, 2.0); R = roty(PI / 4); m.box(c, (s + .02, .03, s + .02), 'alu', b=.006, R=R); u0, v0, u1, v1 = RECT['f4']
    for sg, yw in ((-1, 0), (1, PI)):
        Rz = rotz(yw); q = [c + Rz @ (R @ V(a * s / 2, 0, b * s / 2) + V(0, -.0165, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.quad(*q, 'sign', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        m.box(c + Rz @ V(0, -.022, 0), (.74, .01, .14), 'blue', b=.002)
    m.screen((0, -.0285, 2.0), .72, .12, 'face_b'); m.screen((0, .0285, 2.0), .72, .12, 'face_b', PI, '_b'); m.cyl((0, .0, 0), (0, .0, 1.6), .03, 'ss', 16); m.cyl((0, 0, 0), (0, 0, .015), .09, 'ss', 20, b=.003); [m.bolt((.062 * C(a), .062 * S(a), .015), (0, 0, 1), .007) for a in (.8, 2.4, 3.9, 5.5)]; return m
def name_board_lit():
    m = MB('name_board_lit'); z = -.55; w, h = 1.8, .42; m.sweep([(-.06, -h/2 - .02), (.06, -h/2 - .02), (.075, -h/2), (.075, h/2), (.06, h/2 + .02), (-.06, h/2 + .02), (-.075, h/2), (-.075, -h/2)], (-w/2 - .02, 0, z), (w/2 + .02, 0, z), 'alu', n=6); [m.box((s * (w/2 + .03), 0, z), (.03, .17, h + .06), 'plastic_k', b=.01) for s in (-1, 1)]; m.screen((0, -.0765, z), w, h, 'face_y'); m.screen((0, .0765, z), w, h, 'face_y', PI, '_b'); hang(m, (-.65, .65), z + h/2 + .02, 0, .01); return m
def trolley():
    m = MB('trolley'); L, w, z = 2.2, 1.05, .62
    [m.box((-L/2 + .1 + k * (L - .2) / 9, 0, z), (.2, w, .032), 'wood', b=.005, n=4) for k in range(10)]; [m.sweep(chan(.045, .09, .006, .008), (-L/2, s * (w/2 - .02), z - .062), (L/2, s * (w/2 - .02), z - .062), 'blue', n=4) for s in (-1, 1)]; [m.bar((x, -w/2 + .02, z - .06), (x, w/2 - .02, z - .06), .05, .08, 'blue') for x in (-1.0, -.4, .4, 1.0)]
    for e in (-1, 1): x = e * L/2; m.rod([(x, -w/2 + .05, z), (x + e * .03, -w/2 + .05, z + .52), (x + e * .03, w/2 - .05, z + .52), (x, w/2 - .05, z)], .021, 'blue', 12, fillet=.12); [m.rod([(x + e * .015, y, z), (x + e * .03, y, z + .52)], .011, 'blue', 8) for y in (-.25, 0, .25)]; m.rod([(x + e * .02, -w/2 + .05, z + .28), (x + e * .02, w/2 - .05, z + .28)], .011, 'blue', 8)
    def wheel(c, r, ax=(0, 1, 0)):
        c = np.asarray(c, float); ax = np.asarray(ax, float); m.lathe([(r - .03, -.026), (r - .006, -.024), (r, -.014), (r, .014), (r - .006, .024), (r - .03, .026)], c, 'rubber', 36, ax, caps=False); m.lathe([(r - .055, -.02), (r - .03, -.028), (r - .028, -.0), (r - .03, .028), (r - .055, .02), (r - .055, -.02)], c, 'galv', 36, ax, caps=False); m.lathe([(.028, -.05), (.036, -.045), (.036, .045), (.028, .05)], c, 'cast', 16, ax); a, b = frame(ax); [m.rod([c + (a * C(t) + b * S(t)) * .03, c + (a * C(t) + b * S(t)) * (r - .05)], .009, 'galv', 6) for t in np.arange(10) * PI / 5]
    for s in (-1, 1): wheel((-.72, s * .44, .255), .255); 
    m.cyl((-.72, -.5, .255), (-.72, .5, .255), .018, 'cast', 12); [m.bar((-.72, s * .36, .255), (-.72, s * .36, z - .1), .06, .02, 'blue', up=(0, 1, 0)) for s in (-1, 1)]; [m.bar((-.72 + d, s * .36, z - .1), (-.72, s * .36, .27), .03, .014, 'blue', up=(0, 1, 0)) for s in (-1, 1) for d in (-.3, .3)]
    m.cyl((.72, 0, .5), (.72, 0, .54), .2, 'cast', 28, b=.005); [wheel((.72, s * .34, .19), .19) for s in (-1, 1)]; m.cyl((.72, -.4, .19), (.72, .4, .19), .017, 'cast', 12); [m.bar((.72, s * .24, .19), (.72, s * .16, .5), .06, .016, 'blue', up=(0, 1, 0)) for s in (-1, 1)]
    m.rod([(.8, 0, .4), (1.2, 0, .3), (1.75, 0, .16), (1.86, 0, .13)], .017, 'blue', 10, fillet=.1); m.rod([(1.86, -.17, .13), (1.86, .17, .13)], .017, 'blue', 10); m.box((0, -w/2 - .003, z - .062), (.5, .004, .07), 'cream', b=0); return m
def suitcase(m, c, size, mt, R=None, hard=True):
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; w, d, h = size; m.at(c, R)
    n = 40; cs = []                                                                                    # rounded shell with ribs
    for t in np.arange(n) / n * 2 * PI: k = 5.; x = abs(C(t)) ** (2 / k) * np.sign(C(t)); y = abs(S(t)) ** (2 / k) * np.sign(S(t)); cs.append((x * w / 2, y * d / 2))
    cs = np.array(cs); Rr = []
    for z, s in ((.0, .86), (.012, .95), (.035, 1), *[(q, 1) for q in np.linspace(.06, h - .06, 7)], (h - .035, 1), (h - .012, .95), (h, .86)): Rr.append(np.c_[cs * s, np.full(n, z + .045)])
    m.loft(Rr, mt)
    if hard: [m.box((x, s * (d / 2 - .001), h / 2 + .045), (.014, .012, h * .78), mt, b=.004, n=4) for x in np.linspace(-w * .34, w * .34, 6) for s in (-1, 1)]
    m.rod([np.r_[p * 1.004, h / 2 + .045] if False else V(w / 2 * 1.003 * np.sign(C(t)) * abs(C(t)) ** .4, .0 + d * .0 + d / 2 * 1.003 * np.sign(S(t)) * abs(S(t)) ** .4, h + .02) for t in np.arange(40) / 40 * 2 * PI], .004, 'plastic_k', 6, closed=True)
    for a in (-1, 1): m.cyl((a * w * .38, -d * .3, .025), (a * w * .38 + .02, -d * .3, .025), .025, 'plastic_k', 14); m.cyl((a * w * .38, d * .3, .025), (a * w * .38 + .02, d * .3, .025), .025, 'plastic_k', 14); m.rod([(a * w * .2, d * .36, h + .04), (a * w * .2, d * .36, h + .32)], .008, 'chrome', 8)
    m.rod([(-w * .2, d * .36, h + .32), (w * .2, d * .36, h + .32)], .014, 'plastic_k', 10); m.rod([(-.09, 0, h + .042), (-.07, 0, h + .075), (.07, 0, h + .075), (.09, 0, h + .042)], .01, 'plastic_k', 8, fillet=.03); m.box((0, -d / 2 - .004, h * .8), (.07, .006, .03), 'chrome', b=.002); m.at()
def duffel(m, c, L, r, mt, yaw=0.):
    m.at(c, rotz(yaw)); n = 28; R = []
    for t in np.linspace(-1, 1, 19): k = (1 - abs(t) ** 6) ** .5 if abs(t) < 1 else .02; k = max(k, .3); th = np.arange(n) / n * 2 * PI; w = 1 + .03 * np.sin(th * 3 + t * 9) + .02 * np.sin(t * 23 + th); z = np.sin(th) * r * k * w; z = np.where(z < 0, z * .82, z); R.append(np.stack([np.full(n, t * L / 2), np.cos(th) * r * 1.08 * k * w, z + r * .82], 1))
    m.loft(R, mt); [m.rod([(x, r * 1.1 * C(t), r * .82 + r * 1.03 * S(t)) for t in np.linspace(.2, PI - .2, 11)], .009, 'plastic_k', 6) for x in (-L * .2, L * .2)]
    for s in (-1, 1): m.rod([(-L * .2, s * r * .9, r * 1.3), (-L * .13, s * r * .45, r * 2.12), (L * .13, s * r * .45, r * 2.12), (L * .2, s * r * .9, r * 1.3)], .009, 'plastic_k', 8, fillet=.08)
    m.rod([(-L * .4, 0, r * 1.82 * .98), (L * .4, 0, r * 1.82 * .98)], .006, 'chrome', 6); m.at()
def trunk(m, c, size, mt, yaw=0.):
    w, d, h = size; m.at(c, rotz(yaw)); m.box((0, 0, h * .4), (w, d, h * .8), mt, b=.008, n=3); m.box((0, 0, h * .9), (w + .012, d + .012, h * .2), mt, b=.012, n=3); [m.box((a * w / 2, b * d / 2, h / 2), (.05, .05, h), 'galv', b=.008) for a in (-1, 1) for b in (-1, 1)]; m.rod([(-w / 2, -d / 2 - .006, h * .8), (w / 2, -d / 2 - .006, h * .8)], .006, 'galv', 6)
    for x in (-w * .3, w * .3): m.box((x, -d / 2 - .01, h * .78), (.05, .012, .11), 'galv', b=.003); m.rod([(x, -d/2 - .018, h * .72), (x - .012, -d/2 - .026, h * .69), (x + .012, -d/2 - .026, h * .69), (x, -d/2 - .018, h * .72)], .003, 'brass', 5)
    m.box((0, -d/2 - .012, h * .74), (.045, .018, .05), 'brass', b=.005); [m.rod([(s * (w/2 + .005), -.07, h * .5), (s * (w/2 + .035), -.05, h * .46), (s * (w/2 + .035), .05, h * .46), (s * (w/2 + .005), .07, h * .5)], .006, 'galv', 7, fillet=.02) for s in (-1, 1)]; m.at()
def bedroll(m, c, L, r, mt, yaw=0.):
    m.at(c, rotz(yaw)); pts = [((r - .012 * a) * C(a), (r - .012 * a) * S(a)) for a in np.linspace(0, 2 * PI * 2.2, 50)]
    for k in range(3): a = 2 * PI * k / 3
    m.lathe([(r * .5, -L/2), (r * .93, -L/2 + .008), (r, -L/2 + .03), (r * 1.01, -L * .25), (r * .93, -L * .2), (r * 1.01, -L * .14), (r * 1.02, 0), (r * 1.01, L * .14), (r * .93, L * .2), (r * 1.01, L * .25), (r, L/2 - .03), (r * .93, L/2 - .008), (r * .5, L/2)], (0, 0, r), mt, 28, (1, 0, 0)); [m.rod([(s * L * .2, r * .955 * C(t), r + r * .955 * S(t)) for t in np.arange(20) / 20 * 2 * PI], .007, 'rope', 6, closed=True) for s in (-1, 1)]
    [m.rod([(s * (L/2 + .002), rr * C(t) * .16 * 6 * r, r + rr * S(t) * .16 * 6 * r) for t, rr in zip(np.linspace(0, 6 * PI, 60), np.linspace(.12, .92, 60))], .005, 'cloth_w', 5) for s in (-1, 1)]; m.at()
def luggage_pile():
    m = MB('luggage_pile'); trunk(m, (0, .12, 0), (.82, .5, .36), 'red', .08); trunk(m, (.04, .14, .366), (.66, .42, .28), 'green', -.12); suitcase(m, (-.68, .05, 0), (.42, .26, .62), 'plastic_r', rotz(.2)); suitcase(m, (.74, .12, 0), (.46, .28, .7), 'plastic_o', rotz(-.25)); bedroll(m, (.05, .12, .65), .62, .125, 'cloth_k', .15); duffel(m, (-.12, -.42, 0), .66, .15, 'vinyl_b', .12); duffel(m, (.62, -.4, 0), .5, .13, 'cloth_r', -.35)
    m.at((-.66, -.36, 0), rotz(.4)); [m.loft([[(x * (.17 - .02 * abs(2 * z - .9)), y * (.09 + .02 * C(z * 6)), z * .42) for x, y in [(np.sign(C(t)) * abs(C(t)) ** .5, np.sign(S(t)) * abs(S(t)) ** .5) for t in np.arange(24) / 24 * 2 * PI]] for z in np.linspace(0, 1, 9)], 'cloth_b')]; m.rod([(-.1, .05, .42), (-.06, .02, .56), (.06, .02, .56), (.1, .05, .42)], .01, 'vinyl_m', 8, fillet=.05); m.box((0, -.1, .16), (.2, .05, .18), 'cloth_b', b=.02); m.at(); return m
def sack(m, c, w, d, h, yaw, seed):
    r = random.Random(seed); m.at(c, rotz(yaw)); n = 32; R = []; ph = [r.uniform(0, 6) for _ in range(5)]
    for t in np.linspace(0, 1, 15): e = min(1, (1 - abs(2 * t - 1) ** 5.) ** .4 + .32 if t in (0, 1) else (1 - abs(2 * t - 1) ** 5.) ** .4); th = np.arange(n) / n * 2 * PI; k = .42; x = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** k; y = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** k; b = 1 + .05 * np.sin(3 * th + ph[0] + 4 * t) + .035 * np.sin(5 * th + ph[1] - 7 * t); R.append(np.stack([x * w / 2 * e * b, y * d / 2 * e * b, t * h + .012 * np.sin(th * 2 + ph[2])], 1))
    R = np.array(R); u0, v0, u1, v1 = RECT['gunny']; v = R.reshape(-1, 3); f = []; uv = []; 
    for i in range(14):
        for j in range(n): kx = (j + 1) % n; f.append((i * n + j, i * n + kx, (i + 1) * n + kx, (i + 1) * n + j)); uv.append([(u0 + (u1 - u0) * (a / n), v0 + (v1 - v0) * b / 14) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))])
    f += [tuple(range(n))[::-1], tuple(14 * n + j for j in range(n))]; uv += [[(u0 + (u1 - u0) * (.5 + .4 * C(2 * PI * j / n)), v0 + (v1 - v0) * (.5 + .4 * S(2 * PI * j / n))) for j in range(n)]] * 2; m.add(v, f, 'sign', uv)
    [m.rod([R[i][j] * (1.012, 1.012, 1) for j in range(n)], .006, 'rope', 6, closed=True) for i in (4, 10)]
    for x in (-w * .24, w * .2): m.rod([(x, y * d / 2 * 1.03, z) for y, z in ((-1, .06), (-1, h * .5), (-.98, h - .02), (-.6, h + .014), (.6, h + .014), (.98, h - .02), (1, h * .5), (1, .06))], .006, 'rope', 6)
    m.sign((w * .02, -d / 2 * 1.05 - .004, h * .55), .22, .11, RECT['label']); m.at()
def carton(m, c, s, yaw, k='carton'):
    w, d, h = s; m.at(c, rotz(yaw)); m.box((0, 0, h / 2), (w, d, h), 'sign_c', b=.004)
    for y in (0, PI): R = rotz(y); p = R @ V(0, -d / 2 - .0008, h / 2); m.sign(p, w - .01, h - .01, RECT[k], yaw=y); p = rotz(y + PI / 2) @ V(0, -w / 2 - .0008, h / 2); m.sign(p, d - .01, h - .01, RECT['fragile'], yaw=y + PI / 2)
    m.box((0, 0, h + .0008), (w, .055, .001), 'tape', b=0); [m.box((0, a * (d / 2 + .0012), h - .035), (.055, .001, .07), 'tape', b=0) for a in ()]; m.at()
def parcel():
    m = MB('parcel'); [m.box((x, 0, .05), (.09, .98, .07), 'wood', b=.004) for x in (-.52, 0, .52)]; [m.box((0, -.44 + k * .125, .1), (1.2, .1, .022), 'wood', b=.003, n=3) for k in range(8)]
    sack(m, (-.3, -.2, .112), .62, .48, .42, .05, 1); sack(m, (-.28, .27, .112), .6, .42, .44, -.06, 2); carton(m, (.34, -.2, .112), (.5, .42, .4), .06); carton(m, (.33, .24, .112), (.46, .4, .34), -.08); carton(m, (.36, -.16, .514), (.38, .32, .28), -.2); sack(m, (-.24, .02, .55), .66, .46, .34, .35, 3); m.box((.33, .26, .462), (.44, .3, .02), 'wood', b=.003); return m
def cctv():
    m = MB('cctv'); m.box((0, -.012, 0), (.12, .024, .12), 'plastic_w', b=.006); m.rod([(0, -.02, 0), (0, -.16, 0), (0, -.2, -.06)], .016, 'plastic_w', 12, fillet=.05); [m.bolt((a * .042, -.024, b * .042), (0, -1, 0), .005) for a in (-1, 1) for b in (-1, 1)]; R = rotz(.0) @ rotx(.28); m.at((0, -.24, -.1), R); m.sweep([(.05 * C(t) * (1.0), .045 * S(t)) for t in np.arange(20) / 20 * 2 * PI], (0, .12, 0), (0, -.12, 0), 'plastic_w', n=2, end=.008); m.box((0, -.03, .052), (.112, .29, .008), 'plastic_w', b=.003); m.cyl((0, -.118, 0), (0, -.123, 0), .038, 'plastic_k', 24); m.cyl((0, -.122, 0), (0, -.13, 0), .017, 'lens', 20); [m.cyl((.027 * C(a), -.122, .027 * S(a)), (.027 * C(a), -.1255, .027 * S(a)), .004, 'ledr', 8) for a in np.arange(8) * PI / 4]; m.at(); m.rod([(0, -.12, -.1), (.04, -.06, -.13), (.03, -.01, -.05)], .004, 'cable', 6); m.box((0, -.03, -.24), (.22, .01, .11), 'plastic_w', b=.002); m.sign((0, -.0362, -.24), .21, .1, RECT['cctv']); return m
def speaker():
    m = MB('speaker')
    for s in (-1, 1): m.box((s * .13, -.1, -.02), (.2, .16, .3), 'plastic_w', b=.018, n=2); m.box((s * .13, -.183, -.02), (.17, .01, .26), 'plastic_g', b=.004); [m.box((s * .13, -.19, -.14 + k * .0165), (.155, .006, .006), 'plastic_k', b=0) for k in range(15)]
    m.box((0, -.012, 0), (.12, .024, .2), 'galv', b=.004); [m.bar((0, -.02, z), (0, -.1, z), .03, .006, 'galv') for z in (-.06, .06)]; [m.bolt((a * .04, -.024, b * .07), (0, -1, 0), .006) for a in (-1, 1) for b in (-1, 1)]; m.rod([(.1, -.03, .12), (.03, -.03, .2), (.0, -.01, .3)], .004, 'cable', 6); return m
def hangsign(name, key, w=2.0, h=.5, lit=True):
    m = MB(name); z = -.6; m.sweep([(-.055, -h/2 - .018), (.055, -h/2 - .018), (.07, -h/2), (.07, h/2), (.055, h/2 + .018), (-.055, h/2 + .018), (-.07, h/2), (-.07, -h/2)], (-w/2 - .015, 0, z), (w/2 + .015, 0, z), 'alu', n=6); [m.box((s * (w/2 + .022), 0, z), (.026, .16, h + .055), 'plastic_k', b=.009) for s in (-1, 1)]; m.sign((0, -.0718, z), w, h, RECT[key], 'sign_lit'); m.sign((0, .0718, z), w, h, RECT[key], 'sign_lit', yaw=PI); hang(m, (-w * .36, w * .36), z + h/2 + .018, 0, .01); return m
def ad_panel():
    m = MB('ad_panel'); z = 1.28; m.box((0, 0, .06), (1.1, .42, .12), 'conc', b=.02); m.box((0, 0, z), (.98, .16, 1.46), 'plastic_k', b=.025, n=3); [m.bar((x, 0, .12), (x, 0, .58), .07, .1, 'ss', up=(0, 1, 0)) for x in (-.36, .36)]
    for y, k in ((0, 'ad_bank'), (PI, 'ad_biscuit')): m.sign(rotz(y) @ V(0, -.082, z), .88, 1.32, RECT[k], 'sign_lit', yaw=y)
    return m
def fire_buckets():
    m = MB('fire_buckets'); [m.rod([(s * .72, 0, 0), (s * .72, 0, 1.32)], .02, 'red', 12) for s in (-1, 1)]; m.rod([(-.72, 0, 1.3), (.72, 0, 1.3)], .02, 'red', 12); [m.cyl((s * .72, 0, 0), (s * .72, 0, .012), .07, 'red', 16, b=.002) for s in (-1, 1)]; [m.rod([(s * .72, -.22, .02), (s * .72, 0, .3), (s * .72, .22, .02)], .012, 'red', 8) for s in (-1, 1)]
    m.box((0, .0, 1.47), (1.46, .02, .3), 'red', b=.004); m.sign((0, -.0112, 1.47), 1.24, .25, RECT['fire'])
    for k in range(4):
        x = -.51 + k * .34; z = .78; m.lathe([(.085, 0), (.09, .006), (.133, .24), (.139, .25), (.143, .258), (.139, .264), (.131, .258), (.127, .235), (.118, .2), (.02, .205)], (x, 0, z), 'red', 28); m.lathe([(.119, .2), (.09, .212), (.03, .222), (.002, .224)], (x, 0, z), 'sand', 20); m.rod([(x - .137, 0, z + .235), (x - .125, 0, z + .37), (x - .05, 0, z + .465), (x, 0, z + .485), (x + .05, 0, z + .465), (x + .125, 0, z + .37), (x + .137, 0, z + .235)], .0045, 'galv', 8, fillet=.05); m.rod([(x, 0, 1.3), (x, .03, 1.265), (x, .02, 1.245), (x, 0, 1.25 + .012)], .006, 'galv', 7); [m.cyl((x + s * .134, -.0, z + .235), (x + s * .146, 0, z + .235), .013, 'galv', 10) for s in (-1, 1)]
        T0 = np.linspace(-.5, .5, 7); u0, v0, u1, v1 = RECT['firetag']; r = lambda q: .0905 + (.133 - .0905) * (q - .006) / .234 + .0015; [m.quad(*[(x + r(q) * S(t), -r(q) * C(t), z + q) for t, q in ((T0[i], .08), (T0[i + 1], .08), (T0[i + 1], .18), (T0[i], .18))], 'sign', [(u0 + (u1 - u0) * a, b) for a, b in ((i / 6, v0), ((i + 1) / 6, v0), ((i + 1) / 6, v1), (i / 6, v1))]) for i in range(6)]
    return m
def weighing_machine():
    """The old platform 'your weight and fortune' machine: enamelled cabinet, spinning disc behind glass, coin slot, fairy lights."""
    m = MB('weighing_machine'); m.box((0, -.1, .06), (.62, .84, .12), 'red', b=.02, n=2); m.box((0, -.22, .128), (.46, .46, .02), 'rubber', b=.006); [m.box((0, -.4 + k * .045, .14), (.42, .016, .008), 'rubber', b=.002) for k in range(9)]; m.box((0, .16, .66), (.44, .26, 1.1), 'red', b=.03, n=4); [m.box((s * .2, .025, .66), (.018, .012, .96), 'chrome', b=.003, n=3) for s in (-1, 1)]
    m.box((0, .16, 1.22), (.5, .3, .05), 'chrome', b=.012); c = V(0, .13, 1.52); m.cyl(c + (0, .11, 0), c - (0, .1, 0), .3, 'red', 48, b=.018); m.lathe([(.255, .1), (.262, .118), (.282, .122), (.3, .112), (.302, .095)], c, 'chrome', 48, (0, -1, 0), caps=False); n = 40; u0, v0, u1, v1 = RECT['disc']; q = [c + (.258 * C(t), -.104, .258 * S(t)) for t in np.arange(n) / n * 2 * PI]; m.add(q, [tuple(range(n))], 'sign_lit', [[(u0 + (u1 - u0) * (.5 + .5 * C(t)), v0 + (v1 - v0) * (.5 + .5 * S(t))) for t in np.arange(n) / n * 2 * PI]])
    m.cyl(c - (0, .114, 0), c - (0, .117, 0), .262, 'glass', 40); [m.ball(c + (.281 * C(t), -.124, .281 * S(t)), .011, 'ledr' if k % 2 else 'warm', 8) for k, t in enumerate(np.arange(24) / 24 * 2 * PI)]
    m.box((0, .02, 1.0), (.32, .02, .22), 'cream', b=.006); m.sign((0, .0088, 1.0), .3, .2, RECT['weigh']); m.box((.1, .02, .8), (.09, .02, .12), 'chrome', b=.005); m.box((.1, .008, .815), (.004, .006, .035), 'dark', b=0); m.box((-.07, .02, .74), (.13, .03, .1), 'chrome', b=.006); m.box((-.07, .003, .735), (.1, .006, .055), 'dark', b=0); [m.box((0, .028, .3 + k * .03), (.24, .006, .01), 'chrome', b=0) for k in range(6)]; m.rod([(.2, .3, .1), (.3, .36, .02), (.6, .4, .012)], .006, 'cable', 7, fillet=.05); return m
FURN = [fire_buckets, weighing_machine, bench_steel, bench_granite, water_tap, bin_pair, lamp_post, highmast, fan_ceiling, clock_digital, cib_board, train_board, name_board, name_board_f4, name_board_lit, trolley, luggage_pile, parcel, cctv, speaker, lambda: hangsign('foot_over_sign', 'fob'), lambda: hangsign('exit_sign', 'exit'), ad_panel]
