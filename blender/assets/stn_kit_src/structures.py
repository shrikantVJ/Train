"""Platforms, walls, roofs, foot-over-bridge. x along the platform, y=0 edge, z=0 top. Owner: stnkit."""
from mb import *; from signs import RECT
rnd = random.Random(7)
def platform(name, edge=True, depth=10., ramp=False):
    m = MB(name); y0 = 0.
    if edge:
        # coping stones: 1.2 m granite slabs with softened, slightly uneven arrises, overhanging the face by 75 mm
        for i in range(10):
            x0 = -5.996 + i * 1.2; dz = rnd.uniform(-.003, .001) if 0 < i < 9 else 0; oy = rnd.uniform(-.004, .003); R = []; chip = [0.] * 25
            for _ in range(3):                                                                          # chips and foot-worn dips along the front arris
                c, a, w = rnd.uniform(1, 23), rnd.uniform(.004, .016), rnd.uniform(.5, 1.6); chip = [v + a * math.exp(-((k - c) / w) ** 2) for k, v in enumerate(chip)]
            for k in range(25):
                t = k / 24; e = .008 if k in (0, 24) else 0; b = .011 + chip[k] + rnd.uniform(0, .002); x = x0 + 1.192 * t; Y = lambda y: y + oy; P = [(.02 + e, -.1), (e, -.085), (e + chip[k] * .3, -b * 1.15), (b * .45 + e, -b * .35 - e * .3), (b * 1.2 + e, -e * .5), (.3, -e * .5 - .0012), (.59, -e * .5), (.596, -.012), (.596, -.1)]
                R.append([(x, Y(a), q + dz) for a, q in P])
            m.loft(R, 'granite')
        run = -5.99
        while run < 5.98:                                                                               # painted edge line, scuffed through in places
            L = min(rnd.choice((.3, .45, .6, .6, .9)), 5.99 - run); n = max(1, int(L / .15)); w = [(.048 + rnd.uniform(-.004, .004), .142 + rnd.uniform(-.004, .004)) for _ in range(n + 1)]
            for k in range(n): a, b = run + L * k / n, run + L * (k + 1) / n; m.quad((a, w[k][0], .0022), (b, w[k + 1][0], .0022), (b, w[k + 1][1], .0022), (a, w[k][1], .0022), 'yel')
            run += L + (rnd.uniform(.004, .05) if rnd.random() < .5 else 0)
        for i in range(20): m.quad((-6 + i * .6, .6, 0), (-5.4 + i * .6, .6, 0), (-5.4 + i * .6, .9, 0), (-6 + i * .6, .9, 0), 'granite_dk')
        for i in range(20): m.quad((-6 + i * .6, .9, .003), (-5.4 + i * .6, .9, .003), (-5.4 + i * .6, 1.2, .003), (-6 + i * .6, 1.2, .003), 'tactile')
        for i in range(10): m.quad((-6 + i * 1.2, .5, -.012), (-4.8 + i * 1.2, .5, -.012), (-4.8 + i * 1.2, .62, -.012), (-6 + i * 1.2, .62, -.012), 'conc_w')   # mortar bed behind the stones
        m.box((0, .3, -.06), (12, .5, .06), 'conc_w', b=0, n=10)
        # face wall below the coping, with pilasters, weep pipes, a cable duct and patched repairs
        m.box((0, .245, -.68), (12, .32, 1.16), 'conc_w', b=0, n=16); m.grid(lambda u, v: (-6 + 12 * u, .075 + .006 * math.sin(u * 40) * math.sin(v * 7) * (0 < u < 1), -1.25 + 1.145 * v), 32, 7, 'conc_w')
        for x in (-4.5, -1.5, 1.5, 4.5):
            m.box((x, .068, -.68), (.3, .05, 1.14), 'conc_w', b=.012)
            m.cyl((x + .75, .02, -.62), (x + .75, .2, -.62), .042, 'plastic_g', 12); m.cyl((x + .75, .018, -.62), (x + .75, .03, -.62), .034, 'dark', 12)
        m.rod([(-6, .045, -.3), (6, .045, -.3)], .022, 'cable_o', 8); m.rod([(-6, .05, -.36), (6, .05, -.36)], .016, 'cable', 8)
        for k in range(12): m.box((-5.5 + k, .05, -.33), (.03, .03, .15), 'galv', b=.003)
        y0 = 1.2
    n = int(round((9.6 - y0) / .6)); drain = edge or True
    for i in range(20):
        for j in range(n):
            x, y = -6 + i * .6, y0 + j * .6; e = i in (0, 19); t = [0 if e else rnd.uniform(-.0007, .0007) for _ in range(4)]; m.quad((x, y, t[0]), (x + .6, y, t[1]), (x + .6, y + .6, t[2]), (x, y + .6, t[3]), 'tile')
    # drain channel with a cast grating, then a granite margin
    for i in range(20): x = -6 + i * .6; m.quad((x, 9.6, 0), (x + .6, 9.6, 0), (x + .6, 9.7, 0), (x, 9.7, 0), 'granite_dk'); m.quad((x, 9.9, 0), (x + .6, 9.9, 0), (x + .6, 10, 0), (x, 10, 0), 'granite_dk')
    m.quad((-6, 9.7, -.04), (6, 9.7, -.04), (6, 9.9, -.04), (-6, 9.9, -.04), 'dark')
    for y in (9.706, 9.8, 9.894): m.box((0, y, -.008), (12, .012, .016), 'cast', b=.002)
    for i in range(200): x = -5.981 + i * .06; m.quad((x, 9.71, -.003), (x + .022, 9.71, -.003), (x + .022, 9.89, -.003), (x, 9.89, -.003), 'cast'); m.quad((x, 9.71, -.022), (x, 9.71, -.003), (x, 9.89, -.003), (x, 9.89, -.022), 'cast')
    # inspection cover, worn flush with the floor
    m.box((2.1, 6.3, -.004), (.57, .57, .016), 'cast', b=.004)
    for a in (-.18, .18): m.box((2.1 + a, 6.3, .0045), (.09, .02, .004), 'dark', b=0)
    for a in range(7):
        for b in range(7): m.box((1.86 + a * .08, 6.06 + b * .08, .005), (.035, .012, .005), 'cast', b=0, R=rotz(.78 if (a + b) % 2 else -.78))
    m.grid(lambda u, v: (-6 + 12 * u, .39 + (9.61) * v if edge else 10 * v, -1.26), 1, 1, 'conc', True)
    if ramp:
        m.box((5.9, 5, -.68), (.2, 9.98, 1.1), 'conc_w', b=.01, n=10)
        for i in range(8): m.box((-5.6 + i * 1.5, 1.05, .004), (.9, .05, .008), 'yel', b=0)
        def warp(v): v = v.copy(); top = np.clip((v[:, 2] + 1.26) / 1.26, 0, 1); v[:, 2] = np.where(v[:, 2] > -1.2, v[:, 2] - (v[:, 0] + 6) / 12 * .74 * top, v[:, 2]); return v
        m.warp = warp
    return m
