"""veg_ground: crop and ground-cover patches for instancing. Original, scripted.
Run: python3 blender/assets/veg_ground_tex.py; tools/slot.sh python3 blender/assets/veg_ground.py [--only a,b] [--fast]; tools/slot.sh node blender/assets/veg_ground_pack.mjs
LOD0 = real blades, leaves, stems and flowers. LOD1 = crossed cards of clumps rendered from LOD0. LOD2 = patch-wide cards rendered from LOD0 plus a top card for drone views.
UV0 = atlas; UV1 (UV2 in three: uv1) = (bend weight 0 root..1 tip, random phase per plant/leaf). COLOR_0.a = sky visibility."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from kit import *
import json
from PIL import Image
SRC = f'{ROOT}/blender/assets/veg_ground_src'; TMP = '/tmp/veg_ground'; os.makedirs(TMP, exist_ok=True)
AT = 2048
def _cells():
    t = open(f'{ROOT}/blender/assets/veg_ground_tex.py').read(); ns = {}; exec(t[t.index('STRIPS ='):t.index('R = random.Random')], ns); return ns['CELLS']
CELLS = _cells()
def rect(name, pad=2):
    x, y, w, h = CELLS[name]; pad = 5 if y == 0 else pad; return ((x + pad) / AT, 1 - (y + h - pad) / AT, (x + w - pad) / AT, 1 - (y + pad) / AT)   # u0,v0(bottom),u1,v1(top)
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
A = np.array; UP = A([0, 0, 1.])
def nz(v): return v / max(1e-9, np.linalg.norm(v))
PROF = {'grass': lambda t: min(1, .6 + 2.2 * t) * max(0, 1 - t ** 2.6), 'cane': lambda t: min(1, .5 + 4 * t) * max(0, 1 - t ** 2.2), 'const': lambda t: 1., 'agave': lambda t: (.62 + .75 * sin(pi * min(1, t * .95 + .05) ** 1.15)) * (1 - t ** 3) ** .8}
class G:
    def __init__(s): s.v = []; s.n = []; s.uv = []; s.sw = []; s.f = []; s.top = 1.; s.ph = 0.; s.w0 = 0.
    def add(s, v, n, uv, sw, f): b = len(s.v); s.v += v; s.n += n; s.uv += uv; s.sw += sw; s.f += [tuple(i + b for i in t) for t in f]
    def bend(s, z, extra=0.): return min(1., s.w0 + (max(0, z) / s.top) ** 1.5 * .85 + extra)
    def blade(s, p, az, L, W, a0, a1, seg, cell, prof='grass', fold=0., twist=0., bias=.35, pw=1.3, ph=None, flap=.15, roll=0., side=1, kink=None, r=None):
        """Strip from p. az = compass of lean, a0/a1 = angle from vertical at root/tip (degrees). fold>0 gives a V section with midrib."""
        r = r or rect(cell); f = PROF[prof]; ph = s.ph + R.random() * .25 if ph is None else ph; ph %= 1; P = A(p, float); v = []; n = []; uv = []; sw = []; k = 3 if fold else 2; cl = []; F = []
        for i in range(seg + 1):
            t = i / seg; a = rad(a0 + (a1 - a0) * t ** pw); a += rad(kink[1]) if kink and t > kink[0] else 0; tan = A([sin(a) * cos(az), sin(a) * sin(az), cos(a)]); sd = A([-sin(az), cos(az), 0.]); nn = np.cross(tan, sd); tw = roll + twist * t
            sd2 = sd * cos(tw) + nn * sin(tw); nn = np.cross(tan, sd2); w = W * f(t) / 2; vv = r[1] + (r[3] - r[1]) * t; e = s.bend(P[2], flap * t)
            if i == seg and w < W * .06: v.append(P.copy()); n.append(nz(nn + UP * bias)); uv.append(((r[0] + r[2]) / 2, vv)); sw.append((e, ph)); F += [(len(v) - 1 - k + j, len(v) - k + j, len(v) - 1) for j in range(k - 1)]
            else:
                if fold: q = [P - sd2 * w, P - nn * fold * w, P + sd2 * w]; m = [nn - sd2 * -fold * .0 + sd2 * fold * .7, nn, nn - sd2 * fold * .7]; uu = [r[0], (r[0] + r[2]) / 2, r[2]]
                else: q = [P - sd2 * w, P + sd2 * w]; m = [nn - sd2 * .35, nn + sd2 * .35]; uu = [r[0], r[2]]
                v += q; n += [nz(x + UP * bias) for x in m]; uv += [(x, vv) for x in uu]; sw += [(e, ph)] * k
                if i: b = len(v) - 2 * k; [F.extend([(b + j, b + j + 1, b + j + 1 + k), (b + j, b + j + 1 + k, b + j + k)]) for j in range(k - 1)]
            if i < seg: P = P + tan * L / seg
            cl.append(P.copy())
        # winding: make triangles agree with the normals
        c = np.cross(v[F[0][1]] - v[F[0][0]], v[F[0][2]] - v[F[0][0]]); F = [(a, b, c2) if np.dot(c, n[F[0][0]]) >= 0 else (a, c2, b) for a, b, c2 in F]; s.add(v, n, uv, sw, F); return P
    def card(s, p, az, w, h, cell, lean=0., lean1=None, seg=1, bias=.6, cross=1, flap=.1, r=None, roll=0.):
        for i in range(cross): s.blade(p, az + pi * i / max(1, cross) + (0 if i == 0 else R.uniform(-.2, .2)), h, w, lean, lean if lean1 is None else lean1, seg, cell, 'const', bias=bias, flap=flap, r=r, roll=roll)
    def stem(s, pts, r0, r1, sides, cell, v0=0., v1=1., cap=False):
        r = rect(cell); pts = [A(p, float) for p in pts]; m = len(pts); v = []; n = []; uv = []; sw = []; F = []; ph = s.ph
        for i, p in enumerate(pts):
            d = nz(pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]); x = nz(np.cross(d, A([.31, .95, .02]))); y = np.cross(d, x); rr = r0 + (r1 - r0) * i / (m - 1)
            for j in range(sides + 1): a = 2 * pi * j / sides; o = x * cos(a) + y * sin(a); v.append(p + o * rr); n.append(o); uv.append((r[0] + (r[2] - r[0]) * j / sides, r[1] + (r[3] - r[1]) * (v0 + (v1 - v0) * i / (m - 1)))); sw.append((s.bend(p[2]), ph))
        for i in range(m - 1):
            for j in range(sides): a = i * (sides + 1) + j; b = a + sides + 1; F += [(a, a + 1, b + 1), (a, b + 1, b)]
        s.add(v, n, uv, sw, F)
    def spindle(s, p, d, L, rad_, sides, rings, cell):
        """Solid seed head."""
        r = rect(cell, 34 if cell == 'jowar_head' else 6); d = nz(A(d, float)); x = nz(np.cross(d, A([.3, .9, .1]))); y = np.cross(d, x); v = []; n = []; uv = []; sw = []; F = []; e = s.bend(p[2], .1)
        for i in range(rings + 1):
            t = i / rings; w = rad_ * max(.12, sin(pi * (.1 + .85 * t) ** .85) ** .7)
            for j in range(sides + 1): a = 2 * pi * j / sides; o = x * cos(a) + y * sin(a); v.append(A(p) + d * L * t + o * w); n.append(nz(o + d * (t - .5) + UP * .2)); uv.append((r[0] + (r[2] - r[0]) * j / sides, r[1] + (r[3] - r[1]) * t)); sw.append((e, s.ph))
        for i in range(rings):
            for j in range(sides): a = i * (sides + 1) + j; b = a + sides + 1; F += [(a, a + 1, b + 1), (a, b + 1, b)]
        s.add(v, n, uv, sw, F)
    def disc(s, p, nrm, r_, cell, sides=8, dome=0., az=0., wavy=0., crop=.96, flap=0.):
        """Fan with raised or cupped centre: flower heads, floating leaves."""
        r = rect(cell); cx, cy, hw, hh = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) / 2 * crop, (r[3] - r[1]) / 2 * crop; nrm = nz(A(nrm, float)); x = nz(np.cross(A([.2, .97, .1]), nrm)); y = np.cross(nrm, x); e = s.bend(p[2], flap); P = A(p, float)
        v = [P + nrm * dome]; n = [nrm]; uv = [(cx, cy)]; sw = [(e, s.ph)]
        for j in range(sides): a = az + 2 * pi * j / sides; o = x * cos(a) + y * sin(a); v.append(P + o * r_ + nrm * (wavy * sin(a * 3 + az) + wavy * .6 * sin(a * 2))); n.append(nz(nrm + o * (dome / r_) * 1.6)); uv.append((cx + cos(a) * hw, cy + sin(a) * hh)); sw.append((e, s.ph))
        s.add(v, n, uv, sw, [(0, 1 + j, 1 + (j + 1) % sides) for j in range(sides)])
    def pompon(s, p, nrm, r_, cell, sides, az):
        """Ruffled ball flower: crown, bulge and tucked underside."""
        r = rect(cell); cx, cy, hw, hh = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) * .46, (r[3] - r[1]) * .46; x = nz(np.cross(A([.2, .97, .1]), nrm)); y = np.cross(nrm, x); e = s.bend(p[2]); v = [p + nrm * r_ * .85]; n = [nrm]; uv = [(cx, cy)]; sw = [(e, s.ph)]
        for k, (rr, zz, uu) in enumerate(((.98, .12, .82), (.45, -.55, .98))):
            for j in range(sides): a = az + 2 * pi * (j + k * .5) / sides; o = x * cos(a) + y * sin(a); v.append(p + o * r_ * rr + nrm * r_ * zz); n.append(nz(o + nrm * (.55 - .8 * k))); uv.append((cx + cos(a) * hw * uu, cy + sin(a) * hh * uu)); sw.append((e, s.ph))
        F = [(0, 1 + j, 1 + (j + 1) % sides) for j in range(sides)]
        for j in range(sides): a, b, c, d = 1 + j, 1 + (j + 1) % sides, 1 + sides + j, 1 + sides + (j + 1) % sides; F += [(a, c, b), (b, c, d)]
        s.add(v, n, uv, sw, F)
R = random.Random(1)
U = R.uniform
def grid(nx, ny, w, h, jx, jy=None): jy = jx if jy is None else jy; return [((i + .5) / nx * w - w / 2 + U(-jx, jx), (j + .5) / ny * h - h / 2 + U(-jy, jy)) for j in range(ny) for i in range(nx)]
def plant(g, top, w0=0.): g.top = top; g.ph = R.random(); g.w0 = w0

# ------------------------------------------------ species: each draws one CLUMP at (x, y); patches place them
def rice(g, x, y, gold=0., H=.92, tuft=True, nb=4):
    plant(g, H); h = H * U(.9, 1.08); az = U(0, 6.28); gl = R.random() < gold; c = 'paddy_gold' if gl else 'paddy'
    if tuft: g.card((x, y, 0), az, .32, h * .86, 'tuft_paddy_gold' if gl else 'tuft_paddy', U(-3, 3), U(4, 12), 2, cross=2)
    for i in range(nb): a = az + i * 6.28 / nb + U(-.5, .5); g.blade((x + cos(a) * .025, y + sin(a) * .025, 0), a, h * U(.85, 1.12), .016 * U(.9, 1.25), U(4, 14), U(35, 105), 3, c, twist=U(-.6, .6), pw=2)
    if R.random() < (.95 if gl else .55): a = U(0, 6.28); q = (x + cos(a) * .05, y + sin(a) * .05, h * .70); g.card(q, a, .085, .3, 'pan_gold' if gl or R.random() < .2 else 'pan_green', U(6, 18), U(80, 125) if gl else U(35, 80), 3, bias=.5, flap=.3)
def wheat(g, x, y):
    plant(g, .82); h = .74 * U(.9, 1.1); az = U(0, 6.28); g.card((x, y, 0), az, .24, h * .82, 'tuft_wheat', U(-3, 3), U(2, 9), 1, cross=2)
    for i in range(3): a = az + i * 2.1 + U(-.4, .4); g.blade((x, y, h * .15), a, h * U(.6, .8), .012, U(6, 16), U(50, 125), 3, 'wheat', pw=2, twist=U(-.5, .5))
    for i in range(2): a = U(0, 6.28); q = (x + cos(a) * .035, y + sin(a) * .035, h * U(.78, .92)); g.card(q, a, .045, .15, 'wheat_ear', U(2, 10), U(8, 26), 1, bias=.3, cross=2, flap=.2)
def cane(g, x, y, H=2.35, plume=.3):
    plant(g, H + .5); h = H * U(.78, 1.05); a = U(0, 6.28); lean = U(.02, .16); k = (cos(a) * lean, sin(a) * lean); pt = lambda t: (x + k[0] * t * t * h, y + k[1] * t * t * h, h * t * .84); g.stem([pt(0), pt(.4), pt(.75), pt(1)], .0165, .011, 3, 'cane_stem'); az = U(0, 6.28)
    for i in range(3): t = .2 + .13 * i + U(-.05, .05); g.blade(pt(t), U(0, 6.28), U(.55, .9), .045, U(18, 40), U(150, 178), 3, 'cane_dry', 'cane', twist=U(-1.5, 1.5), pw=.7)
    n = 9
    for i in range(n): t = .5 + .5 * (i / n) ** .9; az += pi + U(-.45, .45); q = i / n; g.blade(pt(t), az, U(1.0, 1.35) * (1.05 - .25 * q), .062 * U(.9, 1.1), 26 - 18 * q + U(-5, 5), U(88, 150) - 45 * q, 3, 'cane', 'cane', fold=.35 if i % 3 == 0 else 0, twist=U(-.7, .7), pw=1.7, flap=.3)
    if R.random() < plume: p = pt(1); g.stem([p, (p[0] + k[0] * .3, p[1] + k[1] * .3, p[2] + .5)], .006, .004, 3, 'stem_straw'); g.card((p[0], p[1], p[2] + .28), a, .28, .68, 'cane_plume', U(2, 8), U(10, 26), 2, cross=2, flap=.3)
def jowar(g, x, y, H=1.75):
    plant(g, H); h = H * U(.88, 1.08); a = U(0, 6.28); l = U(0, .06); pt = lambda t: (x + cos(a) * l * t * t * h, y + sin(a) * l * t * t * h, h * t); g.stem([pt(0), pt(.5), pt(.9)], .0105, .0055, 3, 'stem_green'); az = R.choice((0, pi)) + U(-.7, .7)
    for i in range(7): t = .12 + .105 * i; az += pi + U(-.4, .4); g.blade(pt(t), az, U(.52, .75) * (1.1 - .5 * abs(i / 6 - .5)), .058, U(22, 36), U(95, 150), 4, 'straw' if i < 2 else 'jowar', 'cane', fold=.3 if i % 3 == 0 else 0, twist=U(-.8, .8), pw=1.5, flap=.25)
    b = U(0, 6.28); g.spindle(pt(.885), (cos(b) * .12, sin(b) * .12, 1), U(.17, .22), U(.034, .046), 5, 4, 'jowar_head')
def tur(g, x, y, H=1.55):
    plant(g, H); h = H * U(.9, 1.1); g.stem([(x, y, 0), (x + U(-.03, .03), y + U(-.03, .03), h * .4), (x + U(-.05, .05), y + U(-.05, .05), h * .74)], .013, .006, 4, 'stem_red'); az = U(0, 6.28)
    for i in range(8):
        az += 2.4 + U(-.3, .3); t = .14 + .07 * i; L = h * (.62 - .035 * i) * U(.9, 1.1); a = rad(U(17, 30)); b = A([x, y, h * t]); d = A([sin(a) * cos(az), sin(a) * sin(az), cos(a)]); e = b + d * L; g.stem([b, b + d * L * .5 + UP * .01, e], .0065, .003, 3, 'stem_red')
        for k in range(7): f = .3 + .68 * k / 6; q = b + d * L * f; up = U(12, 34) if k == 6 else U(32, 68); g.card(q - d * .04, az + k * 2.4 + U(-.4, .4), .27 * U(.85, 1.15), .46 * U(.85, 1.15), 'tur_fl' if f > .55 and R.random() < .55 else 'tur', up, up + U(5, 35), 1, bias=.55, flap=.15)
    for k in range(24): a = U(0, 6.28); q = U(.05, .3); g.card((x + cos(a) * q, y + sin(a) * q, h * U(.14, .66)), a, .28, .48, 'tur', U(10, 45), U(30, 70), 1, bias=.5)
    for k in range(4): g.card((x, y, h * U(.5, .72)), U(0, 6.28), .22, .42, 'tur_fl', U(4, 24), None, 1, bias=.5)
def cotton(g, x, y, H=1.0):
    plant(g, H * 1.6); h = H * U(.88, 1.12); g.stem([(x, y, 0), (x + U(-.03, .03), y + U(-.03, .03), h * .55), (x + U(-.04, .04), y, h)], .009, .003, 4, 'stem_red'); az = U(0, 6.28)
    for i in range(10):
        az += 2.4 + U(-.3, .3); t = .15 + .078 * i; L = .42 * (1.12 - .85 * t) * U(.85, 1.15); a = rad(U(48, 66)); b = A([x, y, h * t]); d = A([sin(a) * cos(az), sin(a) * sin(az), cos(a)]); e = b + d * L; g.stem([b, e], .0045, .0025, 3, 'stem_red')
        for k in range(5): f = .22 + .19 * k; q = b + d * L * f; r = U(.125, .19); g.blade(q, az + (k * 2.1 - 1.6) + U(-.4, .4), r * 1.1, r, U(45, 85), U(95, 135), 1, 'cotton_leaf', 'const', fold=.22 if k % 3 == 0 else 0, bias=.5)
        for k in range(2):
            if R.random() < .3: continue
            q = b + d * L * (.7 + .32 * k) + A([U(-.03, .03), U(-.03, .03), .012]); s = U(.062, .084); g.disc(q + UP * s * .15, A([cos(az) * .7, sin(az) * .7, .55]), s * .56, 'boll', 6, s * .3, U(0, 6)); g.card(q - UP * s * .5, az + 1.2, s, s, 'boll', 0, None, 1, bias=.5, cross=2)
    g.card((x, y, h * .93), U(0, 6), .1, .1, 'cotton_fl', 20, None, 1); 
    for k in range(4): g.blade((x, y, h * U(.88, .98)), k * 1.6 + U(-.3, .3), .12, .11, U(30, 60), U(80, 110), 1, 'cotton_leaf', 'const', fold=.2, bias=.5)
def mustard(g, x, y, H=1.2):
    plant(g, H); h = H * U(.85, 1.1); a = U(0, 6.28); l = U(0, .07); pt = lambda t: A([x + cos(a) * l * t * h, y + sin(a) * l * t * h, h * t]); g.stem([pt(0), pt(.85)], .006, .003, 3, 'stem_green'); az = U(0, 6.28)
    for i in range(6): az += 2.4; t = .06 + .1 * i; g.blade(pt(t), az, .3 * (1.1 - t), .125 * (1.1 - t), U(38, 55), U(90, 125), 2, 'mustard_leaf', 'const', bias=.5)
    for i in range(4): az += 2.4; b = pt(.42 + .1 * i); L = h * (.42 - .05 * i); e = b + A([cos(az) * .42, sin(az) * .42, .9]) * L * .8; g.blade(b, az, L * .85, .008, 24, 20, 1, 'stem_green', 'const'); g.card(e - UP * .05, az, U(.14, .19), .17, 'mustard_fl', U(5, 22), None, 1, cross=2, bias=.7, flap=.2)
    g.card(pt(.82), az, .2, .21, 'mustard_fl', 3, None, 1, cross=2, bias=.7, flap=.2)
def stub(g, x, y):
    plant(g, 1.2); az = U(0, 6.28); h = U(.13, .21)
    for i in range(7): a = az + i * .9 + U(-.3, .3); r = U(.005, .04); g.blade((x + cos(a) * r, y + sin(a) * r, 0), a, h * U(.7, 1.15), .0095, U(2, 22), U(4, 32), 1, 'straw', 'const', bias=.6)
    if R.random() < .4: g.blade((x, y, 0), U(0, 6.28), U(.1, .22), .009, 15, 70, 2, 'paddy', bias=.6)
    if R.random() < .8: a = U(0, 6.28); g.blade((x + U(-.08, .08), y + U(-.08, .08), U(.006, .03)), a, U(.18, .4), .011, 88, U(86, 93), 2, R.choice(['straw', 'paddy_gold', 'straw']), 'const', bias=.8, roll=U(-.3, .3))
def tussock(g, x, y, H, dry, spread=1., heads=0, n=14, tuft=2, cellT=None, wd=.0085):
    plant(g, H * 1.05); az = U(0, 6.28); c = 'grass_dry' if dry else 'grass_green'
    for i in range(tuft): a = az + i * pi / tuft + U(-.3, .3); g.card((x, y, -.01), a, H * .72 * spread, H * U(.72, .92), cellT or (R.choice(['tuft_dry', 'tuft_dry2']) if dry else 'tuft_green'), U(-8, 8), U(-6, 16), 2, bias=.6)
    for i in range(n): a = az + i * 2.4 + U(-.3, .3); r = U(.005, .05) * spread; q = U(0, 1); g.blade((x + cos(a) * r, y + sin(a) * r, 0), a, H * U(.75, 1.15), wd * U(.8, 1.35), U(3, 18) + 26 * q * spread, U(30, 80) + 50 * q * spread, 3, 'grass_dry' if (dry or R.random() < .18) else 'grass_green', twist=U(-1, 1), pw=1.7, bias=.45, flap=.25)
    for i in range(heads): a = U(0, 6.28); l = U(3, 16); h = H * U(1.0, 1.3); g.blade((x, y, 0), a, h, .0045, l * .5, l, 1, 'grass_dry', 'const', flap=.2); g.card((x + sin(rad(l * .8)) * h * cos(a), y + sin(rad(l * .8)) * h * sin(a), cos(rad(l * .8)) * h - .04), a, .085, .15, 'seedhead', l, l + 18, 1, cross=2, flap=.3)
def reed(g, x, y, H=2.3, plume=.5):
    plant(g, H + .2); h = H * U(.75, 1.08); a = U(0, 6.28); l = U(.02, .14); pt = lambda t: A([x + cos(a) * l * t * t * h, y + sin(a) * l * t * t * h, h * t * .92]); g.stem([pt(0), pt(.5), pt(1)], .008, .004, 3, 'stem_straw' if R.random() < .35 else 'stem_green'); az = U(0, 6.28)
    for i in range(8): t = .16 + .1 * i; az += pi + U(-.6, .6); g.blade(pt(t), az, U(.42, .66), .03, U(18, 34), U(70, 130), 3, 'reed' if i > 1 else 'straw', twist=U(-.8, .8), pw=1.6, flap=.3)
    if R.random() < plume: g.card(pt(.96), a, .2, .42, 'reed_plume', U(4, 12), U(22, 55), 2, cross=2, flap=.3)
def lantana(g, x, y, R0=.62, H=1.05, n=66):
    plant(g, H * 1.5)
    for i in range(11): a = i * 2.4; r = R0 * U(.5, .95); g.stem([(x, y, 0), (x + cos(a) * r * .5, y + sin(a) * r * .5, H * U(.45, .65)), (x + cos(a) * r, y + sin(a) * r, H * U(.4, .8))], .008, .003, 3, 'twig')
    for i in range(n):
        q = (i + .5) / n; el = math.asin(min(1, q * 1.02)); a = i * 2.39996 + U(-.2, .2); lump = 1 + .2 * sin(a * 3 + 1) * cos(el) + .14 * sin(a * 5 + el * 4) + .12 * sin(el * 7 + a * 2); d = A([cos(el) * cos(a), cos(el) * sin(a), sin(el)]); p = A([x, y, H * .16]) + d * A([R0, R0, H * .68]) * lump * U(.62, .92); s = U(.2, .31); t = 90 - math.degrees(el); g.card(p - d * s * .4 - UP * .04, a + U(-1.1, 1.1), s, s, 'lantana', max(2, min(48, t * .62) + U(-24, 14)), min(70, t * .7) + U(5, 30), 2 if i % 2 else 1, bias=.75, cross=1, flap=.12)
        if i % 3 == 0: g.card(p - d * s * .6, a + pi / 2, s, s, 'lantana', U(0, 25), None, 1, bias=.75)
def calotropis(g, x, y, H=1.35, stems=7):
    plant(g, H * 1.5)
    for s in range(stems):
        az = s * 2.4 + U(-.3, .3); l = rad(U(6, 30)) if s else .05; h = H * U(.6, 1.02); d = A([sin(l) * cos(az), sin(l) * sin(az), cos(l)]); b = A([x + cos(az) * .05, y + sin(az) * .05, 0]); g.ph = R.random(); g.stem([b, b + d * h * .5, b + d * h + UP * h * .04], .014, .007, 4, 'stem_green' if s % 2 else 'twig'); m = int(5 + 3 * h)
        for i in range(m):                                                                                  # opposite, decussate, waxy grey-green
            t = .3 + .7 * i / (m - 1); p = b + d * h * t
            for k in (0, 1): sz = U(.15, .2) * (1.05 - .45 * max(0, t - .6) / .4); g.blade(p, az + i * pi / 2 + k * pi + U(-.2, .2), sz, sz * .56, 58 - 32 * t + U(-8, 8), 88 - 40 * t + U(-8, 12), 2, 'calotropis', 'const', fold=.28, bias=.45, flap=.06)
        for k in range(2): p = b + d * h * U(.86, 1.0); a = U(0, 6.28); g.disc(p + A([cos(a) * .05, sin(a) * .05, .05]), (cos(a) * .5, sin(a) * .5, .8), .045, 'calo_fl', 6, .02, a)
def thorn(g, x, y, H=.95, n=17):
    plant(g, H * 1.7)
    for i in range(6): a = i * 1.05 + U(-.3, .3); l = U(.25, .5); g.stem([(x, y, 0), (x + cos(a) * l * .4, y + sin(a) * l * .4, H * .35), (x + cos(a) * l, y + sin(a) * l, H * U(.45, .8))], .011, .004, 3, 'twig')
    for i in range(n): a = i * 2.4 + U(-.3, .3); l = U(2, 46) * (i / n) ** .5; s = H * U(.7, 1.0); r = U(0, .16); g.card((x + cos(a) * r, y + sin(a) * r, U(-.03, .1)), a + U(-1.3, 1.3), s * .6, s, 'thorn', l, l + U(-6, 24), 2, bias=.6, flap=.1)
    for i in range(n * 2): a = i * 2.4 + U(-.3, .3); r = .5 * U(0, 1) ** .5; z = H * U(.02, .74) * (1 - r * .7); s = U(.22, .4); g.card((x + cos(a) * r, y + sin(a) * r, z), a + U(-1.8, 1.8), s, s, R.choice(['zizi', 'zizi', 'thorn']), U(-5, 40), U(0, 65), 1, bias=.7, flap=.12)
def agave(g, x, y, S=1., n=30):
    plant(g, 4.)
    for i in range(n):
        q = (i + .5) / n; a = i * 2.39996; el = 6 + 80 * (1 - q) ** 1.0; L = S * (.95 + .25 * (1 - abs(q - .45))) * U(.9, 1.06) * (1 if q > .12 else .8); rot = q < .1; c = 'cane_dry' if rot else 'agave'; r0 = .1 * S * (1 - q) + .015; W = .165 * S * U(.92, 1.06); w0 = el; w1 = el + U(-8, 6) + 22 * (1 - q); sg = 5
        p = A([x + cos(a) * r0, y + sin(a) * r0, .05 + .12 * q * S]); g.blade(p, a, L, W, w0, min(104, w1), sg, c, 'agave', fold=.42, bias=.12, pw=1.6, flap=.0)                     # channelled upper face
        g.blade(p - A([cos(a) * sin(rad(el - 90)) * -.0, 0, .0]) - UP * .02 * S, a, L * .985, W * .93, w0, min(104, w1 + 1), 3, c, 'agave', fold=.55, bias=-.1, pw=1.6, flap=.0)   # keeled lower face gives thickness
def lotus(g, x, y):
    pass
def weed(g, x, y, k):
    plant(g, .6)
    if k == 0:
        n = 9; s = U(.17, .32); g.card((x, y, 0), U(0, 6.28), s * 1.15, s, 'parthenium', U(-5, 5), U(3, 15), 1, bias=.65, cross=2)
        for i in range(5): g.blade((x, y, .01), i * 1.25 + U(-.3, .3), U(.08, .14), .045, U(60, 78), U(88, 98), 1, 'mustard_leaf', 'const', bias=.6)
    elif k == 1:
        for i in range(9): a = i * 2.4 + U(-.3, .3); g.blade((x, y, .005), a, U(.09, .19), U(.045, .075), U(52, 74), U(85, 105), 2, 'broad' if R.random() < .82 else 'dry_leaf', 'const', fold=.22, bias=.6)
        g.card((x, y, 0), U(0, 6), .1, .2, 'seedhead', 4, 18, 1, cross=2)
    elif k == 2: tussock(g, x, y, U(.2, .38), True, 1.2, heads=1, n=9, tuft=2, wd=.007)
    elif k == 3: tussock(g, x, y, U(.14, .24), False, 1.5, n=10, tuft=2, wd=.007)
    else:
        a = U(0, 6.28); g.blade((x, y, .012), a, U(.06, .12), .06, 84, 90, 1, 'dry_leaf', 'const', fold=.2, bias=.7)
def marigold(g, x, y, H=.62):
    plant(g, H * 1.6); h = H * U(.88, 1.1); col = 'marigold_o' if x < 0 else 'marigold_y'; az = U(0, 6.28); r0 = .2
    for i in range(24): q = (i + .5) / 24; el = math.asin(q); a = i * 2.4; d = A([cos(el) * cos(a), cos(el) * sin(a), sin(el)]); p = A([x, y, h * .12]) + d * A([r0, r0, h * .62]) * U(.5, .85); s = U(.17, .23); t = 90 - math.degrees(el); g.card(p - d * s * .4, a, s, s, 'marigold_leaf', t * .7, t * .8 + 20, 1, bias=.7)
    g.stem([(x, y, 0), (x, y, h * .6)], .007, .004, 3, 'stem_green')
    for i in range(9):
        q = (i + .5) / 9; el = math.asin(.2 + .78 * q); a = i * 2.4 + U(-.4, .4); d = A([cos(el) * cos(a), cos(el) * sin(a), sin(el)]); p = A([x, y, h * .15]) + d * A([r0 * 1.06, r0 * 1.06, h * .82]) * U(.94, 1.06); g.pompon(p, nz(d + UP * .6), U(.034, .049), col, 6, a)

# ------------------------------------------------ patches
def P_rice(g, gold): [rice(g, x, y, gold) for x, y in grid(8, 8, 1.5, 1.5, .025)]
def P_wheat(g): [wheat(g, x, y) for x, y in grid(9, 7, 1.5, 1.5, .035, .015)]
def P_cane(g): [cane(g, x, y) for x, y in grid(6, 4, 2, 2, .09, .12)]
def P_jowar(g): [jowar(g, x, y) for x, y in grid(7, 3, 1.5, 1.5, .03, .04)]
def P_tur(g): [tur(g, x + (.12 if y > 0 else -.12), y) for x, y in grid(2, 2, 1.5, 1.5, .06)]
def P_cotton(g): [cotton(g, x, y) for x, y in grid(3, 2, 1.5, 1.5, .04)]
def P_mustard(g): [mustard(g, x, y) for x, y in grid(5, 4, 1.5, 1.5, .08)]
def P_stubble(g): [stub(g, x, y) for x, y in grid(8, 8, 1.5, 1.5, .025)]
def P_grass(g, H, dry, spread, heads, n, cnt, nb): 
    for i, (x, y) in enumerate(grid(cnt, cnt, 1.5, 1.5, .11)): tussock(g, x, y, H * U(.65, 1.1), dry if R.random() > .12 else not dry, spread, heads if i % 2 else max(0, heads - 1), nb)
def P_reeds(g): [reed(g, x, y) for x, y in grid(6, 6, 1.5, 1.5, .13)]
def P_agave(g): agave(g, 0, 0, .95, 32); agave(g, .56, -.5, .5, 14)
def P_lotus(g):
    pts = []
    for i in range(400):
        r = U(.13, .27); x, y = U(-.62, .62), U(-.62, .62)
        if all(math.hypot(x - a, y - b) > (r + c) * .86 for a, b, c in pts): pts.append((x, y, r))
        if len(pts) == 15: break
    for i, (x, y, r) in enumerate(pts):
        plant(g, 2.5); g.ph = R.random(); hi = i % 3 == 0; z = U(.16, .42) if hi else U(.012, .02); tl = U(.05, .35) if hi else .02; a = U(0, 6.28); g.disc((x, y, z), (cos(a) * tl, sin(a) * tl, 1), r, 'lotus_leaf', 14, -.05 * r / .2 if hi else -.006, a, wavy=.022 if hi else .003, flap=.1)
        if hi: g.stem([(x, y, -.05), (x, y, z - .02)], .006, .005, 3, 'stem_green')
    for k, (x, y, op) in enumerate([(-.2, .12, 1.), (.4, -.34, .72), (.12, .55, .0), (-.5, -.42, .15), (.62, .3, 0)]):
        plant(g, 2.); h = U(.38, .56); g.stem([(x, y, -.05), (x + .02, y, h)], .006, .005, 3, 'stem_green'); c = (x + .02, y, h)
        if k == 4: g.spindle((c[0], c[1], h - .01), (0, 0, 1), .05, .04, 6, 2, 'stem_green'); g.disc((c[0], c[1], h + .04), (.1, 0, 1), .043, 'lotus_pod', 8, .003); continue
        for ring in range(3 if op > .1 else 1):
            m = (9, 8, 6)[ring]
            for i in range(m): a0 = (60 - 22 * ring) * op + 5; g.blade(c, i * 6.283 / m + ring * .35, (.115 - .012 * ring), .062, a0 + 22, a0 - 32 + 40 * op, 3, 'petal', 'const', fold=.5, bias=.3, flap=.05)
        if op > .1: g.disc((c[0], c[1], h + .03), UP, .03, 'stamen', 8, .012); 
def P_weeds(g): [weed(g, x, y, (0, 2, 1, 3, 4, 2, 0, 4, 2, 1)[R.randrange(10)]) for x, y in grid(7, 6, 1.5, 1.5, .1)]
def P_marigold(g): [marigold(g, x, y) for x, y in grid(4, 3, 1.5, 1.5, .03)]
def P_lant(g): lantana(g, -.08, .02, .62, 1.05, 190); lantana(g, .42, -.38, .3, .6, 55)
def P_calo(g): calotropis(g, 0, 0, 1.35, 9); calotropis(g, .48, .4, .7, 3)
def P_thorn(g): thorn(g, 0, 0, 1.0, 40); thorn(g, .45, .4, .55, 8); [tussock(g, U(-.65, .65), U(-.65, .65), .3, True, 1.2, 0, 7, 2) for _ in range(5)]
def clump(f, w, n=6, *a, **k):
    def go(g):
        for i in range(n): f(g, U(-w / 2, w / 2), U(-.06, .06), *a, **k)
    return go
# name: (patch, size, height, field?, clump, clump width, clump height, LOD1 nx, ny, LOD2 style)
SP = dict(
    paddy=(lambda g: P_rice(g, .12), 1.5, 1.05, 1, clump(rice, .3, 6, .12), .62, 1.0, 5, 5), paddy_gold=(lambda g: P_rice(g, .9), 1.5, 1.05, 1, clump(rice, .3, 6, .9), .62, 1.0, 5, 5),
    sugarcane=(P_cane, 2., 3.2, 1, clump(cane, .34, 3), 1.5, 3.1, 5, 3), jowar=(P_jowar, 1.5, 2.1, 1, clump(jowar, .3, 3), .95, 2.05, 5, 3), tur=(P_tur, 1.5, 1.9, 1, lambda g: tur(g, 0, 0), 1.05, 1.85, 3, 3),
    cotton=(P_cotton, 1.5, 1.2, 1, lambda g: cotton(g, 0, 0), .85, 1.2, 3, 3), wheat=(P_wheat, 1.5, .95, 1, clump(wheat, .3, 6), .6, .92, 5, 5), mustard=(P_mustard, 1.5, 1.5, 1, clump(mustard, .24, 3), .7, 1.45, 5, 4),
    stubble=(P_stubble, 1.5, .3, 1, clump(stub, .36, 5), .56, .28, 6, 6), grass_dry_a=(lambda g: P_grass(g, .62, True, 1., 2, 0, 5, 11), 1.5, .95, 0, clump(tussock, .3, 3, .58, True, 1., 2, 11), .8, .85, 5, 5),
    grass_dry_b=(lambda g: P_grass(g, .36, True, 1.5, 0, 0, 6, 11), 1.5, .5, 0, clump(tussock, .3, 3, .36, True, 1.5, 0, 11), .74, .46, 5, 5), grass_green_a=(lambda g: P_grass(g, .5, False, 1.1, 1, 0, 5, 13), 1.5, .72, 0, clump(tussock, .3, 3, .5, False, 1.1, 1, 13), .78, .68, 5, 5),
    grass_green_b=(lambda g: P_grass(g, .27, False, 1.5, 0, 0, 7, 9), 1.5, .38, 0, clump(tussock, .3, 3, .27, False, 1.5, 0, 9), .64, .34, 5, 5), reeds=(P_reeds, 1.5, 2.9, 1, clump(reed, .24, 4, 2.3, .28), 1.05, 2.85, 5, 4),
    scrub_a=(P_lant, 1.5, 1.15, 0, None, 0, 0, 0, 0), scrub_b=(P_calo, 1.5, 1.55, 0, None, 0, 0, 0, 0), scrub_c=(P_thorn, 1.5, 1.15, 0, None, 0, 0, 0, 0), agave=(P_agave, 1.9, 1.35, 0, None, 0, 0, 0, 0),
    lotus_patch=(P_lotus, 1.7, .72, 0, None, 0, 0, 0, 0), weeds_track=(P_weeds, 1.5, .48, 0, clump(lambda g, x, y: weed(g, x, y, R.randrange(5)), .5, 7), .75, .46, 5, 4), marigold=(P_marigold, 1.5, .8, 1, lambda g: marigold(g, 0, 0), .56, .78, 4, 3))
NAMES = list(SP); ONLY = next((sys.argv[i + 1].split(',') for i, a in enumerate(sys.argv) if a == '--only'), None); FAST = '--fast' in sys.argv
if ONLY: NAMES = [n for n in NAMES if n in ONLY]

def sky_vis(g, S, field, cell=.05, nd=40, steps=26):
    """Sky visibility per vertex: leaf area goes into a voxel grid, rays gather exp(-density) (Beer-Lambert), as canopies do.
    Used instead of kit.bake_light because a Cycles vertex bake reads zero at the transparent corners of leaf cards. Fields wrap round, so neighbours count."""
    V = np.asarray(g.v); F = np.asarray(g.f); UV0 = np.asarray(g.uv); P = V[F]; ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; cut = UV0[F].mean(1)[:, 1] < .5; ar = ar * np.where(cut, .42, 1.)
    W = S if field else float(np.abs(V[:, :2]).max() * 2 + .2); nx = max(4, round(W / cell)); c = W / nx; nzc = int(V[:, 2].max() / c) + 2; D = np.zeros((nx, nx, nzc)); rs = np.random.RandomState(3)
    for _ in range(8): b = rs.dirichlet((1, 1, 1), len(F)); q = (P * b[..., None]).sum(1); ix = np.floor((q[:, 0] + W / 2) / c).astype(int) % nx; iy = np.floor((q[:, 1] + W / 2) / c).astype(int) % nx; iz = np.clip((q[:, 2] / c).astype(int), 0, nzc - 1); np.add.at(D, (ix, iy, iz), ar / 8 / c ** 3)
    out = np.zeros(len(V)); tot = 0; N = np.asarray(g.n)
    for k in range(nd):
        u = (k + .5) / nd; z = math.sqrt(1 - u) * .97 + .02; a = k * 2.39996; h = math.sqrt(max(0, 1 - z * z)); d = np.array([h * math.cos(a), h * math.sin(a), z]); tau = np.zeros(len(V)); st = c * 1.15
        for j in range(steps):
            q = V + N * c * .4 + d * st * (j + .8); iz = np.floor(q[:, 2] / c).astype(int); ix = np.floor((q[:, 0] + W / 2) / c).astype(int); iy = np.floor((q[:, 1] + W / 2) / c).astype(int); ok = (iz >= 0) & (iz < nzc)
            if field: ix %= nx; iy %= nx
            else: ok &= (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < nx)
            tau += np.where(ok, D[np.clip(ix, 0, nx - 1), np.clip(iy, 0, nx - 1), np.clip(iz, 0, nzc - 1)], 0) * .5 * st
        out += np.exp(-tau); tot += 1
    return np.clip(.14 + .9 * (out / tot) ** .8, 0, 1)

def material(name, img, nimg=None):
    m = mat(name, (1, 1, 1), .62); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if any(n.type == 'TEX_IMAGE' for n in nt.nodes): return m
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); m.use_backface_culling = False
    if nimg: n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(nimg); n.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value = .8; nt.links.new(n.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], b.inputs['Normal'])
    return m
def mesh(g, name, m, at=(0, 0, 0)):
    me = bpy.data.meshes.new(name); v = np.asarray(g.v, np.float32) + A(at, np.float32); f = np.asarray(g.f, np.int32); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); me.update(calc_edges=True)
    for ln, d in (('UVMap', g.uv), ('Wind', [(a, 1 - b) for a, b in g.sw])): l = me.uv_layers.new(name=ln); l.data.foreach_set('uv', np.asarray(d, np.float32)[f.ravel()].ravel())        # exporter flips V, so phase is stored flipped
    me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set_from_vertices(np.asarray(g.n, np.float32).tolist()); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); return o
def colour(o, sky):
    a = o.data.color_attributes.get(BAKE_ATTR) or o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); c = np.zeros((len(o.data.vertices), 4), np.float32); c[:, 3] = sky; a.data.foreach_set('color', c.ravel()); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = 0
def build(name, seed): R.seed(seed * 7919 + sum(ord(c) * (i + 1) for i, c in enumerate(name))); g = G(); SP[name][0](g); return g
def wipe(objs):
    for o in list(objs): d = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(d) if isinstance(d, bpy.types.Mesh) and not d.users else None)

def lod0():
    m = material('LEAF_ground', f'{SRC}/leaf.png', f'{SRC}/leaf_n.png'); objs = []; extra = []; gm = mat('SOIL', (.2, .15, .1), .95)
    for i, n in enumerate(NAMES):
        x = (i % 6) * 9; y = (i // 6) * 9; g = build(n, 1); o = mesh(g, n, m, (x, y, 0)); objs.append(o); print(f'{n}: {len(g.f)} tris, h {max(p[2] for p in g.v):.2f}, r {max(max(abs(p[0]), abs(p[1])) for p in g.v):.2f}')
        if SP[n][3]:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy: q = link(bpy.data.objects.new('nb', o.data.copy())); q.location = (dx * SP[n][1], dy * SP[n][1], 0); extra.append(q)
        extra.append(box('soil', (8.4, 8.4, .1), (x, y, -.052), gm))
    for o, n in zip(objs, NAMES): a = sky_vis(build(n, 1), SP[n][1], SP[n][3]); colour(o, a); print('sky', n, a.min().round(2), a.mean().round(2))
    return objs, extra

# ---- sprites: flat colour x soft occlusion, straight from LOD0 with an orthographic camera
FP = {}; FC = {}                                                                          # frames actually filled by patch and clump, so no sprite is cut at its border
def extent(g): v = A(g.v); return (float(2 * np.abs(v[:, :2]).max()) * 1.02, float(v[:, 2].max()) * 1.02)
def flat_material():
    m = bpy.data.materials.new('FLAT'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{SRC}/leaf.png', check_existing=True); vc = N('ShaderNodeVertexColor'); vc.layer_name = BAKE_ATTR; ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .62; ma.inputs[2].default_value = .4; vm = N('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    e = N('ShaderNodeEmission'); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); out = N('ShaderNodeOutputMaterial'); gt = N('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4; L = nt.links.new
    L(vc.outputs['Alpha'], ma.inputs[0]); L(t.outputs[0], vm.inputs[0]); L(ma.outputs[0], vm.inputs['Scale']); L(vm.outputs[0], e.inputs[0]); L(t.outputs[1], gt.inputs[0]); L(gt.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); return m
def shoot(o, frame, res, view, path):
    """frame = (w, h) metres; view front | side | top."""
    s = bpy.context.scene; c = bpy.data.cameras.new('C'); c.type = 'ORTHO'; w, h = frame; c.ortho_scale = max(w, h); k = bpy.data.objects.new('C', c); link(k); x, y, z = o.location
    if view == 'top': k.location = (x, y, 20); k.rotation_euler = (0, 0, 0)
    elif view == 'front': k.location = (x, y - 20, h / 2); k.rotation_euler = (pi / 2, 0, 0)
    else: k.location = (x + 20, y, h / 2); k.rotation_euler = (pi / 2, 0, pi / 2)
    s.camera = k; q = res * 2 / max(w, h) if False else res / min(w, h); s.render.resolution_x = min(900, round(w * q)); s.render.resolution_y = min(900, round(h * q)); s.render.filepath = path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(k)
def sprites(names):
    s = bpy.context.scene; s.render.film_transparent = True; s.cycles.samples = 12; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 64; s.cycles.max_bounces = 0; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; world((0, 0, 0), 0); fm = flat_material()
    for o in list(s.objects): o.hide_render = True
    for n in names:
        sp = SP[n]; g = build(n, 1); o = mesh(g, 'spr', fm, (0, 0, 0)); src = LOD0[n].data.color_attributes[BAKE_ATTR]; d = np.empty(len(src.data) * 4, np.float32); src.data.foreach_get('color', d); colour(o, d[3::4]); W, H = FP[n] = extent(g)
        shoot(o, (W, H), 256, 'front', f'{TMP}/{n}_f.png'); shoot(o, (W, H), 256, 'side', f'{TMP}/{n}_s.png'); shoot(o, (W, W), 256, 'top', f'{TMP}/{n}_t.png'); wipe([o])
        if sp[4]:
            for v in (0, 1): R.seed(77 + v * 13 + len(n)); g = G(); sp[4](g); o = mesh(g, 'spr', fm); FC[n, v] = (float(2 * np.abs(A(g.v)[:, 0]).max()) * 1.02, float(A(g.v)[:, 2].max()) * 1.02); z = A(g.v)[:, 2] / FC[n, v][1]; colour(o, np.clip(.45 + .75 * z, 0, 1)); shoot(o, FC[n, v], 256, 'front', f'{TMP}/{n}_c{v}.png'); wipe([o])
def atlas(entries, cell, cols, path):
    """Pack sprites, bleed colour under alpha. Returns uv rects."""
    import veg_ground_tex_bleed as B
    rows = -(-len(entries) // cols); W, H = cols * cell, rows * cell; H = next(k for k in (256, 512, 768, 1024, 1536, 2048, 3072) if k >= H); rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32); out = {}; pad = 3
    for i, e in enumerate(entries):
        im = np.asarray(Image.open(f'{TMP}/{e}.png').convert('RGBA')).astype(np.float32); a = im[..., 3:] / 255; pm = np.concatenate([im[..., :3] * a, a * 255], -1); c = cell - 2 * pad; chans = [np.asarray(Image.fromarray(pm[..., k]).resize((c, c), Image.BOX if im.shape[0] > c else Image.BILINEAR)) for k in range(4)]; r, q = divmod(i, cols); y, x = r * cell + pad, q * cell + pad
        aa = chans[3] / 255; m = aa > .02; rgb[y:y + c, x:x + c] = np.where(m[..., None], np.stack(chans[:3], -1) / np.maximum(aa, .02)[..., None], 0); al[y:y + c, x:x + c] = np.clip(aa * 1.12, 0, 1); out[e] = (x / W, 1 - (y + c) / H, (x + c) / W, 1 - y / H)
    rgb = B.bleed(rgb, (al > .02).astype(np.float32)[..., None]); Image.fromarray(np.concatenate([rgb, al[..., None] * 255], -1).clip(0, 255).astype(np.uint8), 'RGBA').save(path); return out
def flip(r): return (r[2], r[1], r[0], r[3])
def grad(o, H, lo=.42): z = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', z); return np.clip(lo + (1 - lo) * np.maximum(z[2::3] / H, 0) ** .8, 0, 1)

def lod1():
    UVR = UV1; m = material('LEAF_ground1', f'{SRC}/lod1.png'); objs = []
    for n in NAMES:
        sp = SP[n]; g = G(); R.seed(5); S = sp[1]; W, H = FP[n]
        if sp[4]:
            for i, (x, y) in enumerate(grid(sp[7], sp[8], S, S, S / sp[7] * .18)):
                plant(g, H); r = UVR[f'{n}_c{i % 2}']; r = flip(r) if R.random() < .5 else r; k = U(.9, 1.08); fw, fh = FC[n, i % 2]; g.card((x, y, -.01), U(0, pi), fw * k, fh * k, None, U(-3, 3), U(-5, 7), 2, bias=1.1, cross=2, r=r)
        elif n == 'lotus_patch': build_l = build(n, 1); g = decimate_lotus(UVR[f'{n}_t'], S)
        elif n == 'agave':
            for x, y, k, nl in ((0, 0, .95, 20), (.56, -.5, .5, 10)):
                plant(g, 4.)
                for i in range(nl): q = (i + .5) / nl; a = i * 2.39996; e = 6 + 80 * (1 - q); L = k * (.95 + .25 * (1 - abs(q - .45))) * (1 if q > .1 else .8); g.blade((x + cos(a) * .06 * k, y + sin(a) * .06 * k, .05 + .1 * q * k), a, L, .185 * k, e, min(104, e + 22 * (1 - q)), 3, None, 'agave', fold=.42, bias=.12, pw=1.6, flap=0., r=UVR['strip_cane_dry' if q < .1 else 'strip_agave'])
        else:
            plant(g, H * 1.5)
            np_ = 4 if n == 'scrub_b' else 6
            for i in range(np_): a = i * pi / np_; r = UVR[f"{n}_{'fs'[i % 2]}"]; r = flip(r) if i % 4 > 1 else r; k = U(.88, 1.02); o = U(-.1, .1); g.card((sin(a) * o, -cos(a) * o, -.01), a, W * k, H * k, None, 0, U(-4, 4), 3, bias=1.0, r=r)
            for z, k in (((.45, .5),) if n == 'scrub_b' else ((.45, .74), (.72, .5))): top_card(g, UVR[f'{n}_t'], W * k, H * z, .1 * H, 2, k)
        o = mesh(g, n, m); colour(o, grad(o, H)); objs.append(o); print('lod1', n, len(g.f))
    return objs
def top_card(g, r, S, z, dome, div, crop=1.):
    v = []; n = []; uv = []; sw = []; F = []; cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; hw, hh = (r[2] - r[0]) / 2 * crop, (r[3] - r[1]) / 2 * crop; ph = R.random()
    for j in range(div + 1):
        for i in range(div + 1): a, b = i / div * 2 - 1, j / div * 2 - 1; q = 1 - (a * a + b * b) / 2; v.append(A([a * S / 2, b * S / 2, z + dome * (q - .5)])); n.append(nz(A([a * .5, b * .5, 1]))); uv.append((cx + a * hw, cy + b * hh)); sw.append((g.bend(z), ph))
    for j in range(div):
        for i in range(div): a = j * (div + 1) + i; F += [(a, a + 1, a + div + 2), (a, a + div + 2, a + div + 1)]
    g.add(v, n, uv, sw, F)
def decimate_lotus(r, S):
    g = G(); plant(g, 2.5); w = FP['lotus_patch'][0]; u = lambda x, y: (r[0] + (x / w + .5) * (r[2] - r[0]), r[1] + (y / w + .5) * (r[3] - r[1])); src = build('lotus_patch', 1); top = A(src.v); top_card(g, r, w, .025, 0, 1)
    R.seed(1 * 7919 + sum(ord(c) * (i + 1) for i, c in enumerate('lotus_patch')));
    for x, y, rr, z in [tuple(k) for k in LOTUS_HI]: 
        b = len(g.v); vs = [A([x, y, z - .02])] + [A([x + cos(a) * rr, y + sin(a) * rr, z + .02]) for a in np.linspace(0, 2 * pi, 8, endpoint=False)]; g.add(vs, [UP] * 9, [u(p[0], p[1]) for p in vs], [(.1, .3)] * 9, [(0, 1 + j, 1 + (j + 1) % 8) for j in range(8)])
    f = LOTUS_F
    for i, a in enumerate((0, pi / 2)): g.card((0, 0, 0), a, w, FP['lotus_patch'][1], None, 0, None, 1, bias=1., r=f[i])
    return g
def lod2():
    UVR = atlas([f'{n}_{k}' for n in NAMES for k in 'fst'], 128, 8, f'{SRC}/lod2.png'); m = material('LEAF_ground2', f'{SRC}/lod2.png'); objs = []
    for n in NAMES:
        sp = SP[n]; g = G(); R.seed(9); S = sp[1]; w, H = FP[n]; plant(g, H if sp[4] else H * 1.5)
        if sp[4]:                                                                                              # rows of cards both ways: reads as a standing crop from any side
            for ax, key in ((0, 's'), (1, 'f')):
                for i, o in enumerate((-.33, 0., .33)): r = UVR[f'{n}_{key}']; r = flip(r) if i % 2 else r; az = ax * pi / 2; g.card((o * S, 0, -.01) if ax == 0 else (0, o * S, -.01), az, w, H * U(.93, 1.02), None, 0, None, 1, bias=1.2, r=r)
        elif n != 'lotus_patch':
            m2 = 3 if n == 'scrub_b' else 4
            for i in range(m2): r = UVR[f"{n}_{'fs'[i % 2]}"]; g.card((0, 0, -.01), i * pi / m2, w, H, None, 0, None, 1, bias=1., r=flip(r) if i > 1 else r)
        else: [g.card((0, 0, 0), i * pi / 2, w, H, None, 0, None, 1, bias=1., r=UVR[f"{n}_{'fs'[i]}"]) for i in range(2)]
        kk = 1 if sp[4] or n == 'lotus_patch' else .62; top_card(g, UVR[f'{n}_t'], w * kk, .03 if n == 'lotus_patch' else H * (.62 if sp[3] else .55), 0 if n == 'lotus_patch' else .08 * H, 1 if kk == 1 else 2, kk); o = mesh(g, n, m); colour(o, grad(o, H, .5)); objs.append(o); print('lod2', n, len(g.f))
    return objs

if __name__ == '__main__':
    reset(1); objs, extra = lod0(); LOD0 = {o.name: o for o in objs}
    if '--prev' in sys.argv or ONLY:
        for i, n in enumerate(NAMES): x, y = (i % 6) * 9, (i // 6) * 9; H = SP[n][2]; d = max(H, 1.1); preview(f'vg_{n}', (x - d * 1.2, y - d * 2.3, H * .75 + .5), (x, y, H * .42), res=(560, 460), samples=20, lens=38)
        sys.exit()
    wipe(extra)
    for i, o in enumerate(objs): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 0] -= (i % 6) * 9; v[:, 1] -= (i // 6) * 9; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    export('veg_ground', objs); os.replace(f'{OUT}/veg_ground.glb', f'{OUT}/veg_ground_lod0.glb')
    sprites(NAMES); g = build('lotus_patch', 1); LOTUS_HI = []; k = 0
    vv = A(g.v); uvc = A(g.uv); lr = rect('lotus_leaf'); c = A([(lr[0] + lr[2]) / 2, (lr[1] + lr[3]) / 2])
    for i in np.where(np.abs(uvc - c).max(1) < 1e-6)[0]:
        if vv[i][2] > .1: LOTUS_HI.append((*vv[i][:2], np.linalg.norm(vv[i + 1][:2] - vv[i][:2]), vv[i][2]))
    wipe(objs); 
    import types; names1 = [f'{n}_{k}' for n in NAMES if SP[n][4] for k in ('c0', 'c1')] + [f'{n}_{k}' for n in NAMES if not SP[n][4] for k in ('f', 's', 't')]
    for k in ('agave', 'cane_dry'): x, y, w, h = CELLS[k]; Image.open(f'{SRC}/leaf.png').crop((x + 5, y, x + w - 5, y + h)).save(f'{TMP}/strip_{k}.png'); names1.append(f'strip_{k}')
    UV1 = atlas(names1, 256, 8, f'{SRC}/lod1.png'); LOTUS_F = [UV1['lotus_patch_f'], UV1['lotus_patch_s']]
    o1 = lod1(); export('veg_ground', o1); os.replace(f'{OUT}/veg_ground.glb', f'{OUT}/veg_ground_lod1.glb'); wipe(o1)
    o2 = lod2(); export('veg_ground', o2); os.replace(f'{OUT}/veg_ground.glb', f'{OUT}/veg_ground_lod2.glb')
