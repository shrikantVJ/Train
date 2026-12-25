"""Landmarks between Guntakal and Mumbai. Owner: lm_deccan agent. Original, artistic interpretations; sizes from typical published figures (approx).
Every node: EMPTY at the ground centre, +Z up, best side faces -Y in Blender (= +Z in three.js). wind_turbine has a child EMPTY `rotor` whose local X axis is the
shaft: spin it with rotor.rotation.x.
Run all: tools/slot.sh python3 blender/assets/lm_deccan.py      One part: ... lm_deccan.py wind_turbine"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm_deccan_lib import *
WARM = (1, .78, .5); SOD = (1, .62, .28); COOL = (.82, .93, 1)

def M():
    g = {}
    def a(k, n, c, r=.7, me=0., **kw): g[k] = mat(n, c, r, me, **kw)
    a('white', 'T_plaster__limewash', (1., .98, .93), .8); a('cream', 'T_plaster__cream', '#ecd9ae', .8); a('saffron', 'T_plaster__saffron', '#d9772b', .8); a('yellow', 'T_plaster__yellow', '#e3b555', .8); a('blue', 'T_plaster__blue', '#5f8fae', .8); a('red', 'T_plaster__red', '#a63a2a', .8); a('green', 'T_plaster__green', '#1f6b4a', .8); a('stone', 'T_stone_masonry__fort', (.85, .76, .66), .9); a('basalt', 'T_stone_masonry__basalt', (.60, .58, .56), .9); a('dressed', 'T_granite__dressed', (.60, .56, .52), .75); a('boulder', 'T_rock_granite__boulder', (.86, .74, .64), .9)
    a('conc', 'T_concrete__structure', (.74, .72, .68), .9); a('concw', 'T_concrete_worn__old', (.62, .60, .56), .9); a('dust', 'T_concrete_worn__cement_dust', (.70, .67, .61), .95); a('steel', 'T_painted_metal__steel', '#7d858a', .5); a('steelb', 'T_painted_metal__blue', '#3f6485', .5); a('steely', 'T_painted_metal__yellow', '#d2a52c', .5); a('steelr', 'T_painted_metal__redoxide', '#7a3427', .6); a('steelw', 'T_painted_metal__white', '#dfe0dd', .4); a('galv', 'T_aluminium__galvanised', (.72, .74, .75), .42, .75); a('sheet', 'T_corrugated_metal__clad', (.56, .61, .63), .55, .2); a('sheetb', 'T_corrugated_metal__bluec', (.36, .50, .62), .55); a('rust', 'T_rust__sheet', (.8, .7, .62), .8); a('asb', 'T_corrugated_metal__asbestos', (.46, .455, .43), .9); a('brick', 'T_brick_red__stack', (.95, .82, .75), .85); a('grav', 'T_gravel__pile', (.75, .70, .62), .95); a('dark', 'T_painted_metal__dark', '#2b2e31', .5)
    a('gold', 'GOLD_kalash', (.83, .56, .18), .28, 1.); a('gfrp', 'GFRP_white', '#dcdfe0', .35); a('gfrpr', 'GFRP_red', '#b8321f', .4); a('coal', 'COAL_heap', (.018, .018, .02), .85); a('water', 'WATER_reservoir', (.03, .06, .06), .06, 0, spec=.9); a('flag', 'CLOTH_saffron', '#e8731a', .85); a('flagg', 'CLOTH_green', '#14724a', .85); a('bagasse', 'BAGASSE_heap', '#b79a63', .95); a('dome', 'T_plaster__dome', (1., .985, .95), .6); a('wood', 'T_wood_planks__door', (.45, .32, .22), .7)
    a('tube', 'EMIT_tube', (.9, .92, .95), .4, emit=(.86, .95, 1), emit_strength=7); a('sod', 'EMIT_sodium', (.95, .8, .5), .4, emit=(1, .62, .26), emit_strength=9); a('redl', 'EMIT_aviation_red', (.6, .04, .03), .4, emit=(1, .05, .03), emit_strength=14); a('greenl', 'EMIT_green', (.05, .5, .25), .4, emit=(.1, 1, .45), emit_strength=3)
    g['win'] = windows_mat('warm', 1.8); g['winc'] = windows_mat('cool', 1.8); return g

# ------------------------------------------------------------------ small industrial kit
def ladder(b, m, x, y, z0, z1, cage=True, rz=0):
    with b.at(x, y, 0, rz=rz):
        for s in (-.22, .22): b.tube([(s, 0, z0), (s, 0, z1 + 1)], .025, m, 5)
        for z in np.arange(z0 + .3, z1, .6): b.tube([(-.22, 0, z), (.22, 0, z)], .012, m, 4, False)
        if cage:
            for z in np.arange(z0 + 2.4, z1, 2.4): b.tube([(-.32, 0, z), (-.36, -.45, z), (0, -.72, z), (.36, -.45, z), (.32, 0, z)], .015, m, 4, False)
            for s in ((-.36, -.45), (0, -.72), (.36, -.45)): b.tube([(s[0], s[1], z0 + 2.4), (s[0], s[1], z1 + .9)], .012, m, 4, False)
def rail(b, m, pts, z, h=1.1, closed=False, step=2.4, r=.025):
    p = [np.array(q, float) for q in pts]; p = p + p[:1] if closed else p
    for zz in (h, h * .55): b.tube([(*q, z + zz) for q in p], r, m, 5)
    for a, c in zip(p[:-1], p[1:]):
        n = max(1, int(np.linalg.norm(c - a) / step))
        for i in range(n + 1): q = a + (c - a) * i / n; b.tube([(*q, z), (*q, z + h)], r, m, 4, False)
def deck(b, m, mr, x0, x1, y0, y1, z, t=.12): b.bx(x0, x1, y0, y1, z - t, z, m, .0); rail(b, mr, rect(x0 + .05, y0 + .05, x1 - .05, y1 - .05), z, closed=True)
def frame(b, m, x0, x1, y0, y1, zs, nx=2, ny=2, w=.35, brace=True, mb=None):
    """braced steel or concrete tower frame"""
    mb = mb or m; X = np.linspace(x0, x1, nx + 1); Y = np.linspace(y0, y1, ny + 1)
    for x in X:
        for y in Y:
            if x in (X[0], X[-1]) or y in (Y[0], Y[-1]): b.bx(x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0, zs[-1], m, .02, 6)
    for z in zs:
        for y in (y0, y1): b.bx(x0, x1, y - w * .35, y + w * .35, z - w, z, m, 0, 9)
        for x in (x0, x1): b.bx(x - w * .35, x + w * .35, y0, y1, z - w, z, m, 0, 9)
    if brace:
        zz = [0] + list(zs)
        for k, (a, c) in enumerate(zip(zz[:-1], zz[1:])):
            for y in (y0, y1): i = k % nx; b.beam((X[i], y, a), (X[i + 1], y, c - w), .14, .14, mb); b.beam((X[i + 1], y, a), (X[i], y, c - w), .14, .14, mb)
            for x in (x0, x1): i = k % ny; b.beam((x, Y[i], a), (x, Y[i + 1], c - w), .14, .14, mb)
def gallery(b, m, ms, a, c, w=2.6, h=2.5, legs=4, win=None):
    """enclosed conveyor gallery between two points on lattice trestles"""
    a, c = np.array(a, float), np.array(c, float); d = c - a; L = np.linalg.norm(d); u = d / L; rz = math.atan2(d[1], d[0]); hyp = math.hypot(d[0], d[1])
    with b.at(*a, rz=rz):
        s = d[2] / hyp; P = lambda x, y, z: (x, y, x * s + z); nx = max(2, int(hyp / 4)); X = np.linspace(0, hyp, nx + 1); pr = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .8), (0, h * 1.05), (-w / 2, h * .8)]; b.surf(np.stack([np.array([P(x, y, z) for y, z in pr]) for x in X]), m, 20) if False else b.surf(np.stack([np.array([P(x, y, z) for x in X]) for y, z in pr], 0), m, 20, True, flip=True)
        for sg in (-1, 1):
            if win:
                for x0, x1 in zip(X[:-1], X[1:]):
                    q = [P(x0 + .8, sg * (w / 2 + .02), h * .42), P(x1 - .8, sg * (w / 2 + .02), h * .42), P(x1 - .8, sg * (w / 2 + .02), h * .66), P(x0 + .8, sg * (w / 2 + .02), h * .66)]; b.add(q, [[0, 1, 2, 3]] if sg < 0 else [[3, 2, 1, 0]], win, uv=np.array([(.02, .52), (.23, .52), (.23, .9), (.02, .9)]))
            for x0, x1 in zip(X[:-1], X[1:]): b.beam(P(x0, sg * (w / 2 + .06), -.1), P(x1, sg * (w / 2 + .06), h * .8), .1, .1, ms) if False else None
            b.beam(P(0, sg * w * .5, -.25), P(hyp, sg * w * .5, -.25), .2, .4, ms)
        for i in range(1, legs + 1):
            x = hyp * i / (legs + .6); zt = x * s - .4; zb = -a[2]
            if zt - zb < 2: continue
            for sg in (-1, 1): b.beam((x, sg * (w * .5 + (zt - zb) * .07), zb), (x, sg * w * .45, zt), .28, .28, ms)
            n = max(1, int((zt - zb) / 4.5)); yy = lambda z: w * .45 + (zt - z) * .07
            for k in range(n): z0 = zb + (zt - zb) * k / n; z1 = zb + (zt - zb) * (k + 1) / n; b.beam((x, -yy(z0), z0), (x, yy(z1), z1), .12, .12, ms); b.beam((x, yy(z0), z0), (x, -yy(z1), z1), .12, .12, ms)
def stack(b, h, r0, r1, m, mb=None, bands=0, x=0, y=0, seg=40, plat=2, g=None, light=True):
    """tapered chimney with banding, platforms, ladder, flue lip and aviation lights"""
    R = lambda z: r1 + (r0 - r1) * (1 - z / h) ** 1.35; z0 = h * (1 - .055 * bands) if bands else h
    with b.at(x, y, 0):
        b.lathe([(R(z), z) for z in np.linspace(0, z0, 18)], m, seg=seg)
        for k in range(bands): a = z0 + (h - z0) * k / bands; c = z0 + (h - z0) * (k + 1) / bands; b.lathe([(R(a), a), (R((a + c) / 2), (a + c) / 2), (R(c), c)], mb if k % 2 == (bands + 1) % 2 else g['steelw'], seg=seg)
        b.lathe([(R(h), h), (R(h) + .12, h + .02), (R(h) + .12, h + .35), (R(h) - .35, h + .35), (R(h) - .4, h - 4)], g['dark'], seg=seg)
        for i in range(plat):
            z = h * (.97 - i * .30); q = R(z); b.lathe([(q, z - .2), (q + 1.1, z - .1), (q + 1.1, z), (q, z)], g['galv'], seg=seg // 2, crease=20)
            for zz in (.55, 1.1): b.tube([(math.cos(t) * (q + 1.05), math.sin(t) * (q + 1.05), z + zz) for t in np.linspace(0, TAU, 25)], .03, g['galv'], 4, False)
            for t in np.linspace(0, TAU, 17)[:-1]: b.tube([(math.cos(t) * (q + 1.05), math.sin(t) * (q + 1.05), z), (math.cos(t) * (q + 1.05), math.sin(t) * (q + 1.05), z + 1.1)], .025, g['galv'], 4, False)
            if light:
                for t in (.4, 1.97, 3.54, 5.1): p = (math.cos(t) * (q + 1.05), math.sin(t) * (q + 1.05), z + 1.15); b.lathe([(.0, 0), (.2, .02), (.22, .3), (.12, .45), (0, .48)], g['redl'], p, 8, 60); b.lamp('POINT', (p[0] * 1.15, p[1] * 1.15, p[2] + .3), 300, (1, .06, .03), .2)
        k = int(h / 6)
        for i in range(k): a, c = h * i / k + .5, h * (i + 1) / k + .5; [b.tube([(s, -R(a) - .15, a), (s, -R(min(c, h)) - .15, min(c, h))], .03, g['galv'], 4, False) for s in (-.25, .25)]
        for z in np.arange(1, h - 1, 1.2): b.tube([(-.25, -R(z) - .15, z), (.25, -R(z) - .15, z)], .018, g['galv'], 3, False)
def lampmast(b, g, x, y, h=11, n=2):
    b.lathe([(.11, 0), (.06, h)], g['galv'], (x, y, 0), 8)
    for i in range(n): a = TAU * i / n + .3; b.beam((x, y, h), (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, h + .2), .06, .06, g['galv']); b.box((.6, .28, .12), (x + math.cos(a) * 1.5, y + math.sin(a) * 1.5, h + .2), g['steelw'], .03, rz=a, div=99); b.box((.42, .2, .03), (x + math.cos(a) * 1.5, y + math.sin(a) * 1.5, h + .125), g['sod'], 0, rz=a, div=99); b.lamp('POINT', (x + math.cos(a) * 1.5, y + math.sin(a) * 1.5, h - .3), 1400, SOD, .3)
def shed(b, g, x0, x1, y0, y1, h, rise, m, mr, monitor=False, nwin=0, door=True):
    """gabled steel shed with sheet cladding, ribbon glazing, ridge vents, gutters and downpipes. Ridge along X."""
    b.bx(x0, x1, y0, y1, 0, 1.0, g['concw'], .02, 8); b.bx(x0 + .05, x1 - .05, y0 + .05, y1 - .05, 1.0, h, m, 0, 8); cy, hw = (y0 + y1) / 2, (y1 - y0) / 2; pr = [(y0 - .6, h - .1), (cy, h + rise), (y1 + .6, h - .1), (y1 + .6, h - .25), (cy, h + rise - .15), (y0 - .6, h - .25)]; b.prism(pr, x0 - .5, x1 + .5, mr, 'X', 5)
    for xe in (x0 + .06, x1 - .06): b.add([(xe, y0, h - .1), (xe, y1, h - .1), (xe, cy, h + rise - .1)], [[0, 1, 2]] if xe > (x0 + x1) / 2 else [[2, 1, 0]], m)
    if monitor: w = hw * .28; zt = h + rise; b.bx(x0 + 3, x1 - 3, cy - w, cy + w, zt - rise * .28, zt + .9, g['dark'], 0, 8); b.prism([(cy - w - .5, zt + .8), (cy, zt + .8 + w * .35), (cy + w + .5, zt + .8), (cy + w + .5, zt + .68), (cy - w - .5, zt + .68)], x0 + 2.6, x1 - 2.6, mr, 'X', 5); [b.bx(x0 + 3, x1 - 3, cy + s * w - .06, cy + s * w + .06, zt + .1 + k * .22, zt + .16 + k * .22, g['galv'], 0, 20) for s in (-1, 1) for k in range(3)]
    n = nwin or int((x1 - x0) / 6)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n; w = (x1 - x0) / n * .74
        for yy, rz in ((y0 + .03, 0), (y1 - .03, PI)):
            with b.at(x, yy, 0, rz=rz): b.window(0, h * .62, w, h * .2, -.03, g['dark'], g['winc'] if i % 3 else g['win'], 5, 2, .06, .08)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; [b.bx(x - .09, x + .09, yy - .08, yy + .08, 1.0, h - .1, mr, 0, 99) for yy in (y0, y1)]
    for yy, s in ((y0 - .62, -1), (y1 + .62, 1)): b.tube([(x0 - .5, yy, h - .2), (x1 + .5, yy, h - .2)], .11, g['galv'], 6); [b.tube([(x, yy, h - .25), (x, yy - s * .5, h - .9), (x, yy - s * .5, .2)], .06, g['galv'], 6) for x in np.linspace(x0 + .3, x1 - .3, max(2, n // 2))]
    if door:
        with b.at(x0 + .02, cy, 0, rz=-PI / 2): b.bx(-2.6, 2.6, -.1, .02, 0, 5.0, g['steelb'], .02); [b.bx(q - .05, q + .05, -.16, -.1, .1, 4.9, g['galv'], 0, 99) for q in np.linspace(-2.4, 2.4, 6)]; b.bx(-3.4, 3.4, -.3, 0, 5.05, 5.3, g['dark'], .02); b.box((.6, .3, .25), (0, -.35, 6), g['steelw'], .03, div=99); b.box((.45, .2, .03), (0, -.38, 5.86), g['sod'], 0, div=99); b.lamp('POINT', (0, -1.2, 5.6), 900, SOD, .3)
def ctx_heap(b, m, x, y, r, h, seed=0, sx=1.):
    """loose heap with angle of repose and lumpy surface"""
    n, k = 40, 12; th = np.linspace(0, TAU, n + 1); t = np.linspace(1, 0, k); TH, T_ = np.meshgrid(th, t, indexing='ij'); X, Y = np.cos(TH) * T_ * r, np.sin(TH) * T_ * r; Z = h * (1 - T_) ** .95; nn = fbm(P3(X, Y, 0, 2.2 / r * 3), 4, seed); Z = np.maximum(Z + nn * h * .10 * np.sin(PI * T_), -.05); X, Y = X * (1 + nn * .08) * sx, Y * (1 + nn * .08); b.surf(np.stack([X + x, Y + y, Z], -1), m, True)
def rock(b, m, x, y, z, s, seed, sub=3, sq=(1, 1, 1), uvs=1.):
    """rounded weathered granite boulder"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); r = np.random.RandomState(seed); o = r.rand(3) * 50; d = 1 + .28 * fbm(V * .9 + o, 3, seed) + .05 * fbm(V * 3.5 + o, 3, seed + 5)
    for _ in range(4): n = r.randn(3); n /= np.linalg.norm(n); c = r.uniform(.72, .95); k = V @ n * d; d = np.where(k > c, d * (c + (k - c) * .25) / np.maximum(k, 1e-6), d)
    V = V * d[:, None] * np.array(sq) * s; a = r.uniform(0, TAU); V = V @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T; b.add(V + [x, y, z], F, m, smooth=True)