def wall():
    m = MB('wall_12'); H = 2.4                                                                       # front face y=0, body behind it
    for x in np.arange(-6, 6, 3.): 
        m.box((x + 1.5, .145, 1.53), (3, .2, 1.24), 'plaster', b=0, n=5); [m.grid(lambda u, v, q=q: (x + 3 * u, q[2] , q[0] + (q[1] - q[0]) * v), 12, 7, q[3]) for q in ((.952, 2.138, .015, 'plaster'), (.182, .898, -.02, 'granite'))]; m.box((x + 1.5, .11, .45), (3, .24, .92), 'granite', b=.0, n=5); m.box((x + 1.5, .105, .925), (3, .27, .05), 'granite_dk', b=.008, n=3)
        m.box((x + 1.5, .085, .09), (3, .24, .18), 'granite_dk', b=.0, n=5); m.box((x + 1.5, .11, 2.185), (3, .212, .09), 'plaster_m', b=0, n=5)
    for x in (-6, -3, 0, 3, 6):
        w = .19 if abs(x) == 6 else .38; xx = x - math.copysign(.095, x) if abs(x) == 6 else x; m.box((xx, .1, 1.2), (w, .3, 2.4), 'plaster', b=.008, n=8); m.box((xx, .09, .46), (w + .016, .33, .92), 'granite', b=.006, n=3)
    m.box((0, .1, 2.44), (12, .38, .09), 'conc', b=.015, n=14)
    m.box((0, .1, 2.27), (12, .33, .05), 'plaster', b=.008, n=14)
    for i, k in enumerate(('ad_tea', 'ad_bank', 'ad_biscuit', 'ad_tour')):
        x = -4.5 + i * 3; w, h = .72, 1.08
        for a, b in (((-w/2 - .03, 0), (.06, h + .12)), ((w/2 + .03, 0), (.06, h + .12)), ((0, h/2 + .03), (w, .06)), ((0, -h/2 - .03), (w, .06))): m.box((x + a[0], -.012, 1.55 + a[1]), (b[0], .05, b[1]), 'alu', b=.006)
        m.sign((x, -.008, 1.55), w, h, RECT[k]); [m.bolt((x + a * (w/2 + .03), -.037, 1.55 + b * (h/2 + .03)), (0, -1, 0), .006) for a in (-1, 1) for b in (-1, 1)]
    # conduit, switch box, no-crossing notice
    m.rod([(-6, -.03, 2.12), (6, -.03, 2.12)], .013, 'plastic_g', 8); [m.box((-5.5 + k * 1.0, -.025, 2.12), (.03, .03, .05), 'plastic_g', b=.003) for k in range(12)]
    m.rod([(3.62, -.03, 2.12), (3.62, -.03, 1.72)], .013, 'plastic_g', 8); m.box((3.62, -.05, 1.6), (.26, .12, .32), 'white', b=.012); m.box((3.62, -.115, 1.6), (.22, .012, .27), 'white', b=.004); m.box((3.71, -.125, 1.6), (.018, .02, .05), 'chrome', b=.004); m.sign((3.60, -.1225, 1.62), .14, .07, RECT['panel'])
    m.box((-3.0, -.062, 1.72), (.33, .02, .33), 'alu', b=.004); m.sign((-3.0, -.074, 1.72), .3, .3, RECT['notrack'])
    for x in np.arange(-5.8, 6, .4): m.cyl((x, .1, 2.48), (x, .1, 2.86), .009, 'galv', 6)
    for z in (2.6, 2.72, 2.84): m.rod([(-6, .1, z), (6, .1, z)], .0035, 'galv', 5)
    return m
def arcz(y, y0=-.35, y1=10., e=4.55, c=6.0): t = (y - y0) / (y1 - y0) * 2 - 1; return e + (c - e) * (1 - t * t)
def led(m, x, y, z, along='x', L=1.2):
    a = V(1, 0, 0) if along == 'x' else V(0, 1, 0); p = V(x, y, z); s = (L, .1, .045) if along == 'x' else (.1, L, .045); t = (L - .06, .062, .03) if along == 'x' else (.062, L - .06, .03)
    m.box(p, s, 'white', b=.01); m.box(p - (0, 0, .032), t, 'tube', b=.012, n=2); [m.box(p + a * k * (L / 2 - .015) - (0, 0, .02), (.03 if along == 'x' else .11, .11 if along == 'x' else .03, .055), 'plastic_g', b=.005) for k in (-1, 1)]
def ribs(m, z, y0, y1, ny, x0, x1, mt, under=False, pitch=.25, h=.032):
    n = int(round((x1 - x0) / pitch)); P = []
    for i in range(n): b = x0 + i * pitch; P += [(b, 0), (b + pitch * .52, 0), (b + pitch * .64, h), (b + pitch * .88, h)]
    P.append((x1, 0)); ys = np.linspace(y0, y1, ny + 1); v = [(x, y, z(y) + (h_ if not under else h_)) for y in ys for x, h_ in P]; k = len(P); f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(ny) for i in range(k - 1)]; m.add(v, [q[::-1] for q in f] if under else f, mt)
