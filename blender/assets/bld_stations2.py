"""Second half of bld_stations (imported by bld_stations.py): modern, small and terminus buildings. Same frame rules."""
from lm_deccan_lib import *
import bld_stations as S1
from bld_stations import door, ac, pipe, tank, dish, fanc, bulkhead, pend, clock, column, parapet, baluster, canopy, slab, verandah_back, ends, cs, Wt, Et, cornice, WARM, COOL

def stn_villupuram(g):
    """1970s-80s Southern Railway modernism: RC frame, sun-breaker fins, jaali stair tower, flat portico on slanted columns"""
    b = B(44); cr, wh, mr, gy = g['cream'], g['white'], g['maroon'], g['grey']; L, D = 62, 13; h1, h2 = 4.4, 8.4
    def rng(LL, n, town):
        X = cs(LL, n); bw = LL / n; b.wall(LL, h2, [op_rect(x, -.05, bw - .42, h1 - .75) for x in X] + [op_rect(x, h1 + .85, bw - .9, 1.9) for x in X], .3, cr)
        for x in X:
            b.window(x, h1 + .85, bw - .9, 1.9, .18, g['frame'], g['winc'], 4, 2, .05); b.bx(x - bw / 2 + .3, x + bw / 2 - .3, -.62, .02, h1 + 2.75, h1 + 2.86, wh, .015); b.bx(x - bw / 2 + .3, x + bw / 2 - .3, -.10, .02, h1 + .74, h1 + .85, wh, .015)
            for k in range(6): xx = x - bw / 2 + .45 + (bw - .9) * k / 5; b.bx(xx - .035, xx + .035, -.60, 0, h1 + .85, h1 + 2.76, wh, .008, 99)
        for i in range(n + 1): x = min(max(-LL / 2 + bw * i, -LL / 2 + .21), LL / 2 - .21); b.bx(x - .21, x + .21, -.12, 0, 0, h2, wh, .02); b.bx(x - .24, x + .24, -.15, 0, 0, .9, mr, .02, 99)
        b.bx(-LL / 2, LL / 2, -1.5, 0, h1 - .16, h1, wh, .02); b.bx(-LL / 2, LL / 2, -1.5, -1.42, h1 - .34, h1 + .12, mr, .012); verandah_back(b, g, LL, h1 - .3, n, 3.0, cr, 'dwwd' if town else 'wdww', col=COOL, trim=mr, glass=g['winc'])
        for i in (1, 3, 4): 
            if i < n: ac(b, g, X[i] + .1, h1 + .22, -.0)
    for sx in (-1, 1):
        LW = 21; 
        with b.at(sx * (8 + LW / 2 + 2), 0, 0): rng(LW, 6, False)
        with b.at(sx * (8 + LW / 2 + 2), D, 0, rz=PI): rng(LW, 6, True)
        x0, x1 = sorted((sx * 10, sx * 31)); slab(b, wh, x0 - .5, x1 + .5, -.7, D + .7, h2 + .2, .2); b.bx(x0 - .5, x1 + .5, -.72, -.6, h2 - .12, h2 + .26, mr, .01); b.bx(x0 - .5, x1 + .5, D + .6, D + .72, h2 - .12, h2 + .26, mr, .01); parapet(b, cr, wh, x0, 0, x1, D, h2 + .2, .7, .15, 3.5)
        with b.at(sx * 10 + sx * LW / 2, 0, 0): ends(b, g, LW, D, h2, cr, wh, 3, ((1.1, 1.6), (h1 + .9, 1.7)), 1.5)
        with b.at(sx * 20.5, D, 0, rz=PI): pipe(b, g, 10.2, h2, -.12); pipe(b, g, -6.8, h2, -.12)
    # stair tower with jaali
    y0, y1 = -.5, D + 1.0; H = 12.6; b.bx(-10, -6.4, y0, y1, 0, H, mr, .03); b.bx(6.4, 10, y0, y1, 0, h2 + 1.2, mr, .03)
    for rz, yy in ((0, y0), (PI, y1)):
        with b.at(0, yy, 0, rz=rz):
            s = -1 if rz == 0 else 1
            for xx, top in ((s * 8.2, 11.6), (-s * 8.2, 8.6)):
                b.bx(xx - 1.15, xx + 1.15, -.08, 0, 1.5, top, wh, .02); b.bx(xx - 1.0, xx + 1.0, -.10, -.07, 1.65, top - .15, g['win'] if False else g['dframe'], 0)
                nz = int((top - 1.8) / .33)
                for i in range(6):
                    for j in range(nz):
                        cx, cz = xx - .84 + i * .336, 1.8 + (j + .5) * .33
                        for q in ((-.15, 0, .035, .30), (.15, 0, .035, .30), (0, .15, .30, .035)): b.bx(cx + q[0] - q[2] / 2, cx + q[0] + q[2] / 2, -.22, -.09, cz + q[1] - q[3] / 2, cz + q[1] + q[3] / 2, wh, 0, 99)
            b.wall(12.8, h2 + 1.2, [op_rect(0, -.05, 11.6, 3.9)] + [op_rect(x, 5.3, 1.7, 2.7) for x in cs(12, 6)], .4, cr)
            for x in cs(12, 6): b.window(x, 5.3, 1.7, 2.7, .1, g['frame'], g['winc'], 2, 4, .05); b.bx(x + .92, x + 1.08, -.5, 0, 4.9, 8.4, wh, .015)
            for k, x in enumerate((-4.4, -1.5, 1.5, 4.4)): b.bx(x - .2, x + .2, .1, .5, 0, 3.9, wh, .03)
            verandah_back(b, g, 12.8, 4.2, 4, 5.5, cr, 'wddw', col=COOL, trim=mr, glass=g['winc'])
            clock(b, g, 0, 8.95, .55, -.02) if False else None
    b.bx(-6.4, 6.4, y0, y1, h2 + 1.2, h2 + 1.45, wh, .02); clock(b, g, -8.2 + 0, 11.6, .01, y0) if False else None
    with b.at(0, y1, 0, rz=PI): clock(b, g, 8.2, 11.95 + .0, .5, -.02)
    # portico on the town side
    P0, P1 = y1, y1 + 7.0; b.prism([(P0, 4.5), (P1, 5.1), (P1, 5.55), (P0, 4.9)], -9, 9, wh, 'X'); b.prism([(P1, 5.02), (P1 + .1, 5.02), (P1 + .1, 5.75), (P1, 5.75)], -9.1, 9.1, mr, 'X')
    for x in (-7, -2.6, 2.6, 7):
        b.beam((x, P1 - 1.4, 0), (x - .7, P1 - 1.2, 5.05), .30, .24, wh, .03); b.beam((x, P1 - 1.4, 0), (x + .7, P1 - 1.2, 5.05), .30, .24, wh, .03); b.box((.8, .6, .5), (x, P1 - 1.4, .25), g['stone2'], .03, div=99)
    for x in (-6, -2, 2, 6): b.tubelight((x, P0 + 3.5, 4.70), g['tube'], g['frame'], 1.2, 'X', 260)
    b.bx(-9.5, 9.5, P0, P1 + .6, -.3, 0, g['stone2'], .02); b.lamp('SPOT', (0, P1 + 9, .4), 2200, (1, .86, .66), .3, (math.radians(110), 0, PI), spot=1.6)
    for x in (-6.2, 0, 6.2): b.beam((x, P1 - .4, 5.5), (x, P1 - .4, 6.1), .05, .05, g['dframe'])
    b.beam((-8.4, P1 - .4, 5.95), (8.4, P1 - .4, 5.95), .06, .06, g['dframe']); b.beam((-8.4, P1 - .4, 6.75), (8.4, P1 - .4, 6.75), .06, .06, g['dframe']); [b.beam((x, P1 - .4, 5.5), (x, P1 - .4, 6.8), .05, .05, g['dframe']) for x in np.linspace(-8.4, 8.4, 9)]; b.signs(P1 - .35, 5.80, 1.15, 17.4, [('விழுப்புரம் சந்திப்பு', 'ta', 1.), ('विलुप्पुरम जंक्शन', 'hi', .95), ('VILLUPURAM JUNCTION', 'latin', .82)], g['letr'], .9, depth=.10)
    with b.at(0, -.5, 0): canopy(b, g, 60, 4.9, 3.6, 15, g['steel'])
    for x, y in ((-26, 5), (-23.5, 5), (24, 7)): tank(b, g, x, y, h2 + .22)
    b.bx(-9.4, -7, 2, 5, H, H + .5, wh, .02); b.lathe([(1.7, H + .5), (1.75, H + .7), (1.75, H + 2.4), (1.5, H + 2.8), (.4, H + 3.1), (0, H + 3.1)], g['concw'], (-8.2, 6.5, 0), 24); dish(b, g, 14, 6, h2 + .2); finish(b, 'stn_villupuram')