# ------------------------------------------------------------------ 1. dargah
def dargah_dome(g):
    b = B(1); wh, dr, gd = g['white'], g['dressed'], g['gold']
    def tomb(cx, cy, S, H, seg=64, rich=True, dz=0.):
        with b.at(cx, cy, dz):
            for rz in range(4):
                with b.at(rz=rz * PI / 2):
                    with b.at(0, -S / 2, 0):
                        X = cs_(S * .90, 5); lo = [op_arch(x, .5 if i != 2 else -.05, S * (.105 if i != 2 else .13), H * .30, 'pointed', 14) for i, x in enumerate(X)]; up = [op_arch(x, H * .52, S * .105, H * .72, 'pointed', 14) for x in X]; b.wall(S, H, lo + up, .5, wh, back=False)
                        for i, x in enumerate(X):
                            w = S * (.105 if i != 2 else .13); b.trim(op_arch(x, .5 if i != 2 else 0, w, H * .30, 'pointed', 14), .16, .08, wh); b.trim(op_arch(x, .5 if i != 2 else 0, w + .75, H * .30, 'pointed', 14), .10, .06, wh); b.trim(op_arch(x, H * .52, S * .105, H * .72, 'pointed', 14), .16, .08, wh); b.trim(op_arch(x, H * .52, S * .105 + .75, H * .72, 'pointed', 14), .10, .06, wh); b.bx(x - w / 2 - .1, x + w / 2 + .1, .45, .5, -.05, H * .48, g['green'] if i == 2 else wh, 0); b.bx(x - S * .06, x + S * .06, .45, .5, H * .52, H * .9, wh, 0)
                            if i == 2: b.bx(x - w * .42, x + w * .42, .32, .45, 0, H * .26, g['wood'], .02); b.pane(x - w * .42, x + w * .42, H * .27, H * .34, .40, g['win'], 1)
                            else: [b.bx(x + q - .02, x + q + .02, .36, .42, .5, H * .36, wh, 0, 99) for q in np.linspace(-w * .4, w * .4, 6)]; [b.bx(x - w / 2, x + w / 2, .37, .41, z - .02, z + .02, wh, 0, 99) for z in np.linspace(.6, H * .33, 6)]
                        if rich: b.lamp('SPOT', (0, -9, .4), 1500, (.55, 1, .7), .3, (math.radians(118), 0, 0), spot=1.6); [b.lamp('POINT', (s * S * .2, -1.6, 2.6), 180, WARM, .2) for s in (-1, 1)]
            R = rect(-S / 2, -S / 2, S / 2, S / 2); b.mould([(0, -.1), (.35, -.1), (.35, .30), (.22, .42), (.10, .46), (.10, .6), (0, .62)], R, dr); b.mould([(q * 1.2, z) for q, z in [(0, 0), (.08, .02), (.08, .14), (.03, .18), (0, .18)]], R, wh, z=H * .465)
            b.mould([(0, 0), (.15, .05), (.65, .22), (.70, .28), (.70, .34), (.10, .44), (.10, .62), (0, .62)], R, wh, z=H - .25); n = int(S / .92)
            for rz in range(4):
                with b.at(rz=rz * PI / 2):
                    for i in range(n * 2 // 2 + 3): x = -S / 2 + S * (i - .5) / n; (b.bx(x - .12, x + .12, -S / 2 - .60, -S / 2 - .05, H - .28, H - .06, wh, .02, 99) if -S / 2 < x < S / 2 else None)
                    # trefoil merlons
                    k = int(S / .78)
                    for i in range(k): x = -S / 2 + S * (i + .5) / k; q = [(-.30, 0), (.30, 0), (.33, .28), (.30, .46), (.17, .52), (.19, .68), (.10, .84), (0, .98), (-.10, .84), (-.19, .68), (-.17, .52), (-.30, .46), (-.33, .28)]; b.prism([(x + u, H + .36 + v * 1.05) for u, v in q], -S / 2 - .02, -S / 2 + .16, wh, 'Y', 30)
                    with b.at(-S / 2 + .1, -S / 2 + .1, H + .35): b.lathe([(.62, 0), (.62, 1.5), (.72, 1.6), (.72, 1.75), (.55, 1.8), (.55, 2.0), (.68, 2.25), (.72, 2.55), (.60, 2.95), (.32, 3.3), (.10, 3.5)], wh, seg=16, crease=30); kalash_(b, gd, 0, 0, 3.45, .8)
            r = S * .405; z = H + .3; b.lathe([(r * 1.12, z), (r * 1.12, z + .55), (r * 1.06, z + .65), (r * 1.04, z + S * .10), (r * 1.10, z + S * .105), (r * 1.10, z + S * .12), (r * 1.0, z + S * .125)], wh, seg=seg, crease=25)
            for i in range(24):
                a = TAU * i / 24
                with b.at(math.cos(a) * r * 1.045, math.sin(a) * r * 1.045, z + .72, rz=a + PI / 2): b.trim(op_arch(0, 0, r * .16, S * .035, 'pointed', 8), .07, .06, wh)
            for i in range(48): a = TAU * (i + .5) / 48; q = [(-.5, 0), (.5, 0), (.5, .45), (.0, 1), (-.5, .45)]; w = TAU * r * 1.08 / 48 * .86; (b.at) ; c_ = b.at(math.cos(a) * r * 1.08, math.sin(a) * r * 1.08, z + S * .12, rz=a + PI / 2); c_.__enter__(); b.prism([(u * w, v * .75) for u, v in q], -.06, .10, wh, 'Y'); c_.__exit__(None, None, None)
            z0 = z + S * .125; th = np.linspace(-.22, PI / 2 - .05, 22); dm = [(r * 1.02 * math.cos(t), z0 + r * .24 + r * 1.06 * math.sin(t)) for t in th]; b.lathe(dm, g['dome'], seg=seg, crease=60); zt = dm[-1][1]; b.lathe([(r * .20, zt - r * .03), (r * .22, zt + .0), (r * .12, zt + r * .05), (.0, zt + r * .06)], wh, seg=24, crease=60)
            for i in range(20): a = TAU * i / 20; c_ = b.at(math.cos(a) * r * .15, math.sin(a) * r * .15, zt - r * .015, rz=a + PI / 2, rx=-.9); c_.__enter__(); b.prism([(-r * .025, 0), (r * .025, 0), (0, r * .09)], -.03, .03, wh, 'Y'); c_.__exit__(None, None, None)
            kalash_(b, gd, 0, 0, zt + r * .04, S * .115)
            if rich: b.lamp('POINT', (r * .9, -r * 1.6, z0 + 1), 2200, (.6, 1, .75), .6); b.lamp('POINT', (-r * 1.7, -r * .6, z0 + 1), 2200, (.6, 1, .75), .6)
    tomb(0, 0, 19, 12, dz=.9); tomb(24, 4, 12, 8, 48, False, .9)
    b.bx(-15, 34, -14, 15, -.3, .9, dr, .06, 6); b.mould([(0, 0), (.12, .02), (.12, .16), (0, .2)], rect(-15, -14, 34, 15), wh, z=.72)
    for k in range(5): b.bx(-3.2 - .0, 3.2, -14 - .35 * (k + 1), -14 - .35 * k + .02, -.2, .9 - .18 * (k + 1), dr, .02)
    # gateway: tall arch, paired minarets in three balconied stages (as described for Kalaburagi)
    with b.at(0, -30, 0):
        ops = [op_arch(0, -.05, 5.0, 5.2, 'pointed', 24)] + [op_arch(x, z, 1.5, z + 1.7, 'pointed', 12) for x in (-5.4, 5.4) for z in (.6, 4.6)]; H = 11
        for rz in (0, PI):
            with b.at(0, -2.2 if rz == 0 else 2.2, 0, rz=rz):
                b.wall(15, H, ops, 1.0, wh, back=False, edge=False); b.trim(op_arch(0, 0, 5.0, 5.2, 'pointed', 24), .35, .16, wh); b.trim(op_arch(0, 0, 6.3, 5.2, 'pointed', 24), .16, .10, g['green']); b.trim(op_rect(0, 0, 7.6, 9.9), .22, .12, wh)
                for x in (-5.4, 5.4):
                    for z in (.6, 4.6): b.trim(op_arch(x, z, 1.5, z + 1.7, 'pointed', 12), .16, .08, wh); b.bx(x - .8, x + .8, .5, .55, z, z + 3.3, g['green'], 0)
                k = 18
                for i in range(k): x = -7.5 + 15 * (i + .5) / k; b.prism([(x - .30, H + .3), (x + .30, H + .3), (x + .30, H + .75), (x, H + 1.3), (x - .30, H + .75)], 0, .2, wh, 'Y')
                b.lamp('SPOT', (0, -9, .3), 1800, (.7, 1, .8), .3, (math.radians(120), 0, 0), spot=1.6); b.lamp('POINT', (0, 1.5, 6.2), 380, WARM, .3)
        b.mould([(0, 0), (.4, .16), (.45, .22), (.45, .28), (0, .36)], rect(-7.5, -2.2, 7.5, 2.2), wh, z=H - .05); [b.bx(x0, x1, -2.2, 2.2, 0, H, wh, 0) for x0, x1 in ((-7.5, -7.2), (7.2, 7.5))]; b.bx(-7.5, 7.5, -2.1, 2.1, H - .3, H + .1, wh, 0)
        for s in (-1, 1):
            x = s * 9.0; pr = [(1.9, 0), (1.9, 1.2), (1.7, 1.3)]; b.lathe([(1.95, -.1), (1.95, 1.0), (1.75, 1.2), (1.65, 1.25), (1.55, 9.5)], wh, (x, 0, 0), 32, 20); z = 9.5; r = 1.5
            for k in range(3):
                b.lathe([(r, z), (r + .25, z + .25), (r + .30, z + .45), (r + .62, z + .75), (r + .62, z + .9), (r, z + .9)], wh, (x, 0, 0), 32, 25)
                for i in range(12): a = TAU * i / 12; b.tube([(x + math.cos(a) * (r + .55), math.sin(a) * (r + .55), z + .9), (x + math.cos(a) * (r + .55), math.sin(a) * (r + .55), z + 1.75)], .05, wh, 6)
                b.lathe([(r + .48, z + 1.72), (r + .62, z + 1.72), (r + .62, z + 1.84), (r + .48, z + 1.84), (r + .48, z + 1.72)], wh, (x, 0, 0), 24, 25); 
                for i in range(6): a = TAU * i / 6 + .3; c_ = b.at(x + math.cos(a) * (r - .02), math.sin(a) * (r - .02), z + .95, rz=a + PI / 2); c_.__enter__(); b.trim(op_arch(0, 0, .55, 1.3, 'pointed', 8), .09, .08, wh); b.bx(-.27, .27, -.03, .0, 0, 1.6, g['greenl'], 0); c_.__exit__(None, None, None)
                nz = z + (5.2 if k < 2 else 2.8); b.lathe([(r - .08, z + .9), (r - .18, nz)], wh, (x, 0, 0), 28); b.lamp('POINT', (x - s * 0, -(r + 1.0), z + 2.0), 420, (.6, 1, .75), .2); z, r = nz, r - .18
            b.lathe([(r, z), (r + .3, z + .15), (r + .3, z + .3), (r, z + .4), (r * 1.12, z + .9), (r * 1.10, z + 1.5), (r * .85, z + 2.2), (r * .45, z + 2.7), (.12, z + 3.0)], g['dome'], (x, 0, 0), 28, 40); kalash_(b, gd, x, 0, z + 2.95, 1.1)
    for x, y in ((12.5, -12), (-13, 12)): b.lathe([(.12, .9), (.08, 14)], g['galv'], (x, y, 0), 8); U, Vv = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 6), indexing='ij'); X_ = U * 3.4; Yy = .28 * U * np.sin(U * 7 + Vv * 1.2); Zz = 13.6 - Vv * 1.6 * (1 - .75 * U) - U * .5; P = np.stack([x + X_, y + Yy, Zz], -1); b.surf(P, g['flagg'], True); b.surf(P + [0, .004, 0], g['flagg'], True, flip=True)
    finish(b, 'dargah_dome')
