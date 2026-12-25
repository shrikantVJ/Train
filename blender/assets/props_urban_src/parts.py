"""Facade vocabulary: windows, grilles, balconies, AC units, clothes, pipes, roofs. Everything takes a mesh builder and a wall frame."""
from core import *
NEAR = 9.5  # real grille bars below this height, masked cards above

def pane_name(key, lit): r = rng(*key, 'pane'); k = r.randrange(32); return f'w{k + (32 if r.random() < lit else 0)}'
def grille(m, fr, a0, a1, b0, b1, d, near, col='iron', dx=.14):
    """Projecting box grille (d>0) or flat grille (d=0)."""
    P = sw(col); K = cell('kgrille', 'K', 0)
    if m.lv == 2: return
    if near:
        n = max(3, round((a1 - a0) / dx)); r = .0085
        for i in range(n + 1): a = a0 + (a1 - a0) * i / n; m.bar(fr.p(a, b0, d + .02), fr.p(a, b1, d + .02), r, P)
        k = 3 if b1 - b0 < 1.6 else 5
        for i in range(k + 1):
            b = b0 + (b1 - b0) * i / k; R = r * (1.9 if i in (0, k) else 1.2)
            if d: m.path([fr.p(a0, b, 0), fr.p(a0, b, d + .02), fr.p(a1, b, d + .02), fr.p(a1, b, 0)], R, P)
            else: m.bar(fr.p(a0, b, .02), fr.p(a1, b, .02), R, P)
        if d:
            for a in (a0, a1):
                for t in (.33, .66): m.bar(fr.p(a, b0, d * t), fr.p(a, b1, d * t), r, P)
            for i in range(1, n, 2): a = a0 + (a1 - a0) * i / n; m.bar(fr.p(a, b1, 0), fr.p(a, b1, d), r, P)
    else:
        m.quad(fr, a0, a1, b0, b1, d + .03, K)
        if d:
            for a in (a0, a1): m.free([fr.p(a, b0, 0), fr.p(a, b0, d + .03), fr.p(a, b1, d + .03), fr.p(a, b1, 0)], cell('kgrille', 'K', 0))
    if d and m.lv == 0: m.box(fr, a0 - .02, a1 + .02, b0 - .03, b0, 0, d + .03, sw('galv' if col == 'white' else 'rust2'))
def cloth(m, fr, a, b, w, h, c, name, seg=3):
    if m.lv == 2: return
    seg = seg if m.lv == 0 and fr.p(a, b, c)[2] < NEAR + 3 else 1; P = cell(name); r = rng(name, a, b); q = [(i / seg, r.uniform(-.05, .05), r.uniform(.94, 1.04)) for i in range(seg + 1)]
    for (t0, o0, l0), (t1, o1, l1) in zip(q, q[1:]):
        pts = [fr.p(a + w * t0, b - h * l0, c + o0), fr.p(a + w * t1, b - h * l1, c + o1), fr.p(a + w * t1, b, c), fr.p(a + w * t0, b, c)]
        m.free(pts, P, two=True, uvs=[P.uv(t0, 0, 1, 1), P.uv(t1, 0, 1, 1), P.uv(t1, 1, 1, 1), P.uv(t0, 1, 1, 1)])
def washing(m, fr, a0, a1, b, c, key, fill=.8, line=True):
    r = rng(*key, 'wash'); a = a0 + .05
    if line and m.lv == 0: m.bar(fr.p(a0, b, c), fr.p(a1, b, c), .006, sw('cream'))
    while a < a1 - .35:
        w = r.uniform(.3, .75); w = min(w, a1 - a)
        if r.random() < fill: cloth(m, fr, a, b, w, r.uniform(.45, 1.0) if w < .6 else r.uniform(.8, 1.25), c, f'cloth{r.randrange(16)}')
        a += w + r.uniform(.03, .15)