def acp(b, g, x0, x1, z0, z1, m, y=0, pw=1.5, ph=1.2, d=.05):
    """aluminium composite panels with open joints"""
    nx = max(1, round((x1 - x0) / pw)); nz = max(1, round((z1 - z0) / ph)); b.bx(x0, x1, y, y + .04, z0, z1, g['dframe'], 0)
    for i in range(nx):
        for j in range(nz): b.bx(x0 + (x1 - x0) * i / nx + .008, x0 + (x1 - x0) * (i + 1) / nx - .008, y - d, y, z0 + (z1 - z0) * j / nz + .008, z0 + (z1 - z0) * (j + 1) / nz - .008, m, .012, 99)
def curtain(b, g, x0, x1, z0, z1, y=0, pw=1.5, ph=1.5, win=None, split=None, spider=False):
    """unitised glazing: dark reflective glass by day, lit offices and halls at night"""
    win = win or g['winc']; nx = max(1, round((x1 - x0) / pw)); nz = max(1, round((z1 - z0) / ph))
    for j in range(nz):
        for i in range(nx): b.pane(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, y, win, (i // 3 * 3 + j * 5 + i % 2) % 8)
    for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; b.bx(x - .03, x + .03, y - .12, y + .02, z0, z1, g['alu'], .006, 4)
    for j in range(nz + 1): z = z0 + (z1 - z0) * j / nz; b.bx(x0, x1, y - .07, y + .02, z - .03, z + .03, g['alu'], .006, 4)
def adoor(b, g, x, y, w=3.6, h=2.6):
    """automatic glass door with header and pull bars"""
    for i in range(4): x0 = x - w / 2 + w * i / 4; b.pane(x0 + .02, x0 + w / 4 - .02, .05, h, y - .06, g['winc'], 7); b.tube([(x0 + .1, y - .12, .9), (x0 + .1, y - .12, 1.5)], .015, g['alu'], 6)
    b.bx(x - w / 2 - .1, x + w / 2 + .1, y - .16, y, h, h + .28, g['alu'], .01); [b.bx(x + s * w / 2 - .05, x + s * w / 2 + .05, y - .16, y, 0, h, g['alu'], .01) for s in (-1, 1)]
def stn_modern(g):
    """Amrit Bharat era rebuild: glass hall between ACP wings under a folded wing roof on raking steel columns"""
    b = B(55); L, D = 66, 16; h = 8.4
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 13, sx * 33)); c = (x0 + x1) / 2
        for rz, yy, q in ((0, 0, 1), (PI, D, -1)):
            with b.at(q * 0, yy, 0, rz=rz):
                a0, a1 = sorted((x0 * q, x1 * q)); acp(b, g, a0, a1, 4.0, 4.9, g['acpr'], 0, 2.0, .9); acp(b, g, a0, a1, 7.6, h + .8, g['acpw'], 0, 2.0, 1.6); acp(b, g, a0, a1, 0, .5, g['stone2'], 0, 2, .5); curtain(b, g, a0 + 1, a1 - 1, 4.9, 7.6, .12, 1.5, 1.35); curtain(b, g, a0 + 1, a1 - 1, .5, 4.0, .12, 1.5, 1.17, g['win'])
                for x in (a0, a1 - 1): acp(b, g, x, x + 1, .5, 4.0, g['acp'], 0, 1, 1.17); acp(b, g, x, x + 1, 4.9, 7.6, g['acp'], 0, 1, 1.35)
                for k in range(9): xx = a0 + 1 + (a1 - a0 - 2) * k / 8; b.bx(xx - .04, xx + .04, -.55, .02, 4.9, 7.6, g['acpr'] if k % 3 == 0 else g['acpw'], .01, 99)
                b.bx(a0 + .8, a1 - .8, -.75, .02, 7.5, 7.62, g['acp'], .015); b.bx(a0, a1, -.02, .0, 4.93, 4.97, g['strip'], 0); adoor(b, g, (a0 + a1) / 2, .12, 3.0)
                for k in (-6, 6): b.lamp('POINT', ((a0 + a1) / 2 + k, -2.0, 3.4), 260, COOL, .3)
        for f in (Wt, Et):
            with b.at(c, 0, 0), f(b, 20, D): acp(b, g, -D / 2, D / 2, 0, h + .8, g['acp'], 0, 2.0, 1.4)
        b.bx(x0, x1, .1, D - .1, h + .5, h + .7, g['conc'], 0)
        for k in range(4): b.bx(c - 8 + k * 4, c - 5.6 + k * 4, 5, 7.2, h + .7, h + 1.9, g['frame'], .04); b.lathe([(.8, 0), (.8, .12), (.74, .12), (.74, .02), (.1, .02), (.1, .10), (0, .10)], g['dframe'], (c - 6.8 + k * 4, 6.1, h + 1.9), 20)
    # central glass hall
    for rz, yy in ((0, -.6), (PI, D + 1.5)):
        with b.at(0, yy, 0, rz=rz):
            curtain(b, g, -13, 13, 3.2, 11.2, 0, 1.625, 1.6, g['win']); curtain(b, g, -13, -7.5, .1, 3.2, 0, 1.4, 1.5, g['win']); curtain(b, g, 7.5, 13, .1, 3.2, 0, 1.4, 1.5, g['win'])
            for x in (-5, 0, 5): adoor(b, g, x, .3, 4.2, 2.7)
            b.bx(-7.5, 7.5, -.1, .3, 2.98, 3.3, g['acpr'], .02)
            for x in np.linspace(-13, 13, 7): b.tube([(x, .25, 0), (x, .25, 11.3)], .11, g['alu'], 10)
            b.bx(-8.5, 8.5, -3.6, .0, 3.35, 3.5, g['acpw'], .03); b.bx(-8.6, 8.6, -3.7, -3.55, 3.28, 3.62, g['acpr'], .02)
            for x in (-7, -2.4, 2.4, 7): b.tube([(x, -3.3, 3.5), (x, -.05, 6.3)], .035, g['alu'], 8); b.lathe([(.12, 3.30), (.14, 3.34)], g['bulb'], (x, -1.8, 0), 12); b.lamp('POINT', (x, -1.8, 2.9), 240, WARM, .2)
    for s in (Wt, Et):
        with b.at(0, -.6, 0), s(b, 26, D + 2.1): acp(b, g, -(D + 2.1) / 2, (D + 2.1) / 2, h + .5, 11.2, g['acpw'], 0, 2.2, 1.3)
    b.bx(-13, 13, -.5, D + 1.4, -.1, 0, g['floor'], 0); b.lamp('AREA', (0, D / 2, 10.6), 2600, WARM, 12)
    # wing roof: shallow gull profile, thick at the spine, sharp at the edges
    ys = np.linspace(-6.5, D + 8.5, 25); prof = [(y, 11.5 + 1.9 * abs((y - D / 2 - 1) / (D / 2 + 7.5)) ** 1.6) for y in ys]; bot = [(y, z - .18 - .75 * (1 - abs((y - D / 2 - 1) / (D / 2 + 7.5)) ** 1.5)) for y, z in prof]; b.prism(prof + bot[::-1], -17, 17, g['acpw'], 'X', 30)
    for x in np.arange(-16.5, 17, 1.0): b.beam_ = 0; b.surf(np.stack([np.array([(x - .02, y, z + .07) for y, z in prof]), np.array([(x + .02, y, z + .07) for y, z in prof])], 0), g['acp'], 40); [b.surf(np.stack([np.array([(x + s * .02, y, z - .02) for y, z in prof]), np.array([(x + s * .02, y, z + .07) for y, z in prof])], 0), g['acp'], 40, flip=s < 0) for s in (-1, 1)]
    for yy, sg in ((-6.45, -1), (D + 8.45, 1)): b.bx(-17.05, 17.05, yy - .08, yy + .08, 13.12, 13.48, g['acpr'], .03); b.tube([(-17, yy - sg * .2, 13.08), (17, yy - sg * .2, 13.08)], .03, g['strip'], 6)
    for sx in (-1, 1):
        for x in (4.5, 13.5):
            for yb, yt, zt in ((-3.6, -5.0, 12.4), (-3.6, -1.0, 11.6), (D + 4.8, D + 6.6, 12.4), (D + 4.8, D + 2.0, 11.6)): zt = float(np.interp(yt, [q[0] for q in bot], [q[1] for q in bot])) + .1; b.tube([(sx * x, yb, 0), (sx * (x + .8), yt, zt)], .16, g['acpw'], 12); b.lathe([(.34, zt - .22), (.34, zt - .02), (0, zt)], g['acpr'], (sx * (x + .8), yt, 0), 14); 
            for yb in (-3.6, D + 4.8): b.lathe([(.42, 0), (.42, .30), (.36, .36), (.20, .42), (0, .42)], g['stone2'], (sx * x, yb, 0), 16)
    b.bx(-18, 18, D + 1.5, D + 8, -.3, 0, g['stone2'], .03); clock(b, g, 0, 1, .01, 0) if False else None
    with b.at(0, D + 1.4, 0, rz=PI): clock(b, g, 0, 9.4, .95, -.1)
    with b.at(-23, 0, 0): canopy(b, g, 19.5, 5.6, 3.6, 5, g['steel'], valance=False)
    with b.at(23, 0, 0): canopy(b, g, 19.5, 5.6, 3.6, 5, g['steel'], valance=False)
    finish(b, 'stn_modern')

