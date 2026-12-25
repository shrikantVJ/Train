"""lm_bridges: railway bridge kit. Owner: lm_bridges agent.
Nodes (Blender axes; X along track, origin at rail top on track centre at the span start, unless noted):
 truss_span 45.72 m through truss (single track) | plate_girder_span 18.3 m | psc_girder_span 30.5 m | arch_span 12 m (double track, y=0 and y=-5.3)
 pier_well, pier_masonry, trestle: origin at BEARING SEAT level (top), 12 m tall going down | pier_arch: origin at rail top, starts at the arch springing z=-6.9
 abutment: double track, x<=0 is the bank, seat for girders in front.
Seat depth below rail top is in each span's extras: seat (m). Running rails come from the track system; sleepers and guard rails are here (open deck).
Dimensions are typical of Indian practice, approx, not a copy of one structure."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from lm_struct import *
G, OX, WK, RU, BR = 'T_painted_metal__girder', 'T_painted_metal__oxide', 'T_painted_metal__walk', 'T_rust__grime', 'T_cast_iron_grime__bearing'
SEAT = dict(truss=1.95, plate=2.15, psc=3.05)

def lacing(m, p0, p1, w, off, up, mat=G, pitch=None, bw=.055, bt=.01, double=False, riv=True, ends=.3):
    """zigzag flats between two flanges. w = distance between rivet lines (across `side`), off = offset along up."""
    p0, p1 = A(*p0), A(*p1); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; up = unit(A(*up)); sd = unit(np.cross(up, d)); up = np.cross(d, sd); pitch = pitch or w * 1.15; n = max(2, int(round((L - 2 * ends) / pitch))); ps = (L - 2 * ends) / n; P = []
    if LOD > 1: return
    for k in range(n):
        for q in ((0, 1) if double else (0,)):
            s = 1 if (k + q) % 2 else -1; a = p0 + d * (ends + k * ps) + sd * s * w / 2 + up * (off + q * bt); b = p0 + d * (ends + (k + 1) * ps) - sd * s * w / 2 + up * (off + q * bt); e = unit(b - a) * .035; m.bar(a - e, b + e, bw, bt, mat, up); P += [a] if k < n - 1 else [a, b]
    # batten plates
    for t in (ends - .12, L - ends + .12): c = p0 + d * t + up * off; m.pbox(c - d * .11, c + d * .11, w + .1, bt, mat, up, .003)
    if riv and not (abs(up[2]) > .9 and off < 0): P = np.array(P) + up * (bt * (1 if not double else 2) / 2 * np.sign(off or 1)); m.rivets(P, up * np.sign(off or 1), mat, .016, .011)

def rl(p0, p1, pitch): p0, p1 = A(*p0), A(*p1); n = max(1, int(round(np.linalg.norm(p1 - p0) / pitch))); return p0 + (p1 - p0) * ((np.arange(n) + .5) / n)[:, None]

def girder_I(m, p0, p1, h, b, mat=G, segs=4, stiff=None, riv=.16, up=(0, 0, 1), tf=.03, sides=(1, -1), topriv=True):
    """riveted plate girder: web, flange angles, cover plates, stiffener angles, rivets"""
    p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); up = A(*up); sd = unit(np.cross(up, d)); L = np.linalg.norm(p1 - p0); w = .012; a = min(.11, b * .42)
    zi = h / 2 - tf - a * .9; m.sweep([(-w/2, -zi), (w/2, -zi), (w/2, -zi * .45), (w/2, zi * .45), (w/2, zi), (-w/2, zi), (-w/2, zi * .45), (-w/2, -zi * .45)], p0, p1, up, mat, segs * 2, False)
    for z in (1, -1): m.sweep(secR(b, tf), p0 + up * z * (h / 2 - tf / 2), p1 + up * z * (h / 2 - tf / 2), up, mat, segs)
    for s in (1, -1):
        for z in (1, -1): m.sweep(secL(a, a, .012, s * w / 2, z * (h / 2 - tf), s, -z), p0, p1, up, mat, segs)
        if s in sides:
            for z in (1, -1): m.rivets(rl(p0, p1, riv) + sd * s * (w / 2 + .012) + up * z * (h / 2 - tf - a * .55), sd * s, mat)
        if stiff and LOD < 2:
            n = int(round(L / stiff))
            for k in range(n + 1):
                q = p0 + d * np.clip(k * L / n, .03, L - .03); hh = h / 2 - tf - .012
                for q2 in ((-.0, 1),): m.sweep(secL(.075, .09, .01, 0, 0, 1, s), q - up * hh + sd * s * (w / 2 + .001), q + up * hh + sd * s * (w / 2 + .001), sd, mat, 1)
                if s in sides: m.rivets(rl(q - up * (hh - .12), q + up * (hh - .12), .17) + sd * s * (w / 2 + .012) + d * .045, sd * s, mat)
    if topriv:
        for s in (1, -1): m.rivets(rl(p0, p1, riv * 1.3) + up * h / 2 + sd * s * b * .32, up, mat); 

def deck(m, x0, x1, seat_y, sleeper=True, side=1, w0=1.32, w1=2.62, both=False, post_dx=1.9, refuge=None):
    """steel channel sleepers with rail seats, hook bolts, guard rails, centre plates and footpaths (z relative to rail top)"""
    n = int((x1 - x0) / .6); xs = x0 + (x1 - x0) * (np.arange(n) + .5) / n
    for x in xs:
        m.sweep(secC(.25, .13, .012, -.0, 1), (x, -1.25, -.255), (x, 1.25, -.255), (1, 0, 0), RU if R.random() < .12 else G, 2)
        for y in (-.838, .838) if not LOD else ():
            m.bar((x, y - .15, -.189), (x, y + .15, -.189), .2, .012, G); m.bar((x, y - .085, -.178), (x, y + .085, -.178), .16, .012, 'T_rubber__pad')
            for s in (-1, 1):
                m.bar((x - .055, y + s * .1, -.165), (x + .055, y + s * .1, -.165), .06, .03, 'T_steel_worn__bright'); m.bolt((x, y + s * .105, -.15), .02, .03, RU); m.bolt((x, y + s * .105, -.12), .01, .02, RU, seg=5)
        for y in (-seat_y - .16, seat_y + .16): m.bolt((x + .06, y, -.19), .011, .035, RU, seg=5)
        for y in (-.53, .53) if not LOD else (): m.bar((x, y - .1, -.187), (x, y + .1, -.187), .16, .014, G); m.rivets([(x + .05, y - .09, -.18), (x - .05, y + .09, -.18)], (0, 0, 1), RU, .016, .02)
    for y in (-.53, .53): m.sweep(RAIL + A(0, -.008), (x0 + .02, y, 0), (x1 - .02, y, 0), (0, 0, 1), RU, int((x1 - x0) / 1.2))
    k = int(round((x1 - x0) / 1.22)); dx = (x1 - x0) / k
    for i in range(k): m.cbox((x0 + (i + .5) * dx, 0, -.172), (dx - .012, .74, .008), WK, .002); m.rivets([(x0 + (i + a) * dx, b, -.168) for a in (.06, .94) for b in (-.32, .32)], (0, 0, 1), RU, .012, .006)

def railing(m, x0, x1, y, z, mat='T_painted_metal__rail_yellow', out=1, dx=1.9, top=1.05, kick=True):
    n = max(1, int(round((x1 - x0) / dx)))
    for i in range(n + 1):
        x = np.clip(x0 + (x1 - x0) * i / n, x0 + .04, x1 - .04); m.sweep(secL(.065, .065, .007, -.032, -.032), (x, y, z - .12), (x, y, z + top), (0, out, 0), mat, 1); m.cbox((x, y - out * .02, z - .05), (.12, .012, .1), mat, .003); m.rivets([(x - .035, y + out * .03, z - .05), (x + .035, y + out * .03, z - .05)], (0, out, 0), RU, .012, .01)
    for h in (top, top * .66, top * .34): m.tube([(x, y - out * .045, z + h) for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 1.9) + 1))], .021 if h == top else .016, mat, 8)
    if kick: m.cbox(((x0 + x1) / 2, y - out * .05, z + .06), (x1 - x0, .006, .1), mat, .001)

def footpath(m, x0, x1, y0, y1, z, brk=1.9, side=1):
    """cantilever side path with grating planks, brackets and railing"""
    k = int(round((x1 - x0) / 1.2)); dx = (x1 - x0) / k; ym = (y0 + y1) / 2; w = abs(y1 - y0)
    for i in range(k):
        xc = x0 + (i + .5) * dx; m.cbox((xc, ym, z), (dx - .015, w, .006), WK, .001)
        for q in np.linspace(-.5, .5, 5): m.bar((xc - dx / 2 + .01, ym + q * (w - .03), z + .014), (xc + dx / 2 - .01, ym + q * (w - .03), z + .014), .02, .022, WK)
    for y in (y0 + side * .05, y1 - side * .04): m.sweep(secL(.075, .075, .008, 0, 0, -side if y == y1 - side * .04 else side, -1), (x0, y, z - .006), (x1, y, z - .006), (0, 0, 1), G, 4)
    n = int(round((x1 - x0) / brk))
    for i in range(n + 1):
        x = np.clip(x0 + (x1 - x0) * i / n, x0 + .08, x1 - .08); m.sweep(secL(.08, .08, .009), (x, y0 - side * .06, z - .09), (x, y1, z - .09), (0, 0, 1), G, 1); m.sweep(secL(.065, .065, .008), (x, y0 - side * .06, z - .55), (x, y1 - side * .08, z - .1), (0, 0, 1), G, 1); m.plate([(-.0, 0), (.2, 0), (.2, -.06), (.06, -.22), (0, -.22)], (x + .012, y0 - side * .06, z - .05), (0, side, 0), (0, 0, 1), .01, G)

def bearing(m, x, y, top, bot, roller):
    h = top - bot; m.cbox((x, y, top - .03), (.62, .46, .06), BR, .008); m.cbox((x, y, bot + .03), (.8, .62, .06), BR, .008)
    for sx in (-1, 1):
        for sy in (-1, 1): m.cyl((x + sx * .34, y + sy * .25, bot + .06), (x + sx * .34, y + sy * .25, bot + .12), .032, RU, 6, ch=.006); m.cyl((x + sx * .34, y + sy * .25, bot + .12), (x + sx * .34, y + sy * .25, bot + .16), .016, RU, 8, ch=.003)
    if roller:
        for k in (-1.5, -.5, .5, 1.5): m.cyl((x + k * .125, y - .22, bot + .06 + .058), (x + k * .125, y + .22, bot + .118), .057, 'T_steel_worn__bright', 14, ch=.006)
        for s in (-1, 1): m.cbox((x, y + s * .235, bot + .118), (.5, .02, .05), BR, .004)
        lo = bot + .176
    else: lo = bot + .06
    m.plate([(-.27, 0), (.27, 0), (.13, (top - .06 - lo) * .5), (.09, top - .06 - lo), (-.09, top - .06 - lo), (-.13, (top - .06 - lo) * .5)], (x, y, lo), (1, 0, 0), (0, 0, 1), .36, BR)
    m.cyl((x, y - .21, top - .085), (x, y + .21, top - .085), .06, 'T_steel_worn__bright', 14, ch=.008)

def grime_truss(m, X, Y, hw, zb, zt):
    for s in (1, -1):
        for k in (1, -1):
            yy = s * Y + k * (hw + .024)
            for i, x in enumerate(X):
                for _ in range(2): m.streak((x + (R.random() - .5) * 1.2, yy, zb + .22), (1, 0, 0), (0, 0, -1), .3 + .3 * R.random(), .42, 0, (0, k, 0))
            for i in range(6):
                for _ in range(4): x = X[i] + 1 + R.random() * 5.4; m.streak((x, yy - k * .018, zb + .225), (1, 0, 0), (0, 0, -1), .25 + .5 * R.random(), .3 + .12 * R.random(), int(R.random() < .35), (0, k, 0))
            for i in range(1, 6): m.streak((X[i] + (R.random() - .5) * .9, yy, zt + .15), (1, 0, 0), (0, 0, -1), .4, .8, 0, (0, k, 0)); m.streak((X[i], s * Y + k * .131, zb + 1.9), (1, 0, 0), (0, 0, -1), .2, 1.1, 0, (0, k, 0))
    for y in (-.95, .95):
        for x in np.arange(1.2, 44.5, .8): m.streak((x, y + np.sign(y) * .02, -.5), (1, 0, 0), (0, 0, -1), .2 + .35 * R.random(), .3 + .15 * R.random(), int(R.random() < .3), (0, np.sign(y), 0))
    for x in X[1:-1]:
        for s in (1, -1):
            for _ in range(5): m.streak((x + s * .02, -1.9 + 3.8 * R.random(), -.52), (0, 1, 0), (0, 0, -1), .2 + .4 * R.random(), .6, int(R.random() < .4), (s, 0, 0))

def truss():
    m = MB(); Lp = 45.72; e = .45; np_ = 6; P = (Lp - 2 * e) / np_; zb, zt, Y = -1.0, 7.62, 2.5; X = [e + i * P for i in range(7)]; hw = .14
    B = [A(x, 0, zb) for x in X]; T = [None] + [A(X[i], 0, zt) for i in range(1, 6)] + [None]
    def at(p, y): return A(p[0], y, p[2])
    for s in (1, -1):
        y = s * Y
        def chord(p, q, h, up, cover, lace, segs, inner=.0):
            for k in (1, -1): m.sweep(secC(h, .085, .013, k * hw, k), at(p, y), at(q, y), up, G, segs)
            d = unit(q - p); u = unit(np.cross(d, np.cross(A(*up), d)))
            if cover:
                m.sweep(secR(hw * 2 + .02, .014, .003), at(p, y) + u * (h / 2 + .007), at(q, y) + u * (h / 2 + .007), up, G, segs)
                for k in (1, -1): m.rivets(rl(at(p, y), at(q, y), .19) + u * (h / 2 + .014) + A(0, k * .1, 0), u, G)
            for k in (1, -1):
                for v in (1, -1): m.rivets(rl(at(p, y), at(q, y), .36) + A(0, k * hw, 0) + u * v * (h / 2 - .05), (0, k, 0), G)
            for v in lace: lacing(m, at(p, y), at(q, y), .19, v * (h / 2 + .005), up, double=False, ends=.75)
        for i in range(6): chord(B[i], B[i + 1], .46, (0, 0, 1), False, (1, -1), 5)
        for i in range(1, 5): chord(T[i], T[i + 1], .46, (0, 0, 1), True, (-1,), 5)
        chord(B[0], T[1], .46, (0, 0, 1), True, (-1,), 7); chord(T[5], B[6], .46, (0, 0, 1), True, (-1,), 7)
        # diagonals: two channels in the truss plane, laced on both edges
        dg = [(1, 2), (2, 3), (5, 4), (4, 3)]
        for a, b in dg:
            p, q = at(T[a], y), at(B[b], y); d = unit(q - p); u = unit(np.cross(d, (0, 1, 0))); h = .3 if a in (1, 5) else .25
            for k in (1, -1): m.sweep(secC(h, .075, .011, k * (hw - .014), k), p, q, u, G, 6); 
            for v in (1, -1): lacing(m, p, q, .18, v * (h / 2 + .005), u, ends=.95)
        # verticals: channels facing along X, lacing seen from the side
        for i in range(1, 6):
            p, q = at(B[i], y), at(T[i], y); h = .24; gap = .15 if i != 3 else .13
            for k in (1, -1): m.sweep(secC(h, .08, .011, k * gap, k), p, q, (0, 1, 0), G, 6)
            for v in (1, -1): lacing(m, p, q, .2, v * (h / 2 + .005), (0, 1, 0), ends=.7, double=True, pitch=.3)
        # gussets with rivet fields
        def gus(c, poly, members):
            for k in (1, -1):
                yy = y + k * (hw + .007); m.plate(poly, (c[0], yy, c[2]), (1, 0, 0), (0, 0, 1), .013, G)
                for (dx, dz, r0, r1, wd, rows) in members:
                    d = unit(A(dx, 0, dz)); n = A(-d[2], 0, d[0]); g = [A(c[0], yy + k * .0065, c[2]) + d * r + n * o for r in np.arange(r0, r1, .125) for o in np.linspace(-wd / 2, wd / 2, rows)]
                    m.rivets(g, (0, k, 0), G)
        D = (P, 0, zt - zb)
        for i in range(1, 6):
            mem = [(0, 1, .32, .72, .2, 3), (1, 0, .1, .78, .36, 3), (-1, 0, .1, .78, .36, 3)]
            if i in (2, 3): mem.append((-P, D[2], .4, .95, .18, 3))
            if i in (3, 4): mem.append((P, D[2], .4, .95, .18, 3))
            l = .95 if i in (2, 3) else .72; r = .95 if i in (3, 4) else .72
            gus(B[i], [(-.85, -.2), (.85, -.2), (.85, .24), (r - .15, .86 if r > .8 else .6), (.2, .95 if r > .8 else .8), (-.2, .95 if l > .8 else .8), (-l + .15, .86 if l > .8 else .6), (-.85, .24)], mem)
            mem = [(0, -1, .32, .72, .2, 3)]
            if i > 1: mem.append((-1, 0, .1, .72, .36, 3))
            if i < 5: mem.append((1, 0, .1, .72, .36, 3))
            if i in (1, 2): mem.append((P, -D[2], .38, .92, .2, 3))
            if i in (4, 5): mem.append((-P, -D[2], .38, .92, .2, 3))
            if i == 1: mem.append((-P, -D[2], .2, .95, .34, 3)); 
            if i == 5: mem.append((P, -D[2], .2, .95, .34, 3))
            lx = -.95 if i > 1 else -1.0; rx = .95 if i < 5 else 1.0
            gus(T[i], [(lx if i > 1 else -.32, .2), (rx if i < 5 else .32, .2), (rx, -.24 if i < 5 else -.62), (.72, -.95), (-.72, -.95), (lx, -.24 if i > 1 else -.62)], mem)
        for i, sg in ((0, 1), (6, -1)): gus(B[i], [(-.42 * sg, -.22), (1.15 * sg, -.22), (1.15 * sg, .24), (1.05 * sg, .95), (.45 * sg, 1.05), (-.42 * sg, .4)], [(sg, 0, .15, 1.1, .36, 3), (sg * P, D[2], .35, 1.1, .34, 3)])
        for i in (0, 6): bearing(m, X[i], y, zb - .24, -SEAT['truss'], i == 6)
    # floor: cross girders, stringers, bracing
    for i, x in enumerate(X):
        girder_I(m, (x, -Y + hw, -.86), (x, Y - hw, -.86), .88, .3, segs=4, stiff=1.2, riv=.27, topriv=False)
        for s in (1, -1): m.plate([(0, 0), (.55, 0), (0, .55)], (x + .02, s * (Y - hw), -.42), (0, -s, 0), (0, 0, 1), .012, G)
    for y in (-.95, .95):
        for i in range(6): girder_I(m, (X[i] + .02, y, -.70), (X[i + 1] - .02, y, -.70), .66, .24, segs=5, stiff=1.5, riv=.27, sides=(int(np.sign(y)),), topriv=False)
    for i in range(6):
        for (a, b) in ((-1, 1), (1, -1)): m.sweep(secL(.1, .1, .01), (X[i], a * (Y - .15), -1.24 - .012 * (a > 0)), (X[i + 1], b * (Y - .15), -1.24 - .012 * (a > 0)), (0, 0, 1), G, 4)
        for k in range(4):
            x0, x1 = X[i] + P * k / 4, X[i] + P * (k + 1) / 4; s = 1 if k % 2 else -1; m.sweep(secL(.075, .075, .008), (x0, s * .9, -.46), (x1, -s * .9, -.46), (0, 0, 1), G, 1)
    # top bracing: laced struts, X laterals, sway knees, portals
    for i in range(1, 6):
        x = X[i]
        for z in (zt - .02, zt - .36):
            for k in (-1, 1): m.sweep(secL(.075, .075, .008, 0, 0, k, 1 if z < zt - .1 else -1), (x + k * .01, -Y, z), (x + k * .01, Y, z), (0, 0, 1), G, 4)
        n = 14
        for k in range(n): a, b = -Y + .15 + (2 * Y - .3) * k / n, -Y + .15 + (2 * Y - .3) * (k + 1) / n; s = k % 2; m.bar((x, a, zt - .06 if s else zt - .33), (x, b, zt - .33 if s else zt - .06), .05, .01, G, (1, 0, 0))
        for s in (1, -1): m.sweep(secL(.09, .09, .01), (x, s * (Y - .1), zt - 1.15), (x, s * (Y - .95), zt - .34), (1, 0, 0), G, 2); m.plate([(0, 0), (.5, 0), (.12, -.5), (0, -.5)], (x + .02, s * (Y - .13), zt - .32), (0, -s, 0), (0, 0, 1), .012, G)
    for i in range(1, 5):
        for a in (-1, 1): m.sweep(secL(.1, .1, .01), (X[i], a * (Y - .1), zt + .05 * a - .1), (X[i + 1], -a * (Y - .1), zt + .05 * a - .1), (0, 0, 1), G, 4)
        c = A((X[i] + X[i + 1]) / 2, 0, zt - .1); m.cbox(c, (.42, .36, .012), G, .003); m.rivets([c + A(a, b, .006) for a in (-.15, -.05, .05, .15) for b in (-.1, 0, .1)], (0, 0, 1), G)
    for (b, t) in ((B[0], T[1]), (T[5], B[6])):  # portal bracing in the plane of the end rakers
        lo, hi = (b, t) if b[2] < t[2] else (t, b); d = unit(hi - lo); L = np.linalg.norm(hi - lo); nn = np.cross(d, (0, 1, 0)); q0, q1 = lo + d * (L - .35), lo + d * (L - .95)
        for q in (q0, q1): m.sweep(secL(.09, .09, .01), at(q, -Y), at(q, Y), nn, G, 4); m.sweep(secL(.09, .09, .01, 0, 0, -1, 1), at(q, -Y), at(q, Y), nn, G, 4)
        n = 10
        for k in range(n):
            a, c = -Y + .15 + (2 * Y - .3) * k / n, -Y + .15 + (2 * Y - .3) * (k + 1) / n
            m.pbox(at(q0, a), at(q1, c), .06, .01, G, nn, .002); m.pbox(at(q1, a) + nn * .012, at(q0, c) + nn * .012, .06, .01, G, nn, .002); m.rivets([(at(q0, a) + at(q1, c)) / 2 + nn * .018], nn, G)
        for s in (1, -1): m.plate([(0, 0), (.95, 0), (.75, -.1), (.12, -.95), (0, -.95)], at(q1, s * (Y - .13)), (0, -s, 0), d, .012, G); m.rivets([at(q1, s * (Y - .2 - .1 * k)) + d * (-.05) + nn * .007 * g for k in range(7) for g in (1,)], nn, G)
    deck(m, .02, Lp - .02, .95)
    # side path, refuge, service pipe
    footpath(m, .05, Lp - .05, 2.78, 3.55, -.36, brk=P / 4)
    for a, b in ((.05, 21.6), (24.1, Lp - .05)): railing(m, a, b, 3.52, -.35)
    footpath(m, 21.6, 24.1, 3.56, 4.55, -.36, brk=1.25); railing(m, 21.6, 24.1, 4.52, -.35, dx=1.25)
    for x in (21.62, 24.08): 
        for h in (1.05, .69, .36): m.tube([(x, 3.5, -.35 + h), (x, 4.5, -.35 + h)], .02, 'T_painted_metal__rail_yellow', 8)
    m.tube([(x, 2.7, -.62) for x in np.linspace(.05, Lp - .05, 13)], .055, 'T_cast_iron_grime__bearing', 10); m.tube([(x, 2.72, -.48) for x in np.linspace(.05, Lp - .05, 13)], .025, 'T_rubber__cable', 6)
    # inspection ladder on the end raker
    a, b = A(X[0] + .75, Y + .34, .1), A(X[1] - .1, Y + .34, zt + .35)
    for k in (-.18, .18): m.tube([a + A(k, 0, 0), b + A(k, 0, 0)], .018, 'T_painted_metal__rail_yellow', 6)
    for t in np.linspace(.02, .98, 30): c = a + (b - a) * t; m.tube([c - A(.18, 0, 0), c + A(.18, 0, 0)], .011, 'T_painted_metal__rail_yellow', 5)
    # number plate at the portal
    m.cbox((X[0] + 2.02, Y - .02, 1.55), (.02, .46, .34), 'T_painted_metal__white', .004)
    grime_truss(m, X, Y, hw, zb, zt)
    return m.build('truss_span')

def plate_span():
    m = MB(); L = 18.3; h = 1.55; zt = -.33; zc = zt - h / 2
    for y in (-.95, .95):
        girder_I(m, (.08, y, zc), (L - .08, y, zc), h, .4, segs=16, stiff=1.2, riv=.12, tf=.04)
        m.sweep(secR(.36, .02), (3.5, y, zc - h / 2 - .01), (L - 3.5, y, zc - h / 2 - .01), (0, 0, 1), G, 6)
        for x in (.42, L - .42): m.cbox((x, y, zc - h / 2 - .03), (.6, .44, .06), BR, .006); m.cbox((x, y, -SEAT['plate'] + .07), (.72, .6, .14), BR, .01); m.cbox((x, y, (zc - h / 2 - .06 - SEAT['plate'] + .14) / 2), (.34, .4, abs(zc - h / 2 - .06 + SEAT['plate'] - .14)), 'T_steel_worn__bright', .01)
        for x in (.42, L - .42):
            for sx in (-1, 1):
                for sy in (-1, 1): m.cyl((x + sx * .3, y + sy * .25, -SEAT['plate'] + .14), (x + sx * .3, y + sy * .25, -SEAT['plate'] + .2), .03, RU, 6, ch=.005)
    n = 6
    for i in range(n + 1):
        x = np.clip(L * i / n, .15, L - .15)
        for z in (zt - .16, zc - h / 2 + .16): m.sweep(secL(.09, .09, .01), (x, -.94, z), (x, .94, z), (0, 0, 1), G, 2)
        for s in (1, -1): m.sweep(secL(.08, .08, .009), (x + .012 * s, -.9 * s, zt - .2), (x + .012 * s, .9 * s, zc - h / 2 + .2), (1, 0, 0), G, 2)
        m.cbox((x, 0, zc), (.012, .3, .3), G, .002); m.rivets([(x + .007, a, zc + b) for a in (-.09, 0, .09) for b in (-.09, .09)], (1, 0, 0), G)
        if i < n:
            for z in (zt - .1, zc - h / 2 + .08): s = 1 if i % 2 else -1; m.sweep(secL(.09, .09, .01), (x, -.9 * s, z), (L * (i + 1) / n, .9 * s, z), (0, 0, 1), G, 2)
    deck(m, .02, L - .02, .95)
    for s in (1, -1): footpath(m, .03, L - .03, s * 1.5, s * 2.45, -.36, brk=1.525, side=s); railing(m, .03, L - .03, s * 2.45, -.35, out=s, dx=1.65)
    for s in (1, -1):  # brackets carried from the girder web
        for x in np.linspace(.1, L - .1, 13): m.sweep(secL(.075, .075, .008), (x, s * .98, zt - .75), (x, s * 2.3, -.46), (0, 0, 1), G, 2); m.sweep(secL(.08, .08, .009), (x, s * .98, -.45), (x, s * 1.6, -.45), (0, 0, 1), G, 1)
    for y in (-.95, .95):
        for x in np.arange(.5, L - .3, .42): m.streak((x + .2 * R.random(), y + np.sign(y) * .021, zt - .13), (1, 0, 0), (0, 0, -1), .2 + .45 * R.random(), .5 + .8 * R.random() ** 2, int(R.random() < .3), (0, np.sign(y), 0))
    m.tube([(x, 1.3, -.55) for x in np.linspace(.03, L - .03, 7)], .05, 'T_cast_iron_grime__bearing', 10)
    return m.build('plate_girder_span')

def psc_span():
    m = MB(); L = 30.5; C, CW = 'T_concrete__psc', 'T_concrete_worn__pier'; zs = -.72; g = 24
    # deck slab with cantilevers, haunches, drip nib and ballast walls
    W = 2.64; dk = [(-W, zs + .02), (-W + .02, zs - .2), (-W + .07, zs - .2), (-W + .07, zs - .17), (-1.75, zs - .3), (1.75, zs - .3), (W - .07, zs - .17), (W - .07, zs - .2), (W - .02, zs - .2), (W, zs + .02), (W, -.10), (W - .16, -.10), (W - .18, zs), (-W + .18, zs), (-W + .16, -.10), (-W, -.10)]
    m.sweep(chamf(dk, .015), (.02, 0, 0), (L - .02, 0, 0), (0, 0, 1), C, g)
    # two I-girders with end blocks
    hz = 2.0; zt = zs - .3; mid = [(-.55, 0), (-.55, -.12), (-.13, -.26), (-.11, -hz + .5), (-.34, -hz + .24), (-.34, -hz), (.34, -hz), (.34, -hz + .24), (.11, -hz + .5), (.13, -.26), (.55, -.12), (.55, 0)]; end = [(-.55, 0), (-.55, -.12), (-.34, -.26), (-.34, -hz + .5), (-.34, -hz + .24), (-.34, -hz), (.34, -hz), (.34, -hz + .24), (.34, -hz + .5), (.34, -.26), (.55, -.12), (.55, 0)]
    for y in (-1.28, 1.28):
        Me, Mm = np.array(end), np.array(mid); xs = [.05, 1.4, 2.6] + list(np.linspace(4, L - 4, 14)) + [L - 2.6, L - 1.4, L - .05]; ts = [0, 0, 1] + [1] * 14 + [1, 0, 0]; secs = []
        n = len(end)
        for x, t in zip(xs, ts): q = Me * (1 - t) + Mm * t; secs.append(np.c_[np.full(n, x), q[:, 0] + y, q[:, 1] + zt])
        V = np.array(secs); k = np.arange(len(xs) * n).reshape(len(xs), n); i = np.arange(n); j = (i + 1) % n; Q = np.concatenate([np.c_[k[a, i], k[a + 1, i], k[a + 1, j], k[a, j]] for a in range(len(xs) - 1)]); m.add(V, Q[:, ::-1], None, C); T = earclip(np.array(end)); m.add(V[0], None, T[:, ::-1], C); m.add(V[-1], None, T, C)
        for x in (.42, L - .42):
            m.cbox((x, y, zt - hz - .035), (.5, .5, .07), 'T_rubber__pad', .008); m.cbox((x, y, zt - hz - .009), (.56, .56, .018), 'T_steel_worn__bright', .003)
        # anchorage recess caps on the end face, lifting-hole plugs along the web
        for x in np.arange(2.8, L - 2, 3.1):
            for s in (-1, 1): m.cyl((x, y + s * .11, zt - .62), (x, y + s * .121, zt - .62), .035, CW, 12, ch=.003)
        for x, d in ((.05, -1), (L - .05, 1)):
            for z in (-.7, -1.1, -1.5): m.cyl((x, y, zt + z), (x + d * .03, y, zt + z), .11, CW, 16, ch=.01)
    for x in (.35, 10.3, 20.2, L - .35): m.cbox((x, 0, zt - .92), (.3, 1.9, 1.55), C, .015)
    # ballast fill, walkway, railings, spouts, cable trough
    xs = np.linspace(.0, L, 62); ys = np.linspace(-W + .17, W - .17, 12); GX, GY = np.meshgrid(xs, ys, indexing='ij'); m.grid(np.stack([GX, GY, -.245 + .02 * fbm(np.stack([GX * 3, GY * 3, GX * 0], -1), 2) - .05 * np.clip(np.abs(GY) - 1.6, 0, 1)], -1), 'T_ballast__fill')
    for s in (1, -1):
        y0 = s * W
        if s > 0:
            # precast footpath slabs on brackets, outside
            for i in range(20): x = L * (i + .5) / 20; m.cbox((x, y0 + .47, -.19), (L / 20 - .02, .9, .07), C, .008)
            for i in range(11):
                x = .3 + (L - .6) * i / 10; m.plate([(0, 0), (.95, 0), (.95, -.1), (0, -.42)], (x, y0, -.225), (0, 1, 0), (0, 0, 1), .16, C)
            m.cbox((L / 2, y0 + .16, -.09), (L - .04, .3, .14), C, .012)
            for i in range(30): m.cbox((L * (i + .5) / 30, y0 + .16, -.005), (L / 30 - .012, .32, .035), CW, .006)
            railing(m, .05, L - .05, y0 + .88, -.155, out=1, dx=1.9, mat='T_painted_metal__walk')
        for i in range(6):
            x = 2.5 + (L - 5) * i / 5; m.tube([(x, s * (W - .35), zs - .15), (x, s * (W - .35), zs - .75)], .055, 'T_cast_iron_grime__bearing', 10)
    for s in (1, -1):
        for x in np.arange(.5, L - .95, .85): m.streak((x + .4 * R.random(), s * (W + .004), -.12), (1, 0, 0), (0, 0, -1), .35 + .6 * R.random(), .45 + .3 * R.random(), int(1 + (R.random() < .2)), (0, s, 0))
        for i in range(6): x = 2.5 + (L - 5) * i / 5; m.streak((x, s * (1.28 + .118), zt - .3), (1, 0, 0), (0, 0, -1), .5, 1.2, 1, (0, s, 0)); m.streak((x, s * (1.28 + .346), zt - hz + .23), (1, 0, 0), (0, 0, -1), .6, .23, 1, (0, s, 0))
        for x in np.arange(1.5, L - 1.9, 1.3): m.streak((x + R.random(), s * (1.28 + .118), zt - .28), (1, 0, 0), (0, 0, -1), .3 + .7 * R.random(), .5 + .7 * R.random(), 1 if R.random() < .7 else 2, (0, s, 0))
    # expansion joint cover
    for x in (.04, L - .04): m.cbox((x, 0, -.085), (.07, 2 * W, .025), 'T_steel_worn__bright', .004)
    return m.build('psc_girder_span')

ST = ['T_concrete_worn__stone_a', 'T_concrete_worn__stone_b', 'T_concrete_worn__stone_c']; RK = ['T_rock_basalt__a', 'T_rock_basalt__b', 'T_rock_basalt__c']; DR = 'T_concrete_worn__dress'; MO = 'T_concrete_worn__mortar'
def courses(v0, v1, h, jitter=.25):
    n = max(1, int(round((v1 - v0) / h))); w = 1 + (R.random(n) - .5) * jitter; c = np.r_[0, np.cumsum(w)] / w.sum(); return v0 + (v1 - v0) * c
def ashlar(v0, v1, span, h=.38, ln=.72, clip=None):
    """coursed rubble/ashlar rectangles. span(va, vb) -> list of (u0, u1) free intervals. Returns rects + mortar strips."""
    out = []; back = []; cs = courses(v0, v1, h)
    for i, (a, b) in enumerate(zip(cs[:-1], cs[1:])):
        for (u0, u1) in span(a, b):
            if u1 - u0 < .05: continue
            back.append((u0, u1, a, b)); n = max(1, int(round((u1 - u0) / ln))); w = 1 + (R.random(n) - .5) * .7; w[0] *= (.6 if i % 2 else 1.1); e = u0 + (u1 - u0) * np.r_[0, np.cumsum(w)] / w.sum(); out += [(e[k], e[k + 1], a, b) for k in range(n)]
    return out, back
def wall(m, rects, back, f, names=ST, depth=-.022, **k):
    m.blocks(rects, f, names, weather=R.random() * 40, **k)
    for (a, b, c, d) in back:
        n = max(2, int((b - a) / 1.2) + 1); U, V = np.meshgrid(np.linspace(a, b, n), [c, d], indexing='ij'); P = f(U, V, U * 0 + depth); g = f(U[:1, :1], V[:1, :1], np.ones((1, 1))) - f(U[:1, :1], V[:1, :1], np.zeros((1, 1))); nn = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); m.grid(P, MO, flip=np.dot(nn, g.ravel()) < 0)
def fm(fx, fy, fz): return lambda u, v, d: np.stack(np.broadcast_arrays(fx(u, v, d), fy(u, v, d), fz(u, v, d)), -1)

AY0, AY1 = 3.75, -9.05; SPR = -6.9; AR, APW = 5.15, 1.7; CX = 6.0
def arch():
    """12 m masonry viaduct bay for double track, pier halves at both ends"""
    m = MB(); L = 12.0; zc = SPR; ring = .68; top = -.75
    # intrados barrel: dressed stones, polar map
    for side, y in ((1, AY0), (-1, AY1)):
        f = fm(lambda u, v, d: u, lambda u, v, d: y + side * d, lambda u, v, d: v)
        def span(a, b, rr=AR + .3):
            if b <= SPR: return [(0, CX - AR - .0), (CX + AR, L)]
            va = max(a, SPR) - SPR
            if va >= rr: return [(0, L)]
            w = math.sqrt(rr * rr - va * va); return [(0, CX - w), (CX + w, L)]
        r, b = ashlar(SPR - 1.1, SPR, span, .37, .62); wall(m, r, b, f, nu=4, nv=3); r, b = ashlar(SPR, top, span, .36, .66); wall(m, r, b, f, nu=4, nv=3)
        n = 33; th = np.linspace(0, math.pi, n + 1); rec = [(th[i], th[i + 1], AR, AR + (ring + (.14 if i == n // 2 else 0))) for i in range(n)]
        fv = fm(lambda u, v, d: CX + np.cos(u) * v, lambda u, v, d: y + side * (.07 + d), lambda u, v, d: SPR + np.sin(u) * v)
        r2 = np.array(rec); m.blocks(r2, lambda u, v, d: fv(u, v, d), [DR, ST[1]], nu=3, nv=4, joint=.004, bulge=.022, rough=.01, back=.12, weights=[.7, .3])
        k = n // 2; m.blocks([rec[k]], lambda u, v, d: fv(u, v, d + .06), [DR], nu=3, nv=5, joint=.002, bulge=.03, rough=.008, back=.14)
        # string course, parapet, coping
        nb = 10
        for i in range(nb): m.cbox((L * (i + .5) / nb, y + side * .06, top + .1), (L / nb - .01, .5, .2), DR, .025)
        fp = fm(lambda u, v, d: u, lambda u, v, d: y - side * .02 + side * d, lambda u, v, d: v); r, b = ashlar(top + .2, .72, lambda a, b: [(0, L)], .32, .7); wall(m, r, b, fp, nu=4, nv=3)
        fq = fm(lambda u, v, d: u, lambda u, v, d: y - side * .5 - side * d, lambda u, v, d: v); r, b = ashlar(-.45, .72, lambda a, b: [(0, L)], .38, .8); wall(m, r, b, fq, nu=3, nv=3, bulge=.015, rough=.012)
        for i in range(12): m.cbox((L * (i + .5) / 12, y - side * .25, .72 + .09), (L / 12 - .012, .64, .18), DR, .03, None)
        # drain spouts with stain
        for x in (.0, L):
            if x == 0: m.cyl((x + .0, y - side * .1, -1.75), (x, y + side * .28, -1.8), .075, 'T_cast_iron_grime__bearing', 12, ch=.01)
    n = 27; th = np.linspace(0, math.pi, n + 1); rows = []
    ycuts = np.linspace(AY1 + .5, AY0 - .5, 17)
    for i in range(n):
        o = (ycuts[1] - ycuts[0]) * .5 * (i % 2); e = np.r_[AY1 + .02, ycuts[1:-1] + o * .9, AY0 - .02]; e = np.sort(e); rows += [(th[i], th[i + 1], e[k], e[k + 1]) for k in range(len(e) - 1)]
    fb = fm(lambda u, v, d: CX + np.cos(u) * (AR - d), lambda u, v, d: v, lambda u, v, d: SPR + np.sin(u) * (AR - d)); m.blocks(rows, fb, ST + [DR], nu=2, nv=2, joint=.012, bulge=.012, rough=.012, back=.05)
    U, V = np.meshgrid(np.linspace(0, math.pi, 40), np.linspace(AY1, AY0, 14), indexing='ij'); m.grid(fb(U, V, U * 0 - .02), MO)
    # pier faces inside the opening + impost band
    for x, s in ((CX - AR, 1), (CX + AR, -1)):
        f = fm(lambda u, v, d: x + s * d, lambda u, v, d: u, lambda u, v, d: v); r, b = ashlar(SPR - 1.1, SPR - .02, lambda a, b: [(AY1, AY0)], .37, .7); wall(m, r, b, f, nu=4, nv=3)
        for i in range(14): w = (AY0 - AY1 + .3) / 14; m.cbox((x - s * .25, AY1 - .15 + w * (i + .5), SPR - .12), (.8, w - .01, .26), DR, .03)
    # deck floor below the ballast
    ys = np.linspace(AY1 + .5, AY0 - .5, 22); xs = np.linspace(0, L, 26); GX, GY = np.meshgrid(xs, ys, indexing='ij'); e = np.minimum(np.abs(GY - ys[0]), np.abs(GY - ys[-1])); m.grid(np.stack([GX, GY, -.5 + .16 * np.clip(1 - e / .9, 0, 1) + .03 * fbm(np.stack([GX * 2, GY * 2, 0 * GX], -1), 3)], -1), 'T_ballast__fill')
    return m.build('arch_span')

def pier_arch():
    """12 m tall double-line viaduct pier, battered 1:40; top meets arch_span at z = SPR-1.1; centred on x = 0"""
    m = MB(); z1 = SPR - 1.1; z0 = z1 - 12; hx = (12 - 2 * AR) / 2; bat = lambda v: (z1 - v) / 34; cy = (AY0 + AY1) / 2; hy = (AY0 - AY1) / 2
    for s in (1, -1):
        f = fm(lambda u, v, d: s * (hx + bat(v) + d), lambda u, v, d: cy + u, lambda u, v, d: v); r, b = ashlar(z0, z1, lambda a, b: [(-hy - bat(a), hy + bat(a))], .4, .8); wall(m, r, b, f, nu=4, nv=3)
        f = fm(lambda u, v, d: u, lambda u, v, d: cy + s * (hy + bat(v) + d), lambda u, v, d: v); r, b = ashlar(z0, z1, lambda a, b: [(-hx - bat(a), hx + bat(a))], .4, .7); wall(m, r, b, f, nu=4, nv=3)
        for z in (z1 - 6,):
            for i in range(14): w = (2 * hy + .8) / 14; m.cbox((s * (hx + bat(z)), cy - hy - .4 + w * (i + .5), z), (.3, w - .01, .24), DR, .025)
    m.cbox((0, cy, z0 + .3), (2 * hx + 1.6, 2 * hy + 1.6, .9), 'T_concrete_worn__pier', .04)
    return m.build('pier_arch')

def pier_well():
    m = MB(); C = 'T_concrete_worn__pier'
    # cap, pedestals, shaft with formwork lifts, stone-pitched well top
    H = 12.; r = 1.45
    m.plate(np.r_[[(2.6 * a - .0, 1.0 * b) for a, b in ()], np.array([(1.0, -2.6), (1.0, 2.6), (-1.0, 2.6), (-1.0, -2.6)])] if False else chamf([(1.12, -2.62), (1.12, 2.62), (-1.12, 2.62), (-1.12, -2.62)], .12), (0, 0, -.33), (1, 0, 0), (0, 1, 0), .5, C)
    # hammerhead taper from circle to cap
    seg = 48; th = np.arange(seg) / seg * 2 * np.pi; ex = 2 * np.pi; rings = []
    def capring(t):
        c, s = np.cos(th), np.sin(th); a = 1.0; b = 2.5; sq = np.stack([np.sign(c) * a * np.abs(c) ** .35, np.sign(s) * b * np.abs(s) ** .35], -1); ci = np.stack([c * r, s * r], -1); return ci * (1 - t) + sq * t
    prof = [(1, -.55), (.98, -.75), (.6, -1.15), (.25, -1.5), (0, -1.75)]
    for t, z in prof: q = capring(t); rings.append(np.c_[q, np.full(seg, z)])
    lifts = np.linspace(-1.75, -H + 1.0, 7)
    for a, b in zip(lifts[:-1], lifts[1:]):
        for z, rr in ((a - .02, r - .012), (a - .035, r), ((a + b) / 2, r + .0), (b + .035, r), (b + .02, r - .012)): rings.append(np.c_[np.cos(th) * rr, np.sin(th) * rr, np.full(seg, z)])
    V = np.array(rings); n = len(rings); k = np.arange(n * seg).reshape(n, seg); i = np.arange(seg); j = (i + 1) % seg; m.add(V, np.concatenate([np.c_[k[a + 1, i], k[a + 1, j], k[a, j], k[a, i]] for a in range(n - 1)]), None, C)
    m.revolve((0, 0, -H + 1.05), (0, 0, -1), [(0, 2.35), (.05, 2.4), (1.0, 2.4), (1.05, 2.35)], C, 56); m.revolve((0, 0, -H + .1), (0, 0, -1), [(0, 2.75), (.08, 2.83), (3, 2.83)], C, 56)
    for y in (-2.5, -1.28, -.95, .95, 1.28, 2.5):
        if abs(y) in (2.5,):
            for x in (-.48, .48): m.cbox((x, y * .985, -.04), (.86, .5, .08), C, .01)
    m.cbox((-.52, 0, -.04), (.9, 3.4, .08), C, .012); m.cbox((.52, 0, -.04), (.9, 3.4, .08), C, .012)
    # inspection ladder, platform rail, flood gauge boards, tie-holes
    x = -r - .12
    for s in (-.2, .2): m.tube([(x, s, -.6), (x, s, -H + 1)], .02, 'T_painted_metal__rail_yellow', 6); m.tube([(x - .0, s, -.6), (x - .3, s, .4), (x + .3, s, .9)], .02, 'T_painted_metal__rail_yellow', 6)
    for z in np.arange(-H + 1.2, -.6, .3): m.tube([(x, -.2, z), (x, .2, z)], .011, 'T_painted_metal__rail_yellow', 5)
    for z in np.arange(-H + 2, -1.8, 2.4):
        for s in (-.2, .2): m.pbox((x, s, z), (-r + .02, s, z), .05, .01, G)
    for z in np.arange(-H + 1.1, -4, .5): m.cbox((.0, r + .012, z + .125), (.3, .03, .25), 'T_painted_metal__black', .003); m.cbox((0, r + .012, z + .375), (.3, .03, .25), 'T_painted_metal__white', .003)
    for z in (lifts[:-1] + lifts[1:]) / 2:
        for a in np.arange(8) / 8 * 2 * np.pi + .3: d = A(math.cos(a), math.sin(a), 0); m.cyl(d * (r - .01) + A(0, 0, z), d * (r + .006) + A(0, 0, z), .032, 'T_concrete__dark', 10, ch=.002)
    def cylf(a, z, rr): return np.stack(np.broadcast_arrays(np.cos(a) * rr, np.sin(a) * rr, z), -1)
    for _ in range(26):
        a0 = R.random() * 6.28; w = .2 + .35 * R.random(); z = [-1.9, -3.4, -5][int(R.random() * 3)] - R.random() * .6; h = 1.2 + 2.6 * R.random(); a, zz = np.meshgrid(np.linspace(a0, a0 + w, 7), np.linspace(z, z - h, 4), indexing='ij'); m.decal(cylf(a, zz, r + .012), 1 + int(R.random() * 1.8), flip=True)
    a, zz = np.meshgrid(np.linspace(0, 2 * np.pi, 9), [0, 1], indexing='ij')
    for k in range(9): a, zz = np.meshgrid(np.linspace(k * .7, k * .7 + .95, 7), np.linspace(-H + 3.4 + .5 * R.random(), -H + 1.06, 3), indexing='ij'); m.decal(cylf(a, zz, r + .009), 3, flip=True)
    # stones pitched round the well
    for a in np.arange(26) / 26 * 2 * np.pi:
        q = R.random(3); s = .35 + .35 * q[0]; rr = 3.0 + .5 * q[1]; rock(m, (math.cos(a) * rr, math.sin(a) * rr, -H + .1 + .1 * q[2]), (s * .7, s * .55, s * .45), RK[int(q[2] * 3)], n=7)
    return m.build('pier_well')

def rock(m, at, size, mat, n=8, sharp=1.):
    """angular boulder: sphere grid pushed against random planes"""
    if LOD > 1 and max(size) < .22: m = MB()  # too small to matter far away, keep the random stream
    n = (n, max(4, n - 2), 4)[LOD]; th = np.linspace(0, np.pi, n); ph = np.arange(2 * n) / (2 * n) * 2 * np.pi; T, F = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(T) * np.cos(F), np.sin(T) * np.sin(F), np.cos(T)], -1); rad = np.full(T.shape, 1.25)
    for _ in range(13): p = unit(R.normal(size=3)); c = D @ p; rad = np.where(c > .05, np.minimum(rad, (.72 + .28 * R.random()) / np.maximum(c, .05)), rad)
    rad *= 1 + .05 * fbm(D * 2.5 + R.random(3) * 40, 3); V = D * rad[..., None] * A(*size); a = R.random() * 6.28; c, s = math.cos(a), math.sin(a); V = V @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T + A(*at); k = np.arange(n * 2 * n).reshape(n, 2 * n); kk = np.c_[k, k[:, 0]]; Q = np.stack([kk[:-1, :-1], kk[1:, :-1], kk[1:, 1:], kk[:-1, 1:]], -1).reshape(-1, 4); m.add(V, Q, None, mat)

def pier_masonry():
    """12 m coursed stone river pier with rounded cutwaters, single line"""
    m = MB(); H = 12.; hx, hy = .95, 1.55; bat = lambda v: -v / 30.
    def f(u, v, d):  # stadium perimeter: u in metres at top size
        hxx = hx + bat(v) + d; per = [2 * hy, math.pi * hx, 2 * hy, math.pi * hx]; u = np.mod(u, sum(per)); x = np.zeros(np.broadcast(u, v, d).shape); y = x.copy(); u, hxx = np.broadcast_to(u, x.shape), np.broadcast_to(hxx, x.shape)
        a = u < per[0]; x[a] = hxx[a]; y[a] = -hy + u[a]; b = (~a) & (u < per[0] + per[1]); t = (u[b] - per[0]) / hx; x[b] = np.cos(t) * hxx[b]; y[b] = hy + np.sin(t) * hxx[b]
        c = (u >= per[0] + per[1]) & (u < 2 * per[0] + per[1]); x[c] = -hxx[c]; y[c] = hy - (u[c] - per[0] - per[1]); e = u >= 2 * per[0] + per[1]; t = np.pi + (u[e] - 2 * per[0] - per[1]) / hx; x[e] = np.cos(t) * hxx[e]; y[e] = -hy + np.sin(t) * hxx[e]; return np.stack([x, y, np.broadcast_to(v, x.shape)], -1)
    P = 4 * hy + 2 * math.pi * hx; rec = []; cs = courses(-H, -.55, .42)
    for i, (a, b) in enumerate(zip(cs[:-1], cs[1:])):
        n = int(round(P / .74)); o = (i % 2) * .5 * P / n; w = np.r_[0, np.cumsum(1 + (R.random(n) - .5) * .4)]; w = w / w[-1] * P + o; rec += [(w[k], w[k + 1], a, b) for k in range(n)]
    m.blocks(rec, f, ST, nu=4, nv=3, bulge=.035)
    U, V = np.meshgrid(np.linspace(0, P - 1e-4, 49), np.linspace(-H, -.5, 9), indexing='ij'); m.grid(f(U, V, U * 0 - .022), MO)
    # moulded coping and bed blocks: stadium rings
    def slab(z0, z1, o, mat, c=.03):
        t = np.linspace(0, P - 1e-4, 49)[:-1]; R4 = [(z0, o - c), (z0 + c, o), (z1 - c, o), (z1, o - c)]; V = np.array([f(t, np.zeros(48), np.full(48, q)) * A(1, 1, 0) + A(0, 0, z) for z, q in R4]); k = np.arange(4 * 48).reshape(4, 48); i = np.arange(48); j = (i + 1) % 48; m.add(V, np.concatenate([np.c_[k[a, i], k[a, j], k[a + 1, j], k[a + 1, i]] for a in range(3)]), None, mat)
        for q, s in ((0, -1), (3, 1)): T = earclip(V[q][:, :2]); m.add(V[q], None, T[:, ::s] if s < 0 else T, mat)
    slab(-.56, -.38, .1, DR); slab(-.38, -.12, .2, DR); slab(-.12, -.05, .12, 'T_concrete_worn__pier', .01)
    for x in (-.52, .52): m.cbox((x, 0, -.05), (.92, 5.1, .1), 'T_concrete__psc', .012)
    for s, r2 in ((0, .35), (1, .6)): slab(-H - .4 - .5 * s, -H + .15 - .5 * s, r2 + .45, 'T_concrete_worn__pier', .04)
    for z in np.arange(-H + .6, -4.5, .5):
        for k, c in ((0, 'T_painted_metal__black'), (.25, 'T_painted_metal__white')): m.cbox((hx + bat(z + k) + .05, .5, z + k + .125), (.03, .3, .25), c, .003)
    return m.build('pier_masonry')

def abutment():
    """double-line stone abutment. Rail z=0 at y=0 and y=-5.3; bank at x<0; girders sit on the shelf x -0.3..0.9 at z=-2.05"""
    m = MB(); cy = -2.65; hy = 5.75; H = 10.; zs = -2.05
    fbk = fm(lambda u, v, d: .95 + (zs - v) / 20 + d, lambda u, v, d: cy + u, lambda u, v, d: v); r, b = ashlar(-H, zs - .45, lambda a, b: [(-hy, hy)], .42, .82); wall(m, r, b, fbk, nu=5, nv=3, bulge=.035)
    for i in range(12): w = (2 * hy + .5) / 12; m.cbox((.45, cy - hy - .25 + w * (i + .5), zs - .28), (1.5, w - .012, .4), DR, .035)
    for y in (0, -5.3): m.cbox((.42, y, zs - .04), (1.05, 4.9, .1), 'T_concrete__psc', .015)
    fdw = fm(lambda u, v, d: -.16 + d, lambda u, v, d: cy + u, lambda u, v, d: v); r, b = ashlar(zs, -.55, lambda a, b: [(-hy, hy)], .38, .8); wall(m, r, b, fdw, nu=4, nv=3)
    m.cbox((-.5, cy, -.45), (.75, 2 * hy + .1, .2), 'T_concrete_worn__pier', .02)
    # wing walls raked back with the 1:2 bank, stepped coping
    ang = math.radians(28); Lw = 13.
    for s in (1, -1):
        dx, dy = -math.cos(ang), s * math.sin(ang); nx, ny = math.sin(ang), s * math.cos(ang); ox, oy = .95, cy + s * hy
        zt = lambda u: np.where(u < 1.4, zs + 1.75, zs + 1.75 - (u - 1.4) * .62)
        f = fm(lambda u, v, d: ox + dx * u + nx * (d + (zs - v) / 20 * .4), lambda u, v, d: oy + dy * u + ny * (d + (zs - v) / 20 * .4), lambda u, v, d: np.minimum(v, zt(u)))
        def span(a, b): lim = 1.4 + (zs + 1.75 - a) / .62; return [(0, min(Lw, lim))]
        r, bk = ashlar(-H, zs + 1.75, span, .42, .8); wall(m, r, bk, f, nu=5, nv=3, bulge=.035)
        k = 15; us = np.linspace(-.1, Lw, k + 1)
        for i in range(k):
            a, b2 = us[i] + .006, us[i + 1] - .006; za, zb = float(zt(a)), float(zt(b2)); p, q = A(ox + dx * a - nx * .25, oy + dy * a - ny * .25, za + .1), A(ox + dx * b2 - nx * .25, oy + dy * b2 - ny * .25, zb + .1)
            if (za + zb) / 2 > -H: m.pbox(p, q, .78, .24, DR, (0, 0, 1), .035)
        # corner quoins
        for z in np.arange(-H, zs - .5, .42): m.cbox((ox + .02 + (zs - z) / 20, oy + s * .0, z + .21), (.3, .34, .4), DR, .04)
        # return wall beside the ballast + railing
        m.cbox((-2.2, cy + s * (hy - .15), -.62), (4.2, .5, .9), 'T_concrete_worn__pier', .03)
        for h in (.95, .5): m.tube([(-4.2, cy + s * (hy - .15), h - .15), (0, cy + s * (hy - .15), h - .15)], .024, 'T_painted_metal__rail_yellow', 8)
        for x in np.linspace(-4.2, 0, 4): m.sweep(secL(.065, .065, .007, -.03, -.03), (x, cy + s * (hy - .15), -.2), (x, cy + s * (hy - .15), .82), (0, 1, 0), 'T_painted_metal__rail_yellow')
    # weep holes, inspection steps
    for z in (-4, -6, -8):
        for y in np.linspace(-hy + .9, hy - .9, 7): x = .95 + (zs - z) / 20; m.tube([(x - .1, cy + y, z), (x + .1, cy + y, z - .02)], .05, 'T_cast_iron_grime__bearing', 10)
    return m.build('abutment')

def trestle():
    """12 m steel trestle bent: four raking laced legs on concrete pedestals, single line. Top = seat."""
    m = MB(); H = 12.; tx, ty, bx, by = .75, 1.0, 1.35, 2.35; lv = [-.35, -3.9, -7.6, -11.2]
    leg = lambda sx, sy, z: A(sx * (tx + (bx - tx) * -z / H), sy * (ty + (by - ty) * -z / H), z)
    for sx in (1, -1):
        for sy in (1, -1):
            p, q = leg(sx, sy, -H + .5), leg(sx, sy, -.3)
            for k in (1, -1): m.sweep(secC(.3, .085, .012, k * .14, k), p, q, (1, 0, 0), G, 10)
            for v in (1, -1): lacing(m, p, q, .19, v * .155, (1, 0, 0), ends=.4, double=False)
            for k in (1, -1):
                for v in (-.1, .1): m.rivets(rl(p, q, .3) + A(v, k * .14, 0), (0, k, 0), G)
            b = leg(sx, sy, -H); m.cbox(b + A(0, 0, .46), (.75, .75, .05), BR, .008); m.revolve(b + A(0, 0, -.8), (0, 0, 1), [(0, .75), (.06, .8), (.7, .8), (1.23, .56), (1.25, .52)], 'T_concrete_worn__pier', 4 if False else 20)
            for a in (-1, 1):
                for c in (-1, 1): m.cyl(b + A(a * .28, c * .28, .48), b + A(a * .28, c * .28, .58), .028, RU, 6, ch=.004)
            for a in (0, 1): m.plate([(-.2, 0), (.2, 0), (.05, .55), (-.05, .55)], b + A(0, 0, .48) + (A(0, .16 * sy, 0) if a else A(.17 * sx, 0, 0)), (1, 0, 0) if a else (0, 1, 0), (0, 0, 1), .014, G)
    def brace(p, q, up, off=0.):
        d = unit(q - p); n = unit(A(*up)); m.sweep(secL(.09, .09, .01), p + d * .1 + n * off, q - d * .1 + n * off, up, G, 5); m.sweep(secL(.09, .09, .01, 0, 0, -1), p + d * .1 + n * off, q - d * .1 + n * off, up, G, 5)
    for i, z in enumerate(lv):
        for sx in (1, -1): a, b = leg(sx, 1, z), leg(sx, -1, z); girder_I(m, b, a, .32, .2, segs=4, riv=.3, topriv=False) if i in (0,) else [brace(a + A(0, 0, k), b + A(0, 0, k), (sx, 0, 0), .0) for k in (0, -.28)]; lacing(m, a + A(0, 0, -.14), b + A(0, 0, -.14), .24, sx * .012, (1, 0, 0), ends=.3) if i else None
        for sy in (1, -1): a, b = leg(1, sy, z), leg(-1, sy, z); brace(a, b, (0, sy, 0)); 
        if i < 3:
            z2 = lv[i + 1]
            for sx in (1, -1):
                for s in (1, -1): brace(leg(sx, s, z - .1), leg(sx, -s, z2 + .1), (sx, 0, 0), .02 * s)
                c = (leg(sx, 1, z) + leg(sx, -1, z2)) / 2 * A(1, 0, 1); m.cbox(c, (.07, .5, .5), G, .004); m.rivets([c + A(sx * .035, a, b) for a in (-.17, 0, .17) for b in (-.17, 0, .17)], (sx, 0, 0), G)
            for sy in (1, -1):
                for s in (1, -1): brace(leg(s, sy, z - .1), leg(-s, sy, z2 + .1), (0, sy, 0), .02 * s)
        for sx in (1, -1):
            for sy in (1, -1):
                p = leg(sx, sy, z)
                for k in (1, -1): m.plate(chamf([(-.32, -.42), (.32, -.42), (.32, .32), (-.32, .32)], .12), p + A(0, k * .15, -.05), (1, 0, 0), (0, 0, 1), .012, G); m.rivets([p + A(a, k * .157, b - .05) for a in (-.24, -.12, 0, .12, .24) for b in (-.32, -.18, .1, .22)], (0, k, 0), G)
    for x in (-.52, .52): girder_I(m, (x, -2.0, -.17), (x, 2.0, -.17), .34, .34, segs=4, stiff=.7, riv=.2)
    m.cbox((0, 0, -.004), (1.7, 3.2, .008), G, .001)
    for s in (-.2, .2): m.tube([leg(-1, 1, -.2) + A(-.35, s - .6, 0), leg(-1, 1, -H + 1) + A(-.35, s - .6, 0)], .018, 'T_painted_metal__rail_yellow', 6)
    p, q = leg(-1, 1, -.2) + A(-.35, -.6, 0), leg(-1, 1, -H + 1) + A(-.35, -.6, 0)
    for t in np.linspace(0, 1, 36): c = p + (q - p) * t; m.tube([c - A(0, .2, 0), c + A(0, .2, 0)], .011, 'T_painted_metal__rail_yellow', 5)
    return m.build('trestle')

BUILD = dict(truss_span=truss, plate_girder_span=plate_span, psc_girder_span=psc_span, arch_span=arch, pier_arch=pier_arch, pier_well=pier_well, pier_masonry=pier_masonry, abutment=abutment, trestle=trestle)
META = dict(truss_span=dict(length=45.72, seat=SEAT['truss'], lines=1), plate_girder_span=dict(length=18.3, seat=SEAT['plate'], lines=1), psc_girder_span=dict(length=30.5, seat=SEAT['psc'], lines=1, ballast=1), arch_span=dict(length=12.0, lines=2, pierTop=SPR - 1.1, ballast=1), pier_well=dict(height=12.), pier_masonry=dict(height=12.), pier_arch=dict(height=12., lines=2), trestle=dict(height=12.), abutment=dict(lines=2, seat=2.05))
if __name__ == '__main__':
    import time; reset(3); only = [a for a in sys.argv[1:] if a in BUILD]; fast = '--fast' in sys.argv; O = {}
    for k, f in BUILD.items():
        if only and k not in only: continue
        t = time.time(); reseed(100 + list(BUILD).index(k)); O[k] = f(); print(k, tris([O[k]]), {m.name: int(c) for m, c in zip(O[k].data.materials, np.bincount([p.material_index for p in O[k].data.polygons]))} if '-v' in sys.argv else '', f'{time.time()-t:.1f}s', flush=True)
        for a, b in META[k].items(): O[k][a] = b
    if '--prev' in sys.argv:
        only = only or list(O); V = dict(truss_span=[((-14, 12, 4), (18, 0, 2.5), 28), ((-3, 0, 2.4), (20, 0, 2.2), 24), ((9, 7, 1.5), (13, 2, .3), 40)], plate_girder_span=[((-4, 9, .5), (8, 0, -.8), 32)], psc_girder_span=[((-6, 12, -.5), (12, 0, -1.3), 30)], arch_span=[((-6, 20, -2), (6, 0, -4), 30), ((1, 11, 1), (6, 3, -1.5), 35)], pier_arch=[((-14, 20, -8), (0, -2, -13), 30)], pier_well=[((-8, 10, -2), (0, 0, -6), 30)], pier_masonry=[((-7, 10, -2), (0, 0, -6), 30)], abutment=[((14, 12, 0), (0, -2, -4), 28)], trestle=[((-9, 11, -3), (0, 0, -6), 30)])
        for k in O:
            solo(k); g = box('gg', (300, 300, .1), (0, 0, -14.2 if 'arch' not in k else -20.2), kit.mat('gg', '#8d7c5c', 1))
            for i, (e, a, l) in enumerate(V[k]): preview(f'lmb_{k}_{i}', e, a, lens=l, samples=16, res=(960, 600))
            bpy.data.objects.remove(g)
        sys.exit()
    if not fast:
        for k, o in O.items(): t = time.time(); bake_one(o, samples=(24, 32, 32)[LOD], ground=-14 if k in ('truss_span', 'plate_girder_span', 'psc_girder_span') else -20); print('baked', k, f'{time.time()-t:.0f}s', flush=True)
    set_tints(); export(('lm_bridges' if not only else 'lm_bridges_wip') + ('' if not LOD else f'_l{LOD}'), wrap(list(O.values())))