def acunit(m, fr, a, b, key):
    if m.lv == 2: return
    r = rng(*key, 'ac'); P = sw('plast' if r.random() < .6 else 'white'); m.box(fr, a, a + .82, b, b + .55, .1, .42, P, ch=.02, front=cell(f'ac{r.randrange(2)}'), skip='b' if m.lv or b > NEAR + 3 else '')
    if m.lv == 0 and b < NEAR + 3:
        for x in (a + .12, a + .7): m.box(fr, x - .02, x + .02, b - .05, b, 0, .44, sw('iron')); m.bar(fr.p(x, b - .32, 0), fr.p(x, b - .03, .4), .012, sw('iron'))
        m.path([fr.p(a + .8, b + .2, .2), fr.p(a + .95, b + .18, .12), fr.p(a + .98, b + .9, .05), fr.p(a + .9, b + 1.05, -.02)], .022, sw('white'), 5)
        m.path([fr.p(a + .5, b + .02, .2), fr.p(a + .52, b - .5, .06), fr.p(a + .5, b - r.uniform(.8, 1.4), .04)], .008, sw('grey'))
def pot(m, fr, a, b, c, key, s=1.):
    if m.lv == 2: return
    r = rng(*key, 'pot'); p = fr.p(a, b, c); m.rev(p, [(.07 * s, 0), (.1 * s, .17 * s), (.115 * s, .18 * s), (.115 * s, .21 * s), (.09 * s, .2 * s)], 8 if m.lv == 0 else 5, sw(r.choice(['pot', 'terra', 'white', 'black']))); h = r.uniform(.4, .75) * s; K = cell('kleaf', 'K', 0)
    for k in range(2): t = k * 1.57 + r.random(); x = np.array((math.cos(t), math.sin(t), 0)) * h * .5; q = p + np.array((0, 0, .1 * s)); z = np.array((0, 0, h)); m.free([q - x, q + x, q + x + z, q - x + z], K, n=(0, 0, 1.) if k else None)
def dish(m, p, yaw, s=.32):
    p = np.array(p, float); 
    if m.lv == 2: return
    m.bar(p, p + (0, 0, .5), .02, sw('galv')); c = p + (0, 0, .6); d = np.array((math.cos(yaw) * .75, math.sin(yaw) * .75, .66)); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d); n = 12 if m.lv == 0 else 7; R = [c + (a * math.cos(t) + b * math.sin(t)) * s + d * .09 for t in (2 * math.pi * k / n for k in range(n))]; P = sw('plast')
    for k in range(n): m.free([c, R[k], R[(k + 1) % n]], P, two=True)
    if m.lv == 0: m.bar(c, c + d * s * 1.1, .008, P); m.box(Fr(c + d * s * 1.1, a, b, d), -.03, .03, -.03, .03, -.05, .03, sw('grey'))
def btank(m, p, s=1., col='tank'):
    """Ribbed plastic water tank, about 1000 litres at s=1."""
    P = sw(col); n = (20, 10, 6)[m.lv]; r = .55 * s; h = 1.15 * s; pr = [(r * .97, 0)]
    if m.lv == 0:
        for k in range(5): z = h * (.08 + k * .17); pr += [(r, z), (r, z + h * .1), (r * .95, z + h * .12), (r * .95, z + h * .15)]
    else: pr += [(r, .05), (r, h * .85)]
    pr += [(r * .85, h * .95), (r * .4, h * 1.08), (r * .38, h * 1.16), (0.01, h * 1.17)]; m.rev(p, pr, n, P)
def pipe(m, fr, a, z0, z1, H, c=.1, r=.055, col='pvc', col2=None):
    if m.lv == 2: return
    m.bar(fr.p(a, z0, c), fr.p(a, z1, c), r, sw(col), 8 if m.lv == 0 and z1 < 30 else 6 if m.lv == 0 else 4)
    if m.lv == 0:
        z = z0 + .4
        while z < min(z1, NEAR + 6): m.bar(fr.p(a, z, c), fr.p(a, z + .12, c), r * 1.3, sw(col), 8); m.box(fr, a - .015, a + .015, z + .03, z + .07, 0, c, sw('iron')); z += H