def stn_small(g):
    """standard single storey RCC wayside station: verandah on the platform, ticket window, station master, relay room, water tank"""
    b = B(66); ye, br, wh = g['yellow'], g['maroon'], g['white']; L, D = 40, 9; h = 4.1
    for rz, yy, kinds in ((0, 0, 'wddwwdwdw'), (PI, D, 'wwdwdwwdw')):
        with b.at(0, yy, 0, rz=rz):
            n = 9; X = cs(L, n); ops = [op_rect(x, -.05, 1.3, 2.75) if k == 'd' else op_rect(x, 1.0, 1.7, 1.6) for x, k in zip(X, kinds)]; b.wall(L, h, ops, .25, ye, back=False)
            for x, k in zip(X, kinds):
                if k == 'd': door(b, g, x, 1.2, 2.7, .10, g['woodp']); b.trim(op_rect(x, 0, 1.3, 2.7), .13, .05, wh)
                else:
                    b.window(x, 1.0, 1.7, 1.6, .14, g['woodp'], g['win'], 3, 2, sill=wh); b.trim(op_rect(x, 1.0, 1.7, 1.6), .12, .05, wh)
                    for q in range(9): b.tube([(x - .8 + q * .2, .03, 1.02), (x - .8 + q * .2, .03, 2.58)], .008, g['dframe'], 4, False)
                    for z in (1.4, 1.8, 2.2): b.bx(x - .85, x + .85, .02, .04, z - .012, z + .012, g['dframe'], 0, 99)
                b.bx(x - 1.1, x + 1.1, -.55, .02, 2.86, 2.95, wh, .015) if rz else None
            b.bx(-L / 2, L / 2, -.025, 0, 0, .92, br, .01); b.bx(-L / 2, L / 2, -.045, 0, .92, .99, wh, .012)
            for x in np.linspace(-L / 2 + .15, L / 2 - .15, 10): b.bx(x - .15, x + .15, -.05, 0, .99, h - .1, wh, .015)
            if rz: pipe(b, g, 7.6, h + .2, -.05); pipe(b, g, -11.6, h + .2, -.05); ac(b, g, -4.6, 2.95 - .3, -.05); [bulkhead(b, g, x, 3.35, 0, 170) for x in (-13.3, 0.0, 13.3)]; b.bx(-1.8, 1.8, -.9, 0, -.15, 0, g['stone2'], .02); b.bx(-2.1, 2.1, -1.25, 0, -.3, -.15, g['stone2'], .02)
    ends(b, g, L, D, h, ye, wh, 2, ((1.0, 1.6),), 1.4); b.bx(-L / 2 - .02, -L / 2 + .1, 0, D, 0, .92, br, 0); b.bx(L / 2 - .1, L / 2 + .02, 0, D, 0, .92, br, 0)
    slab(b, wh, -L / 2 - .7, L / 2 + .7, -.1, D + .8, h + .18, .18); b.bx(-L / 2 - .72, L / 2 + .72, D + .74, D + .82, h - .04, h + .24, br, .01); parapet(b, ye, wh, -L / 2, 0, L / 2, D, h + .18, .55, .15, 4.4)
    # verandah: flat slab on eight columns with chajja band
    d = 3.6; slab(b, wh, -L / 2 - .3, L / 2 + .3, -d - .4, .1, 3.72, .16); b.bx(-L / 2 - .32, L / 2 + .32, -d - .46, -d - .36, 3.45, 3.80, br, .012); b.bx(-L / 2, L / 2, -d, 0, -.05, .015, g['floor'], 0)
    for x in np.linspace(-L / 2 + .4, L / 2 - .4, 9): b.bx(x - .15, x + .15, -d + .0, -d + .3, 0, 3.56, wh, .025, 1.2); b.bx(x - .18, x + .18, -d - .03, -d + .33, 0, 1.0, br, .02); b.bx(x - .12, x + .12, -d + .3, 0, 3.3, 3.56, wh, .015)
    for i, x in enumerate(cs(L - .8, 8)): (b.tubelight((x, -d * .5, 3.52), g['tube'], g['frame'], 1.2, 'X', 190) if i % 2 == 0 else fanc(b, g, x, -d * .5, 3.56))
    # ticket window counter, bell, boards
    b.bx(8.0, 10.0, -.35, 0, .95, 1.02, g['stone2'], .015); b.bx(-3.2, -1.0, -.07, 0, 1.2, 2.5, g['dframe'], .02); b.bx(-3.1, -1.1, -.085, -.06, 1.3, 2.4, g['green'], .0); b.tube([(6.6, -.3, 2.9), (6.6, -.3, 2.6)], .01, g['dframe'], 4); b.lathe([(.15, 2.3), (.13, 2.34), (.10, 2.5), (.05, 2.6), (0, 2.61)], g['gold'], (6.6, -.3, 0), 14); b.beam((6.6, 0, 2.9), (6.6, -.34, 2.9), .03, .03, g['dframe']); clock(b, g, -7.8 + .0, 3.05, .26, -.05)
    for s, x in ((-1, -14.2), (1, 14.2)): b.bx(x - .9, x + .9, -.62, -.2, .42, .47, g['stone2'], .012); [b.bx(x + q - .06, x + q + .06, -.58, -.24, 0, .42, g['conc'], .01) for q in (-.7, .7)]
    tank(b, g, -15, 6, h + .2); tank(b, g, -13.2, 6, h + .2); dish(b, g, 6, 5, h + .2)
    # relay hut, separate, and earthing pits
    b.bx(22.5, 27.5, 2, 7, 0, 3.4, ye, .02); slab(b, wh, 22.0, 28.0, 1.5, 7.5, 3.58, .18); b.bx(22.48, 27.52, 1.98, 7.02, 0, .9, br, .01); 
    with b.at(25, 2, 0): door(b, g, -.9, 1.2, 2.2, -.06, g['dframe'], False); b.window(1.2, 1.4, 1.1, 1.1, -.04, g['frame'], g['win'], 2, 2); ac(b, g, 1.2, 2.6, -.0); bulkhead(b, g, -.9, 2.75, 0, 130)
    finish(b, 'stn_small')

