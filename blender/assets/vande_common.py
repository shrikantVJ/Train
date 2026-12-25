"""Vande Bharat trainset cars: driving car (vande_dtc), plain car (vande_mc), pantograph car (vande_tc). Built on icf_common and the LHB part library.
Published: car 24 m, width 3.240 m, height 4.140 m, wheel 0.952 m, driving cars at both ends without motors or pantograph, pantograph on cars 3, 6, 11, 15, 18 of 20
(Wikipedia, Vande Bharat (trainset)). Nose and window shapes are our own reading of public pictures and descriptions: approx. No logo is copied.
Paint: livery_a body, livery_b window band and nose sweep, livery_c doors, livery_d thin lines. The app recolours all four (white and blue, saffron and grey).
"""
from emu_common import *
import icf_common as I
HWV = 1.62; HALF = 11.78; NX = 8.72; TIPZ = 1.22; RIB = (2.055, 2.945); RX = 9.62
def vb_setup():
    setup(half=HALF, corner=.05, floor=1.30, z0=.92, zc=3.30, top=3.93, hw=HWV, rn=2.35, band=(1.90, 3.08), win=(1.60, .79), sill=.805, door=(10.34, .90, 1.94), ceil=2.18,
          prof=[(.92, 1.592), (1.12, 1.612), (1.45, HWV), (2.0, HWV), (2.6, 1.606), (2.95, 1.582), (3.15, 1.557), (3.30, 1.528)])
