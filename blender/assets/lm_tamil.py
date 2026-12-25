"""lm_tamil: Tamil Nadu landmarks. python3 blender/assets/lm_tamil.py [--level 0|1|2|all] [--only name] [--nobake] [--shots]
Use blender/assets/lm_tamil_build.sh for the full build (textures, three authored LODs, public files).
Sources: Srirangam rajagopuram 236 ft, base 166x97 ft, top 98x32 ft, unfinished granite base 17 m, 13 kalasams 3.12 m high and 1.56 m wide (flic.kr/photos/asienman/15366944043);
 Meenakshi south gopuram 170 ft, over 1,500 stucco figures (en.wikipedia.org/wiki/Meenakshi_Temple), nine tiers (studiomatrx.org); Rockfort rock 83 m, Thayumanavar temple half way, Ucchi Pillayar on top (en.wikipedia.org/wiki/Tiruchirappalli_Rock_Fort).
Plan sizes of the Meenakshi tower, all sculpture, colour placement, the rock's exact shape and every other building are artistic interpretation."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from lm_tamil_geo import *
import lm_tamil_geo as G
from functools import lru_cache
L = 0
@lru_cache(None)
def tpl(kind, L, *a): return dict(fig=figure, pil=pilaster, nasi=nasi, kuta=kuta, shala=shala, kal=kalasam, yali=yali)[kind](L, *a)
SKIN = ['skin', 'deity', 'pink', 'green', 'turq', 'sandal', 'darkskin', 'sky', 'cream', 'rose', 'yellow', 'mint']; CLOTH = ['red', 'yellow', 'orange', 'green', 'violet', 'navy', 'white', 'crimson', 'leaf', 'ultramarine', 'rose', 'chilli']; ARCH = ['green', 'ochre', 'turq', 'rose', 'yellow', 'mint', 'orange', 'lilac']
STONE = dict(skin='stonel', cloth='stone', crown='stonel', gold='stonel', arch='stone', ped='stone', shaft='stone', cap='stonel', inner='stoned')
def figc(soft=False):
    if soft: return dict(skin=R.choice(['pcream', 'ppink', 'pblue', 'pmint', 'sandal', 'skin', 'sky', 'ppeach']), cloth=R.choice(['salmon', 'aqua', 'yellow', 'pink', 'mint', 'blue', 'terracotta', 'lilac', 'red', 'green']), crown='gold', gold='gold', arch=R.choice(['aqua', 'salmon', 'pyellow', 'pmint', 'ppink']), ped=R.choice(['terracotta', 'turq', 'ochre']))
    return dict(skin=R.choice(SKIN), cloth=R.choice(CLOTH), crown='gold', gold='yellow', arch=R.choice(ARCH), ped=R.choice(['red', 'turq', 'ochre', 'green']))

def kapota(o, h, z, tag, under='dentil', strip=None):
    """rolled cornice: projects o, total height h starting at z"""
    n = [5, 3, 1][L]; pr = [(.05, z, 'S:' + under, False), (o * .55, z + h * .16, tag, False), (o, z + h * .20, tag, True)]
    if L == 2: pr = [(.05, z, tag, False), (o, z + h * .2, 'S:' + (strip or under), False)]
    else:
        for i in range(1, n): t = i / n; pr.append((o * (1 - .72 * t ** 1.8), z + h * (.20 + .62 * t), tag, True))
    pr += [(o * .28, z + h * .82, 'S:' + under if L < 2 else tag, False), (o * .28, z + h, tag, False)]; return pr

def gopuram(M, A0, B0, A1, B1, base_h, tiers, z_top, roof_h, kal_n, kal_h, pal, curve=1., door=(3.2, 11.), dense=1., vivid=True, base_levels=2, lite=False):
    """A,B = half length (X) and half depth (Y) at the ground and at the top tier; passage runs along Y."""
    FL = min(L + lite, 2); T1 = min(L + 1, 2); figs = L + lite < 3 and L < 2; soft = not vivid; ps, gs = ('S:panel_s', 'S:gana_s') if soft else ('S:panel', 'S:gana'); L_ = min(L + lite, 2)
    # ---- granite gateway base ----
    dw, dh = door; seg = [(-1, -A0, -dw), (1, dw, A0)]; bh = base_h / base_levels; g_ = min(1., bh / 7.5)
    for q, x0, x1 in seg:
        cx = (x0 + x1) / 2; hw = (x1 - x0) / 2; z = 0
        for lv in range(base_levels):
            ins = .35 * lv; a, b = hw - ins * .5, B0 - ins; pj = [(-a * .58, a * .18, .35 * g_), (0, a * .20, .7 * g_), (a * .58, a * .18, .35 * g_)]; bay = [(-b * .55, b * .2, .35 * g_), (0, b * .22, .6 * g_), (b * .55, b * .2, .35 * g_)]
            pl = [(x + cx, y) for x, y in (plan(a, b, pj, bay) if L < 2 else plan(a, b, pj[1:2], bay[1:2]))]; f = lambda t: z + bh * t
            pr = [(.75, f(0), '@granite', False), (.75, f(.06), '@granite', False), (.5, f(.075), '@granite', True), (.62, f(.10), '@granite', True), (.5, f(.13), '@granite', True), (.30, f(.14), 'S:stone', False), (.30, f(.21), '@granite', False), (0, f(.22), '@granite', False), (0, f(.80), 'S:stone', False), (.12, f(.87), '@granite', False), (.85, f(.885), '@granite', True), (.78, f(.92), '@granite', True), (.45, f(.965), '@granite', True), (.35, f(1.), '@granite', False)]
            if L == 2: pr = [(.6, f(0), '@granite', False), (.2, f(.14), '@granite', False), (0, f(.22), 'S:panel' if False else '@granite', False), (0, f(.8), 'S:stone', False), (.8, f(.89), '@granite', False), (.35, f(1), '@granite', False)]
            M.loft(pl, [(q[0] * g_, *q[1:]) for q in pr])
            # pilasters, niches with granite figures
            H = bh * .58; zz = f(.22)
            for k in range(4):
                W_ = [a, b, a, b][k]; n = int(W_ * 2 / ([1.3, 2.2, 99][L] * max(g_, .6))); items = pj if k % 2 == 0 else bay
                if k == (1 if q < 0 else 3): continue
                for i in range(n):
                    t = -W_ + (i + .5) * 2 * W_ / n; out = max([p for c, w, p in items if abs(t - c) < w - .1] or [0]); T = side(a, b, k, t, zz, out, sx=2.6 * g_, sy=2.4 * g_, sz=H); T[0, 3] += cx
                    M.put(tpl('pil', T1), T, STONE)
                for c, w, p in items:
                    if L < 2: T = side(a, b, k, c, zz + H * .06, p + .12 * g_, sx=3.2 * g_, sy=2.2 * g_, sz=H * .80); T[0, 3] += cx; M.put(tpl('nasi', FL), side(a, b, k, c, f(.90), p + .75 * g_, 1.5 * g_) @ np.eye(4) + _dx(cx), STONE); M.put(tpl('fig', FL, False, 2, True), T, {**STONE, 'arch': 'stonel', 'skin': 'stonel', 'cloth': 'stonel'})
            z += bh
    # passage: lintels, ceiling, jamb pilasters, great door leaves
    M.box(-dw, dw, -B0 + .5, B0 - .5, dh, base_h, '@granite', bottom=True); M.box(-dw - .2, dw + .2, -B0 - .35, B0 + .35, dh, dh + 1.1, '@granite', bottom=True); M.box(-dw - .5, dw + .5, -B0 - .6, B0 + .6, base_h - 1.2, base_h, '@granite', bottom=True)
    M.grid([[(-dw, -B0 - .36, dh + 1.1), (dw, -B0 - .36, dh + 1.1)], [(-dw, -B0 - .36, base_h - 1.2), (dw, -B0 - .36, base_h - 1.2)]], 'S:stone', smooth=False); M.grid([[(dw, B0 + .36, dh + 1.1), (-dw, B0 + .36, dh + 1.1)], [(dw, B0 + .36, base_h - 1.2), (-dw, B0 + .36, base_h - 1.2)]], 'S:stone', smooth=False)
    M.box(-dw, dw, -B0, B0, -.4, .12, '@granite')
    for q in (-1, 1):
        for y in np.linspace(-B0 + 1.2, B0 - 1.2, [5, 3, 2][L]): M.box(q * dw - .55, q * dw + .55, y - .45, y + .45, .1, dh, '@granite')
        M.box(q * (dw - .35) - .14, q * (dw - .35) + .14, -1.4, 1.4 + dw * .5, .1, dh - .6, 'brown')
    M.slab([(-A0 - .2, -B0 - .2), (A0 + .2, -B0 - .2), (A0 + .2, B0 + .2), (-A0 - .2, B0 + .2)], base_h - .02, '@granite')
    # ---- stucco storeys ----
    N = tiers; ws = [1.16 - .32 * i / max(N - 1, 1) for i in range(N)]; hh = np.array(ws) / sum(ws) * (z_top - base_h); zs = base_h + np.concatenate([[0], np.cumsum(hh)]); zt = z_top
    dim = lambda z: tuple(p1 + (p0 - .6 - p1) * max(0, 1 - (z - base_h) / (zt - base_h)) ** curve for p0, p1 in ((A0, A1), (B0, B1)))
    for i in range(N):
        z, h = zs[i], hh[i]; a, b = dim(z); a2, b2 = dim(z + h); c = pal[i % len(pal)]; dwn = max(.9, a * .075)
        kx = max(.5, a - a2); a -= .25; b -= .25; bw = a * .15
        pj = [(-a * .86, a * .12, .30), (-a * .55, a * .10, .35), (0, a * .24, .75), (a * .55, a * .10, .35), (a * .86, a * .12, .30)]; bay = [(-b * .74, b * .22, .30), (0, b * .30, .55), (b * .74, b * .22, .30)]
        pl = plan(a, b, pj, bay); f = lambda t: z + h * t; wt = .54
        pr = [(.30, f(0), 'S:lotus', False), (.42, f(.05), 'S:scroll' if L < 2 else 'S:gana', False), (.12, f(.09), ps if (L == 2 or soft or i % 2 == 0) else c['wall'], False), (0, f(wt), 'S:scroll', False)] + kapota(min(.85, h * .23), h * .17, f(wt), c['eave'], strip='kudu')[(1 if L < 2 else 0):] + [(-.1, f(wt + .17), gs if L == 2 or vivid else 'S:kudu', False), (-.35, f(.93), c['wall'], False), (-.35, f(1.0), c['wall'], False), (-1.2, f(1.0) + .02, c['wall'], False)]
        if L == 2: pj = pj[2:3]; bay = bay[1:2]; pl = plan(a, b, pj, bay); pr = [(.36, f(0), 'S:lotus', False), (.1, f(.09), ps, False), (0, f(wt), c['eave'], False), (.85, f(wt + .03), 'S:kudu', False), (.1, f(wt + .17), gs, False), (-.35, f(1), c['wall'], False), (-1.2, f(1) + .02, c['wall'], False)]
        M.loft(pl, pr)
        zl = f(.09); H = h * (wt - .09); zr = f(wt + .165); sh = h * (1 - wt - .165) + h * .13
        for k in range(4):
            W_ = [a, b, a, b][k]; items = pj if k % 2 == 0 else bay; pout = lambda t: max([p for cc, w, p in items if abs(t - cc) < w - .05] or [0]); P = lambda t, zz, o=0., **kw: side(a, b, k, t, zz, pout(t) + o, **kw)
            # pilasters at bay edges
            for cc, w, p in (items if L < 2 else []):
                for e in (-1, 1):
                    for d in ((.1, .75) if L_ == 0 and w > 1.6 else (.1,)): M.put(tpl('pil', T1), side(a, b, k, cc + e * (w - d - .05), zl, p + .02, sx=2.2, sy=2.2, sz=H), dict(shaft=c['pil'], cap=c['trim'], gold=c['acc']))
            # central opening with guardians
            D_ = dwn if k % 2 == 0 else dwn * .72; cp = items[len(items) // 2][2]
            T = lambda dx0, dx1, y0, y1, z0, z1, tag, **kw: _sbox(M, a, b, k, cp, dx0, dx1, y0, y1, z0, z1, tag, **kw)
            T(-D_, D_, .02, .05, zl, zl + H * .80, 'black'); L < 2 and (T(-D_ - .22, -D_, 0, .30, zl, zl + H * .84, c['trim']), T(D_, D_ + .22, 0, .30, zl, zl + H * .84, c['trim']), T(-D_ - .4, D_ + .4, 0, .42, zl + H * .82, zl + H * .93, c['acc']))
            fs = H * (.92 if k % 2 == 0 else .82)
            for e in ((-1, 1) if L < 2 else ()): M.put(tpl('fig', FL, False, 4, L_ == 0), P(e * (D_ + .30 + fs * .22), zl, .28, s=fs), figc(soft))
            # standing figures between pilasters
            step = [1.5, 2.2, 99][L] / dense; n = int(W_ * 2 / step)
            for j in range(n):
                t = -W_ + (j + .5) * 2 * W_ / n
                if abs(t) < D_ + fs * .6: continue
                if soft and j % 2: M.put(tpl('pil', T1), P(t, zl, .02, sx=2., sy=2., sz=H), dict(shaft=c['pil'], cap=c['trim'], gold=c['acc'])); continue
                s_ = H * R.uniform(.70, .86); seat = R.random() < .22; M.put(tpl('fig', T1, seat, 2, L_ == 0 and R.random() < .5), P(t, zl, .16, s=s_ * (1.15 if seat else 1)), figc(soft))
            # kudu windows along the cornice
            n = max(3, int(W_ * 2 / ([2.5, 3.8, 9][L]))); 
            if L < 2:
                for j in range(n): t = -W_ + (j + .5) * 2 * W_ / n; M.put(tpl('nasi', T1), P(t, f(wt + .03), .74, s=h * .17), dict(arch=c['acc'], inner=c['deep'], gold='gold', skin=R.choice(SKIN[:6])))
            # hara: miniature shrines standing on the cornice
            sc = sh / 1.75; roofs = c['roof']
            if k % 2 == 0:
                for e in (-1, 1): M.put(tpl('kuta', T1), side(a, b, k, e * (a - sc * .42), zr, -sc * .30, sc * 1.02), dict(trim=c['trim'], body=c['wall2'], pil=c['pil'], eave=c['eave'], roof=roofs[0], gold=c['acc'], inner=c['deep'], fin='gold'))
            M.put(tpl('shala', FL if k % 2 == 0 else T1, 2.6 if k % 2 == 0 else 1.7), side(a, b, k, 0, zr - .05, cp + sc * -.18, sc * 1.22), dict(trim=c['trim'], body=c['deep'], pil=c['pil'], eave=c['eave'], roof=roofs[1], gold=c['acc'], inner='navy', fin='gold'))
            mids = [e * a * .55 for e in (-1, 1)] if k % 2 == 0 else ([e * b * .56 for e in (-1, 1)] if b > 4.2 else [])
            for t in mids: M.put(tpl('shala', T1, 1.5), side(a, b, k, t, zr - .03, -sc * .16, sc), dict(trim=c['trim'], body=c['wall2'], pil=c['pil'], eave=c['eave'], roof=roofs[2 % len(roofs)], gold=c['acc'], inner=c['deep'], fin='gold'))
            # figures filling the gaps of the hara
            n = int(W_ * 2 / ([1.15, 1.9, 99.][L] / dense)); busy = [(0, sc * (1.75 if k % 2 == 0 else 1.2))] + [(t, sc * .9) for t in mids] + ([(e * a, sc * 1.) for e in (-1, 1)] if k % 2 == 0 else [(e * b, sc * .7) for e in (-1, 1)])
            for j in range(n):
                t = -W_ + (j + .5) * 2 * W_ / n
                if any(abs(t - q) < w for q, w in busy): continue
                s_ = sh * R.uniform(.62, .86); M.put(tpl('fig', T1, R.random() < .45, 2, False), side(a, b, k, t, zr, -.12, s_), figc(soft))
            if L_ == 0 and vivid:  # small attendants on the cornice nose
                n = int(W_ * 2 / 2.4)
                for j in range(n): t = -W_ + (j + R.uniform(.3, .7)) * 2 * W_ / n; M.put(tpl('fig', 1, True, 2, False), P(t, f(wt + .17), .15, s=h * .20), figc(soft))
    # ---- wagon roof ----
    a, b = A1 - .1, B1 - .1; c = pal[-1]; z = z_top; nb = roof_h * .22
    M.loft(plan(a, b, [(0, a * .28, .4)], []), [(.35, z, 'S:lotus', False), (.35, z + nb * .3, 'S:panel' if vivid else c['wall'], False), (0, z + nb * .95, 'S:dentil', False)] + kapota(.8, nb * .5, z + nb, c['eave'])[1:] + [(-1, z + nb * 1.52, c['wall'], False)])
    z0 = z + nb * 1.45; rh = roof_h - nb * 1.45; n = [22, 12, 6][L_]; t = np.linspace(0, 1, n + 1); bb = b + .55
    sy = -bb * np.cos(math.pi * t) * (1 + .16 * np.sin(math.pi * np.minimum(1, 2 * np.minimum(t, 1 - t)))); sz = z0 + rh * np.sin(math.pi * t) ** .78; aa = a + .1
    xs = np.linspace(aa, -aa, [15, 9, 3][L_]); M.grid([[(x, y, q) for y, q in zip(sy, sz)] for x in xs], c['roof'][0], smooth=True)
    for x in np.linspace(-aa * .94, aa * .94, [13, 7, 0 if L == 2 else 5][L_]):  # ribs
        w = .22; o = [(y * 1.02, q + .10) for y, q in zip(sy, sz)]; M.grid([[(x + w, y, q) for y, q in o], [(x - w, y, q) for y, q in o]], c['acc'], smooth=True); M.grid([[(x - w, y, q) for y, q in o], [(x - w, y * .97, q - .2) for y, q in o]], c['trim']); M.grid([[(x + w, y * .97, q - .2) for y, q in o], [(x + w, y, q) for y, q in o]], c['trim'])
    M.box(-aa - .3, aa + .3, -.42, .42, z0 + rh - .15, z0 + rh + .28, c['trim'], c['acc'])
    for e in (-1, 1):  # great end gables: nested horseshoes with a fringe of leaves and a guardian face
        k = 1 if e > 0 else 3; s_ = rh; w = bb * 2.32
        M.put(tpl('nasi', FL), side(aa, b, k, 0, z0 - rh * .12, .25, sx=w, sy=3.2, sz=rh * 1.16), dict(arch=c['acc'], inner=c['deep'], gold='gold', skin='green'))
        if L < 2:
            M.put(tpl('nasi', FL), side(aa, b, k, 0, z0 - rh * .06, .55, sx=w * .72, sy=2.6, sz=rh * .86), dict(arch='rose' if vivid else 'salmon', inner=c['deep'], gold='gold', skin='turq')); M.put(tpl('fig', FL, True, 4, True), side(aa, b, k, 0, z0 - .1, .75, s=rh * .55), figc(soft))
            m = [15, 9, 9][L_]
            for j in range(m): an = math.pi * (j + .5) / m; px, pz = w * .52 * math.cos(an), z0 + rh * .28 + rh * .74 * math.sin(an); M.put(tpl('fig', FL, False, 2, False) if j % 2 == 0 and L_ == 0 else tpl('kal', T1), side(aa, b, k, px, pz - .1, .05, s=rh * (.20 if j % 2 == 0 else .13)), {**figc(soft), 'fin': c['acc']})
    for k in (0, 2):  # dormers on the long sides
        for t_, sc in ((0, .82), (-a * .52, .58), (a * .52, .58)):
            if L == 2 and t_: continue
            M.put(tpl('nasi', FL), side(a, bb, k, t_, z0 + .1, .18, sx=rh * sc, sy=2.4, sz=rh * sc * .82), dict(arch=c['acc'], inner=c['deep'], gold='gold', skin=R.choice(SKIN)))
            if L_ == 0: M.put(tpl('fig', 0, True, 4, False), side(a, bb, k, t_, z0 + .1, .42, s=rh * sc * .5), figc(soft))
    for j in range(kal_n):
        x = -aa * .93 + 2 * aa * .93 * j / (kal_n - 1); M.put(tpl('kal', FL), TR(x, 0, z0 + rh + .22, kal_h), dict(fin='@gold'))
        if L < 2: M.box(x - .09 + .4, x + .09 + .4, -.09, .09, z0 + rh + .25, z0 + rh + .5, '@emit_w')
    M.put(tpl('kuta', 2), TR(aa * .5, 0, z0 + rh + 1.0, .22), {'*': '@emit_r'})
    # strings of festival lamps down the corners and round the door (small emissive bulbs)
    if L < 2:
        for i in range(N):
            a_, b_ = dim(zs[i]); 
            for k in range(4):
                for t_ in np.linspace(-.92, .92, [7, 4][L] if k % 2 == 0 else [4, 2][L]): M.put(tpl('pil', 2), side(a_, b_, k, t_ * (a_ if k % 2 == 0 else b_), zs[i] + hh[i] * .72, .62, sx=1.6, sy=1.6, sz=.16), {'*': '@emit_w'})
    return z0 + rh + .22 + kal_h
def _dx(x): m = np.zeros((4, 4)); m[0, 3] = x; return m
def _sbox(M, a, b, k, out, x0, x1, y0, y1, z0, z1, tag):
    """box on a side: x along the face, y outward"""
    T = side(a, b, k, 0, 0, out); p = [T @ np.array([x, -y, z, 1]) for x, y, z in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]; A = np.array(p)[:, :2]
    d1, d2 = A[1] - A[0], A[2] - A[1]
    if d1[0] * d2[1] - d1[1] * d2[0] < 0: A = A[::-1]
    for i in range(4): j = (i + 1) % 4; M.grid([[(*A[i], z0), (*A[j], z0)], [(*A[i], z1), (*A[j], z1)]], tag, smooth=False)
    M.slab(A, z1, tag)

def P_(wall, wall2, eave, trim, pil, acc, deep, roof): return dict(wall=wall, wall2=wall2, eave=eave, trim=trim, pil=pil, acc=acc, deep=deep, roof=roof)
PAL_SRI = [P_('pcream', 'ppink', 'ppeach', 'whitew', 'pyellow', 'yellow', 'turq', ['aqua', 'salmon', 'aqua']), P_('pblue', 'pcream', 'pyellow', 'whitew', 'pcream', 'salmon', 'blue', ['salmon', 'mint', 'pyellow']), P_('ppink', 'pmint', 'pcream', 'whitew', 'pyellow', 'yellow', 'peacock', ['mint', 'sky', 'mint']), P_('pmint', 'ppeach', 'ppink', 'pcream', 'whitew', 'ochre', 'turq', ['pyellow', 'aqua', 'salmon'])]
PAL_MEE = [P_('turq', 'blue', 'terracotta', 'yellow', 'cream', 'gold', 'navy', ['green', 'orange', 'blue']), P_('blue', 'crimson', 'ochre', 'cream', 'mint', 'rose', 'dkgreen', ['terracotta', 'green', 'turq']), P_('green', 'peacock', 'rose', 'yellow', 'cream', 'orange', 'ultramarine', ['blue', 'chilli', 'green'])]
PAL_GEN = [P_('pcream', 'turq', 'terracotta', 'pyellow', 'pcream', 'yellow', 'blue', ['green', 'terracotta', 'turq']), P_('aqua', 'rose', 'ochre', 'pcream', 'pyellow', 'orange', 'navy', ['blue', 'green', 'salmon'])]

def b_srirangam(M): return gopuram(M, 25.3, 14.8, 14.95, 4.9, 17., 11, 61.2, 7.6, 13, 3.12, PAL_SRI, curve=1.08, door=(3.6, 12.5), dense=.62, vivid=False)
def b_meenakshi(M): return gopuram(M, 16.5, 10.2, 9.2, 3.7, 10.5, 9, 43.8, 6.4, 9, 1.75, PAL_MEE, curve=1.42, door=(2.5, 7.6), dense=1.08)
def b_small(M): return gopuram(M, 7.6, 5.0, 4.5, 2.1, 5.2, 6, 20.6, 3.8, 7, 1.15, PAL_GEN, curve=1.15, door=(1.6, 4.0), dense=.6, base_levels=1, lite=True)

from lm_tamil_more import *
import lm_tamil_more as More
BUILD = dict(rajagopuram_srirangam=b_srirangam, meenakshi_gopuram=b_meenakshi, gopuram_small=b_small, rockfort_trichy=lambda M: More.b_rockfort(M, sys.modules[__name__]), temple_village=lambda M: More.b_temple(M, sys.modules[__name__]), church_village=lambda M: More.b_church(M, sys.modules[__name__]), mosque_small=lambda M: More.b_mosque(M, sys.modules[__name__]))
POS = dict(rajagopuram_srirangam=0, meenakshi_gopuram=150, gopuram_small=240, rockfort_trichy=460, temple_village=680, church_village=780, mosque_small=860)

def flood(name, x):
    """Night floodlighting that gets baked into the lamp channel."""
    def up(px, py, pz, tx, ty, tz, w, col=(1, .74, .42), spot=1.5, size=.6): d = Vector((tx - px, ty - py, tz - pz)); lamp('SPOT', (x + px, py, pz), w, col, size, tuple(d.to_track_quat('-Z', 'Y').to_euler()), spot=spot)
    def ring(a, b, h, w, col, dist, spot=1.5):
        for q in (-1, 1):
            for t in (-.55, .55): up(a * t, q * (b + dist), 1., a * t * .6, 0, h * .55, w, col, spot)
            up(q * (a + dist), 0, 1., 0, 0, h * .5, w * .9, col, spot)
    if name == 'rajagopuram_srirangam': ring(25, 15, 70, 520000, (1, .80, .52), 34, 1.6); ring(25, 15, 24, 60000, (1, .66, .34), 12, 2.2); [lamp('POINT', (x, y, 7), 2500, (1, .7, .4), .5) for y in (-9, 0, 9)]
    if name == 'meenakshi_gopuram': ring(16.5, 10, 50, 270000, (1, .84, .60), 25, 1.6); ring(16.5, 10, 16, 26000, (1, .68, .36), 9, 2.2); [lamp('POINT', (x, y, 5), 1200, (1, .7, .4), .5) for y in (-6, 0, 6)]
    if name == 'gopuram_small': ring(7.6, 5, 25, 60000, (1, .80, .5), 13, 1.7); lamp('POINT', (x, 0, 3), 350, (1, .7, .4), .3)
    if name in More.FLOOD: More.FLOOD[name](x, up, ring)

def main():
    global L
    a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d; lv = opt('--level', 'all'); only = opt('--only'); names = [only] if only else list(BUILD)
    for L_ in ([0, 1, 2] if lv == 'all' else [int(lv)]):
        L = L_; reset(5); objs = []; ex = []
        for n in names:
            R.seed(sum(map(ord, n))); M = Mesh(); top = BUILD[n](M); o = M.build(n + '_mesh'); o.location.x = POS[n]; zz = [v.co.z for v in o.data.vertices]; print(f'  {n}: top {max(zz):.1f} m', 'x', max(abs(v.co.x) for v in o.data.vertices)); objs.append(o)
        objs = [apply(o) for o in objs]
        if '--shots' in a and L == 0:
            import lm_tamil_shots; lm_tamil_shots.run(POS, a)
            if '--only-shots' in a: return
        if '--nobake' not in a:
            for n in names: flood(n, POS[n])
            bake_light(objs, samples=[24, 24, 24][L], smooth_iters=1)
        for n, o in zip(names, objs):
            e = link(bpy.data.objects.new(n, None)); e.location = (POS[n], 0, 0); o.data.transform(Matrix.Translation((-POS[n], 0, 0))); o.parent = e; ex += [e, o]
        export('lm_tamil' + ('' if L == 0 else f'_l{L}'), ex)
if __name__ == '__main__': main()