def stn_small_colonial(g):
    """metre-gauge era brick station: tiled hipped roof, timber verandah with fretted valance, chimneys, dressed stone corners"""
    b = B(77); br, qu, wh = g['brick'], g['stone3'], g['white']; L, D = 36, 9.5; h = 4.6
    for rz, yy, kinds in ((0, 0, 'wdwdwdwdw'), (PI, D, 'wwdwdwdww')):
        with b.at(0, yy, 0, rz=rz):
            X = cs(L, 9); ops = [op_arch(x, -.05 if k == 'd' else .95, 1.35, 2.55, 'seg', 10, .28) for x, k in zip(X, kinds)]; b.wall(L, h, ops, .4, br, qu, back=False)
            for x, k in zip(X, kinds):
                if k == 'd': door(b, g, x, 1.3, 2.80, .16, g['woodp']); b.trim(op_arch(x, 0, 1.35, 2.55, 'seg', 10, .28), .20, .07, qu)
                else: b.window(x, .95, 1.35, 1.86, .2, g['frame'], g['win'], 2, 4, sill=qu); b.trim(op_arch(x, .95, 1.35, 2.55, 'seg', 10, .28), .20, .07, qu); [shutter(b, g, x + s * 1.02, .98, .62, 1.62) for s in (-1, 1)]
                b.box((.26, .14, .36), (x, -.06, 3.02), qu, .02, div=99)
            for s in (-1, 1):
                for k, z in enumerate(np.arange(0, h - .4, .42)): w = .52 if k % 2 else .34; b.bx(s * L / 2 - (w if s > 0 else 0) + .03 * s, s * L / 2 + (0 if s > 0 else w) + .03 * s, -.05, .05, z + .012, z + .41, qu, .02, 99)
            b.mould(STRING, [(-L / 2, 0), (L / 2, 0)], qu, False, z=3.45); b.mould(cornice(.9), [(-L / 2, 0), (L / 2, 0)], qu, False, z=h - .36); b.mould([(.09, -.1), (.09, .46), (.05, .54), (0, .56)], [(-L / 2, 0), (L / 2, 0)], g['stone'], False)
            if rz: [bulkhead(b, g, x, 3.0, 0, 190) for x in (-10, -2, 6, 14)]; pipe(b, g, 10, h, -.05, g['steelr'])
    ends(b, g, L, D, h, br, qu, 3, ((1.0, 2.0),), 1.2, 'seg')
    X0, X1, Y0, Y1 = b.roof(-L / 2, L / 2, 0, D, h + .02, 3.3, g['tile'], cap=g['tilecap'], over=.75)
    for x in (-9, 9): b.bx(x - .5, x + .5, D / 2 - .4, D / 2 + .4, h + 2.2, h + 4.7, br, .025); b.bx(x - .62, x + .62, D / 2 - .52, D / 2 + .52, h + 4.45, h + 4.62, qu, .025, 99); b.bx(x - .56, x + .56, D / 2 - .46, D / 2 + .46, h + 4.0, h + 4.1, qu, .02, 99); [b.lathe([(.14, 0), (.12, .4), (.15, .46), (.15, .52), (.10, .52)], g['tilecap'], (x + q, D / 2, h + 4.7), 12) for q in (-.24, .24)]
    # town porch gable
    with b.at(0, D, 0, rz=PI):
        for x in (-2.6, 2.6): column(b, wh, x, -2.9, 3.4, .20); 
        b.bx(-3.0, 3.0, -3.15, -2.7, 3.4, 3.75, wh, .02); [b.bx(s * 2.6 - .2, s * 2.6 + .2, -2.9, 0, 3.4, 3.75, wh, .02) for s in (-1, 1)]; b.prism([(-3.1, 3.75), (3.1, 3.75), (0, 5.55)], -3.1, -2.85, br, 'Y'); b.trim([(-3.1, 3.7), (3.1, 3.7), (0, 5.55)][:0] or op_rect(0, 3.7, .01, .01), .01, .01, wh) if False else None; b.lathe([(.36, 0), (.40, .06), (.46, .07), (.46, .0)], wh, (0, 0, 0), 20) if False else None
        for s in (-1, 1): b.beam((s * 3.75, -3.22, 3.52), (0, -3.22, 5.72), .10, .26, wh, .015)
        with b.at(0, 0, 0):
            for s in (-1, 1): e = np.array([(s * 3.8, -3.4, 3.62), (0, -3.4, 5.85), (0, .4, 5.85), (s * 3.8, .4, 3.62)]); nu = 5; U = np.linspace(0, 1, nu); P = np.stack([np.stack([e[0] + (e[1] - e[0]) * u + (e[3] - e[0]) * v for u in U]) for v in U]); uv = np.stack(np.meshgrid(U * 3.8, U * 4.4, indexing='ij'), -1); b.surf(P, g['tile'], True, uv=uv, flip=s < 0); b.surf(P - [0, 0, .09], g['wood'], True, uv=uv, flip=s > 0)
        b.tube([(0, -3.45, 5.9), (0, .4, 5.9)], .13, g['tilecap'], 8); clock(b, g, 0, 4.45, .42, -3.12); pend(b, g, 0, -1.6, 4.3, 240, .7); b.bx(-3.3, 3.3, -3.5, 0, -.15, 0, g['stone2'], .025); b.bx(-3.7, 3.7, -3.9, 0, -.3, -.15, g['stone2'], .025)
    # platform verandah
    d = 3.7; n = 10; xs = np.linspace(-L / 2 + .3, L / 2 - .3, n + 1); tz = lambda y: 4.05 + (y + d) / d * .42 - .0
    for x in xs:
        b.bx(x - .19, x + .19, -d - .19, -d + .19, 0, .5, g['stone2'], .03, 99); b.bx(x - .10, x + .10, -d - .10, -d + .10, .5, 3.5, g['woodp'], .035, 1.0); b.bx(x - .14, x + .14, -d - .14, -d + .14, 2.55, 2.68, g['woodp'], .02, 99)
        for s in (-1, 1):
            if -L / 2 < x + s * .8 < L / 2: b.tube([(x + s * (.08 + .72 * (1 - math.cos(t))), -d, 2.68 + .78 * math.sin(t)) for t in np.linspace(0, PI / 2, 8)], .035, g['woodp'], 6); b.lathe([(.10, 0), (.10, .03)], g['woodp'], (0, 0, 0), 12) if False else None; b.tube([(x + s * .30 + .12 * math.cos(t), -d, 3.28 + .12 * math.sin(t)) for t in np.linspace(0, TAU, 13)], .018, g['woodp'], 5, False)
        b.tube([(x, -d + .08 + .72 * (1 - math.cos(t)), 2.68 + .78 * math.sin(t)) for t in np.linspace(0, PI / 2, 8)], .035, g['woodp'], 6); b.beam((x, -d - .55, 3.42), (x, 0, 4.02), .10, .16, g['woodp'], .01)
    b.bx(-L / 2, L / 2, -d - .09, -d + .09, 3.46, 3.66, g['woodp'], .015)
    U = np.linspace(-L / 2 - .3, L / 2 + .3, 20); Vv = np.linspace(-d - .7, 0, 4); P = np.stack([np.stack([U, np.full(20, y), np.full(20, 3.52 + (y + d + .7) / (d + .7) * .62)], -1) for y in Vv], 1); uv = np.stack(np.meshgrid(U, (Vv + d + .7) * 1.02, indexing='ij'), -1); b.surf(P, g['tile'], True, uv=uv); b.surf(P - [0, 0, .06], g['wood'], True, uv=uv, flip=True)
    k = int(L / .20)
    for i in range(k): x0 = -L / 2 - .25 + (L + .5) * i / k; w = (L + .5) / k; q = [(x0 + .008, 3.5), (x0 + .008, 3.22), (x0 + w * .3, 3.12), (x0 + w * .5, 3.02), (x0 + w * .7, 3.12), (x0 + w - .008, 3.22), (x0 + w - .008, 3.5)]; b.add([(x, -d - .70, z) for x, z in q], [[0, 1, 2, 2], [0, 2, 3, 3], [0, 3, 4, 4], [0, 4, 5, 6]] if False else [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 6], [2, 1, 0], [3, 2, 0], [4, 3, 0], [5, 4, 0], [6, 5, 0]], wh)
    for i in range(int(L / .26)): x = -L / 2 - .2 + i * .26; b.tube([(x, -d - .35, 3.60), (x, -d - .80, 3.535)], .085, g['tile'], 6)
    b.bx(-L / 2, L / 2, -d - .3, 0, -.05, .015, g['floor'], 0)
    for i, x in enumerate(cs(L - .6, 10)): (pend(b, g, x, -d * .52, 3.75, 190, .45) if i % 2 == 0 else None)
    b.tube([(7.2, -.35, 3.0), (7.2, -.35, 2.7)], .01, g['dframe'], 4); b.lathe([(.17, 2.38), (.15, 2.42), (.11, 2.6), (.05, 2.7), (0, 2.71)], g['gold'], (7.2, -.35, 0), 16); b.beam((7.2, 0, 3.0), (7.2, -.4, 3.0), .035, .035, g['dframe']); clock(b, g, 0, 3.22, .30, -.02)
    for x in (-13, -5, 4, 12): bench(b, g, x, -.55)
    finish(b, 'stn_small_colonial')
