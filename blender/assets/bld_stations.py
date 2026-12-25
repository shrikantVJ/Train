"""Station buildings. Owner: lm_deccan agent. Original interpretations, not measured copies.
Frame of every node: +X along the track, y=0 is the platform-side wall face (platform side faces -Y in Blender = +Z in three.js), the building runs
back to +Y (town side), z=0 is PLATFORM level. Canopies reach out to about y=-4.
Run all:  tools/slot.sh python3 blender/assets/bld_stations.py        One part, preview only:  ... bld_stations.py stn_madurai"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm_deccan_lib import *
ID = 'bld_stations'
WARM = (1, .80, .55); COOL = (.82, .93, 1)

def M():
    """materials"""
    g = {}
    def a(k, n, c, r=.7, me=0., **kw): g[k] = mat(n, c, r, me, **kw)
    a('stone', 'T_stone_masonry__wall', (.80, .78, .74), .85); a('stone2', 'T_granite__dressed', (.62, .60, .56), .7); a('stone3', 'T_concrete__quoin', (.78, .70, .56), .8); a('brick', 'T_brick_red__wall', (.95, .82, .76), .85); a('tile', 'T_roof_tile_clay__roof', (.95, .80, .72), .8); a('tilecap', 'T_roof_tile_clay__cap', (.80, .62, .54), .8)
    a('cream', 'T_plaster__cream', '#efdcb4', .8); a('white', 'T_plaster__white', '#ece7da', .8); a('yellow', 'T_plaster__yellow', '#e6c274', .8); a('terra', 'T_plaster__terracotta', '#a9502f', .8); a('maroon', 'T_plaster__maroon', '#6d2a22', .8); a('blue', 'T_plaster__blue', '#7fa3b8', .8); a('ochre', 'T_plaster__ochre', '#c98a3c', .8); a('grey', 'T_plaster__grey', '#8d8f8c', .8); a('green', 'T_plaster__green', '#6f8f72', .8)
    a('conc', 'T_concrete__slab', (.75, .74, .71), .85); a('concw', 'T_concrete_worn__base', (.62, .60, .56), .9); a('floor', 'T_platform_tile__floor', (.9, .88, .84), .4); a('ceil', 'T_plaster__ceiling', '#e9e6dd', .85)
    a('wood', 'T_wood_varnished__door', '#7a4a2a', .5); a('woodp', 'T_painted_metal__joinery', '#4c6a58', .5); a('frame', 'T_painted_metal__frame', '#e8e4da', .5); a('dframe', 'T_painted_metal__dark', '#30343a', .45); a('steel', 'T_painted_metal__steel', '#8b9399', .45); a('steelr', 'T_painted_metal__maroonsteel', '#6a231f', .45); a('alu', 'T_aluminium__trim', (.8, .81, .82), .35, .9); a('corr', 'T_corrugated_metal__canopy', (.75, .78, .80), .5); a('gutter', 'T_rust__pipe', (.55, .5, .46), .7)
    a('acp', 'ACP_silver', '#b9bfc4', .32, .55); a('acpr', 'ACP_maroon', '#7c1f22', .35, .2); a('acpb', 'ACP_blue', '#24486e', .33, .3); a('acpw', 'ACP_white', '#dcdedd', .35, .05); a('gold', 'GOLD_leaf', (.83, .56, .18), .28, 1.); a('black', 'PLASTIC_black', (.02, .02, .022), .5); a('sign', 'SIGN_yellow', '#e9b512', .5)
    a('glass', 'CURTAIN_glass', (.035, .055, .065), .05, 0., spec=.9)
    a('tube', 'EMIT_tube', (.9, .92, .95), .4, emit=(.86, .95, 1), emit_strength=7); a('bulb', 'EMIT_bulb', (.9, .85, .7), .4, emit=(1, .78, .48), emit_strength=8); a('letr', 'EMIT_letters_red', '#c4231c', .4, emit=(1, .16, .08), emit_strength=2.2); a('letw', 'EMIT_letters_white', '#f0eee6', .4, emit=(1, .95, .86), emit_strength=2.0); a('letb', 'EMIT_letters_blue', '#1b3f86', .4, emit=(.25, .5, 1), emit_strength=1.6); a('strip', 'EMIT_strip', (.9, .9, .9), .4, emit=(1, .86, .62), emit_strength=3.5); a('clock', 'EMIT_clock', (.92, .91, .86), .35, emit=(1, .93, .78), emit_strength=1.4); a('let', 'LETTER_dark', (.03, .03, .035), .4)
    g['win'] = windows_mat('warm', 1.6); g['winc'] = windows_mat('cool', 1.5); return g

# ------------------------------------------------------------------ frame helpers
def S(b): return b.at()                                   # platform side
def N(b, D): return b.at(0, D, 0, rz=PI)                  # town side
def Wt(b, L, D): return b.at(-L / 2, D / 2, 0, rz=-PI / 2)
def Et(b, L, D): return b.at(L / 2, D / 2, 0, rz=PI / 2)
def cs(L, n): return [(-L / 2 + L * (i + .5) / n) for i in range(n)]

# ------------------------------------------------------------------ fittings
def door(b, g, cx, w, h, y=.12, m=None, fan=True, arch=None):
    m = m or g['wood']; hd = h - .5 if fan else h; n = 2
    for i in range(n):
        x0 = cx - w / 2 + w * i / n + .015; x1 = cx - w / 2 + w * (i + 1) / n - .015; b.bx(x0, x1, y, y + .05, 0.01, hd, m, .006, 99)
        for z0, z1 in ((.12, hd * .42), (hd * .48, hd - .12)): b.bx(x0 + .10, x1 - .10, y - .022, y + .01, z0, z1, m, .018, 99)
        b.tube([(x1 - .07 if i == 0 else x0 + .07, y - .05, hd * .42), (x1 - .07 if i == 0 else x0 + .07, y - .05, hd * .42 + .22)], .012, g['alu'], 6)
    if fan: b.window(cx, hd + .04, w, h - hd - .04, y, g['frame'], g['win'], 3, 1, .05, .06)
    for sg in (-1, 1): b.bx(cx + sg * (w / 2 + .05) - .05, cx + sg * (w / 2 + .05) + .05, y - .06, y + .06, 0, h + .05, g['frame'], .008, 99)
def ac(b, g, x, z, y=-.02):
    b.bx(x - .42, x + .42, y - .34, y - .04, z, z + .56, g['frame'], .02, 99); b.with_ = 0
    with b.at(x + .08, y - .345, z + .28, rx=PI / 2): b.lathe([(.22, 0), (.22, .012), (.20, .012), (.20, .002), (.06, .002), (.06, .014), (0, .014)], g['dframe'], seg=16)
    for k in range(4): b.tube([(x - .30 + k * .10 - .0, y - .35, z + .06), (x - .30 + k * .10, y - .35, z + .50)], .004, g['dframe'], 4, False) if k < 1 else None
    for s in (-.3, .3): b.beam((x + s, y, z - .02), (x + s, y - .38, z - .02), .04, .04, g['gutter'])
    b.tube([(x + .36, y - .06, z + .1), (x + .46, y - .03, z + .05), (x + .46, y - .03, z - 1.2)], .014, g['black'], 5)
def pipe(b, g, x, h, y=0, m=None):
    m = m or g['gutter']; b.tube([(x, y - .09, 0.12), (x, y - .09, h - .3), (x, y + .02, h - .05)], .055, m, 8)
    for z in np.arange(1.2, h - .4, 1.9): b.lathe([(.075, 0), (.075, .06)], m, (x, y - .09, z), 8); b.bx(x - .1, x + .1, y - .06, y, z, z + .05, m, 0, 99)
    b.tube([(x, y - .09, .15), (x, y - .22, .05)], .055, m, 8)
def tank(b, g, x, y, z, r=.62, h=1.35):
    b.lathe([(r, 0)] + [(r + .02 * (k % 2), .1 + k * h * .11) for k in range(9)] + [(r * .97, h), (r * .7, h + .14), (.24, h + .2), (.24, h + .27), (0, h + .28)], g['black'], (x, y, z + .22), 20, 50)
    for s in (-1, 1): b.bx(x - .6, x + .6, y + s * .35 - .08, y + s * .35 + .08, z, z + .22, g['concw'], .01, 99)
    b.tube([(x + r, y, z + .4), (x + r + .3, y, z + .4), (x + r + .3, y, z + .05), (x + r + 2.5, y, z + .05)], .025, g['alu'], 6)
def dish(b, g, x, y, z):
    b.tube([(x, y, z), (x, y, z + .7)], .03, g['steel'], 6)
    with b.at(x, y, z + .8, rx=math.radians(55), rz=.6): b.lathe([(0, 0), (.15, .012), (.3, .05), (.42, .105), (.42, .115), (.3, .06), (0, .012)], g['frame'], seg=18); b.tube([(0, .3, .05), (0, .02, .42)], .01, g['steel'], 4)
def fanc(b, g, x, y, z):
    b.tube([(x, y, z), (x, y, z - .45)], .012, g['frame'], 5); b.lathe([(0, -.58), (.10, -.57), (.13, -.52), (.10, -.46), (0, -.45)], g['frame'], (x, y, z), 12)
    for k in range(3):
        with b.at(x, y, z - .52, rz=k * TAU / 3 + b.r.random()): b.box((.55, .12, .008), (.40, 0, 0), g['frame'], 0, rx=.15, div=99)
def bulkhead(b, g, x, z, y=0, p=110, col=WARM):
    b.beam((x, y, z), (x, y - .22, z + .05), .03, .03, g['dframe']); b.lathe([(0, -.13), (.05, -.12), (.08, -.05), (.08, 0)], g['bulb'], (x, y - .24, z), 10); b.lathe([(.12, -.01), (.10, .02), (.04, .06), (0, .07)], g['dframe'], (x, y - .24, z), 10); b.lamp('POINT', (x, y - .5, z - .15), p, col, .12)
def pend(b, g, x, y, z, p=170, d=.9, col=WARM):
    b.tube([(x, y, z), (x, y, z - d)], .012, g['dframe'], 5); b.lathe([(.0, -.18), (.09, -.16), (.13, -.08), (.12, 0)], g['bulb'], (x, y, z - d), 12); b.lathe([(.17, -.01), (.13, .05), (.05, .10), (0, .11)], g['dframe'], (x, y, z - d), 12); b.lamp('POINT', (x, y, z - d - .35), p, col, .15)
def clock(b, g, x, z, r, y=0):
    with b.at(x, y, z, rx=PI / 2):
        b.lathe([(r * .9, .10), (0, .10)], g['clock'], seg=32); b.lathe([(r * 1.10, 0), (r * 1.08, .12), (r, .16), (r * .92, .15), (r * .9, .10)], g['dframe'], seg=32)
        for k in range(12): a = TAU * k / 12; b.box((r * (.16 if k % 3 == 0 else .09), r * .04, .012), (math.cos(a) * r * .76, math.sin(a) * r * .76, .108), g['let'], 0, rz=a, div=99)
        for a, l, w in ((math.radians(90 - 312), .48, .06), (math.radians(90 - 132), .70, .04)): b.box((r * l, r * w, .012), (math.cos(a) * r * l * .42, math.sin(a) * r * l * .42, .118), g['let'], 0, rz=a, div=99)
        b.lathe([(r * .06, .10), (r * .06, .135), (0, .135)], g['let'], seg=10)
def column(b, m, x, y, h, r=.22, order='tuscan', m2=None, z=0):
    m2 = m2 or m
    if order == 'tuscan': b.box((r * 3, r * 3, .16), (x, y, z + .08), m2, .015, div=99); b.lathe([(r * 1.42, .16), (r * 1.46, .22), (r * 1.35, .28), (r * 1.12, .30), (r * 1.12, .34), (r, .40), (r * 1.02, h * .35), (r * .86, h - .42), (r * .95, h - .38), (r * .86, h - .35), (r * .88, h - .26), (r * 1.25, h - .16)], m, (x, y, z), 14 if r > .1 else 7); b.box((r * 2.7, r * 2.7, .16), (x, y, z + h - .08), m2, .015, div=99)
    if order == 'temple':  # Dravidian pillar: square base, 8 and 16 sided shafts, padma, corbel brackets
        w = r * 2.3; b.box((w, w, h * .20), (x, y, z + h * .10), m, .025, div=.8); b.box((w * 1.12, w * 1.12, .07), (x, y, z + h * .20), m2, .02, div=99); b.lathe([(r * 1.0, h * .21), (r * 1.0, h * .36)], m, (x, y, z), 8, 20); b.box((w * .98, w * .98, h * .09), (x, y, z + h * .405), m, .025, div=99)
        for q in range(4):
            with b.at(x, y, z + h * .405, rz=q * PI / 2): b.lathe([(w * .30, 0), (w * .27, .03), (w * .12, .035), (0, .05)], m2, (0, 0, 0), 12) if False else b.box((w * .52, .03, h * .055), (0, -w * .5, 0), m2, .012, rz=0, div=99)
        b.lathe([(r * .95, h * .45), (r * .93, h * .70), (r * 1.1, h * .715), (r * 1.1, h * .73), (r * .9, h * .745), (r * 1.25, h * .79), (r * 1.3, h * .81), (r * .9, h * .83), (r * .9, h * .845)], m, (x, y, z), 12); b.lathe([(r * .9, h * .845), (r * 1.65, h * .885), (r * 1.7, h * .90)], m2, (x, y, z), 12); b.box((r * 3.3, r * 3.3, .06), (x, y, z + h * .905), m, .012, div=99)
        for q in (0, PI / 2):
            with b.at(x, y, z, rz=q): b.prism([(-.80, h), (-.80, h * .965), (-.66, h * .945), (-.58, h * .955), (-.42, h * .925), (-.26, h * .915), (.26, h * .915), (.42, h * .925), (.58, h * .955), (.66, h * .945), (.80, h * .965), (.80, h)], -.15, .15, m, 'Y', 25)
def kalash(b, m, x, y, z, s=1.): b.lathe([(.16*s, 0), (.20*s, .03*s), (.10*s, .10*s), (.08*s, .14*s), (.24*s, .26*s), (.30*s, .38*s), (.24*s, .50*s), (.10*s, .58*s), (.16*s, .63*s), (.09*s, .69*s), (.06*s, .80*s), (.02*s, 1.05*s), (0, 1.08*s)], m, (x, y, z), 10, 60)
KAPOTA = [(0, .52), (.10, .50), (.26, .40), (.40, .24), (.50, .06), (.53, -.04), (.50, -.06), (.44, -.02), (.34, .02), (.0, .04)]
def kapota(sc=1.): return [(a * sc, b * sc) for a, b in KAPOTA]
def sala(b, m, mt, x0, x1, y, z, r, gold=None, n=0):
    """barrel-vaulted roof with horseshoe gable ends, ridge along X"""
    pr = [(r * 1.02 * math.cos(t) * (1 + .16 * math.sin(t * 2) ** 2), r * 1.12 * math.sin(t) ** .9) for t in np.linspace(0, PI, 21)]; L = x1 - x0
    P = np.stack([np.array([(x0, y + p, z + q) for p, q in pr]), np.array([(x1, y + p, z + q) for p, q in pr])], 0); xs = np.linspace(x0, x1, max(2, int(L / 1.5)) + 1); P = np.stack([np.array([(x, y + p, z + q) for p, q in pr]) for x in xs], 0); b.surf(P, m, 40, flip=False)
    for x in np.linspace(x0 + .2, x1 - .2, max(3, int(L / .55))): b.tube([(x, y + p * 1.01, z + q * 1.01) for p, q in pr[1:-1:2]], .035 * r, mt, 5, False)
    for xe, sg in ((x0, -1), (x1, 1)):
        with b.at(xe, y, z, rz=PI / 2 * sg):
            poly = [(p, q) for p, q in pr]; b.prism(poly, -.10, .18, m, 'Y', 30); b.trim(poly, .16 * r, .12, mt, -.10); b.trim([(p * .62, q * .62 + r * .12) for p, q in pr], .08 * r, .08, mt, -.10); b.lathe([(r * .3, 0), (r * .24, .05), (0, .07)], mt, (0, 0, 0), 4) if False else None
        kalash(b, mt, xe - sg * .02, y, z + r * 1.10, .45 * r)
    b.tube([(x0, y, z + r * 1.12), (x1, y, z + r * 1.12)], .10 * r, mt, 8)
    for i in range(n): kalash(b, gold or mt, x0 + (x1 - x0) * (i + .5) / n, y, z + r * 1.14, .85 * r)
def parapet(b, m, mc, x0, y0, x1, y1, z, h=.9, t=.2, posts=3.6, jaali=None):
    for a, c, d, e in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)): b.bx(a, c, d, e, z, z + h, m, .0); b.bx(a - .05, c + .05, d - .05, e + .05, z + h, z + h + .08, mc, .02)
    if posts:
        for i in range(int((x1 - x0) / posts) + 1):
            x = x0 + (x1 - x0) * i / int((x1 - x0) / posts)
            for y in (y0 + t / 2, y1 - t / 2): b.box((.34, .34, h + .22), (min(max(x, x0 + .17), x1 - .17), y, z + (h + .22) / 2), m, .02); b.box((.44, .44, .08), (min(max(x, x0 + .17), x1 - .17), y, z + h + .25), mc, .02, div=99)
def baluster(b, m, x0, x1, y, z, h=.85, step=.24):
    b.bx(x0, x1, y - .10, y + .10, z, z + .10, m, .015); b.bx(x0, x1, y - .12, y + .12, z + h - .12, z + h, m, .02); n = int((x1 - x0) / step)
    for i in range(n): b.lathe([(.05, .10), (.055, .16), (.035, .20), (.065, .34), (.06, .42), (.03, .58), (.05, .66), (.05, h - .12)], m, (x0 + (i + .5) * (x1 - x0) / n, y, z), 6, 60)
def canopy(b, g, L, z=4.3, out=3.6, n=None, m=None, sheet=None, valance=True, lit=True):
    """steel platform canopy hung from the platform wall, reaching to y=-out"""
    m = m or g['steel']; n = n or int(L / 4.2); 
    for i in range(n + 1):
        x = -L / 2 + L * i / n; b.ibeam((x, 0, z), (x, -out, z + .45), .10, .16, m, .012); b.tube([(x, 0, z - 1.3), (x, -out * .30, z - .75), (x, -out * .62, z + .16)], .035, m, 6); b.bx(x - .12, x + .12, -.05, 0, z - 1.5, z + .15, m, .01, 99)
    for k in range(5): y = -out * (k + .5) / 5; b.beam((-L / 2, y, z + .1 + .45 * (k + .5) / 5 + .06), (L / 2, y, z + .1 + .45 * (k + .5) / 5 + .06), .05, .08, m)
    ny = 3; nx = int(L / .125); xs = np.linspace(-L / 2 - .15, L / 2 + .15, min(nx, 400)); h = .018 * np.sign(np.sin(np.arange(len(xs)) * PI / 2 + .1)); ys = np.linspace(.0, -out - .2, 3); P = np.stack([np.stack([xs, np.full(len(xs), y), z + .22 + .47 * (-y) / out + h], -1) for y in ys], 1); b.surf(P, sheet or g['corr'], 20, flip=True); b.surf(P - [0, 0, .012], sheet or g['corr'], 20)
    if valance:
        k = int(L / .16)
        for i in range(k): x0 = -L / 2 + L * i / k; w = L / k; b.prism([(x0 + .008, 0), (x0 + .008, -.30), (x0 + w / 2, -.40), (x0 + w - .008, -.30), (x0 + w - .008, 0)], -out - .21, -out - .185, m, 'Y') if False else b.add([(x0+.006, -out-.2, z+.72), (x0+.006, -out-.2, z+.44), (x0+w/2, -out-.2, z+.34), (x0+w-.006, -out-.2, z+.44), (x0+w-.006, -out-.2, z+.72)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [2, 1, 0], [3, 2, 0], [4, 3, 0]], m)
        b.bx(-L / 2 - .1, L / 2 + .1, -out - .24, -out - .16, z + .70, z + .78, m, .01)
    if lit:
        for i in range(n):
            x = -L / 2 + L * (i + .5) / n; b.tubelight((x, -out * .5, z + .30), g['tube'], g['frame'], 1.2, 'X', 150); 
            if i % 2: fanc(b, g, x, -out * .3, z + .3)
def slab(b, m, x0, x1, y0, y1, z, t=.25, bev=.02): b.bx(x0, x1, y0, y1, z - t, z, m, bev)
def arcade(b, L, h, n, w, zs, kind, t, m, trim=None, tw=.18, extra=None, **k):
    """wall with n arched openings from the floor; returns their centres"""
    X = cs(L, n); ops = [op_arch(x, -.05, w, zs, kind, **k) for x in X] + (extra or []); b.wall(L, h, ops, t, m)
    if trim:
        for x in X: b.trim(op_arch(x, 0, w, zs, kind, **k), tw, .07, trim)
    return X
def verandah_back(b, g, L, h, n, d, wall, kinds='dwdd', ceil=True, lamp=True, col=WARM, frame=None, y=None, glass=None, trim=None):
    """rear wall of an arcade at depth d with doors and windows, floor, ceiling, fans, lamps"""
    X = cs(L, n); ops = []; K = []
    for i, x in enumerate(X):
        k = kinds[i % len(kinds)]; K.append(k); ops.append(op_rect(x, -.05, 1.5, 2.95) if k == 'd' else op_rect(x, .95, 1.7, 1.9)) if k != '-' else None
    with b.at(0, d, 0):
        b.wall(L, h, ops, .3, wall, back=False, edge=False)
        for x, k in zip(X, K):
            if k == 'd': door(b, g, x, 1.4, 2.9, .12); b.trim(op_rect(x, 0, 1.5, 2.9), .14, .05, trim or g['frame'])
            if k == 'w': b.window(x, .95, 1.7, 1.9, .15, frame or g['frame'], glass or g['win'], 3, 2, sill=trim or g['frame']); b.trim(op_rect(x, .95, 1.7, 1.9), .12, .05, trim or g['frame'])
        b.bx(-L / 2, L / 2, -.03, 0, 0, 1.0, trim or g['frame'], .01)
    b.bx(-L / 2, L / 2, 0, d, -.12, 0.0, g['floor'], 0); 
    if ceil: b.bx(-L / 2, L / 2, 0, d, h - .12, h, g['ceil'], 0)
    if lamp:
        for i, x in enumerate(X):
            if i % 2 == 0: b.tubelight((x + .9, d * .5, h - .16), g['tube'], g['frame'], 1.2, 'X', 170) if col is COOL else pend(b, g, x, d * .5, h - .12, 170, .5)
            else: fanc(b, g, x, d * .5, h - .12)
def ends(b, g, L, D, h, m, trim, wins=2, levels=((1.0, 1.9),), w=1.4, kind=None):
    """gable-end walls with windows"""
    for f in (Wt, Et):
        with f(b, L, D):
            X = cs(D * .86, wins); mk = lambda x, z, hh: op_arch(x, z, w, z + hh - w * .3, 'seg', 8, w * .25) if kind == 'seg' else op_arch(x, z, w, z + hh - w * .5, kind, 8) if kind else op_rect(x, z, w, hh); ops = [mk(x, z, hh) for x in X for z, hh in levels]; b.wall(D, h, ops, .3, m, back=False, edge=False)
            for x in X:
                for z, hh in levels: b.window(x, z, w, hh, .16, g['frame'], g['win'], 2, 3, sill=trim); b.trim(mk(x, z, hh), .13, .06, trim)

# ------------------------------------------------------------------ 1. Pune style
def stn_heritage(g):
    b = B(11); st, dr, qu = g['stone'], g['stone2'], g['stone3']; L, D = 84, 15; h1, h2 = 5.4, 10.2
    def seq(LL, n, h=h2, big=True, t=.55, back='dwdd'):  # one arcaded range, facing -Y, origin at its centre
        X = cs(LL, n); w = LL / n * .62; lo = [op_arch(x, -.05, w, 2.9, 'round', 16) for x in X]; wu = LL / n * .27; up = [op_arch(x + s * LL / n * .19, h1 + .75, wu, h1 + 2.9, 'round', 10) for x in X for s in (-1, 1)]; b.wall(LL, h, lo + up, t, st, dr)
        for x in X:
            b.voussoirs(x, 2.9, w / 2, .42, .10, 13, [qu, dr])
            for s in (-1, 1):
                b.bx(x + s * (w / 2 + .17) - .19, x + s * (w / 2 + .17) + .19, -.13, .0, 2.72, 2.92, dr, .03, 99); b.bx(x + s * (w / 2 + .17) - .17, x + s * (w / 2 + .17) + .17, -.09, 0, 0, .5, dr, .03, 99)
                xx = x + s * LL / n * .19; b.voussoirs(xx, h1 + 2.9, wu / 2, .22, .07, 7, [qu, qu]); b.window(xx, h1 + .75, wu, 2.15 + wu / 2, .30, g['frame'], g['win'], 2, 4, .05); b.bx(xx - wu / 2 - .15, xx + wu / 2 + .15, -.16, .05, h1 + .62, h1 + .75, qu, .02, 99)
            for z in (3.6,): b.lathe([(.24, 0), (.20, .05), (.10, .06), (0, .10)], qu, (0, 0, 0), 12) if False else None
        for i in range(n + 1):
            x = -LL / 2 + LL * i / n; x = min(max(x, -LL / 2 + .3), LL / 2 - .3); b.bx(x - .26, x + .26, -.14, .0, h1 + .35, h - .45, dr, .025)
            for z in np.arange(.55, h1 - .5, .62): b.bx(x - .30 - .06 * (int(z / .62) % 2), x + .30 + .06 * (int(z / .62) % 2), -.10, 0, z, z + .56, dr, .03, 99)
        verandah_back(b, g, LL, h1, n, 3.2, g['cream'], back, trim=qu)
    for sx in (-1, 1):
        with b.at(sx * 23.5, 0, 0): seq(23, 6)
        with b.at(sx * 23.5, D, 0, rz=PI): seq(23, 6, back='wdwd')
        with b.at(sx * 38.5, -1.0, 0): seq(7, 2, h2 + .5)
        with b.at(sx * 38.5, D + 1.6, 0, rz=PI): seq(7, 2, h2 + .5)
    with S(b): seq(24, 6)
    LC, DC = 24, D + 2.4
    # town entrance block: three tall arches, gallery of five windows, clock gable
    with b.at(0, DC, 0, rz=PI):
        H = 12.4; X = (-7.2, 0, 7.2); wa = 4.6; ops = [op_arch(x, -.05, wa, 4.3, 'round', 24) for x in X]; up = [op_arch(x + d, 8.0, 1.05, 10.3, 'round', 10) for x in X for d in (-1.5, 0, 1.5)]; b.wall(LC, H, ops + up, .8, st, dr)
        for x in X:
            b.voussoirs(x, 4.3, wa / 2, .62, .16, 17, [qu, dr]); b.voussoirs(x, 4.3, wa / 2 + .62, .16, .22, 17, [dr], key=1.)
            for s in (-1, 1): b.bx(x + s * (wa / 2 + .3) - .36, x + s * (wa / 2 + .3) + .36, -.24, 0, 4.0, 4.3, dr, .04, 99); b.bx(x + s * (wa / 2 + .3) - .28, x + s * (wa / 2 + .3) + .28, -.16, 0, .0, 4.0, dr, .04); b.bx(x + s * (wa / 2 + .3) - .36, x + s * (wa / 2 + .3) + .36, -.24, 0, 0, .7, dr, .04, 99)
            for d in (-1.5, 0, 1.5): b.voussoirs(x + d, 10.3, .525, .26, .09, 7, [qu, dr]); b.window(x + d, 8.0, 1.05, 2.83, .4, g['frame'], g['win'], 2, 4, .05)
            for d in (-.75, .75): column(b, qu, x + d, -.02, 2.3, .11, z=8.0)
            b.bx(x - 2.5, x + 2.5, -.5, .02, 7.35, 7.55, dr, .03); baluster(b, qu, x - 2.45, x + 2.45, -.36, 7.55, .75, .26)
            for d in (-2.0, -.7, .7, 2.0): b.prism([(-.45, 7.36), (0, 7.36), (0, 6.75), (-.12, 6.8), (-.2, 7.0), (-.4, 7.14)], x + d - .12, x + d + .12, dr, 'X')
        for x in (-11.4, -3.6, 3.6, 11.4): b.bx(x - .45, x + .45, -.30, 0, 0, H, dr, .05); b.bx(x - .55, x + .55, -.40, 0, 6.5, 6.8, qu, .04, 99); b.bx(x - .55, x + .55, -.40, 0, 0, .8, dr, .05, 99); b.bx(x - .55, x + .55, -.42, 0, H - .5, H, qu, .04, 99)
        # clock gable
        gb = [(-5.2, H), (5.2, H), (5.2, H + .9), (4.5, H + 1.2), (3.6, H + 2.6), (2.5, H + 3.3), (1.9, H + 4.4), (.8, H + 4.9), (-.8, H + 4.9), (-1.9, H + 4.4), (-2.5, H + 3.3), (-3.6, H + 2.6), (-4.5, H + 1.2), (-5.2, H + .9)]; b.prism(gb, -.12, .6, st, 'Y'); b.trim(gb, .24, .32, qu, 0); clock(b, g, 0, H + 2.7, 1.05, -.12)
        for x in (-5.2, 5.2, ): b.lathe([(.32, 0), (.34, .1), (.2, .2), (.16, .5), (.30, .75), (.30, .95), (.12, 1.15), (0, 1.5)], qu, (x, .1, H + 1.1), 14, 60)
        b.lathe([(.32, 0), (.34, .1), (.2, .2), (.16, .5), (.30, .75), (.30, .95), (.12, 1.15), (0, 1.6)], qu, (0, .2, H + 4.9), 14, 60)
        # hall behind
        verandah_back(b, g, LC, 7.2, 5, 5.0, g['cream'], 'wdddw', trim=qu)
        for x in X: bulkhead(b, g, x + 3.6, 5.2, -.3, 260); b.lamp('SPOT', (x, -7, .4), 1500, WARM, .2, (math.radians(118), 0, 0), spot=1.9) if x == 0 else None
        b.bx(-LC / 2 - 1, LC / 2 + 1, -2.4, .1, -.45, -.15, g['stone2'], .03); b.bx(-LC / 2 - .6, LC / 2 + .6, -2.0, .1, -.15, 0, g['stone2'], .03)
        P = rect(-LC / 2, 0, LC / 2, 6)
    pth = lambda x0, x1, y0, y1: rect(x0, y0, x1, y1)
    b.mould(cornice(1.5), pth(-LC / 2, LC / 2, 4, DC), qu, z=12.4 - .55); b.mould(STRING, pth(-LC / 2, LC / 2, 6, DC), qu, z=6.95)
    for s in (Wt, Et):
        with b.at(0, (DC + 4) / 2 - (DC - 4) / 2, 0), s(b, LC, DC - 4):
            b.wall(DC - 4, 12.4, [], .4, st, back=False, edge=False)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 12, sx * 35)); b.mould(cornice(1.2), [(x0, 0), (x1, 0)], dr, False, z=h2 - .3); b.mould(cornice(1.2), [(x1, D), (x0, D)], dr, False, z=h2 - .3)
        for zz, pf in ((h1 - .05, [(a * 1.6, c * 1.6) for a, c in STRING]), (h1 + .52, STRING), (0, PLINTH[:0] or STRING)):
            if zz: b.mould(pf, [(x0, 0), (x1, 0)], qu, False, z=zz); b.mould(pf, [(x1, D), (x0, D)], qu, False, z=zz)
        x0, x1 = sorted((sx * 35, sx * 42)); r_ = pth(x0, x1, -1, D + 1.6); b.mould(cornice(1.4), r_, dr, z=h2 + .2); b.mould([(a * 1.6, c * 1.6) for a, c in STRING], r_, qu, z=h1 - .05)
        with b.at((x0 + x1) / 2 - 0, D / 2 + .3 - (D + 2.6) / 2, 0): ends(b, g, 7, D + 2.6, h2 + .5, st, qu, 4, ((1.1, 2.4), (h1 + .9, 2.7)), 1.3, 'round')
        b.roof(x0, x1, -1, D + 1.6, h2 + .75, 3.4, g['tile'], cap=g['tilecap'], over=.75) if False else None
        with b.at((x0 + x1) / 2, D / 2 + .3, 0, rz=PI / 2): b.roof(-(D + 2.6) / 2, (D + 2.6) / 2, -3.5, 3.5, h2 + .75, 3.0, g['tile'], cap=g['tilecap'], over=.8)
        x0, x1 = sorted((sx * 11.5, sx * 35.5)); b.roof(x0, x1, 0, D, h2 + .1, 4.3, g['tile'], hip=(False, False), cap=g['tilecap'], over=.7)
        for x in (sx * 18, sx * 28): b.bx(x - .55, x + .55, D / 2 - .4, D / 2 + .4, h2 + 3.6, h2 + 6.0, g['brick'], .03); b.bx(x - .68, x + .68, D / 2 - .53, D / 2 + .53, h2 + 5.85, h2 + 6.05, qu, .03, 99); [b.lathe([(.13, 0), (.12, .4), (.15, .45), (.15, .5)], g['tilecap'], (x + q, D / 2, h2 + 6.05), 10) for q in (-.25, .25)]
        for x in (sx * 12.35, sx * 34.6): pipe(b, g, x, h2 - .3, -.05)
        with b.at(sx * 23.5, D, 0, rz=PI): pipe(b, g, 11.2, h2 - .3, -.05); ac(b, g, 5.9, h1 + 1.0, -.14); ac(b, g, -2.0, h1 + 1.0, -.14)
    b.roof(-12, 12, 4, DC, 12.4, 4.6, g['tile'], cap=g['tilecap'], over=.55); b.bx(-12, 12, .5, 4.6, h1, h2 + .1, g['cream'], 0); b.roof(-12, 12, 0, 5, h2 + .1, 1.5, g['tile'], hip=(False, False), cap=g['tilecap'], over=.6); b.mould(cornice(1.2), [(-12, 0), (12, 0)], dr, False, z=h2 - .3); b.mould([(a * 1.6, c * 1.6) for a, c in STRING], [(-12, 0), (12, 0)], qu, False, z=h1 - .05)
    with b.at(0, -.7, 0): canopy(b, g, 66, 4.75, 3.2, 18, g['steelr'])
    finish(b, 'stn_heritage')

# ------------------------------------------------------------------ 2. Madurai: Pandya temple language
def stn_madurai(g):
    b = B(22); cr, wh, te, oc = g['cream'], g['white'], g['terra'], g['ochre']; L, D = 78, 16; h1, h2 = 4.9, 9.0
    def rng(LL, n, town):
        X = cs(LL, n); bw = LL / n; b.wall(LL, h2 + .1, [op_rect(x, -.05, bw - .55, h1 - .55) for x in X] + [op_arch(x, h1 + .95, bw * .42, h1 + 2.7, 'ogee', 14) for x in X], .5, cr)
        for i in range(n + 1): column(b, oc if False else wh, min(max(-LL / 2 + bw * i, -LL / 2 + .4), LL / 2 - .4), -.55, h1 - .35, .24, 'temple', te)
        for x in X:
            b.window(x, h1 + .95, bw * .42, 1.75 + bw * .25, .25, g['woodp'], g['win'], 2, 3, .05); b.trim(op_arch(x, h1 + .95, bw * .42, h1 + 2.7, 'ogee', 14), .16, .08, te); b.bx(x - bw * .3, x + bw * .3, -.22, .02, h1 + .80, h1 + .95, wh, .02, 99); b.lathe([(.13, 0), (.10, .10), (.04, .16), (0, .26)], te, (x, -.06, h1 + 2.7 + bw * .25), 8, 60)
        for i in range(n + 1): x = min(max(-LL / 2 + bw * i, -LL / 2 + .2), LL / 2 - .2); b.bx(x - .20, x + .20, -.13, 0, h1 + .3, h2 - .1, wh, .02); b.bx(x - .27, x + .27, -.20, 0, h2 - .55, h2 - .40, te, .02, 99); b.bx(x - .27, x + .27, -.20, 0, h1 + .5, h1 + .65, te, .02, 99)
        b.bx(-LL / 2, LL / 2, -.95, .0, h1 - .36, h1 + .02, wh, .02)
        verandah_back(b, g, LL, h1 - .4, n, 3.6, wh, 'dwdw' if town else 'wddw', trim=te)
    LW = 27
    for sx in (-1, 1):
        with b.at(sx * (9 + LW / 2), 0, 0): rng(LW, 7, False)
        with b.at(sx * (9 + LW / 2), D, 0, rz=PI): rng(LW, 7, True)
        x0, x1 = sorted((sx * 9, sx * 36))
        for zz, sc in ((h1 + .02, 1.5), (h2, 1.25)): b.mould(kapota(sc), [(x0, 0), (x1, 0)], te if zz < h2 else wh, False, z=zz); b.mould(kapota(sc), [(x1, D), (x0, D)], te if zz < h2 else wh, False, z=zz)
        # kudu (horseshoe) dormers on the eaves
        for yy, rz in ((0, 0), (D, PI)):
            for x in cs(LW, 7):
                with b.at(sx * (9 + LW / 2) + x, yy, h2 + .10, rz=rz): q = [(.34 * math.cos(t) * (1 + .2 * math.sin(2 * t) ** 2), .42 * math.sin(t)) for t in np.linspace(0, PI, 11)]; b.prism(q, -.80, -.1, wh, 'Y', 40); b.trim(q, .10, .07, te, -.80); b.lathe([(.05, 0), (.03, .1), (0, .22)], te, (0, -.8, .50), 6)
                with b.at(sx * (9 + LW / 2) + x, yy, 0, rz=rz): pass
        parapet(b, cr, te, x0, 0, x1, D, h2 + .5, .75, .2, LW / 7)
        slab(b, g['conc'], x0, x1, .1, D - .1, h2 + .5)
        # end pavilion with its own sala roof
        e0, e1 = sorted((sx * 36, sx * 39.6)); b.bx(e0, e1, -.5, D + .5, 0, h2 + 1.2, cr, .03); b.mould(kapota(1.4), rect(e0, -.5, e1, D + .5), te, z=h1); b.mould(kapota(1.4), rect(e0, -.5, e1, D + .5), wh, z=h2 + .9); b.mould(PLINTH, rect(e0, -.5, e1, D + .5), te)
        for yy, rz in ((-.5, 0), (D + .5, PI)):
            with b.at((e0 + e1) / 2, yy, 0, rz=rz):
                for zz in (1.2, h1 + 1.0): q = op_arch(0, zz, 1.5, zz + 2.0, 'ogee', 14); b.window(0, zz, 1.5, 2.0, -.03, g['woodp'], g['win'], 2, 3); b.trim(q, .2, .16, te); b.prism(q[1:-0 or None][1:], -.05, .0, te, 'Y') if False else None; b.bx(-.95, .95, -.2, 0, zz - .14, zz, wh, .02, 99)
                for s in (-1, 1): b.bx(s * 1.45 - .2, s * 1.45 + .2, -.14, 0, .6, h2 + .9, wh, .02)
        with b.at((e0 + e1) / 2, D / 2, 0, rz=PI / 2):
            for k, w in ((0, 1.0), (1, .72)): b.box((D * .9 * w, 3.0 * w, 1.3), (0, 0, h2 + 1.9 + k * 1.45), cr, .03); b.mould(kapota(.8), rect(-D * .45 * w, -1.5 * w, D * .45 * w, 1.5 * w), te if k else wh, z=h2 + 2.4 + k * 1.45)
            sala(b, wh, te, -D * .28, D * .28, 0, h2 + 4.6, 1.05, g['gold'], 3)
    # central gateway: gopuram interpretation
    Wc, y0, y1 = 18, -.6, D + 3.2; H = 11.4
    for rz, yy, town in ((0, y0, False), (PI, y1, True)):
        with b.at(0, yy, 0, rz=rz):
            X = (-6, 0, 6); wa = (3.4, 5.0, 3.4); ops = [op_rect(x, -.05, w, 5.6) for x, w in zip(X, wa)] + [op_arch(x, 8.0, 1.3, 9.6, 'ogee', 14) for x in (-7, -5, -2.0, 0, 2.0, 5, 7)]; b.wall(Wc, H, ops, .8, cr)
            for x, w in zip(X, wa): b.trim(op_rect(x, 0, w, 5.6), .30, .14, te); b.bx(x - w / 2 - .5, x + w / 2 + .5, -.32, 0, 5.75, 6.0, wh, .03)
            for x in (-7, -5, -2.0, 0, 2.0, 5, 7): b.window(x, 8.0, 1.3, 2.3, .4, g['woodp'], g['win'], 2, 3); b.trim(op_arch(x, 8.0, 1.3, 9.6, 'ogee', 14), .16, .10, te)
            for x in (-8.55, -3.65, 3.65, 8.55): column(b, wh, x, -.75, 6.0, .36, 'temple', te)
            for x in (-8.55, -3.65, 3.65, 8.55, -1.0, 1.0): b.bx(x - .22, x + .22, -.16, 0, 7.75, H - .2, wh, .025)
            b.bx(-9, 9, -1.2, 0, 6.0, 6.35, wh, .03); verandah_back(b, g, Wc, 5.95, 3, 5.0, wh, 'ddd', trim=te)
            for x in (-6, 0, 6): b.lamp('AREA', (x, 2.2, 5.7), 420, WARM, 1.5)
            if town:
                b.bx(-9.6, 9.6, -3.2, 0, -.3, -.15, g['stone2'], .03); b.bx(-9.2, 9.2, -2.6, 0, -.15, 0, g['stone2'], .03)
                for x in (-3.65, 3.65): bulkhead(b, g, x, 4.0, -1.0, 240)
                b.lamp('SPOT', (-9, -10, .5), 2600, (1, .78, .5), .3, (math.radians(125), 0, math.radians(-25)), spot=1.3); b.lamp('SPOT', (9, -10, .5), 2600, (1, .78, .5), .3, (math.radians(125), 0, math.radians(25)), spot=1.3)
    for s in (Wt, Et):
        with b.at(0, y0 + 0, 0), s(b, Wc, y1 - y0): b.wall(y1 - y0, H, [], .3, cr, back=False, edge=False)
    R = rect(-9, y0, 9, y1); b.mould(kapota(1.5), R, te, z=6.35); b.mould(kapota(1.9), R, wh, z=H - .3); b.mould(PLINTH, [(9, y1 - 6), (9, y1), ], te, False)
    slab(b, g['conc'], -9, 9, y0, y1, H + .4); parapet(b, cr, te, -9, y0, 9, y1 - 9.2, H + .4, .7, .2, 3)
    # tiers over the town entrance
    z = H + .35; w, d = 15.6, 7.6; yc = y1 - 4.6
    for k in range(4):
        hh = 2.15 - k * .18; b.box((w, d, hh), (0, yc, z + hh / 2), cr, .03); b.mould(STRING, rect(-w / 2, yc - d / 2, w / 2, yc + d / 2), te, z=z + .05)
        for rz, oy, W2 in ((0, -d / 2, w), (PI, d / 2, w), (PI / 2, 0, d), (-PI / 2, 0, d)):
            ox = 0 if abs(rz) in (0, PI) else (w / 2 if rz > 0 else -w / 2)
            with b.at(ox, yc + oy, z, rz=rz):
                n = max(3, int(W2 / 1.75)) | 1
                for i, x in enumerate(cs(W2 * .97, n)):
                    mid = i == n // 2; ww = .62 if not mid else 1.1; q = op_arch(x, .35, ww, hh * .62, 'ogee', 10)
                    b.box((ww + .5, .34, hh * .86), (x, -.10, hh * .45), wh if (i + k) % 2 else oc, .03, div=99); b.window(x, .35, ww, hh * .5, -.30, g['woodp'], g['win'], 1, 2, .04, .05); b.trim(q, .12, .12, te, -.27)
                    for s in (-1, 1): b.lathe([(.07, 0), (.055, .06), (.055, hh * .62), (.09, hh * .68), (.09, hh * .72)], te, (x + s * (ww / 2 + .28), -.32, .12), 8)
                    kq = [((ww * .5 + .1) * math.cos(t) * (1 + .2 * math.sin(2 * t) ** 2), (ww * .45 + .2) * math.sin(t)) for t in np.linspace(0, PI, 11)]
                    with b.at(x, 0, hh + .16): b.prism(kq, -.62, 0, wh, 'Y', 40); b.trim(kq, .10, .08, te, -.62); b.lathe([(.06, 0), (.09, .06), (.03, .14), (0, .3)], g['gold'], (0, -.45, ww * .45 + .2), 8)
        b.mould(kapota(1.0 - k * .08), rect(-w / 2, yc - d / 2, w / 2, yc + d / 2), wh if k % 2 else te, z=z + hh - .28); z += hh + .18; w -= 2.0; d -= 1.05
    b.box((w * .94, d * .8, .8), (0, yc, z + .4), oc, .03); b.mould(kapota(.7), rect(-w * .47, yc - d * .4, w * .47, yc + d * .4), te, z=z + .55); sala(b, wh, te, -w * .47, w * .47, yc, z + 1.0, 1.9, g['gold'], 5)
    # names: Tamil first, then Hindi and English
    with b.at(0, y1 + .16, 0, rz=PI):
        pass
    for rz, yy in ((PI, y1 + .72), (0, y0 - .72)):
        with b.at(0, yy, 0, rz=rz): b.bx(-8.0, 8.0, -.12, .1, 6.62, 7.62, g['maroon'], .02); b.trim(op_rect(0, 6.62, 16.0, 1.0), .08, .05, g['gold'], -.12); b.bx(-8.0, 8.0, .1, .7, 6.5, 6.62, wh, 0); [b.bx(x - .08, x + .08, .1, .7, 6.6, 7.5, g['dframe'], 0, 9) for x in (-7, -3.5, 0, 3.5, 7)]
    IT = [('மதுரை சந்திப்பு', 'ta', 1.), ('मदुरै जंक्शन', 'hi', .95), ('MADURAI JUNCTION', 'latin', .82)]; b.signs(y1 + .84, 6.62, 1.0, 15.8, IT, g['letw'], .85)
    with b.at(0, -.55, 0): canopy(b, g, 70, 5.3, 3.4, 16, g['steel'])
    for x, y in ((-30, 5), (-28, 9), (24, 6), (30, 10)): tank(b, g, x, y, h2 + .5)
    dish(b, g, 20, 5, h2 + .5); finish(b, 'stn_madurai')

# ------------------------------------------------------------------ 3. Tiruchchirappalli: Indo-Gothic
def stn_trichy(g):
    b = B(33); br, wh, cr = g['brick'], g['white'], g['cream']; L, D = 84, 15; h1, h2 = 5.0, 9.6
    def rng(LL, n, town):
        X = cs(LL, n); bw = LL / n; b.wall(LL, h2 + .1, [op_arch(x, -.05, bw * .68, 2.7, 'pointed', 14) for x in X] + [op_arch(x + s * bw * .22, h1 + .8, bw * .30, h1 + 2.4, 'pointed', 10) for x in X for s in (-1, 1)], .5, br, wh)
        for x in X:
            b.trim(op_arch(x, 0, bw * .68, 2.7, 'pointed', 14), .26, .09, wh)
            for s in (-1, 1):
                xx = x + s * bw * .22; b.window(xx, h1 + .8, bw * .30, 1.6 + bw * .24, .22, g['frame'], g['win'], 2, 3, .05); b.trim(op_arch(xx, h1 + .8, bw * .30, h1 + 2.4, 'pointed', 10), .13, .07, wh); b.bx(xx - bw * .19, xx + bw * .19, -.15, .02, h1 + .68, h1 + .8, wh, .02, 99)
            b.lathe([(.26, 0), (.26, .05), (.20, .06), (.18, .02), (0, .02)], wh, (0, 0, 0), 14) if False else None
        for i in range(n + 1): x = min(max(-LL / 2 + bw * i, -LL / 2 + .25), LL / 2 - .25); b.bx(x - .25, x + .25, -.22, 0, 0, h1 - .2, wh, .03); b.bx(x - .33, x + .33, -.30, 0, 0, .7, g['stone2'], .03, 99); b.bx(x - .18, x + .18, -.14, 0, h1 + .3, h2 - .3, wh, .02); b.lathe([(.20, 0), (.22, .08), (.12, .16), (.18, .4), (.20, .5), (.06, .8), (0, 1.1)], wh, (x, .10, h2 + 1.35), 7, 60)
        for z in (1.6, 3.9, h1 + 1.5, h1 + 3.4): b.bx(-LL / 2, LL / 2, -.012, .0, z, z + .18, wh, 0) if False else None
        verandah_back(b, g, LL, h1, n, 3.3, cr, 'dwdw' if town else 'wddw', trim=wh)
        # battlemented parapet
        k = int(LL / 1.05)
        for i in range(k): x = -LL / 2 + LL * (i + .5) / k; b.bx(x - .30, x + .30, 0, .28, h2 + .95, h2 + 1.35, br, .02, 99); b.bx(x - .35, x + .35, -.05, .33, h2 + 1.35, h2 + 1.44, wh, .02, 99)
        b.bx(-LL / 2, LL / 2, 0, .28, h2, h2 + .95, br, 0); b.bx(-LL / 2, LL / 2, -.05, .33, h2 + .90, h2 + .98, wh, .015)
    for sx in (-1, 1):
        with b.at(sx * 25, 0, 0): rng(28, 7, False)
        with b.at(sx * 25, D, 0, rz=PI): rng(28, 7, True)
        x0, x1 = sorted((sx * 11, sx * 39))
        for zz, sc in ((h1 - .1, 1.0), (h2 - .3, 1.3)): b.mould(cornice(sc), [(x0, 0), (x1, 0)], wh, False, z=zz); b.mould(cornice(sc), [(x1, D), (x0, D)], wh, False, z=zz)
        slab(b, g['conc'], x0, x1, .2, D - .2, h2 + .3); e0, e1 = sorted((sx * 39, sx * 43))
        # end towers, octagonal turret with ribbed dome
        b.bx(e0, e1, -.8, 3.2, 0, 11.4, br, .03); b.bx(e0, e1, D - 3.2, D + .8, 0, 11.4, br, .03); b.bx(e0 + .3, e1 - .3, 3, D - 3, 0, h2, cr, 0)
        for y0, y1 in ((-.8, 3.2), (D - 3.2, D + .8)):
            R = rect(e0, y0, e1, y1); b.mould(PLINTH, R, g['stone2']); b.mould(cornice(1.0), R, wh, z=h1 - .1); b.mould(cornice(1.5), R, wh, z=10.9); cx, cy = (e0 + e1) / 2, (y0 + y1) / 2
            for ox, oy in ((0, 0), (1, 0), (1, 1), (0, 1)): b.bx((e0, e1)[ox] - .3, (e0, e1)[ox] + .3, (y0, y1)[oy] - .3, (y0, y1)[oy] + .3, 0, 10.9, wh, .03); b.lathe([(.26, 0), (.28, .1), (.14, .2), (.24, .5), (.26, .65), (.07, 1.0), (0, 1.4)], wh, ((e0 + e1) / 2 + (ox * 2 - 1) * 1.75, (y0 + y1) / 2 + (oy * 2 - 1) * 1.75, 11.5), 12, 60)
            for rz, dx, dy in ((0, 0, -2), (PI, 0, 2), (PI / 2, 2, 0), (-PI / 2, -2, 0)):
                with b.at(cx + dx, cy + dy, 0, rz=rz):
                    for zz, hh in ((1.0, 2.0), (h1 + 1.0, 2.2)): b.window(0, zz, 1.3, hh + .8, -.03, g['frame'], g['win'], 2, 3); b.trim(op_arch(0, zz, 1.3, zz + hh, 'pointed', 12), .3, .16, wh); b.bx(-1.0, 1.0, -.2, 0, zz - .14, zz, wh, .02, 99)
            chhatri(b, g, cx, cy, 11.6, 1.25, wh, g['terra'])
    # centre block
    Wc, y0, y1 = 22, -.5, D + 3.4; H = 12.0
    for rz, yy in ((0, y0), (PI, y1)):
        with b.at(0, yy, 0, rz=rz):
            X = (-7.2, 0, 7.2); wa = (3.8, 6.0, 3.8); ops = [op_arch(x, -.05, w, 3.6 if w < 5 else 2.0, 'pointed', 20) for x, w in zip(X, wa)] + [op_arch(x, 8.4, 1.0, 10.1, 'pointed', 12) for x in (-8.4, -7.2, -6.0, -2.4, -1.2, 0, 1.2, 2.4, 6.0, 7.2, 8.4)]; b.wall(Wc, H, ops, .8, br, wh)
            for x, w in zip(X, wa): zs = 3.6 if w < 5 else 2.0; b.trim(op_arch(x, 0, w, zs, 'pointed', 20), .34, .16, wh); b.trim(op_arch(x, 0, w + .95, zs, 'pointed', 20), .14, .10, g['terra'])
            for x in (-8.4, -7.2, -6.0, -2.4, -1.2, 0, 1.2, 2.4, 6.0, 7.2, 8.4): b.window(x, 8.4, 1.0, 2.45, .35, g['frame'], g['win'], 2, 3, .05); b.trim(op_arch(x, 8.4, 1.0, 10.1, 'pointed', 12), .12, .09, wh)
            for x in (-10.6, -4.2, 4.2, 10.6): b.bx(x - .42, x + .42, -.45, 0, 0, H - .3, wh, .04); b.bx(x - .55, x + .55, -.6, 0, 0, .9, g['stone2'], .04, 99); b.bx(x - .5, x + .5, -.55, 0, 6.35, 6.65, wh, .03, 99); b.lathe([(.34, 0), (.36, .12), (.20, .25), (.32, .65), (.34, .85), (.1, 1.4), (0, 2.0)], wh, (x, .1, H + 1.4), 12, 60)
            verandah_back(b, g, Wc, 6.6, 3, 4.6, cr, 'ddd', trim=wh); k = 21
            for i in range(k): x = -11 + 22 * (i + .5) / k; b.bx(x - .32, x + .32, 0, .3, H + .9, H + 1.35, br, .02, 99); b.bx(x - .38, x + .38, -.05, .35, H + 1.35, H + 1.45, wh, .02, 99)
            b.bx(-11, 11, 0, .3, H, H + .9, br, 0); b.bx(-11, 11, -.05, .35, H + .85, H + .94, wh, .015)
            gb = [(-4.2, H + .9), (4.2, H + .9), (4.2, H + 1.9), (3.1, H + 1.9), (3.1, H + 2.9), (2.0, H + 2.9), (2.0, H + 3.9), (.9, H + 3.9), (.9, H + 4.6), (-.9, H + 4.6), (-.9, H + 3.9), (-2.0, H + 3.9), (-2.0, H + 2.9), (-3.1, H + 2.9), (-3.1, H + 1.9), (-4.2, H + 1.9)]; b.prism(gb, -.05, .5, br, 'Y', 10); b.trim(gb, .16, .12, wh, 0); clock(b, g, 0, H + 2.5, .95, -.05)
            for x in (-4.2, 4.2): bulkhead(b, g, x, 4.4, -.5, 260)
            if rz: b.lamp('SPOT', (-10, -11, .5), 2600, (1, .8, .55), .3, (math.radians(120), 0, math.radians(-22)), spot=1.4); b.lamp('SPOT', (10, -11, .5), 2600, (1, .8, .55), .3, (math.radians(120), 0, math.radians(22)), spot=1.4); b.bx(-11.6, 11.6, -2.8, 0, -.35, -.17, g['stone2'], .03); b.bx(-11.2, 11.2, -2.2, 0, -.17, 0, g['stone2'], .03)
    for s in (Wt, Et):
        with b.at(0, y0, 0), s(b, Wc, y1 - y0): b.wall(y1 - y0, H, [], .3, br, back=False, edge=False)
    R = rect(-11, y0, 11, y1); b.mould(cornice(1.7), R, wh, z=H - .45); b.mould(cornice(1.1), R, wh, z=6.75); slab(b, g['conc'], -11, 11, y0 + .2, y1 - .2, H + .2)
    chhatri(b, g, 0, D / 2 + 1.5, H + .2, 2.6, wh, g['terra'], 12, base=1.6)
    for s in (-1, 1): chhatri(b, g, s * 8.6, y1 - 2.2, H + .2, 1.3, wh, g['terra'], base=1.3)
    b.bx(-10, 10, y1 + .02, y1 + .60, 7.12, 7.24, wh, .02); b.bx(-9.8, 9.8, y1 + .44, y1 + .56, 7.24, 8.2, g['maroon'], .02); b.bx(-9.9, 9.9, y1 + .40, y1 + .60, 8.2, 8.3, wh, .02)
    b.signs(y1 + .56, 7.24, .96, 19.4, [('திருச்சிராப்பள்ளி சந்திப்பு', 'ta', 1.), ('तिरुच्चिराप्पल्ली जंक्शन', 'hi', .95), ('TIRUCHCHIRAPPALLI JN', 'latin', .84)], g['letw'], .8)
    with b.at(0, -.3, 0): canopy(b, g, 76, 5.4, 3.6, 18, g['steelr'])
    for x, y in ((-30, 6), (28, 8)): tank(b, g, x, y, h2 + .3)
    finish(b, 'stn_trichy')
def chhatri(b, g, x, y, z, r, m, md, n=8, base=.5):
    """domed kiosk: base, slender columns, arched frieze, chajja, ribbed dome, finial"""
    with b.at(x, y, z):
        b.lathe([(r * 1.15, 0), (r * 1.15, base * .8), (r * 1.22, base * .85), (r * 1.22, base), (0, base)], m, seg=n, crease=20); h = r * 1.5
        for i in range(n): a = TAU * (i + .5) / n; column(b, m, math.cos(a) * r * .98, math.sin(a) * r * .98, h, r * .075, z=base)
        b.lathe([(r * .86, base + h), (r * 1.06, base + h), (r * 1.06, base + h + r * .22), (r * 1.10, base + h + r * .24), (r * 1.42, base + h + r * .16), (r * 1.42, base + h + r * .20), (r * 1.05, base + h + r * .36), (r * 1.05, base + h + r * .5)], m, seg=n * 2, crease=20)
        for i in range(n):
            a = TAU * i / n
            with b.at(math.cos(a) * r * .985, math.sin(a) * r * .985, base + h - r * .42, rz=a + PI / 2): w = TAU * r / n * .86; q = [(-w / 2, r * .44), (-w / 2, 0)] + [(w / 2 * math.cos(t), r * .34 * math.sin(t) ** .8) for t in np.linspace(PI, 0, 9)] + [(w / 2, r * .44)]; b.prism(q, -.05, .05, m, 'Y', 30)
        z0 = base + h + r * .5; dm = [(r * 1.0, z0), (r * 1.08, z0 + r * .15), (r * 1.09, z0 + r * .32), (r * 1.0, z0 + r * .58), (r * .8, z0 + r * .86), (r * .52, z0 + r * 1.08), (r * .24, z0 + r * 1.22), (r * .10, z0 + r * 1.32)]; b.lathe(dm, md, seg=48, crease=60, flute=lambda t: 1 + .025 * abs(math.sin(t * 8)) - .012)
        b.lathe([(r * 1.02, z0 - r * .04), (r * 1.12, z0 + .0), (r * 1.02, z0 + r * .06)], m, seg=24); b.lathe([(r * .3, z0 + r * 1.2), (r * .34, z0 + r * 1.25), (r * .12, z0 + r * 1.34)], m, seg=16, crease=60); kalash(b, g['gold'], 0, 0, z0 + r * 1.3, r * .5); b.lamp('POINT', (0, 0, base + h * .6), 60 * r, WARM, .2)

PARTS = {}
def main():
    import bld_stations2 as p2
    want = [a for a in sys.argv[1:] if a.startswith('stn_')]; samples = 8 if want else 16
    global finish; f0 = finish; mk = lambda b, name, **k: f0(b, name, samples, **k)
    finish = mk; p2.finish = mk; reset(5); g = M(); P = dict(stn_heritage=stn_heritage, stn_madurai=stn_madurai, stn_trichy=stn_trichy, **p2.PARTS)
    for k, f in P.items():
        if not want or k in want:
            try: f(g)
            except Exception: import traceback; print('FAILED', k, flush=True); traceback.print_exc()
    export('bld_stations' if not want else '_bld_' + want[0])
if __name__ == '__main__': sys.modules['bld_stations'] = sys.modules['__main__']; main()