def ladder(m, p, q, w=.38, step=.3, col='iron'):
    if m.lv == 2: return
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); h = np.cross(d, (d[1], -d[0], 0) if abs(d[2]) < L * .999 else (1, 0, 0)); h /= np.linalg.norm(h); h[2] = 0; h /= np.linalg.norm(h); P = sw(col)
    for s_ in (-.5, .5): m.bar(p + h * w * s_, q + h * w * s_, .02, P)
    if m.lv == 0:
        for k in range(1, int(L / step)): c = p + d * k * step / L; m.bar(c - h * w / 2, c + h * w / 2, .012, P)

def window(m, fr, uc, z, sill, w, h, key, st, kind='W'):
    a0, a1, b0, b1 = uc - w / 2, uc + w / 2, z + sill, z + sill + h; r = rng(*key, 'win'); near = m.lv == 0 and z < NEAR; dp = .16
    m.pane(fr, a0, a1, b0, b1, pane_name(key, st['lit']), dp, rng(*key, 'fr').choice(['alu', 'white', 'brown']) if near else None)
    if m.lv == 2: return
    B = st['band']
    if m.lv == 0: m.box(fr, a0 - .08, a1 + .08, b0 - .07, b0, -.02, .07, B, ch=.012, skip='b')
    if st.get('chajja', 1): # weather shade over the window
        d = .5; t = .08; y = b1 + .06
        if m.lv == 0: m.box(fr, a0 - .18, a1 + .18, y, y + t, 0, d, B, ch=.015, skip='b')
        else: m.box(fr, a0 - .18, a1 + .18, y, y + t, 0, d, B, skip='blr')
    if kind == 't': return
    g = r.random(); gp = st.get('grille', .6); col = r.choice(['iron', 'iron', 'white', 'rust', 'brown', 'dgrey'])
    if g < gp:
        bx = g < gp * .62; d = r.choice((.38, .45)) if bx else 0; e = .06 if bx else 0
        grille(m, fr, a0 - e, a1 + e, b0 - e, b1 + (.02 if bx else 0), d, near, col)
        if bx and m.lv == 0:
            r2 = rng(*key, 'bx'); q = r2.random()
            if q < .35: [pot(m, fr, a0 + .2 + k * .35, b0 - .05, .22, (*key, k), .8) for k in range(r2.randint(1, 3))]
            elif q < .7: washing(m, fr, a0, a1, b1 - .12, .24, key, .75)
            elif q < .85: m.box(fr, a0 + .1, a0 + .6, b0 - .03, b0 + .32, .06, .36, sw(r2.choice(['cream', 'brown', 'bluedrum', 'red'])), ch=.01)
    if r.random() < st.get('ac', .3): acunit(m, fr, a1 - .5 if g < gp else a0 + .1, b0 - .95 if sill > .8 else b1 + .3, key)
    elif g >= gp and r.random() < .4 and m.lv < 2: # clothes on a bracket line below the window
        washing(m, fr, a0 - .1, a1 + .1, b0 - .1, .42, key, .85)
        if m.lv == 0: [m.bar(fr.p(a, b0 - .1, 0), fr.p(a, b0 - .1, .5), .01, sw('iron')) for a in (a0 - .1, a1 + .1)]
def railing(m, fr, a0, a1, b0, b1, c, near, col='iron', kind='bars'):
    P = sw(col)
    if m.lv == 2: m.quad(fr, a0, a1, b0, b1, c, cell('krail', 'K', 0)); return
    if kind == 'glass': m.box(fr, a0, a1, b0 + .05, b1 - .04, c - .01, c + .01, sw('sky')); m.box(fr, a0, a1, b1 - .05, b1, c - .03, c + .03, sw('silver'), ch=.01); return
    if near:
        n = max(2, round((a1 - a0) / .13)); [m.bar(fr.p(a0 + (a1 - a0) * i / n, b0 + .06, c), fr.p(a0 + (a1 - a0) * i / n, b1, c), .009, P) for i in range(n + 1)]
        m.box(fr, a0, a1, b1 - .02, b1 + .025, c - .03, c + .03, P, ch=.008); m.bar(fr.p(a0, b0 + .08, c), fr.p(a1, b0 + .08, c), .013, P)
    else: m.quad(fr, a0, a1, b0, b1, c, cell('krail', 'K', 0)); m.box(fr, a0, a1, b1 - .02, b1 + .025, c - .03, c + .03, P, skip='lr')
