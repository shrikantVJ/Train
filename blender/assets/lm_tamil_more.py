"""Rockfort, village temple, church and mosque for lm_tamil. X is the lm_tamil module (tpl, gopuram, figc, L). Owner: lm_tamil. Forms are artistic interpretation."""
from lm_tamil_geo import *
FLOOD = {}
# ---------- helpers ----------
def noise3(p, f, seed=0, oct=4, zs=1.):
    r = np.random.RandomState(seed); g = r.rand(32, 32, 32); q = np.asarray(p, float) * f * np.array([1, 1, zs]); out = 0; a = 1; t = 0
    for o in range(oct):
        i = np.floor(q).astype(int); w = q - i; w = w * w * (3 - 2 * w); x, y, z = i[..., 0], i[..., 1], i[..., 2]; G = lambda a, b, c: g[(x + a) % 32, (y + b) % 32, (z + c) % 32]
        L = lambda u, v, k: u + (v - u) * k; v = L(L(L(G(0, 0, 0), G(1, 0, 0), w[..., 0]), L(G(0, 1, 0), G(1, 1, 0), w[..., 0]), w[..., 1]), L(L(G(0, 0, 1), G(1, 0, 1), w[..., 0]), L(G(0, 1, 1), G(1, 1, 1), w[..., 0]), w[..., 1]), w[..., 2])
        out = out + a * v; t += a; a *= .5; q = q * 2.03 + 7.1
    return out / t
def sub(M, fn, T):
    m = Mesh(); r = fn(m); V = np.concatenate(m.V); M.raw(V @ T[:3, :3].T + T[:3, 3], np.concatenate(m.F), np.concatenate(m.UV), np.concatenate(m.M), np.concatenate(m.S)); return r
def lathe(M, x, y, z, secs, tag, n=16, smooth=True, sq=0., rot=0., sm_v=None):
    a = np.arange(n) / n * 2 * math.pi + rot; ca, sa = np.cos(a), np.sin(a)
    if sq: e = 2 / (1 - sq); k = (np.abs(ca) ** e + np.abs(sa) ** e) ** (-1 / e); ca, sa = ca * k, sa * k
    M.grid([[(x + r * ca[i], y + r * sa[i], z + h) for i in range(n)] for h, r in secs], tag, smooth=smooth, closed=True)
def bar(M, p, q, w, h, tag, up=(0, 0, 1)):
    p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); c = [(-w, 0), (w, 0), (w, h), (-w, h)]
    M.grid([[e + s * a + u * b for a, b in c] for e in (q, p)], tag, smooth=False, closed=True)
    for e, r in ((p, 1), (q, -1)): k = [e + s * a + u * b for a, b in c][::r]; M.grid([[k[0], k[1]], [k[3], k[2]]], tag, smooth=False)
def ogive(w, h, y0, y1, thick, L, spring=.55, n=5, round_=False):
    """pointed (or round) arch surround with a recessed pane, base at z=0, unit metres, facing -Y"""
    p = Part(); n = [n, 3, 1][L]
    def c(k):
        W_, H = w * k, h - w * (1 - k); s = h * spring
        if round_: arc = [(W_ * math.cos(t), s + (H - s) * math.sin(t)) for t in np.linspace(0, math.pi, 2 * n + 1)]
        else: r = [(W_ * math.cos(t) ** .82, s + (H - s) * math.sin(t) ** 1.12) for t in np.linspace(0, math.pi / 2, n + 1)]; arc = r + [(-x, z) for x, z in r[-2::-1]]
        return [(W_, 0)] + arc + [(-W_, 0)]
    o, i = c(1), c(1 - thick); F = lambda q, y: [(x, y, z) for x, z in q]
    p.quad_grid([F(o, y0), F(i, y0)], 'frame', False)
    if L < 2: p.quad_grid([F(o, y1), F(o, y0)], 'frame', True)
    yp = min(y1 - .01, max(-.03, y0 * .3)) if y1 > 0 else y1; p.quad_grid([F(i, y0), F(i, yp)], 'frame', True); p.poly(F(i, yp), 'pane'); return p.fin()
def windows(M, X, a, b, k, z, ts, w, h, frame, pane, out=0., y=(-.14, .10), round_=False, bars=None):
    P = ogive(w, h, y[0], y[1], .24, X.L, round_=round_)
    for t in ts:
        M.put(P, side(a, b, k, t, z, out), dict(frame=frame, pane=pane))
        if bars and X.L == 0:
            for q in (-.34, 0, .34): X._sbox(M, a, b, k, out - .05, t + q * w - .025, t + q * w + .025, 0, .04, z, z + h * .8, bars)
            for q in (.3, .6): X._sbox(M, a, b, k, out - .05, t - w * .76, t + w * .76, 0, .05, z + h * q, z + h * q + .05, bars)
def at(M, cx, cy, fn): return sub(M, fn, TR(cx, cy, 0))
def hall(M, X, a, b, z0, z1, wall='pcream', eave='terracotta', trim='whitew', acc='yellow', stripe=True, win=2.6, parapet=True, figs=True, open_front=False, base='@granite'):
    """Flat-roofed temple hall centred on the origin of M."""
    L = X.L; H = z1 - z0; pl = plan(a, b, [(0, a * .4, .25)] if a > 4 else [], [])
    M.loft(pl, [(.45, z0, base, False), (.45, z0 + H * .10, base, False), (.25, z0 + H * .12, 'S:lotus' if not stripe else 'S:stripe', False), (.10, z0 + H * .24, 'S:stripe' if stripe else wall, False), (.05, z0 + H * .26, wall, False), (0, z0 + H * .80, 'S:kudu', False)] + X.kapota(.75, H * .13, z0 + H * .86, eave)[1:] + ([(.05, z0 + H * .99, wall, False), (.05, z1 + .75, trim, False), (.18, z1 + .78, trim, False), (.18, z1 + .95, trim, False), (-.2, z1 + .95, wall, False), (-.2, z1 + .1, wall, False)] if parapet else [(-.3, z1, wall, False)]))
    M.slab([(-a, -b), (a, -b), (a, b), (-a, b)], z1 + .1, '@conc')
    for k in range(4):
        W_ = [a, b, a, b][k]; n = max(1, int(2 * W_ / win)); ts = [-W_ + (i + .5) * 2 * W_ / n for i in range(n)]; o = lambda t: .25 if k % 2 == 0 and a > 4 and abs(t) < a * .4 else 0
        for i, t in enumerate(ts):
            if open_front and k == 0 and abs(t) < W_ * .5: continue
            if L < 2 or i % 2 == 0: windows(M, X, a, b, k, z0 + H * .30, [t], win * .22, H * .42, trim, 'soot', o(t), round_=True, bars='turq')
        for i in range(n + 1):
            t = -W_ + i * 2 * W_ / n; t = max(-W_ + .15, min(W_ - .15, t)); L < 2 and M.put(X.tpl('pil', min(L + 1, 2)), side(a, b, k, t, z0 + H * .26, o(t) + .02, sx=2.4, sy=2.2, sz=H * .55), dict(shaft=acc, cap=trim, gold=eave))
        if figs and parapet and L < 2:
            m = max(2, int(2 * W_ / 3.2))
            for i in range(m + 1):
                t = -W_ + i * 2 * W_ / m
                M.put(X.tpl('fig', L + 1, i % 2 == 0, 2, True) if i % 2 == 0 else X.tpl('kal', L + 1), side(a, b, k, t, z1 + .9, -.05, 1.5 if i % 2 == 0 else .8), {**X.figc(), 'fin': 'terracotta'})