def shutter(b, g, x, z, w, h):
    m = g['woodp']; [b.bx(x + s * (w / 2 - .035) - .035, x + s * (w / 2 - .035) + .035, -.07, -.03, z, z + h, m, .006, 99) for s in (-1, 1)]; [b.bx(x - w / 2, x + w / 2, -.07, -.03, zz, zz + .08, m, .006, 99) for zz in (z, z + h / 2 - .04, z + h - .08)]; n = int(h / .085); [b.box((w - .1, .035, .012), (x, -.05, z + .1 + (h - .2) * (i + .5) / n), m, 0, rx=.6, div=99) for i in range(n)]
def bench(b, g, x, y):
    for i in range(5): b.bx(x - .9, x + .9, y - .22 + i * .1, y - .14 + i * .1, .43, .47, g['wood'], .008, 99)
    for i in range(3): b.bx(x - .9, x + .9, y + .27, y + .30, .55 + i * .13, .65 + i * .13, g['wood'], .008, 99)
    for s in (-.75, .75): b.tube([(x + s, y - .2, 0), (x + s, y - .18, .42), (x + s, y + .22, .42), (x + s, y + .32, .92)], .022, g['dframe'], 6); b.tube([(x + s, y + .22, .42), (x + s, y + .26, 0)], .022, g['dframe'], 6)