def balcony(m, fr, uc, z, H, w, d, key, st, enclosed, W):
    """Projecting balcony. Returns the opening to cut in the wall behind it."""
    if st.get('balw'): W = wall(st['balw'], 'heavy' if W else 'clean', uc, z - 1.2)
    a0, a1 = uc - w / 2, uc + w / 2; B = st['band']; r = rng(*key, 'balc'); near = m.lv == 0 and z < NEAR
    m.box(fr, a0, a1, z - .12, z + .03, 0, d, B, ch=.02, skip='b')
    if enclosed:
        ph = z + .95; e = .05; m.box(fr, a0, a1, z + .03, ph, d - .1, d, W, ch=.012, skip='d'); 
        for a in (a0, a1 - .1): m.box(fr, a, a + .1, z + .03, ph, 0, d - .1, W, skip='bfd')
        n = 2 if w < 3 else 3; t = z + H - .3; nm = pane_name(key, st['lit']); top = z + H - .12
        for i in range(n): m.quad(fr, a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, ph, top, d - .06, cell(nm if i else pane_name((*key, i), st['lit']), 'E'))
        f1 = Fr(fr.p(a0 + .03, 0, 0), fr.w, fr.v, -fr.u); f2 = Fr(fr.p(a1 - .03, 0, d), -fr.w, fr.v, fr.u)
        for f in (f1, f2): m.quad(f, .0, d - .05, ph, top, 0, cell(nm, 'E'))
        if m.lv == 0:
            m.box(fr, a0 - .04, a1 + .04, ph, ph + .05, d - .14, d + .04, B, ch=.012)
            for i in range(n + 1): a = min(max(a0 + (a1 - a0) * i / n, a0 + .03), a1 - .03); m.box(fr, a - .03, a + .03, ph, top, d - .08, d - .02, sw('alu'), skip='bud')
        if r.random() < st.get('grille', .6): grille(m, fr, a0, a1, ph, top, d + .02 if not near else d, near, r.choice(['iron', 'white', 'brown', 'dgrey'])) if m.lv < 2 else None
        if r.random() < .5: washing(m, fr, a0 + .1, a1 - .1, ph - .05 if r.random() < .5 else top - .1, d + .12, key, .8, True)
        if r.random() < st.get('ac', .3): acunit(m, fr.at(0, 0, d), a0 + .2, z + .2, key)
        return None
    m.pane(fr, uc - .95, uc + .95, z + .05, z + 2.2, f'slide{r.choice((0, 1, 3)) if r.random() < st["lit"] else 2}', .16)
    k = st.get('rail', 'bars')
    if k == 'wall': m.box(fr, a0, a1, z + .03, z + .95, d - .1, d, W, ch=.015, skip='d'); [m.box(fr, a, a + .1, z + .03, z + .95, 0, d - .1, W, skip='bfd') for a in (a0, a1 - .1)]; m.lv == 0 and m.box(fr, a0 - .03, a1 + .03, z + .95, z + 1., d - .14, d + .04, B, ch=.012)
    else:
        railing(m, fr, a0, a1, z + .03, z + 1.05, d - .05, near, st.get('railc', 'iron'), k)
        for a, s_ in ((a0 + .04, 1), (a1 - .04, -1)): railing(m, Fr(fr.p(a, 0, 0), fr.w, fr.v, fr.u * -s_), 0, d - .05, z + .03, z + 1.05, 0, near, st.get('railc', 'iron'), k)
    if r.random() < .75: washing(m, fr, a0 + .1, a1 - .1, z + 2.1, d * .6, key, .7)
    if r.random() < .5: [pot(m, fr, a0 + .3 + i * .4, z + .03, d - .3, (*key, i), 1.1) for i in range(r.randint(1, 4))]
    return (uc - .95, uc + .95, z + .05, z + 2.2)