def cs_(L, n): return [(-L / 2 + L * (i + .5) / n) for i in range(n)]
def kalash_(b, m, x, y, z, s=1.): b.lathe([(.16*s, 0), (.20*s, .03*s), (.10*s, .10*s), (.08*s, .14*s), (.24*s, .26*s), (.30*s, .38*s), (.24*s, .50*s), (.10*s, .58*s), (.16*s, .63*s), (.09*s, .69*s), (.06*s, .80*s), (.02*s, 1.05*s), (0, 1.08*s)], m, (x, y, z), 14, 60)

# ------------------------------------------------------------------ 2. fort hill
def fort_hill(g):
    b = B(2); R0 = 105.; Hh = 58.
    def hf(x, y):
        r = np.hypot(x / 1.25, y); a = np.arctan2(y, x); w = fbm(P3(x, y, 0, .018), 4, 3); rr = r * (1 + .22 * w); t = np.clip(1 - rr / R0, 0, 1); z = Hh * (sstep(0, .62, t) * .82 + .18 * sstep(.45, .95, t)); st = 6.5; q = z / st + .35 * fbm(P3(x, y, 0, .05), 3, 8); f = q - np.floor(q); z = z * .55 + .45 * (np.floor(q) + sstep(.35, .95, f)) * st * sstep(0, .25, t) + 0; z = z + 2.6 * fbm(P3(x, y, 0, .07), 4, 5, ridged=True) * sstep(0, .2, t) * (1 - sstep(.75, .95, t)); return np.where(t > .93, z, z) * sstep(0, .06, t)
    n, k = 176, 88; th = np.linspace(0, TAU, n + 1); s = np.linspace(1.18, 0.0, k) ; TH, SS = np.meshgrid(th, s, indexing='ij'); X = np.cos(TH) * SS * R0 * 1.25; Y = np.sin(TH) * SS * R0; Z = hf(X, Y) - .6 * (SS > 1.1)
    N = 896; ex = R0 * 1.25 * 1.2; ey = R0 * 1.2; px, py = np.meshgrid(np.linspace(-ex, ex, N), np.linspace(ey, -ey, N)); H = hf(px, py); H2 = H + .5 * fbm(P3(px, py, 0, .35), 4, 9, ridged=True); gx = np.gradient(H, axis=1) / (2 * ex / N); gy = np.gradient(H, axis=0) / (2 * ey / N); sl = np.hypot(gx, gy); n1 = fbm(P3(px, py, 0, .06), 5, 21)[..., None]; n2 = fbm(P3(px, py, 0, .5), 4, 23)[..., None]
    rockc = srgb('#a88f78') * (1 + .16 * n1 + .22 * n2); rockc = rockc * (1 - .35 * sstep(.15, .6, fbm(P3(px * 1.0, py, H * 2, .12), 3, 31))[..., None] * np.array([.7, .8, .9])); grass = srgb('#a3925a') * (1 + .22 * n1 + .18 * n2); bush = srgb('#56613a') * (1 + .3 * n2); soil = srgb('#a2714e') * (1 + .15 * n1)
    m = sstep(.55, .95, sl + .25 * n1[..., 0])[..., None]; c = grass * (1 - m) + rockc * m; q = sstep(.18, .34, n2[..., 0] * .7 + n1[..., 0] * .5)[..., None] * (1 - m * .8); c = c * (1 - q) + bush * q; e = sstep(6, 0, H)[..., None] * .5; c = c * (1 - e) + soil * e; hm = tmat('HILL_rayalaseema', img('hill_a', c), img('hill_n', nmap(H2 - H, 2 * ex / N, 2 * ey / N), True), roughness=.93)
    uv = np.stack([(X + ex) / (2 * ex), (Y + ey) / (2 * ey)], -1); b.surf(np.stack([X, Y, Z], -1), hm, True, uv=uv)
    r = np.random.RandomState(7); cnt = 0
    while cnt < 250:
        a, q = r.uniform(0, TAU), r.uniform(.12, 1.12) ** .8; x, y = math.cos(a) * q * R0 * 1.25, math.sin(a) * q * R0; z = float(hf(np.array([x]), np.array([y]))[0]); cl = float(fbm(np.array([[x * .02, y * .02, 5.]]), 3, 40)[0])
        if cl < -.05: continue
        sz = r.uniform(.8, 2.4) * (2.5 if r.rand() < .24 else 1) * (1.25 if y < 0 else 1); rock(b, g['boulder'], x, y, z + sz * .28, sz, cnt, 3 if sz > 2.6 else 2, (1.15, 1, r.uniform(.6, .95)))
        if r.rand() < .22 and sz > 1.6: rock(b, g['boulder'], x + sz * .2, y, z + sz * 1.25, sz * .62, cnt + 500, 2, (1.1, 1, .8))
        cnt += 1
    # curtain walls following the contours, with round bastions and rounded merlons
    def ring(rad, hh, tw, nb, seed, a0=0, a1=TAU, gate=None):
        m = 132; T_ = np.linspace(a0, a1, m + 1); w = fbm(P3(np.cos(T_) * 1.4, np.sin(T_) * 1.4, seed), 3, seed) * .13; px = np.cos(T_) * R0 * 1.25 * (rad + w); py = np.sin(T_) * R0 * (rad + w); gz = hf(px, py); gz = np.convolve(np.r_[gz[-4:], gz, gz[:4]], np.ones(9) / 9, 'valid'); top = gz + hh; nx, ny = np.gradient(py), -np.gradient(px); l = np.hypot(nx, ny); nx, ny = nx / l, ny / l; pr = [(.55, -5), (.30, 0), (.0, 1.0), (.10, 1.0), (.10, 1.02), (-.0, 1.03), (-.35, 1.03), (-tw, 1.03), (-tw, -3 / hh)]
        P = np.stack([np.stack([px + nx * u, py + ny * u, (top - hh) + (v * hh if v > -4 else -6.)], -1) for u, v in pr], 1); b.surf(P, g['stone'], 30, flip=False); L = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]; c_ = int(L[-1] / 2.0)
        for i in range(c_): u = (i + .5) * L[-1] / c_; x, y, z = (np.interp(u, L, v) for v in (px, py, top)); aa = math.atan2(np.interp(u, L, ny), np.interp(u, L, nx)); cc = b.at(x, y, z, rz=aa + PI / 2); cc.__enter__(); b.prism([(-.66, 0), (.66, 0), (.66, .85), (.50, 1.25), (.24, 1.48), (0, 1.55), (-.24, 1.48), (-.50, 1.25), (-.66, .85)], .0, .5, g['stone'], 'Y', 40); cc.__exit__(None, None, None)
        for i in range(nb):
            j = int((i + .5) * m / nb); x, y, z = px[j], py[j], top[j]; r_ = 4.4; b.lathe([(r_ * 1.16, -hh - 5), (r_ * 1.08, -hh * .4), (r_ * 1.0, .6), (r_ * 1.06, .7), (r_ * 1.06, .95), (r_ * .99, 1.0), (r_ * .8, 1.0), (0, 1.0)], g['stone'], (x, y, z), 28, 25)
            for q in range(13): a = TAU * q / 13; cc = b.at(x + math.cos(a) * r_ * .98, y + math.sin(a) * r_ * .98, z + 1.0, rz=a + PI / 2); cc.__enter__(); b.prism([(-.66, 0), (.66, 0), (.66, .85), (.46, 1.3), (0, 1.6), (-.46, 1.3), (-.66, .85)], .0, .5, g['stone'], 'Y', 40); cc.__exit__(None, None, None)
        return px, py, gz
    px, py, gz = ring(.70, 5.5, 2.4, 11, 2); ring(.40, 5.0, 2.0, 6, 9)
    # gate on the front
    j = 96; x, y, z = px[j], py[j], gz[j]
    with b.at(x, y - 1.0, z - .5, rz=.05):
        b.wall(13, 10, [op_arch(0, -.05, 4.2, 4.2, 'pointed', 22)], 5, g['stone'], z0=-6); b.trim(op_arch(0, 0, 4.2, 4.2, 'pointed', 22), .5, .25, g['dressed']); b.trim(op_rect(0, 0, 7.2, 8.2), .3, .2, g['dressed']); b.bx(-2.1, 2.1, 2.2, 2.5, 0, 6.8, g['wood'], .02); [b.prism([(q - .66, 10), (q + .66, 10), (q + .66, 10.9), (q, 11.6), (q - .66, 10.9)], 0, .6, g['stone'], 'Y') for q in np.linspace(-5.7, 5.7, 7)]; [b.box((.7, .8, .5), (q, -.4, 9.3), g['dressed'], .05, div=99) for q in np.linspace(-5.6, 5.6, 9)]
        for s in (-1, 1): b.lathe([(4.6, -7), (4.1, 3), (3.9, 10.5), (4.2, 10.7), (4.2, 11.1), (3.8, 11.2), (0, 11.2)], g['stone'], (s * 9.6, 1.5, 0), 32, 25); [b.box((1.2, .5, 1.4), (s * 9.6 + math.cos(a) * 3.9, 1.5 + math.sin(a) * 3.9, 11.8), g['stone'], .12, rz=a + PI / 2, div=99) for a in np.linspace(0, TAU, 14)[:-1]]
        b.lamp('POINT', (0, -4, 4), 1500, SOD, .4)
    # citadel ruin and granary on top
    zt = float(hf(np.array([0.]), np.array([0.]))[0])
    with b.at(4, 0, zt - .8): b.wall(16, 6, [op_arch(q, -.05, 2.6, 2.6, 'pointed', 14) for q in cs_(16, 4)], .9, g['stone']); [b.at(0, 9, 0, rz=PI).__enter__() and None or None for _ in ()]; b.bx(-8, -7.1, .9, 9, 0, 6, g['stone'], .05); b.bx(7.1, 8, .9, 6, 0, 4.4, g['stone'], .05); b.bx(-8, 5, 8.1, 9, 0, 5.2, g['stone'], .05); b.mould([(0, 0), (.4, .1), (.45, .3), (0, .4)], [(-8, 0), (8, 0)], g['dressed'], False, z=5.7)
    b.lathe([(3.4, -1), (3.2, 4), (3.5, 4.2), (3.5, 4.6), (3.0, 4.7), (2.9, 6.0), (2.2, 7.4), (1.1, 8.4), (0, 8.8)], g['white'], (-13, 3, zt - .6), 32, 30); b.lathe([(.08, 0), (.06, 9)], g['galv'], (-4, -3, zt), 6)
    finish(b, 'fort_hill', ground=False)