def vimana(M, X, a, z0, h, tiers, pal, gold=False):
    """square shrine tower with domed crown"""
    L = min(X.L + 1, 2); g = lambda n: '@gold' if gold else n; hh = h * .62 / tiers; z = z0; w = a
    for i in range(tiers):
        c = pal[i % len(pal)]; pl = plan(w, w, [(0, w * .34, .22)], [(0, w * .34, .22)])
        M.loft(pl, [(.15, z, g('S:lotus'), False), (.05, z + hh * .1, g('S:gana'), False), (0, z + hh * .55, g('S:scroll'), False)] + ([(q[0] * .7, q[1], g(q[2]), q[3]) for q in X.kapota(.7, hh * .16, z + hh * .55, c['eave'])[1:]]) + [(-.1, z + hh * .72, g(c['wall']), False), (-.2, z + hh, g(c['wall']), False), (-w * .3, z + hh + .01, g(c['wall']), False)])
        s_ = hh * .36
        for k in range(4):
            col = {'*': '@gold'} if gold else dict(trim=c['trim'], body=c['wall2'], pil=c['pil'], eave=c['eave'], roof=c['roof'][0], gold=c['acc'], inner=c['deep'], fin='gold')
            M.put(X.tpl('kuta', L), side(w, w, k, w - s_ * .3, z + hh * .70, -s_ * .35, s_), col); M.put(X.tpl('shala', L, 1.8), side(w, w, k, 0, z + hh * .68, 0., s_ * 1.15), {**col, **({} if gold else {'roof': c['roof'][1]})})
            if L < 2:
                M.put(X.tpl('fig', L, True, 4, True), side(w, w, k, 0, z + hh * .1, .25, hh * .5), {'*': '@gold'} if gold else X.figc())
                for e in (-1, 1): M.put(X.tpl('fig', L, False, 2, False), side(w, w, k, e * w * .62, z + hh * .1, .08, hh * .42), {'*': '@gold'} if gold else X.figc())
        w *= .74 if tiers < 3 else .78; z += hh
    n = [24, 16, 8][X.L]; r = w * 1.05; hd = h * .38; lathe(M, 0, 0, z, [(0, r * .82), (hd * .22, r * .80)], g('S:gana') if L < 2 else g('turq'), n, sq=.0)
    lathe(M, 0, 0, z, [(hd * .20, r * 1.12), (hd * .28, r * 1.22), (hd * .42, r * 1.18), (hd * .56, r * .98), (hd * .68, r * .66), (hd * .76, r * .34), (hd * .80, r * .1)], g(pal[0]['roof'][0]), n)
    for k in range(4): M.put(X.tpl('nasi', L), side(0, 0, k, 0, z + hd * .22, r * 1.12, s=hd * .42), {'*': '@gold'} if gold else dict(arch='yellow', inner='navy', gold='gold', skin='green'))
    M.put(X.tpl('kal', L), TR(0, 0, z + hd * .76, hd * .5), dict(fin='@gold')); return z + hd * 1.26
def mast(M, x, y, z, h, tag='@gold', n=10):
    lathe(M, x, y, z, [(0, .55), (.35, .55), (.4, .40), (.8, .36), (.85, .22), (h * .5, .17), (h, .11)], tag, n)
    for i in range(int(h / .9)): lathe(M, x, y, z + 1.1 + i * .85, [(0, .2), (.05, .25), (.1, .2)], tag, n)
    for i in range(3): bar(M, (x - .8, y, z + h - .35 * i - .2), (x + .8, y, z + h - .35 * i - .2), .05, .09, tag)

# ---------- Rockfort ----------
BL = [((0, 12, 14), (46, 40, 66)), ((-30, 2, 10), (33, 34, 50)), ((17, -30, 6), (45, 33, 42)), ((30, 16, 4), (34, 32, 46)), ((-6, -44, 0), (40, 34, 26)), ((0, -6, -14), (92, 84, 26))]
TEMPLE = (16., -30.); TZ = 50.; TOPC = (0., 9.)
def rock(nu, nv):
    C = np.array([0., 0., 3.]); th = np.linspace(0, 2 * math.pi, nu, endpoint=False); s = np.linspace(0, 1, nv); ph = np.radians(-9 + 98.5 * s ** .92); d = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.sin(ph)[:, None] * np.ones_like(th)], -1); ts = np.linspace(5, 130, 420)
    best = np.zeros(d.shape[:2])
    for t in ts:
        p = C + d * t; f = 0
        for c, r in BL: q = np.linalg.norm((p - np.array(c)) / np.array(r), axis=-1); f = f + np.exp(-14 * (q - 1))
        best[f > 1] = t
    k = np.ones(3) / 3; best = (np.roll(best, 1, 1) + best * 2 + np.roll(best, -1, 1)) / 4; p = C + d * best[..., None]
    n1 = noise3(p, .035, 1, 3, .6); fl = noise3(p, .085, 2, 4, .28); r = 1 - np.abs(noise3(p, .05, 5, 3, .22) * 2 - 1) * 2.2; fi = noise3(p, .33, 3, 4, .7); led = noise3(p, .02, 6, 2); lz = ((p[..., 2] * .11 + led * 5) % 1); st = np.clip(p[..., 2] / 12, .1, 1)
    disp = (n1 - .5) * 13 + (fl - .5) * 6.5 - np.clip(r, 0, 1) ** 3 * 5.5 + (fi - .5) * 1.7 + (np.minimum(lz * 1.25, (1 - lz) * 5) - .5) * 1.5; p = p + d * (disp * st)[..., None]
    # flatten where the temples stand
    z = p[..., 2]; top = z.max(); z = np.where(z > 0, z * 85 / top, z)
    dx, dy = np.abs(p[..., 0] - TEMPLE[0]) / 26, np.abs(p[..., 1] - TEMPLE[1]) / 18; w = np.clip((1.25 - np.maximum(dx, dy)) * 4, 0, 1); z = np.where(z > TZ - 1, z + (np.minimum(z, TZ - .6) - z) * w, z); z = np.minimum(z, 83. - .02 * np.hypot(p[..., 0], p[..., 1])); p[..., 2] = z; return p, th
