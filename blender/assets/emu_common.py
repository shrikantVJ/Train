"""Broad gauge suburban electric multiple unit cars: driving motor (cab, pantograph), middle motor (pantograph) and trailer. Built on icf_common.
Width 12 ft (3.658 m) and driving motor coaches at both ends of a 12 car train with plain motor coaches between are from the irfca.org FAQ (multiple units). Body length 20.726 m,
floor and roof heights, door and window pitch are the usual figures for this stock, approx. The face is our own design, no operator's logo.
"""
from icf_common import *
HWX = 1.829
def emu_setup():
    z0, zc = .97, 3.20
    setup(half=10.363, corner=.09, floor=1.20, z0=z0, zc=zc, top=3.87, hw=HWX, rn=2.7, band=(1.60, 1.86), win=(.94, .74), sill=.76, door=(2.0, 1.26, 1.86), ceil=2.32, prof=[(z0, HWX - .03), (1.15, HWX - .010), (1.4, HWX), (1.9, HWX), (2.6, HWX - .004), (2.9, HWX - .012), (zc, HWX - .035)])
WHITE, VIOLET = '#d3d4d6', '#5b3a86'
TOPB = (3.085, 3.155)
class Emu(Car):
    gap = .29
    def __init__(s, C): super().__init__(C); C['lines'] = (*L.BAND, *TOPB)
    @property
    def x1(s): return L.HL - .47 if s.C.get('cab') else L.EX
    def layout(s):
        c = s.C; o = [('odoor', x, L.DZ, L.DW, L.DH, .06) for x in c['doors']] + [('win', x, L.WZ, L.WW, L.WH, .05) for x in c['wx']]
        if c.get('cab'): o += [('cdoor', 8.66, 1.20 + .93, .62, 1.86, .06), ('cwin', 9.38, 2.47, .62, .66, .07)]
        return o + [('louvre', x, 2.30, 1.20, 1.12, .03) for x in c.get('louvres', [])]
    def side_mat(s, z): return 'B' if L.BAND[0] < z < L.BAND[1] or TOPB[0] < z < TOPB[1] else 'A'
    def side_trim(s, sd):
        """Shallow swages below the windows stiffen the sheet; rivets on the sole bar."""
        b = s.b; X = L.EX; X1 = s.x1; O = s.O
        for z in (1.30, 1.42):
            cuts = [-X] + sorted(sum([[q[1] - q[3] / 2 - .05, q[1] + q[3] / 2 + .05] for q in O if abs(z - q[2]) < q[4] / 2 + .05], [])) + [X1]
            for a, c in zip(cuts[::2], cuts[1::2]):
                if c - a > .1: b.grid('A', [[(x, sd * (L.yo(z + dz) + d), z + dz) for dz, d in ((-.022, .0), (-.013, .007), (.013, .007), (.022, .0))] for x in np.linspace(a, c, max(2, int((c - a) / .8)))], (0, sd, 0))
        for x in np.arange(-X + .12, X1 - .1, .20): b.cyl('A', .008, .006, (x, sd * (L.yo(L.Z0 + .05) + .002), L.Z0 + .05), 'Y', 6)
        for q in O: # rain strip above every doorway
            if q[0] in ('odoor', 'cdoor'): z = q[2] + q[4] / 2 + .07; b.grid('A', [[(x, sd * (L.yo(z) + d), z + dz - .03 * ((x - q[1]) / q[3]) ** 2) for d, dz in ((0, .02), (.035, .012), (.038, .0), (.030, -.004), (0, -.004))] for x in np.linspace(q[1] - q[3] / 2 - .08, q[1] + q[3] / 2 + .08, 9)], (0, sd, .5))
    def seams(s): return [x for q in s.O if q[0] == 'odoor' for x in (q[1] - 1.06, q[1] + 1.06) if x < s.x1 and not any(abs(x - k[1]) < k[3] / 2 + .05 for k in s.O)]
    # ---------------------------------------------- doors: always open in a non air-conditioned local
    def windows(s):
        super().windows(); b = s.b
        for sd in (1, -1):
            mp = L.wall(sd)
            for q in s.O:
                k, cx, cz, w, h, r = q
                if k == 'odoor':
                    s.door_frame(sd, cx, w); FL = L.FL; wd = w * .30; x0 = cx - w / 2; pk = L.wall(sd, -.062)
                    for lx, ww in ((cx - w / 2 + wd / 2 - .02, wd), (cx + w / 2 - .05, .12)): # edges of the two leaves showing out of their pockets
                        a, c = lx - ww / 2, lx + ww / 2; b.grid('ST', [[pk(x, z, 0) for x in (a, c)] for z in np.linspace(FL + .03, FL + h - .02, 7)], (0, sd, 0)); e = c if lx < cx else a; b.box('RB', (.024, .034, h - .06), pk(e, cz, -.008), .006, 1)
                        for zz in (FL + .55, FL + 1.25): b.box('ST', (ww - .03, .006, .05), pk(lx, zz, .003), .002, 1)
                    b.tube('ST', [(cx, sd * (HWX - .20), FL), (cx, sd * (HWX - .20), FL + 2.02)], .019, 10) # centre pole
                    b.box('U', (w, .16, .03), (cx, sd * (HWX - .06), .955), .006, 1); b.box('Y', (w - .02, .012, .03), (cx, sd * (HWX + .012), FL - .02), .003, 1)
                elif k == 'cdoor':
                    s.door_frame(sd, cx, w, cz, h); cl = L.wall(sd, -.04); wn = (cx, 2.45, .36, .60, .05); V, F = cdt([(cx - w / 2 + .006, cz - h / 2 + .01), (cx + w / 2 - .006, cz - h / 2 + .01), (cx + w / 2 - .006, cz + h / 2 - .006), (cx - w / 2 + .006, cz + h / 2 - .006)], [wn], [(cx - w / 2 + .006, z, cx + w / 2 - .006, z) for z in L.BAND], .2, 4, .04)
                    P = [cl(u, v, 0) for u, v in V]; b.add([s.side_mat(sum(V[i][1] for i in f) / 3) for f in F], P, orient(P, F, (0, sd, 0))); b.sweep('RB', wn, [(.03, 0), (.03, .006), (.004, .008), (0, -.02)], cl, 4); s.pane('GC', wn, cl, sd)
                    b.tube('ST', [cl(cx + .2, 2.02, 0), cl(cx + .2, 2.02, .05), cl(cx + .08, 2.02, .05)], .010, 8)
                    for z in (.95, .62, .32): b.box('U', (.46, .16, .02), (cx, sd * (HWX - .11), z), .004, 1); b.box('Y', (.46, .01, .03), (cx, sd * (HWX - .025), z), .002, 1)
                    for u in (-.22, .22): b.box('U', (.014, .10, .75), (cx + u, sd * (HWX - .12), .66), .003, 1)
                elif k == 'cwin': b.sweep('RB', (cx, cz, w, h, r), [(.05, 0), (.05, .006), (.044, .010), (.008, .010), (.0, .003), (0, -.05)], mp, 5); s.pane('GC', (cx, cz, w, h, r), mp, sd); b.box('AL', (.02, .012, h), mp(cx, cz, -.008), .003, 1)
    def pane(s, m, R, mp, sd, d=-.014): cu = s.b.cur; s.b.cur = 'glass'; s.b.grid(m, [[mp(R[0] + u * R[2] / 2 * .998, R[1] + v * R[3] / 2 * .998, d) for u in np.linspace(-1, 1, 5)] for v in np.linspace(-1, 1, 4)], (0, sd, 0)); s.b.cur = cu
    def door_frame(s, sd, cx, w, cz=None, h=None):
        b = s.b; cz = cz or L.DZ; h = h or L.DH; mp = L.wall(sd); b.sweep('AL', (cx, cz, w, h, .06), [(.050, 0), (.050, .006), (.044, .010), (.004, .010), (0, .006), (0, -.085), (.05, -.087)], mp, 4)
        b.box('ST', (w - .01, .16, .014), (cx, sd * (L.yo(L.FL) - .07), cz - h / 2 + .010), .003, 1)
        for u in (-1, 1): x = cx + u * (w / 2 + .10); b.tube('ST', [(x, sd * L.yo(1.55), 1.55), (x, sd * (HWX + .045), 1.57), (x, sd * (HWX + .055), 1.66), (x, sd * (HWX + .050), 2.42), (x, sd * (HWX + .040), 2.50), (x, sd * L.yo(2.52), 2.52)], .0145, 9)
    # ---------------------------------------------- ends
    def end(s, sx):
        if sx > 0 and s.C.get('cab'): return s.face()
        b = s.b; b.cur = 'body'; E = lambda u, v, d: (sx * (L.HL + d), u, v); gw = (0, 2.22, .92, 1.94, .06); s.end_skin(sx, [gw]); s.gangway(E, gw); b.box('U', (.07, 3.2, .28), E(0, 1.06, 0), .014)
        for sg in (1, -1):
            b.box('U', (.10, .34, .30), E(sg * 1.05, 1.07, .06), .02) # anti-climber
            for z in np.linspace(.96, 1.18, 5): b.box('ST', (.03, .34, .018), E(sg * 1.05, z, .118), .003, 1)
            for k, y in enumerate((.58, .72, .86)): b.box('K', (.10, .10, .12), E(sg * y, 1.46, .05), .010); b.tube('RB', [E(sg * y, 1.40, .07), E(sg * y, 1.22, .09), E(sg * y, 1.02, .14), E(sg * y, .90, .20), E(sg * y, .87, .29)], .022, 8)
            b.tube('ST', [E(sg * 1.60, 1.45, 0), E(sg * 1.60, 1.45, .06), E(sg * 1.60, 2.6, .06), E(sg * 1.60, 2.6, 0)], .013, 8); b.box('A', (.014, .06, 1.8), E(sg * .92, 2.25, .007), .005)
        for i in range(7): z = 1.55 + i * .27; b.tube('ST', [E(-1.28, z, 0), E(-1.28, z, .055), E(-1.04, z, .055), E(-1.04, z, 0)], .010, 6)
    def face(s):
        """Driving end: a one piece moulded mask with raked upper half, two windscreens, sign, lamps."""
        b = s.b; b.cur = 'body'; Q = s.outline(); X0 = L.HL - .55; XF = lambda y, z: L.HL + .20 - .085 * (y / 1.8) ** 2 - .20 * max(0., (z - 1.95) / 1.9) ** 1.25 - .05 * max(0., (1.45 - z) / .5) ** 2; C = .20; R = []; n = 9
        s.XF = XF; # body sides stop at EX, the mask starts further back and lies over them
        for k in range(n + 1):
            t = math.pi / 2 * k / n; r = []
            for y, z, ny, nz in Q: q, w = y - ny * C * (1 - math.cos(t)), z - nz * C * (1 - math.cos(t)); r.append((X0 + (XF(q, w) - X0) * math.sin(t), q + ny * .012 * math.cos(t), w + nz * .012 * math.cos(t)))
            R.append(r)
        N = len(Q); f = [[i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j] for i in range(n) for j in range(N - 1)]; V = np.array(R).reshape(-1, 3); q = f[0]; nn = np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])
        if np.dot(nn, (0, 1, 0)) < 0: f = [z[::-1] for z in f]
        zc = [(R[i][j][2] + R[i][j + 1][2]) / 2 for i in range(n) for j in range(N - 1)]; b.add([('B' if z < 1.86 and z > .5 else 'A') if z < L.ZC else 'A' for z in zc], V, f); s.liner(V, f)
        last = [(p[1], p[2]) for p in R[-1]]; SUR = (0, 2.62, 2.74, 1.22, .16); LG = [(sg * 1.12, 1.56, .52, .24, .07) for sg in (1, -1)]; E = lambda u, v, d: (XF(u, v) + d, u, v)
        V, F = cdt(last, [SUR] + LG, [(-1.58, 1.86, 1.58, 1.86)], step=.17, n=7); P = [E(u, v, 0) for u, v in V]; F = orient(P, F, (1, 0, 0)); b.add(['B' if sum(V[i][1] for i in q) / 3 < 1.86 else 'A' for q in F], P, F); s.liner(P, F)
        WS = [(sg * .665, 2.50, 1.22, .86, .09) for sg in (1, -1)]; SG = (0, 3.085, 1.50, .175, .03); V, F = cdt(L.rr(*SUR, 7), WS + [SG], [], step=.17, n=7); P = [E(u, v, -.010) for u, v in V]; F = orient(P, F, (1, 0, 0)); b.add('GB', P, F); s.liner(P, F); b.box('K', (.03, 1.62, .26), (XF(0, 3.085) - .10, 0, 3.085), .01); b.sweep('RB', SUR, [(.012, .002), (.004, .007), (-.004, .004), (-.012, -.010)], E, 7)
        for w in WS:
            b.sweep('RB', w, [(.036, -.010), (.036, .002), (.028, .008), (.006, .006), (0, -.004), (0, -.05)], E, 7); b.cur = 'glass'; b.grid('GC', [[E(w[0] + u * w[2] / 2 * .998, w[1] + v * w[3] / 2 * .998, -.012) for u in np.linspace(-1, 1, 6)] for v in np.linspace(-1, 1, 6)], (1, 0, 0)); b.cur = 'body'
            sg = 1 if w[0] > 0 else -1; o = (w[0] + sg * .10, w[1] - w[3] / 2 - .055); a = math.radians(100 if sg > 0 else 118); d = (math.cos(a), math.sin(a)); b.cyl('K', .024, .05, E(*o, .012), 'X', 14, .004); b.tube('K', [E(o[0] + d[0] * t, o[1] + d[1] * t, .035 if t < .4 else .022) for t in np.linspace(0, .46, 6)], .008, 6)
            m = (o[0] + d[0] * .46, o[1] + d[1] * .46); b.tube('RB', [E(m[0] + d[0] * t, m[1] + d[1] * t, .006) for t in np.linspace(-.27, .27, 6)], .010, 5)
        x0, y0, x1, y1 = s.R['dest']; b.cur = 'glass' if False else 'body'; b.grid('SG', [[E(SG[0] + u * SG[2] / 2, SG[1] + v * SG[3] / 2, -.030) for u in np.linspace(-1, 1, 8)] for v in (-1, 1)], (1, 0, 0), [(q, r) for r in (0, 1) for q in np.linspace(0, 1, 8)]); b.sweep('RB', SG, [(.014, -.008), (.010, -.002), (0, -.004), (0, -.032)], E, 4)
        for sg in (1, -1):
            c = LG[0 if sg > 0 else 1]; b.sweep('K', c, [(.030, 0), (.030, .008), (.022, .013), (.004, .011), (0, .004), (0, -.075)], E, 6); b.grid('DK', [[E(c[0] + u * c[2] / 2, c[1] + v * c[3] / 2, -.072) for u in (-1, 0, 1)] for v in (-1, 1)], (1, 0, 0))
            for u, r, m in ((-.05, .088, 'EH'), (.145, .070, 'ET')):
                p = E(c[0] + sg * u, c[1], -.045); b.cyl('ST', r + .012, .05, p, 'X', 24, .006); b.cyl(m, r, .016, (p[0] + .030, p[1], p[2]), 'X', 24, .004)
            b.tube('ST', [E(sg * .30, 1.98, .0), E(sg * .30, 1.98, .06), E(sg * 1.25, 1.98, .06), E(sg * 1.25, 1.98, 0)], .013, 8); b.box('ST', (.09, .30, .018), E(sg * .82, 1.33, .05), .004, 1)
            b.box('U', (.16, .40, .34), E(sg * 1.05, 1.06, .02), .03)
            for z in np.linspace(.95, 1.17, 5): b.box('ST', (.05, .40, .020), E(sg * 1.05, z, .11), .004, 1)
            b.tube('RB', [E(sg * .42, 1.02, .02), E(sg * .42, .98, .10), E(sg * .42, .80, .14), E(sg * .40, .66, .12)], .022, 8); b.cyl('PG' if sg > 0 else 'PW', .026, .07, E(sg * .42, 1.03, .03), 'X', 10)
        b.box('U', (.09, 2.9, .10), (L.HL + .02, 0, .86), .016) # rail guard: bar and inclined plate
        x_ = lambda y, z: L.HL + .10 - .26 * abs(y) / 1.4 + (.06 if z < .4 else 0); ys = np.linspace(-1.42, 1.42, 15); P = [[(x_(y, z), y, z) for y in ys] for z in (.80, .60, .38, .24)]; b.grid('U', P, (1, 0, 0)); b.grid('U', [[(x - .012, y, z) for x, y, z in r] for r in P], (-1, 0, 0))
        for k in range(12): # slanting safety stripes
            y = -1.30 + k * .215; b.grid('Y', [[(x_(y + q + (z - .5) * .30, z) + .005, y + q + (z - .5) * .30, z) for q in (0, .055, .11)] for z in np.linspace(.42, .78, 6)], (1, 0, 0))
        b.tube('U', [(x_(y, .24) + .01, y, .245) for y in ys], .018, 6)
        # inside: bulkhead, desk, seats
        b.cur = 'interior_simple'; b.box('L', (.05, 3.4, 2.25), (7.34, 0, L.FL + 1.12), .004, 1); b.box('K', (.60, 2.7, .10), (9.85, 0, 2.02), .03); b.box('K', (.45, 2.6, .80), (9.95, 0, 1.60), .03); b.box('DK', (.05, .60, .30), (9.92, -.75, 2.20), .02, 2, (0, -.4, 0)); b.box('DK', (.05, .36, .24), (9.92, -.15, 2.18), .02, 2, (0, -.4, 0))
        for y in (-.75, .75): b.box('BL', (.46, .46, .10), (8.95, y, L.FL + .52), .03, 2); b.box('BL', (.10, .46, .55), (8.72, y, L.FL + .85), .03, 2); b.cyl('K', .05, .5, (8.95, y, L.FL + .25), 'Z', 12)
        b.cyl('ST', .02, .10, (9.75, -.45, 2.12), 'Z', 10); b.cur = 'body'
        for y in (-.30, .30): b.cyl('ST', .035, .30, (L.HL - .55, y, 3.90), 'X', 14, r2=.055); b.cyl('ST', .07, .03, (L.HL - .39, y, 3.90), 'X', 18, .006); b.box('K', (.06, .08, .08), (L.HL - .62, y, 3.85), .008) # horns
    # ---------------------------------------------- roof
    def ventbox(s, x, y, l=1.5, w=1.1, h=.17):
        b = s.b; z = L.roof_z(abs(y)); b.box('R', (l, w, h + .1), (x, y, z + h / 2 - .06), .035, 3)
        for sy in (1, -1):
            b.box('DK', (l - .2, .01, h - .06), (x, y + sy * (w / 2 + .001), z + h / 2 - .01), 0, 0)
            for k in range(4): b.box('AL', (l - .18, .022, .006), (x, y + sy * (w / 2 + .008), z + .035 + k * .034), 0, 0, (sy * -.6, 0, 0))
        for u in (-1, 1):
            for v in (-1, 1): b.cyl('ST', .012, .012, (x + u * (l / 2 - .08), y + v * (w / 2 - .08), z + h - .006), 'Z', 6)
    def roof(s):
        b = s.b; b.cur = 'body'; hv = s.C.get('hv')
        for x in s.C['fans']: s.ventbox(x, 0)
        for i, x in enumerate(s.C['torp']): s.torpedo(x, .78 if i % 2 else -.78)
        for sx in (1, -1):
            for y in (-1.25, 1.25): b.box('K', (.12, .05, .06), (sx * 9.2, y, L.roof_z(y) + .02), .01)
        if hv is None: return
        z = L.TOP; b.box('R', (3.3, 2.3, .26), (hv, 0, z - .10), .03, 3) # equipment tray under the pantograph
        for sx in (-1, 1):
            for sy in (-1, 1): s.post((hv + sx * .62, sy * .50, z + .03), .20)
        s.brk(hv - 2.5, 0); b.tube('CP', [(hv - .62, -.50, z + .27), (hv - 1.2, -.42, z + .33), (hv - 1.9, -.20, z + .36), (hv - 2.2, 0, z + .37)], .016, 8); b.tube('CP', [(hv - 2.9, 0, z + .40), (hv - 3.4, .35, z + .36), (hv - 4.4, .55, z + .33)], .016, 8); s.post((hv - 4.4, .55, z + .0), .28); s.post((hv - 3.4, .35, z + .0), .30)
    def post(s, p, h):
        b = s.b; n = max(3, int(h / .035)); b.cyl('CE', .032, h, (p[0], p[1], p[2] + h / 2), 'Z', 14)
        for k in range(n): b.cyl('CE', .062, .012, (p[0], p[1], p[2] + .02 + k * (h - .03) / (n - 1)), 'Z', 18, r2=.040)
        b.cyl('ST', .042, .02, (p[0], p[1], p[2] + h), 'Z', 14)
    def brk(s, x, y): # vacuum circuit breaker: two porcelain columns on a box
        b = s.b; z = L.TOP; b.box('K', (.95, .55, .16), (x, y, z + .07), .02, 2)
        for u in (-.28, .28): s.post((x + u, y, z + .15), .24)
        b.cyl('ST', .055, .62, (x, y, z + .42), 'X', 18, .01)
    # ---------------------------------------------- underframe
    def under(s):
        b = s.b; s.frame(7.315, 1.78)
        for h in s.C['under']: getattr(s, 'u_' + h[0])(*h[1:])
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; FL = L.FL; CH = FL + L.S['ceiling_h']; lo, hi = s.C['saloon']; D = s.C['doors']; w = L.DW / 2 + .28; s.lamps = []; ed = [lo] + sorted(sum([[x - w, x + w] for x in D], [])) + [hi]
        for a, c in zip(ed[::2], ed[1::2]):
            if c - a < .7: continue
            n = max(1, round((c - a) / 1.12)); p = (c - a) / n
            for i in range(n):
                x = a + p * (i + .5)
                for sd in (1, -1):
                    for u in (-1, 1): b.box('BL', (.40, 1.10, .05), (x + u * (p / 2 - .22), sd * 1.16, FL + .44), .018, 1)
            for i in range(n + 1):
                for sd in (1, -1): x = a + p * i; b.box('BL', (.06, 1.10, .50), (x, sd * 1.16, FL + .74), .02, 1); b.tube('ST', [(x, sd * .60, FL + .02), (x, sd * .60, FL + 2.05)], .015, 6); b.box('ST', (.35, .5, .02), (x, sd * 1.45, FL + 1.78), .004, 1)
            for sd in (1, -1): b.tube('ST', [(a, sd * .60, FL + 1.92), (c, sd * .60, FL + 1.92)], .014, 6)
            for x in np.arange(a + .15, c, .30):
                for sd in (1, -1): b.tube('ST', [(x, sd * .60, FL + 1.90), (x, sd * .60, FL + 1.76)], .006, 4, False); b.tube('RB', [(x + .05 * math.cos(t), sd * .60, FL + 1.71 + .05 * math.sin(t)) for t in np.linspace(0, 6.283, 9)], .008, 5, False)
        for x in np.arange(lo + .5, hi, 1.45):
            for sd in (1, -1): b.cyl('ST', .19, .05, (x, sd * .85, CH - .20), 'Z', 14, .01); z = CH - .05; b.box('E', (.95, .05, .022), (x, sd * .40, z), .008); s.lamps.append((x, sd * .40, z - .06))
        for x in (lo, hi):
            if abs(x) < 10: b.box('L', (.05, 3.4, 2.25), (x, 0, FL + 1.12), .004, 1)
        b.cur = 'body'
    def decals(s):
        b = s.b; s.wear(1.60); b.cur = 'decals'; c = s.C
        for sd in (1, -1):
            T = lambda n, x, z, w, h: s.decal(n, x, z, w, h, sd, .0095, max(1, int(w / .4)), 2)
            for x in c['nums']: T('num', x, 1.73, 1.45, .177)
            for x in c['codes']: T('code', x, 1.73, .48, .147)
            T('tare', c['codes'][0], 1.29 + .07, .36, .19); T('pit', c['nums'][0], 1.36, .38, .16)
            if c.get('first') is not None: s.decal('stripes', c['first'], 2.60, .26, .60, sd, .006, 2, 3)
            if c.get('hv') is not None:
                for x in c.get('louvres', []): T('hv', x, 3.0 - .15 + .0, .15, .15)
            for x in c['boards']: s.board('coachboard', 'CB', x, 2.42, .30, .25, sd)
            s.board('destboard', 'DB', c['boards'][0], 1.36, .5, .078, sd) if False else None
        for x in (-1,) if c.get('cab') else (1, -1): s.decal('hv', x * 1.45, 3.0, .15, .15, 1, .006, end=x)
    def wear(s, low):
        cab = s.C.get('cab'); super().wear(low)
        if cab: # the flat end soot patch belongs to the gangway end only
            G = s.b.g['decals']; # drop faces floating inside the mask
            V = np.concatenate(G['v']); keep = [i for i, f in enumerate(G['f']) if not (abs(V[f[0]][0] - (L.HL + .004)) < 1e-4 and abs(V[f[0]][1]) < 1.6)]
            for k in ('f', 'm', 'uv'): G[k] = [G[k][i] for i in keep]
    def warp(s): return
    def finish(s):
        m = mat('EMIT_sign', (1, 1, 1), .4, emit=(1, 1, 1), emit_strength=1.6); nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p = '/tmp/coach/emu_sign.png'; im = Image.new('RGB', (512, 60), (8, 8, 9)); d = ImageDraw.Draw(im); g = Image.new('L', (128, 15), 0); q = ImageDraw.Draw(g); q.text((3, 1), 'S', font=ImageFont.truetype(L.FB, 14), fill=255); q.text((24, 1), 'लोकल', font=ImageFont.truetype(L.FB, 12), fill=255); q.text((66, 1), 'LOCAL', font=ImageFont.truetype(L.FB, 14), fill=255)
        for y in range(15):
            for x in range(128):
                if g.getpixel((x, y)) > 110: d.ellipse((x * 4, y * 4, x * 4 + 2.6, y * 4 + 2.6), fill=(255, 150, 24))
        im.save(p); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(t.outputs[0], bs.inputs['Base Color']); nt.links.new(t.outputs[0], bs.inputs['Emission Color'])
        base = L.materials
        def more(): M = base(); M.update(GC=mat('GLASS_cab', (.055, .085, .08), .04, 0, alpha=.24, spec=.7), GB=mat('PAINT_gloss_black', '#101113', .16, 0, coat=.6), SG=m, EH=mat('EMIT_headlight', (1, .97, .9), .3, emit=(1, .95, .84), emit_strength=8.), CE=mat('CERAMIC_brown', '#5a2316', .16, 0, coat=.6), CP=mat('METAL_copper', '#a8633a', .4, .95)); M['BL'] = mat('T_rexine__seat', '#2f5f58', .55); return M
        L.materials = more; O = super().finish(); L.materials = base; return O
    def extra(s): pass
