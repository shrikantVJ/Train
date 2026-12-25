"""People for props_life: posed skeleton -> anatomical SDF -> layered garments with folds. Seen from 6 m and more."""
from props_life_lib import *
Z3 = np.zeros(3); V3 = lambda *a: np.array(a, float)
SKIN = dict(a='#7d5238', b='#68432d', c='#8f6446', d='#5a3826'); HAIR = '#14100e'

# ---------------------------------------------------------------- fabrics (tiling, linear colour)
def fab(name, fn, w=256, h=256, rough=.88):
    m = bpy.data.materials.get('cloth_' + name)
    if m: return m
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); r = np.random.RandomState(3); a = fn(u, v) * (1 + .07 * (r.rand(h, w, 1) - .5)); return tex_mat('cloth_' + name, a, rough)
def check(bg, c1, c2, n=4, w=.10):
    def f(u, v):
        a = np.ones((*u.shape, 3)) * lin(bg); s = lambda t, o, w: (np.abs((t * n + o) % 1 - .5) < w)[..., None]
        for t in (u, v): a = np.where(s(t, 0, w), a * .45 + lin(c1) * .55, a); a = np.where(s(t, .5, w * .3), a * .4 + lin(c2) * .6, a)
        return a
    return f
def stripes(bg, c1, n=6, w=.12): return lambda u, v: np.where((np.abs((u * n) % 1 - .5) < w)[..., None], lin(c1), lin(bg))
def dots(bg, c1, c2, n=5):
    def f(u, v):
        x, y = u * n, v * n; x = x + .5 * (np.floor(y) % 2); fx, fy = x % 1 - .5, y % 1 - .5; r = np.hypot(fx, fy); th = np.arctan2(fy, fx); p = r < .26 * (.7 + .3 * np.cos(5 * th)); a = np.where(p[..., None], lin(c1), lin(bg)); return np.where((r < .08)[..., None], lin(c2), a)
    return f
def saree_tex(bg, border, gold, motif, n=9):
    """v runs across the cloth: borders at both edges."""
    def f(u, v):
        a = dots(bg, motif, gold, 1)((u * n) % 1, (v * n * 2) % 1); e = np.minimum(v, 1 - v); a = np.where((e < .13)[..., None], lin(border), a); z = np.abs(((u * 14) % 1) - .5) * .05
        for lo, hi in ((.006, .016), (.095, .108), (.122, .13)): a = np.where(((e > lo) & (e < hi))[..., None], lin(gold), a)
        return np.where((np.abs(e - .055 - z + .012) < .009)[..., None], lin(gold), a)
    return f

# ---------------------------------------------------------------- skeleton
class Sk: pass
def pose(H=1.68, fem=False, px=0., py=0., hz=None, lean=.03, side=0., twist=0., feet=((0, .10, .15), (0, -.10, -.15)), hands=None, poles=None, knee=None, sh=None, shrug=0.):
    s = Sk(); s.H = H; s.fem = fem; k = H / 1.68; s.k = k; s.P = V3(px, py, hz or .525 * H); up = nrm([math.sin(lean), math.sin(side), math.cos(lean)]); s.up = up; ct, st = math.cos(twist), math.sin(twist); s.lat = V3(-st, ct, 0); s.fwd = V3(ct, st, 0)
    s.C = s.P + up * .292 * H; w = (sh or (.146 if fem else .168)) * k; s.sh = [s.C + s.lat * w - up * (.052 * k) + [0, 0, shrug], s.C - s.lat * w - up * (.052 * k) - [0, 0, shrug]]; hw = .088 * k; s.hip = [s.P + [0, hw, 0], s.P + [0, -hw, 0]]
    s.foot = []; s.knee = []; s.ank = []
    for i, f in enumerate(feet):
        x, y, yaw, *r = f; z, pitch = (r + [0, 0])[:2] if r else (0, 0); R = np.array((Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'Y'))); a = V3(x, y, .078 * k + z); pole = (knee[i] if knee else V3(math.cos(yaw), math.sin(yaw) * 1.2, .15)); kn, an = ik(s.hip[i], a, .247 * H, .243 * H, pole); s.knee.append(kn); s.ank.append(an); s.foot.append((an, R))
    s.elb = []; s.wri = []; hands = hands or (V3(.06, .25, .80) * k, V3(.06, -.25, .80) * k)
    for i, h in enumerate(hands): pl = (poles[i] if poles else V3(-1, .35 * (1 if i == 0 else -1), -.2)); e, w_ = ik(s.sh[i], np.asarray(h, float), .172 * H, .148 * H, pl); s.elb.append(e); s.wri.append(w_)
    return s