def b_rockfort(M, X):
    L = X.L; p, th = rock(*[(264, 90), (140, 50), (64, 24)][L]); H, _ = rock(150, 60) if L != 0 else (p, 0); hv = H.reshape(-1, 3)
    def rz(x, y, r=2.2): d = np.hypot(hv[:, 0] - x, hv[:, 1] - y); m = d < r; return float(hv[m, 2].max()) if m.any() else float(hv[d.argmin(), 2])
    nu = p.shape[1]; pc = np.concatenate([p, p[:, :1]], 1); al = np.concatenate([np.zeros((1, nu + 1)), np.cumsum(np.linalg.norm(np.diff(pc, axis=0), axis=2), 0)]); al = al.mean(1); u = np.linspace(0, 2, nu + 1); r, c = pc.shape[:2]
    i, j = np.meshgrid(np.arange(r - 1), np.arange(c - 1), indexing='ij'); a = (i * c + j).ravel(); F = np.concatenate([np.stack([a, a + 1, a + c + 1], 1), np.stack([a, a + c + 1, a + c], 1)]); uv = np.stack([np.tile(u, (r, 1)), np.tile((al / 105)[:, None], (1, c))], -1).reshape(-1, 2)[F]; M.raw(pc.reshape(-1, 3), F, uv, MI['rock'], True)
    # --- Thayumanavar temple on its masonry platform, half way up ---
    tx, ty = TEMPLE
    def T1(m):
        m.loft(plan(23, 14, [(-14, 4, 1.2), (0, 5, 1.8), (14, 4, 1.2)], [(0, 5, 1.2)]), [(3.0, 20, '@granite', False), (2.0, 32, '@granite', False), (1.1, 42, '@granite', False), (1.5, 42.3, '@granite', False), (1.5, 42.9, '@granite', False), (.9, 43, 'S:stripe', False), (.7, 46.0, '@plaster_c', False), (.5, 49.2, 'S:dentil', False), (.9, 49.8, 'whitew', False), (.9, 50.2, 'whitew', False), (-1, 50.2, '@conc', False)])
        m.slab([(-22, -13), (22, -13), (22, 13), (-22, 13)], 50.2, '@conc')
        for k in range(4):
            W_ = [23, 14, 23, 14][k]
            if L < 2: windows(m, X, 23, 14, k, 46.3, [t for t in np.arange(-W_ + 2, W_ - 1, 3.1)], .55, 2.3, 'whitew', 'soot', .62, round_=True)
    at(M, tx, ty, T1)
    at(M, tx + 1, ty + 1, lambda m: hall(m, X, 19.5, 11, 50.2, 56.2, win=2.8)); at(M, tx + 7, ty + 1.5, lambda m: hall(m, X, 9.5, 7.2, 56.2, 60.6, 'ppeach', 'terracotta', win=2.4)); at(M, tx - 9, ty - 1, lambda m: hall(m, X, 6.2, 6, 56.2, 59.6, 'pcream', 'ochre', win=2.4))
    at(M, tx + 8, ty + 2, lambda m: vimana(m, X, 3.8, 60.6, 9.5, 2, X.PAL_GEN, gold=True)); at(M, tx - 9, ty - 1, lambda m: vimana(m, X, 2.7, 59.6, 7., 2, X.PAL_GEN))
    # --- Ucchi Pillayar shrine on the summit ---
    ux, uy = TOPC; Z = 84.2
    def T2(m):
        m.loft(plan(9.5, 8, [(0, 3, 1)], [(0, 3, .8)]), [(1.8, 70, '@granite', False), (.7, 79, '@granite', False), (.5, 81, 'S:stripe', False), (.4, 83.4, 'whitew', False), (.7, 83.5, 'whitew', False), (.7, Z, 'whitew', False), (-1, Z, '@conc', False)]); m.slab([(-9, -7.6), (9, -7.6), (9, 7.6), (-9, 7.6)], Z, '@conc')
        m.box(-5, 5, -3.6, 3.8, Z, Z + 4, '@plaster_c')
        for k in range(4):
            W_ = [8.6, 7.2, 8.6, 7.2][k]; n = 6 if k % 2 == 0 else 5
            for t in np.linspace(-W_, W_, n + 1): X._sbox(m, 8.6, 7.2, k, 0, t - .24, t + .24, -.24, .24, Z, Z + 4.1, 'pcream'); X._sbox(m, 8.6, 7.2, k, 0, t - .36, t + .36, -.34, .34, Z + 2.7, Z + 2.95, 'terracotta')
            d = 2 * W_ / n; ar = ogive(d / 2 - .22, 1.1, -.12, .12, .01, L, spring=.05, round_=True)
            for i in range(n):  # arcade spandrels
                t = -W_ + (i + .5) * d; w = d / 2 - .2; q = np.linspace(0, math.pi, [11, 7, 4][L]); lo = [(t + w * math.cos(v), Z + 2.9 + .95 * math.sin(v)) for v in q]; T = side(8.6, 7.2, k, 0, 0); f = lambda pts, y: [(T @ np.array([x, y, z, 1]))[:3] for x, z in pts]
                m.grid([f([(x, Z + 4.1) for x, z in lo], -.15), f(lo, -.15)], 'pcream', smooth=False); m.grid([f(lo, .15), f([(x, Z + 4.1) for x, z in lo], .15)], 'pcream', smooth=False); m.grid([f(lo, -.15), f(lo, .15)], 'whitew')
        m.loft(plan(8.9, 7.5, [], []), [(-.4, Z + 4.05, 'whitew', False), (.9, Z + 4.1, 'terracotta', False), (.95, Z + 4.35, 'terracotta', True), (.35, Z + 4.75, 'S:kudu', False), (.3, Z + 5.7, 'whitew', False), (.45, Z + 5.75, 'whitew', False), (.45, Z + 5.95, 'whitew', False), (0, Z + 5.95, 'pcream', False), (0, Z + 4.9, 'pcream', False)]); m.slab([(-8.9, -7.5), (8.9, -7.5), (8.9, 7.5), (-8.9, 7.5)], Z + 4.9, '@conc')
        at(m, 0, 1, lambda q: hall(q, X, 3.6, 3.2, Z + 4.9, Z + 7.7, 'ppink', 'terracotta', win=2.4, parapet=False)); at(m, 0, 1, lambda q: vimana(q, X, 2.5, Z + 7.7, 6.2, 2, X.PAL_GEN)); mast(m, 7.2, -6, Z + 4.9, 8, '@gold', [8, 5, 3][L]); m.put(X.tpl('kuta', 2), TR(7.2, -6, Z + 12.9, .4), {'*': '@emit_r'})
        if L < 2:
            for k in range(4):
                for t in np.linspace(-8 if k % 2 == 0 else -6.6, 8 if k % 2 == 0 else 6.6, 9): m.put(X.tpl('pil', 2), side(8.9, 7.5, k, t, Z + 4.75, .5, sx=1.8, sy=1.8, sz=.18), {'*': '@emit_w'})
            for k in range(4):  # terrace railing
                W_ = [10, 8.5, 10, 8.5][k]
                for t in np.arange(-W_, W_ + .1, 1.25): X._sbox(m, 10, 8.5, k, 0, t - .05, t + .05, -.05, .05, Z, Z + 1.1, 'turq')
                for h in (.55, 1.05): X._sbox(m, 10, 8.5, k, 0, -W_, W_, -.03, .03, Z + h, Z + h + .06, 'turq')
    at(M, ux, uy, T2)
    # --- covered lower stair: a stepped white gallery with arched windows ---
    y0, y1, z0, z1 = -98., ty - 15, 3., 47.; n = 10
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; za = z0 + (z1 - z0) * i / n; zb = z0 + (z1 - z0) * (i + 1) / n; x = tx - 6 + 0 * i; w = 2.7
        M.box(x - w, x + w, ya, yb + .3, za - 9, zb + 2.2, '@plaster_w' if i % 2 else '@plaster_c', '@conc'); M.box(x - w - .3, x + w + .3, ya - .35, yb + .3, zb + 2.2, zb + 2.5, 'terracotta', '@conc', True); M.box(x - w - .1, x + w + .1, ya - .15, ya + .1, zb + 2.5, zb + 3.1, 'whitew')
        for e in (-1, 1): M.box(x + e * w - .12, x + e * w + .12, ya, yb, zb + 2.5, zb + 3.1, 'whitew'); M.grid([[(x + e * (w + .02), ya, za - 1.2), (x + e * (w + .02), yb, za - 1.2)][::e], [(x + e * (w + .02), ya, za), (x + e * (w + .02), yb, za)][::e]], 'S:stripe', smooth=False)
        if L < 2:
            P = ogive(.6, 2.2, -.14, .1, .22, L, round_=True)
            for e, rot in ((1, math.pi / 2), (-1, -math.pi / 2)):
                for q in (.28, .72): M.put(P, TR(x + e * w, ya + (yb - ya) * q, za + 1.6 + (zb - za) * q * .5, 1, rot), dict(frame='whitew', pane='soot'))
            M.put(ogive(.75, 2.0, -.14, .1, .2, L, round_=True), TR(x, ya, zb - .4, 1), dict(frame='turq', pane='soot'))
    # foot of the stair: Manikka Vinayakar gateway
    at(M, tx - 6, -104, lambda m: hall(m, X, 9, 6, 1.5, 7.5, win=2.6, open_front=True)); sub(M, lambda m: X.gopuram(m, 5.2, 3.6, 3.1, 1.6, 4.2, 5, 15.5, 2.9, 5, .95, X.PAL_GEN, door=(1.4, 3.3), dense=.5, base_levels=1, lite=True), TR(tx - 6, -114, 0))
    # --- open rock-cut steps from the temple terrace to the summit ---
    way = np.array([(-8, -30, 50.4), (-17, -26, 53), (-25, -16, 59), (-25, -3, 66), (-17, 3, 73), (-9.5, 6, 81), (-8.5, 8, 84.2)]); seg = np.linalg.norm(np.diff(way[:, :2], axis=0), axis=1); cu = np.concatenate([[0], np.cumsum(seg)]); m = [92, 46, 14][L]; s = np.linspace(0, cu[-1], m + 1); pt = np.stack([np.interp(s, cu, way[:, k]) for k in range(3)], 1)
    for i in range(m):
        q = pt[i]; d = pt[i + 1] - pt[i]; ang = math.atan2(d[1], d[0]); ln = np.hypot(d[0], d[1]); g = max(q[2], rz(q[0], q[1], 1.6) + .15); c, k = math.cos(ang), math.sin(ang); w = 1.5; f = lambda a, b, h: (q[0] + a * c - b * k, q[1] + a * k + b * c, h); zt = max(g, q[2]); zn = zt - 5
        for b0, b1, h, tag in ((-w, w, zt, '@conc'), (-w - .3, -w, zt + .95, 'whitew'), (w, w + .3, zt + .95, 'whitew')):
            A = [(0, b0), (ln * 1.04, b0), (ln * 1.04, b1), (0, b1)]
            for e in range(4): u_, v_ = A[e], A[(e + 1) % 4]; M.grid([[f(*u_, zn if h == zt else zt - .15), f(*v_, zn if h == zt else zt - .15)], [f(*u_, h), f(*v_, h)]], tag if h > zt else '@granite', smooth=False)
            M.slab([f(*t, 0)[:2] for t in A], h, 'terracotta' if h > zt else tag)
    # small halls and shrines clinging to the way up
    for x, y, a_, b_, h in ((-30, -18, 4.5, 3.5, 4.), (-32, 0, 5, 3.6, 4.2), (-13, -34, 5, 4, 4.5), (38, -10, 6, 4, 4.4)):
        z = rz(x, y, 3); at(M, x, y, lambda q: (q.loft(plan(a_ + .3, b_ + .3, [], []), [(1.6, z - 14, '@granite', False), (.3, z + .4, '@granite', False)]), hall(q, X, a_, b_, z + .3, z + .3 + h, R.choice(['pcream', 'ppeach', 'paqua']), win=2.3, figs=False)))
    # --- fort wall with merlons and round bastions round the south and west foot ---
    rr = lambda t: (122 + 6 * math.sin(3 * t)); arcs = np.linspace(math.radians(150), math.radians(392), 23); W_ = [(rr(t) * math.cos(t), rr(t) * math.sin(t) * .96) for t in arcs]
    for i in range(len(W_) - 1):
        a_, b_ = np.array(W_[i]), np.array(W_[i + 1]); d = b_ - a_; ln = np.linalg.norm(d); d /= ln; nrm = np.array([d[1], -d[0]]); f = lambda t, o, z: (*(a_ + d * t + nrm * o), z)
        if i in (10, 11): continue
        ts = np.linspace(0, ln, 4); pr = [(1.6, -1), (1.0, 5.6), (1.25, 5.7), (1.25, 6.1), (1.0, 6.15), (1.0, 6.9)]
        M.grid([[f(t, o, z) for t in ts] for o, z in pr], '@granite', smooth=False); M.grid([[f(t, o, z) for t in ts] for o, z in [(1., 6.9), (.5, 6.9), (.5, 5.6), (-1.2, 5.6), (-1.5, -1)]], '@granite', smooth=False)
        nm = int(ln / 1.9)
        if L < 2:
            for j in range(nm): t = (j + .5) * ln / nm; w = .62; o = [(-w, 6.9), (w, 6.9), (w, 7.7), (w * .6, 8.05), (0, 8.2), (-w * .6, 8.05), (-w, 7.7)]; fr = [f(t + x, 1.0, z) for x, z in o]; bk = [f(t + x, .5, z) for x, z in o]; M.grid([bk, fr], '@granite', smooth=False, closed=True, flip=True); M.raw(fr + [f(t, 1., 7.3)], [(e, (e + 1) % 7, 7) for e in range(7)], np.array([[(x, z) for x, z in (o[e], o[(e + 1) % 7], (0, 7.3))] for e in range(7)]), MI['granite'], False); M.raw(bk + [f(t, .5, 7.3)], [((e + 1) % 7, e, 7) for e in range(7)], np.array([[(x, z) for x, z in (o[(e + 1) % 7], o[e], (0, 7.3))] for e in range(7)]), MI['granite'], False)
        if i % 4 == 0: lathe(M, *(a_ + nrm * 1.5), 0, [(-1, 5.6), (5.8, 4.8), (5.9, 5.1), (6.4, 5.1), (6.45, 4.85), (7.6, 4.85), (7.6, 4.2), (6.2, 4.2), (6.2, 0)], '@granite', [28, 14, 8][L], smooth=False)
    # --- old town stacked against the foot ---
    pal = ['pcream', 'ppink', 'paqua', 'pyellow', 'pblue', 'pmint', 'ppeach', 'plilac', 'whitew', 'salmon', 'bluew', 'sandal']; k = 0; done = []
    for tr in range(900):
        t = R.uniform(math.radians(160), math.radians(388)); r_ = R.uniform(72, 113); x, y = r_ * math.cos(t), r_ * math.sin(t); w, d_ = R.uniform(3, 5.2), R.uniform(3.2, 6)
        if abs(x - (tx - 6)) < 14 and y < -60 or any(math.hypot(x - q[0], y - q[1]) < 10.2 for q in done): continue
        z = rz(x, y, 6)
        if z > 17: continue
        done.append((x, y)); st = R.choice((2, 2, 3, 3, 4)); zb = max(.2, min(z, 12)); ang = round(t / (math.pi / 2)) * math.pi / 2 + R.uniform(-.12, .12); sub(M, lambda q: house(q, X, w, d_, zb, st, R.choice(pal), R.choice(pal)), TR(x, y, 0, 1, ang)); k += 1
        if k > 74: break