def peb_frame(m, x):
    for y in (2.4, 8.4):
        m.box((x, y, .16), (.62, .62, .32), 'conc', b=.03, n=2); m.box((x, y, .335), (.46, .5, .025), 'frame', b=.004)
        for a in (-1, 1):
            for b in (-1, 1): m.bolt((x + a * .17, y + b * .19, .348), (0, 0, 1), .016, h=.05)
            m.box((x + a * .055, y, .44), (.1, .012, .2), 'frame', b=.002)
        zt = arcz(y) - .52; pr = np.array(ibeam(1, 1, .05, .04)) 
        def col(z0, z1, mt, g=0., n=3):
            R = []
            for t in np.linspace(z0, z1, n + 1): d = .28 + (.42 - .28) * (t - .35) / (zt - .35) + g; w = .22 + g; Q = np.array(ibeam(w, d, .014 + g, .009 + g)); R.append(np.stack([x + Q[:, 0], y + Q[:, 1], np.full(len(Q), t)], 1))
            m.loft(R, mt)
        col(.34, zt, 'frame', n=6); col(.42, 1.35, 'maroon', .004); col(.98, 1.14, 'yel', .007, 1)
        m.box((x, y, zt), (.24, .47, .02), 'frame', b=.003)
        for a in (-1, 1):
            for b in (-1, 1): m.bolt((x + a * .075, y + b * .16, zt - .012), (0, 0, -1), .012, h=.02)
    ys = np.linspace(-.3, 9.96, 25); R = []
    for y in ys:
        dc = min(abs(y - 2.4), abs(y - 8.4)); d = max(.2, .5 - .3 * min(1, dc / 2.4)); dz = (arcz(y + .05) - arcz(y - .05)) / .1; nrm = unit((0, -dz, 1)); Q = np.array(ibeam(.2, d, .013, .009)); c = V(x, y, arcz(y) - .1) - nrm * d / 2; R.append(c + Q[:, :1] * V(1, 0, 0) + Q[:, 1:] * nrm)
    m.loft(R, 'frame')
    for y in (2.2, 2.6, 8.2, 8.6): m.box((x, y, arcz(y) - .33), (.19, .012, .42), 'frame', b=.002)
    dzc = 5.4; m.box((x, dzc, arcz(dzc) - .22), (.24, .03, .36), 'frame', b=.003)                         # bolted splice at the crown
    for a in (-1, 1):
        for b in (-.12, 0, .12): m.bolt((x + a * .06, dzc - .016, arcz(dzc) - .22 + b), (0, -1, 0), .011, h=.022); m.bolt((x + a * .06, dzc + .016, arcz(dzc) - .22 + b), (0, 1, 0), .011, h=.022)
LED_PEB = [(x, y) for x in (-4.5, -1.5, 1.5, 4.5) for y in (1.5, 5.4, 9.0)]
def roof_peb():
    m = MB('roof_peb_12'); [peb_frame(m, x) for x in (-3., 3.)]
    for y in np.linspace(-.2, 9.85, 10):                                                               # Z purlins with cleats and sag rods
        dz = (arcz(y + .05) - arcz(y - .05)) / .1; nrm = unit((0, -dz, 1)); m.sweep(chan(.055, .15), (-6, y, arcz(y) - .02), (6, y, arcz(y) - .02), 'galv', up=nrm, n=8)
        for x in (-3, 3): m.box((x, y - .02, arcz(y) - .06), (.12, .008, .14), 'frame', b=.002); m.bolt((x - .03, y - .026, arcz(y) - .04), (0, -1, 0), .008)
    for x in (-1.0, 1.0, -5.0, 5.0): m.rod([(x, y, arcz(y) - .03) for y in np.linspace(-.2, 9.85, 19)], .007, 'galv', 6)
    for a, b in ((-3, 3),):                                                                          # wind bracing
        for y0, y1 in ((2.4, 5.4), (5.4, 8.4)): m.rod([(a, y0, arcz(y0) - .2), (b, y1, arcz(y1) - .2)], .011, 'galv', 8); m.rod([(b, y0, arcz(y0) - .2), (a, y1, arcz(y1) - .2)], .011, 'galv', 8)
    Z = lambda y: arcz(y) + .06
    for a, b in ((-6, -.5), (.5, 6)): ribs(m, Z, -.42, 10., 14, a, b, 'sheet_t'); ribs(m, lambda y: Z(y) - .012, -.42, 10., 14, a, b, 'sheet_u', True)
    ribs(m, lambda y: Z(y) + .004, -.42, 10., 14, -.5, .5, 'poly')
    for x in np.arange(-5.75, 6, 1.0):                                                               # roofing screws along purlins, seen from the bridge
        for y in np.linspace(-.2, 9.85, 10)[::3]: m.cyl((x, y, Z(y)), (x, y, Z(y) + .01), .011, 'bolt', 6)
    # fascia + gutters, downpipes along the frames
    for y, s in ((-.47, -1), (9.97, 1)):
        z = Z(-.42) - .06; P = [(-.09, .07), (-.09, -.07), (.09, -.07), (.09, .1), (.084, .1), (.084, -.063), (-.084, -.063), (-.084, .07)]
        if s < 0: m.sweep(P, (-6, y, z), (6, y, z), 'white', n=12); m.box((0, y - .1, z + .02), (12, .012, .3), 'blue', b=0, n=12); [m.box((x, y, z - .08), (.03, .22, .012), 'galv', b=.002) for x in np.arange(-5.5, 6, 1.)]
        else: m.sweep([(-.1, .06), (-.1, -.1), (0.03, -.1), (.03, -.093), (-.093, -.093), (-.093, .06)], (-6, y, z), (6, y, z), 'white', n=12)
    for x in (-3, 3):
        x += .19; g = Z(-.42) - .14; m.rod([(x, -.46, g), (x, -.46, g - .12), (x, .3, arcz(.3) - .55), (x, 1.9, arcz(1.9) - .72), (x, 2.4, arcz(2.4) - 1.0), (x, 2.4, .1)], .048, 'plastic_g', 12, fillet=.16); [m.box((x - .04, 2.4, z), (.13, .12, .03), 'galv', b=.003) for z in (.9, 2.0, 3.1)]
        m.rod([(x - .02, 8.4, .1), (x - .02, 8.4, 4.2)], .014, 'plastic_g', 8); m.box((x + .02, 8.4, 1.55), (.1, .2, .28), 'white', b=.01)
    # cable tray: ladder with rungs and a loose bundle
    y, z = 3.6, arcz(3.6) - .56; [m.box((0, y + s * .15, z), (12, .012, .06), 'galv', b=0, n=8) for s in (-1, 1)]; [m.box((-5.9 + k * .3, y, z - .02), (.022, .3, .012), 'galv', b=0) for k in range(40)]
    for k, (c, r) in enumerate((('cable', .016), ('cable_o', .013), ('cable', .011), ('cable_b', .014), ('cable', .009))): m.rod([(x, y - .09 + k * .042 + .012 * math.sin(x * 1.9 + k * 2) * (abs(x) < 5.9), z + .002 + r) for x in np.linspace(-6, 6, 25)], r, c, 7)
    for x in (-4.5, -1.5, 1.5, 4.5): [m.rod([(x, y + s * .16, z - .03), (x, y + s * .16, arcz(y) - .1)], .005, 'galv', 6) for s in (-1, 1)]; m.box((x, y, z - .035), (.03, .36, .016), 'galv', b=.002)
    for x, y in LED_PEB:
        h = min(arcz(y) - .5, 4.75); led(m, x, y, h); [m.rod([(x + a, y, h + .02), (x + a, y, arcz(y) - .06)], .004, 'galv', 6) for a in (-.45, .45)]; m.rod([(x + .1, y, h + .02), (x + .1, y + (.12 if y < 3.6 else -.12), arcz(y) - .1)], .005, 'cable', 6)
    m.anchor('a_fan_0', (0, 3.9, arcz(3.9) - .12)); m.anchor('a_fan_1', (0, 7.0, arcz(7.) - .12)); m.anchor('a_sign', (-6, 4.6, 4.7), math.pi / 2); m.anchor('a_clock', (6, 4.6, 4.7), math.pi / 2); m.anchor('a_cib', (0, 1.6, 4.45), math.pi / 2); m.anchor('a_speaker', (-3, 2.17, 3.5)); m.anchor('a_cctv', (3, 2.17, 3.7))
    return m