def folds(a, b, amp, n, c=.5, w=.3, tilt=1., seed=0, pw=2.):
    """Diagonal ridges round a limb a->b, strongest at fraction c."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); u = d / L; s1 = nrm(np.cross(u, (.31, .9, .2))); s2 = np.cross(u, s1); r = np.random.RandomState(seed); ph = r.rand() * 6
    def f(P):
        q = P - a; t = q @ u / L; x, y = q @ s1, q @ s2; g = np.exp(-((t - c) / w) ** 2); an = np.arctan2(y, x); wob = noise3(P, 2.1, seed + 40, 2); gate = np.clip(.45 + 1.3 * noise3(P, 2.7, seed + 77, 2), 0, 1.1) * (.55 + .45 * np.cos(an - ph)); far = np.hypot(x, y) < .19; long = .22 * np.sin(2 * an + ph + 2.5 * wob); return 1.35 * amp * far * (g * gate * ((.5 + .5 * np.sin(6.28 * n * .8 * t + np.sign(tilt) * 2 * np.abs(np.sin((an - ph) / 2)) * 2.2 + 3.2 * wob + ph)) ** 1.7 - .28) + long)
    return f

# ---------------------------------------------------------------- body
def head(s, skin, hair=HAIR, yaw=0., pitch=0., style='man', tash=True, beard=None, h_=.0056):
    k = s.k * (.97 if s.fem else 1.0) * 1.0; f = S(); f.add(ell((-.012, 0, .030), (.098, .077, .089))).add(ell((.026, 0, -.030), (.068, .060, .084)), .03)
    for y in (1, -1):
        f.add(chain([(-.012, y * .054, -.045), (.03, y * .044, -.078), (.066, y * .012, -.097)], [.018, .017, .016]), .03).add(ell((.060, y * .044, -.022), (.026, .018, .020)), .022).add(chain([(.074, y * .050, .018), (.090, y * .022, .022), (.092, 0, .016)], [.009, .010, .008]), .016)
        f.sub(ell((.100, y * .032, .002), (.018, .018, .0115)), .012).add(ell((.079, y * .032, .001), (.0125, .0145, .0105)), .003).add(ell((-.010, y * .079, -.004), (.017, .008, .031), (0, -.15, y * .25)), .006)
    f.add(chain([(.092, 0, .012), (.105, 0, -.012), (.111, 0, -.028)], [.0075, .010, .0145], [.008, .011, .011]), .010).add(ell((.089, 0, -.054), (.010, .023, .0075)), .008).add(ell((.087, 0, -.068), (.010, .019, .007)), .008).sub(chain([(.100, .024, -.062), (.101, -.024, -.062)], .003), .004).add(ell((.074, 0, -.095), (.020, .023, .017)), .018)
    c = col(skin, .5); O = [sculpt('head', f, (-.12, -.1, -.13), (.13, .1, .13), h_, 1900, c)]
    dk = col(tuple(lin(skin) * .55), .55); lip = col(tuple(lin(skin) * V3(.95, .62, .60)), .45); repaint(O[0], dk, lambda x, y, z: x > .07 and abs(abs(y) - .032) < .017 and abs(z - .001) < .0085); repaint(O[0], lip, lambda x, y, z: x > .09 and abs(y) < .022 and abs(z + .061) < .0115)
    hc = col(hair, .42)
    for y in (1, -1): O.append(sculpt('brow', S().add(chain([(.078, y * .052, .021), (.094, y * .034, .0285), (.0965, y * .016, .024)], [.002, .0036, .003], [.003, .0045, .004], side=(1, 0, 0))), (.06, min(0, y * .06), .0), (.11, max(0, y * .06), .04), .0032, 120, hc)); O.append(lathe('iris', [(0, 0), (.0062, .0008), (0, .0022)], col('#0d0908', .15), (.0905, y * .032, .001), 10, 'X'))
    g = S().add(ell((-.014, 0, .032), (.1035, .0835, .0955)))
    def line(P):
        x, y, z = P.T; lim = np.interp(x, [-.12, -.06, -.02, .004, .022, .05, .075, .1], [-.062, -.060, -.035, -.012, .030, .048, .062, .066]) if style == 'man' else np.interp(x, [-.12, -.04, -.012, .01, .04, .07, .1], [-.075, -.07, -.022, .0, .030, .050 , .055]); return (lim - .010 * noise3(P, 9, 2, 1) - z) * .75
    g.cut(line); par = 0. if s.fem else .035; g.disp(lambda P: .0022 * np.sin((P[:, 1] - par) * 330 + 5 * noise3(P, 5, 3, 2)) * np.clip((P[:, 2] - .03) / .05, 0, 1) * (P[:, 0] < .06) - .007 * np.exp(-((P[:, 1] - par) / .006) ** 2) * (P[:, 0] > -.02) * (P[:, 2] > .05))
    if not s.fem: g.add(ell((.035, -.012, .098), (.044, .056, .017)), .022)
    if style != 'cloth': O.append(sculpt('hair', g, (-.14, -.11, -.1), (.12, .11, .15), .0062, 1050, hc))
    if tash and not s.fem: O.append(sculpt('tash', S().add(chain([(.082, .034, -.053), (.102, .012, -.0425), (.104, 0, -.041), (.102, -.012, -.0425), (.082, -.034, -.053)], [.004, .0062, .0045, .0062, .004], [.004, .007, .006, .007, .004])), (.06, -.05, -.07), (.12, .05, -.03), .0035, 240, hc))
    if beard: O.append(sculpt('beard', S().add(ell((.020, 0, -.045), (.076, .066, .078))).cut(lambda P: P[:, 2] + .034 + .5 * np.maximum(0, .05 - P[:, 0]) * -1).sub(ell((.105, 0, -.060), (.02, .025, .010)), .006).disp(lambda P: .003 * noise3(P * [1, 1, .4], 30, 4, 2)), (-.05, -.08, -.14), (.12, .08, 0), .0058, 700, col(beard, .9)))
    if s.fem:
        if style == 'bun':
            O.append(sculpt('bun', S().add(ell((-.118, 0, -.012), (.044, .054, .050))).disp(lambda P: .003 * np.sin(np.hypot(P[:, 1], P[:, 2] + .012) * 380)), (-.18, -.07, -.08), (-.05, .07, .06), .0065, 420, hc)); r = np.random.RandomState(4)
            for i in range(26): a = i / 26 * 5.0 - 2.5; O.append(lathe('fl', [(0, -.007), (.008, -.003), (.009, .003), (.004, .009), (0, .007)], col('#e6dcc3' if i % 6 else '#d9772a', .9), (-.092 + r.rand() * .008, .058 * math.sin(a), -.012 + .058 * math.cos(a)), 7))
        else:
            bz = np.linspace(0, 1, 16); pts = [(-.098 - .035 * math.sin(t * 2.2) , .008 * math.sin(i * 1.57), -.03 - .44 * t) for i, t in enumerate(bz)]; O.append(sculpt('braid', S().add(chain(pts, [.030 - .016 * t + (.005 if i % 2 else 0) for i, t in enumerate(bz)], n=3)).disp(lambda P: .002 * np.sin(P[:, 2] * 420 + P[:, 1] * 260)), (-.20, -.05, -.52), (-.05, .05, .02), .0068, 900, hc))
            for i in range(14): O.append(lathe('fl', [(0, -.007), (.009, 0), (0, .008)], col('#e6dcc3', .9), (-.125 + .006 * math.sin(i * 2), -.040 + i * .0062, -.045 - .012 * math.sin(i / 13 * 3.14)), 7))
        for y in (1, -1): O.append(lathe('ear', [(0, -.012), (.006, -.007), (.004, 0), (0, .003)], col('#c79a3a', .25, 1), (.0, y * .084, -.045), 10))
        O.append(lathe('bindi', [(0, 0), (.0042, .0004), (0, .001)], col('#8c1420', .5), (.0895, 0, .036), 8, 'X'))
    M = Matrix.Translation(Vector(s.C + V3(.028, 0, .176) * s.k + s.up * .0)) @ Matrix.Rotation(yaw + math.atan2(s.fwd[1], s.fwd[0]), 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Scale(k, 4); s.HM = M
    for o in O: o.matrix_world = M @ o.matrix_basis
    return O
def torso_pts(s):
    u, P = s.up, s.P; k = s.k; f = s.fwd; return P, P + u * .115 * k + f * .012, P + u * .26 * k + f * .012, P + u * .39 * k, s.C
def torso(s, grow=0., belly=0., neck=True):
    f = S(); p, w, c, uc, n = torso_pts(s); k = s.k; L = tuple(s.lat); g = grow
    if s.fem:
        f.add(chain([p - [0, 0, .06 * k], p, w, c, uc, n - s.up * .03], np.array([.165, .170, .128, .134, .132, .07]) * k + g, np.array([.12, .128, .098, .103, .086, .05]) * k + g, side=L))
        for y in (1, -1): f.add(ell(c + s.lat * y * .062 * k + s.fwd * .068 * k + s.up * .02, (.050 * k + g, .056 * k + g, .054 * k + g)), .035)
        r = .043
    else:
        f.add(chain([p - [0, 0, .06 * k], p, w, c, uc, n - s.up * .03], np.array([.155, .160, .148, .160, .150, .08]) * k + g, np.array([.115, .122, .112 + belly * .4, .118, .098, .06]) * k + g, side=L)); r = .053
        if belly: f.add(ell(w + s.fwd * .055 + [0, 0, .01], (.095 + belly, .13, .12)), .05)
        for y in (1, -1): f.add(ell(c + s.lat * y * .07 * k + s.fwd * .055 + s.up * .06, (.06 + g, .075 + g, .055 + g)), .04)
    f.add(chain([s.sh[0], n - s.up * .02 + s.lat * .06 * k, n - s.up * .02 - s.lat * .06 * k, s.sh[1]], np.array([r, r * .98, r * .98, r]) * k + g), .05)
    if neck: f.add(chain([n - s.up * .03 - s.fwd * .012, n + s.fwd * .012 + s.up * .10 * k], np.array([.056, .050]) * k * (.86 if s.fem else 1)), .03)
    return f
def limb_bounds(pts, r): a = np.min(pts, 0) - r; b = np.max(pts, 0) + r; return a, b
def hand(s, i, D, N, skin, curl=.5, spread=.0):
    """D finger direction, N palm normal"""
    w = s.wri[i]; D = nrm(D); N = np.asarray(N, float); N = nrm(N - (N @ D) * D); L = np.cross(D, N) * (1 if i == 0 else -1); k = s.k * (.88 if s.fem else 1); f = S().add(chain([w - D * .03, w + D * .015, w + D * .05 * k, w + D * .088 * k], np.array([.026, .027, .040, .038]) * k, np.array([.020, .017, .015, .012]) * k, side=tuple(L)), .01)
    for j, (o, l) in enumerate(((-.027, .066), (-.009, .074), (.010, .070), (.027, .056))):
        a = w + (D * .086 + L * o) * k; p = [a]; an = .15 + .03 * j; 
        for sgm in range(3): an += curl * .55; p.append(p[-1] + (D * math.cos(an) + N * math.sin(an) + L * o * spread * 6) * l * k * (.45, .32, .25)[sgm])
        f.add(chain(p, np.array([.0088, .0085, .008, .0068]) * k, n=2), .005)
    f.add(chain([w + (D * .02 - L * .022 + N * .006) * k, w + (D * .055 - L * .050 + N * .016) * k, w + (D * .085 - L * .048 + N * .030) * k], np.array([.014, .011, .008]) * k, n=2), .010)
    return sculpt('hand', f, *limb_bounds([w - D * .02, w + D * .17 * k, w - L * .06, w + L * .05, w + N * .1 * curl], .03), .0052, 800, col(skin, .5))
def arm_sdf(s, i, up=True, g=0.):
    a, e, w = s.sh[i], s.elb[i], s.wri[i]; k = s.k * (.84 if s.fem else 1); f = S()
    if up: f.add(chain([a, a * .55 + e * .45, e], np.array([.050, .047, .040]) * k + g))
    f.add(chain([e, e * .68 + w * .32, w * .8 + e * .2, w], np.array([.040, .043, .031, .027]) * k + g, np.array([.040, .040, .027, .020]) * k + g), .015); return f
def forearm(s, i, skin, t=.35): a, e = s.sh[i], s.elb[i]; f = arm_sdf(s, i); f.cut(plane(a * (1 - t) + e * t, a - e)); return sculpt('arm', f, *limb_bounds([a, e, s.wri[i]], .07), .010, 560, col(skin, .5))
def legs_sdf(s, r=(.082, .054, .057, .037), g=0., top=True):
    f = S(); k = s.k
    for i in (0, 1): h, n, a = s.hip[i], s.knee[i], s.ank[i]; f.add(chain([h, h * .5 + n * .5, n], np.array([r[0], (r[0] + r[1]) * .53, r[1]]) * k + g), .02).add(chain([n, n * .68 + a * .32, a], np.array([r[1], r[2], r[3]]) * k + g), .02)
    return f
def feet(s, skin, kind='chappal', colr='#3a261a'):
    O = []; k = s.k * (.92 if s.fem else 1)
    for i, (a, R) in enumerate(s.foot):
        T = lambda p: a + R @ (np.asarray(p, float) * k); y = 1 if i == 0 else -1; lift = .016 if kind == 'chappal' else 0; f = S()
        if kind == 'shoe': f.add(chain([T((-.055, 0, -.045)), T((.03, 0, -.040)), T((.12, 0, -.050)), T((.175, 0, -.056))], np.array([.034, .037, .045, .034]) * k, np.array([.036, .042, .028, .020]) * k, side=tuple(R @ V3(0, 1, 0)))).add(chain([T((-.03, 0, -.03)), T((-.01, 0, .035))], np.array([.040, .042]) * k), .03)
        else:
            f.add(chain([T((-.05, 0, -.046 + lift)), T((.03, 0, -.040 + lift)), T((.10, 0, -.052 + lift)), T((.15, y * -.006, -.060 + lift))], np.array([.028, .031, .042, .036]) * k, np.array([.031, .036, .022, .013]) * k, side=tuple(R @ V3(0, 1, 0)))).add(chain([T((-.022, 0, -.03)), T((0, 0, .04))], np.array([.036, .036]) * k, np.array([.042, .037]) * k, side=tuple(R @ V3(0, 1, 0))), .03)
            for j in range(5): o = (-.026 + j * .0135) * y; f.add(ell(T((.176 - .0075 * j if j else .182, -o, -.064 + lift)), (.018 if j else .022, .0068 if j else .0105, .009)), .005)
        f.cut(lambda P: (a - P) @ (R @ V3(0, 0, 1)) - .0775 * s.k + (.012 if kind != 'none' else 0)); O.append(sculpt('foot', f, *limb_bounds([T((-.08, 0, -.07)), T((.2, .04, 0)), T((.2, -.04, 0)), T((0, 0, .06))], .03), .0065, 520 if kind != 'shoe' else 520, col(colr, .4) if kind == 'shoe' else col(skin, .6)))
        if kind != 'none':
            q = []
            for t in np.linspace(0, 2 * math.pi, 28, endpoint=False): x = .062 + .128 * math.cos(t); q.append((x, (.040 + .010 * math.sin((x + .06) * 9)) * math.sin(t)))
            sole = extrude('sole', q, .017 if kind == 'chappal' else .014, None, 'Z'); paint(bevel(sole, .003, 1), col('#1a1614' if kind == 'shoe' else colr, .7)); sole.matrix_world = Matrix.Translation(Vector(T((0, 0, -.0775 / .92 * (.92 if not s.fem else 1.0) + .008)))) @ Matrix(R.tolist()).to_4x4() @ Matrix.Scale(k, 4); O.append(sole)
        if kind == 'chappal':
            for yy in (1, -1): O.append(paint(tube('strap', [T((.128, 0, -.030)), T((.095, yy * .025, -.018)), T((.045, yy * .044, -.050))], .0065 * k, seg=8), col(colr, .5)))
    return O

# ---------------------------------------------------------------- garments
def cloth(o, fabric, scale=.32):
    if isinstance(fabric, int): return paint(o, fabric)
    o.data.materials.clear(); o.data.materials.append(fabric); uv_box(o, scale); return o
def shirt(s, fabric, sleeve=.62, hem=.10, belly=0., collar=True, flare=.0, target=4700, h=.0095, loose=.0, long=None, placket=True, buttons='#d8d2c4', amp=1., tuck=False):
    k = s.k; f = torso(s, .016 + loose, belly, neck=False); p, w, c, uc, n = torso_pts(s); L = tuple(s.lat); down = V3(0, 0, -1); zmin = p[2] - hem
    if long: z = p[2] - long; f.add(chain([w, p, V3(p[0], p[1], p[2] - .12), V3((p[0] + (s.knee[0] + s.knee[1])[0] / 2) / 2, p[1], z - .06)], np.array([.150, .182, .195, .20 + flare]) * k, np.array([.112, .142, .158, .165 + flare]) * k, side=L), .03); zmin = z
    else: f.add(chain([p, V3(p[0], p[1], zmin - .05)], np.array([.172, .178 + flare]) * k + loose, np.array([.136, .142 + flare]) * k + loose, side=L), .03)
    lg = legs_sdf(s, g=.02); 
    if long: f.add(lg, .04)
    if hasattr(s, 'trou') and not tuck: f.add(lambda P: s.trou(P) - .013, .03)
    f.cut(lambda P: zmin + .012 * np.sin(np.arctan2(P[:, 1] - p[1], P[:, 0] - p[0]) * 2) - P[:, 2])
    for i in (0, 1):
        a, e, wr = s.sh[i], s.elb[i], s.wri[i]; g = S(); r = (.057, .054, .049, .043) if not s.fem else (.050, .047, .043, .038)
        if sleeve <= 1: end = a + (e - a) * sleeve; g.add(chain([a, end + (e - a) * .2], np.array([r[0], r[0] * 1.06 + .006]) * k + loose)).cut(plane(end, e - a))
        else: end = e + (wr - e) * (sleeve - 1); g.add(chain([a, (a + e) / 2, e], np.array([r[0], r[1], r[2]]) * k + loose)).add(chain([e, end + (wr - e) * .15], np.array([r[2], r[3]]) * k + loose), .02).cut(lambda P, en=end, d=wr - e: np.where((P - e) @ d > -.05, plane(en, d)(P), -1.))
        g.disp(folds(a, e, .012 * amp, 3.2, .8 if sleeve > 1 else .45, .32, 1, 5 + i)); f.add(g, .022)
        if sleeve > 1: f.disp(folds(e, wr, .009 * amp, 4, .2, .35, 1, 8 + i))
    F = s.fwd
    def drape_f(P):                                            # hanging folds from chest, bunching at waist, pulls at armpits
        q = P - p; z = q[:, 2] / k; th = np.arctan2(q @ s.lat, q @ F); nn = noise3(P, 2.2, 17, 2); v = (.5 + .5 * np.sin(th * 7 + 3.2 * nn + z * 5)) ** 2.4 - .3; b = (.5 + .5 * np.sin(z * 62 + 3.5 * np.sin(th * 2 + 1) + 5 * nn)) ** 2 - .3
        g1 = np.clip((.30 - z) / .35, 0, 1) if not long else np.clip((.2 - z) / .3, 0, 1); g2 = np.exp(-((z - .05) / .09) ** 2) * (.5 + .5 * np.cos(th * 2 + .9)) * (np.hypot(q @ F, q @ s.lat) < .3); core = np.hypot(q @ F, q @ s.lat) < .235 + flare; return amp * core * (.020 * v * g1 + .014 * b * g2)
    f.disp(drape_f)
    for i in (0, 1): f.disp(folds(s.sh[i] - [0, 0, .11 * k], c + F * .09, .009 * amp, 2.6, .25, .5, .5, 20 + i))
    pts = [p, n, *s.sh, *s.elb] + ([] if sleeve <= 1 else list(s.wri)) + ([*s.knee] if long else []); lo, hi = limb_bounds(pts, .22); lo[2] = zmin - .02; o = sculpt('shirt', f, lo, np.minimum(hi, n + 9), h, target); O = [cloth(o, fabric)]; s.shirt = f
    if collar:
        cx = n + F * .004 + s.up * .022; R = []
        for r, z in ((.066, -.012), (.069, .012), (.071, .030), (.074, .031), (.080, .012), (.086, -.012), (.082, -.013)): R.append([cx + (F * math.cos(t) * r * 1.02 + s.lat * math.sin(t) * r) * k * (.9 if s.fem else 1) + s.up * (z - .016 * math.cos(t)) + (0 if abs(math.sin(t)) > .3 or math.cos(t) < 0 else -s.up * .022 * (z > 0)) for t in np.linspace(.22, 2 * math.pi - .22, 36)])
        O.append(cloth(grid('collar', np.array(R), uv=lambda u, v: np.stack([u, v], 1)), fabric))
    if placket:
        ln = lambda z: surf(f, n * [1, 1, 0] + V3(0, 0, z), F)
        for z in np.linspace(zmin + .06, n[2] - .06, 7): O.append(lathe('btn', [(0, .002), (.0055, .002), (.0055, 0), (0, 0)][::-1], col(buttons, .3), tuple(ln(z) + F * .0008), 10, 'X'))
        pk = ln(c[2] + .09) ; q = surf(f, c + s.lat * .075 * k + s.up * .075, F)
        if not s.fem: b = box('pocket', (.004, .095 * k, .105 * k), tuple(q - F * .0005 - s.up * .02), None, .0018, 1, (0, .12, math.atan2(F[1], F[0]) + .25)); O.append(cloth(apply(b), fabric)); 
    return O
def surf(f, o, d, far=.4):
    """First point outside f along d starting inside at o."""
    d = nrm(d); t = np.linspace(0, far, 160); v = f(np.asarray(o, float) + t[:, None] * d); i = np.argmax(v > 0); return np.asarray(o, float) + d * (t[i] if v[i] > 0 else 0)
def trousers(s, fabric, r=(.096, .074, .072, .066), hemz=.045, target=3800, loose=0., folds_amp=1., cuff=None, short=None):
    f = S(); k = s.k; p = s.P; f.add(chain([p - [0, 0, .03], p + s.up * .10], np.array([.160, .158]) * k + loose, np.array([.124, .118]) * k + loose), .03).add(ell(p - s.fwd * .035 - [0, 0, .05], (.105, .145, .095)), .04)
    for i in (0, 1):
        h, n, a = s.hip[i], s.knee[i], s.ank[i]; g = S().add(chain([h, h * .5 + n * .5, n], np.array([r[0], r[0] * .55 + r[1] * .45, r[1]]) * k + loose)).add(chain([n, n * .5 + a * .5, a + (a - n) * .15], np.array([r[1], r[2], r[3]]) * k + loose), .03)
        R = s.foot[i][1]; g.cut(plane(a - nrm(a - n) * (.078 * k - hemz - .02 if not short else short), a - n)); A = folds_amp
        g.disp(folds(h, n, .011 * A, 4.5, .12, .22, 1.2, 60 + i)).disp(folds(h, n, .010 * A, 5, 1., .22, 1, 70 + i)).disp(folds(n, a, .010 * A, 5, .05, .22, -1, 80 + i)).disp(folds(n, a, .015 * A, 4.2, .92, .24, .7, 90 + i)); f.add(g, .018)
    lo, hi = limb_bounds([p + [0, 0, .1], *s.hip, *s.knee, *s.ank], .13); lo[2] = max(lo[2], .012); s.trou = f; return [cloth(sculpt('trousers', f, lo, hi, .0105, target), fabric)]
def skirt(s, fabric, zt, zb, waist, hipr, hemr, pleats=None, th0=-.1, nth=100, nz=26, uvw=1.1, wrap=0., amp=1., legs_g=.018, tex_u=.55, under=None, knot=False):
    """Wrapped cloth (saree skirt, veshti, lungi) lofted round the legs. v of the texture = height."""
    lg = legs_sdf(s, g=legs_g); k = s.k; fz = [(s.ank[0] + s.ank[1]) / 2, s.P]; Zs = zb + (zt - zb) * np.linspace(0, 1, nz) ** 1.05; TH = np.linspace(0, 2 * math.pi, nth, endpoint=False); rs = np.linspace(.01, .62, 90); P = np.zeros((nz, nth, 3)); prev = None
    for j, z in enumerate(Zs):
        t = np.clip((z - .08) / (s.P[2] - .08), 0, 1); c = fz[0] * (1 - t) + fz[1] * t; c = V3(c[0], c[1], z) if z < s.P[2] else V3(*(s.P + s.up * (z - s.P[2]))[:2], z); u = (zt - z) / (zt - zb); uh = np.clip((zt - z) / (.17 * k), 0, 1); sm = uh * uh * (3 - 2 * uh); rx = waist[1] + (hipr[1] - waist[1]) * sm + (hemr[1] - hipr[1]) * u; ry = waist[0] + (hipr[0] - waist[0]) * sm + (hemr[0] - hipr[0]) * u
        ct, st = np.cos(TH), np.sin(TH); R0 = 1 / np.sqrt((ct / rx) ** 2 + (st / ry) ** 2); D = np.stack([ct, st, 0 * ct], 1); Q = c + rs[None, :, None] * D[:, None, :]; ins = lg(Q.reshape(-1, 3)).reshape(nth, -1) < 0; ext = np.where(ins.any(1), rs[ins.shape[1] - 1 - ins[:, ::-1].argmax(1)], 0)
        for _ in range(5): ext = np.maximum(ext * .985, (np.roll(ext, 1) + np.roll(ext, -1) + ext) / 3)              # cloth bridges between the legs
        R = np.logaddexp(R0 * 55, ext * 55) / 55; dt = (TH - th0 + math.pi) % (2 * math.pi) - math.pi; no = noise3(np.stack([ct * .3, st * .3, np.full(nth, z * .35)], 1), 1.6, 31, 2); hang = np.clip(u * 1.25, .05, 1)
        R = R + amp * hang * (.016 * ((.5 + .5 * np.sin(TH * 9 + 3.4 * no + 1.5 * z)) ** 2.2 - .35) + .011 * noise3(np.stack([ct, st, np.full(nth, z * .6)], 1), 1.1, 33, 2)) + amp * .006 * np.sin(z * 34 + TH * 3 + 4 * no) * (1 - u) * (np.cos(TH - .6) > -.2)
        if pleats: n_, a_, wd = pleats; g = np.exp(-(dt / wd) ** 4); ph = dt / wd * n_ * .5; tri = np.abs((ph % 1) - .5) * 2; R = R + g * a_ * (.35 + .65 * u) * (tri ** .8 - .3) + g * .018 * u ** 3
        if wrap: sw = ((dt + math.pi) / (2 * math.pi)); R = R + .012 * (1 - 1 / (1 + np.exp(-dt * 40))) * np.exp(-np.maximum(-dt, 0) * 1.2)
        P[j] = c + D * R[:, None]; P[j, :, 2] += (.012 * np.sin(TH * 2 + .5) + .01 * no) * (u > .6) * (u - .6) / .4
    if zb < .06: P[..., 2] = np.maximum(P[..., 2], .012)
    top = P[-1:] * .5 + P[-1:].mean(1, keepdims=True) * .5; P2 = np.concatenate([P[:1] * [.93, .93, 1] + P[:1].mean(1, keepdims=True) * [.07, .07, 0] + [0, 0, .04], P, top]); ht = zt - zb; circ = 2 * math.pi * hipr[0]
    o = grid('skirt', P2, True, uv=lambda u, v: np.stack([u * round(circ / tex_u), np.clip((v * (nz + 1) - 1) / (nz - 1), 0, 1) * ht / uvw + .004], 1)); recalc(o); o.data.shade_smooth()
    if isinstance(fabric, int): paint(o, fabric)
    else: o.data.materials.append(fabric)
    return [o]
def drape(name, up, lo, sdf, fabric, n=(52, 12), off=.010, ripple=.008, rn=5, stick=(0., 1.), thick=.004, gather=None, uscale=.55, seed=0, iters=10, endhang=0.):
    """Cloth strip between two edge curves, pushed out of (and pulled on to) the body."""
    a = spline(up, 14); b = spline(lo, 14); rs = lambda c: np.stack([np.interp(np.linspace(0, 1, n[0]), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]) / np.linalg.norm(np.diff(c, axis=0), axis=1).sum(), c[:, i]) for i in range(3)], 1); a, b = rs(a), rs(b); w = np.linspace(0, 1, n[1]); S_ = np.linspace(0, 1, n[0]); P = a[:, None] * (1 - w[None, :, None]) + b[:, None] * w[None, :, None]; sh = P.shape; Q = P.reshape(-1, 3); W = np.tile(w, n[0]); SS = np.repeat(S_, n[1]); g = np.exp(-((SS - gather) / .13) ** 2) if gather is not None else 0 * SS
    of = off + ripple * (.55 + .8 * g) * ((.5 + .5 * np.sin(W * 6.28 * rn + 2.2 * noise3(np.stack([SS * 2, W * .4, 0 * W], 1), 1, seed, 2))) ** 1.6) + .006 * noise3(Q, 2.4, seed + 5, 2); st = (SS >= stick[0]) & (SS <= stick[1])
    for _ in range(iters):
        e = .004; v = sdf(Q); G = np.stack([(sdf(Q + d) - sdf(Q - d)) / (2 * e) for d in np.eye(3) * e], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), .3); m = np.where(st, np.clip(of - v, -.05, .05), np.maximum(of - v, 0)); Q = Q + G * (m * .7)[:, None]
        R = Q.reshape(sh); R[1:-1] = R[1:-1] * .6 + (R[:-2] + R[2:]) * .2; Q = R.reshape(-1, 3)
    Q = Q.reshape(sh)
    hang = ~st.reshape(sh[:2]); nn = np.cross(np.gradient(Q, axis=0).reshape(-1, 3), np.gradient(Q, axis=1).reshape(-1, 3)); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); Q = Q + nn.reshape(sh) * (hang * ripple * 1.5 * np.sin(W * 6.28 * rn * .7 + SS * 3).reshape(sh[:2]))[..., None]
    Ln = np.linalg.norm(np.diff(Q[:, n[1] // 2], axis=0), axis=1).sum(); o = grid(name, Q, uv=lambda u, v: np.stack([v * Ln / uscale, u * .985 + .008], 1), thick=thick); o.data.shade_smooth()
    if isinstance(fabric, int): paint(o, fabric)
    else: o.data.materials.clear(); o.data.materials.append(fabric)
    return o
def man(s, skin, yaw=0, pitch=0, hair=HAIR, style='man', tash=True, beard=None, hands=((V3(.15, 0, -1), V3(0, -1, 0), .5), (V3(.15, 0, -1), V3(0, 1, 0), .5)), foot=('chappal', '#3a261a'), t=.35, chest=False):
    O = head(s, skin, hair, yaw, pitch, style, tash, beard); n = s.C; O.append(sculpt('neck', torso(s).cut(plane(n - s.up * (.10 if not chest else .5), -s.up)), n - [.16, .24, .14 if not chest else .55], n + [.16, .24, .16], .0095, 700 if not chest else 1500, col(skin, .5)))
    for i in (0, 1): O.append(forearm(s, i, skin, t)); O.append(hand(s, i, *hands[i][:2], skin, hands[i][2]))
    return O + feet(s, skin, *foot)
def lower_legs(s, skin, frm=.5): f = legs_sdf(s); f.cut(lambda P: P[:, 2] - max(s.knee[0][2], s.knee[1][2]) - .06); lo, hi = limb_bounds([*s.knee, *s.ank], .08); lo[2] = max(lo[2], .05); return [sculpt('shins', f, lo, hi, .011, 1300, col(skin, .55))]

# ---------------------------------------------------------------- goods
def strap(pts, c, r=.012): return paint(tube('strap', pts, r, seg=6), c)
def bag_soft(at, size, c, rot=(0, 0, 0), trim=None):
    f = S().add(ell((0, 0, -size[2] * .06), (size[0] * .56, size[1] * .56, size[2] * .60))).cut(lambda P: np.max(np.abs(P) - np.array(size) / 2, 1) * .9).disp(lambda P: .010 * noise3(P, 4, 8, 2)); o = sculpt('bag', f, -np.array(size) * .56, np.array(size) * .56, max(size) / 42, 1300, c); o.location = at; o.rotation_euler = rot; O = [o]
    if trim: z = box('zip', (size[0] * .82, .012, .010), (at[0], at[1], at[2] + size[2] * .47), None, .003, 1, rot); O.append(paint(z, trim))
    return O
def suitcase(at, size, c, rot=(0, 0, 0)):
    b = paint(box('case', size, (0, 0, 0), None, .035, 4), c); O = [b]; L, W, H_ = size
    for i in range(7): x = -L * .36 + i * L * .12; O.append(paint(box('rib', (.018, W * .995 + .006, H_ * .86), (x, 0, 0), None, .006, 1), c))
    O.append(paint(box('seam', (L * 1.004, W * .03 + .01, H_ * 1.004), (0, 0, 0), None, .008, 1), col('#1c1a19', .5))); O.append(paint(tube('h', [(-.07, -W / 2 + .0, H_ * .5 - .02), (-.07, 0, H_ * .5 + .03), (.07, 0, H_ * .5 + .03), (.07, 0, H_ * .5 - .02)], .009, seg=8), col('#1c1a19', .5)))
    for x in (-L * .32, L * .32): O.append(paint(cyl('w', .024, .02, (x, W * .32, -H_ / 2 - .012), None, 16, 'Y', bevel=.003), col('#151413', .6)))
    O = [apply(o) for o in O]
    for o in O: o.location = at; o.rotation_euler = rot
    return O
def kettle(at, s_=1.):
    st = col('#b9b6af', .28, 1); O = [lathe('k', [(0, 0), (.095, 0), (.112, .012), (.122, .05), (.118, .10), (.10, .145), (.07, .17), (.055, .176), (.055, .186), (.058, .188), (.050, .196), (.02, .206), (.012, .208), (.012, .218), (.016, .226), (.008, .236), (0, .238)], st, (0, 0, 0), 36)]
    O.append(sculpt('sp', S().add(chain([(.10, 0, .05), (.15, 0, .085), (.18, 0, .15), (.215, 0, .185)], [.026, .019, .013, .010])), (.07, -.04, .01), (.24, .04, .21), .006, 600, st)); O.append(paint(tube('kh', [(.075 * math.cos(t) * 1.25, 0, .16 + .13 * math.sin(t)) for t in np.linspace(.12, math.pi - .12, 16)], .006, seg=8), st)); O.append(paint(cyl('kg', .012, .09, (0, 0, .29), None, 14, 'X', bevel=.003), col('#3b2214', .5)))
    for o in [apply(o) for o in O]: o.location = at; o.scale = (s_,) * 3; yield o
def pot(at, sc=1., metal='#b7863f'):
    o = lathe('pot', [(0, 0), (.07, .002), (.12, .03), (.155, .085), (.158, .13), (.135, .185), (.085, .222), (.062, .24), (.060, .262), (.085, .285), (.092, .290), (.088, .294), (.055, .268), (.0, .20)], col(metal, .3, 1), at, 40); o.scale = (sc,) * 3; O = [o]
    for z, r in ((.085, .156), (.15, .152)): t = lathe('b', [(r, z - .004), (r + .004, z), (r, z + .004)], col(metal, .3, 1), at, 40); t.scale = (sc,) * 3; O.append(t)
    return O

def rider(P, hands, ft, shirt_f, trou, helmet='#1b1d22', skin='a', yaw=.1, bare=False, lean=.12, foot=('chappal', '#2a211c')):
    s = pose(1.66, px=P[0], hz=P[2], lean=lean, feet=[(f[0], f[1], .15 * (1 if f[1] > 0 else -1), f[2] - .08, 0) for f in ft], hands=[W_ for W_ in map(np.array, hands)], poles=(V3(-.5, .8, -.7), V3(-.5, -.8, -.7)), knee=(V3(1, .35, .5), V3(1, -.35, .5)))
    o = man(s, SKIN[skin], yaw, .02, hands=((V3(.8, .1, -.4), V3(0, 0, -1), 1.3), (V3(.8, -.1, -.4), V3(0, 0, -1), 1.3)), foot=foot, style='man' if bare else 'cloth'); o += trousers(s, trou, folds_amp=1.2); o += shirt(s, shirt_f, .66, .05)
    if not bare:
        h = sculpt('helmet', S().add(ell((-.004, 0, .022), (.132, .115, .128))).sub(ell((.13, 0, -.012), (.085, .10, .062)), .012).cut(lambda P: -.085 + .25 * np.maximum(P[:, 0], -.05) - P[:, 2]), (-.16, -.14, -.13), (.16, .14, .17), .0085, 1400, col(helmet, .22)); v = sculpt('visor', S().add(ell((-.004, 0, .022), (.135, .117, .122))).cut(lambda P: np.maximum(np.maximum(.045 - P[:, 0], np.abs(P[:, 2] - .062) - .022), -.0)), (0, -.14, 0), (.16, .14, .12), .008, 300, col('#0e1012', .12))
        for x in (h, v): x.matrix_world = s.HM; o.append(x)
    return o
# ---------------------------------------------------------------- the cast
def build_people(want):
    W = V3; WALK = lambda f=1: (((.31, .075, .03, .0, -.22), (-.27, -.08, -.08, .085, .62)) if f > 0 else ((-.27, .08, .08, .085, .62), (.31, -.075, -.03, .0, -.22)))
    if want('person_stand_a'):   # checked shirt, office trousers, shoulder bag, weight on right leg
        s = pose(1.69, py=-.022, hz=.885, side=.025, lean=.02, feet=((.10, .15, .45), (-.03, -.07, -.12)), hands=(W(.11, .20, .98), W(.03, -.27, .80)), poles=(W(-1, .7, -.1), W(-1, -.35, 0))); o = man(s, SKIN['a'], .35, .03, hands=((W(.5, -.45, -.65), W(-.5, -.5, 0), .7), (W(.12, .05, -1), W(0, 1, 0), .55)), foot=('shoe', '#2a1c14')); o += trousers(s, col('#3b3a3c', .85)); o += shirt(s, fab('check_blue', check('#a9bccb', '#2f4c73', '#7b2f2f')), .66, .12)
        o += bag_soft((-.05, .245, .93), (.30, .11, .26), col('#3b2d20', .7), (0, 0, .1), col('#8a7a58', .4)); f = s.shirt; ps = []
        for q in ((-.02, .22, 1.05), (.06, .13, 1.12), (.10, .02, 1.22), (.075, -.07, 1.33), (.02, -.115, 1.40), (-.06, -.09, 1.33), (-.11, .02, 1.2), (-.10, .14, 1.1), (-.08, .22, 1.05)): ps.append(q)
        o.append(drape('st', np.array(ps) + [0, 0, .016], np.array(ps) - [0, 0, .016], f, col('#2c2219', .7), (60, 4), .006, 0, 1, (.12, .9), .004)); pack('person_stand_a', o, .06, .3, .2)
    if want('person_stand_b'):   # older man, white shirt, veshti, towel on shoulder, hands clasped behind
        s = pose(1.66, lean=.05, feet=((.03, .11, .3), (0, -.10, -.3)), hands=(W(-.18, .035, .86), W(-.19, -.035, .85)), poles=(W(-.5, 1, 0), W(-.5, -1, 0)), px=.01); o = man(s, SKIN['b'], -.3, .04, '#8d8882', beard='#9b958d', hands=((W(-.05, -1, -.5), W(1, 0, 0), .8), (W(-.05, 1, -.5), W(1, 0, 0), .8))); o += shirt(s, col('#b9b2a2', .92), .72, .13, belly=.03, loose=.006)
        o += skirt(s, fab('veshti', saree_tex('#bdb6a6', '#bdb6a6', '#7a2a30', '#bdb6a6', 1)), s.P[2] + .06, .075, (.155, .118), (.182, .145), (.205, .17), None, -.5, wrap=1, amp=.9); f = S().add(s.shirt).add(legs_sdf(s, g=.02))
        o.append(drape('towel', [(.13, .10, .98), (.135, .095, 1.18), (.085, .085, 1.36), (.0, .085, 1.425), (-.09, .085, 1.37), (-.13, .09, 1.15), (-.14, .10, .98)], [(.10, .20, .98), (.10, .20, 1.18), (.07, .18, 1.33), (.0, .19, 1.38), (-.07, .19, 1.33), (-.10, .20, 1.15), (-.12, .20, .98)], f, fab('towel', saree_tex('#c9c2b0', '#c9c2b0', '#2f6b4a', '#c9c2b0', 1)), (60, 14), .010, .010, 3, (.2, .8), gather=.5)); pack('person_stand_b', o, .05, .3, .2)
    if want('person_stand_c'):   # woman, salwar kameez, dupatta, handbag
        s = pose(1.57, True, py=.018, hz=.825, side=-.02, lean=.01, feet=((0, .085, .15), (.09, -.12, -.4)), hands=(W(.10, .17, .99), W(.05, -.235, .77)), poles=(W(-.6, 1, -.3), W(-1, -.4, 0))); o = man(s, SKIN['c'], -.4, .06, style='braid', hands=((W(.5, -.6, .1), W(0, -.3, 1), .8), (W(.1, .05, -1), W(0, 1, 0), .5)), foot=('chappal', '#5a2c1c'), t=.3); o += trousers(s, col('#d2c3a0', .9), (.088, .078, .074, .052), .04, 3000, .006, 1.3); o += shirt(s, fab('floral', dots('#8c2f4a', '#d9a441', '#e9dcc0', 5)), .7, long=.40, flare=.03, collar=False, placket=False, target=5000)
        o.append(drape('dup', [(-.15, .13, .82), (-.13, .12, 1.10), (-.05, .115, 1.285), (.05, .10, 1.24), (.125, .03, 1.10), (.125, -.03, 1.10), (.05, -.10, 1.24), (-.05, -.115, 1.285), (-.13, -.12, 1.10), (-.15, -.13, .82)], [(-.13, .22, .80), (-.11, .20, 1.08), (-.03, .165, 1.255), (.07, .135, 1.15), (.15, .03, .98), (.15, -.03, .98), (.07, -.135, 1.15), (-.03, -.165, 1.255), (-.11, -.20, 1.08), (-.13, -.22, .80)], s.shirt, fab('dup', saree_tex('#d8c79c', '#8c2f4a', '#c99a3a', '#d8c79c', 1)), (60, 10), .009, .010, 3, (.16, .84), gather=.5)); o += bag_soft((-.0, .235, .80), (.26, .09, .22), col('#2b2320', .45), (0, 0, .1), col('#c49a45', .3, 1)); o.append(strap([(-.07, .235, .88), (0, .215, 1.02), (.06, .19, 1.035), (.05, .23, .95), (.07, .235, .88)], col('#2b2320', .45), .006)); pack('person_stand_c', o, .05, .3, .2)
    if want('person_stand_d'):   # young man on his phone, tee, jeans, backpack
        s = pose(1.72, py=.02, lean=.0, side=-.02, feet=((-.02, .09, .2), (.12, -.13, -.35)), hands=(W(.27, .035, 1.13), W(.10, -.21, .93)), poles=(W(-.3, .8, -1), W(-1, -.7, 0))); o = man(s, SKIN['c'], .05, .42, tash=False, hands=((W(.55, -.5, .55), W(-.6, -.2, .6), .75), (W(.35, .4, -.8), W(-.3, .8, 0), .6)), foot=('shoe', '#b9b2a6'), t=.3); o += trousers(s, col('#2b3a52', .85), (.088, .064, .060, .058), .035, folds_amp=1.2); o += shirt(s, col('#7a2a24', .9), .55, .08, collar=False, placket=False, buttons='#333333')
        o.append(paint(box('phone', (.010, .074, .155), tuple(s.wri[0] + W(.085, -.045, .085)), None, .004, 2, (0, -.75, 0)), col('#101114', .15))); o.append(paint(lathe('cr', [(.058, -.006), (.064, 0), (.066, .008), (.060, .010)], col('#7a2a24', .9), tuple(s.C + W(.004, 0, .012)), 28), col('#7a2a24', .9)))
        o += bag_soft((-.19, 0, 1.17), (.20, .32, .46), col('#23282c', .75)); o += bag_soft((-.285, 0, 1.08), (.09, .25, .24), col('#2e353a', .75), trim=None)
        for y in (1, -1): q = np.array([(-.11, y * .10, 1.36), (-.03, y * .115, 1.42), (.06, y * .115, 1.36), (.105, y * .13, 1.22), (.06, y * .17, 1.08), (-.07, y * .16, 1.02)]); o.append(drape('st', q + [0, .021, 0], q - [0, .021, 0], s.shirt, col('#1d2124', .8), (40, 4), .007, 0, 1, (0, 1), .008))
        pack('person_stand_d', o, .05, .3, .2)
    if want('person_walk_a'):   # man walking with duffel bag
        s = pose(1.70, lean=.07, hz=.872, twist=-.12, feet=WALK(), hands=(W(-.13, .27, .86), W(.12, -.30, .82)), poles=(W(-1, .3, 0), W(-1, -.3, 0))); o = man(s, SKIN['b'], .12, 0, hands=((W(.1, 0, -1), W(.1, -1, 0), .7), (W(.05, 0, -1), W(.1, 1, 0), 1.6)), foot=('shoe', '#241c18')); o += trousers(s, col('#5a4a36', .85), folds_amp=1.25); o += shirt(s, fab('stripe', stripes('#c4c7c0', '#50647a', 7, .1)), 1.45, .11, amp=1.15)
        o += bag_soft((.11, -.33, .56), (.52, .24, .27), col('#28344a', .7), (0, 0, .02), col('#b9b3a4', .4)); o += [strap([(-.02, -.33 + y, .66), (.06, -.325 + y * .3, .755), (.16, -.325 + y * .3, .755), (.24, -.33 + y, .66)], col('#1b2230', .7), .010) for y in (.05, -.05)]; pack('person_walk_a', o, .06, .32, .2)
    if want('person_walk_b'):   # field worker, folded lungi, head cloth, tiffin
        s = pose(1.65, lean=.05, hz=.848, twist=.12, feet=WALK(-1), hands=(W(.17, .27, .84), W(-.13, -.27, .84)), poles=(W(-1, .3, 0), W(-1, -.3, 0))); o = man(s, SKIN['d'], -.1, .02, style='cloth', hands=((W(.05, 0, -1), W(.1, -1, 0), 1.6), (W(.1, 0, -1), W(.1, 1, 0), .8)), foot=('chappal', '#2c3f58')); o += lower_legs(s, SKIN['d']) + shirt(s, col('#6f7f86', .92), 1.25, -.03, amp=1.1, tuck=True)
        o += skirt(s, fab('lungi', check('#6a2636', '#2b2c4c', '#c9b27a', 6, .16)), s.P[2] + .055, .47, (.180, .142), (.186, .152), (.218, .20), None, .2, nz=24, wrap=1, amp=1.3, uvw=.4, tex_u=.4); b = sculpt('roll', S().add(chain([(s.P + W(.150 * math.cos(t), .188 * math.sin(t), .055 + .01 * math.sin(3 * t))) for t in np.linspace(0, 6.28, 18)], .022)).disp(lambda P: .008 * noise3(P, 6, 4, 2)), s.P - W(.2, .22, .0), s.P + W(.2, .22, .12), .010, 900); o.append(cloth(b, fab('lungi', None), .4))
        t = S().add(ell((-.012, 0, .055), (.115, .096, .082))).cut(lambda P: .030 + P[:, 0] * .22 - P[:, 2]).disp(lambda P: .011 * ((.5 + .5 * np.sin((P[:, 2] + .35 * P[:, 1] + .25 * P[:, 0]) * 200 + 3 * noise3(P, 5, 2, 2))) ** 1.5)).add(chain([(-.10, .05, .05), (-.13, .07, .0), (-.12, .075, -.06)], [.02, .018, .008], [.012, .01, .005]), .02); t = sculpt('turban', t, (-.17, -.13, -.08), (.13, .13, .16), .0072, 1500, col('#94461f', .95)); t.matrix_world = s.HM; o.append(t)
        w = s.wri[0]; tb = w + W(.02, 0, -.40); st = col('#b9b6af', .25, 1)
        for i in range(3): o.append(lathe('tif', [(0, 0), (.062, 0), (.066, .004), (.066, .066), (.069, .070), (.0, .072)], st, tuple(tb + W(0, 0, i * .073)), 28))
        o.append(paint(tube('th', [tuple(tb + W(0, y, z)) for y, z in ((.071, 0), (.071, .23), (.045, .30), (-.045, .30), (-.071, .23), (-.071, 0))], .005, seg=6), st)); pack('person_walk_b', o, .08, .34, .25)
    if want('person_sit_a'):   # on a 0.45 m bench, elbows on thighs, newspaper
        s = pose(1.68, hz=.555, lean=.16, px=0, feet=((.44, .13, .2), (.50, -.12, -.1)), hands=(W(.36, .13, .86), W(.36, -.13, .86)), poles=(W(-.3, .8, -1), W(-.3, -.8, -1)), knee=(W(.4, .1, 1), W(.4, -.1, 1))); o = man(s, SKIN['a'], 0, .35, hands=((W(.6, -.2, .6), W(0, -1, .3), 1.), (W(.6, .2, .6), W(0, 1, .3), 1.)), foot=('chappal', '#1f1a17'), t=.4); o += trousers(s, col('#46423c', .85), folds_amp=1.2); o += shirt(s, fab('check_green', check('#b9b48f', '#3d5a45', '#8a4b2a', 5, .13)), .64, .05, belly=.025)
        nx = np.linspace(-1, 1, 25); G = np.array([[(.44 + .16 * t - .05 * abs(x) ** .8 * 1 + .008 * math.sin(6 * x + 3 * t), .30 * x * (1 - .06 * abs(x)), .80 + .36 * t - .02 * x * x) for x in nx] for t in np.linspace(0, 1, 12)])
        def news(u, v):
            a = np.ones((*u.shape, 3)) * lin('#b7b1a2'); c = (u * 8) % 1; ln = ((v * 60) % 1 < .5) & (c > .08) & (c < .92) & (np.sin(np.floor(v * 60) * 7 + np.floor(u * 8) * 3) * .4 + .7 > c * .6); a[ln] = lin('#5d5a54'); 
            for x0, x1, y0, y1, g in ((.06, .44, .86, .94, '#1d1c1b'), (.56, .94, .88, .93, '#1d1c1b'), (.10, .30, .55, .80, '#6c665c'), (.62, .90, .30, .55, '#77604c')): m = (u > x0) & (u < x1) & (v > y0) & (v < y1); a[m] = lin(g)
            return a
        o.append(grid('news', G, material=None, uv=lambda u, v: np.stack([u, v], 1), thick=.002)); o[-1].data.materials.clear(); o[-1].data.materials.append(fab('news', news, 256, 128)); pack('person_sit_a', o, .06, .25, .15)
    if want('person_sit_b'):   # farmer cross-legged on the ground, dhoti, kurta, turban, stick
        s = pose(1.64, hz=.13, lean=.10, feet=((.27, -.13, -1.2, -.02, .0), (.36, .13, 1.2, -.02, .0)), knee=(W(.35, 1, .32), W(.35, -1, .32)), hands=(W(.30, .28, .33), W(.33, -.17, .34)), poles=(W(-.5, 1, -.2), W(-.5, -1, -.2))); o = man(s, SKIN['d'], .25, .05, '#77726b', style='cloth', beard='#8d8880', hands=((W(.6, .1, -.6), W(0, 0, -1), .6), (W(.5, .35, -.5), W(0, .3, -1), .6)), foot=('none', '')); o += shirt(s, col('#b3ab98', .92), 1.55, .02, belly=.02, loose=.008, amp=1.3)
        f = S().add(chain([s.P + [0, 0, .05], s.P - [0, 0, .01]], [.165, .19], [.13, .16])).add(ell((.20, 0, .075), (.24, .27, .07)), .05)
        for i in (0, 1): f.add(chain([s.hip[i], s.knee[i]], [.105, .075]), .05).add(chain([s.knee[i], s.ank[i] * .8 + s.knee[i] * .2], [.074, .056]), .04); f.disp(folds(s.hip[i], s.knee[i], .013, 5, .6, .5, 1.3, 60 + i)).disp(folds(s.knee[i], s.ank[i], .012, 5, .4, .5, 1.3, 64 + i))
        f.disp(lambda P: .010 * ((.5 + .5 * np.sin(np.arctan2(P[:, 1], P[:, 0] + .05) * 15 + 3 * noise3(P, 2, 3, 2))) ** 2 - .3)).cut(lambda P: .008 - P[:, 2]); o.append(sculpt('dhoti', f, (-.28, -.62, 0), (.62, .62, .36), .0125, 4800, col('#aea58f', .92)))
        t = S().add(ell((-.012, 0, .060), (.135, .118, .080))).cut(lambda P: .028 + P[:, 0] * .22 - P[:, 2]).disp(lambda P: .015 * ((.5 + .5 * np.sin((P[:, 2] + .5 * np.abs(P[:, 1]) + .2 * P[:, 0]) * 150 + 3 * noise3(P, 5, 2, 2))) ** 1.5)); t = sculpt('turban', t, (-.18, -.15, -.06), (.16, .15, .18), .0082, 1700, col('#7d2028', .95)); t.matrix_world = s.HM; o.append(t)
        o.append(paint(tube('stick', [(.10, .52, .012), (.45, .30, .015), (.80, .06, .014)], .012, seg=8), col('#6b4a2c', .7))); pack('person_sit_b', o, .08, .25, .15)
    if want('person_vendor'):   # chai vendor walking, kettle and paper cups
        s = pose(1.66, lean=.03, hz=.862, twist=.08, feet=((.22, .08, .05, 0, -.12), (-.18, -.085, -.08, .045, .4)), hands=(W(.27, .17, 1.05), W(.12, -.33, .84)), poles=(W(-.6, .8, -.8), W(-1, -.5, 0))); o = man(s, SKIN['b'], .3, -.02, hands=((W(.8, -.3, .15), W(0, -1, .1), 1.2), (W(.05, 0, -1), W(.1, 1, 0), 1.7)), foot=('chappal', '#2a2a2c')); o += trousers(s, col('#2f3136', .85), folds_amp=1.2); o += shirt(s, fab('blue_uniform', stripes('#5f7f9c', '#54738f', 16, .2)), .68, .12)
        w = s.wri[1]; o += list(kettle((w[0] + .01, w[1], w[2] - .385), 1.05)); w = s.wri[0] + W(.085, -.03, -.06)
        for i in range(12): o.append(lathe('cup', [(.024, 0), (.034, .078), (.036, .080), (.034, .082), (.030, .078)], col('#cfc6b4', .7), tuple(w + W(.0, .0, i * .012)), 18))
        f = s.shirt; o.append(drape('towel', [(.13, -.10, 1.10), (.12, -.10, 1.25), (.05, -.10, 1.40), (-.05, -.10, 1.40), (-.13, -.11, 1.2), (-.14, -.12, 1.05)], [(.11, -.19, 1.10), (.09, -.19, 1.25), (.04, -.19, 1.36), (-.05, -.19, 1.36), (-.10, -.20, 1.2), (-.12, -.20, 1.05)], f, fab('gamcha', check('#b8442f', '#d8cdb0', '#d8cdb0', 5, .12)), (44, 10), .010, .008, 2, (.1, .9), uscale=.3)); pack('person_vendor', o, .06, .32, .2)
    if want('person_porter'):   # red shirt, cloth ring, suitcases on head
        s = pose(1.68, lean=.015, hz=.862, feet=((.20, .085, .05, 0, -.12), (-.17, -.09, -.08, .04, .38)), hands=(W(.03, .30, 1.80), W(-.05, -.29, .82)), poles=(W(.2, 1, -.3), W(-1, -.3, 0)), shrug=.012); o = man(s, SKIN['d'], 0, 0, style='cloth', hands=((W(.05, -.25, 1), W(0, -1, 0), .4), (W(.1, 0, -1), W(.1, 1, 0), .7)), foot=('chappal', '#2b1d14'), t=.2); o += trousers(s, col('#c4bba6', .92), (.10, .084, .080, .070), .05, loose=.006, folds_amp=1.5); o += shirt(s, col('#851512', .9), .66, .17, loose=.006, amp=1.2)
        T = s.C + W(.028, 0, .176) + [0, 0, .10]; o.append(sculpt('ring', S().add(chain([T + W(.085 * math.cos(t) - .012, .08 * math.sin(t), .012) for t in np.linspace(0, 6.28, 20)], .032)).add(ell(T + W(-.012, 0, -.02), (.112, .09, .045)), .02).disp(lambda P: .010 * ((.5 + .5 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9 + P[:, 2] * 120)) ** 1.5)), T - W(.17, .15, .09), T + W(.15, .15, .08), .0085, 1500, col('#8f2620', .92)))
        z = T[2] + .045; o += suitcase((0, 0, z + .115), (.66, .44, .22), col('#26405c', .4), (0, .02, .12)); o += suitcase((-.01, .01, z + .325), (.54, .36, .19), col('#5d2430', .4), (0, .02, -.06)); e = s.elb[0]; a = s.sh[0]; q = a * .22 + e * .78
        o.append(lathe('badge', [(.0, .0), (.032, .0), (.034, .004), (.0, .005)], col('#c49a3c', .3, 1), tuple(surf(s.shirt, s.C - [0, 0, .16] + s.lat * .085, W(1, .1, 0))), 20, 'X')); pack('person_porter', o, .08, .34, .22)
    for nm, sk, st, walk, tx, bl, hd in (('person_saree_a', 'a', 'bun', 0, ('#1f6b4e', '#a3263a', '#c99a3a', '#2f8562'), '#7a1f30', -.25), ('person_saree_b', 'b', 'braid', 1, ('#a8562a', '#3b2a5c', '#c9a24a', '#bd7038'), '#2e2350', .15)):
        if not want(nm): continue
        if walk: s = pose(1.55, True, lean=.0, side=-.05, hz=.805, py=-.01, feet=((.19, .07, .05, 0, -.1), (-.15, -.07, -.05, .03, .3)), hands=(W(.13, .265, .985), W(.03, -.25, .74)), poles=(W(-.8, 1, -.1), W(-1, -.4, 0)))
        else: s = pose(1.55, True, py=-.015, hz=.812, side=.015, feet=((.03, .085, .2), (0, -.08, -.15)), hands=(W(.14, .06, .93), W(.15, -.03, .90)), poles=(W(-.5, 1, -.4), W(-.5, -1, -.4)))
        hs = ((W(.75, -.5, -.3), W(0, -.4, -1), .8), (W(.15, .05, -1), W(0, 1, 0), .5)) if walk else ((W(.2, -.9, -.25), W(-.8, 0, .4), .7), (W(.1, .9, -.35), W(-.8, 0, .4), .8))
        o = man(s, SKIN[sk], hd, .04, style=st, hands=hs, foot=('chappal', '#4a2a1c'), t=.3, chest=True); bf = torso(s, .009, neck=False); k = s.k; zb = s.C[2] - .235 * k
        for i in (0, 1): a, e = s.sh[i], s.elb[i]; g = S().add(chain([a, a + (e - a) * .7], [.050 * k, .050 * k])).cut(plane(a + (e - a) * .58, e - a)).disp(folds(a, e, .006, 4, .35, .3, 1, i)); bf.add(g, .018)
        bf.cut(lambda P: zb - P[:, 2]).sub(ell(s.C + s.fwd * .085 + [0, 0, .015], (.075, .085, .075)), .01); bl_ = sculpt('blouse', bf, s.C - [.2, .3, .3], s.C + [.2, .3, .1], .0088, 2600, col(bl, .8)); o.append(bl_); fb = fab('saree' + nm[-1], saree_tex(*tx), 256, 512, .7)
        zt = s.P[2] + .085; o += skirt(s, fb, zt, .018, (.146, .118), (.186, .15), (.205, .185), (7, .030, .42), -.12, nz=30, uvw=zt - .018 + .10, amp=.75); body = torso(s, .012).add(legs_sdf(s, g=.03), .03).add(chain([s.P + [0, 0, .06], s.P - [0, 0, .30]], [.165, .192], [.130, .158]), .02)
        for i in (0, 1): body.add(chain([s.sh[i], s.elb[i]], [.056 * k, .046 * k]), .015)
        C = s.C; q = lambda *a: [C + W(x, y, z) for x, y, z in a]
        up = q((-.15, -.07, -.36), (-.03, -.175, -.36), (.11, -.125, -.27), (.14, -.02, -.16), (.095, .055, -.055), (.02, .085, .035), (-.06, .085, .015), (-.115, .07, -.13), (-.15, .05, -.36), (-.17, .03, -.62), (-.18, .02, -.86)); lo = q((-.15, -.09, -.52), (-.02, -.20, -.53), (.15, -.12, -.50), (.165, .06, -.37), (.12, .135, -.19), (.03, .165, -.02), (-.06, .165, -.025), (-.12, .20, -.17), (-.155, .22, -.38), (-.17, .23, -.62), (-.175, .23, -.84))
        o.append(drape('pallu', up, lo, body, fb, (62, 15), .009, .010, 4, (0, .78), .004, gather=.55)); g = col('#c79a3a', .25, 1); r = col('#8c1f2c', .3)
        for i in (0, 1):
            w, e = s.wri[i], s.elb[i]; d = nrm(e - w)
            for j in range(6): b = lathe('bg', [(.0275, -.0022), (.0305, 0), (.0275, .0022)], g if j in (0, 5) else r, (0, 0, 0), 18); b.matrix_world = Matrix.Translation(Vector(w + d * (.012 + j * .006))) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.append(b)
        o.append(paint(tube('chain', [tuple(surf(torso(s, .004), C + W(0, 0, -.02 - .09 * math.sin(t)), W(math.sin(t) * 1.0, math.cos(t) * .55, .12 * math.cos(t) ** 2)) ) for t in np.linspace(.35, 2.8, 14)], .0028, seg=4), g))
        if walk: p_ = s.P + W(.02, .27, .015); o += [x for x in pot(tuple(p_), 1.08)]
        else: o += bag_soft((.18, .0, .665), (.15, .30, .28), fab('jute', check('#a98a58', '#7c2f2c', '#7c2f2c', 2, .1)) if 0 else col('#94743f', .9), (0, 0, .1)); o += [strap([(.18, y - .06, .78), (.175, y - .03, .90), (.175, y + .03, .90), (.18, y + .06, .78)], col('#6d4f2a', .8), .006) for y in (-.0,)]
        pack(nm, o, .04, .3, .15)