def stn_ltt(g):
    """Mumbai terminus: one high, long hall under a curved steel roof (PK Das & Associates describe a big, high, open great hall with a distinctive long roof); all detail here is artistic"""
    b = B(88); L, D = 90, 26; H = 14.5; n = 15; bw = L / n
    arc = lambda y: 9.6 + 6.2 * math.sin(PI * min(1, max(0, (y + 7) / (D + 20)))) ** .8 + (y / D) * 1.6    # curved roof rising to the town side
    ys = np.linspace(-6.5, D + 9.5, 33)
    # roof skins, standing seams, edge beams
    pr = [(y, arc(y)) for y in ys]; b.prism(pr + [(y, z - .22) for y, z in pr[::-1]], -L / 2 - 1.5, L / 2 + 1.5, g['acpw'], 'X', 25)
    for x in np.arange(-L / 2 - 1.2, L / 2 + 1.4, 1.5): b.tube([(x, y, z + .03) for y, z in pr[::2]], .035, g['acp'], 4, False)
    for y in (-6.5, D + 9.5): z = arc(y); b.tube([(-L / 2 - 1.6, y, z - .12), (L / 2 + 1.6, y, z - .12)], .26, g['acpb'], 12); b.tube([(-L / 2, y + (.35 if y < 0 else -.35), z - .30), (L / 2, y + (.35 if y < 0 else -.35), z - .30)], .03, g['strip'], 6)
    for x in np.linspace(-L / 2, L / 2, n + 1):
        # lattice arch girders on forked columns
        yy = np.linspace(-5.5, D + 8.5, 19); top = [(x, y, arc(y) - .30) for y in yy]; bo = [(x, y, arc(y) - 1.15 - .35 * math.sin(PI * (i / 18))) for i, y in enumerate(yy)]; b.tube(top, .075, g['steel'], 8); b.tube(bo, .085, g['steel'], 8)
        for i in range(18): b.tube([bo[i], top[i + 1]] if i % 2 else [top[i], bo[i + 1]], .035, g['steel'], 5, False)
        for yb in (-1.2, D + 3.8):
            b.lathe([(.55, 0), (.55, .5), (.48, .58), (.34, .62), (.32, 1.0), (.27, 6.6), (.40, 6.75), (.40, 6.95), (0, 6.95)], g['acpw'], (x, yb, 0), 18)
            for dy in (-3.2, 0, 3.2): y2 = yb + dy; b.tube([(x, yb, 6.85), (x, y2, arc(y2) - 1.2)], .10, g['steel'], 8)
    for y in np.linspace(-5.5, D + 8.5, 12): b.beam((-L / 2, y, arc(y) - .28), (L / 2, y, arc(y) - .28), .07, .12, g['steel'])
    # glass and panel walls set back under the roof
    for rz, yy in ((0, 1.2), (PI, D)):
        with b.at(0, yy, 0, rz=rz):
            q = 1 if rz == 0 else -1; top = (arc(yy) - 1.4)
            for i in range(n):
                x0 = -L / 2 + bw * i; x1 = x0 + bw
                if i in (3, 7, 11): adoor(b, g, x0 + bw * .27, .1, 2.7, 2.7); adoor(b, g, x0 + bw * .73, .1, 2.7, 2.7); acp(b, g, x0, x1, 3.0, 3.9, g['acpb'], 0, 1.5, .9); curtain(b, g, x0, x1, 3.9, top, .05, 1.5, 1.5, g['winc'])
                elif i % 4 == 1: acp(b, g, x0, x1, 0, 3.9, g['acp'], 0, 1.5, 1.3); curtain(b, g, x0, x1, 3.9, top, .05, 1.5, 1.5, g['winc'])
                else: acp(b, g, x0, x1, 0, .6, g['stone2'], 0, 1.5, .6); curtain(b, g, x0, x1, .6, 3.0, .05, 1.5, 1.2, g['win']); acp(b, g, x0, x1, 3.0, 3.9, g['acpb'], 0, 1.5, .9); curtain(b, g, x0, x1, 3.9, top, .05, 1.5, 1.5, g['winc'])
            for x in np.linspace(-L / 2, L / 2, n + 1): b.bx(x - .10, x + .10, -.22, .1, 0, top, g['alu'], .015)
            b.bx(-L / 2, L / 2, -2.4, 0, 3.95, 4.07, g['acpw'], .02); b.bx(-L / 2, L / 2, -2.5, -2.38, 3.85, 4.17, g['acpb'], .015)
            for x in cs(L, n): b.tubelight((x, -1.3, 3.95), g['tube'], g['frame'], 1.5, 'X', 260); b.lamp('POINT', (x, -2.6, 8.4), 420, (1, .90, .74), .5)
    for s in (Wt, Et):
        with s(b, L, D): 
            for j in range(13): y0 = -D / 2 + (D - 1.2) * j / 13 + 1.2 * (s is Et); y1 = y0 + (D - 1.2) / 13; ym = (D / 2 + (y0 + y1) / 2 * (1 if s is Et else -1)); acp(b, g, y0, y1, 0, 3.9, g['acp'], 0, 2, 1.3); curtain(b, g, y0, y1, 3.9, arc(ym) - 1.0, .05, 2.0, 1.6, g['winc'])
    b.bx(-L / 2, L / 2, 1.3, D - .1, -.1, .0, g['floor'], 0); b.bx(-L / 2 - 1, L / 2 + 1, D, D + 9, -.3, 0, g['stone2'], .03); b.bx(-L / 2 - 1.4, L / 2 + 1.4, D + 9, D + 9.5, -.45, -.15, g['stone2'], .03)
    # sign gantry on the town side
    yg = D + 9.9; z = 9.6
    zz = arc(D + 9.5) + .35
    b.beam((-19, yg - .25, zz), (19, yg - .25, zz), .10, .10, g['dframe']); b.beam((-19, yg - .25, zz + 1.5), (19, yg - .25, zz + 1.5), .10, .10, g['dframe'])
    for x in np.linspace(-18.5, 18.5, 11): b.beam((x, yg - .25, zz - .5), (x, yg - .25, zz + 1.55), .07, .07, g['dframe']); b.beam((x, yg - .3, zz + 1.4), (x, yg - 1.9, zz - .15), .05, .05, g['dframe'])
    b.text('लोकमान्य तिलक टर्मिनस', 1.9, (9.2, yg - .15, zz + .10), g['letr'], .16, 'hi', face=1); b.text('LOKMANYA TILAK TERMINUS', 1.35, (-9.6, yg - .15, zz + .30), g['letb'], .16, face=1)
    with b.at(0, 1.2, 0): clock(b, g, 0, 6.0, .9, -.25)
    with b.at(0, D, 0, rz=PI): clock(b, g, 0, 6.6, 1.0, -.25)
    # bollards and rails on the forecourt
    for x in np.linspace(-42, 42, 29): b.lathe([(.09, 0), (.09, .8), (.10, .82), (.10, .9), (.06, .95), (0, .95)], g['alu'], (x, D + 8.6, 0), 10)
    finish(b, 'stn_ltt')
PARTS = dict(stn_villupuram=stn_villupuram, stn_modern=stn_modern, stn_small=stn_small, stn_small_colonial=stn_small_colonial, stn_ltt=stn_ltt)