LED_SH = [(x, y) for x in (-1.5, 1.5) for y in (3.1, 6.9)]
def roof_shelter():
    m = MB('roof_shelter_6'); Z = lambda y: 3.55 + abs(y - 5) * .2; m.box((0, 5, .2), (.6, .6, .4), 'conc', b=.035, n=2); m.box((0, 5, .41), (.42, .42, .02), 'frame', b=.004); [m.bolt((a * .15, 5 + b * .15, .42), (0, 0, 1), .015, h=.045) for a in (-1, 1) for b in (-1, 1)]
    P = np.array(octo(.26, .26, .03)); m.sweep(P, (0, 5, .4), (0, 5, 3.3), 'frame', n=8, up=(0, 1, 0)); m.sweep(P * 1.03, (0, 5, .44), (0, 5, 1.3), 'maroon', n=3, up=(0, 1, 0)); m.sweep(P * 1.05, (0, 5, 1.0), (0, 5, 1.14), 'yel', up=(0, 1, 0))
    for x in (-2.4, 0, 2.4):
        for s in (-1, 1): m.sweep(ibeam(.13, .24, .01, .008), (x, 5 + s * .05, Z(5) - .16), (x, 5 + s * 3.1, Z(8.1) - .12), 'frame', n=5, s1=(1, .5))
    m.sweep(ibeam(.16, .3, .012, .009), (-3, 5, 3.32), (3, 5, 3.32), 'frame', n=6)
    for s in (-1, 1): m.sweep(octo(.09, .09, .012), (0, 5 + s * .1, 2.5), (0, 5 + s * 1.5, Z(6.5) - .2), 'frame', n=2); m.sweep(octo(.09, .09, .012), (s * .1, 5, 2.5), (s * 1.6, 5, 3.18), 'frame', n=2); m.box((0, 5 + s * .15, 2.52), (.2, .05, .26), 'frame', b=.005)
    for y in (2.0, 3.0, 4.1, 5.9, 7.0, 8.0): m.sweep(chan(.05, .1), (-3, y, Z(y) - .0), (3, y, Z(y)), 'galv', n=5)
    for y0, y1 in ((1.8, 5.0), (5.0, 8.2)): T = lambda y: Z(y) + .06; ribs(m, T, y0, y1, 7, -3, 3, 'sheet_t'); ribs(m, lambda y: T(y) - .012, y0, y1, 7, -3, 3, 'sheet_u', True)
    m.sweep([(-.13, .1), (-.09, -.05), (.09, -.05), (.13, .1), (.12, .1), (.083, -.042), (-.083, -.042), (-.12, .1)], (-3, 5, Z(5) + .09), (3, 5, Z(5) + .09), 'white', n=6); [m.box((0, y, T(y) - .02), (6, .014, .17), 'blue', b=0, n=8) for y in (1.79, 8.21)]
    m.rod([(.17, 5.1, 3.5), (.17, 5.1, .1)], .04, 'plastic_g', 10); [m.box((.13, 5.08, z), (.1, .11, .025), 'galv', b=.003) for z in (1.5, 2.6)]
    for x, y in LED_SH: led(m, x, y, Z(y) - .17); [m.rod([(x + a, y, Z(y) - .16), (x + a, y, Z(y))], .004, 'galv', 6) for a in (-.4, .4)]
    m.rod([(-3, 4.8, 3.5), (3, 4.8, 3.5)], .014, 'plastic_g', 8); m.anchor('a_sign', (2.9, 5, 3.15), math.pi / 2); m.anchor('a_speaker', (-.15, 5, 2.9), math.pi / 2); return m
LED_HER = [(x, y) for x in (-4.5, -1.5, 1.5, 4.5) for y in (2.6, 7.4)]
def cast_col(m, x, y, H):
    m.box((x, y, .09), (.52, .52, .18), 'granite', b=.02); m.lathe([(.21, .18), (.21, .24), (.185, .27), (.185, .34), (.155, .38), (.15, .62), (.165, .65), (.165, .69), (.125, .74), (.118, .8)], (x, y, 0), 'green', 24)
    n = 48; R = []
    for z in np.linspace(.8, H - .42, 8): th = np.arange(n) / n * 2 * math.pi; r = (.112 - .022 * (z - .8) / (H - 1.2)) * (1 - .09 * (np.arange(n) % 4 == 0)); R.append(np.stack([x + np.cos(th) * r, y + np.sin(th) * r, np.full(n, z)], 1))
    m.loft(R, 'green'); m.lathe([(.12, 1.55), (.135, 1.57), (.135, 1.62), (.12, 1.64)], (x, y, 0), 'cream', 24); h = H - .42; m.lathe([(.1, h), (.122, h + .02), (.122, h + .05), (.1, h + .07), (.1, h + .12), (.12, h + .2), (.165, h + .27), (.18, h + .31), (.16, h + .33)], (x, y, 0), 'cream', 24)
    for k in range(8): a = k * math.pi / 4; m.ball((x + .125 * math.cos(a), y + .125 * math.sin(a), h + .2), .032, 'cream', 8, (1, 1, 2.0))
    m.box((x, y, H - .045), (.36, .36, .09), 'green', b=.015)