def house(q, X, a, b, z, st, c, c2):
    L = X.L; h = 3.1; top = z + st * h; q.box(-a, a, -b, b, z - 6, top, c, '@conc')
    for i in range(st):
        zz = z + i * h
        for k in range(4 if L == 0 else 2):
            W_ = [a, b, a, b][k]; ts = np.linspace(-W_ * .55, W_ * .55, 2 if W_ < 4 else 3)
            for t in ts:
                door = i == 0 and k == 0 and t == ts[0]; z2 = zz + (.1 if door else .95); z3 = zz + 2.2; lit = R.random() < .35
                if L < 2: X._sbox(q, a, b, k, 0, t - .62, t + .62, 0, .10, z2 - .08, z3 + .08, 'whitew'); X._sbox(q, a, b, k, 0, t - .52, t + .52, .02, .12, z2, z3, '@emit_w' if False else R.choice(['soot', 'brown', 'peacock', 'dkgreen', 'soot']))
                if L == 0: X._sbox(q, a, b, k, 0, t - .85, t + .85, 0, .55, z3 + .16, z3 + .26, c2)
        if L < 2 and i: q.box(-a - .06, a + .06, -b - .06, b + .06, zz - .12, zz + .06, c2)
        if i and i % 2 and L < 2: q.box(-a * .9, a * .9, -b - 1.2, -b, zz - .1, zz + .06, 'concrete', bottom=True); q.box(-a * .9, a * .9, -b - 1.2, -b - 1.1, zz + .06, zz + 1., c2)
    for k in range(4): W_ = [a, b, a, b][k]; X._sbox(q, a, b, k, -.12, -W_, W_, 0, .14, top, top + .9, c2)
    if L < 2:
        q.box(a * .1, a * .85, b * .1, b * .8, top, top + 2.4, c, 'concrete'); lathe(q, a * .45, b * .45, top + 2.4, [(0, .62), (1.1, .62), (1.25, .45), (1.4, .2)], 'soot' if R.random() < .6 else 'blue', [12, 6][L])