def panto(x):
    """The engine's pantograph (our own model, blender/out/wap7.glb) on this roof: rear one, which the app raises to the wire."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/blender/out/wap7.glb'); new = [o for o in bpy.data.objects if o not in old]; keep = [o for o in new if o.name.startswith('panto_rear')]; root = next(o for o in keep if o.name == 'panto_rear'); kids = lambda o: [o] + sum([kids(c) for c in o.children], []); keep = kids(root); W = root.matrix_world.copy(); root.parent = None
    for o in new:
        if o not in keep: bpy.data.objects.remove(o)
    base = min((o.matrix_world @ Vector(c)).z for o in keep if o.type == 'MESH' for c in o.bound_box); root.matrix_world = Matrix.Translation((x - W.translation.x, 0, L.TOP + .20 - 0.0 - 0)) @ Matrix.Translation((0, 0, -base)) @ W; bpy.context.view_layer.update(); return keep
def build_emu(id, C):
    """As build(), with the pantograph added after the bake."""
    hv = C.get('hv'); ex = L_export = globals()['export']
    import icf_common as I
    def exp(i, objs): return ex(i, objs + (panto(hv) if hv is not None and '--draft' not in sys.argv else []))
    I.export = exp; I.HXV = 0; return I.build(id, C, Emu)