# ------------------------------------------------------------------ 3. Maharashtrian temple
def temple_mh(g):
    b = B(3); wh, sf, ye, bl, rd = g['white'], g['saffron'], g['yellow'], g['blue'], g['red']; ba = g['basalt']
    # plinth and steps
    for k, (e, z0, z1) in enumerate(((1.2, -.2, .5), (.5, .5, 1.1))): b.bx(-4.8 - e, 4.8 + e, -12 - e, 6.4 + e, z0, z1, ba, .05, 4); b.mould([(0, 0), (.08, .02), (.08, .14), (0, .16)], rect(-4.8 - e, -12 - e, 4.8 + e, 6.4 + e), g['dressed'], z=z1 - .17)
    for k in range(6): b.bx(-1.7, 1.7, -13.2 - .32 * (k + 1), -13.1, -.2, 1.1 - .18 * (k + 1), ba, .025)
    # sabhamandap: cusped Maratha arches on cypress columns
    with b.at(0, 0, 1.1):
        x0, x1, y0, y1 = -4.6, 4.6, -11.6, -2.6; h = 4.6
        for f, L, D_ in (('S', 9.2, 0), ('W', 9.0, 0), ('E', 9.0, 0)):
            c_ = {'S': b.at(0, y0, 0), 'W': b.at(x0, (y0 + y1) / 2, 0, rz=-PI / 2), 'E': b.at(x1, (y0 + y1) / 2, 0, rz=PI / 2)}[f]; c_.__enter__(); X = cs_(L, 3); w = L / 3 - .62; b.wall(L, h, [op_arch(x, -.05, w, 2.45, 'lobed') for x in X], .42, wh); [b.trim(op_arch(x, 2.3, w, 2.45, 'lobed'), .14, .07, sf) for x in X]
            for i in range(4): x = min(max(-L / 2 + L * i / 3, -L / 2 + .3), L / 2 - .3); b.lathe([(.30, 0), (.32, .12), (.24, .2), (.26, .34), (.17, .46), (.21, .9), (.19, 1.6), (.15, 2.1), (.20, 2.2), (.15, 2.28), (.26, 2.5), (.28, 2.6)], ye, (x, -.10, 0), 12, 40)
            for x in X: b.lathe([(.22, 0), (.22, .04), (.15, .06), (.08, .03), (0, .05)], rd, (0, 0, -9), 12) if False else None
            c_.__exit__(None, None, None)
        R = rect(x0, y0, x1, y1); b.mould([(0, 0), (.1, .04), (.55, .20), (.60, .16), (.62, .24), (.2, .40), (.1, .5), (.1, .8), (0, .8)], R, wh, z=h - .25); b.mould([(.62, .15), (.66, .15), (.66, .22), (.62, .22)], R, sf, z=h - .25); b.bx(x0, x1, y0, y1, h - .2, h + .3, wh, 0); b.bx(x0, x1, y0, y1 + 2, -.02, .02, g['dressed'], 0)
        for i in range(22): # parapet of small lotus merlons
            for rz, L in ((0, 9.2), (PI / 2, 9.0), (-PI / 2, 9.0)):
                if i < 18: ox, oy = ((0, y0) if rz == 0 else ((x1 if rz > 0 else x0), (y0 + y1) / 2)); c_ = b.at(ox, oy, h + .55, rz=rz); c_.__enter__(); x = -L / 2 + L * (i + .5) / 18; b.prism([(x - .2, 0), (x + .2, 0), (x + .23, .22), (x + .12, .36), (x, .55), (x - .12, .36), (x - .23, .22)], -.05, .08, sf if i % 2 else ye, 'Y', 30); c_.__exit__(None, None, None)
        for sx in (-1, 1): 
            for y in (y0 + .4, y1 - .4): minish(b, g, sx * 4.2, y, h + .5, 1.0)
        b.lathe([(2.0, h + .3), (2.0, h + .9), (2.15, h + 1.0), (2.1, h + 1.1), (2.12, h + 1.6), (1.8, h + 2.5), (1.2, h + 3.2), (.6, h + 3.6), (.2, h + 3.8)], wh, (0, (y0 + y1) / 2, 0), 32, 35, flute=lambda t: 1 + .03 * abs(math.sin(8 * t))); kalash_(b, g['gold'], 0, (y0 + y1) / 2, h + 3.75, 1.0)
        for x in (-2.8, 0, 2.8): b.lamp('POINT', (x, y0 + 2.2, 3.7), 260, WARM, .3); b.lamp('POINT', (x, y0 + 6.4, 3.7), 260, WARM, .3); b.tubelight((x, y0 + 2.2, h - .25), g['tube'], g['steelw'], 1.2, 'X', 80)
        b.lathe([(.25, 2.75), (.22, 2.8), (.16, 3.05), (.06, 3.2), (0, 3.22)], g['gold'], (0, y0 + 1.2, 0), 14); b.tube([(0, y0 + 1.2, 3.2), (0, y0 + 1.2, h - .2)], .015, g['dark'], 5)
        # sanctum and shikhara
        cy = 1.9; S = 8.0; b.box((S, S, 5.4), (0, cy, 2.7), ba, .05); b.bx(-1.2, 1.2, y1 - .1, cy - S / 2 + .02, 0, 3.4, g['dark'], 0)
        for rz in range(4):
            with b.at(0, cy, 0, rz=rz * PI / 2):
                for x, w, d in ((0, 3.4, .34), (-2.6, 1.0, .18), (2.6, 1.0, .18), (0, 2.2, .6)): b.bx(x - w / 2, x + w / 2, -S / 2 - d, -S / 2 + .1, 0, 5.4, ba, .04)
                b.trim(op_arch(0, 1.4, 1.3, 2.9, 'lobed'), .16, .08, wh, -S / 2 - .6); b.window(0, 1.4, 1.3, 1.9, -S / 2 - .62, rd, g['win'], 1, 2)
        for z, pf in ((.0, [(.5, 0), (.5, .3), (.3, .45), (.3, .6), (.4, .7), (.2, .9), (0, .92)]), (4.4, [(0, 0), (.12, .05), (.12, .2), (.05, .25), (.05, .4), (.3, .55), (.85, .75), (.9, .72), (.92, .82), (.3, 1.02), (0, 1.02)])): b.mould(pf, rect(-S / 2 - .25, cy - S / 2 - .25, S / 2 + .25, cy + S / 2 + .25), ba if z < 1 else wh, z=z)
        z = 5.4; tiers = 7; cols = [wh, ye, wh, sf, wh, ye, wh]
        for k in range(tiers):
            u = k / tiers; w = S * (1 - .74 * u ** .92); hh = 1.95 - .13 * k; b.box((w * .92, w * .92, hh), (0, cy, z + hh / 2), cols[k], .04, div=99); n = 5 if k < 3 else 3
            for rz in range(4):
                with b.at(0, cy, z, rz=rz * PI / 2):
                    for i, x in enumerate(cs_(w * .98, n)):
                        ww = w * .98 / n; mid = i == n // 2; d = (.46 if mid else .30); b.bx(x - ww * .43, x + ww * .43, -w * .46 - d, -w * .46 + .1, .05, hh * .74, wh if (i + k) % 2 else cols[(k + 1) % 7], .03, 99); q = op_arch(x, .22, ww * .46, hh * .46, 'lobed'); b.trim(q, ww * .08, .06, sf if mid else wh if cols[k] is not wh else ye, -w * .46 - d); b.bx(x - ww * .22, x + ww * .22, -w * .46 - d - .012, -w * .46 - d + .02, .22, hh * .52, bl if mid else ye if (i + k) % 2 else rd, 0)
                        [b.lathe([(.06, .06), (.07, .14), (.045, .2), (.05, hh * .55), (.08, hh * .62), (.08, hh * .66)], ye, (x + s * ww * .37, -w * .46 - d - .03, 0), 7) for s in (-1, 1)]
                        b.lathe([(ww * .40, hh * .74), (ww * .42, hh * .82), (ww * .36, hh * .98), (ww * .22, hh * 1.12), (ww * .07, hh * 1.2), (ww * .09, hh * 1.25), (0, hh * 1.38)], [wh, ye, wh, sf][(i + k) % 4] if not mid else sf, (x, -w * .46 - d * .5, 0), 12, 50, flute=lambda t: 1 + .05 * abs(math.sin(4 * t)))
                    if k < 6: minish(b, g, -w * .47, -w * .47, hh * .70, .42 * (1 - .07 * k) * 1.7)
            b.mould([(0, 0), (.20, .08), (.26, .10), (.26, .18), (.06, .26), (0, .26)], rect(-w * .49, cy - w * .49, w * .49, cy + w * .49), sf if k % 2 == 0 else wh, z=z + hh - .28); z += hh
        r = 1.15; b.lathe([(r, z - .1), (r, z + .3), (r * 1.25, z + .45), (r * 1.25, z + .6), (r * .9, z + .75)], wh, (0, cy, 0), 24, 25); b.lathe([(r * .9, z + .7), (r * 1.4, z + 1.0), (r * 1.5, z + 1.25), (r * 1.35, z + 1.55), (r * .8, z + 1.8)], sf, (0, cy, 0), 48, 60, flute=lambda t: 1 + .07 * abs(math.sin(8 * t))); b.lathe([(r * .8, z + 1.75), (r * 1.0, z + 2.0), (r * .85, z + 2.5), (r * .3, z + 3.0), (0, z + 3.1)], wh, (0, cy, 0), 32, 60, flute=lambda t: 1 + .04 * abs(math.sin(6 * t))); kalash_(b, g['gold'], 0, cy, z + 2.95, 2.0); zt = z + 2.9
        b.tube([(1.0, cy, z), (1.0, cy, zt + 3.4)], .05, g['galv'], 6); U, Vv = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 7), indexing='ij'); X_ = 1.05 + U * 2.8; cut = np.where(Vv < .5, Vv, 1 - Vv) ; Zz = zt + 3.3 - Vv * 1.7 - U * .35 + U * (Vv - .5) * .4; Yy = cy + .24 * U * np.sin(U * 6 + Vv); X_ = X_ - U * 1.0 * (1 - np.abs(Vv - .5) * 2); P = np.stack([X_, Yy, Zz], -1); b.surf(P, g['flag'], True); b.surf(P + [0, .004, 0], g['flag'], True, flip=True)
        for sx in (-1, 1): b.lamp('SPOT', (sx * 9, -8, -.8), 3200, (1, .74, .42), .4, (math.radians(128), 0, math.radians(sx * 42)), spot=1.2)
    # deepmala lamp towers and vrindavan
    for sx in (-1, 1):
        with b.at(sx * 7.6, -15.5, 0):
            b.box((3.0, 3.0, .9), (0, 0, .45), ba, .05); b.lathe([(1.15, .9), (1.2, 1.2), (.95, 1.5), (.55, 8.6), (.72, 8.7), (.72, 8.95), (.4, 9.0)], ba, seg=16, crease=30)
            for k in range(8):
                z = 2.0 + k * .85; r = .95 - (z - 1.5) / 7.1 * .40
                for i in range(8): a = TAU * (i + .5 * (k % 2)) / 8; c_ = b.at(math.cos(a) * r, math.sin(a) * r, z, rz=a); c_.__enter__(); b.prism([(-.05, -.16), (.42, .02), (.46, .12), (-.05, .12)], -.08, .08, ba, 'Y'); b.lathe([(.05, .12), (.05, .17), (0, .24)], g['sod'], (.36, 0, 0), 6); c_.__exit__(None, None, None)
            kalash_(b, ba, 0, 0, 8.95, 1.0); b.lamp('POINT', (0, -2.0, 5), 420, SOD, .3); b.lamp('POINT', (0, -1.6, 2.4), 200, SOD, .3)
    b.box((1.5, 1.5, 1.2), (0, -17.2, .6), wh, .04); b.mould([(0, 0), (.1, .03), (.1, .12), (0, .15)], rect(-.75, -17.95, .75, -16.45), sf, z=1.05); b.bx(-.4, .4, -17.6, -16.8, 1.2, 1.7, wh, .04)
    finish(b, 'temple_mh', gz=-.1)