def storey(m, fr, a0, a1, z, H, bays, key, st):
    """One storey of one wall segment. bays = [(u, type)]: W w t windows, B open balcony, E enclosed balcony, J stair jali, D door, S rolling shutter."""
    r = rng(*key, 'row'); row = r.choices(('heavy', 'patch', 'clean'), st.get('rows', (4, 2, 2)))[0]; off = r.uniform(0, 16); W = wall(st['wall'], st.get('row0', row) if z < .5 else row, off, z); hs = []
    for i, (uc, t) in enumerate(bays):
        k = (*key, i)
        if t in 'Ww': w, h, s = (1.55, 1.3, .9) if t == 'W' else (1.1, 1.25, .95); hs.append((uc - w / 2, uc + w / 2, z + s, z + s + h)); window(m, fr, uc, z, s, w, h, k, st, t)
        elif t == 't': hs.append((uc - .3, uc + .3, z + 1.55, z + 2.1)); window(m, fr, uc, z, 1.55, .6, .55, k, {**st, 'lit': .3}, t)
        elif t in 'BE':
            h = balcony(m, fr, uc, z, H, st.get('bw', 2.7), st.get('bd', 1.2), k, st, t == 'E', W); h and hs.append(h)
        elif t == 'J': hs.append((uc - .7, uc + .7, z + .9, z + 2.3)); m.quad(fr, uc - .7, uc + .7, z + .9, z + 2.3, -.12 if m.lv < 2 else 0, cell('jali'))
        elif t == 'D':
            hs.append((uc - .5, uc + .5, z + .02, z + 2.12)); m.quad(fr, uc - .5, uc + .5, z + .02, z + 2.12, -.12 if m.lv < 2 else 0, cell(f'door{r.randrange(8)}'))
            if m.lv < 2: m.box(fr, uc - .8, uc + .8, z + 2.2, z + 2.29, 0, .7, st['band'], ch=.015, skip='b')
    m.holes(fr, a0, a1, z, z + H, hs, W, .16)
    if z > .5: m.box(fr, a0, a1, z - .11, z + .11, 0, st.get('bandd', .055), st['band'], ch=.018, skip='blr' if m.lv else 'b')
def facade(m, fr, segs, floors, z0, H, key, st, ground=None):
    top = z0 + floors * H
    for si, (a0, a1, off, bays) in enumerate(segs):
        f = fr.at(0, 0, off); s2 = {**st, **(st.get('segst', {}).get(si, {}))}
        for k in range(floors): storey(m, f, a0, a1, z0 + k * H, H, (ground[si] if ground and k == 0 else bays), (*key, si, k), s2)
        if off > .01:
            for k in range(floors):
                W = wall(s2['wall'], 'heavy' if k % 3 else 'patch', si * 3. + k, z0 + k * H)
                for a, u, w in ((a0, fr.w, -fr.u), (a1, -fr.w, fr.u)): g = Fr(fr.p(a, 0, 0 if w is not None and np.dot(u, fr.w) > 0 else off), u, fr.v, w); m.quad(g, 0, off, z0 + k * H, z0 + k * H + H, 0, W)
            m.quad(Fr(fr.p(a0, top, off), fr.u, -fr.w, fr.v), 0, a1 - a0, 0, off, 0, conc())