def fl_rock(x, up, ring):
    w = (1, .70, .38)
    for an in range(150, 400, 25): t = math.radians(an); up(100 * math.cos(t), 100 * math.sin(t), 13, 34 * math.cos(t), 34 * math.sin(t), 46, 170000, w, 1.5, 1.)
    for px, py in ((-6, -56), (36, -56), (46, -20)): up(px, py, 44, 16, -30, 56, 26000, (1, .82, .55), 2.0)
    for px, py in ((-17, -4), (16, -6), (15, 24), (-16, 22)): up(px, py, 79, 0, 9, 90, 9000, (1, .86, .62), 2.0)
    for px, py in ((-3, 5), (3, 5), (0, 14)): lamp('POINT', (x + px, py, 87.4), 260, (1, .8, .5), .3)
    for i in range(6): lamp('POINT', (x + 10 + (6 if i % 2 else -6), -96 + i * 9, 12 + i * 7.6), 900, (1, .82, .55), .3)
    for i in range(9): t = math.radians(170 + i * 26); lamp('POINT', (x + 94 * math.cos(t), 94 * math.sin(t), 13), 1500, (1, .72, .38), .4)
FLOOD['rockfort_trichy'] = fl_rock

# ---------- village temple ----------
def b_temple(M, X):
    L = X.L; A, B = 17., 25.
    M.box(-A - 1.5, A + 1.5, -B - 1.5, B + 1.5, -.6, .15, '@granite'); M.box(-2.5, 2.5, -B - 9, -B, -.4, .1, '@granite')
    for x0, x1, y0, y1 in ((-A - .3, A + .3, B - .3, B + .3), (-A - .3, -A + .3, -B, B - .3), (A - .3, A + .3, -B, B - .3), (-A - .3, -4.6, -B - .3, -B + .3), (4.6, A + .3, -B - .3, -B + .3)):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        at(M, cx, cy, lambda m: m.loft(plan((x1 - x0) / 2, (y1 - y0) / 2, [], []), [(.12, 0, '@granite', False), (.12, .5, 'S:stripe', False), (.02, 2.6, 'whitew', False), (.2, 2.65, 'terracotta', False), (.2, 2.8, 'terracotta', True), (.0, 3.1, 'terracotta', True), (-.28, 3.15, 'terracotta', False)]))
    for q in ((-A, -B), (A, -B), (-A, B), (A, B)): M.put(X.tpl('yali', min(L, 2)), TR(q[0], q[1], 3.1, 1.9, math.pi / 4 * (1 if q[0] > 0 else -1) + (0 if q[1] < 0 else math.pi * (.5 if q[0] > 0 else -.5))), dict(skin='whitew', gold='ochre', ped='terracotta', cloth='red'))
    if L < 2:
        for y in np.arange(-B + 5, B - 2, 5): [M.put(X.tpl('kal', L + 1), TR(x, y, 3.1, .8), dict(fin='terracotta')) for x in (-A, A)]
        for x in np.arange(-A + 4, A - 2, 5): M.put(X.tpl('kal', L + 1), TR(x, B, 3.1, .8), dict(fin='terracotta'))
    sub(M, lambda m: X.gopuram(m, 4.7, 3.3, 2.9, 1.5, 3.8, 3, 10.8, 2.5, 5, .85, X.PAL_GEN, door=(1.3, 3.0), dense=.62, base_levels=1, lite=True), TR(0, -B, 0))
    # altar, flag mast and bull pavilion in line with the shrine
    lathe(M, 0, -17.5, .15, [(0, .8), (.3, .8), (.35, .6), (.8, .5), (.9, .75), (1.05, .75), (1.3, .35), (1.45, .1)], 'stonel', [16, 8, 5][L]); mast(M, 0, -14.8, .15, 10.5, '@gold', [12, 6, 4][L])
    M.box(-1.9, 1.9, -12.6, -8.8, .15, .9, '@granite')
    for x in (-1.6, 1.6):
        for y in (-12.3, -9.1): M.box(x - .17, x + .17, y - .17, y + .17, .9, 3.5, 'stonel'); M.box(x - .28, x + .28, y - .28, y + .28, 3.2, 3.5, 'terracotta')
    at(M, 0, -10.7, lambda m: (m.loft(plan(1.9, 1.9, [], []), [(-.3, 3.5, 'whitew', False), (.45, 3.52, 'terracotta', True), (.4, 3.8, 'terracotta', True), (0, 4.0, 'S:kudu', False), (-.1, 4.5, 'pcream', False), (-1.2, 4.6, 'pcream', False)]), m.put(X.tpl('kuta', min(L, 2)), TR(0, 0, 4.4, 1.7), dict(trim='whitew', body='turq', pil='pcream', eave='terracotta', roof='green', gold='yellow', inner='navy', fin='gold')))); M.put(X.tpl('yali', min(L, 2)), TR(0, -10.7, .9, 1.8, math.pi), dict(skin='stoned', gold='stone', ped='stone', cloth='yellow'))
    # pillared hall and sanctum
    at(M, 0, 9.5, lambda m: hall(m, X, 6.2, 5.6, .15, 5.2, 'pcream', 'terracotta', win=2.5)); M.box(-6.2, 6.2, -5.6, 4.2, .15, .8, '@granite'); M.box(-1.6, 1.6, -6.6, -5.6, .1, .45, '@granite')
    for x in (-5.4, -2.2, 2.2, 5.4):
        for y in (-5, -2.2, .6, 3.2):
            lathe(M, x, y, .8, [(0, .34), (.6, .34), (.65, .24), (2.4, .22), (2.5, .34), (2.75, .36), (2.9, .24)], 'ochre' if L == 2 else '@granite', [8, 6, 4][L], smooth=False, rot=math.pi / 8); M.box(x - .5, x + .5, y - .22, y + .22, 3.65, 3.95, 'terracotta')
    at(M, 0, -.8, lambda m: (m.loft(plan(6, 4.9, [(0, 2.2, .3)], []), [(-.5, 3.9, 'whitew', False), (.9, 3.95, 'terracotta', False), (.95, 4.15, 'terracotta', True), (.3, 4.55, 'S:kudu', False), (.2, 5.4, 'whitew', False), (.35, 5.45, 'whitew', False), (.35, 5.6, 'whitew', False), (-.1, 5.6, 'pcream', False), (-.1, 4.7, 'pcream', False)]), m.slab([(-6, -4.8), (6, -4.8), (6, 4.8), (-6, 4.8)], 3.95, 'cream', False), m.slab([(-6, -4.8), (6, -4.8), (6, 4.8), (-6, 4.8)], 4.7, '@conc')))
    for i, t in enumerate((-4.6, -2.3, 0, 2.3, 4.6)): M.put(X.tpl('fig', min(L, 2), True, 4, True), TR(t, -5.7, 5.55, 2.1 if i == 2 else 1.5), X.figc())
    at(M, 0, 10.5, lambda m: vimana(m, X, 3.5, 5.2, 9.2, 3, X.PAL_MEE))
    for x in (-11.5, 11.5): at(M, x, 6, lambda m: (hall(m, X, 2.4, 2.4, .15, 3.6, 'paqua' if x < 0 else 'ppeach', 'terracotta', win=2.6, figs=False), vimana(m, X, 1.7, 3.6, 3.8, 1, X.PAL_GEN)))
    for x in (-12, 12): M.box(x - .06, x + .06, -14.06, -13.94, .1, 5.2, 'grey'); M.box(x - .35, x + .35, -14.2, -13.8, 5.2, 5.35, '@emit_w')
    if L < 2:
        for x in np.linspace(-5.6, 5.6, 8): M.box(x - .06, x + .06, -6.75, -6.6, 4.0, 4.14, '@emit_w')
