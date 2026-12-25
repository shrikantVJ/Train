"""lm_tunnels: tunnel portals, linings, rockfall gallery and basalt cutting faces. Owner: lm_bridges agent.
Axes in Blender: +X along track into the hill, rail top z=0, our line y=0, opposite line y=-5.3 (right). Bore centre y=-2.65.
 portal_masonry_double / portal_concrete: face at x=0 looking to -X, barrel 1.5 m deep, so lining starts at x=1.5. To close the far end rotate 180 deg about the point (y=-2.65).
 portal_masonry_single: same, bore centred on y=0.  lining_12: tiles every 12 m, no daylight. lining_mouth: same but with daylight fading in from its x=0 end.
 gallery_12: rockfall shelter, hill on +Y (left), columns on the valley side; mirror by rotating about y=-2.65.
 rock_cut_a..c: 14 m along X, toe at y=0, face looks to -Y (towards the track), hill rises to +Y; ends share one profile so any order joins. waterfall_rock: same frame, 12 m.
Proportions approx (typical double-line Ghat tunnels), not a copy of one tunnel."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from lm_struct import *
from lm_bridges import ashlar, wall, courses, rock, fm, ST, RK, DR, MO
CI, CO, CW, PL = 'T_cast_iron_grime__bearing', 'T_concrete__psc', 'T_concrete_worn__pier', 'T_plaster__lime'
CY, HW, SP, BR0 = -2.65, 5.2, 3.2, -.75
RG = 'T_rust__grime'

def bore(cy, hw, sp, z0=BR0):
    """f(u=x, v=arc length from the left foot over the crown, d=inward)"""
    w = sp - z0; al = math.pi * hw
    def f(u, v, d):
        u, v, d = np.broadcast_arrays(u, v, d); th = np.clip((v - w) / hw, 0, math.pi); low = v < w; hi = v > w + al; c, s = np.cos(th), np.sin(th)
        y = cy + c * (hw - d); z = sp + s * (hw - d); z = np.where(low, z0 + v, np.where(hi, sp - (v - w - al), z)); y = np.where(low, cy + hw - d, np.where(hi, cy - hw + d, y)); return np.stack([u, y, z], -1)
    f.w, f.al, f.L = w, al, 2 * w + al; return f

def tufts(m, pts, mat='T_grass_dry__tuft', h=.3, n=9):
    for p in pts:
        for _ in range(n):
            a = R.random() * 6.28; l = h * (.5 + .8 * R.random()); w = .007 + .006 * R.random(); d = A(math.cos(a), math.sin(a), 0); s = A(-d[1], d[0], 0) * w; b = A(*p) + d * R.random() * .07; q = .25 + .5 * R.random()
            if LOD < 2 or _ % 3 == 0: m.add([b - s, b + s, b + d * l * q * .35 + s * .7 + A(0, 0, l * .6), b + d * l * q * .35 - s * .7 + A(0, 0, l * .6), b + d * l * q + A(0, 0, l * (1 - q * .4))], [[0, 1, 2, 3]], [[3, 2, 4]], mat)

def lamp_fix(m, at, inward, up=(0, 0, 1), L=.62):
    """bulkhead tunnel luminaire with wire guard; inward = unit vector off the wall"""
    at, n = A(*at), unit(A(*inward)); x = A(1, 0, 0); u = np.cross(n, x); rot = np.c_[x, u, n]
    m.cbox(at + n * .03, (L + .06, .2, .06), G2, .012, rot); m.cbox(at + n * .085, (L, .14, .07), 'EMIT_tunnel', .03, rot)
    for k in np.linspace(-L / 2 + .04, L / 2 - .04, 7) if not LOD else (): m.tube([at + x * k + u * .09 + n * .05, at + x * k + u * .09 + n * .12, at + x * k + u * .05 + n * .145, at + x * k - u * .05 + n * .145, at + x * k - u * .09 + n * .12, at + x * k - u * .09 + n * .05], .0045, G2, 4)
    for k in (-.05, .05): m.tube([at + x * (-L / 2) + u * k + n * .147, at + x * (L / 2) + u * k + n * .147], .0045, G2, 4)
    m.tube([at + x * (L / 2 + .02) + n * .03, at + x * (L / 2 + .1) + n * .03], .014, CI, 6)
G2 = 'T_painted_metal__walk'
LAMPS = []

def niche(m, x, y, s, z0=-.4, w=1.3, dep=.75, sill=1.62):
    """man refuge: s = +1 when the wall is on the left (+Y). Arched recess, lime-washed surround, number board"""
    r = w / 2; prof = [(-r, z0), (-r, sill)] + [(-r * math.cos(t), sill + r * .75 * math.sin(t)) for t in np.linspace(0, math.pi, 13)[1:-1]] + [(r, sill), (r, z0)]; P = np.array(prof); n = len(P)
    G = np.stack([np.stack([x + P[:, 0], np.full(n, y - s * .02 + s * d), P[:, 1]], -1) for d in (0, .25, .5, dep)], 1); m.grid(G, PL, flip=s > 0)
    T = earclip(P); V = np.c_[x + P[:, 0], np.full(n, y + s * dep), P[:, 1]]; m.add(V, None, T if s > 0 else T[:, ::-1], PL)
    m.cbox((x, y + s * dep / 2, z0 - .03), (w, dep + .1, .08), CW, .01)
    # surround stones, painted white
    q = [(-r, -r - .22, a, b) for a, b in zip(np.linspace(z0, sill, 6)[:-1], np.linspace(z0, sill, 6)[1:])]
    for a, b, c, d in q:
        for g in (1, -1): m.cbox((x + g * (a + b) / 2, y - s * .03, (c + d) / 2), (.22, .16, d - c - .01), PL, .018)
    for t0, t1 in zip(np.linspace(0, math.pi, 10)[:-1], np.linspace(0, math.pi, 10)[1:]):
        c = [(-r * math.cos(t) * k, sill + r * .75 * math.sin(t) * k2) for t, k, k2 in ((t0 + .012, 1, 1), (t1 - .012, 1, 1), (t1 - .012, 1.34, 1.45), (t0 + .012, 1.34, 1.45))]; m.plate(chamf(c, .012), (x, y - s * .03, 0), (1, 0, 0), (0, 0, 1), .16, PL)

def bore_fit(m, f, x0, x1, lamps_l, lamps_r, nich=None, joint=True, services=True):
    """stone walls, dressed arch, shotcrete patches, floor, drains, cables, lamps for the double bore"""
    L = x1 - x0; w, al = f.w, f.al
    def cut(a, b, side):  # free intervals along x
        z0, z1 = (BR0 + a, BR0 + b); iv = [(x0, x1)]
        if nich and z1 > -.45 and z0 < 2.15: iv = [(x0, nich - .87), (nich + .87, x1)] if z0 < 1.55 else [(x0, nich - (q := max(.0, .87 * math.sqrt(max(0, 1 - ((z0 - 1.62) / .707) ** 2)) - .1))), (nich + q, x1)]
        return iv
    fl = f; fr = lambda u, v, d: f(u, f.L - v, d)
    for ff, sd in ((fl, 1), (fr, -1)):
        r, b = ashlar(0, w - .02, lambda a, b: cut(a, b, sd), .39, .74); wall(m, r, b, ff, nu=4, nv=3, bulge=.03, rough=.02)
        if nich:
            r2, b2 = ashlar(2.15 - BR0, 2.62 - BR0, lambda a, b: [(nich - .6, nich + .6)], .4, .5)
    # springer band
    for s in (1, -1):
        for i in range(int(L / .92)): d = L / int(L / .92); m.cbox((x0 + d * (i + .5), CY + s * (HW - .03), SP - .02), (d - .012, .2, .2), DR, .025)
    rows = []; cs = np.linspace(w + .1, w + al - .1, 47)
    for i, (a, b) in enumerate(zip(cs[:-1], cs[1:])):
        n = 17; o = (i % 2) * .5 * L / n; e = np.r_[x0, x0 + o + np.arange(1, n) * L / n - .0 + (R.random(n - 1) - .5) * .12, x1]; e = np.sort(np.clip(e, x0, x1)); rows += [(e[k], e[k + 1], a, b) for k in range(len(e) - 1) if e[k + 1] - e[k] > .06]
    m.blocks(rows, f, ST + [DR], nu=2, nv=2, joint=.014, bulge=.014, rough=.016, back=.05, weights=[.34, .28, .3, .08])
    U, V = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(w, w + al, 40), indexing='ij'); g = f(U, V, U * 0 - .024); m.grid(g, MO)
    # shotcrete patches: proud where the noise is high
    nx, nv = int(L / (.14, .28, .56)[LOD]) + 1, (104, 52, 27)[LOD]; U, V = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(w + .3, w + al - .3, nv), indexing='ij'); th = (U - x0) / 12 * 2 * np.pi
    N = fbm(np.stack([np.cos(th) * 1.6 + 5, np.sin(th) * 1.6 + 9, V * .32], -1), 4); D = np.clip((N - .16) * .4, -.03, .04) + .012 * fbm(np.stack([np.cos(th) * 12, np.sin(th) * 12, V * 5], -1), 2); P = f(U, V, D); k = np.arange(nx * nv).reshape(nx, nv); Q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); keep = (D.ravel()[Q] > -.005).any(1); used, inv = np.unique(Q[keep], return_inverse=True); m.add(P.reshape(-1, 3)[used], inv.reshape(-1, 4), None, CW)
    if joint:  # construction joint rib hides the seam between tiles
        for (a, b, h) in ((x0 - .14, x0 + .16, .07),):
            v = np.linspace(0, f.L, 90); pr = [(a, 0), (a, h - .02), (a + .02, h), (b - .02, h), (b, h - .02), (b, 0)]; m.grid(np.stack([f(np.full(90, u), v, np.full(90, d)) for u, d in pr]), CW)
    if nich:
        for s in (1, -1): niche(m, nich, CY + s * HW, s)
    # floor, walkway, drains
    xs = np.linspace(x0, x1, int(L / .3) + 1); ys = np.linspace(CY - HW + .9, CY + HW - .95, 28); X, Y = np.meshgrid(xs, ys, indexing='ij'); m.grid(np.stack([X, Y, -.62 + .035 * fbm(np.stack([X * 2, Y * 2, 0 * X], -1), 3)], -1), 'T_gravel__floor')
    yl = CY + HW; k = int(L / .6)
    for i in range(k):
        x = x0 + L * (i + .5) / k; m.cbox((x, yl - .47, -.44 + .01 * R.random()), (L / k - .014, .86, .09), CO if R.random() < .8 else 'T_concrete__dark', .008)
        if R.random() > .12: m.cbox((x, CY - HW + .42, -.56), (L / k - .014, .74, .08), CO, .008)
    m.cbox(((x0 + x1) / 2, yl - .93, -.6), (L, .1, .32), CW, .01); m.cbox(((x0 + x1) / 2, CY - HW + .84, -.62), (L, .1, .22), CW, .01); m.cbox(((x0 + x1) / 2, CY - HW + .4, -.8), (L, .8, .05), 'T_concrete__dark', .0)
    if not services: return
    # cable rack left
    n = int(round(L / 1.5)); xs = x0 + (np.arange(n) + .5) * L / n
    for x in xs:
        if nich and abs(x - nich) < .0: continue
        m.sweep(secC(.05, .035, .005), (x, yl - .03, 2.33), (x, yl - .03, 3.0), (0, 1, 0), G2)
        for z in (2.42, 2.6, 2.78, 2.94): m.pbox((x, yl - .04, z - .02), (x, yl - .24, z), .04, .006, G2, c=.001)
    for z, r, o, mt in ((2.42, .03, .09, 0), (2.42, .022, .17, 0), (2.6, .034, .12, 0), (2.78, .018, .09, 0), (2.78, .018, .14, 1), (2.94, .026, .13, 0)):
        t = np.linspace(x0, x1, n * 6 + 1); sag = -.035 * (1 - np.cos((t - x0) / (L / n) * 2 * np.pi + np.pi)) / 2; m.tube(np.stack([t, np.full_like(t, yl - .03 - o), z + r + .01 + sag * (1 + r * 10) * np.ones_like(t)], -1), r, 'T_painted_metal__oxide' if mt else 'T_rubber__cable', 7)
    # earth flat, leaky coax, right-hand pipes
    m.cbox(((x0 + x1) / 2, yl - .035, 2.2), (L, .008, .05), G2, .001)
    for s in (1, -1):
        v0 = w + .95 if s > 0 else f.L - w - .95; t = np.linspace(x0, x1, 25); m.tube(f(t, np.full(25, v0), np.full(25, .13)), .019, 'T_rubber__cable', 7)
        for x in xs: p, q = f(A(x), A(v0), A(0.))[0], f(A(x), A(v0), A(.13))[0]; m.pbox(p, q, .03, .005, G2, (1, 0, 0), .001)
    yr = CY - HW
    for z, r in ((2.6, .055), (2.78, .038)):
        m.tube([(x, yr + .14, z) for x in np.linspace(x0, x1, 9)], r, 'T_painted_metal__oxide' if r > .05 else CI, 10)
        for x in xs[::2]: m.pbox((x, yr + .01, z - r - .015), (x, yr + .2, z - r - .015), .05, .012, G2, c=.002)
        m.cyl((x0 + L * .37, yr + .14, z), (x0 + L * .37 + .1, yr + .14, z), r + .03, CI, 12, ch=.01)
    for ls, s in ((lamps_l, 1), (lamps_r, -1)):
        for x in ls:
            v0 = w + .42 if s > 0 else f.L - w - .42; p, q = f(A(x), A(v0), A(.03))[0], f(A(x), A(v0), A(1.))[0]; lamp_fix(m, p, q - p); LAMPS.append(p + unit(q - p) * .2)
        t = np.linspace(x0, x1, 13); m.tube(f(t, np.full(13, (w + .56) if s > 0 else (f.L - w - .56)), np.full(13, .06)), .013, CI, 6)
    for _ in range(30):  # seepage following the bore
        sd = R.random() < .5; v1 = w + (.2 + 5.5 * R.random()); v0 = max(.3, v1 - 1.2 - 4 * R.random()); wd = .35 + .9 * R.random(); x = x0 + .7 + (L - 1.4 - wd) * R.random()
        if nich and abs(x + wd / 2 - nich) < .9 + wd / 2 and v0 < 3.4: continue
        vv = np.linspace(v1, v0, 9); vv = vv if sd else f.L - vv; U, V = np.meshgrid([x, x + wd], vv, indexing='ij'); m.decal(f(U, V, U * 0 + .034), 2 if R.random() < .5 else 1, flip=sd)
    # small junction box and signs
    m.cbox((x0 + 4.4, yl - .1, 1.75), (.3, .16, .4), 'T_painted_metal__red', .012); m.cbox((x0 + 4.4, yl - .185, 1.8), (.2, .01, .12), 'T_painted_metal__white', .002); m.tube([(x0 + 4.4, yl - .08, 1.95), (x0 + 4.4, yl - .08, 2.4)], .014, CI, 6)
    if nich: m.cbox((nich, yl - .1, 2.28), (.5, .012, .2), 'T_painted_metal__white', .003); m.cbox((nich, yl - .108, 2.28), (.44, .006, .02), 'T_painted_metal__red', .001)

def lining():
    reseed(201); m = MB(); bore_fit(m, bore(CY, HW, SP), 0, 12, (3., 9.), (6.,), nich=6.); return m.build('lining_12')

def portal(name, cy, hw, sp, half, zs, ztop, ring, barrel=1.5, wing=8., plaque=True):
    reseed(202 + len(name)); m = MB(); bat = 26.; z0 = -.75; r = hw; f = bore(cy, hw, sp, z0)
    fx = fm(lambda u, v, d: (v - z0) / bat - d, lambda u, v, d: cy + u, lambda u, v, d: v)
    rr = r + ring * .42
    def span(a, b):
        if b <= sp + .01: return [(-half, -hw - ring * .42), (hw + ring * .42, half)]
        va = max(a, sp) - sp
        if va >= rr: return [(-half, half)]
        w = math.sqrt(rr * rr - va * va); return [(-half, -w), (w, half)]
    q, b = ashlar(z0, sp, span, .43, .84); wall(m, q, b, fx, nu=5, nv=4, bulge=.045, rough=.024); q, b = ashlar(sp, zs, span, .43, .84); wall(m, q, b, fx, nu=5, nv=4, bulge=.045, rough=.024)
    # jamb quoins: long and short work
    cs = np.linspace(z0, sp, int(round((sp - z0) / .46)) + 1)
    for s in (1, -1):
        fj = fm(lambda u, v, d: (v - z0) / bat - .1 - d, lambda u, v, d: cy + s * u, lambda u, v, d: v); fi = fm(lambda u, v, d: u, lambda u, v, d: cy + s * (hw - d), lambda u, v, d: v)
        m.blocks([(hw, hw + ring * (1.05 if i % 2 else .7), a, b) for i, (a, b) in enumerate(zip(cs[:-1], cs[1:]))], fj, [DR, ST[1]], nu=4, nv=4, joint=.008, bulge=.03, rough=.012, back=.2, weights=[.75, .25])
        m.blocks([(-.08 + (a - z0) / bat, .5 + .25 * (i % 2), a, b) for i, (a, b) in enumerate(zip(cs[:-1], cs[1:]))], fi, [DR], nu=3, nv=3, joint=.008, bulge=.012, rough=.01, back=.08)
        q, bk = ashlar(z0, sp, lambda a, b: [(.45, barrel)], .43, .6); wall(m, q, bk, fi, nu=3, nv=3)
    # voussoir ring, soffit and keystone
    n = 2 * int(round(math.pi * r / .46 / 2)) + 1; th = np.linspace(0, math.pi, n + 1); kx = lambda v: (sp - z0) / bat - .12
    fv = lambda pr: fm(lambda u, v, d: (sp + np.sin(u) * v - z0) / bat - pr - d, lambda u, v, d: cy + np.cos(u) * v, lambda u, v, d: sp + np.sin(u) * v)
    rec = [(th[i], th[i + 1], r, r + ring * (1. if i % 2 == 0 else .8)) for i in range(n) if i != n // 2]; m.blocks(rec, fv(.1), [DR, ST[1]], nu=4, nv=5, joint=.0016 * 5 / r, bulge=.035, rough=.014, back=.25, weights=[.75, .25], draft=.012)
    k = n // 2; m.blocks([(th[k] - .012, th[k + 1] + .012, r - .06, r + ring * 1.28)], fv(.24), [DR], nu=4, nv=6, joint=.001, bulge=.05, rough=.01, back=.4, draft=.012)
    fs = fm(lambda u, v, d: v, lambda u, v, d: cy + np.cos(u) * (r - d), lambda u, v, d: sp + np.sin(u) * (r - d)); rows = []
    for i in range(n): x0 = (sp + math.sin((th[i] + th[i + 1]) / 2) * r - z0) / bat - .1; c = .55 + .28 * (i % 2); rows += [(th[i], th[i + 1], x0, c), (th[i], th[i + 1], c, barrel)]
    m.blocks(rows, fs, [DR] + ST, nu=2, nv=3, joint=.0016 * 5 / r, bulge=.012, rough=.01, back=.06, draft=.012); U, V = np.meshgrid(np.linspace(0, math.pi, 40), [.1, barrel], indexing='ij'); m.grid(fs(U, V, U * 0 - .02), MO, flip=True)
    # imposts
    for s in (1, -1): m.cbox(((sp - z0) / bat - .18 + .4, cy + s * (hw + ring * .5 - .03), sp - .02), (1.0, ring * 1.25, .26), DR, .03)
    # buttress pilasters with plinth, offsets and pyramidal caps
    for s in (1, -1):
        c = s * (hw + ring + 1.35); w2 = .75
        for (a, b, pr) in ((z0, .5, .72), (.5, zs * .62, .55), (zs * .62, ztop + .1, .42)):
            fp = fm(lambda u, v, d: (v - z0) / bat * .6 - pr - d, lambda u, v, d: cy + c + u, lambda u, v, d: v); gr = .12 if pr > .7 else 0; q, bk = ashlar(a, b, lambda x, y: [(-w2 - gr, w2 + gr)], .43, .75); wall(m, q, bk, fp, names=[DR] + ST[:2], nu=4, nv=4, bulge=.03)
            for g in (1, -1): fq = fm(lambda u, v, d: (v - z0) / bat * .6 - pr + u, lambda u, v, d: cy + c + g * (w2 + gr + d), lambda u, v, d: v); q, bk = ashlar(a, b, lambda x, y: [(0, pr + .3)], .43, .7); wall(m, q, bk, fq, names=[DR] + ST[:2], nu=3, nv=3, bulge=.025)
            m.plate(chamf([(-pr - .06, 0), (1., 0), (1., .3), (-pr + .16, .22), (-pr - .06, .08)], .015), ((b - z0) / bat * .6, cy + c, b - .1), (1, 0, 0), (0, 0, 1), 2 * (w2 + gr) + .12, DR)
        zc = ztop + .12; x = zc / bat * .6 - .42 + .5; m.cbox((x, cy + c, zc + .16), (1.35, 1.75, .3), DR, .05); V = [(x + a * .58, cy + c + b * .78, zc + .31) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + a * .08, cy + c + b * .1, zc + .8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], None, DR)
    # corbelled string course
    xs = (zs - z0) / bat; nn = int(2 * half / .62)
    for i in range(nn): y = cy - half + 2 * half * (i + .5) / nn; m.cbox((xs - .1, y, zs - .13), (.45, .24, .24), DR, .035)
    nn = int(2 * half / 1.0)
    for i in range(nn): y = cy - half - .1 + (2 * half + .2) * (i + .5) / nn; m.cbox((xs + .02, y, zs + .1), (.75, (2 * half + .2) / nn - .01, .2), DR, .045); m.cbox((xs + .06, y + .3, ztop + .1), (.85, (2 * half + .2) / nn - .012, .2), DR, .05)
    fp = fm(lambda u, v, d: xs - .05 - d, lambda u, v, d: cy + u, lambda u, v, d: v); q, bk = ashlar(zs + .2, ztop, lambda a, b: [(-half, half)], .4, .84); wall(m, q, bk, fp, nu=5, nv=4, bulge=.03)
    m.cbox((xs + .32, cy, (zs + ztop) / 2), (.5, 2 * half, ztop - zs - .1), CW, .03)
    if plaque:  # raised centre block with a moulded, blank tablet
        w3 = min(1.5, half * .35); m.cbox((xs + .05, cy, ztop + .45), (.8, 2 * w3, .75), DR, .05); m.cbox((xs + .05, cy, ztop + .93), (1., 2 * w3 + .3, .22), DR, .05); m.cbox((xs - .37, cy, (zs + ztop) / 2 + .4), (.1, 2 * w3 - .3, .95), DR, .03); m.cbox((xs - .425, cy, (zs + ztop) / 2 + .4), (.03, 2 * w3 - .6, .68), CO, .01)
    for _ in range(int(half * 5)):  # runs below the string course and coping
        y = (R.random() - .5) * 2 * half * .97; w = .4 + .9 * R.random(); top = zs - .26; free = top - (sp + math.sqrt(max(0, (r + ring) ** 2 - y * y)) if abs(y) < r + ring else z0) - .1
        if free > .4: h = min(free, .8 + 4.5 * R.random() ** 2); col = 1 if R.random() < .6 else (2 if R.random() < .45 else 3); P0 = A((top - z0) / bat - .042, cy + y, top); dn = A(-1 / bat, 0, -1); m.streak(P0, (0, 1, 0), dn, w, h, col, (-1, 0, 0))
        m.streak((xs - .1, cy + y, ztop), (0, 1, 0), (0, 0, -1), w, .5 + .7 * R.random(), 1 if R.random() < .6 else 3, (-1, 0, 0))
    for _ in range(int(half * 3)):
        y = (hw + ring + (half - hw - ring) * R.random()) * (1 if R.random() < .5 else -1); m.streak((-.0, cy + y, .7), (0, 1, 0), (-.03, 0, -1), .8 + R.random(), 1.4, 3, (-1, 0, 0))
    # splayed wing walls with stepped coping, and the drain behind
    ang = math.radians(32); H0 = zs - .6
    for s in (1, -1):
        ox, oy = .1, cy + s * half; dx, dy = -math.cos(ang), s * math.sin(ang); nx, ny = -math.sin(ang), -s * math.cos(ang); st = 5; tops = [H0 - (H0 - 1.4) * (k / (st - 1)) ** .9 for k in range(st)]; sl = wing / st
        f2 = fm(lambda u, v, d: ox + dx * u + nx * (d - (v - z0) / 14), lambda u, v, d: oy + dy * u + ny * (d - (v - z0) / 14), lambda u, v, d: v)
        for k in range(st):
            q, bk = ashlar(z0, tops[k], lambda a, b: [(k * sl if k else -1.1, (k + 1) * sl)], .43, .8); wall(m, q, bk, f2, nu=5, nv=4, bulge=.045, rough=.024)
            for g in range(2): u = (k + (g + .5) / 2) * sl; c = f2(A(u), A(tops[k] + .1), A(-.22))[0]; m.cbox(c, (sl / 2 - .012, .75, .22), DR, .045, np.c_[A(dx, dy, 0), A(-dy, dx, 0), A(0, 0, 1)])
            if k: u = k * sl; c = f2(A(u), A((tops[k] + tops[k - 1]) / 2), A(-.25))[0]; m.cbox(c, (.32, .6, tops[k - 1] - tops[k]), DR, .03, np.c_[A(dx, dy, 0), A(-dy, dx, 0), A(0, 0, 1)])
        for z in (1.2, 3.4):
            for u in np.arange(1.2, wing * .6, 2.): p, e = f2(A(u), A(z), A(-.1))[0], f2(A(u), A(z - .03), A(.13))[0]; m.tube([p, e], .055, CI, 10)
        tufts(m, [f2(A(u), A(tops[min(st - 1, int(u / sl))] + .18), A(-.2 - .3 * R.random()))[0] for u in R.random(16) * wing], h=.35)
    tufts(m, [(xs + .7 + .3 * R.random(), cy + (R.random() - .5) * 2 * half, ztop + .15) for _ in range(34)], h=.45); tufts(m, [(xs - .28, cy + (R.random() - .5) * 2 * half, zs + .2) for _ in range(12)], h=.22, n=6)
    # floor apron inside the barrel
    m.cbox((barrel / 2, cy, -.72), (barrel + .3, 2 * hw, .1), 'T_gravel__floor', 0.)
    return m.build(name)

def portal_concrete():
    reseed(230); m = MB(); f = bore(CY, HW, SP); fo = bore(CY, HW + .6, SP); n = 80; v = np.linspace(0, f.L, n); vo = np.where(v < f.w, v, np.where(v > f.w + f.al, fo.L - (f.L - v), fo.w + (v - f.w) * (HW + .6) / HW)); I = f(v * 0, v, v * 0); O = fo(v * 0, vo, v * 0)
    xf = lambda z: -3.4 + .27 * np.clip(z + .75, 0, 99); C = CO; c = .05; tw = lambda P, x: np.c_[x, P[:, 1:]]
    mid = lambda t: I * (1 - t) + O * t; rows = [tw(I, np.full(n, 1.5)), tw(I, np.full(n, .3)), tw(I, xf(I[:, 2]) * .5), tw(I, xf(I[:, 2]) + c), tw(mid(.08), xf(I[:, 2])), tw(mid(.92), xf(I[:, 2])), tw(O, xf(I[:, 2]) + c), tw(O, xf(I[:, 2]) * .5), tw(O, np.full(n, .02))]; m.grid(np.stack(rows), C, flip=True)
    # formwork ring joints on the collar
    for t in (.33, .66):
        e = np.stack([tw(O + (O - I) * k, xf(I[:, 2]) * t + dx) for k, dx in ((-.01, -.03), (.018, -.02), (.018, .02), (-.01, .03))]); m.grid(e, CW, flip=True)
    # headwall ruled between collar and rectangle
    W, H = 9.6, 11.2; y = O[:, 1] - CY; z = O[:, 2]; tt = np.arctan2(z - 3., y); rx = W / np.maximum(np.abs(np.cos(tt)), 1e-6); rz = np.where(np.sin(tt) > 0, (H - 3.) / np.maximum(np.sin(tt), 1e-6), 1e9); rad = np.minimum(rx, rz); E = np.stack([y * 0, CY + np.cos(tt) * rad, np.maximum(3 + np.sin(tt) * rad, -.75)], -1); low = z < 3.; E[low] = np.stack([y[low] * 0, CY + np.sign(y[low]) * W, z[low]], -1)
    m.grid(np.stack([O * A(0, 1, 1) + (E - O * A(0, 1, 1)) * t for t in np.linspace(0, 1, 7)]), C, flip=True)
    for a, b in ((-W, -8.6), (8.6, W)): m.cbox((-.12, CY + (a + b) / 2, 5.2), (.5, b - a, 11.9), C, .04)
    for z in np.arange(.45, 11, 1.2):
        half = HW + .6 if z < SP else math.sqrt(max(0, (HW + .6) ** 2 - (z - SP) ** 2)); 
        for s in (1, -1):
            if 8.6 - half > .1: m.cbox((-.0, CY + s * (half + 8.6) / 2, z), (.012, 8.6 - half, .014), 'T_concrete__dark', .002)
            for yy in np.arange(half + .6, 8.5, 1.2): m.cyl((.01, CY + s * yy, z + .6), (-.006, CY + s * yy, z + .6), .032, 'T_concrete__dark', 10, ch=.002)
    # cap beam, parapet rail, catch drain, chute
    m.cbox((.15, CY, H + .2), (.9, 2 * W + .5, .45), C, .04); m.cbox((1.2, CY, H - .1), (1.0, 2 * W, .12), C, .02); m.cbox((1.75, CY, H + .15), (.12, 2 * W, .5), C, .02)
    for yy in np.linspace(-W + .1, W - .1, 13): m.cyl((-.05, CY + yy, H + .42), (-.05, CY + yy, H + 1.5), .028, 'T_painted_metal__rail_yellow', 8, ch=.004); m.cbox((-.05, CY + yy, H + .43), (.14, .14, .014), G2, .003)
    for h in (1.48, 1.12, .76): m.tube([(-.05, CY + q, H + h) for q in np.linspace(-W + .1, W - .1, 13)], .024, 'T_painted_metal__rail_yellow', 8)
    # RCC wing walls: panelled, sloping top
    P0s, ds, ns = {}, {}, {}
    for s in (1, -1):
        ang = math.radians(24); ox, oy = -.05, CY + s * W; d = A(-math.cos(ang), s * math.sin(ang), 0); nn = A(-math.sin(ang), -s * math.cos(ang), 0); L = 10.; tz = lambda u: 10.4 - u * .86; P0s[s], ds[s], ns[s] = A(ox, oy, 0), d, nn
        for k in range(5):
            u0, u1 = k * 2 + .012, (k + 1) * 2 - .012; g = [(u0, -.75), (u1, -.75), (u1, tz(u1)), (u0, tz(u0))]; P0 = A(ox, oy, 0); m.plate(chamf(g, .03), P0 - nn * .2, d, (0, 0, 1), .45, C)
            a, b = P0 + d * u0 + A(0, 0, tz(u0) + .06) - nn * .2, P0 + d * u1 + A(0, 0, tz(u1) + .06) - nn * .2; m.pbox(a, b, .62, .16, CW, (0, 0, 1), .02)
            for z in np.arange(.9, tz(u1) - .5, 2.): p = P0 + d * (u0 + 1) + A(0, 0, z); m.tube([p - nn * .1, p + nn * .1 - A(0, 0, .02)], .05, G2, 10)
            for z in np.arange(.45, tz(u1) - .1, 1.2): p = P0 + d * (u0 + u1) / 2 + A(0, 0, z) + nn * .027; m.cbox(p, (1.94, .006, .014), 'T_concrete__dark', .001, np.c_[d, np.cross(A(0, 0, 1), d), A(0, 0, 1)])
    for _ in range(46):
        y = (R.random() - .5) * 2 * W * .97; h = .8 + 3.5 * R.random() ** 2; top = H - .03; lim = SP + math.sqrt(max(0, (HW + .6) ** 2 - y * y)) if abs(y) < HW + .6 else -.7; h = min(h, top - lim - .1)
        if h > .4: m.streak((-.012 if abs(y) < 8.6 else -.385, CY + y, top), (0, 1, 0), (0, 0, -1), .35 + .9 * R.random(), h, 1 if R.random() < .75 else 2, (-1, 0, 0))
    for _ in range(34):  # over the collar crown
        t = .5 + (R.random() - .5) * .75; w = .02 + .03 * R.random(); i0 = np.linspace(t - w, t + w, 5) * (n - 1); q = np.stack([np.array([np.interp(i0, np.arange(n), (O + (O - I) * .025)[:, c]) for c in range(3)]).T]).repeat(4, 0); q[..., 0] = np.linspace(0.0, 1, 4)[:, None] * xf(q[0, :, 2]) * .96 - .03; m.decal(np.swapaxes(q, 0, 1), 1 if R.random() < .7 else 3, flip=True)
    for s in (1, -1):
        for _ in range(26): u = R.random() * 9.6 + .2; p = P0s[s] + ds[s] * u + A(0, 0, tz(u) - .03) + ns[s] * .032; m.streak(p, ds[s], (0, 0, -1), .4 + .8 * R.random(), min(tz(u) - .2, .7 + 3 * R.random() ** 2), 1 if R.random() < .7 else 2, ns[s])
    # sign board, portal lamps, cables in conduit
    m.cbox((-.08, CY, 10.35), (.06, 2.8, .8), 'T_painted_metal__rail_yellow', .01); m.cbox((-.115, CY, 10.35), (.01, 2.66, .66), 'T_painted_metal__black', .004); m.cbox((-.121, CY, 10.35), (.01, 2.6, .6), 'T_painted_metal__rail_yellow', .004)
    for s in (1, -1): q = A(-.25, CY + s * 7.2, 7.4); m.tube([q + A(.25, 0, 0), q, q + A(-.5, 0, .2)], .03, G2, 8); m.cbox(q + A(-.62, 0, .2), (.36, .26, .1), G2, .02); m.cbox(q + A(-.62, 0, .14), (.28, .2, .03), 'EMIT_portal', .008); m.tube([(-.04, CY + s * 7.2, z) for z in (-.7, 3, 7.3)], .025, CI, 8)
    m.cbox((-.6, CY, -.72), (4.6, 2 * HW, .1), 'T_gravel__floor', 0.)
    return m.build('portal_concrete')

def gallery():
    """RCC rockfall shelter: back wall on +Y, columns on the valley side every 4 m, sloped roof under debris"""
    reseed(231); m = MB(); L = 12.; yb, yv = 2.95, -8.75; C = CO; zb = lambda y: 7.75 + (y - yv) / (yb - yv) * .55
    # back wall panels
    for k in range(3): m.plate(chamf([(k * 4 + .012, -.75), (k * 4 + 3.988, -.75), (k * 4 + 3.988, 8.2), (k * 4 + .012, 8.2)], .03), (0, yb + .25, 0), (1, 0, 0), (0, 0, 1), .5, C)
    for z in (.6, 1.8, 3., 4.2, 5.4, 6.6): m.cbox((6, yb - .001, z), (12, .008, .014), 'T_concrete__dark', .001); [m.cyl((x, yb + .01, z + .6), (x, yb - .006, z + .6), .03, 'T_concrete__dark', 10, ch=.002) for x in np.arange(.6, 12, 1.2)]
    for x in np.arange(1, 12, 2.): m.tube([(x, yb + .1, 1.1), (x, yb - .12, 1.07)], .05, G2, 10)
    # roof slab
    sec = [(yv - .9, zb(yv) - .05), (yv - .9, zb(yv) + .75), (yv - .55, zb(yv) + .75), (yv - .5, zb(yv) + .45), (yb + .9, zb(yb) + .5), (yb + .9, zb(yb)), (yb, zb(yb)), (yv, zb(yv))]; m.sweep(chamf(sec, .03), (0.004, 0, 0), (L - .004, 0, 0), (0, 0, 1), C, 24)
    for x in (2., 6., 10.):
        # column with haunched capital, base, chamfers, and the cross beam
        m.cbox((x, yv + .1, 3.2), (.75, .75, 8.0), C, .06); m.cbox((x, yv + .1, -.55), (1.15, 1.15, .5), CW, .05); m.plate(chamf([(-.38, 0), (.38, 0), (1., .95), (-1., .95)], .03), (x, yv + .1, 6.25), (1, 0, 0), (0, 0, 1), .7, C)
        sec2 = [(yv - .1, zb(yv) - .02), (yb + .05, zb(yb) - .02), (yb + .05, zb(yb) - 1.5), (yb - 1.1, zb(yb) - .85), (yv + 1.6, zb(yv) - .75), (yv + .3, zb(yv) - 1.25), (yv - .1, zb(yv) - 1.25)]; m.plate(chamf(sec2, .03), (x, 0, 0), (0, 1, 0), (0, 0, 1), .55, C)
        for z in np.arange(.2, 2.2, .4): m.plate(chamf([(-.381, -.381), (.381, -.381), (.381, .381), (-.381, .381)], .062), (x, yv + .1, z + .2), (1, 0, 0), (0, 1, 0), .4, 'T_painted_metal__black' if int(z / .4 + .5) % 2 else 'T_painted_metal__rail_yellow')
    m.cbox((6, yv + .1, zb(yv) - .45), (L, .5, .9), C, .03); m.cbox((6, yv + .1, .35), (L, .28, .22), C, .02); m.cbox((6, yv + .1, -.55), (L, .4, .45), CW, .02)
    for x in np.arange(.5, 12, 1.): m.cyl((x, yv + .1, -.3), (x, yv + .1, 1.1), .025, G2, 8, ch=.003) if min(abs(x - c) for c in (2, 6, 10)) > .4 else None
    for h in (1.1, .75): m.tube([(x, yv + .1, h) for x in np.linspace(0, L, 13)], .022, G2, 8)
    # debris cushion and boulders on the roof
    X, Y = np.meshgrid(np.linspace(0, L, 60), np.linspace(yv - .4, yb + .9, 50), indexing='ij'); th = X / 12 * 2 * np.pi; N = fbm(np.stack([np.cos(th) * 1.9 + 3, np.sin(th) * 1.9 + 7, Y * .5], -1), 4); t = np.clip((Y - yv) / (yb - yv), 0, 1); Z = zb(Y) + .42 + np.clip(t * 1.5 + N * .8 - .25, 0, 3) * np.clip((Y - yv + .2) / 1.5, 0, 1); m.grid(np.stack([X, Y, Z], -1), 'T_soil_red__spill')
    for i in range(46): x, tt = R.random() * 11 + .5, R.random() ** .6; y = yv + .4 + tt * (yb - yv); s = .12 + .5 * R.random() ** 3; rock(m, (x, y, zb(y) + .5 + tt * 1.2 + s * .2), (s, s * .8, s * .65), RK[int(R.random() * 3)], n=6)
    tufts(m, [(R.random() * 12, yv + 2 + R.random() * (yb - yv - 2), 8.9 + R.random() * .9) for _ in range(46)], h=.5)
    for _ in range(44): m.streak((.6 + 10.8 * R.random(), yb - .012, 8.1 - 1.2 * R.random()), (1, 0, 0), (0, 0, -1), .3 + 1. * R.random(), 1.2 + 4.5 * R.random() ** 1.5, 1 if R.random() < .62 else 2, (0, -1, 0))
    for _ in range(24): m.streak((.4 + 11.2 * R.random(), yv - .912, zb(yv) + .74), (1, 0, 0), (0, 0, -1), .3 + .8 * R.random(), .7, 1, (0, -1, 0)); m.streak((.6 + 10.8 * R.random(), yb - .012, .5), (1, 0, 0), (0, 0, -1), 1.2, 1.2, 3, (0, -1, 0))
    for x in (2., 6., 10.):
        for sg in (1, -1): m.streak((x, yv + .1 + sg * .388, 6.2), (1, 0, 0), (0, 0, -1), .6, 3.5, 1, (0, sg, 0)); m.streak((x + sg * .388, yv + .1, 6.0), (0, 1, 0), (0, 0, -1), .6, 3.2, 1, (sg, 0, 0))
    # drip pipes, lamps, cables on the wall
    for x in (4., 8.): m.tube([(x, yv - .75, zb(yv) + .4), (x, yv - 1.05, zb(yv) + .3), (x, yv - 1.1, zb(yv) - .1)], .05, CI, 10)
    for x in (3., 9.): lamp_fix(m, (x, yb - .01, 3.6), (0, -1, 0)); LAMPS.append(A(x, yb - .25, 3.6))
    m.tube([(x, yb - .03, 3.75) for x in np.linspace(0, L, 7)], .013, CI, 6)
    for z, r in ((2.4, .03), (2.55, .022), (2.7, .026)): t = np.linspace(0, L, 49); m.tube(np.stack([t, np.full_like(t, yb - .12), z - .03 * (1 - np.cos(t / 1.5 * 2 * np.pi)) / 2], -1), r, 'T_rubber__cable', 7)
    for x in np.arange(0.0, 12, 1.5): m.pbox((x + .001, yb, 2.36), (x + .001, yb - .2, 2.37), .05, .01, G2, c=.002)
    X, Y = np.meshgrid(np.linspace(0, L, 41), np.linspace(yv + .3, yb, 36), indexing='ij'); m.grid(np.stack([X, Y, -.62 + .035 * fbm(np.stack([X * 2, Y * 2, 0 * X], -1), 3)], -1), 'T_gravel__floor')
    for i in range(20): m.cbox((L * (i + .5) / 20, yb - .42, -.5), (L / 20 - .014, .8, .09), C, .008)
    return m.build('gallery_12')

def facets(u, v, su, sv, seed, off, tilt, band=.11):
    """fractured rock: warped Voronoi blocks, each a tilted plane, blended across a narrow arris. -> (relief, joint distance, block random)"""
    T = np.random.default_rng(seed).random((61, 61, 6)); u = u + .34 * vnoise(np.stack([u * .7, v * .7, 0 * u + seed], -1)); v = v + .3 * vnoise(np.stack([u * .6 + 9, v * .6, 0 * u + seed], -1)); a, b = u / su, v / sv; ia, ib = np.floor(a).astype(int), np.floor(b).astype(int); d1 = np.full(u.shape, 9.); d2 = d1.copy(); h1 = 0 * d1; h2 = 0 * d1; q1 = 0 * d1
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            ca, cb = ia + da, ib + db; t = T[ca % 61, cb % 61]; x, y = a - ca - .5 - (t[..., 0] - .5) * .85, b - cb - .5 - (t[..., 1] - .5) * .85; d = np.hypot(x, y); h = (t[..., 2] - .5) * off + tilt * ((t[..., 3] - .5) * x * su + (t[..., 4] - .35) * y * sv); n = d < d1; m = (~n) & (d < d2)
            d2 = np.where(n, d1, np.where(m, d, d2)); h2 = np.where(n, h1, np.where(m, h, h2)); q1 = np.where(n, t[..., 5], q1); d1, h1 = np.where(n, d, d1), np.where(n, h, h1)
    e = (d2 - d1) * min(su, sv) * .6; w = np.clip(e / band, 0, 1); w = .5 + .5 * w * w * (3 - 2 * w); return h1 * w + h2 * (1 - w), e, q1

def rock_face(m, L, H, seed, benches, slope=.16, drill=True, chute=None, mats_=RK + ['T_rock_basalt__wet', 'T_rock_basalt__moss'], dense=.105, dtop=True):
    dense *= (1, 1.9, 3.6)[LOD]; drill = drill and LOD < 2
    dr = np.arange(.45, L - .3, .62) + (np.random.default_rng(seed).random(int(np.ceil((L - .75) / .62))) - .5) * .08; xs = np.linspace(0, L, int(L / dense) + 1)
    if drill: xs = np.unique(np.r_[xs[np.min(np.abs(xs[:, None] - dr[None]), 1) > .075], (dr[:, None] + A(-.06, -.035, 0, .035, .06)).ravel()])
    # profile path with benches: list of (y, z)
    pts = [(0, -.9)]; y = 0; z = -.9
    for bz, bw in benches: y += (bz - z) * slope; z = bz; pts.append((y, z)); y += bw; z += .12; pts.append((y, z))
    y += (H - z) * slope; pts.append((y, H)); pts = np.array(pts); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; n = int(s[-1] / dense) + 1; ss = np.linspace(0, s[-1], n); py, pz = np.interp(ss, s, pts[:, 0]), np.interp(ss, s, pts[:, 1]); kk = np.ones(5) / 5; py[2:-2] = np.convolve(py, kk, 'valid'); pz[2:-2] = np.convolve(pz, kk, 'valid')
    ty, tz = np.gradient(py), np.gradient(pz); l = np.hypot(ty, tz); ny, nz = -tz / l, ty / l
    X, S = np.meshgrid(xs, ss, indexing='ij'); Z = np.broadcast_to(pz, X.shape); w = np.clip(X / .8, 0, 1) * np.clip((L - X) / .8, 0, 1); w = w * w * (3 - 2 * w); steep = np.broadcast_to(np.clip(tz / l, 0, 1) ** 2, X.shape)
    big = fbm(np.stack([X * .22 + seed * 7, S * .22, 0 * X + seed], -1), 3); f1, e1, q = facets(X + seed * 31, S, 1.5, 1.15, seed, .55, .75); f2, e2, _ = facets(X + seed * 17, S, .5, .38, seed + 9, .13, .5, .07)
    strata = .10 * np.abs(((S * .62 + .35 * vnoise(np.stack([X * .25, S * .1, 0 * X + seed], -1))) % 1) - .5) * 2
    D = .5 * big + f1 + f2 + strata - .07 * np.exp(-(e1 / .035) ** 2) - .02 * np.exp(-(e2 / .025) ** 2) + .075 * fbm(np.stack([X * 2.7, S * 2.7, 0 * X + seed + 3], -1), 5, .6)
    if drill:
        on = (vnoise(np.stack([X * .3 + seed * 3, S * .12, 0 * X + 2], -1)) > .05) & (steep > .5); dd = np.min(np.abs(X[..., None] - dr), -1); flat = np.exp(-(np.maximum(dd - .02, 0) / .22) ** 2) * on; D = D * (1 - .35 * on) + .0 * flat - on * np.sqrt(np.clip(.055 ** 2 - dd ** 2, 0, 1)) * 1.3
    if chute: c0, cw, cd = chute; g = np.exp(-(((X - c0 - .5 * np.sin(S * .5)) / cw) ** 2)); D = D - cd * g * (.6 + .4 * np.clip(S / s[-1], 0, 1))
    edge = .1 * fbm(np.stack([0 * X + 4.2, S * .8, 0 * X + 1], -1), 3); D = D * w + edge * (1 - w); D = D * np.clip(.35 + steep, .35, 1)
    P = np.stack([X, py + ny * D, pz + nz * D], -1); a, b = P.shape[:2]; k = np.arange(a * b).reshape(a, b); Q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1); wet = fbm(np.stack([X * .5 + seed, S * .1, 0 * X + 6], -1), 3)[:-1, :-1]; mid = np.where(wet > .16, 3, np.where((wet < -.3) & (steep[:-1, :-1] < .9), 4, (q[:-1, :-1] * 3).astype(int)))
    m.add(P, None, None, mats_[0]); m.n -= a * b; base = m.n; ids = np.array([m.mi(x) for x in mats_]); fl = np.c_[Q.reshape(-1, 4) + base, ids[np.clip(mid, 0, len(mats_) - 1)].ravel()]; m.q.append(fl); m.n += a * b
    f = lambda x, sn: (x, float(np.interp(sn, ss, py)), float(np.interp(sn, ss, pz)))
    if dtop:  # soil lip and grass on the crest
        U, V = np.meshgrid(np.linspace(0, L, 50), np.linspace(0, 1, 9), indexing='ij'); wv = np.sin(np.pi * np.clip(U / L, 0, 1)); N = fbm(np.stack([U * .6 + seed, V * 2, 0 * U], -1), 3) * wv; yt = np.interp(U, xs, P[:, -1, 1]); zt_ = np.interp(U, xs, P[:, -1, 2]); m.grid(np.stack([U, (yt - .1) * (1 - V) + V * (py[-1] + 2.6) + .1 * N * (1 - V), (zt_ - H) * (1 - V) + H - .16 + np.sin(np.clip(V * 4, 0, 1.57)) * .4 + V * .5 + .18 * N], -1), 'T_soil_red__spill')
        tufts(m, [(q_, float(np.interp(q_, xs, P[:, -1, 1])) + .1 + 1.9 * R.random() ** 1.6, H + .22) for q_ in R.random(90) * L], h=.55, n=10)
    return f, s, xs, P, ss

def cut_piece(name, seed, benches, H, bolts=False, mesh_=False):
    reseed(240 + seed); m = MB(); L = 14.; f, s, xs, P, ss = rock_face(m, L, H, seed, benches)
    pick = lambda x, sn: P[int(np.argmin(np.abs(xs - x))), int(np.argmin(np.abs(ss - sn)))]
    for i, (bz, bw) in enumerate(benches):
        for _ in range(15): x = 1 + R.random() * 12; p = pick(x, s[2 * i + 1] + bw * R.random()); g = .06 + .26 * R.random() ** 2.5; rock(m, p + A(0, 0, g * .3), (g, g * .8, g * .65), RK[int(R.random() * 3)], n=6)
        tufts(m, [pick(R.random() * L, s[2 * i + 1] + bw * R.random()) for _ in range(26)], h=.4)
    for _ in range(44): g = .05 + .38 * R.random() ** 3; rock(m, (R.random() * 13.4 + .3, -.15 - .9 * R.random() ** 1.5 - g * .4, -.72 + g * .3), (g, g * .8, g * .65), RK[int(R.random() * 3)], n=6)
    if bolts:
        for r_, sn in enumerate((1.9, 3.6, 5.4)):
            for x in np.arange(1.3 + (r_ % 2) * 1., 13, 2.):
                p = pick(x, sn) + A(0, -.03, 0); m.cbox(p, (.2, .025, .2), G2, .004); m.cyl(p, p + A(0, -.035, 0), .028, RG, 6, ch=.004); m.cyl(p + A(0, -.03, 0), p + A(0, -.14, .0), .013, RG, 8, ch=.002)
    for x in (0., L): pass
    return m.build(name, deg=33)

def fall_tex():
    im = bpy.data.images.new('fall_water', 256, 512, alpha=True); y, x = np.mgrid[0:512, 0:256] / 256.; th = x * 2 * np.pi; n = fbm(np.stack([np.cos(th) * 5, np.sin(th) * 5, y * 1.1], -1), 5, .6); n2 = fbm(np.stack([np.cos(th) * 14 + 9, np.sin(th) * 14, y * 2.4], -1), 3); a = np.clip(.45 + n * 1.3 + n2 * .5, 0, 1) ** 1.3 * np.clip(np.sin(np.pi * x) * 1.7, 0, 1); c = np.stack([.82 + .1 * n2, .88 + .08 * n2, .92 + .06 * n2, a], -1); im.pixels.foreach_set(np.clip(c, 0, 1).astype(np.float32).ravel()); im.pack(); mm = kit.mat('WATER_fall', (.9, .95, 1), .12, alpha=.99); nt = mm.node_tree; b = next(k for k in nt.nodes if k.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); return mm

def waterfall():
    reseed(280); m = MB(); L, H = 12., 15.; f, s, xs, P, ss = rock_face(m, L, H, 41, [(3.2, .9), (8.4, 1.3)], slope=.1, drill=False, chute=(6., 1.25, 1.1), dense=.11)
    pick = lambda x, sn: P[int(np.argmin(np.abs(xs - x))), int(np.argmin(np.abs(ss - sn)))]
    for _ in range(70): g = .1 + .75 * R.random() ** 2.6; a = R.random() * math.pi; r = 1.2 + 1.9 * R.random(); rock(m, (6 + math.cos(a) * r * 1.5, -.3 - math.sin(a) * r, -.75 + g * .3), (g, g * .85, g * .7), RK[int(R.random() * 3)], n=8)
    tufts(m, [pick(R.random() * L, sn + R.random()) for sn in (4., 9.8) for _ in range(30)], h=.5); o = m.build('waterfall_rock', deg=33)
    # water sheets follow the chute a few centimetres off the rock; separate node so the runtime can scroll its texture
    mm = fall_tex(); V, F, UV = [], [], []
    for c0, w0, off in ((6., .75, .1), (5.8, .4, .17), (6.3, .3, .2)):
        sn = np.linspace(.3, ss[-1] - .05, 90); b = len(V)
        for i, q in enumerate(sn):
            cx = c0 + .5 * math.sin(q * .5); wd = w0 * (1.25 - .55 * q / ss[-1])
            for k in (-1, -.33, .33, 1):
                p = pick(cx + k * wd * .5, q); ahead = [pick(cx + k * wd * .5, min(q + dq, ss[-1]))[1] for dq in (0, .3, .6)]; V.append((cx + k * wd * .5, min(ahead) - off, p[2] + .05)); UV.append(((k + 1) / 2, q / 4.))
        for i in range(89):
            for k in range(3): a = b + i * 4 + k; F.append((a, a + 1, a + 5, a + 4))
    w = obj('waterfall_water', V, F, mm, True); uv = w.data.uv_layers.new(name='UVMap'); vi = [l.vertex_index for l in w.data.loops]; uv.data.foreach_set('uv', np.array(UV)[vi].astype(np.float32).ravel()); return o, w

def stain(o, tile=True, amt=.75, zmin=-.2):
    """water streaks, lime and soot multiplied into the baked light: dark runs under the springing, soot over the tracks"""
    me = o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); a = me.color_attributes[kit.BAKE_ATTR]; C = np.empty(len(V) * 4, np.float32); a.data.foreach_get('color', C); C = C.reshape(-1, 4)
    th = V[:, 0] / 12 * 2 * np.pi; sd = np.sign(V[:, 1] - CY); n = fbm(np.stack([np.cos(th) * 5.5 + sd * 9 + 20, np.sin(th) * 5.5 + 20, V[:, 2] * .16 + 4], -1), 4, .6); n2 = fbm(np.stack([np.cos(th) * 1.3 + 4, np.sin(th) * 1.3 + 8 + sd * 3, V[:, 2] * .3], -1), 3)
    run = np.clip((n - .02) * 5, 0, 1) * np.clip((n2 + .35) * 1.6, 0, 1); lime = np.clip((-n - .22) * 6, 0, 1) * np.clip((n2 + .1) * 2, 0, 1) * (V[:, 2] < 6.5); soot = np.exp(-((np.abs(V[:, 1] - CY) - 2.65) / 1.2) ** 2) * np.clip((V[:, 2] - 5.5) / 2, 0, 1); foot = np.clip(1 - (V[:, 2] + .75) / 1.1, 0, 1)
    onwall = (np.abs(V[:, 1] - CY) > HW - .3) | (V[:, 2] > SP); k = np.where(onwall, (1 - amt * run) * (1 + .5 * lime) * (1 - .55 * soot) * (1 - .4 * foot), 1.); C[:, :3] *= np.sqrt(np.clip(k, .06, 2))[:, None]; C[:, 3] *= np.clip(k, .3, 1.2); a.data.foreach_set('color', np.clip(C, 0, 1).ravel()); me.update()

ALL = ['lining', 'pdouble', 'psingle', 'pconcrete', 'gallery', 'cuts', 'fall']
if __name__ == '__main__':
    import time; reset(11); only = [a for a in sys.argv[1:] if a in ALL] or ALL; prev = '--prev' in sys.argv; O = {}; t = time.time(); dec = {}
    if 'lining' in only: LAMPS.clear(); O['lining_12'] = lining(); dec['lining_12'] = [p.copy() for p in LAMPS]
    if 'pdouble' in only: O['portal_masonry_double'] = portal('portal_masonry_double', CY, HW, SP, 9.6, 10.3, 11.7, .9)
    if 'psingle' in only: O['portal_masonry_single'] = portal('portal_masonry_single', 0., 2.75, 4.6, 5.9, 8.9, 10.1, .7, wing=6.5)
    if 'pconcrete' in only: O['portal_concrete'] = portal_concrete()
    if 'gallery' in only: LAMPS.clear(); O['gallery_12'] = gallery(); dec['gallery_12'] = [p.copy() for p in LAMPS]
    if 'cuts' in only: O['rock_cut_a'] = cut_piece('rock_cut_a', 5, [(4.4, .9)], 9.5); O['rock_cut_b'] = cut_piece('rock_cut_b', 12, [(3.2, .55), (7.2, 1.1)], 12., bolts=True); O['rock_cut_c'] = cut_piece('rock_cut_c', 23, [(6., 1.3)], 8.2)
    if 'fall' in only: O['waterfall_rock'], O['waterfall_water'] = waterfall()
    for k, o in O.items(): print(k, tris([o]), flush=True)
    print(f'built {time.time()-t:.0f}s', flush=True)
    if prev:
        VW = dict(lining_12=[((-.3, -1.2, 1.9), (9, 1.5, 1.7), 20)], portal_masonry_double=[((-22, 6, 3), (0, -2.65, 4.8), 28), ((-6, 1.5, 2), (0, 5, 5), 30)], portal_masonry_single=[((-15, 5, 3), (0, 0, 4.6), 28)], portal_concrete=[((-22, 7, 4), (0, -2.65, 4.8), 28)], gallery_12=[((-3, -20, 4), (7, -2, 4), 28)], rock_cut_a=[((3, -9, 2), (7, 1, 4), 26), ((5, -3, 2), (7, .5, 2.2), 30)], rock_cut_b=[((4, -10, 2), (7, 1, 5), 26)], rock_cut_c=[((3, -9, 2), (7, 1, 4), 26)], waterfall_rock=[((3, -14, 3), (6, 1, 6.5), 28)])
        for k in VW:
            if k not in O: continue
            solo(k, *(['waterfall_water'] if 'fall' in k else [])); g = box('gg', (300, 300, .1), (0, 0, -.85), kit.mat('gg', '#8d7c5c', 1)); ls = []
            if k == 'lining_12':
                g.hide_render = True
                for p in dec[k]: ls.append(lamp('POINT', p, 60, (1, .9, .75), .12))
            for i, (e, a, l) in enumerate(VW[k]): preview(f'lmt_{k}_{i}', e, a, env='night' if ls else 'day', lens=l, samples=20, res=(960, 600), sun=(50, 0, -60 if 'portal' in k else 25))
            bpy.data.objects.remove(g); [bpy.data.objects.remove(q) for q in ls]
        sys.exit()
    META = dict(lining_12=dict(length=12., lines=2), portal_masonry_double=dict(barrel=1.5, lines=2, height=12.6), portal_masonry_single=dict(barrel=1.5, lines=1, height=11.), portal_concrete=dict(barrel=1.5, lines=2, collar=3.4, height=11.8), gallery_12=dict(length=12., lines=2), rock_cut_a=dict(length=14., height=9.5), rock_cut_b=dict(length=14., height=12.), rock_cut_c=dict(length=14., height=8.2), waterfall_rock=dict(length=12., height=15.))
    black = kit.mat('blk', (.0, .0, .0), 1); W = (1, .88, .70)
    for k, o in list(O.items()):
        if k == 'waterfall_water': continue
        t = time.time(); helpers = []; ls = []
        for a, b in META.get(k, {}).items(): o[a] = b
        if k == 'lining_12':
            mouth = dup(o, name='lining_mouth', linked=False); mouth.data.name = 'lining_mouth'; O['lining_mouth'] = mouth; mouth['length'] = 12.
            for nm, x in (('d1', -12), ('d2', 12), ('d3', 24)): h = dup(o, at=(x, 0, 0), name=nm, linked=False); helpers.append(h)
            helpers += [box('c1', (.2, 40, 40), (-12.4, 0, 0), black), box('c2', (.2, 40, 40), (36.4, 0, 0), black), box('c3', (100, 40, .1), (0, 0, -1.2), black), box('c4', (100, .1, 40), (12, CY + HW + 1.1, 0), black), box('c5', (100, .1, 40), (12, CY - HW - 1.1, 0), black)]
            for d in (-12, 0, 12, 24):
                for p in dec[k]: ls.append(lamp('POINT', p + A(d, 0, 0), 26, W, .15))
            bake_one(o, helpers, samples=24, lamps=True, lamp_gain=22., smooth_iters=3); print('lining lamp stats', flush=True)
            C = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes[kit.BAKE_ATTR].data.foreach_get('color', C); C = C.reshape(-1, 4); print('irr pct', np.percentile(C[:, 0] ** 2 * 4, [5, 25, 50, 75, 95]), 'sky', np.percentile(C[:, 3], [5, 50, 95])); helpers[0].hide_render = True; helpers[3].hide_render = True
            for q in [q for q in ls if q.location.x < 0]: ls.remove(q); bpy.data.objects.remove(q)
            bake_one(mouth, [helpers[1], helpers[2], *helpers[4:]], samples=24, lamps=True, lamp_gain=22., smooth_iters=3); stain(o); stain(mouth)
        elif k == 'gallery_12':
            for d in (-12, 12): helpers.append(dup(o, at=(d, 0, 0), name=f'g{d}', linked=False))
            for d in (-12, 0, 12):
                for p in dec[k]: ls.append(lamp('POINT', p + A(d, 0, 0), 26, W, .15))
            bake_one(o, helpers, samples=24, lamps=True, ground=-1., lamp_gain=22.); 
        else:
            back = box('bk', (.3, 60, 40), (1.75, 0, 5), black) if 'portal' in k else None
            if back: helpers = [back]
            if k == 'portal_concrete': ls = [lamp('SPOT', (-.87, CY + s * 7.2, 7.3), 220, W, .1, spot=2.4) for s in (1, -1)]
            bake_one(o, helpers, samples=24, lamps=bool(ls), ground=-.95, lamp_gain=6.)
        for h in helpers: bpy.data.objects.remove(h)
        for q in ls: bpy.data.objects.remove(q)
        print('baked', k, f'{time.time()-t:.0f}s', flush=True)
    set_tints(); export(('lm_tunnels' if set(only) == set(ALL) else 'lm_tunnels_wip') + ('' if not LOD else f'_l{LOD}'), wrap(list(O.values())))
