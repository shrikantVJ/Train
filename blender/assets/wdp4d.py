"""wdp4d: twin cab diesel-electric in the manner of the WDP-4D. Hood locomotive with a full width cab at each end, walkways, flared radiators.
Known: twin cab, wheel 1.092 m, 135 km/h, 4,500 hp (Wikipedia, WDP-4). Length over buffers 21.24 m, width 3.2 m, height 4.2 m are the published WDG-4 family figures; the door plan, grilles and livery are approximate and our own.
The bogies are the engine bogies already in the app (three axles, same wheel size)."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from icf_common import *
setup(half=9.98, corner=.05, floor=1.72, z0=1.24, zc=3.40, top=4.08, hw=1.56, rn=3.0, band=(2.02, 2.52), win=(.9, .6), sill=.9, door=(7.0, .62, 1.9), ceil=2.05, prof=[(1.24, 1.545), (1.4, 1.558), (1.7, 1.56), (2.2, 1.56), (2.8, 1.552), (3.15, 1.53), (3.40, 1.49)])
XB, XC = 6.42, 8.95; DECK = 1.66; HWH = .985; B0, B1 = L.BAND
def pick(z): return 'B' if B0 < z < B1 else 'A'
XF = lambda y, z: 9.74 - .07 * (y / 1.5) ** 2 - .40 * float(np.interp(z, [2.40, 2.50, 2.62, 2.72], [0, .32, .86, 1.])) - .30 * max(0., (z - 2.72) / 1.0) - .55 * max(0., (z - 3.62) / .46) ** 2
class Dsl(Car):
    def layout(s): return []
    # -------------------------------------------------------------- one cab at +X
    def shell(s):
        s.O = []; b = s.b; b.cur = 'cab_'; WN = (7.95, 2.93, .98, .66, .08); DR = (6.93, DECK + .97, .60, 1.88, .06)
        for sd in (1, -1):
            mp = L.wall(sd); cuts = [XB, DR[0] - DR[2] / 2, DR[0] + DR[2] / 2, XC]; V, F = cdt([(XB, L.Z0), (XC, L.Z0), (XC, L.ZC), (XB, L.ZC)], [WN, DR], [(a, z, c, z) for z in (B0, B1) for a, c in ((cuts[0], cuts[1]), (cuts[2], cuts[3]))], step=.16, n=5); P = [mp(u, v, 0) for u, v in V]; F = orient(P, F, (0, sd, 0)); b.add([pick(sum(V[i][1] for i in f) / 3) for f in F], P, F); s.liner(P, F, 'cabin_', d=(0, .035, 0))
            b.sweep('RB', WN, [(.045, 0), (.045, .006), (.038, .010), (.006, .009), (0, .003), (0, -.05)], mp, 5); s.glass(WN, mp, (0, sd, 0)); b.box('AL', (.022, .014, WN[3]), mp(WN[0], WN[1], -.010), .003, 1)
            b.grid('A', [[(x, sd * (L.yo(z) + d), z) for d, z in ((0, 3.31), (.05, 3.30), (.055, 3.285), (0, 3.275))] for x in np.linspace(7.36, 8.54, 6)], (0, sd, .5)) # rain gutter
            for z in (2.62, 3.24): b.box('ST', (.05, .06, .05), mp(8.53, z, .03), .01) # mirror arms
            b.tube('ST', [mp(8.53, 2.62, .06), mp(8.55, 2.62, .16), mp(8.55, 3.24, .16), mp(8.53, 3.24, .06)], .010, 7); b.box('K', (.03, .17, .40), mp(8.56, 2.93, .20), .012, 2)
            # door
            cl = L.wall(sd, -.035); wn = (DR[0], 2.93, .36, .60, .05); a, c, z0, z1 = DR[0] - DR[2] / 2 + .008, DR[0] + DR[2] / 2 - .008, DR[1] - DR[3] / 2 + .01, DR[1] + DR[3] / 2 - .008; V, F = cdt([(a, z0), (c, z0), (c, z1), (a, z1)], [wn], [(a, z, c, z) for z in (B0, B1)], step=.18, n=4); P = [cl(u, v, 0) for u, v in V]; b.add([pick(sum(V[i][1] for i in f) / 3) for f in F], P, orient(P, F, (0, sd, 0)))
            b.sweep('RB', DR, [(.03, 0), (.03, .006), (.004, .009), (0, .003), (0, -.06)], mp, 4); b.sweep('RB', wn, [(.03, 0), (.03, .006), (.004, .008), (0, -.02)], cl, 4); s.glass(wn, cl, (0, sd, 0)); b.tube('ST', [cl(DR[0] + .2, 2.36, 0), cl(DR[0] + .2, 2.36, .05), cl(DR[0] + .08, 2.36, .05)], .010, 8)
            for u in (-.38, .40): b.tube('ST', [mp(DR[0] + u, 1.8, 0), mp(DR[0] + u, 1.8, .06), mp(DR[0] + u, 3.0, .06), mp(DR[0] + u, 3.0, 0)], .014, 8)
        cols = np.linspace(0, math.pi, 45); b.grid('R', [[(x, *L.roof_pt(a)) for a in cols] for x in np.linspace(XB, XC, 8)], (0, 0, 1))
        cu = b.cur; b.cur = 'cabin_'; b.grid('L', [[(x, *L.roof_pt(a, -.035)) for a in cols] for x in np.linspace(XB, XC, 8)], (0, 0, -1)); b.cur = cu
        for x in (XB + .06, 7.7): b.grid('R', [[(x + dx, *L.roof_pt(a, h)) for dx, h in ((-.03, 0), (-.022, .012), (.022, .012), (.03, 0))] for a in cols], (0, 0, 1))
        Q = s.outline(); last = [(q[0], q[1]) for q in Q]; V, F = cdt(last, [(0, 2.9, .5, .5, .05)], [], step=.3); P = [(XB, u, v) for u, v in V]; b.add('A', P, orient(P, F, (-1, 0, 0)))
        s.nose(Q); s.lower(); s.hood()
    def glass(s, R, mp, n, d=-.012): b = s.b; cu = b.cur; b.cur = 'glasscab_'; b.grid('GC', [[mp(R[0] + u * R[2] / 2 * .998, R[1] + v * R[3] / 2 * .998, d) for u in np.linspace(-1, 1, 6)] for v in np.linspace(-1, 1, 6)], n); b.cur = cu
    def nose(s, Q):
        b = s.b; C = .24; n = 9; R = []
        for k in range(n + 1): t = math.pi / 2 * k / n; R.append([(XC + (XF(y - ny * C * (1 - math.cos(t)), z - nz * C * (1 - math.cos(t))) - XC) * math.sin(t), y - ny * C * (1 - math.cos(t)), z - nz * C * (1 - math.cos(t))) for y, z, ny, nz in Q])
        # finer rows where the profile breaks above the nose
        N = len(Q); f = [[i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j] for i in range(n) for j in range(N - 1)]; V = np.array(R).reshape(-1, 3); q = f[0]; nn = np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])
        if np.dot(nn, (0, 1, 0)) < 0: f = [z[::-1] for z in f]
        zc = [(R[i][j][2] + R[i][j + 1][2]) / 2 for i in range(n) for j in range(N - 1)]; b.add([pick(z) if z < L.ZC else 'A' for z in zc], V, f); s.liner(V, f, 'cabin_')
        E = lambda u, v, d: (XF(u, v) + d, u, v); last = [(p[1], p[2]) for p in R[-1]]; WS = [(sg * .625, 3.06, 1.02, .66, .08) for sg in (1, -1)]; HD = (0, 3.63, .62, .25, .06); LG = [(sg * 1.02, 1.80, .34, .17, .05) for sg in (1, -1)]; ln = [(-1.30, z, 1.30, z) for z in (B0, 2.36, 2.42, 2.48, B1, 2.58, 2.66, 2.72)]; V, F = cdt(last, WS + [HD] + LG, ln, step=.13, n=6); P = [E(u, v, 0) for u, v in V]; F = orient(P, F, (1, 0, 0)); b.add([pick(sum(V[i][1] for i in q) / 3) for q in F], P, F); s.liner(P, F, 'cabin_')
        for w in WS:
            sg = 1 if w[0] > 0 else -1; b.sweep('RB', w, [(.045, 0), (.045, .010), (.036, .016), (.006, .012), (0, 0), (0, -.06)], E, 6); s.glass(w, E, (1, 0, 0)); o = (w[0] - sg * .12, w[1] + w[3] / 2 + .06); b.cyl('K', .026, .05, E(*o, .02), 'X', 14, .004); a = math.radians(-72 if sg > 0 else -108); d = (math.cos(a), math.sin(a)); b.tube('K', [E(o[0] + d[0] * t, o[1] + d[1] * t, .04 if t < .3 else .024) for t in np.linspace(0, .36, 5)], .008, 6); m = (o[0] + d[0] * .36, o[1] + d[1] * .36); b.tube('RB', [E(m[0] + t * .25, m[1] + t * .97, .010) for t in np.linspace(-.22, .22, 5)], .010, 5)
        b.sweep('K', HD, [(.04, -.004), (.04, .040), (.032, .05), (.005, .048), (0, .04), (0, -.08)], E, 6); b.grid('DK', [[E(u * .31, 3.63 + v * .125, -.075) for u in (-1, 0, 1)] for v in (-1, 1)], (1, 0, 0))
        for u in (-.145, .145): p = E(u, 3.63, -.03); b.cyl('ST', .108, .05, p, 'X', 26, .006); b.cyl('EH', .096, .016, (p[0] + .03, p[1], p[2]), 'X', 26, .004)
        for sg in (1, -1):
            c = LG[0 if sg > 0 else 1]; b.sweep('K', c, [(.022, 0), (.022, .012), (.004, .014), (0, .006), (0, -.05)], E, 5); b.grid('DK', [[E(c[0] + u * c[2] / 2, c[1] + v * c[3] / 2, -.048) for u in (-1, 0, 1)] for v in (-1, 1)], (1, 0, 0))
            for u, m in ((-.075, 'EW'), (.075, 'ET')): p = E(c[0] + sg * u, c[1], -.02); b.cyl('ST', .064, .03, p, 'X', 20, .004); b.cyl(m, .054, .014, (p[0] + .02, p[1], p[2]), 'X', 20, .003)
            b.tube('ST', [E(sg * .18, 1.95, 0), E(sg * .18, 1.95, .06), E(sg * 1.30, 1.95, .06), E(sg * 1.30, 1.95, 0)], .014, 8); b.tube('ST', [E(sg * 1.34, 1.42, 0), E(sg * 1.34, 1.42, .07), E(sg * 1.34, 2.25, .07), E(sg * 1.34, 2.25, 0)], .014, 8)
        b.box('A', (.05, .72, .90), E(0, 1.92, .0), .02, 2) # nose door panel
        for z in (1.6, 2.24): b.cyl('ST', .014, .10, E(-.37, z, .03), 'Z', 8)
        b.box('ST', (.03, .09, .05), E(.28, 1.92, .035), .006)
        for y in (-.42, .42): b.cyl('ST', .032, .34, (8.6, y, 4.10), 'X', 14, r2=.055); b.cyl('ST', .068, .03, (8.78, y, 4.10), 'X', 18, .006); b.box('K', (.06, .08, .10), (8.5, y, 4.04), .008)
        b.cyl('K', .03, .06, (7.3, .3, 4.10), 'Z', 12); b.tube('K', [(7.3, .3, 4.10), (7.3, .3, 4.42)], .006, 6) # aerial
        b.box('R', (.9, .9, .12), (7.35, -.1, 4.09), .03, 3) # cab cooler
        for k in range(6): b.box('AL', (.02, .8, .006), (6.95 + k * .16, -.1, 4.153), 0, 0)
    def lower(s):
        """Buffer beam, buffers, coupler pocket, steps, rail guard."""
        b = s.b; XH = 9.93; E = lambda u, v, d: (XH + d, u, v); b.box('Y', (.10, 3.0, .52), (XH - .05, 0, 1.10), .014); b.box('U', (1.4, 2.9, .30), (9.15, 0, 1.12), .02); HL = L.HL
        for i in range(6): # safety stripes on the beam
            for sg in (1, -1): b.box('GB', (.006, .08, .56), (XH + .002, sg * (.46 + i * .155), 1.10), 0, 0, (sg * .42, 0, 0))
        for sg in (1, -1):
            y = sg * .978; b.box('U', (.05, .50, .44), E(y, 1.105, .025), .02); b.cyl('K', .14, .34, E(y, 1.105, .20), 'X', 24, .012); b.cyl('ST', .075, .22, E(y, 1.105, .42), 'X', 20); s.buffer(lambda u, v, d: (XH + d + .205, u, v), sg)
            for u, v in ((-.19, .16), (.19, .16), (-.19, -.16), (.19, -.16)): b.cyl('ST', .020, .022, E(y + u, 1.105 + v, .058), 'X', 6)
            for k, u in enumerate((.36, .47, .58)): b.cyl(('PG', 'PW', 'ST')[k], .022, .10, E(sg * u, .98, .05), 'X', 10); b.tube('RB', [E(sg * u, .98, .09), E(sg * u, .95, .17), E(sg * u, .80, .22), E(sg * u * .96, .62, .20)], .022, 8)
            b.box('K', (.10, .24, .16), E(sg * 1.30, 1.44, .02), .014); b.cyl('RB', .05, .07, E(sg * 1.30, 1.43, .10), 'X', 14)
            for k, z in enumerate((1.36, 1.05, .74, .44)): b.box('ST', (.50, .24, .022), (9.05, sg * (1.42 + .02 * k), z), .004, 1); b.box('Y', (.50, .012, .035), (9.05, sg * (1.545 + .02 * k), z - .006), .003, 1)
            for u in (-.26, .26): b.box('U', (.016, .24, 1.05), (9.05 + u, sg * 1.45, .92), .004, 1)
        b.box('U', (.24, .56, .44), E(0, 1.105, .02), .03); b.box('DK', (.02, .34, .26), E(0, 1.105, .142), 0, 0)
        P = [[(9.95 + .16 - .34 * abs(y) / 1.35, y, z + .06 * (abs(y) < .3)) for y in np.linspace(-1.38, 1.38, 15)] for z in (.82, .62, .42, .22)]; b.grid('U', P, (1, 0, 0)); b.grid('U', [[(x - .014, y, z) for x, y, z in r] for r in P], (-1, 0, 0))
        for y in np.linspace(-1.2, 1.2, 9): x = lambda z: 9.95 + .175 - .34 * abs(y) / 1.35; b.box('Y', (.02, .05, .58), (x(0), y, .52), .004, 1)
    # -------------------------------------------------------------- hood between the cabs
    def hood(s):
        b = s.b; b.cur = 'body'; T0, T1 = 3.62, 3.90
        prof = lambda w, wt: [(w, DECK), (w, 2.3), (w + (wt - w) * .55, 2.72), (wt, 3.02), (wt, T0 - .08), (wt - .03, T0 + .02), (wt - .14, T0 + .12), (min(wt - .3, .7), T1 - .02), (.4, T1), (0, T1 + .01)]
        def sect(x0, x1, w, wt):
            p = prof(w, wt); L2 = p + [(-y, z) for y, z in p[-2::-1]]; zz = []
            for (y0, z0), (y1, z1) in zip(L2, L2[1:]): zz.append((z0 + z1) / 2)
            pts = []
            for (y0, z0), (y1, z1) in zip(L2, L2[1:]): # extra rows at the colour lines
                c = [t for t in ((B0 - z0) / (z1 - z0), (B1 - z0) / (z1 - z0)) if 0.001 < t < .999] if abs(z1 - z0) > 1e-4 else []; pts += [(y0, z0)] + [(y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for t in sorted(c)]
            pts.append(L2[-1]); xs = np.linspace(x0, x1, max(2, int((x1 - x0) / .5) + 1)); P = [[(x, y, z) for y, z in pts] for x in xs]; n = len(pts); f = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(xs) - 1) for j in range(n - 1)]; V = np.array(P).reshape(-1, 3); q = f[0]
            if np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])[1] < 0: f = [k[::-1] for k in f]
            zm = [(pts[j][1] + pts[j + 1][1]) / 2 for i in range(len(xs) - 1) for j in range(n - 1)]; b.add(['R' if z > T0 + .03 else pick(z) for z in zm], V, f)
            for x, nx in ((x0, -1), (x1, 1)): v = [(x, y, z) for y, z in pts]; F = [list(range(n))]; g = (Vector(v[1]) - Vector(v[0])).cross(Vector(v[n // 2]) - Vector(v[0])); b.add('A', v, F if g.x * nx > 0 else [F[0][::-1]])
        s.hoodw = lambda x, z: float(np.interp(z, [2.3, 3.02], [HWH, 1.44])) if x < -2.55 else HWH
        sect(-2.55, 6.44, HWH, HWH); sect(-6.44, -2.55, HWH, 1.44)
        # doors on the machinery room, both sides
        for sd in (1, -1):
            f = sd * HWH; X = [6.0 - .74 * i for i in range(12)]
            for i, x in enumerate(X):
                if x < -2.4: break
                for z0, z1 in ((DECK + .06, B0 - .03), (B0 - .01, B1 + .01), (B1 + .03, 3.50)) if False else ((DECK + .06, 3.50),):
                    cz = (z0 + z1) / 2; h = z1 - z0; w = .66
                    for za, zb in ((z0, B0), (B0, B1), (B1, z1)): b.grid(pick((za + zb) / 2), [[(x + u * w / 2, f + sd * .016, z) for u in (-1, 0, 1)] for z in np.linspace(za, zb, 3)], (0, sd, 0))
                    b.sweep('A', (x, cz, w, h, .03), [(0, .016), (.004, .012), (.006, 0)], lambda u, v, d: (u, f + sd * d, v), 3)
                    for z in (z0 + .15, cz, z1 - .15): b.cyl('ST', .012, .09, (x - w / 2 - .01, f + sd * .018, z), 'Z', 8)
                    for z in (z0 + .35, z1 - .35): b.box('ST', (.10, .022, .03), (x + w / 2 - .09, f + sd * .026, z), .005); b.cyl('ST', .018, .03, (x + w / 2 - .05, f + sd * .03, z), 'Y', 10)
                    if i in (0, 1, 3, 4, 6, 7, 9): # louvred panels
                        zc, hh = (3.0, .72) if i > 2 else (2.98, .80); b.box('DK', (.52, .008, hh), (x, f + sd * .019, zc), 0, 0); b.sweep('K', (x, zc, .52, hh, .02), [(.03, .016), (.03, .028), (0, .028), (0, .018)], lambda u, v, d: (u, f + sd * d, v), 2)
                        for k in range(int(hh / .055)): b.box('A', (.52, .032, .010), (x, f + sd * .030, zc - hh / 2 + .03 + k * .055), 0, 0, (sd * -.7, 0, 0))
            # radiator screens on the flare
            for x in (-3.55, -5.45):
                w, h = 1.72, .50; zc = 3.29; g = sd * 1.44; b.box('DK', (w, .01, h), (x, g + sd * .004, zc), 0, 0); b.sweep('A', (x, zc, w, h, .02), [(.045, 0), (.045, .03), (.036, .036), (0, .036), (0, .006)], lambda u, v, d: (u, g + sd * d, v), 2)
                for k in range(13): b.box('AL', (w, .03, .006), (x, g + sd * .02, zc - h / 2 + .02 + k * .038), 0, 0, (sd * -.5, 0, 0))
                for u in np.linspace(-w / 2, w / 2, 8)[1:-1]: b.box('ST', (.012, .008, h), (x + u, g + sd * .038, zc), 0, 0)
            for x in np.arange(-6.2, -2.7, .74): # lower doors under the radiators
                b.box('A', (.66, .024, .30), (x + .1, f + sd * .006, 1.86), .008); b.box('B', (.66, .024, .22), (x + .1, f + sd * .006, 2.16), .008); b.box('ST', (.10, .022, .03), (x + .33, f + sd * .026, 1.9), .005)
            # deck edge rail
            y = sd * 1.52; P = np.linspace(-6.2, 6.2, 11)
            for x in P: b.tube('ST', [(x, y, DECK - .16), (x, y, 2.70)], .0165, 8); b.box('U', (.09, .03, .12), (x, sd * 1.535, DECK - .10), .004, 1); b.cyl('ST', .024, .04, (x, y, 2.70), 'Z', 10, .006)
            for z in (2.70, 2.24): b.tube('ST', [(x, y, z) for x in np.linspace(-6.2, 6.2, 21)], .0150, 8)
            b.tube('ST', [(6.2, y, 2.70), (6.42, sd * 1.50, 2.70)], .015, 8); b.tube('ST', [(-6.2, y, 2.70), (-6.42, sd * 1.50, 2.70)], .015, 8)
        # deck with chequer plate and deep sill
        b.box('U', (12.9, 3.08, .05), (0, 0, DECK - .025), .006, 1)
        for sd in (1, -1):
            b.box('A', (19.6 - 2 * 3.5, .05, .40), (0, sd * 1.515, DECK - .24), .008); b.box('U', (12.6, .16, .05), (0, sd * 1.46, DECK - .44), .006, 1)
            for x in np.arange(-6.2, 6.3, .30): b.box('ST', (.04, .010, .004), (x, sd * 1.28, DECK + .002), 0, 0, (0, 0, .7)); b.box('ST', (.04, .010, .004), (x + .15, sd * 1.16, DECK + .002), 0, 0, (0, 0, -.7))
            for x in np.arange(-6.2, 6.3, .62): b.cyl('A', .012, .010, (x, sd * 1.544, DECK - .12), 'Y', 6); b.cyl('A', .012, .010, (x, sd * 1.544, DECK - .38), 'Y', 6)
    def windows(s): return
    def roof(s):
        b = s.b; b.cur = 'body'; T1 = 3.905
        for x in (-3.55, -5.45): s.fan(x, 0, T1 + .10, .66); b.cyl('R', .76, .16, (x, 0, T1 + .03), 'Z', 40, .02)
        b.box('R', (1.9, 1.5, .24), (4.9, 0, T1 + .06), .05, 3) # dynamic brake hatch
        for sy in (1, -1):
            b.box('DK', (1.6, .01, .15), (4.9, sy * .752, T1 + .08), 0, 0)
            for k in range(4): b.box('AL', (1.6, .03, .006), (4.9, sy * .762, T1 + .02 + k * .038), 0, 0, (sy * -.6, 0, 0))
        s.fan(4.9, 0, T1 + .19, .46)
        b.box('R', (1.5, .95, .16), (.75, 0, T1 + .05), .04, 3); b.box('U', (.95, .34, .20), (.75, 0, T1 + .16), .03, 3); b.box('DK', (.84, .22, .01), (.75, 0, T1 + .262), 0, 0) # exhaust stack
        for x in (2.6, -1.1): b.box('R', (1.2, 1.1, .05), (x, 0, T1 + .02), .015, 2); [b.tube('ST', [(x + u * .5, v * .42 - .05, T1 + .04), (x + u * .5, v * .42 - .05, T1 + .10), (x + u * .5, v * .42 + .05, T1 + .10), (x + u * .5, v * .42 + .05, T1 + .04)], .010, 6) for u in (-1, 1) for v in (-1, 1)]
        for x in np.arange(-6.3, 6.4, .95): b.box('R', (.05, 1.3, .012), (x, 0, T1 + .008), .003, 1)
        for sd in (1, -1): b.cyl('K', .14, 1.7, (-.9, sd * .72, T1 - .02), 'X', 22, .04) # air reservoirs beside the crown
    def under(s):
        b = s.b; b.cur = 'body'; b.box('U', (17.6, .9, .34), (0, 0, 1.40), .02); b.box('U', (17.4, 2.7, .03), (0, 0, 1.34), .006, 1)
        P = [(-1.36, .98), (-1.42, .80), (-1.38, .52), (-1.12, .36), (1.12, .36), (1.38, .52), (1.42, .80), (1.36, .98), (1.30, 1.22), (-1.30, 1.22)]; xs = [-2.95, -2.92, -2.8, -1.5, 0, 1.5, 2.8, 2.92, 2.95]; k = [.93, .975, 1, 1, 1, 1, 1, .975, .93]
        G = [[(x, y * q, .79 + (z - .79) * q) for y, z in P + P[:1]] for x, q in zip(xs, k)]; b.grid('U', G, None); V = [Vector(p) for p in (G[3][1], G[3][2], G[4][1])]; n = (V[1] - V[0]).cross(V[2] - V[0])
        if n.y > 0: g = b.g['body']; m = (len(P)) * (len(xs) - 1); g['f'][-m:] = [q[::-1] for q in g['f'][-m:]]
        for x, sx in ((xs[0], -1), (xs[-1], 1)): v = [(x, y * .93, .79 + (z - .79) * .93) for y, z in P]; n = (Vector(v[1]) - Vector(v[0])).cross(Vector(v[4]) - Vector(v[0])); f = [list(range(len(v)))]; b.add('U', v, f if n.x * sx > 0 else [f[0][::-1]])
        for sd in (1, -1):
            for x in (-2.2, -.75, .75, 2.2): b.box('U', (.07, .02, .62), (x, sd * 1.415, .72), .004, 1)
            b.cyl('Y', .06, .06, (1.6, sd * 1.43, .95), 'Y', 16, .01); b.box('ST', (.07, .02, .40), (-1.5, sd * 1.43, .74), .004, 1); b.cyl('K', .16, 1.5, (3.95 - .1, sd * 1.12, 1.08), 'X', 24, .05) if False else None
            b.tube('PG', [(x, sd * 1.36, 1.20) for x in np.linspace(-3.2, 3.2, 9)], .020, 8); b.box('K', (.8, .30, .34), (0, sd * 1.40, 1.02), .02, 2)
            for u in (-.25, .05, .28): b.box('Y', (.09, .012, .02), (u, sd * 1.556, 1.06), .003, 1)
    def interior(s):
        b = s.b; b.cur = 'cabin_'; FL = L.FL; b.box('F', (2.5, 3.0, .03), (7.7, 0, FL), .004, 1); b.box('K', (.55, 2.6, .10), (8.75, 0, 2.38), .03); b.box('K', (.40, 2.5, .62), (8.85, 0, 2.03), .03)
        for y in (-.70, -.15): b.box('DK', (.05, .46, .28), (8.80, y, 2.54), .02, 2, (0, -.4, 0))
        b.cyl('ST', .02, .10, (8.62, -.42, 2.48), 'Z', 10); b.cyl('RB', .035, .03, (8.62, -.42, 2.54), 'Z', 12)
        for y in (-.62, .62): b.box('BL', (.46, .48, .10), (7.62, y, FL + .50), .03, 2); b.box('BL', (.10, .46, .58), (7.38, y, FL + .85), .03, 2); b.cyl('K', .05, .48, (7.62, y, FL + .24), 'Z', 12)
        b.box('L', (.04, 2.95, 2.0), (6.52, 0, FL + 1.0), .004, 1); b.box('E', (.5, .10, .02), (7.6, 0, 3.86), .006); s.lamps = [(7.6, 0, 3.8), (-7.6, 0, 3.8)]; b.cur = 'body'
    def decals(s):
        repaint(s.atlas_png, s.R, 'num', [(s.C['numtext'], 1)], (22, 32, 66), None); repaint(s.atlas_png, s.R, 'cls', [(s.C['numtext'], 1)], (236, 234, 226), None); b = s.b; b.cur = 'decals'; u = s.R['grime']
        def flat(name, x, z, w, h, sd, y, nx=1, nz=2, off=.009):
            x0, y0, x1, y1 = s.R[name]; P = []; U = []
            for j in range(nz + 1):
                r = []
                for i in range(nx + 1): a, c = i / nx, j / nz; r.append((x - sd * (a - .5) * w, sd * (y + off), z + (c - .5) * h)); U.append(((x0 + 1 + (x1 - x0 - 2) * a) / AT, 1 - (y1 - 1 - (y1 - y0 - 2) * c) / AT))
                P.append(r)
            b.grid('D', P, (0, sd, 0), U)
        s.R['_g'] = (0, u[1], 1200, u[3])
        for sd in (1, -1):
            for x in (-4.8, -1.6, 1.6, 4.8): flat('_g', x, DECK - .24, 3.2, .39, sd, 1.541, 5, 3); flat('_g', x, 2.05, 3.2, .75, sd, HWH + .017, 5, 4)
            for i in range(12): x = 6.0 - .74 * i; flat('streak', x, 2.44, .70, .50, sd, HWH + .017, 1, 2, .011) if x > -2.4 else None
            flat('num', 2.55, 2.27, 1.7, .21, sd, HWH + .018, 3, 2, .014); flat('num', -4.5, 2.27, 1.9, .23, sd, HWH + .020, 3, 2, .014)
        for sd in (1, -1):
            for sx in (1, -1): s.decal('num', sx * 7.95, 2.27, 1.35, .165, sd, .005, 3, 1); s.decal('_g', sx * 7.65, 1.62, 2.5, .76, sd, .003, 5, 4); s.decal('streak', sx * 7.95, 2.38, 1.0, .40, sd, .004, 2, 2); s.decal('code', sx * 7.30 if False else sx * 7.95, 1.82, .62, .19, sd, .006, 2, 1)
        for i in range(5): # exhaust soot along the crown
            x = 3.0 - i * 1.5; x0, y0, x1, y1 = s.R['soot']; A = [(q, v) for v in np.linspace(0, 1, 6) for q in np.linspace(0, 1, 4)]; b.grid('D', [[(x + (q - .5) * 2.4, (v - .5) * 1.5, 3.922) for q in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 6)], (0, 0, 1), [((x0 + 2 + (x1 - x0 - 4) * q) / AT, 1 - (y0 + 2 + (y1 - y0 - 4) * v) / AT) for q, v in A])
        b.cur = 'decals_e'; E = lambda y, z, d: (XF(y, z) + d, y, z)
        for n, y, z, w, h in (('cls', 0, 2.27, .56, .20), ('_g', 0, 1.62, 2.6, .72)):
            x0, y0, x1, y1 = s.R[n]; N = 7; b.grid('D', [[E((a - .5) * w, z + (c - .5) * h, .034 if n == 'cls' else .010) for a in np.linspace(0, 1, N)] for c in np.linspace(0, 1, 4)], (1, 0, 0), [((x0 + 1 + (x1 - x0 - 2) * a) / AT, 1 - (y1 - 1 - (y1 - y0 - 2) * c) / AT) for c in np.linspace(0, 1, 4) for a in np.linspace(0, 1, N)])
        b.cur = 'coachboard'; b.grid('CB', [[(-.1, -.1, 1.5), (-.1, .1, 1.5)], [(.1, -.1, 1.5), (.1, .1, 1.5)]], (0, 0, 1), [(0, 0), (1, 0), (0, 1), (1, 1)]); b.cur = 'destboard'; b.grid('DB', [[(-.1, -.1, 1.51), (-.1, .1, 1.51)], [(.1, -.1, 1.51), (.1, .1, 1.51)]], (0, 0, 1), [(0, 0), (1, 0), (0, 1), (1, 1)]); b.cur = 'body'
    def warp(s):
        """Both ends are the same: turn the built one round for the rear."""
        g = s.b.g; g.pop('coachboard'); g.pop('destboard')
        for src, dst in (('cab_', 'body'), ('glasscab_', 'glass'), ('cabin_', 'interior_simple'), ('decals_e', 'decals')):
            G = g.pop(src); V = np.concatenate(G['v'])
            for k in (1, -1):
                s.b.cur = dst; D = g.setdefault(dst, dict(v=[], n=0, f=[], m=[], uv=[])); o = D['n']; D['v'].append(V * (k, k, 1)); D['n'] += len(V); D['f'] += [[i + o for i in f] for f in G['f']]; D['m'] += G['m']; D['uv'] += G['uv']
    def finish(s):
        base = L.materials
        def more(): M = base(); M.update(GC=mat('GLASS_cab', (.055, .085, .08), .04, 0, alpha=.24, spec=.7), GB=mat('PAINT_gloss_black', '#101113', .3, 0), EH=mat('EMIT_headlight', (1, .97, .9), .3, emit=(1, .95, .84), emit_strength=14.), EW=mat('EMIT_marker_white', (1, .98, .95), .31, emit=(1, .96, .88), emit_strength=5.)); return M
        L.materials = more; O = Car.finish(s); L.materials = base; return O
C = dict(kind='general', num='40318', numtext='40318', zone='', code='WDP-4D', label='ENG', tare='123', cap='4500 HP', hi='-', en='-', ta='', hi2='-', en2='-', ta2='-', livery=('#1a3f78', '#cfc6a6'), warm=False, all_bake=True, bake=20,
    shots=[('k', (7.95, .52, 2.78), (20, .5, 2.5), 'day', 20), ('d', (17.0, 7.6, 3.4), (6.2, 0, 2.1), 'day', 38), ('s', (-3.5, 13.5, 4.8), (-1.5, 0, 2.2), 'day', 28), ('f', (17.2, .9, 2.6), (9, 0, 2.2), 'day', 48)])
if __name__ == '__main__': build('wdp4d', C, Dsl)
