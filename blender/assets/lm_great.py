"""lm_great: the great railway bridges. Every node is original geometry from published figures; what no source gives is marked approx.
chenab_arch   steel arch of 467 m: two leaning ribs (4.2 degrees), each a truss of concrete-filled boxes, wind bracing, spandrel piers up to 131 m, thrust blocks. Origin: middle of the span, track centre of OUR line, rail top.
              Sources: en.wikipedia.org/wiki/Chenab_Rail_Bridge, informahealthcare.com/doi/full/10.1080/10168664.2023.2186813 (lean, 25.5 m apart at the foot and 6 m at the crown, piers to 131 m, launched deck). Rib depth, panels, pier spacing: approx.
anji_pylon    one mast of 193 m, inverted Y, with 96 cables to the deck, 290 m on the long side. Origin: middle of the mast, rail top. Source: en.wikipedia.org/wiki/Anji_Khad_Bridge. Outline of the mast and cable spacing: approx.
steel_deck    46.7 m of plate girder deck 13.5 m wide for both tracks. x = 0 .. 46.7.
pier_tall     hollow concrete pier, 12 m tall downwards from the seat (stretched by the app).
godavari_span 97.55 m prestressed concrete bowstring: ribs .8 m wide, 1.1 to 1.7 m deep, 20 m rise, 12 pairs of hangers (icjonline.com ratnam.pdf). Drawn wide enough for both of our tracks; the real bridge has one.
godavari_pier twin D shaped mass concrete pier on its well, 12 m tall downwards from the seat.
Build: tools/slot.sh bash blender/assets/lm_great_build.sh     LM_LOD=0..2 picks the level."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from lm_struct import *
G, W_, C, CW, CD, BR = 'T_painted_metal__girder', 'T_painted_metal__walk', 'T_concrete__psc', 'T_concrete_worn__pier', 'T_concrete__dark', 'T_cast_iron_grime__bearing'
YC = -2.65; DECK = 46.7
def beam(m, p, q, w, h, mat=G, up=(0, 0, 1), c=.02):
    """Box member; only the near level has chamfers."""
    (m.pbox if LOD == 0 else m.bar)(p, q, w, h, mat, up, *((c,) if LOD == 0 else ()))
def rail(m, x0, x1, y, z, h=1.15, dx=2.4):
    if LOD > 1: m.bar((x0, y, z + h), (x1, y, z + h), .05, .06, W_); m.bar((x0, y, z + h * .5), (x1, y, z + h * .5), .035, .05, W_); return
    for k in (h, h * .66, h * .33): m.tube([(x0, y, z + k), (x1, y, z + k)], .022, W_, 6)
    for x in np.arange(x0 + dx / 2, x1, dx): m.bar((x, y, z), (x, y, z + h), .06, .06, W_, (1, 0, 0))

# ------------------------------------------------------------------ Chenab
HALF = 233.5; RISE = 118.; CROWN = -7.6; TH = math.radians(4.23)
def rib(x):
    """Centre line of the rib plane (z) and depth between its chords at x."""
    u = abs(x) / HALF; z = CROWN - 4.2 - RISE * (.80 * u ** 2 + .20 * u ** 4); return z, 7.6 + 3.6 * u ** 1.5
def ribs():
    n = 58; q = np.linspace(-HALF, HALF, 4001); z = np.array([rib(x)[0] for x in q]); s = np.r_[0, np.cumsum(np.hypot(np.diff(q), np.diff(z)))]; X = np.interp(np.linspace(0, s[-1], n + 1), s, q); out = []
    for x in X:
        z, d = rib(x); e = .5; t = unit(A(2 * e, 0, rib(x + e)[0] - rib(x - e)[0])); nn = A(-t[2], 0, t[0]); out.append((A(x, 0, z) + nn * d / 2, A(x, 0, z) - nn * d / 2))
    return X, out
def lean(p, sg):
    """Put a point of the flat rib into its leaning plane: 3 m from the middle at the crown, 12.75 at the foot."""
    d = CROWN - p[2]; return A(p[0], YC + sg * (4.0 + d * math.tan(TH) * 1.0), p[2])
def chenab():
    m = MB(); X, N = ribs(); n = len(X) - 1; far = LOD > 1
    for sg in (1, -1):
        for k in range(n):
            for c in (0, 1): p, q = lean(N[k][c], sg), lean(N[k + 1][c], sg); d = unit(q - p); beam(m, p - d * .25, q + d * .25, 1.25, 1.25, G, (0, sg * .07, 1), .05)
        for k in range(n + 1):
            a, b = lean(N[k][0], sg), lean(N[k][1], sg); beam(m, a, b, .62, .70, G, (1, 0, 0))
            if k < n: # one diagonal a panel, falling towards the foot
                r = 1 if k >= n // 2 else 0; p, q = (N[k][0], N[k + 1][1]) if r else (N[k + 1][0], N[k][1]); beam(m, lean(p, sg), lean(q, sg), .55, .62, G, (1, 0, 0))
            if LOD == 0:
                for c in (a, b): # bolted node: cover plates and flange splice
                    t = unit(A(1, 0, 0)); m.cbox(c + A(0, sg * .66, 0), (2.5, .05, 1.9), G, .01); m.cbox(c - A(0, sg * .66, 0), (2.5, .05, 1.9), G, .01)
            if LOD < 2 and k < n: p, q = lean(N[k][0], sg), lean(N[k + 1][0], sg); m.tube([p + A(0, -sg * .5, 1.7), q + A(0, -sg * .5, 1.7)], .025, W_, 5); m.tube([p + A(0, sg * .5, 1.7), q + A(0, sg * .5, 1.7)], .025, W_, 5); m.bar(p + A(0, -sg * .5, .6), p + A(0, -sg * .5, 1.7), .05, .05, W_, (1, 0, 0)); m.bar(p + A(0, sg * .5, .6), p + A(0, sg * .5, 1.7), .05, .05, W_, (1, 0, 0))
    for k in range(n + 1): # wind bracing between the ribs, in the planes of both chords
        for c in (0, 1):
            a, b = lean(N[k][c], 1), lean(N[k][c], -1)
            if k % 2 == 0: beam(m, a, b, .55, .6)
            if k + 2 <= n and k % 2 == 0: p, q = lean(N[k + 2][c], 1), lean(N[k + 2][c], -1); mid = (a + b + p + q) / 4; beam(m, a, q, .42, .45); beam(m, b, p, .42, .45); LOD == 0 and m.cbox(mid, (1.6, 1.6, .06), G, .01)
        if k % 4 == 0: a, b = lean(N[k][0], 1), lean(N[k][1], -1); beam(m, a, b, .38, .4, G, (1, 0, 0)); a, b = lean(N[k][0], -1), lean(N[k][1], 1); beam(m, a, b, .38, .4, G, (1, 0, 0))
    # spandrel piers
    ztop = -5.05
    for i in range(-5, 6):
        x = i * DECK * (1 if abs(i) < 5 else 1.0)
        if i == 0: continue
        foot = rib(x)[0] + rib(x)[1] / 2 * 1.15 if abs(i) < 5 else CROWN - RISE - 11; tower(m, x, foot, ztop)
    for x in (0,): m.cbox((0, YC, -6.35), (3.0, 9.6, 3.5), G, .03)
    # thrust blocks and pier bases, stepped concrete running into the hill
    for sx in (1, -1):
        zf = CROWN - 4.2 - RISE
        for sg in (1, -1):
            y = YC + sg * (4.0 + (CROWN - zf) * math.tan(TH)); w = 5.2
            m.plate([(-9.5, 1.5), (-3.5, 5.6), (26, 5.6), (30, -60), (9, -60), (-9.5, -9)], (sx * HALF, y, zf - 1.), (sx, 0, 0), (0, 0, 1), 2 * w, CW) # sloping bearing face, then the block runs into the hill
        m.cbox((sx * (HALF + 15), YC, zf - 34), (22, 35, 58), CD, .4)
    return m.build('chenab_arch')
def tower(m, x, z0, z1):
    """Steel pier: four leaning box legs, braced on every face."""
    H = z1 - z0; hx = lambda z: 1.35 + (z1 - z) * .018; hy = lambda z: 4.0 + max(0, (CROWN - z)) * math.tan(TH) if z < CROWN else 4.0; P = lambda sx, sg, z: A(x + sx * hx(z), YC + sg * hy(z), z); n = max(1, round(H / 11.5)); zs = np.linspace(z0, z1, n + 1); w = .95 if H > 40 else .8
    for sx in (1, -1):
        for sg in (1, -1): beam(m, P(sx, sg, z0), P(sx, sg, z1), w, w, G, (1, 0, 0), .04)
    for i, z in enumerate(zs):
        if i:
            for sg in (1, -1): beam(m, P(-1, sg, z - .4), P(1, sg, z - .4), .4, .45)
            for sx in (1, -1): beam(m, P(sx, 1, z - .4), P(sx, -1, z - .4), .45, .55)
        if i < n:
            z2 = zs[i + 1]
            for sx in (1, -1) if LOD < 2 or H < 30 else (1, -1): beam(m, P(sx, 1, z), P(sx, -1, z2), .36, .40, G, (1, 0, 0)); beam(m, P(sx, -1, z), P(sx, 1, z2), .36, .40, G, (1, 0, 0))
            for sg in (1, -1): beam(m, P(-1 if i % 2 else 1, sg, z), P(1 if i % 2 else -1, sg, z2), .30, .34, G, (0, 1, 0))
    m.cbox((x, YC, z1 + .10), (3.4, 9.4, .5), G, .02)
    for sg in (1, -1): m.cbox((x, YC + sg * 3.0, z1 + .45), (1.0, 1.0, .25), BR, .02)

def deck():
    """Two plate girders 3.6 m deep on 6 m centres with cross frames, a concrete ballast trough, walkways and wind rails."""
    m = MB(); L = DECK; W = 6.75; zs = -.72
    m.sweep(chamf([(-5.25, zs - .30), (5.25, zs - .30), (5.35, zs - .1), (5.35, -.06), (5.15, -.06), (5.1, zs), (-5.1, zs), (-5.15, -.06), (-5.35, -.06), (-5.35, zs - .1)], .02), (0, YC, 0), (L, YC, 0), (0, 0, 1), C, 1)
    for sg in (1, -1):
        m.sweep(secI(3.55, .75, .06, .03), (0, YC + sg * 3.0, zs - .32 - 1.78), (L, YC + sg * 3.0, zs - .32 - 1.78), (0, 0, 1), G, 1)
        n = 19 if LOD == 0 else 10 if LOD == 1 else 5
        for i in range(n + 1):
            x = min(L - .05, max(.05, L * i / n))
            for q in ((1, -1) if LOD == 0 else (1,)): m.bar((x, YC + sg * (3.0 + q * .17), zs - .42), (x, YC + sg * (3.0 + q * .17), zs - 3.78), .30, .03, G, (1, 0, 0))
            p = A(x, YC + sg * 3.2, zs - 1.9); LOD < 2 and m.bar(p, (x, YC + sg * (W - .1), zs - .16), .14, .14, G, (1, 0, 0)) # brackets under the walkway
        m.bar((0, YC + sg * 6.05, zs - .10), (L, YC + sg * 6.05, zs - .10), 1.38, .06, W_); m.bar((0, YC + sg * (W - .05), zs - .12), (L, YC + sg * (W - .05), zs - .12), .08, .30, G); rail(m, 0, L, YC + sg * (W - .12), zs - .06, 1.2)
        if LOD < 2: m.tube([(0, YC + sg * 5.55, zs + .1), (L, YC + sg * 5.55, zs + .1)], .06, 'T_rubber__cable', 6)
    k = 8 if LOD < 2 else 4
    for i in range(k + 1):
        x = min(L - .08, max(.08, L * i / k)); a, b = (x, YC - 2.9, zs - .75), (x, YC + 2.9, zs - .75); c, d = (x, YC - 2.9, zs - 3.6), (x, YC + 2.9, zs - 3.6); beam(m, a, b, .22, .24); beam(m, c, d, .22, .24)
        if LOD < 2: beam(m, a, (x, YC, zs - 3.6), .15, .15, G, (1, 0, 0)); beam(m, b, (x, YC, zs - 3.6), .15, .15, G, (1, 0, 0))
        if i < k: x2 = L * (i + 1) / k; beam(m, (x, YC - 2.9, zs - 3.7), (x2, YC + 2.9, zs - 3.7), .18, .16); LOD < 2 and beam(m, (x, YC + 2.9, zs - 3.7), (x2, YC - 2.9, zs - 3.7), .18, .16)
    return m.build('steel_deck')
def pier_tall():
    """Hollow rectangular pier with rounded corners and pour joints."""
    m = MB(); H = 12.; c = .9 if LOD < 2 else .5; sec = lambda a, b: chamf([(-a, -b), (a, -b), (a, b), (-a, b)], c); lv = np.linspace(0, -H, (13, 5, 2)[LOD])
    o = [(-1.75 + 0, -4.0)]; 
    def ring(z, k, d=0): a, b = 1.7 * k + d, 3.9 * k + d; r = .7; return [(a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r), (-a + r, -b)]
    R_ = []
    for i, z in enumerate(lv):
        k = 1 - z / H * .06; R_.append([(x, YC + y, z) for x, y in ring(z, k)])
        if 0 < i < len(lv) - 1 and LOD < 2: R_.append([(x, YC + y, z - .03) for x, y in ring(z, k, -.025)]); R_.append([(x, YC + y, z - .06) for x, y in ring(z, k)])
    V = np.array(R_); n = V.shape[1]; i = np.arange(n); j = (i + 1) % n; m.add(V, np.concatenate([np.c_[i + k * n, i + (k + 1) * n, j + (k + 1) * n, j + k * n] for k in range(len(V) - 1)]), None, CW)
    m.cbox((0, YC, -.02), (4.3, 9.0, .9), C, .08); 
    for sg in (1, -1): m.cbox((0, YC + sg * 3.0, .56), (.9, .9, .28), BR, .02)
    return m.build('pier_tall')

# ------------------------------------------------------------------ Anji Khad
UP, DOWN, MAIN, SIDE_ = 100., 93., 290., 183.
def anji():
    m = MB(); K = 14.; top = UP; hY = lambda z: 2.1 + max(0, (K + 26 - z)) * .155 # half gap of the legs, joined above 40 m
    def leg(sg, z0, z1, a0, b0, a1, b1, yf):
        n = max(1, int((z1 - z0) / (6 if LOD == 0 else 14 if LOD == 1 else 40))); R_ = []
        for i in range(n + 1): t = i / n; z = z0 + (z1 - z0) * t; a, b = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t; c = .5; y = YC + sg * yf(z); R_.append([(x, y + q, z) for x, q in ((a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b))])
        V = np.array(R_); k = V.shape[1]; i = np.arange(k); j = (i + 1) % k; m.add(V, np.concatenate([np.c_[i + q * k, j + q * k, j + (q + 1) * k, i + (q + 1) * k] for q in range(n)]), None, C)
        f = np.c_[np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)]; m.add(V[-1], None, f, C)
        if LOD == 0:
            for z in np.arange(z0 + 4, z1 - 2, 4.): t = (z - z0) / (z1 - z0); a, b = a0 + (a1 - a0) * t + .012, b0 + (b1 - b0) * t + .012; y = YC + sg * yf(z); [m.bar((x0, y0, z), (x1, y1, z), .02, .05, CD) for (x0, y0), (x1, y1) in (((-a + .5, y - b), (a - .5, y - b)), ((-a + .5, y + b), (a - .5, y + b)), ((-a, y - b + .5), (-a, y + b - .5)), ((a, y - b + .5), (a, y + b - .5)))] # pour joints
    for sg in (1, -1): leg(sg, -DOWN, K + 27, 5.2, 2.6, 3.2, 2.0, hY)
    leg(1, K + 24, top, 3.2, 3.6, 2.5, 2.4, lambda z: 0)
    zc = -5.6; m.cbox((0, YC, zc), (6.0, 2 * hY(zc), 3.4), C, .15); m.cbox((0, YC, -62), (6.4, 2 * hY(-62), 4.5), C, .2) # cross beams
    m.cbox((0, YC, -DOWN - 3), (24, 48, 10), CW, .5); m.cbox((0, YC, -DOWN - 24), (30, 54, 34), CW, .5); m.cbox((0, YC, top + .9), (3.6, 3.6, 1.8), CD, .1); m.tube([(0, YC, top + 1), (0, YC, top + 6)], .09, W_, 6)
    # 24 stays a side in each of two planes; anchors stacked down the mast
    N = 24
    for sx, span, x0 in ((-1, MAIN - 8, 26.), (1, SIDE_ - 8, 24.)):
        for i in range(N):
            t = i / (N - 1); x = sx * (x0 + (span - x0) * t); zt = 47 + (top - 5 - 47) * t ** .8
            for sg in (1, -1):
                a, b = A(sx * 2.4, YC + sg * 1.6, zt), A(x, YC + sg * 6.95, -.55); L_ = np.linalg.norm(b - a); g = [a + (b - a) * u - A(0, 0, 1) * L_ * .012 * 4 * u * (1 - u) for u in (np.linspace(0, 1, (9, 6, 3)[LOD]))]; m.tube(g, (.085, .12, .20)[LOD], 'T_painted_metal__white', (8, 6, 3)[LOD])
                if LOD < 2: d = unit(b - a); m.cyl(b - d * 3.2, b + d * .6, .16, W_, 10, ch=.02); m.cbox(b + A(0, 0, -.35), (1.4, .5, .9), G, .03); m.cbox(a, (1.2, .7, .7), CD, .04)
    return m.build('anji_pylon')

# ------------------------------------------------------------------ Godavari
def godavari():
    m = MB(); L = 97.55; a, e = 1.0, L - 1.0; YS = (4.05, -9.35); c0 = 1.775 + .8; S = 94.; xm = L / 2; zs = -.72; za = -2.3 # za: centre of gravity of the tie
    arch = lambda x: za + 20. * (1 - ((x - xm) / (S / 2)) ** 2); dep = lambda x: 1.15 + .55 * ((x - xm) / (S / 2)) ** 2
    # box girder: slab, sloping webs, bottom slab, with cross ribs at the hangers
    box_ = [(-6.9, zs - .02), (-6.9, zs - .42), (-4.6, zs - .75), (-3.4, -4.05), (3.4, -4.05), (4.6, zs - .75), (6.9, zs - .42), (6.9, zs - .02), (5.35, zs - .02), (5.35, -.10), (5.15, -.10), (5.1, zs), (-5.1, zs), (-5.15, -.10), (-5.35, -.10), (-5.35, zs - .02)]
    m.sweep(chamf(box_, .03), (.35, YC, 0), (L - .35, YC, 0), (0, 0, 1), C, 12); xh = [xm + (i - 5.5) * 7.0 for i in range(12)]
    for x in xh + [1.6, L - 1.6]: m.plate([(-6.88, zs - .44), (6.88, zs - .44), (6.88, zs - .9), (4.0, -3.5), (-4.0, -3.5), (-6.88, zs - .9)], (x, YC, 0), (0, 1, 0), (0, 0, 1), .45, C)
    n = (56, 28, 16)[LOD]; X = np.linspace(xm - S / 2 - 1.2, xm + S / 2 + 1.2, n + 1)
    for y in YS:
        R_ = []
        for x in X: z, d = arch(x), dep(x); sl = -40. * (x - xm) / (S / 2) ** 2; t = unit(A(1, 0, sl)); nn = A(-t[2], 0, t[0]); p = A(x, y, z); R_.append([p + nn * d / 2 + A(0, .4, 0), p + nn * d / 2 - A(0, .4, 0), p - nn * d / 2 - A(0, .4, 0), p - nn * d / 2 + A(0, .4, 0)])
        V = np.array(R_); i = np.arange(4); j = (i + 1) % 4
        for q in range(4): # faces with their own corners, so the edges stay sharp
            m.add(np.stack([V[:, q], V[:, (q + 1) % 4]], 1), [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(n)], None, C)
        m.cbox((1.6, y, za + .6), (3.0, 1.25, 4.2), C, .06); m.cbox((L - 1.6, y, za + .6), (3.0, 1.25, 4.2), C, .06) # springing blocks
        for x in xh:
            zt = arch(x) - dep(x) / 2; m.tube([(x, y, zs - .3), (x, y, zt + .1)], (.075, .085, .11)[LOD], 'T_painted_metal__black', (10, 6, 3)[LOD])
            if LOD < 2: m.cyl((x, y, zs - .02), (x, y, zs + .55), .15, W_, 12); m.cyl((x, y, zt + .02), (x, y, zt - .35), .15, W_, 12); m.cbox((x, y, arch(x) + dep(x) / 2 + .12), (.7, .55, .28), CD, .03)
        if LOD == 0:
            for k in range(1, 14): x = xm + (k - 7) * 6.6; d = dep(x); m.cbox((x, y, arch(x)), (.03, .815, d * 1.05), CD, .002) # pour joints
    for x in [xm + k * 9.4 for k in range(-3, 4)]: # Vierendeel struts, all well above the contact wire
        z = arch(x)
        if z - .7 > 8.6: m.cbox((x, YC, z), (.55, YS[0] - YS[1] - .7, .85), C, .05); 
    for sg in (1, -1): rail(m, .4, L - .4, YC + sg * 6.78, zs, 1.1, 2.4)
    if LOD < 2:
        for sg in (1, -1): m.tube([(.4, YC + sg * 5.6, zs + .12), (L - .4, YC + sg * 5.6, zs + .12)], .07, 'T_rubber__cable', 6)
        for x in np.arange(5, L, 9.7):
            for sg in (1, -1): m.cyl((x, YC + sg * 5.0, zs - .5), (x, YC + sg * 5.0, zs - 1.15), .07, W_, 8)
    return m.build('godavari_span')
def godavari_pier():
    m = MB(); H = 12.; n = (28, 16, 8)[LOD]
    def st(z, hx, hy, k=1.): # stadium ring
        o = []
        for i in range(n // 2 + 1): t = math.pi * i / (n // 2); o.append((hx * math.cos(t), YC + hy - hx + hx * math.sin(t), z))
        for i in range(n // 2 + 1): t = math.pi * i / (n // 2) + math.pi; o.append((hx * math.cos(t), YC - hy + hx + hx * math.sin(t), z))
        return o
    P = [(0, 2.45, 7.6), (-.9, 2.45, 7.6), (-1.5, 2.0, 7.0), (-1.55, 2.0, 7.0), (-H + 2.2, 2.35, 7.35), (-H + 2.2, 3.7, 8.8), (-H, 3.75, 8.85)]
    if LOD == 0: P = P[:4] + [q for z in np.arange(-2.6, -H + 2.6, -1.1) for q in ((z, 2.0 + (-1.55 - z) * .042, 7.0 + (-1.55 - z) * .042), (z - .02, 1.98 + (-1.55 - z) * .042, 6.98 + (-1.55 - z) * .042), (z - .05, 1.98 + (-1.55 - z) * .042, 6.98 + (-1.55 - z) * .042), (z - .07, 2.0 + (-1.55 - z) * .042, 7.0 + (-1.55 - z) * .042))] + P[4:]
    V = np.array([st(*p) for p in P]); k = V.shape[1]; i = np.arange(k); j = (i + 1) % k; m.add(V, np.concatenate([np.c_[i + q * k, i + (q + 1) * k, j + (q + 1) * k, j + q * k] for q in range(len(P) - 1)]), None, CW); f = np.c_[np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)]; m.add(V[0], None, f, C)
    for sx in (1, -1):
        for y in (3.0, -3.0): m.cbox((sx * 1.2, YC + y, .13), (1.1, 1.3, .30), BR, .03)
    return m.build('godavari_pier')

BUILD = dict(steel_deck=deck, pier_tall=pier_tall, chenab_arch=chenab, anji_pylon=anji, godavari_span=godavari, godavari_pier=godavari_pier)
if __name__ == '__main__':
    import time; reset(3); only = [a for a in sys.argv[1:] if a in BUILD]; O = {}
    for k, f in BUILD.items():
        if only and k not in only: continue
        t = time.time(); reseed(100 + list(BUILD).index(k)); O[k] = f(); print(k, tris([O[k]]), f'{time.time()-t:.1f}s', flush=True)
    if '--prev' in sys.argv:
        V = dict(chenab_arch=[((-330, 420, 40), (0, 0, -55), 34), ((-60, 45, -2), (30, 0, -22), 28)], anji_pylon=[((-300, 330, 60), (-40, 0, 5), 34), ((-70, 60, 8), (0, -2, 30), 24)], godavari_span=[((-24, 40, 6), (45, 0, 3), 32), ((-6, 0, 2.6), (60, -1, 5), 22)], steel_deck=[((-10, 24, 2), (20, 0, -2.5), 32)], pier_tall=[((-14, 20, -2), (0, -2, -6), 34)], godavari_pier=[((-16, 22, 2), (0, -2, -6), 34)])
        for k in O:
            solo(k, *(['steel_deck'] if k in ('chenab_arch', 'anji_pylon') and 'steel_deck' in O else []))
            if k in ('chenab_arch', 'anji_pylon') and 'steel_deck' in O:
                D = [dup(O['steel_deck'], at=(x, 0, 0), name=f'dk{i}') for i, x in enumerate(np.arange(-6, 6) * DECK)]; O['steel_deck'].hide_render = True; [setattr(d, 'hide_render', False) for d in D]
            else: D = []
            for i, (e, a, l) in enumerate(V[k]): preview(f'lmg_{k}_{i}', e, a, lens=l, samples=8, res=(960, 600))
            for d in D: bpy.data.objects.remove(d)
        sys.exit()
    for k, o in O.items(): t = time.time(); bake_one(o, samples=(16, 24, 32)[LOD], ground={'chenab_arch': -150, 'anji_pylon': -98, 'godavari_pier': -12.2, 'pier_tall': -12.2}.get(k, -20)); print('baked', k, f'{time.time()-t:.0f}s', flush=True)
    set_tints(); export('lm_great' + ('' if not LOD else f'_l{LOD}'), wrap(list(O.values())))