WX9 = bays(9, 1.86, -7.44)
def smoothpoly(P, n=2):
    for _ in range(n): P = [q for a, b in zip(P, P[1:] + P[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return P
def dens(P, step, closed=True):
    o = []
    for a, b in zip(P, P[1:] + (P[:1] if closed else [])): n = max(1, int(math.dist(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return o if closed else o + [P[-1]]
def inside(p, L):
    c = False; x, y = p
    for (ax, ay), (bx, by) in zip(L, L[1:] + L[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: c = not c
    return c

class Nose:
    """Front shell as a surface P(a, s): a runs round the body outline (metres, from the middle of the underside), s from the body (0) to the tip (1)."""
    TOP = [(NX, 3.93), (9.10, 3.905), (9.45, 3.80), (9.8, 3.60), (10.2, 3.275), (10.6, 2.90), (11.0, 2.50), (11.27, 2.22), (11.5, 2.02), (11.72, 1.82), (11.89, 1.57), (11.97, 1.38), (12.0, TIPZ)]
    SIDE = [(NX, HWV), (9.5, 1.617), (10.1, 1.585), (10.6, 1.51), (11.0, 1.395), (11.35, 1.215), (11.62, .97), (11.82, .67), (11.95, .34), (12.0, 0)]
    BOT = [(NX, .92), (10.4, .92), (11.3, .92), (11.7, .93), (11.92, 1.0), (12.0, TIPZ)]
    LS = 3.9
    def __init__(s):
        def tab(P, c, r):
            P = np.array(P); 
            for _ in range(3): P = np.vstack([P[:1], np.vstack([P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75]).reshape(2, -1, 2).transpose(1, 0, 2).reshape(-1, 2), P[-1:]])
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 200); return np.interp(q, d, P[:, 0]), np.abs(np.interp(q, d, P[:, 1]) - c) / r
        s.T = [tab(s.TOP, TIPZ, 3.93 - TIPZ), tab(s.SIDE, 0, HWV), tab(s.BOT, TIPZ, TIPZ - .92)]; s.q = np.linspace(0, 1, 200)
        L_ = [(y, .92) for y in np.linspace(0, 1.52, 9)] + [(1.572, .928), (1.594, .955)] + [(L.yo(z), z) for z in np.linspace(1.0, L.ZC, 22)] + [L.roof_pt(a) for a in np.linspace(0, math.pi / 2, 26)[1:]]; Q = np.array(L_ + [(-y, z) for y, z in L_[::-1][1:]]); s.Q = Q
        s.A = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s.LA = s.A[-1]; s.ang = np.unwrap(np.arctan2(Q[:, 1] - TIPZ, Q[:, 0])); s.soften()
    def soften(s):
        """The blend of three profile curves leaves faint creases near the tip: the front is replaced by a slightly blurred copy of itself."""
        s.H = None; n = 121; s.gy = np.linspace(-1.5, 1.5, n); s.gz = np.linspace(.96, 3.5, n); H = np.zeros((n, n))
        for j, z in enumerate(s.gz):
            for i, y in enumerate(s.gy[:n // 2 + 1]): a, q = s.inv(y, z); H[j, i] = H[j, n - 1 - i] = s.xr(a, q)[2]
        k = np.exp(-.5 * (np.arange(-14, 15) * .025 / .10) ** 2); k /= k.sum(); f = lambda v: np.convolve(np.pad(v, 14, 'reflect', reflect_type='odd'), k, 'valid'); H = np.apply_along_axis(f, 0, np.apply_along_axis(f, 1, H)); s.H = H + 12.0 - H.max()
    def front(s, y, z):
        u = np.clip((y + 1.5) / 3 * 120, 0, 119.999); v = np.clip((z - .96) / 2.54 * 120, 0, 119.999); i, j = int(u), int(v); u -= i; v -= j; H = s.H; return (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
    def dirs(s, a): y, z = np.interp(a, s.A, s.Q[:, 0]), np.interp(a, s.A, s.Q[:, 1]); cy = (y / HWV) ** 2; up = max(0, z - TIPZ) / (3.93 - TIPZ); dn = max(0, TIPZ - z) / (TIPZ - .92); t, b = up ** 2, dn ** 2; n = cy + t + b; return y, z, t / n, cy / n, b / n
    def xr(s, a, t): y, z, wt, ws, wb = s.dirs(a); f = lambda k: wt * np.interp(t, s.q, s.T[0][k]) + ws * np.interp(t, s.q, s.T[1][k]) + wb * np.interp(t, s.q, s.T[2][k]); return y, z, f(0), f(1)
    def P(s, a, t, d=0.):
        y, z, x, r = s.xr(a, t); p = np.array((x, y * r, TIPZ + (z - TIPZ) * r)); w = 0 if s.H is None else np.clip((.72 - r) / .24, 0, 1)
        if w: w = w * w * (3 - 2 * w); p[0] += (s.front(p[1], p[2]) - p[0]) * w
        if d: p = p + s.N(a, t) * d
        return p
    def N(s, a, t):
        e = .02; a = min(max(a, e), s.LA - e); t = min(max(t, .005), .985); u = s.P(a + e, t) - s.P(a - e, t); v = s.P(a, min(1, t + .008)) - s.P(a, max(0, t - .008)); n = np.cross(v, u); n /= np.linalg.norm(n) + 1e-12; return n if n[0] > 0 or np.dot(n, (0, *(s.P(a, t)[1:] - (0, 1.8)))) > 0 else -n
    def inv(s, y, z):
        """(a, s) of the surface point seen at (y, z) from the front."""
        an = math.atan2(z - TIPZ, y); an = an if an >= s.ang[0] - 1e-9 else an + 2 * math.pi; a = float(np.interp(an, s.ang, s.A)); Y, Z, *_ = s.dirs(a); r = math.hypot(y, z - TIPZ) / math.hypot(Y, Z - TIPZ); lo, hi = 0., 1.
        for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if s.xr(a, m)[3] > r else (lo, m)
        return a, (lo + hi) / 2
    def curve(s, zf, low=False):
        """Line on the left half where z = zf(x), from the body to where it meets the middle: solved along x on the flank and along y across the front. low: below the tip."""
        c = 0. if low else s.LA / 2; X = lambda y, z: (lambda q: s.P(*q)[0])(s.inv(y, z)); l, h = 0., .99
        for _ in range(40): m = (l + h) / 2; q = s.P(c, m); l, h = (m, h) if (q[2] > zf(q[0])) != low else (l, m)
        o = []; xe = s.P(c, h)[0]; yl = 0
        for u in np.linspace(.004, 1, 60):
            x = NX + (xe - NX) * u; z = zf(x); lo, hi = 0., 2.
            for _ in range(34): y = (lo + hi) / 2; a, q = s.inv(y, z); lo, hi = (lo, y) if q <= 1e-6 or s.P(a, q)[0] < x else (y, hi)
            if lo < .95: break
            o.append(s.inv(lo, z)); yl = lo
        for y in np.linspace(yl, 0, max(3, int(yl / .06)))[1:-1]:
            z = zf(xe)
            for _ in range(30): z = z * .4 + zf(X(y, z)) * .6
            o.append(s.inv(y, z))
        return [(o[0][0], 0.)] + o + [(c, h)]

def tri(outer, holes, polys, step):
    """Triangulate a flat region with closed holes, free polylines and a staggered field of points."""
    V, E = [], []
    def add(P, closed): b = len(V); V.extend(P); n = len(P); E.extend([(b + i, b + (i + 1) % n) for i in range(n if closed else n - 1)])
    add(outer, True)
    for h in holes: add(h, True)
    for p, c in polys: add(p, c)
    us, vs = [p[0] for p in outer], [p[1] for p in outer]; u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs); K = np.array([p for p in V]); nu, nv = int((u1 - u0) / step), int((v1 - v0) / step)
    for i in range(1, nu):
        for j in range(1, nv):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * (j + (.4 if i % 2 else 0)) / nv
            if v < v1 - .03 and np.min((K[:, 0] - u) ** 2 + (K[:, 1] - v) ** 2) > (step * .42) ** 2: V.append((u, v))
    r = delaunay_2d_cdt([Vector(p) for p in V], E, [], 0, 1e-6); P = [tuple(p) for p in r[0]]; F = [list(f) for f in r[2] if not any(inside((sum(P[i][0] for i in f) / 3, sum(P[i][1] for i in f) / 3), h) for h in holes)]
    used = sorted({i for f in F for i in f}); ix = {a: b for b, a in enumerate(used)}; return [P[i] for i in used], [[ix[i] for i in f] for f in F]

class Vande(Car):
    gap = .22
    def __init__(s, C): super().__init__(C); s.cab = C.get('cab'); s.ac = True; s.non = False
    @property
    def x1(s): return NX if s.cab else L.EX
    def layout(s):
        c = s.C; o = [('door', x, L.DZ, L.DW, L.DH, .10) for x in ((6.62, -L.DX) if s.cab else (L.DX, -L.DX))] + [('win', x, L.WZ, L.WW, L.WH, .09) for x in c['wx']]
        if s.cab: o += [('cdoor', 7.72, 1.24 + .95, .60, 1.90, .07)]
        return o
    def rib(s): return (-RX, 6.0) if s.cab else (-RX, RX)
    def side_mat(s, z, x=0.):
        a, c = s.rib()
        if RIB[0] < z < RIB[1] and a < x < c: return 'GB'
        if L.BAND[0] < z < L.BAND[1]: return 'B'
        return 'D2' if 1.10 < z < 1.155 else 'A'
    def shell(s):
        b = s.b; O = s.O = s.layout(); X = L.EX; X1 = s.x1; Z0, ZC = L.Z0, L.ZC; ra, rc = s.rib()
        for sd in (1, -1):
            holes = [q[1:] for q in O]; lines = []
            for z in (1.10, 1.155, *L.BAND, *RIB):
                cuts = [-X] + sorted(sum([[q[1] - q[3] / 2, q[1] + q[3] / 2] for q in O if abs(z - q[2]) < q[4] / 2 - q[5] * .3], [])) + [X1]
                for i in range(0, len(cuts), 2):
                    u, v = cuts[i], cuts[i + 1]
                    if z in RIB: u, v = max(u, ra), min(v, rc)
                    if v - u > .02: lines.append((u, z, v, z))
            for x in (ra, rc):
                if not any(abs(x - q[1]) < q[3] / 2 for q in O): lines.append((x, RIB[0], x, RIB[1]))
            V, F = cdt([(-X, Z0), (X1, Z0), (X1, ZC), (-X, ZC)], holes, lines, step=.17, n=5); P = [L.wall(sd)(u, v, 0) for u, v in V]; F = orient(P, F, (0, sd, 0)); b.add([s.side_mat(sum(V[i][1] for i in f) / 3, sum(V[i][0] for i in f) / 3) for f in F], P, F)
            b.grid('A', [[(x, sd * L.yo(Z0), Z0), (x, sd * (L.yo(Z0) - .035), Z0 - .012), (x, sd * (L.yo(Z0) - .035), Z0 + .05)] for x in np.linspace(-X, X1, 24)], (0, sd * .4, -1))
            y = L.yo(ZC); b.grid('A', [[(x, sd * (y + dy), ZC + dz) for dy, dz in ((-.002, -.020), (.010, -.016), (.013, -.006), (.012, .004), (.002, .012), (-.03, .026))] for x in np.linspace(-X, X1, 30)], (0, sd, .3)) # slim gutter
            for x in s.seams(): b.grid('DK', [[(x + dx, sd * (L.yo(z) + .0012), z) for dx in (-.0035, .0035)] for z in np.linspace(Z0 + .02, L.BAND[0] - .01, 5)], (0, sd, 0)); b.grid('DK', [[(x + dx, sd * (L.yo(z) + .0012), z) for dx in (-.0035, .0035)] for z in np.linspace(L.BAND[1] + .01, ZC - .03, 3)], (0, sd, 0)) # butt joints
        s.roof_skin()
        for sx in (1, -1): s.end(sx)
        s.floor_and_lining()
    def seams(s): return [x for x in np.arange(-9.3, 9.4, 3.72) if x < s.x1 - .2 and not any(q[0] != 'win' and abs(x - q[1]) < q[3] / 2 + .05 for q in s.O)]
    def roof_skin(s):
        b = s.b; X = L.EX; X1 = s.x1; cols = np.linspace(0, 1, 41) * math.pi; b.grid('R', [[(x, *L.roof_pt(a)) for a in cols] for x in np.linspace(-X, X1, 26)], (0, 0, 1))
        for x in np.arange(-X + 1.9, X1 - .5, 3.72): b.grid('R', [[(x + dx, *L.roof_pt(a, dh)) for dx, dh in ((-.024, -.002), (-.018, .007), (.018, .007), (.024, -.002))] for a in cols[1:-1]], (0, 0, 1))
    def floor_and_lining(s):
        b = s.b; FL = L.FL; xa, xb = -L.X_, (7.2 if s.cab else L.X_); hw = L._p[2][1]; b.cur = 'body'; b.grid('U', [[(x, y, L.Z0 + .10) for y in np.linspace(-hw + .08, hw - .08, 7)] for x in np.linspace(-L.X_, L.X_ if not s.cab else 9.7, 24)], (0, 0, -1)); b.cur = 'interior_simple'; CH = FL + L.S['ceiling_h']
        b.grid('F', [[(x, y, FL) for y in np.linspace(-hw + .08, hw - .08, 9)] for x in np.linspace(xa, xb, 50)], (0, 0, 1)); zt = L.ZC - .02
        for sd in (1, -1):
            V, F = cdt([(xa, FL + .001), (s.x1 - .02 if s.cab else xb, FL + .001), (s.x1 - .02 if s.cab else xb, zt), (xa, zt)], [q[1:] for q in s.O], step=.26, n=5); P = [L.wall(sd, -L.WT)(u, v, 0) for u, v in V]; b.add('L', P, orient(P, F, (0, -sd, 0))); y = L.yo(zt) - L.WT
            c = [(y, zt), (y - .16, zt + .10), (y - .42, CH - .02), (.35, CH), (0, CH)]; b.grid('L', [[(x, sd * q, z) for q, z in c] for x in np.linspace(xa, xb, 50)], (0, 0, -1))
        b.cur = 'body'
    # ---------------------------------------------- windows and doors
    def windows(s):
        b = s.b
        for sd in (1, -1):
            mp = L.wall(sd)
            for k, cx, cz, w, h, r in s.O:
                if k == 'win':
                    R = (cx, cz, w, h, r); b.sweep('RB', R, [(.010, .0006), (.006, .004), (.0, .003), (0, -.010), (0, -L.WT - .004), (.03, -L.WT - .006), (.03, -L.WT + .002)], mp, 6)
                    b.cur = 'glass'; b.grid('GT', [[mp(cx + u * w / 2 * .998, cz + v * h / 2 * .998, -.003) for u in np.linspace(-1, 1, 5)] for v in np.linspace(-1, 1, 4)], (0, sd, 0)); b.cur = 'body'
                    b.sweep('DK', R, [(.001, -.006), (-.045, -.0055)], mp, 6)
                elif k == 'door': s.plug(sd, cx, cz, w, h, r)
                elif k == 'cdoor': s.crew(sd, cx, cz, w, h, r)
    def plug(s, sd, cx, cz, w, h, r):
        """Sliding plug door: flush leaf with a tall window, rubber edge, push button, lamp bar and retractable step."""
        b = s.b; mp = L.wall(sd); b.sweep('RB', (cx, cz, w, h, r), [(.012, .0005), (.010, .004), (-.004, .004), (-.012, -.004), (-.012, -.10), (.04, -.105)], mp, 6); b.box('ST', (w - .02, .13, .016), (cx, sd * (L.yo(L.FL) - .085), L.FL + .006), .004, 1)
        n = f"door_{'f' if cx > 0 else 'r'}{'l' if sd > 0 else 'r'}"; b.cur = n; wn = (cx, L.WZ + .02, w * .56, .98, .10); x0, x1 = cx - w / 2 + .012, cx + w / 2 - .012; z0, z1 = cz - h / 2 + .014, cz + h / 2 - .012; lp = L.wall(sd, -.004); ol = [(x, z) for x, z in rr(cx, cz, w - .024, h - .026, r, 5)]
        for d, sg in ((0, 1), (-.045, -1)):
            V, F = cdt(ol, [wn], [(x0 + .0, z, x1 - .0, z) for z in (1.10 + .3, *L.BAND)] if sg > 0 else [], .17, 5, .04); P = [lp(u, v, d) for u, v in V]; F = orient(P, F, (0, sd * sg, 0)); b.add(['C2' if sg > 0 else 'L' for f in F], P, F)
        b.sweep('RB', wn, [(.022, .0), (.022, .003), (.004, .004), (0, -.002), (0, -.05), (.02, -.05)], lp, 6); b.grid('GT', [[lp(cx + u * wn[2] / 2, wn[1] + v * wn[3] / 2, -.002) for u in (-1, 0, 1)] for v in np.linspace(-1, 1, 5)], (0, sd, 0))
        b.grid('D2', [[lp(cx + u, z, .0015) for u in (x0 - cx + .01, x1 - cx - .01)] for z in (1.44, 1.475)], (0, sd, 0)); b.box('ST', (.032, .012, .17), lp(cx - math.copysign(.30, cx), 2.02, .002), .004, 1); b.cyl('Y', .021, .010, lp(cx - math.copysign(.30, cx), 2.20, .005), 'Y', 12, .003, bs=1); b.cur = 'body'
        b.box('K', (w * .72, .020, .030), (cx, sd * (L.yo(3.262) + .006), 3.262), .008, 2); b.box('Y', (.06, .012, .10), mp(cx + math.copysign(w / 2 + .12, cx), 1.66, .003), .004, 1) # lamp bar, emergency release
        b.box('U', (w * .95, .16, .045), (cx, sd * 1.52, .70), .008, 1); b.box('Y', (w * .93, .012, .02), (cx, sd * 1.604, .705), .003, 1)
        for u in (-.3, .3): b.box('U', (.05, .10, .22), (cx + u, sd * 1.47, .82), .004, 1)
    def crew(s, sd, cx, cz, w, h, r):
        b = s.b; mp = L.wall(sd); wn = (cx, 2.52, .38, .74, .08); V, F = cdt(rr(cx, cz, w, h, r, 5), [wn], [(cx - w / 2, z, cx + w / 2, z) for z in L.BAND], .17, 5, .04); P = [mp(u, v, 0) for u, v in V]; b.add([s.side_mat(sum(V[i][1] for i in f) / 3, 99) for f in F], P, orient(P, F, (0, sd, 0)))
        b.sweep('RB', (cx, cz, w, h, r), [(.007, .0008), (.005, .003), (-.005, .003), (-.007, .0008)], mp, 6); b.sweep('RB', wn, [(.022, 0), (.022, .003), (.004, .004), (0, -.003), (0, -.03)], mp, 5); s.pane('GC', wn, mp, sd, -.004); b.box('ST', (.10, .010, .026), mp(cx - .19, 1.98, .003), .004, 1)
        for u in (-.17, .17): b.box('U', (.05, .06, .56), (cx + u, sd * 1.48, .66), .004, 1)
        for z in (.66, .40): b.box('U', (.42, .12, .022), (cx, sd * 1.53, z), .004, 1); b.box('Y', (.42, .008, .02), (cx, sd * 1.594, z), .002, 1)
        for u in (-1, 1): b.tube('ST', [mp(cx + u * .36, 1.42, 0), mp(cx + u * .36, 1.44, .045), mp(cx + u * .36, 2.46, .045), mp(cx + u * .36, 2.48, 0)], .012, 8)
    pane = Emu.pane; post = Emu.post; brk = Emu.brk
    # ---------------------------------------------- ends
    def end(s, sx):
        if sx > 0 and s.cab: return s.nose()
        b = s.b; b.cur = 'body'; E = lambda u, v, d: (sx * (L.HL + d), u, v); gw = (0, 2.52, 2.52, 2.32, .34); s.end_skin(sx, [gw])
        fold = [(.10, 0), (.10, .015)]; n = 5; dz = .20 / n
        for k in range(n): z = .012 + dz * k; fold += [(.06, z), (.115, z + dz * .2), (.125, z + dz * .5), (.115, z + dz * .8), (.06, z + dz)]
        b.sweep('RB', gw, fold + [(.0, .215), (0, -.10)], E, 7); b.sweep('U', gw, [(.135, .196), (.135, .212), (.128, .217), (.010, .217), (.010, .19)], E, 7) # full width bellows
        b.grid('L', [[E(u, v, -.09) for u in np.linspace(-1.26, 1.26, 9)] for v in np.linspace(1.36, 3.68, 9)], (sx, 0, 0)); b.box('AL', (.02, 1.06, 1.98), E(0, 2.32, -.08), .01); b.box('DK', (.02, .96, 1.86), E(0, 2.32, -.074), .01); b.box('ST', (.24, 1.3, .02), E(0, 1.345, .10), .004, 1)
        b.box('U', (.05, 2.7, .30), E(0, 1.06, .0), .014)
        for sg in (1, -1):
            for k, y in enumerate((.62, .80, .98)): b.tube('RB', [E(sg * y, 1.16, .02), E(sg * y, 1.05, .06), E(sg * y, .86, .12), E(sg * y, .80, .22)], .024, 8)
            b.cyl('K', .055, .19, E(sg * 1.30, 1.30, .09), 'X', 12, .006); b.cyl('ST', .03, .22, E(sg * 1.30, 1.30, .11), 'X', 10)
        cu = b.cur; b.cur = 'cbc_head_vb'; b.box('U', (.30, .20, .22), E(0, 1.0, .06), .03, 2); b.cyl('ST', .075, .2, E(0, 1.0, .12), 'X', 14); b.cyl('U', .13, .05, E(0, 1.0, .20), 'X', 16, .01); b.cur = cu # semi-permanent coupler, never the app's own
    def nose(s):
        b = s.b; b.cur = 'body'; N = Nose(); LS = N.LS; K = 1.
        zl = lambda x: float(np.interp(x, [NX, 9.5, 10.2, 10.8, 11.4, 12], [1.90, 1.88, 1.78, 1.66, 1.55, 1.49])); zu = lambda x: float(np.interp(x, [NX, 9.2, 9.7, 10.2, 10.7, 11.2, 12], [3.08, 3.05, 2.90, 2.62, 2.32, 2.07, 1.87])); zd = lambda k: (lambda x: k + .27 * max(0, (x - 9.7) / 2.3) ** 1.7); zr = lambda x: float(np.interp(x, [NX, 9.2, 9.6, 9.9, 10.1], [3.335, 3.38, 3.47, 3.60, 3.80]))
        mask = smoothpoly([(-1.235, 2.20), (-.62, 2.125), (0, 2.11), (.62, 2.125), (1.235, 2.20), (1.265, 2.42), (1.17, 2.82), (1.00, 3.28), (.86, 3.52), (.45, 3.61), (0, 3.625), (-.45, 3.61), (-.86, 3.52), (-1.00, 3.28), (-1.17, 2.82), (-1.265, 2.42)], 2)
        glass = [(y * .925, 2.86 + (z - 2.86) * .895) for y, z in mask]; hl = smoothpoly([(.60, 1.545), (.90, 1.570), (1.13, 1.640), (1.22, 1.80), (1.10, 1.825), (.88, 1.745), (.60, 1.70)], 2); hr = [(-y, z) for y, z in hl[::-1]]
        U = lambda P, st=.07: [(a, t * LS) for a, t in (N.inv(y, z) for y, z in dens(P, st))]; wm, wg, h1, h2 = U(mask), U(glass), U(hl, .04), U(hr, .04); LA = N.LA; mir = lambda c: [(LA - a, t) for a, t in c]
        # driver's side window sits in the black part of the band, just behind the windscreen
        sw = smoothpoly(dens([(9.02, 2.14), (9.95, 2.14), (9.42, 2.84), (9.02, 2.86)], .30), 2)
        def onx(x, z): # left side point with given x, z
            a = L_a = None; t0, t1 = 0., .7; a = 3.
            for _ in range(40):
                lo, hi = N.A[12], LA / 2
                for _ in range(26): m = (lo + hi) / 2; lo, hi = (m, hi) if N.P(m, t0)[2] < z else (lo, m)
                a = hi; t0 = min(.95, max(0., t0 + (x - N.P(a, t0)[0]) / LS))
            return a, t0 * LS
        w1 = [onx(*p) for p in dens(sw, .07)]; w2 = [(LA - a, t) for a, t in w1[::-1]]; cs = [[(a, t * LS) for a, t in N.curve(f)] for f in (zl, zu, zd(1.10), zd(1.155), zr)]
        polys = [(wm, True)] + [(c + mir(c)[::-1][1:], False) for c in cs] + [(k, False) for q in [[(a, t * LS) for a, t in N.curve(lambda x: .958, True)]] for k in (q, mir(q))]; T1 = .985; na = int(LA / .12); out = [(LA * i / na, 0) for i in range(na)] + [(LA, LS * T1 * i / 30) for i in range(30)] + [(LA * (1 - i / na), LS * T1) for i in range(na)] + [(0, LS * T1 * (1 - i / 30)) for i in range(30)]
        V, F = tri(out, [wg, h1, h2, w1, w2], polys, .115); P = [N.P(a, t / LS) for a, t in V]; f0 = max(F, key=lambda f: V[f[0]][1] < 1 and abs(V[f[0]][0] - 2.6) < .5); A_, B_, C_ = (P[i] for i in f0); F = F if np.cross(B_ - A_, C_ - A_)[1] * A_[1] > 0 else [f[::-1] for f in F]
        def mt(f):
            a, t = (sum(V[i][k] for i in f) / 3 for k in (0, 1)); p = N.P(a, t / LS)
            if inside((a, t), wm): return 'GB'
            if p[2] < .958: return 'U'
            if p[2] > zr(p[0]): return 'R'
            if zl(p[0]) < p[2] < zu(p[0]): return 'B'
            return 'D2' if zd(1.10)(p[0]) < p[2] < zd(1.155)(p[0]) else 'A'
        b.add([mt(f) for f in F], P, F); s.liner(P, F, 'interior_simple', 'CB_', (.03, .035, .03))
        c = N.P(0, T1); ring = [N.P(LA * i / na, T1) for i in range(na)]; q = [list(range(na))]; b.add('A', ring, orient(ring, [[0, na // 3, 2 * na // 3]], (1, 0, 0)) and ([q[0]] if np.cross(np.subtract(ring[na // 3], ring[0]), np.subtract(ring[2 * na // 3], ring[0]))[0] > 0 else [q[0][::-1]]))
        S = lambda pts, m, prof, flip=False: s.rim(N, pts, m, prof)
        S(wg, 'RB', [(.010, .001), (.004, .004), (0, .001), (0, -.03)]); S(w1, 'RB', [(.014, .001), (.008, .005), (0, .002), (0, -.03)]); S(w2, 'RB', [(.014, .001), (.008, .005), (0, .002), (0, -.03)]); S(h1, 'K', [(.014, .001), (.008, .005), (0, .002), (0, -.09)]); S(h2, 'K', [(.014, .001), (.008, .005), (0, .002), (0, -.09)])
        b.cur = 'glass'
        for g, st in ((wg, .16), (w1, .2), (w2, .2), (h1, .12), (h2, .12)): v, f = tri(g, [], [], st); p = [N.P(a, t / LS, -.004) for a, t in v]; n = N.N(*(lambda q: (q[0], q[1] / LS))(v[f[0][0]])); b.add('GC', p, orient(p, f, n))
        b.cur = 'body'
        for g, sg in ((h1, 1), (h2, -1)): # lamp tray and LED units
            v, f = tri(g, [], [], .12); p = [N.P(a, t / LS, -.085) for a, t in v]; b.add('DK', p, orient(p, f, (1, 0, 0)))
            for y, z, r in ((.70, 1.622, .046), (.82, 1.640, .046), (.945, 1.672, .046)): a, t = N.inv(sg * y, z); q = N.P(a, t, -.055); b.cyl('ST', r + .008, .05, q, 'X', 18, .004, bs=1); b.cyl('EH', r, .014, (q[0] + .028, q[1], q[2]), 'X', 18, .003, bs=1)
            b.tube('ET', [N.P(*N.inv(sg * y, z), -.035) for y, z in ((1.05, 1.70), (1.10, 1.74), (1.145, 1.785))], .018, 8); b.tube('ET', [N.P(*N.inv(sg * y, z), -.03) for y, z in ((.66, 1.575), (.80, 1.588), (.92, 1.612))], .010, 6)
        # nose hatch over the coupler: a hair line, and the small covers of the towing eyes
        hat = smoothpoly([(-.47, 1.06), (.47, 1.06), (.56, 1.22), (.46, 1.40), (-.46, 1.40), (-.56, 1.22)], 2); S(U(hat, .05), 'DK', [(.004, .0012), (-.004, .0012)]); b.grid('DK', [[N.P(*N.inv(u, z), .0014) for u in (-.004, .004)] for z in np.linspace(1.07, 1.39, 7)], (1, 0, 0))
        # wipers
        for sg in (1, -1):
            pts = [(sg * .16, 2.155), (sg * .34, 2.33), (sg * .56, 2.60)]; b.cyl('K', .028, .05, N.P(*N.inv(*pts[0]), .015), 'X', 12, .004); b.tube('K', [N.P(*N.inv(y, z), .035) for y, z in pts], .011, 6); m = pts[2]; b.tube('RB', [N.P(*N.inv(m[0] + q * .10, m[1] + q * .40), .012) for q in np.linspace(-1, 1, 7)], .012, 5)
        s.valance(N); s.cabin()
        for y in (-.24, .24): b.cyl('K', .05, .03, (9.0, y, 3.945), 'Z', 14, .008); b.cyl('ST', .03, .32, (9.0 - .02, y * 2.2, 3.93), 'X', 12, r2=.05)
        b.box('K', (.5, .10, .07), (8.4, 0, 3.965), .03, 2)
    def rim(s, N, pts, m, prof):
        """Moulding along a closed line on the nose. prof: (outward along the skin, height above it)."""
        n = len(pts); ce = np.mean(np.array(pts), 0); R = []; A = np.array(pts); area = sum(A[i][0] * A[(i + 1) % n][1] - A[(i + 1) % n][0] * A[i][1] for i in range(n)); sg = 1 if area > 0 else -1; P3 = [N.P(a, t / N.LS) for a, t in pts]; NN = [N.N(a, t / N.LS) for a, t in pts]
        O3 = []
        for i in range(n): tg = P3[(i + 1) % n] - P3[i - 1]; tg /= np.linalg.norm(tg) + 1e-9; o = np.cross(tg, NN[i]); cen = N.P(ce[0], ce[1] / N.LS); O3.append(o)
        k = sum(np.dot(O3[i], P3[i] - np.mean(P3, 0)) for i in range(n)); k = 1 if k > 0 else -1
        for o, d in prof: R += [P3[i] + O3[i] * k * o + NN[i] * d for i in range(n)]
        F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]; q = F[0]; g = np.cross(R[q[1]] - R[q[0]], R[q[3]] - R[q[0]]); do, dd = prof[1][0] - prof[0][0], prof[1][1] - prof[0][1]; w = O3[0] * k * dd - NN[0] * do
        if np.dot(g, w) < 0: F = [f[::-1] for f in F]
        s.b.add(m, R, F)
    def valance(s, N):
        """Dark lower apron under the nose, with the obstacle deflector and jacking plates."""
        b = s.b; S = np.array(N.SIDE); ys = lambda x: float(np.interp(x, S[:, 0], S[:, 1])); X = np.r_[np.linspace(9.62, 11.0, 7), 11.2, 11.38, 11.52, 11.64, 11.74, 11.82, 11.88]; L_ = [(x, ys(x) - .03) for x in X]; path = L_ + [(11.93 - .10 * (y / .45) ** 2, y) for y in np.linspace(.44, -.44, 7)] + [(x, -y) for x, y in L_[::-1]]; rows = []
        for z, k, dx in ((.935, .985, -.02), (.90, 1.0, 0), (.62, .99, -.01), (.40, .955, -.05), (.30, .92, -.10), (.285, .90, -.12), (.32, .88, -.15)): rows.append([(9.62 + (x - 9.62) * (1 + dx / 2.3), y * k, z) for x, y in path])
        P = np.array(rows); f = []; R, C = P.shape[:2]
        for i in range(R - 1):
            for j in range(C - 1): q = [i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j]; v = P.reshape(-1, 3); n = np.cross(v[q[1]] - v[q[0]], v[q[3]] - v[q[0]]); m = v[q].mean(0); f.append(q if np.dot(n, (m[0] - 9.0, m[1], 0 if i < 4 else -5)) > 0 else q[::-1])
        b.add('SK', P.reshape(-1, 3), f); b.grid('U', [[(9.62 + (x - 9.62) * .97, y * k, .93) for k in (-.97, 0, .97)] for x, y in L_], (0, 0, 1)); b.grid('U', [[(9.62 + (x - 9.62) * .97, y * k, .90) for k in (-.97, 0, .97)] for x, y in L_], (0, 0, -1))
        for x in (9.62,): 
            for sd in (1, -1): b.box('SK', (.03, .30, .60), (x + .01, sd * 1.44, .62), .006, 1)
        for sg in (1, -1): b.box('DK', (.012, .16, .10), (11.86, sg * .60, .66), .01, 1); b.tube('RB', [(11.70, sg * .88, .62), (11.80, sg * .88, .52), (11.72, sg * .88, .42)], .02, 6)
    def cabin(s):
        """What is seen through the windscreen and from the driver's seat."""
        b = s.b; b.cur = 'interior_simple'; FL = L.FL; b.box('L', (.05, 3.0, 2.2), (7.18, 0, FL + 1.10), .004, 1); b.box('DK', (.012, .80, 1.95), (7.212, -.1, FL + .98), .01, 1); b.grid('F', [[(x, y, FL + .06) for y in np.linspace(-1.5, 1.5, 5) * w] for x, w in ((7.2, 1), (8.8, 1), (9.6, .97), (10.2, .92), (10.6, .84))], (0, 0, 1))
        for dx, z, w, m in ((9.62, 2.02, 2.9, 'CB_'),):
            P = []
            for y in np.linspace(-1.42, 1.42, 19): k = .30 * (abs(y) / 1.42) ** 2; P.append([(9.08 - k * 1.2, y, 1.42), (9.02 - k * 1.2, y, 1.86), (9.08 - k * 1.2, y, 1.90), (9.52 - k, y, 1.955), (9.78 - k, y, 2.10), (10.05 - k, y, 2.115), (10.7 - k * 1.6, y, 2.03), (11.2 - k * 2, y, 1.86)])
            b.grid(m, P, (0, 0, 1))
        th = .85; nx, nz, ux, uz = -math.cos(th), math.sin(th), math.sin(th), math.cos(th) # monitors lean back towards the driver
        for q, (y, w) in enumerate(((-.86, .30), (-.50, .30), (.12, .24), (.45, .30), (.80, .30))):
            c = (9.70, y, 2.115); b.box('K', (.05, w + .03, .24), c, .012, 2, (0, th, 0)); S = lambda a, v, d: (c[0] + nx * (.026 + d) + ux * v, c[1] + a, c[2] + nz * (.026 + d) + uz * v)
            b.grid('SCR', [[S(a * w / 2, v * .10, .001) for a in (-1, 1)] for v in (-1, 1)], (nx, 0, nz))
            for k in range(4): e = (.35 + .15 * ((k * 7 + q * 3) % 4)); b.grid(('SCG', 'SCW', 'SCY', 'SCW')[(k + q) % 4], [[S(-w * .42 + a * w * .84 * e, .070 - k * .042 + v * .009, .002) for a in (0, 1)] for v in (-1, 1)], (nx, 0, nz))
        for y in (-.68, -.30, .28, .62): b.cyl('ST', .018, .10, (9.30, y, 2.0), 'Z', 10); b.cyl('K', .026, .04, (9.30, y, 2.055), 'Z', 12, .008)
        for k in range(9): b.cyl(('Y', 'ET', 'ST')[k % 3], .012, .012, (9.36, -.16 + k * .045, 1.945), 'Z', 8)
        for y in (-.52, .52): b.box('BL', (.50, .52, .12), (8.05, y, FL + .50), .04, 3); b.box('BL', (.12, .50, .60), (7.76, y, FL + .86), .045, 3, (0, -.12, 0)); b.cyl('K', .06, .5, (8.05, y, FL + .25), 'Z', 14)
        b.box('E', (.5, .10, .02), (8.0, 0, 3.52), .006, 1); b.grid('CB_', [[(x, y, z) for y in np.linspace(-1.2, 1.2, 5)] for x, z in ((7.2, 3.54), (8.6, 3.54), (9.3, 3.50))], (0, 0, -1)); b.cur = 'body'
    # ---------------------------------------------- roof
    def rmpu(s, x):
        """Low air conditioning unit let into the roof: flush casing, two condenser fans behind a grille, side intakes."""
        b = s.b; l, w = 2.9, 2.06; z1 = 4.115; prof = [(-w / 2 - .10, L.roof_z(w / 2 + .10) - .02), (-w / 2, 4.00 - .04), (-w / 2 + .10, z1 - .035), (-w / 2 + .24, z1), (0, z1 + .012), (w / 2 - .24, z1), (w / 2 - .10, z1 - .035), (w / 2, 3.96), (w / 2 + .10, L.roof_z(w / 2 + .10) - .02)]
        P = [[(x + u, y * k, 3.90 + (z - 3.90) * q if z > 3.90 else z) for y, z in prof] for u, k, q in ((-l / 2 - .30, .94, .0), (-l / 2, .985, .90), (-l / 2 + .10, 1, 1), (0, 1, 1), (l / 2 - .10, 1, 1), (l / 2, .985, .90), (l / 2 + .30, .94, .0))]; b.grid('R', P, (0, 0, 1))
        for u in (-.52, .52): s.fan(x + u, 0, z1 - .012, .36)
        for sy in (1, -1):
            for u in (-.85, 0, .85): 
                b.box('DK', (.72, .012, .10), (x + u, sy * (w / 2 - .035), 4.028), 0, 0, (sy * -.95, 0, 0))
                for k in range(5): b.box('AL', (.70, .018, .004), (x + u, sy * (w / 2 - .005 - k * .017), 3.99 + k * .020), 0, 0, (sy * -.4, 0, 0))
        for u in np.linspace(-l / 2 + .15, l / 2 - .15, 7):
            for sy in (1, -1): b.cyl('ST', .008, .008, (x + u, sy * (w / 2 - .28), z1 + .001), 'Z', 6)
        for u in (-1.18, 1.18): b.box('R', (.34, 1.2, .012), (x + u, 0, z1 + .008), .004, 1)
    def cable(s, x0, x1):
        b = s.b; y = .92; z = L.roof_z(y) + .075; b.tube('RB', [(x, y, z) for x in np.linspace(x0, x1, 12)], .026, 8)
        for x in np.arange(x0 + .3, x1 - .1, 1.24): b.box('K', (.05, .10, .09), (x, y, z - .045), .006, 1)
    def roof(s):
        b = s.b; b.cur = 'body'; hv = s.C.get('hv'); xs = s.C['rmpu']
        for x in xs: s.rmpu(x)
        s.cable(-L.EX - .1, s.C.get('cable', L.EX + .1))
        for x in s.C.get('hatch', []): b.box('R', (.9, .9, .03), (x, 0, L.TOP + .006), .01, 1); [b.cyl('ST', .008, .008, (x + u, v, L.TOP + .024), 'Z', 6) for u in (-.4, 0, .4) for v in (-.4, .4)]
        for x in s.C.get('dome', []): b.cyl('K', .10, .06, (x, 0, L.TOP + .025), 'Z', 18, .02); b.cyl('K', .055, .09, (x + .4, -.3, L.TOP + .03), 'Z', 14, .02)
        for sx in (-1, 1):
            for y in (-1.2, 1.2):
                if not (s.cab and sx > 0): b.box('K', (.10, .04, .05), (sx * 11.3, y, L.roof_z(y) + .02), .008, 1)
        if hv is None: return
        z = L.TOP; b.box('U', (4.7, 1.9, .10), (hv + .9, 0, z - .045), .02, 2)
        for sy in (1, -1): b.grid('A', [[(x, sy * (1.18 - .05 * q), z - .26 + .32 * q) for q in (0, .5, 1)] for x in np.linspace(hv - 1.6, hv + 3.4, 8)], (0, sy, .2)); b.grid('U', [[(x, sy * (1.165 - .05 * q), z - .26 + .32 * q) for q in (0, .5, 1)] for x in np.linspace(hv - 1.6, hv + 3.4, 8)], (0, -sy, 0)); b.tube('A', [(hv - 1.6, sy * 1.13, z + .06), (hv + 3.4, sy * 1.13, z + .06)], .014, 6) # low side screens
        for sx in (-1, 1):
            for sy in (-1, 1): s.post((hv + sx * .62, sy * .50, z + .03), .20)
        s.brk(hv + 2.3, .15); b.tube('CP', [(hv + .62, .50, z + .27), (hv + 1.2, .42, z + .33), (hv + 1.98, .15, z + .43)], .016, 8); b.tube('CP', [(hv + 2.62, .15, z + .43), (hv + 3.0, .5, z + .30), (hv + 3.1, .92, z + .0)], .016, 8); s.post((hv + 1.45, -.45, z + .03), .30); s.post((hv + 3.0, -.45, z + .03), .26); b.cyl('ST', .05, .5, (hv + 1.45, -.45, z + .40), 'X', 12, .01)
    # ---------------------------------------------- skirt and underframe
    def under(s):
        b = s.b; s.vframe(7.45, 1.75); b.box('U', (10.6, 2.5, .50), (0, 0, .66), .04, 2)
        for sd in (1, -1):
            for a, c, z0 in [(-5.62, 5.62, .335), (-L.EX + .06, -9.42, .50)] + ([] if s.cab else [(9.42, L.EX - .06, .50)]): s.skirt(sd, a, c, z0)
        for x in np.linspace(-4.8, 4.8, 9): b.box('U', (.10, 2.52, .03), (x, 0, .402), .004, 1)
        for i, x in enumerate((-3.6, -1.4, 1.1, 3.4)): b.box('ST' if i % 2 else 'K', (1.3, 1.2, .07), (x, (.4, -.5)[i % 2], .385), .02, 2)
    def vframe(s, piv, keep):
        b = s.b; b.cur = 'body'; hw = L._p[0][1]; xa, xb = -L.EX + .05, (9.55 if s.cab else L.EX - .05)
        for sd in (1, -1): b.box('U', (xb - xa, .07, .17), ((xa + xb) / 2, sd * (hw - .12), .93), .008)
        for x in np.linspace(-11.2, 11.2, 19):
            if abs(abs(x) - piv) < keep or x > xb: continue
            b.box('U', (.08, 2 * hw - .2, .12), (x, 0, .97), .006, 1)
        for sx in (1, -1): b.box('U', (1.0, 2.4, .10), (sx * piv, 0, 1.0), .02); b.box('U', (2.6 if sx < 0 or not s.cab else 1.2, .5, .22), (sx * (10.4 if sx < 0 or not s.cab else 9.4), 0, .94), .02)
        for y, r_, m in ((-.62, .021, 'PG'), (-.5, .018, 'PW'), (.6, .026, 'K')): b.tube(m, [(xa, y, .89), (0, y, .89), (xb, y, .89)], r_, 8)
    def skirt(s, sd, a, c, z0):
        b = s.b; n = max(1, round((c - a) / 1.40)); w = (c - a) / n; y1 = L.yo(L.Z0) - .012; prof = [(y1, .905), (y1 + .004, .80), (y1 + .002, .60), (y1 - .02, z0 + .09), (y1 - .055, z0 + .02), (y1 - .11, z0)]
        for i in range(n):
            x0, x1 = a + w * i + .006, a + w * (i + 1) - .006; b.grid('SK', [[(x, sd * y, z) for y, z in prof] for x in np.linspace(x0, x1, 4)], (0, sd, 0)); b.grid('U', [[(x, sd * (y - .012), z) for y, z in prof] for x in (x0, x1)], (0, -sd, 0))
            for x, q in ((x0, -1), (x1, 1)): b.grid('SK', [[(x, sd * (y - d), z) for y, z in prof] for d in (0, .012)], (q, 0, 0))
            for u in (.14, w - .14): b.cyl('ST', .017, .006, (x0 + u, sd * (y1 + .004), .84), 'Y', 10, .002, bs=1); b.cyl('ST', .017, .006, (x0 + u, sd * (y1 - .002), z0 + .16), 'Y', 10, .002, bs=1)
            if (i + s.C.get('vent', 0)) % 3 == 1 and c - a > 5:
                cx, cz, ww, hh = (x0 + x1) / 2, .625, w * .66, .26; b.box('DK', (ww, .006, hh), (cx, sd * (y1 + .004), cz), 0, 0); b.sweep('SK', (cx, cz, ww, hh, .02), [(.014, 0), (.014, .010), (.002, .010), (0, 0)], lambda u, v, d: (u, sd * (y1 + .003 + d), v), 3)
                for k in range(7): b.box('SK', (ww, .022, .005), (cx, sd * (y1 + .010), cz - hh / 2 + (k + .5) * hh / 7), 0, 0, (sd * -.65, 0, 0))
    # ---------------------------------------------- inside
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; FL = L.FL; CH = FL + L.S['ceiling_h']; lo, hi = s.C['saloon']; p = .98; n = int((hi - lo) / p); s.lamps = []; mid = (lo + hi) / 2; ex = s.C.get('exec')
        for i in range(n):
            x = lo + p * (i + .5); sg = 1 if x < mid else -1
            for ys in ((1.36, .90, .44), (-.90, -1.36)):
                for y in ys: b.box('BL', (.46, .43, .11), (x, y, FL + .44), .035, 2); b.box('BL', (.12, .43, .68), (x - sg * .25, y, FL + .82), .05, 2, (0, -sg * .20, 0)); b.box('CURT', (.09, .28, .16), (x - sg * .325, y, FL + 1.14), .04, 1, (0, -sg * .20, 0))
                b.box('K', (.36, abs(ys[0] - ys[-1]) + .3, .10), (x, sum(ys) / len(ys), FL + .30), .02, 1)
        for sd in (1, -1):
            b.box('L', (hi - lo, .44, .025), ((lo + hi) / 2, sd * 1.30, FL + 1.74), .008, 1); b.box('AL', (hi - lo, .03, .05), ((lo + hi) / 2, sd * 1.08, FL + 1.75), .008, 1); b.box('E', (hi - lo - .2, .035, .014), ((lo + hi) / 2, sd * 1.10, FL + 1.722), .003, 1)
        for x in (lo - .06, hi + .06): b.box('L', (.04, .95, 2.05), (x, 1.02, FL + 1.02), .004, 1); b.box('L', (.04, .95, 2.05), (x, -1.02, FL + 1.02), .004, 1); b.box('DK', (.05, .5, .16), (x, 0, FL + 1.98), .01, 1)
        for x in np.arange(lo + .8, hi, 1.7):
            for y in (.34, -.34): z = CH - .02; b.box('E', (1.5, .05, .016), (x, y, z), .004, 1); s.lamps.append((x, y, z - .05))
        for x in (10.34, -10.34, 9.2, -9.2) if not s.cab else (6.62, -10.34, 5.7, -9.2): b.box('E', (.5, .06, .016), (x, 0, CH - .03), .004, 1); s.lamps.append((x, 0, CH - .08))
        b.cur = 'body'
    # ---------------------------------------------- lettering and dirt
    def wear(s):
        b = s.b; b.cur = 'decals'; u = s.R['grime']; Z0 = L.Z0; blocked = sorted((q[1] - q[3] / 2 - .02, q[1] + q[3] / 2 + .02) for q in s.O if q[0] in ('door', 'cdoor'))
        for sd in (1, -1):
            x = -L.EX; segs = []
            for a, c in blocked + [(s.x1, s.x1)]:
                while a - x > .05: e = min(a, x + 5.2); segs.append((x, e)); x = e
                x = c
            for i, (a, c) in enumerate(segs):
                if c - a < 1.2: continue
                f = (c - a) / 6.; o = s.rnd.uniform(0, 1 - f); s.R['_g'] = (u[0] + o * AT, u[1], u[0] + (o + f) * AT, u[3]); s.decal('_g', (a + c) / 2, Z0 + .004 + .20, c - a, .38, sd, .0010, max(1, int((c - a) / .8)), 3, flip=bool(i % 2))
        for sx in (-1,) if s.cab else (1, -1): s.decal('soot', 0, 1.25, 2.9, .5, 1, .004, 6, 2, end=sx)
        n = 7; xa, xb = -L.EX, s.x1
        for i in range(n):
            w = (xb - xa) / n; x = xa + w * (i + .5); x0, y0, x1, y1 = s.R['soot']; uv = lambda q, v: ((x0 + 2 + (x1 - x0 - 4) * q) / AT, 1 - (y0 + 2 + (y1 - y0 - 4) * v) / AT)
            if any(abs(x - q) < 1.8 for q in s.C['rmpu']) or (s.C.get('hv') is None and i % 3): continue
            b.grid('D', [[(x + (q - .5) * w, *L.roof_pt(math.pi * (.16 + .68 * v), .010)) for q in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 14)], (0, 0, 1), [uv(q, v) for v in np.linspace(0, 1, 14) for q in np.linspace(0, 1, 4)])
    def decals(s):
        b = s.b; s.wear(); b.cur = 'decals'; X = 5.1 if s.cab else 8.9
        for sd in (1, -1):
            T = lambda n, x, z, w, h: s.decal(n, x, z, w, h, sd, .0030, max(1, int(w / .4)), 2)
            T('aux3', -.93, 1.66, 2.9, .30); T('num', 5.6 if not s.cab else 3.9, 1.30, 1.05, .128); T('tare', -5.7, 1.33, .40, .16); T('pit', -8.0, 1.33, .42, .16); T('code', -8.92, 1.74, .42, .13)
            for x in ((X, -8.98)): s.board('coachboard', 'CB', x, 2.58, .30, .25, sd)
            s.board('destboard', 'DB', X if False else -8.98, 2.30, .62, .097, sd)
        for sx in (-1,) if s.cab else (1, -1): s.decal('hv', sx * -1.40, 1.55, .13, .13, 1, .004, end=sx)
        b.cur = 'body'
    def warp(s): return
    def finish(s):
        base = L.materials
        def more():
            M = base(); M.update(A=mat('T_painted_metal__livery_a', '#e6e8ea', .30, 0, coat=.4), B=mat('T_painted_metal__livery_b', '#1d4b96', .28, 0, coat=.4), C2=mat('T_painted_metal__livery_c', '#e9ebec', .30, 0, coat=.4), D2=mat('T_painted_metal__livery_d', '#1d4b96', .30, 0, coat=.3), SK=mat('T_painted_metal__skirt', '#5d6368', .5), GB=mat('PAINT_gloss_black', '#0b0d0f', .10, 0, coat=.6, spec=.6), GT=mat('TINT_sealed', (.012, .017, .021), .05, 0, alpha=.84, spec=.8), GC=mat('GLASS_cab', (.035, .055, .055), .03, 0, alpha=.30, spec=.8),
                EH=mat('EMIT_headlight', (1, .98, .94), .3, emit=(1, .97, .90), emit_strength=8.), CE=mat('CERAMIC_brown', '#5a2316', .16, 0, coat=.6), CP=mat('METAL_copper', '#a8633a', .4, .95), CURT=mat('SEAT_cover', '#e3e1d8', .9), CB_=mat('CAB_trim', '#7b8286', .8), SCR=mat('SCREEN_dash', (.05, .16, .24), .3), SCG=mat('SCREEN_green', (.18, .75, .32), .4), SCW=mat('SCREEN_white', (.75, .85, .9), .4), SCY=mat('SCREEN_amber', (.95, .55, .10), .4))
            M['R'] = mat('T_painted_metal__roof', '#9a9ea0', .5); M['BL'] = mat('T_rexine__seat', s.C.get('seat', '#2b4f7e'), .6); return M
        L.materials = more; I.L.RED, I.L.GREY = '#e6e8ea', '#1d4b96'; O = L.Coach.finish(s); L.materials = base; return O

def build_vande(id, C):
    """As icf_common.build, but the doors slide: their nodes carry extras.slide (metres along the car)."""
    import time; vb_setup(); t0 = time.time(); reset(3); I.HXV = 0; s = Vande(C); L.RED, L.GREY = '#e6e8ea', '#1d4b96'; s.atlas_png, s.R, s.boards = L.atlas(id, C); R = lambda n, l, fg, bg=None, bo=None: repaint(s.atlas_png, s.R, n, l, fg, bg, bo); INK = (22, 38, 84)
    R('dest', [('वंदे भारत   VANDE BHARAT', 1)], (255, 176, 40), (14, 14, 16)).convert('RGB').save(s.boards['dest']); R('aux3', [('वंदे भारत  VANDE BHARAT', 1)], INK); R('num', [(C['numtext'], 1)], INK); R('code', [(C['code'], 1)], INK); R('tare', [(f"TARE {C['tare']} t", 1), (C['cap'], 1), ('SPEED 160 KMPH', 1)], INK); R('pit', [('POH  05/26', 1), ('RET DT  11/27', 1), ('ICF CHENNAI', .9)], INK)
    s.shell(); s.windows(); s.roof(); s.under(); s.interior(); s.decals(); O = s.finish(); print(f'built {id}: {tris(O.values())} tris in {time.time()-t0:.0f}s'); draft = '--draft' in sys.argv
    for x, y, z in s.lamps: lamp('AREA', (x, y, z), 9, (.96, .97, 1), .6, size_y=.08)
    if not draft:
        gp = box('GROUND', (60, 40, .02), (0, 0, -.25), mat('GROUNDM', '#6a6052', .95)); skip = [O[k] for k in ('glass', 'decals') if k in O]
        for o in skip: o.hide_render = True
        bake_light([o for o in O.values() if o not in skip and o.name not in ('coachboard', 'destboard')], samples=C.get('bake', 20), lamp_gain=1.6)
        for o in skip: o.hide_render = False
        bpy.data.objects.remove(gp); I.copy_bake(O['body'], [O[k] for k in ('decals', 'coachboard', 'destboard') if k in O]); print(f'baked in {time.time()-t0:.0f}s')
    for n, eye, at, env, ln in ([] if '--noprev' in sys.argv else C['shots']): preview(f'{id}-{n}', eye, at, env, ln, (1100, 620), 12)
    if draft: return O
    for n in ('door_fl', 'door_fr', 'door_rl', 'door_rr'):
        if n not in O: continue
        o = O.pop(n); f = n[5] == 'f'; cx = (6.62 if s.cab else L.DX) if f else -L.DX; pv = Vector((cx, (1 if n[6] == 'l' else -1) * L.yo(2.2), L.FL)); o.data.transform(Matrix.Translation(-pv)); o.name = o.data.name = n + '_mesh'; h = link(bpy.data.objects.new(n, None)); h.location = pv; o.parent = h; h['slide'] = -.92 if f else .92; O[n] = h; O[n + '_mesh'] = o
    for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    export(id, list(O.values()) + (panto(C['hv']) if C.get('hv') is not None else [])); return O
BASE = dict(kind='chair', zone='', label='C4', hi='वातानुकूलित कुर्सी यान', en='AC CHAIR CAR', ta='', hi2='कुर्सी यान', en2='AC', ta2='', under=[], hatch=[-1.9, 1.9], rmpu=[-5.4, 5.4])