def fl_temple(x, up, ring):
    w = (1, .80, .5)
    for sx in (-1, 1): up(sx * 6, -36, .6, 0, -25, 8, 9000, w, 1.8, .3); up(sx * 7, 18, 1., 0, 10.5, 10, 6500, w, 1.8, .3); up(sx * 4, -17, .5, 0, -25, 9, 4500, w, 1.9, .3)
    for px in (-12, 12): lamp('POINT', (x + px, -14, 5.0), 420, (1, .93, .8), .3); lamp('POINT', (x + px, 2.5, 3), 120, (1, .8, .5), .2)
    for y in (-3.5, 2): lamp('POINT', (x, y, 3.4), 160, (1, .75, .42), .2)
FLOOD['temple_village'] = fl_temple

# ---------- church ----------
def pinnacle(M, x, y, z, r, h, tag, n=4, tip='whitew'):
    M.box(x - r, x + r, y - r, y + r, z, z + h * .35, tag); M.box(x - r * 1.25, x + r * 1.25, y - r * 1.25, y + r * 1.25, z + h * .35, z + h * .40, tip); lathe(M, x, y, z + h * .40, [(0, r * 1.25), (h * .55, r * .12)], tag, n, smooth=False, rot=math.pi / 4); lathe(M, x, y, z + h * .93, [(0, .02), (r * .35, r * .32), (r * .7, .02)], tip, 6)
def cross(M, x, y, z, h, tag='@gold'): w = h * .05; M.box(x - w, x + w, y - w, y + w, z, z + h, tag); M.box(x - h * .28, x + h * .28, y - w, y + w, z + h * .60, z + h * .70, tag, bottom=True)
def b_church(M, X):
    L = X.L; W_, Y0, Y1, E = 5.0, -11., 15., 8.6; wl, tr, bl = '@plaster_w', 'whitew', 'bluew'; ry = 5.2
    M.box(-9.4, 9.4, -17.5, 17, -.5, .35, '@conc'); [M.box(-3 - i * .4, 3 + i * .4, -18.1 - i * .4 + .4, -17.4, -.5, .35 - .15 * (i + 1) + .05, '@granite') for i in range(2)]
    M.box(-W_, W_, Y0, Y1, .35, E, wl)
    for e in (-1, 1):  # nave roof, gables, aisles
        M.grid([[(e * (W_ + .55), y, E - .35) for y in np.linspace(Y0, Y1 + .4, 12)][::e], [(0, y, E + ry) for y in np.linspace(Y0, Y1 + .4, 12)][::e]], '@tile', smooth=False)
        M.box(min(e * W_, e * 8.6), max(e * W_, e * 8.6), Y0 + 2, Y1 - 3, .35, 4.7, wl); M.grid([[(e * 9.1, y, 4.55) for y in np.linspace(Y0 + 1.7, Y1 - 2.7, 10)][::e], [(e * W_, y, 6.5) for y in np.linspace(Y0 + 1.7, Y1 - 2.7, 10)][::e]], '@tile', smooth=False)
        for yy, o in ((Y0 + 1.95, 1), (Y1 - 2.95, -1)): t = [(e * W_, yy, 4.6), (e * 8.6, yy, 4.6), (e * W_, yy, 6.4)][::e * o]; M.raw(t, [(0, 1, 2)], np.array([[(q[0], q[2]) for q in t]]), MI['plaster_w'], False)
    for y, o in ((Y0, 1), (Y1, -1)): t = [(-W_, y, E), (W_, y, E), (0, y, E + ry)][::o]; M.raw(t, [(0, 1, 2)], np.array([[(q[0], q[2]) for q in t]]), MI['plaster_w'], False)
    n = 6; ys = np.linspace(Y0 + 2, Y1 - 3, n + 1); cy = (Y0 + Y1 - 1) / 2
    for e, k in ((1, 1), (-1, 3)):
        for i, y in enumerate(ys):
            M.box(e * 8.6 - .3 + e * .35, e * 8.6 + .3 + e * .35, y - .28, y + .28, .35, 4.0, wl, tr); pinnacle(M, e * 8.95, y, 4.0, .26, 2.0, tr if L else 'whitew'); M.box(e * W_ - .25 + e * .15, e * W_ + .25 + e * .15, y - .22, y + .22, 6.0, E + .1, tr)
            if i < n:
                m = (y + ys[i + 1]) / 2; r = math.pi / 2 * e; M.put(ogive(.72, 2.6, -.16, .12, .2, L), TR(e * 8.6, m, 1.4, 1, r), dict(frame=bl, pane='navy')); M.put(ogive(.5, 1.55, -.12, .1, .2, L), TR(e * W_, m, 6.75, 1, r), dict(frame=bl, pane='peacock'))
                if L == 0: M.box(e * 8.6 - .03 + e * .0, e * 8.6 + .03, m - .03, m + .03, 1.4, 3.7, tr); M.box(e * 8.6 - .03, e * 8.6 + .03, m - .55, m + .55, 2.5, 2.56, tr)
        M.box(min(e * 8.55, e * 8.78), max(e * 8.55, e * 8.78), Y0 + 2, Y1 - 3, 4.35, 4.6, bl); M.box(min(e * W_, e * (W_ + .2)), max(e * W_, e * (W_ + .2)), Y0, Y1, E - .7, E - .4, bl)
    # apse
    a = np.linspace(0, math.pi, 7); M.grid([[(3.6 * math.cos(t), Y1 + 3.0 * math.sin(t), z) for t in a] for z in (.35, 6.4)], wl, smooth=False); M.grid([[(3.9 * math.cos(t), Y1 + 3.3 * math.sin(t), 6.3) for t in a], [(.01 * math.cos(t), Y1, 8.6) for t in a]], '@tile', smooth=False)
    # west front with central tower and two turrets
    M.box(-7.2, 7.2, -12.2, -10.8, .35, 9.6, wl); 
    for e in (-1, 1):
        t = [(-0, -12.2, 9.6), (e * 7.2, -12.2, 9.6), (0, -12.2, 14.5)][::e]; M.raw(t, [(0, 1, 2)], np.array([[(q[0], q[2]) for q in t]]), MI['plaster_w'], False); t2 = [(q[0], -10.8, q[2]) for q in t[::-1]]; M.raw(t2, [(0, 1, 2)], np.array([[(q[0], q[2]) for q in t2]]), MI['plaster_w'], False); bar(M, (e * 7.4, -11.5, 9.5), (0, -11.5, 14.6), .85, .28, bl)
        x = e * 7.0; M.box(x - 1.05, x + 1.05, -13, -10.6, .35, 11, wl); M.box(x - 1.2, x + 1.2, -13.15, -10.45, 10.8, 11.1, bl)
        for z in (3.8, 7.6): M.box(x - 1.15, x + 1.15, -13.1, -10.5, z, z + .25, bl)
        for i, (z, h) in enumerate(((1.3, 2.2), (4.6, 2.4), (8.3, 2.0))): M.put(ogive(.5, h, -.12, .1, .2, L), TR(x, -13, z), dict(frame=bl, pane='navy' if i < 2 else 'soot'))
        M.box(x - .85, x + .85, -12.65, -10.95, 11.1, 13, wl)
        for k in range(4): M.put(ogive(.42, 1.5, -.06, .1, .2, L), side(.85, .85, k, 0, 11.3) + np.array([[0, 0, 0, x], [0, 0, 0, -11.8], [0] * 4, [0] * 4]), dict(frame=bl, pane='soot'))
        lathe(M, x, -11.8, 13, [(0, 1.45), (.15, 1.45), (4.4, .06)], bl, 4, smooth=False, rot=math.pi / 4); cross(M, x, -11.8, 17.2, 1.1)
        for q in (-1, 1):
            for r in (-1, 1): pinnacle(M, x + q * .95, -11.8 + r * .95, 11.1, .16, 1.7, 'whitew')
    T = 2.7; ty = -13.0; H = [(0.35, 6.2), (6.2, 11.6), (11.6, 16.4), (16.4, 20.6)]
    for i, (z0, z1) in enumerate(H):
        t = T - .14 * i; M.box(-t, t, ty - t, ty + t, z0, z1, wl); M.box(-t - .22, t + .22, ty - t - .22, ty + t + .22, z1 - .35, z1, bl, tr, True, b=.08)
        for x in (-1, 1):
            for y in (-1, 1): M.box(x * t - .32, x * t + .32, ty + y * t - .32, ty + y * t + .32, z0, z1 - .4, tr)
        for k in range(4):
            Tm = side(t, t, k, 0, 0) ; Tm[1, 3] += ty
            def pt(P, z, dx=0): q = Tm @ TR(dx, 0, z); M.put(P, q, dict(frame=bl, pane=('brown' if i == 0 and k == 0 else 'soot' if i == 3 else 'navy')))
            if i == 0: k == 0 and pt(ogive(1.35, 4.6, -.35, .15, .22, L, n=8), .35)
            elif i == 1 and k != 2:
                if k == 0: P = Part(); P.arch(1.3, 2.6, -.2, .12, 'frame', 'pane', 0, [20, 10, 6][L], .2, leg=0); pt(P.fin(), 7.6)
                else: pt(ogive(.8, 3, -.15, .1, .2, L), 7.4)
            elif i >= 2: [pt(ogive(.62, 3.1 if i == 2 else 2.8, -.12, .14, .2, L), z0 + .5, dx) for dx in (-.95, .95)]
    if L < 2:
        for an in range(8): t = an * math.pi / 4; bar(M, (.2 * math.cos(t), ty - 2.58, 8.75 + .2 * math.sin(t)), (1.0 * math.cos(t), ty - 2.58, 8.75 + 1.0 * math.sin(t)), .05, .05, 'whitew', (0, 1, 0))
    t = T - .42; zt = 20.6
    for x in (-1, 1):
        for y in (-1, 1): pinnacle(M, x * t, ty + y * t, zt, .34, 3.6, 'whitew')
    lathe(M, 0, ty, zt, [(0, t * 1.02), (.5, t * 1.0), (.5, t * .86), (9.6, .12)], bl, 8, smooth=False, rot=math.pi / 8)
    for z in (2.6, 4.8, 6.8): r = t * .86 * (1 - (z - .5) / 9.3) + .05; lathe(M, 0, ty, zt + z, [(0, r), (.05, r + .1), (.2, r + .08), (.25, r - .03)], 'whitew', 8, smooth=False, rot=math.pi / 8)
    for k in range(4): M.put(ogive(.42, 1.7, -.3, .4, .22, L), side(t * .70, t * .70, k, 0, zt + .7) + np.array([[0] * 4, [0, 0, 0, ty], [0] * 4, [0] * 4]), dict(frame='whitew', pane='soot'))
    cross(M, 0, ty, zt + 9.4, 2.0); M.put(X.tpl('kuta', 2), TR(0, ty, zt + 11.3, .16), {'*': '@emit_r'}); M.put(X.tpl('fig', min(L, 2), False, 2, True), TR(0, ty - T - .1, 5.2, 1.5), dict(skin='skin', cloth='whitew', crown='yellow', gold='bluew', arch='bluew', ped='whitew'))
    # churchyard cross
    for i in range(3): M.box(-1.5 + i * .4, 1.5 - i * .4, -26.5 + i * .4, -23.5 - i * .4, i * .35 - .2, i * .35 + .35, '@granite')
    cross(M, 0, -25, 1.0, 4.2, 'whitew')
    if L < 2: [M.box(x - .1, x + .1, ty - T - .5, ty - T - .3, z, z + .2, '@emit_w') for x, z in ((-1.7, 4.4), (1.7, 4.4))]