def scroll(m, c, u, L, H):
    """Quarter-circle cast spandrel with rings and a ball drop; u = unit direction away from the column."""
    c = np.asarray(c, float); u = unit(u); zz = V(0, 0, 1); q = lambda a, b: c + u * a + zz * b
    A = [q(L - L * math.cos(t), -H + H * math.sin(t)) for t in np.linspace(0, math.pi / 2, 11)]
    for i in range(10): m.bar(A[i], A[i + 1], .035, .05, 'green', up=np.cross(u, zz), b=.006)
    m.bar(q(0, -.02), q(L, -.02), .04, .05, 'green', b=.006)
    for a, b, r in ((.2, -.21, .165), (.475, -.115, .09), (.63, -.08, .052), (.1, -.5, .085), (.055, -.665, .045)): 
        a *= L / .9; m.rod([q(a + r * math.cos(t), b + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], .012, 'green', 6, closed=True)
        if r > .15: m.rod([q(a + (r - .016 - .011 * t) * math.cos(t), b + (r - .016 - .011 * t) * math.sin(t)) for t in np.linspace(0, 10.5, 22)], .0085, 'cream', 5); 
def roof_heritage():
    m = MB('roof_heritage_12'); H = 3.7; Z = lambda y: 5.55 - abs(y - 5) * .28; cols = [(x, y) for x in (-3, 3) for y in (2.6, 7.4)]
    for x, y in cols:
        cast_col(m, x, y, H); [scroll(m, (x + s * .11, y, H - .02), (s, 0, 0), .9, .85) for s in (-1, 1)]; [scroll(m, (x, y + s * .11, H - .02), (0, s, 0), .9, .85) for s in (-1, 1)]
    for y in (2.6, 7.4):                                                                                # riveted lattice girders
        for z in (H + .03, H + .47): [m.sweep(np.array(angle(.07)) * (s, 1 if z < H + .2 else -1), (-6, y + s * .006, z), (6, y + s * .006, z), 'green', n=12) for s in (-1, 1)]
        for k in range(24): x = -6 + k * .5; m.bar((x, y - .014, H + .04), (x + .5, y - .014, H + .46), .045, .008, 'green', up=(0, 1, 0), b=0); m.bar((x + .5, y + .014, H + .04), (x, y + .014, H + .46), .045, .008, 'green', up=(0, 1, 0), b=0); [m.ball((x + dx, y - .024, zz), .0095, 'green', 6) for dx, zz in ((.04, H + .06), (.46, H + .44), (.25, H + .25))]
    for x in (-3, 3):                                                                                   # trusses with tie rods
        for s in (-1, 1): m.sweep(ibeam(.09, .12, .009, .008), (x, 5, Z(5) - .12), (x, 5 + s * 5, Z(10) - .12), 'green', n=5); m.rod([(x, 5 + s * 2.4, H + .5), (x, 5, H + .62)], .012, 'green', 8); m.bar((x, 5 + s * 1.2, H + .56), (x, 5 + s * 1.2, Z(6.2) - .16), .05, .05, 'green', b=.005); m.rod([(x, 5 + s * 1.2, H + .57), (x, 5, Z(5) - .2)], .01, 'green', 8)
        m.rod([(x, 5, H + .62), (x, 5, Z(5) - .16)], .014, 'green', 8); m.lathe([(.05, -.03), (.055, 0), (.05, .03)], (x, 5, H + .62), 'cream', 12, (1, 0, 0))
    for y in (.1, 1.2, 2.3, 3.4, 4.5, 5.5, 6.6, 7.7, 8.8, 9.9): m.box((0, y, Z(y) - .02), (12, .06, .09), 'wood', b=.005, n=10)
    for y0, y1 in ((-.15, 5.), (5., 10.)): ribs(m, lambda y: Z(y) + .035, y0, y1, 5, -6, 6, 'sheet_t', pitch=.15, h=.022); ribs(m, lambda y: Z(y) + .027, y0, y1, 5, -6, 6, 'sheet_u', True, pitch=.15, h=.022)
    m.sweep([(-.2, -.05), (0, .01), (.2, -.05), (.2, -.04), (.06, .015), (0, .05), (-.06, .015), (-.2, -.04)], (-6, 5, Z(5) + .07), (6, 5, Z(5) + .07), 'sheet_t', n=8)
    # dagger-board valance on the platform edge
    z = Z(-.15) - .02; m.box((0, -.17, z - .03), (12, .03, .12), 'green', b=.0, n=12); w = .1
    for k in range(120):
        x = -5.95 + k * .1; L = .34 if k % 2 else .28; g = .044; pr = [(-g, 0), (-g, -L + .09), (-g * .45, -L + .06), (0, -L), (g * .45, -L + .06), (g, -L + .09), (g, 0)]; m.loft([[(x + a, y, z - .05 + b) for a, b in pr] for y in (-.178, -.158)], 'cream' if k % 2 else 'green')
    m.rod([(-6, 2.52, H + .52), (6, 2.52, H + .52)], .013, 'plastic_g', 8)
    for x, y in LED_HER:                                                                                # enamel shades on rods
        zt = H + .35; zb = zt - .62; m.rod([(x, y - .1, zt), (x, y - .1, zb)], .009, 'blk', 8); m.lathe([(.03, .1), (.035, .06), (.05, .045), (.1, .02), (.175, -.045), (.18, -.055), (.172, -.05), (.1, .008), (.05, .02)], (x, y - .1, zb), 'green', 24, caps=False); m.ball((x, y - .1, zb - .02), .042, 'warm', 14, (1, 1, 1.25))
    m.anchor('a_fan_0', (0, 5, H + .5)); m.anchor('a_sign', (-6, 5, H - .1), math.pi / 2); m.anchor('a_clock', (0, 2.6, H - .02)); return m
FZ = 6.4
def rail(m, pts, posts=True, h=1.1, side=(0, 1, 0)):
    P = [np.asarray(p, float) for p in pts]; [m.rod([p + (0, 0, z) for p in P], r, 'ss', 10) for z, r in ((h, .025), (h - .3, .016), (h - .55, .012), (h - .8, .012))]
    if posts:
        for a, b in zip(P[:-1], P[1:]):
            n = max(1, int(round(np.linalg.norm(b - a) / 1.2)))
            for k in range(n + 1): q = a + (b - a) * k / n; m.cyl(q, q + (0, 0, h), .021, 'ss', 10); m.cyl(q, q + (0, 0, .012), .045, 'ss', 12)
def fob_roof(m, x0, x1, w, z, n):
    A = np.linspace(-1, 1, 13); f = lambda t: (t * (w / 2 + .3), z + .55 * (1 - t * t))
    for off, mt, fl in ((0, 'sheet_t', False), (-.03, 'sheet_u', True)): m.grid(lambda u, v: (x0 + (x1 - x0) * u, f(2 * v - 1)[0], f(2 * v - 1)[1] + off + (.02 if int(round(u * n)) % 2 else 0)), n, 12, mt, fl)
    for s in (-1, 1): m.box(((x0 + x1) / 2, s * (w / 2 + .3), z - .03), (x1 - x0, .014, .16), 'blue', b=0, n=8)
    return f
def fob_span():
    m = MB('fob_span'); w = 3.6; T = FZ + 2.75; f = fob_roof(m, -6, 6, w, T, 72)
    m.box((0, 0, FZ - .1), (12, w - .1, .16), 'conc', b=0, n=10)
    for i in range(20):
        for j in range(6): x, y = -6 + i * .6, -1.8 + j * .6; m.quad((x, y, FZ), (x + .6, y, FZ), (x + .6, y + .6, FZ), (x, y + .6, FZ), 'tile')
    for x in np.arange(-6, 6.1, 1.5): m.sweep(ibeam(.14, .26, .012, .008), (x, -1.9, FZ - .32), (x, 1.9, FZ - .32), 'frame', n=3)
    for s in (-1, 1):
        y = s * 1.92; m.sweep(ibeam(.2, .42, .016, .01), (-6, y, FZ - .2), (6, y, FZ - .2), 'frame', n=10); m.sweep(ibeam(.18, .2, .014, .01), (-6, y, T - .05), (6, y, T - .05), 'frame', n=10)
        for k, x in enumerate(np.arange(-6, 6.1, 2.)):
            xx = np.clip(x, -5.95, 5.95); m.sweep(ibeam(.14, .14, .01, .008), (xx, y, FZ), (xx, y, T - .1), 'frame', up=(1, 0, 0), n=4); m.box((xx, y, FZ + .08), (.34, .012, .3), 'frame', b=.003); m.box((xx, y, T - .2), (.34, .012, .26), 'frame', b=.003); [m.bolt((xx + a, y + s * .008, z), (0, s, 0), .012) for a in (-.12, .12) for z in (FZ + .02, FZ + .14, T - .28, T - .14)]
            if k < 6: a, b = ((x, FZ + .06), (x + 2, T - .14)) if (k % 2 == 0) else ((x + 2, FZ + .06), (x, T - .14)); m.sweep(angle(.08), (a[0], y - s * .01, a[1]), (b[0], y - s * .01, b[1]), 'frame', up=(0, 1, 0), n=4)
        m.box((0, y - s * .1, FZ + .55), (11.98, .02, 1.0), 'blue', b=0, n=12); [m.box((x, y - s * .1, FZ + .55), (.05, .045, 1.02), 'white', b=.004) for x in np.arange(-5.97, 6.01, .995 * 2)]; m.rod([(-6, y - s * .13, FZ + 1.1), (6, y - s * .13, FZ + 1.1)], .026, 'ss', 10); m.rod([(-6, y - s * .16, FZ + .85), (6, y - s * .16, FZ + .85)], .018, 'ss', 10)
        for x in np.arange(-5.85, 6, .15): m.cyl((x, y - s * .1, FZ + 1.06), (x, y - s * .1, T - .12), .0055, 'galv', 5)
        for z in np.arange(FZ + 1.4, T - .1, .3): m.rod([(-6, y - s * .1, z), (6, y - s * .1, z)], .0045, 'galv', 5)
    for x in np.arange(-6, 6.1, 2.): xx = np.clip(x, -5.95, 5.95); m.rod([(xx, *f(t)) + V(0, 0, -.06) if False else V(xx, f(t)[0], f(t)[1] - .07) for t in np.linspace(-1, 1, 13)], .03, 'frame', 8)
    for x in (-4, 0, 4): led(m, x, 0, T + .3, 'x')
    m.rod([(-6, .12, T + .43), (6, .12, T + .43)], .012, 'plastic_g', 8); m.anchor('a_sign', (0, -2.05, FZ + .55)); return m
def fob_stairs():
    m = MB('fob_stairs'); w = 3.; r = FZ / 43; t = .3; y0 = w / 2; pts = []; x = 0.; z = 0.
    for k in range(43):
        z += r; L = t if k != 21 else 1.5; m.box((x + L / 2 + .012, 0, z - .025), (L + .024, w, .05), 'granite', b=.008, n=6); m.box((x + .008, 0, z - r / 2 - .025), (.016, w, r - .04), 'granite_dk', b=0, n=4); m.box((x + .045, 0, z + .0015), (.05, w - .1, .004), 'yel', b=0, n=4)
        if k == 21: pts = [(0, 0), (x, z - r), (x, z), (x + L, z)]; [m.quad((x + .1 + i * .6, -1.5 + j * .6, z + .001), (x + .1 + (i + 1) * .6, -1.5 + j * .6, z + .001), (x + .1 + (i + 1) * .6, -.9 + j * .6, z + .001), (x + .1 + i * .6, -.9 + j * .6, z + .001), 'tile') for i in range(2) for j in range(5)]; LX, LZ = x, z
        x += L
    X = x; A = [(.0, .0), (LX, LZ), (LX + 1.5, LZ), (X, FZ)]
    for s in (-1, 1):
        y = s * (y0 + .06); P = [V(a, y, b - .16) for a, b in A]; [m.sweep(octo(.1, .36, .01), p, q, 'frame', n=8, end=0) for p, q in zip(P[:-1], P[1:])]
        yy = s * (y0 - .1); up = [V(a + .15 * (i in (0,)), yy, b + (r if i in (0, 2) else 0)) for i, (a, b) in enumerate(A)]; up = [V(.15, yy, r), V(LX + .1, yy, LZ), V(LX + 1.4, yy, LZ), V(X - .1, yy, FZ)]; rail(m, up)
        m.rod([up[0] + (0, 0, 1.1), up[0] + (-.3, 0, 1.08), up[0] + (-.3, 0, -r)], .025, 'ss', 10, fillet=.12)
    up = [V(.3, 0, 2 * r), V(LX - .15, 0, LZ)]; m.rod([up[0] + (0, 0, .95), up[1] + (0, 0, .95)], .025, 'ss', 10); [m.cyl(up[0] + (up[1] - up[0]) * k / 4 - (0, 0, .03), up[0] + (up[1] - up[0]) * k / 4 + (0, 0, .95), .024, 'ss', 10) for k in range(5)]
    up = [V(LX + 1.8, 0, LZ + 2 * r), V(X - .3, 0, FZ - r)]; m.rod([up[0] + (0, 0, .95), up[1] + (0, 0, .95)], .025, 'ss', 10); [m.cyl(up[0] + (up[1] - up[0]) * k / 4 - (0, 0, .03), up[0] + (up[1] - up[0]) * k / 4 + (0, 0, .95), .024, 'ss', 10) for k in range(5)]
    for cx, cz in ((LX + .15, LZ), (LX + 1.35, LZ), (LX * .55, LZ * .55), (X - 2.6, FZ - 2.6 * r / t)):   # trestles
        for s in (-1, 1): m.sweep(ibeam(.2, .2, .013, .009), (cx, s * 1.62, .3), (cx, s * 1.62, cz + 2.55), 'frame', up=(1, 0, 0), n=6); m.box((cx, s * 1.62, .15), (.5, .5, .3), 'conc', b=.025); m.sweep(np.array(ibeam(.2, .2, .013, .009)) * 1.03, (cx, s * 1.62, .32), (cx, s * 1.62, min(1.3, cz)), 'maroon', up=(1, 0, 0), n=2) if cz > 1.5 else None
        m.sweep(ibeam(.12, .24, .012, .008), (cx, -1.62, cz - .42), (cx, 1.62, cz - .42), 'frame', n=3); m.sweep(ibeam(.12, .16, .012, .008), (cx, -1.62, cz + 2.55), (cx, 1.62, cz + 2.55), 'frame', n=3)
        if cz > 2.5: m.rod([(cx, -1.6, .5), (cx, 1.6, cz - .6)], .02, 'frame', 8); m.rod([(cx, 1.6, .5), (cx, -1.6, cz - .6)], .02, 'frame', 8)
    def zt(x): return np.interp(x, [0, LX, LX + 1.5, X], [2.65, LZ + 2.65, LZ + 2.65, FZ + 2.75])
    n = 90; f = lambda t: (t * 2., .4 * (1 - t * t))
    x0 = 1.6
    for off, mt, fl in ((0, 'sheet_t', False), (-.03, 'sheet_u', True)): m.grid(lambda u, v: (x0 + (X - x0) * u, f(2 * v - 1)[0], zt(x0 + (X - x0) * u) + f(2 * v - 1)[1] + off + (.02 if int(round(u * n)) % 2 else 0)), n, 10, mt, fl)
    for s in (-1, 1): Q = [x0, LX, LX + 1.5, X]; [m.bar((a, s * 1.75, zt(a) - .05), (b, s * 1.75, zt(b) - .05), .1, .12, 'frame', n=6) for a, b in zip(Q[:-1], Q[1:])]; [m.bar((a, s * 2., zt(a) - .02), (b, s * 2., zt(b) - .02), .014, .16, 'blue', n=6, b=0) for a, b in zip(Q[:-1], Q[1:])]
    for x in (3.2, 6.8, 10.2, 13.2): led(m, x, 0, zt(x) + .22, 'y')
    m.L = X; m.anchor('a_sign', (x0, 0, 2.55), math.pi / 2); m.lamps = [(x, zt(x)) for x in (3.2, 6.8, 10.2, 13.2)]; return m
def fob_tower():
    m = MB('fob_tower'); h = 2.25; T = FZ + 2.75
    for i in range(8):
        for j in range(8): a, b = -h + .05 + i * .55, -h + .05 + j * .55; m.quad((a, b, FZ), (a + .55, b, FZ), (a + .55, b + .55, FZ), (a, b + .55, FZ), 'tile')
    m.box((0, 0, FZ - .1), (4.5, 4.5, .17), 'conc', b=0, n=4)
    for s in (-1, 1): m.sweep(ibeam(.2, .42, .016, .01), (-h, s * 2.1, FZ - .39), (h, s * 2.1, FZ - .39), 'frame', n=4); m.sweep(ibeam(.2, .42, .016, .01), (s * 2.1, -h, FZ - .4), (s * 2.1, h, FZ - .4), 'frame', n=4); m.sweep(ibeam(.12, .24, .012, .008), (s * .7, -h, FZ - .3), (s * .7, h, FZ - .3), 'frame', n=4)
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = a * 2.05, b * 2.05; m.box((x, y, .2), (.7, .7, .4), 'conc', b=.03, n=2); m.box((x, y, .41), (.5, .5, .02), 'frame', b=.004); [m.bolt((x + p * .19, y + q * .19, .42), (0, 0, 1), .017, h=.05) for p in (-1, 1) for q in (-1, 1)]
            m.sweep(octo(.3, .3, .03), (x, y, .4), (x, y, T), 'frame', up=(1, 0, 0), n=10); m.sweep(octo(.312, .312, .03), (x, y, .44), (x, y, 1.35), 'maroon', up=(1, 0, 0), n=3); m.sweep(octo(.32, .32, .03), (x, y, 1.0), (x, y, 1.14), 'yel', up=(1, 0, 0))
        for z in (3.1,): m.sweep(ibeam(.14, .2, .012, .008), (a * 2.05, -2, z), (a * 2.05, 2, z), 'frame', n=3)
        m.rod([(a * 2.05, -2, 3.2), (a * 2.05, 2, FZ - .7)], .022, 'frame', 8); m.rod([(a * 2.05, 2, 3.2), (a * 2.05, -2, FZ - .7)], .022, 'frame', 8); m.rod([(-2, a * 2.05, 3.2), (2, a * 2.05, FZ - .7)], .022, 'frame', 8); m.rod([(2, a * 2.05, 3.2), (-2, a * 2.05, FZ - .7)], .022, 'frame', 8); m.sweep(ibeam(.14, .2, .012, .008), (-2, a * 2.05, 3.1), (2, a * 2.05, 3.1), 'frame', n=3)
        m.sweep(ibeam(.18, .2, .014, .01), (-2.2, a * 2.05, T), (2.2, a * 2.05, T), 'frame', n=4); m.sweep(ibeam(.18, .2, .014, .01), (a * 2.05, -2.2, T), (a * 2.05, 2.2, T), 'frame', n=4)
    f = fob_roof(m, -2.45, 2.45, 4.4, T + .14, 30); [m.box((s * 2.45, 0, T + .16), (.014, 4.9, .22), 'blue', b=0, n=6) for s in (-1, 1)]
    for s in (-1, 1): rail(m, [(1.82, s * 2.05, FZ), (2.05, s * 2.05, FZ)]) ; rail(m, [(2.05, s * 1.25, FZ), (2.05, s * 1.98, FZ)])
    led(m, 0, -.9, T + .3); led(m, 0, .9, T + .3)
    # lift shaft: steel cage, glass skin, car half visible, doors at both levels facing -X... the lobby side
    cx = 3.55; q = 1.15; top = T + .9
    for a in (-1, 1):
        for b in (-1, 1): m.sweep(octo(.16, .16, .014), (cx + a * q, b * q, 0), (cx + a * q, b * q, top), 'frame', up=(1, 0, 0), n=10)
    lv = [.12, 2.35, 4.35, FZ - .1, FZ + 2.35, top]
    for z in lv: [m.sweep(octo(.12, .14, .012), (cx - q, b * q, z), (cx + q, b * q, z), 'frame', n=2) for b in (-1, 1)]; [m.sweep(octo(.12, .14, .012), (cx + a * q, -q, z), (cx + a * q, q, z), 'frame', n=2) for a in (-1, 1)]
    for z0, z1 in zip(lv[:-1], lv[1:]):
        z = (z0 + z1) / 2; hh = z1 - z0 - .1; [m.box((cx, b * q, z), (2 * q - .16, .012, hh), 'glass', b=0) for b in (-1, 1)]; m.box((cx + q, 0, z), (.012, 2 * q - .16, hh), 'glass', b=0); [m.bar((cx, b * q, z0), (cx, b * q, z1), .05, .05, 'alu') for b in (-1, 1)]
        if z0 not in (.12, FZ - .1): m.box((cx - q, 0, z), (.02, 2 * q - .16, hh), 'blue', b=0, n=2)
    for zz in (.05, FZ): 
        for b in (-1, 1): m.box((cx - q, b * .245, zz + 1.05), (.03, .47, 2.05), 'ss', b=.006, n=3); m.box((cx - q, b * .82, zz + 1.1), (.03, .62, 2.2), 'white', b=.005, n=3)
        m.box((cx - q - .03, .72, zz + 1.1), (.02, .1, .22), 'ss', b=.004); m.cyl((cx - q - .04, .72, zz + 1.13), (cx - q - .048, .72, zz + 1.13), .018, 'ledr', 12); m.box((cx - q - .02, 0, zz + 2.2), (.03, .5, .12), 'plastic_k', b=.005); m.box((cx - q - .036, 0, zz + 2.2), (.004, .12, .07), 'ledr', b=0)
    m.box((cx, 0, FZ + 1.15), (1.7, 1.8, 2.2), 'ss', b=.02, n=3); [m.cyl((cx + a, .2, FZ + 2.2), (cx + a, .2, top), .008, 'cable', 6) for a in (-.1, 0, .1)]; [m.bar((cx, b * 1.02, .1), (cx, b * 1.02, top), .06, .09, 'galv', up=(1, 0, 0), n=6) for b in (-1, 1)]
    m.box((cx, 0, top + .14), (2.7, 2.7, .1), 'sheet_t', b=.02, n=3); m.quad((h, -.6, FZ), (cx - q, -.6, FZ), (cx - q, .6, FZ), (h, .6, FZ), 'granite'); m.box(((h + cx - q) / 2, 0, FZ - .06), (cx - q - h + .02, 1.2, .1), 'conc', b=0)
    m.box((cx, 0, .06), (2.5, 2.5, .12), 'granite', b=.012, n=4); m.anchor('a_sign', (-2.25, 0, 3.0), math.pi / 2); m.anchor('span_pos', (0, 2.25, 0), math.pi / 2); m.anchor('span_neg', (0, -2.25, 0), -math.pi / 2); m.anchor('stairs_top', (-2.25, 0, 0)); return m
def column_clad():
    m = MB('column_clad'); w = .62; m.box((0, 0, .06), (w + .1, w + .1, .12), 'granite_dk', b=.015, n=2)
    for z0, z1, mt, g in ((.12, .42, 'granite_dk', 0), (.42, .92, 'granite', 0), (.92, 1.42, 'granite', 0), (1.42, 1.92, 'granite', 0), (1.92, 2.42, 'granite', 0), (2.42, 2.92, 'granite', 0)): m.box((0, 0, (z0 + z1) / 2), (w, w, z1 - z0 - .006), mt, b=.006, n=2); m.box((0, 0, z1), (w - .012, w - .012, .012), 'dark', b=0)
    [m.box((a * w / 2, b * w / 2, 1.52), (.035, .035, 2.78), 'ss', b=.006, n=6) for a in (-1, 1) for b in (-1, 1)]; m.box((0, 0, 3.0), (w + .06, w + .06, .16), 'cream', b=.02, n=2); m.box((0, 0, 3.54), (w - .06, w - .06, .92), 'cream', b=.01, n=3)
    for k, y in (('ad_tea', 0), ('ad_tour', math.pi)): R = rotz(y); m.at(M=R); m.box((0, -w / 2 - .02, 1.62), (.5, .04, .72), 'alu', b=.008); m.sign((0, -w / 2 - .042, 1.62), .44, .66, RECT[k]); m.at()
    m.box((w / 2 + .012, 0, .35), (.016, .13, .08), 'plastic_w', b=.004); [m.cyl((w / 2 + .02, y, .35), (w / 2 + .0225, y, .35), .02, 'plastic_g', 12) for y in (-.032, .032)]
    m.sign((-w / 2 - .003, 0, 1.75), .34, .34, RECT['notrack'], yaw=-math.pi / 2); return m