def minish(b, g, x, y, z, s):
    """corner miniature shrine"""
    with b.at(x, y, z, sc=s): b.box((.9, .9, .9), (0, 0, .45), g['white'], .03, div=99); b.box((1.05, 1.05, .10), (0, 0, .92), g['saffron'], .02, div=99); b.lathe([(.42, .97), (.48, 1.15), (.44, 1.45), (.28, 1.8), (.10, 2.0)], g['yellow'], seg=16, crease=60, flute=lambda t: 1 + .06 * abs(math.sin(4 * t))); kalash_(b, g['gold'], 0, 0, 1.95, .5)

# ------------------------------------------------------------------ 4. Duke's Nose
def dukes_nose_cliff(g):
    """Deccan trap scarps: near-vertical basalt flows split by narrow grassy benches, one bold prow leaning over the valley, long slope behind"""
    b = B(4); H0 = 190.; AF = -PI / 2 - .30; am = lambda s_: AF + PI * (.42 * s_ + .58 * s_ ** 3); dl = lambda A: np.abs(np.angle(np.exp(1j * (A - AF))))
    rise = lambda A: .50 + .50 * np.exp(-(dl(A) / .80) ** 2) + .035 * vnoise(np.stack([np.cos(A) * 6, np.sin(A) * 6, 0 * A], -1), 9)
    def layers(A, t): c = np.stack([np.cos(A) * 1.7, np.sin(A) * 1.7, t * .5], -1); q = t * 6.2 + .9 * np.sin(t * 9) * .25 + .55 * fbm(c, 3, 20); return q - np.floor(q), np.floor(q)
    def shape(A, t):
        c = np.stack([np.cos(A), np.sin(A), t], -1); nose = np.exp(-(dl(A) / .34) ** 2); fr, fl = layers(A, t); steep = np.exp(-(dl(A) / 1.25) ** 2)
        base = 232 - (62 + 62 * (1 - steep)) * t; talus = 120 * (1 - sstep(-.05, .42, t)) ** 1.7; amp = (13 + 9 * (1 - steep)) * sstep(.16, .34, t); led = (fr - sstep(.0, .30, fr)) * amp; w = 34 * fbm(c * [1.7, 1.7, .5], 4, 4); gul = 20 * fbm(c * [5.5, 5.5, .35], 4, 12, ridged=True) * sstep(.05, .35, t); fl_ = 4.2 * fbm(c * [22, 22, 1.6], 4, 31) + 1.7 * fbm(c * [60, 60, 7], 3, 33)
        return base * .80 + talus + led + w + gul + fl_ + nose * (30 * sstep(.35, .80, t) - 20 * sstep(.88, 1.0, t) + 10 * t)
    n, k = 440, 118; s_ = np.linspace(-1, 1, n + 1); t = np.linspace(-.05, 1, k); A, T_ = np.meshgrid(am(s_), t, indexing='ij'); R = shape(A, np.clip(T_, 0, 1)); P = np.stack([np.cos(A) * R * 1.12, np.sin(A) * R, T_ * H0 * rise(A)], -1); P[-1] = P[0] = (P[0] + P[-1]) / 2
    W, Hh = 1024, 1024; PA, PT = np.meshgrid(am(np.linspace(-1, 1, W)), np.linspace(1, 0, Hh)); C = np.stack([np.cos(PA), np.sin(PA), PT], -1); rr = shape(PA, PT); run = np.abs(np.gradient(rr, axis=0) / (H0 / Hh)); run = (run + np.roll(run, 2, 0) + np.roll(run, -2, 0) + np.roll(run, 2, 1) + np.roll(run, -2, 1)) / 5; fr, _ = layers(PA, PT); Cw = np.stack([np.cos(PA) * rr, np.sin(PA) * rr, PT * H0], -1); n1 = fbm(Cw * .022, 4, 50); n2 = fbm(Cw * .17, 4, 51); n3 = fbm(Cw * .065, 4, 52)
    ro = srgb('#776d63') * (1 + .16 * n1 + .30 * n2)[..., None]; tone = fbm(np.stack([PT * 22 + .8 * n1, 0 * PT, 0 * PT], -1), 3, 58)[..., None]; ro = ro * (1 + .30 * tone); red = np.exp(-((fr - .93) / .05) ** 2)[..., None] * .5; ro = ro * (1 - red) + srgb('#8f6650') * red; st = fbm(C * [120, 120, 2.0], 3, 60); ro = ro * (1 - .38 * sstep(.02, .45, st))[..., None]; pl = (sstep(.22, .55, fbm(C * [60, 60, 2.5], 3, 61)) * .35)[..., None]; ro = ro * (1 - pl) + srgb('#a89f92') * pl
    vg = sstep(.62, 1.05, run + .45 * n3 + .25 * n2) ; vg = np.maximum(vg, (1 - sstep(.20, .40, PT + .10 * n1 + .05 * n3))) ; vg = np.maximum(vg, sstep(.32, .5, n3 + .3 * n1) * .8)[..., None]; dry = srgb('#94835a') * (1 + .20 * n2 + .20 * n1)[..., None]; tree = srgb('#4b5136') * (1 + .55 * n2)[..., None]; mx = sstep(-.18, .16, n3 + .55 * n2 + .30 * (.45 - PT))[..., None]; c = ro * (1 - vg) + (dry * (1 - mx) + tree * mx) * vg
    hh = 1.1 * n2 + 1.0 * fbm(C * [170, 170, 14], 3, 80, ridged=True) * (1 - vg[..., 0]) + vg[..., 0] * mx[..., 0] * (2.2 + 2.0 * n2); cm = tmat('CLIFF_basalt', img('cliff_a', c), img('cliff_n', nmap(hh, 1250 / W, H0 / Hh), True), roughness=.93, nstrength=.55); uv = np.stack(np.broadcast_arrays(((s_ + 1) / 2)[:, None], np.clip(T_, 0, 1)), -1); b.surf(P, cm, True, uv=uv)
    # summit plateau sloping back from the prow
    m = 34; u = np.linspace(1, 0, m); ring = P[:, -1]; ce = ring[:-1].mean(0); Q = ring[:, None, :] * u[None, :, None] + ce * (1 - u)[None, :, None]; e = 1 - u[None] ** 3; Q[..., 2] = ring[:, None, 2] * u[None] ** .8 + H0 * .66 * (1 - u[None] ** .8) + 9 * fbm(np.stack([Q[..., 0] * .02, Q[..., 1] * .02, 0 * Q[..., 0]], -1), 4, 90) * e; N = 512; ext = 250.; gx, gy = np.meshgrid(np.linspace(-ext, ext, N), np.linspace(ext, -ext, N)); f1 = fbm(P3(gx, gy, 0, .03), 4, 91)[..., None]; f2 = fbm(P3(gx, gy, 0, .16), 4, 92)[..., None]; c2 = srgb('#94835a') * (1 + .20 * f1 + .2 * f2); q2 = sstep(.02, .22, f2 + f1 * .6); c2 = c2 * (1 - q2) + srgb('#4b5136') * (1 + .35 * f2) * q2; q3 = sstep(.3, .5, f1 - f2 * .5); c2 = c2 * (1 - q3) + srgb('#7a7066') * q3
    tm = tmat('CLIFF_top', img('cliff_top', c2), roughness=.95); b.surf(Q, tm, True, uv=np.stack([(Q[..., 0] + ext) / (2 * ext), (Q[..., 1] + ext) / (2 * ext)], -1))
    # talus blocks and the small summit shrine
    r = np.random.RandomState(4)
    for i in range(110): aa = r.uniform(-PI, 0); tt = r.uniform(.0, .3) ** 1.2; rr_ = float(shape(np.array([aa]), np.array([tt]))[0]); z = tt * H0 * float(rise(np.array([aa]))[0]); s = r.uniform(1.2, 4.2); rock(b, g['basaltr'], math.cos(aa) * rr_ * 1.12, math.sin(aa) * rr_, z + s * .2, s, i, 2, (1.2, 1, .8))
    p = Q[n // 2, 3]
    with b.at(p[0], p[1], p[2] - .2): b.box((3.2, 3.2, 2.8), (0, 0, 1.4), g['white'], .05); b.lathe([(1.5, 2.8), (1.5, 3.2), (1.1, 4.4), (.5, 5.6), (.2, 6.0)], g['saffron'], seg=16, crease=40); kalash_(b, g['gold'], 0, 0, 5.9, .9); b.tube([(2.4, 0, 0), (2.4, 0, 7)], .05, g['galv'], 6); b.add([(2.4, 0, 6.9), (4.4, .3, 6.2), (2.4, 0, 5.6)], [[0, 1, 2], [2, 1, 0]], g['flag']); b.lamp('POINT', (0, -2.6, 2.4), 300, WARM, .3)
    finish(b, 'dukes_nose_cliff', ground=False)

PARTS = dict(dargah_dome=dargah_dome, fort_hill=fort_hill, temple_mh=temple_mh, dukes_nose_cliff=dukes_nose_cliff)
def main():
    import lm_deccan2 as p2
    want = [a for a in sys.argv[1:]]; samples = 8 if want else 24; global finish; f0 = finish; finish = p2.finish = lambda b, name, **k: f0(b, name, samples, **k); reset(9); g = M(); g['basaltr'] = mat('T_rock_basalt__boulder', (.70, .66, .62), .9)
    for k, f in dict(**PARTS, **p2.PARTS).items():
        if not want or k in want:
            try: f(g)
            except Exception: import traceback; print('FAILED', k, flush=True); traceback.print_exc()
    export('lm_deccan' if not want else '_lm_' + want[0])
if __name__ == '__main__': sys.modules['lm_deccan'] = sys.modules['__main__']; main()