def fl_church(x, up, ring):
    for sx in (-1, 1): up(sx * 9, -30, .5, 0, -13, 14, 12000, (1, .92, .78), 1.5, .4); up(sx * 17, 4, .5, sx * 5, 3, 6, 2600, (1, .84, .6), 2., .3); up(sx * 6, -23, .4, sx * 5, -12, 9, 1700, (1, .8, .5), 1.8, .3)
    for z in (13.5, 18.3): lamp('POINT', (x, -13, z), 10, (1, .7, .4), .2)
FLOOD['church_village'] = fl_church

# ---------- mosque ----------
def onion(M, x, y, z, r, tag, n, rib=None):
    lathe(M, x, y, z, [(0, r * .92), (r * .1, r * 1.0), (r * .35, r * 1.10), (r * .65, r * 1.08), (r * .95, r * .92), (r * 1.2, r * .66), (r * 1.4, r * .38), (r * 1.55, r * .17), (r * 1.75, r * .05)], tag, n)
    lathe(M, x, y, z + r * 1.62, [(0, .01), (r * .06, r * .09), (r * .13, r * .03), (r * .2, r * .07), (r * .27, r * .02), (r * .5, r * .012)], '@gold', 8); a = np.linspace(-2.2, 2.2, 9); c = z + r * 2.24; q = r * .13
    M.grid([[(x + (q * 1.0) * math.sin(t), y - .02, c - q * math.cos(t)) for t in a], [(x + (q * .72) * math.sin(t) , y - .02, c + q * .22 - q * .78 * math.cos(t)) for t in a]], '@gold', smooth=False)
def minaret(M, X, x, y, r, h, levels, n):
    L = X.L; z = 0.; M.box(x - r * 1.5, x + r * 1.5, y - r * 1.5, y + r * 1.5, 0, 2.6, '@plaster_w', 'whitew'); M.box(x - r * 1.65, x + r * 1.65, y - r * 1.65, y + r * 1.65, 2.35, 2.65, 'mosqueg', 'mosqueg'); z = 2.6; hh = (h - 2.6 - r * 3.2) / levels
    for i in range(levels):
        q = r * (1 - .10 * i); lathe(M, x, y, z, [(0, q), (hh * .84, q * .95)], 'pcream' if i % 2 else 'whitew', 8, smooth=False, rot=math.pi / 8)
        for t in (.28, .56): lathe(M, x, y, z + hh * t, [(0, q), (.05, q * 1.09), (.22, q * 1.09), (.27, q)], 'mosqueg', 8, smooth=False, rot=math.pi / 8)
        lathe(M, x, y, z + hh * .82, [(0, q * .96), (.25, q * 1.25), (.5, q * 1.65), (.62, q * 1.68), (.62, q * 1.5)], 'pyellow', 8, smooth=False, rot=math.pi / 8); lathe(M, x, y, z + hh * .82 + .62, [(0, q * 1.62), (.75, q * 1.62), (.8, q * 1.7), (.92, q * 1.7), (.92, q * 1.5), (.02, q * 1.5), (.02, .1)], 'mosqueg', 8, smooth=False, rot=math.pi / 8)
        if L < 2:
            for k in range(0, 8, 2 - (L == 0)): a = k * math.pi / 4; M.put(ogive(q * .22, hh * .22, -.05, .05, .2, max(L, 1)), TR(x + q * .925 * math.sin(a), y - q * .925 * math.cos(a), z + hh * .30 + .3, 1, a), dict(frame='mosqueg', pane='soot'))
        z += hh
    q = r * .78; [M.box(x + q * math.cos(a) - .09, x + q * math.cos(a) + .09, y + q * math.sin(a) - .09, y + q * math.sin(a) + .09, z - .1, z + r * 1.4, 'whitew') for a in np.arange(8) * math.pi / 4]
    lathe(M, x, y, z + r * 1.4, [(0, q * .6), (.02, q * 1.5), (.18, q * 1.5), (.25, q * 1.1)], 'mosqueg', 8, smooth=False, rot=math.pi / 8); onion(M, x, y, z + r * 1.4 + .25, q * 1.05, 'mosqueg', n); M.box(x - .12, x + .12, y - .12, y + .12, z + .9, z + 1.1, '@emit_w')