def corners(m, L, D, z0, z1, B, w=.32, t=.085):
    if m.lv == 2: return
    for d, x, y, l in (('+x', D / 2, 0, L), ('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)):
        f = side(x, y, d)
        for a, b in ((-l / 2 - t, -l / 2 + w), (l / 2 - w, l / 2 + t)): m.box(f, a, b, z0, z1, 0, t, B, ch=.02, skip='b')
def slab(m, L, D, z, P=None): m.quad(Fr((-D / 2, -L / 2, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, D, 0, L, 0, P or conc())
def roof(m, L, D, z, key, st, tanks=3, room=True, bigtank=True, ph=1.0):
    r = rng(*key, 'roof'); slab(m, L, D, z); W = wall(st['wall'], 'heavy', 3, z + ph - 3.1); B = st['band']
    for d, x, y, l in (('+x', D / 2, 0, L), ('-x', -D / 2, 0, L), ('+y', 0, L / 2, D), ('-y', 0, -L / 2, D)):
        f = side(x, y, d); m.quad(f, -l / 2, l / 2, z, z + ph, 0, W); m.quad(f.at(0, 0, -.13), -l / 2, l / 2, z, z + ph, 0, W, back=True); m.box(f, -l / 2 - .05, l / 2 + .05, z + ph, z + ph + .08, -.18, .06, B, ch=.02) if m.lv < 2 else m.quad(Fr(f.p(-l / 2, z + ph, 0), f.u, -f.w, f.v), 0, l, 0, .15, 0, B)
        m.box(f, -l / 2, l / 2, z - .11, z + .13, 0, .1, B, ch=.02, skip='b') if m.lv < 2 else None
    if room:
        rx, ry = st.get('room', (0, 0)); F = [side(rx + a, ry + b, d) for d, a, b in (('+x', 1.6, 0), ('-x', -1.6, 0), ('+y', 0, 2.2), ('-y', 0, -2.2))]
        for i, f in enumerate(F):
            l = 2.2 if i < 2 else 1.6; W2 = wall(st['wall'], 'patch', i * 4, z); hs = [(-.5, .5, z + .05, z + 2.1)] if i == 1 else []; m.holes(f, -l, l, z, z + 2.7, hs, W2, .1)
            if hs: m.quad(f, -.5, .5, z + .05, z + 2.1, -.1 if m.lv < 2 else 0, cell('door4'))
        m.box(Fr((rx, ry, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -1.9, 1.9, z + 2.7, z + 2.85, -2.5, 2.5, B, ch=.03)
        zt = z + 2.85
        if bigtank: # concrete overhead tank on the stair room
            for sx in (-1.3, 1.3):
                for sy in (-1.8, 1.8): m.box(Fr((rx + sx, ry + sy, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -.14, .14, zt, zt + .6, -.14, .14, conc(), skip='ud')
            m.box(Fr((rx, ry, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -1.6, 1.6, zt + .6, zt + 2.2, -2.1, 2.1, wall(st['wall'], 'heavy', 7, zt - .9), ch=.04); ladder(m, (rx + 1.75, ry + .8, z), (rx + 1.75, ry + .8, zt + 2.3))
            if m.lv == 0: m.box(Fr((rx, ry, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -.35, .35, zt + 2.2, zt + 2.3, -.35, .35, sw('dgrey'), ch=.02)
            m.path([(rx - 1.65, ry + .3, zt + 1.), (rx - 1.75, ry + .3, z + .2), (rx - D * .3, ry + .4, z + .15), (rx - D * .3, L * .46, z + .15)], .05, sw('pvc2'), 6 if m.lv == 0 else 3) if m.lv < 2 else None
    for i in range(tanks):
        x = r.uniform(-D / 2 + 1.2, D / 2 - 1.2); y = r.choice((-1, 1)) * r.uniform(max(3.4, L * .15), L / 2 - 1.2)
        if m.lv < 2: m.box(Fr((x, y, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -.6, .6, z, z + .35, -.6, .6, wall('W_brick', 'brick', i, z), skip='d'); 
        btank(m, (x, y, z + .3), r.choice((1, 1.15, 1.3)), r.choice(['tank', 'tank', 'tank', 'white', 'bluedrum']))
    for i in range(st.get('dishes', 3)): dish(m, (r.uniform(-D / 2 + .4, D / 2 - .4), r.uniform(-L / 2 + .5, L / 2 - .5), z + (0 if i else 0)), 1.9 + r.uniform(-.2, .2))
    if m.lv < 2 and st.get('wash', 1):
        y0 = L * .2; f = Fr((-D * .25, y0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); [m.bar(f.p(a, z, 0), f.p(a, z + 2, 0), .025, sw('iron')) for a in (0, min(5, L * .25))]; washing(m, f, 0, min(5, L * .25), z + 1.9, 0, (*key, 'rw'), .8)