def b_mosque(M, X):
    L = X.L; A, B = 9., 6.5; Z = .7; H = 6.; n = [32, 16, 8][L]; g, w = 'mosqueg', 'whitew'
    M.box(-A - 3, A + 3, -B - 6.5, B + 1.5, -.5, Z - .15, '@granite'); M.box(-A - .4, A + .4, -B - 3.4, B + .4, Z - .15, Z, '@conc'); [M.box(-3 - .35 * i, 3 + .35 * i, -B - 6.9 - .35 * i, -B - 6.4, -.5, Z - .15 - .2 * (i + 1), '@granite') for i in range(2)]
    M.box(-A, A, -B, B, Z, Z + H, '@plaster_w', '@conc')
    # front arcade
    yf = -B - 3; cols = np.linspace(-A, A, 6)
    for x in cols: M.box(x - .28, x + .28, yf - .28, yf + .28, Z, Z + 4.4, w); M.box(x - .42, x + .42, yf - .42, yf + .42, Z, Z + .45, g); M.box(x - .40, x + .40, yf - .40, yf + .40, Z + 2.7, Z + 2.95, g)
    for i in range(5):
        xc = (cols[i] + cols[i + 1]) / 2; hw = 1.5; m = [9, 5, 3][L]; k = np.linspace(0, math.pi / 2, m); r = [(hw * math.cos(t) ** .8 * (1 - (.05 * abs(math.sin(5 * t)) if L == 0 else 0)), 2.9 + 1.25 * math.sin(t) ** 1.15) for t in k]; lo = [(xc + a, Z + b) for a, b in r] + [(xc - a, Z + b) for a, b in r[-2::-1]]
        f = lambda p, y: [(a, y, b) for a, b in p]; tp = [(a, Z + 4.4) for a, b in lo]; M.grid([f(tp, yf - .2), f(lo, yf - .2)], '@plaster_w', smooth=False); M.grid([f(lo, yf + .2), f(tp, yf + .2)], '@plaster_w', smooth=False); M.grid([f(lo, yf - .24), f(lo, yf + .2)], g); M.grid([f([(xc + (a - xc) * 1.07, b + .09) for a, b in lo], yf - .24), f(lo, yf - .24)], g, smooth=False)
        big = i == 2; M.put(ogive(1.05 if big else .85, 3.5 if big else 2.9, -.14, .12, .16, L), TR(xc, -B, Z), dict(frame=g, pane='brown' if big or i % 2 else 'peacock'))
    M.box(-A - .5, A + .5, yf - .7, -B, Z + 4.4, Z + 4.75, w, '@conc', True, b=.08); M.box(-A - .55, A + .55, yf - .75, yf - .6, Z + 4.5, Z + 4.62, g)
    def crest(x0, x1, y0, y1, z, k):  # stepped merlons
        ln = math.hypot(x1 - x0, y1 - y0); m = int(ln / .95); dx, dy = (x1 - x0) / ln, (y1 - y0) / ln
        M.box(min(x0, x1) - (.12 if dy else 0), max(x0, x1) + (.12 if dy else 0), min(y0, y1) - (.12 if dx else 0), max(y0, y1) + (.12 if dx else 0), z, z + .45, w, g)
        if L < 2: [M.put(ogive(.34, .75, -.1, .1, .3, 1, spring=.35), TR(x0 + dx * (j + .5) * ln / m, y0 + dy * (j + .5) * ln / m, z + .45, 1, math.atan2(dy, dx)), dict(frame=w, pane=g)) for j in range(m)]
    crest(-A - .4, A + .4, yf - .5, yf - .5, Z + 4.75, 0)
    M.box(-A - .35, A + .35, -B - .35, B + .35, Z + H, Z + H + .3, w, '@conc', True, b=.08); M.box(-A - .1, A + .1, -B - .1, B + .1, Z + H - .7, Z + H - .4, g); crest(-A, A, -B - .15, -B - .15, Z + H + .3, 0); crest(A, -A, B + .15, B + .15, Z + H + .3, 0); crest(A + .15, A + .15, -B, B, Z + H + .3, 0); crest(-A - .15, -A - .15, B, -B, Z + H + .3, 0)
    for k in (1, 2, 3):
        W_ = [A, B, A, B][k]; ts = np.linspace(-W_ * .68, W_ * .68, 4); windows(M, X, A, B, k, Z + 1.1, ts, .62, 2.7, g, 'peacock', 0, bars='whitew')
        for t in np.linspace(-W_, W_, 5): X._sbox(M, A, B, k, 0, t - .2, t + .2, 0, .16, Z, Z + H - .7, w)
    zd = Z + H + .3; lathe(M, 0, .4, zd, [(0, 3.7), (.5, 3.7), (.55, 3.35), (2.2, 3.3), (2.3, 3.6), (2.6, 3.6), (2.65, 3.3)], w, [16, 12, 8][L], smooth=False)
    for k in range([16, 8, 0][L]): a = (k + .5) * 2 * math.pi / [16, 8, 1][L]; M.put(ogive(.36, 1.25, -.07, .08, .2, max(L, 1)), TR(3.3 * math.sin(a), .4 - 3.3 * math.cos(a), zd + .75, 1, a), dict(frame=g, pane='soot'))
    onion(M, 0, .4, zd + 2.6, 3.15, 'mosqueg', n)
    if L == 0:  # ribs on the dome
        for k in range(16): a = k * math.pi / 8; r = 3.15; P = [(r * p * 1.015, zd + 2.6 + r * q) for q, p in ((.1, 1.), (.35, 1.1), (.65, 1.08), (.95, .92), (1.2, .66), (1.4, .38), (1.55, .17))]; [bar(M, (p[0] * math.cos(a), .4 + p[0] * math.sin(a), p[1]), (q[0] * math.cos(a), .4 + q[0] * math.sin(a), q[1]), .045, .05, 'pyellow') for p, q in zip(P, P[1:])]
    for e in (-1, 1): minaret(M, X, e * (A + .6), yf + .2, 1.05, 22, 3, n // 2); lathe(M, e * A, B, Z + H, [(0, .62), (2.2, .58), (2.25, .85), (2.45, .85), (2.5, .5)], w, 8, smooth=False, rot=math.pi / 8); onion(M, e * A, B, Z + H + 2.45, .62, g, max(8, n // 2))
    # ablution tank and shade
    M.box(5.5, 10, -B - 5.8, -B - 4, .4, 1.0, 'aqua', 'peacock')
    if L < 2: [M.box(x - .7, x + .7, yf - .82, yf - .74, Z + 4.15, Z + 4.23, '@emit_w') for x in (-6.8, -3.4, 0, 3.4, 6.8)]
def fl_mosque(x, up, ring):
    c = (.92, 1, .82)
    for sx in (-1, 1): up(sx * 6, -23, .4, sx * 3, -5, 7, 4600, c, 1.8, .3); up(sx * 15, -14, .4, sx * 9.6, -9.3, 13, 3600, c, 1.2, .2); up(sx * 7, -5.9, 7.4, 0, .4, 12, 900, (.6, 1, .65), 1.7, .2); up(sx * 17, 2, .4, sx * 8, 0, 5, 1500, c, 2., .3)
    for t in (-6.8, -3.4, 0, 3.4, 6.8): lamp('POINT', (x + t, -8, 4.2), 90, (.9, 1, .9), .3)
FLOOD['mosque_small'] = fl_mosque
