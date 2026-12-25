"""Shared builder for coaches that are not LHB: ICF all-steel coaches here, EMU cars in emu_common.py. Owner: rolling stock.
It drives the LHB part library (lhb_common) with other dimensions and replaces the shell, ends, roof, underframe, interior and lettering.
Dimensions (ICF): 22.297 m over buffers, 3.245 m wide, 4.025 m high with ventilators, floor 1.313 m, bogie centres 14.783 m (Wikipedia, ICF coach);
windows 1.22 x 0.61 m (irfca.org FAQ, rolling stock). Length over body 21.337 m is the usual 70 ft figure. Everything else is judged from general knowledge: approx.
"""
import sys, os, math; sys.path[:0] = ['/home/user/work/khidki/blender/assets', '/home/user/work/khidki/blender/lib']
import lhb_common as L
from lhb_common import *
from kit import *
from specs import LHB as LS

def setup(half=10.6685, corner=.10, floor=1.313, z0=1.02, zc=3.17, top=3.885, hw=1.6225, prof=None, rn=2.45, band=(1.98, 2.73), win=(.56, .61), sill=.725, door=(9.97, .74, 1.90), ceil=2.28):
    """Point the LHB part library at another cross-section and length."""
    L.HL = half; L.EX = half - corner; L.RC = corner; L.FL = floor; L.Z0 = z0; L.ZC = zc; L.TOP = top; L.BAND = band; L.WW, L.WH = win; L.WZ = floor + sill + win[1] / 2; L.DX, L.DW, L.DH = door; L.DZ = floor + door[2] / 2; L.X_ = half - .09
    L._p = prof or [(z0, hw - .050), (z0 + .14, hw - .016), (z0 + .34, hw), (1.9, hw), (2.6, hw), (2.95, hw - .006), (zc, hw - .022)]; L._Q = L._tab(); A = L._p[-1][1]; L.RA = A; B = top - zc
    def roof_pt(a, add=0.):
        c, s = math.cos(a), math.sin(a); y = A * math.copysign(abs(c) ** (2 / rn), c); z = B * abs(s) ** (2 / rn); nx, nz = math.copysign(abs(y / A) ** (rn - 1) / A, y), (z / B) ** (rn - 1) / B + 1e-6; l = math.hypot(nx, nz); return y + nx / l * add, zc + z + nz / l * add
    L.roof_pt = roof_pt; L.roof_z = lambda y: zc + B * (1 - min(1, abs(y) / A) ** rn) ** (1 / rn)
    L.S = dict(LS, ceiling_h=ceil)

BLUE, SKY = '#1d4a86', '#8ab4cc'
def repaint(p, R, name, lines, fg, bg, border=None):
    im = Image.open(p).convert('RGBA'); x0, y0, x1, y1 = R[name]; w, h = x1 - x0, y1 - y0; P = Image.new('RGBA', (w, h), (*bg, 255) if bg else (*fg, 2)); d = ImageDraw.Draw(P); H = sum(k for _, k in lines); y = h * .06
    for t, k in lines: hh = h * .88 * k / H; L.text_in(d, (int(w * .04), int(y + hh * .08), int(w * .96), int(y + hh * .92)), t, (*fg, 255)); y += hh
    if border: d.rectangle((2, 2, w - 3, h - 3), outline=(*border, 255), width=max(3, h // 40))
    im.paste(P, (x0, y0)); im.save(p); return P

class Car(L.Coach):
    """One vehicle body. C adds: livery=(a, b), taper=(x0, k) narrowing of the ends."""
    @property
    def x1(s): return L.EX
    def layout(s):
        o = [('door', x, L.DZ, L.DW, L.DH, .05) for x in (L.DX, -L.DX)]; return o + [('win', x, L.WZ, L.WW, L.WH, .035) for x in s.C['wx']] + [('toilet', sx * 8.72, L.WZ + .10, .42, .40, .03) for sx in (1, -1)]
    def liner(s, V, F, node='interior_simple', m='L', d=(.03, .035, .03)):
        """Inner face of a cab: the same skin a little further in and facing the driver."""
        V = np.asarray(V, float).reshape(-1, 3).copy(); V[:, 0] -= d[0]; V[:, 1] -= np.sign(V[:, 1]) * np.minimum(np.abs(V[:, 1]), 1) * d[1]; V[:, 2] -= np.where(V[:, 2] > 3, d[2], 0); cu = s.b.cur; s.b.cur = node; s.b.add(m, V, [f[::-1] for f in F]); s.b.cur = cu
    def seams(s): return [x for x in s.C['seams'] if not any(abs(x - q[1]) < q[3] / 2 + .05 for q in s.O)]
    def side_mat(s, z): return 'B' if L.BAND[0] < z < L.BAND[1] else 'A'
    def shell(s):
        b = s.b; O = s.O = s.layout(); X = L.EX; X1 = s.x1; Z0, ZC = L.Z0, L.ZC; bands = s.C.get('lines', L.BAND)
        for sd in (1, -1):
            holes = [q[1:] for q in O]; lines = []
            for z in bands:
                cuts = [-X] + sorted(sum([[q[1] - q[3] / 2, q[1] + q[3] / 2] for q in O if abs(z - q[2]) < q[4] / 2 - q[5]], [])) + [X1]; lines += [(cuts[i], z, cuts[i + 1], z) for i in range(0, len(cuts), 2)]
            V, F = cdt([(-X, Z0), (X1, Z0), (X1, ZC), (-X, ZC)], holes, lines, step=.17, n=4); P = [L.wall(sd)(u, v, 0) for u, v in V]; F = orient(P, F, (0, sd, 0)); b.add([s.side_mat(sum(V[i][1] for i in f) / 3) for f in F], P, F)
            b.grid('A', [[(x, sd * L.yo(Z0), Z0), (x, sd * (L.yo(Z0) - .035), Z0 - .012), (x, sd * (L.yo(Z0) - .035), Z0 + .05)] for x in np.linspace(-X, X1, 24)], (0, sd * .4, -1))
            y = L.yo(ZC); b.grid('R', [[(x, sd * (y + dy), ZC + dz) for dy, dz in ((-.004, -.026), (.020, -.022), (.026, -.014), (.026, .010), (.020, .014), (.016, .0), (.0, .0), (-.03, .024))] for x in np.linspace(-X, X1, 30)], (0, sd, 0))
            for x in s.seams(): # welded sheet joints
                zz = [Z0 + .01, *bands, ZC - .035]
                for za, zb in zip(zz, zz[1:]): b.grid(s.side_mat((za + zb) / 2), [[(x + dx, sd * (L.yo(z) + dd), z) for dx, dd in ((-.007, .0002), (-.003, .0020), (.003, .0020), (.007, .0002))] for z in np.linspace(za, zb, 4)], (0, sd, 0))
            s.side_trim(sd)
        s.roof_skin()
        for sx in (1, -1): s.end(sx)
        s.floor_and_lining()
    def side_trim(s, sd):
        """Pressed mouldings above and below the light band, and rivets along the sole bar."""
        b = s.b; X = L.EX; O = s.O
        for z in s.C.get('mould', L.BAND):
            cuts = [-X] + sorted(sum([[q[1] - q[3] / 2 - .05, q[1] + q[3] / 2 + .05] for q in O if abs(z - q[2]) < q[4] / 2 + .05], [])) + [X]
            for a, c in zip(cuts[::2], cuts[1::2]):
                if c - a > .1: b.grid('A', [[(x, sd * (L.yo(z + dz) + d), z + dz) for dz, d in ((-.016, .0), (-.011, .0065), (0, .009), (.011, .0065), (.016, .0))] for x in np.linspace(a, c, max(2, int((c - a) / .8)))], (0, sd, 0))
        for x in np.arange(-X + .12, X - .1, .165):
            if not any(q[0] == 'door' and abs(x - q[1]) < q[3] / 2 + .06 for q in O): b.cyl('A', .0085, .007, (x, sd * (L.yo(L.Z0 + .05) + .002), L.Z0 + .05), 'Y', 6)
    def roof_skin(s):
        b = s.b; X = L.EX; X1 = s.x1; cols = np.concatenate([np.linspace(0, .09, 5), np.linspace(.105, .895, 27), np.linspace(.91, 1, 5)]) * math.pi; lap = lambda a: .012 if .09 * math.pi + 1e-6 < a < .91 * math.pi - 1e-6 else 0. # the crown sheet laps over the side sheets
        b.grid('R', [[(x, *L.roof_pt(a, lap(a))) for a in cols] for x in np.linspace(-X, X1, 28)], (0, 0, 1))
        for x in np.arange(-X + 1.0, X1 - .3, 2.13): b.grid('R', [[(x + dx, *L.roof_pt(a, dh + lap(a))) for dx, dh in ((-.036, -.004), (-.030, .012), (.030, .012), (.036, -.004))] for a in cols[1:-1]], (0, 0, 1))
    def outline(s):
        zs = np.concatenate([np.linspace(L.Z0, L.BAND[0], 6), np.linspace(L.BAND[0], L.BAND[1], 6)[1:], np.linspace(L.BAND[1], L.ZC, 4)[1:]]); Q = [(L.yo(z), z, 1., 0.) for z in zs[:-1]]
        for a in np.linspace(0, math.pi, 41): y, z = L.roof_pt(a); y2, z2 = L.roof_pt(a, .01); Q.append((y, z, (y2 - y) / .01, (z2 - z) / .01))
        return Q + [(-y, z, -1., 0.) for y, z, _, _ in Q[:len(zs) - 1][::-1]]
    def end_skin(s, sx, holes, step=.2):
        """Rounded corner ring and the flat end wall."""
        b = s.b; Q = s.outline(); c = L.RC; R = []
        for k in range(7): t = math.pi / 2 * k / 6; R.append([(sx * (L.EX + c * math.sin(t)), y - ny * c * (1 - math.cos(t)), z - nz * c * (1 - math.cos(t))) for y, z, ny, nz in Q])
        N = len(Q); m = []; f = [[i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j] for i in range(6) for j in range(N - 1)]
        for i in range(6):
            for j in range(N - 1): z = (R[0][j][2] + R[0][j + 1][2]) / 2; m.append(s.side_mat(z) if z < L.ZC else 'R' if i < 4 else 'A')
        V = np.array(R).reshape(-1, 3); q = f[6]; n = np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])
        if np.dot(n, (0, 1, 0)) < 0: f = [z[::-1] for z in f]
        b.add(m, V, f); last = [(p[1], p[2]) for p in R[-1]]; V, F = cdt(last, holes, [], step=step, n=5); P = [(sx * L.HL, u, v) for u, v in V]; b.add('A', P, orient(P, F, (sx, 0, 0)))
    def gangway(s, E, gw=(0, 2.31, .86, 1.96, .06)):
        b = s.b; b.sweep('K', gw, [(.15, 0), (.15, .012), (.145, .018), (.05, .018), (.045, .012), (.045, 0)], E)
        fold = [(.045, .016)]; w = L.C_gap = getattr(s, 'gap', .40)
        n = 8; dz = (w - .05) / n
        for k in range(n): z = .02 + dz * k; fold += [(.05, z), (.125, z + dz * .18), (.137, z + dz * .5), (.125, z + dz * .82), (.05, z + dz)]
        b.sweep('RB', gw, fold, E, 6); b.sweep('U', gw, [(.17, w - .028), (.17, w - .006), (.163, w), (.015, w), (.010, w - .006), (.010, w - .028)], E, 5); b.sweep('RB', gw, [(.012, w - .002), (.012, 0), (0, -.02), (0, -.07)], E, 5)
        for u, v in [(sg * .53, z) for sg in (1, -1) for z in np.linspace(1.5, 3.2, 8)]: b.cyl('ST', .011, .012, E(u, v, .022), 'X', 6)
        b.box('B', (.03, .86, 1.96), E(0, 2.31, -.09), .004); b.box('AL', (.02, .36, .56), E(0, 2.62, -.072), .008); b.box('DK', (.01, .29, .48), E(0, 2.62, -.060), .003); b.tube('ST', [E(.30, 2.0, -.06), E(.30, 2.0, -.02), E(.30, 2.32, -.02), E(.30, 2.32, -.06)], .011, 6); b.box('ST', (w, .80, .020), E(0, 1.345, w / 2), .005)
    def end(s, sx):
        """ICF end: gangway bellows, buffers with screw coupling, hoses, ladder, lamp irons."""
        b = s.b; b.cur = 'body'; HL = L.HL; E = lambda u, v, d: (sx * (HL + d), u, v); s.end_skin(sx, [(0, 2.31, .86, 1.96, .06)]); s.gangway(E)
        b.box('U', (.07, 2.95, .30), E(0, 1.10, .0), .014) # headstock
        for sg in (1, -1):
            b.box('U', (.05, .52, .46), E(sg * .978, 1.105, .045), .02); b.cyl('K', .135, .30, E(sg * .978, 1.105, .20), 'X', 24, .012); b.cyl('ST', .072, .16, E(sg * .978, 1.105, .37), 'X', 20); s.buffer(E, sg)
            for u, v in ((-.19, .16), (.19, .16), (-.19, -.16), (.19, -.16)): b.cyl('ST', .020, .022, E(sg * .978 + u, 1.105 + v, .078), 'X', 6)
            for k, (y, m) in enumerate(((.36, 'PG'), (.52, 'PW'))): # brake and feed pipe hoses
                b.cyl(m, .024, .10, E(sg * y, 1.0, .07), 'X', 10); b.cyl('ST', .018, .05, E(sg * y, 1.05, .08), 'Z', 8); b.tube('RB', [E(sg * y, 1.0, .10), E(sg * y, .97, .19), E(sg * y * .97, .86, .27), E(sg * y * .92, .72, .33), E(sg * y * .86, .62, .395)], .023, 8); b.cyl('ST', .034, .05, E(sg * y * .85, .612, .40), 'Z', 10)
            b.box('K', (.12, .16, .20), E(sg * 1.18, 1.52, .06), .014); b.tube('RB', [E(sg * 1.18, 1.42, .08), E(sg * 1.18, 1.22, .10), E(sg * 1.12, .98, .20), E(sg * 1.05, .88, .32), E(sg * 1.0, .86, .42)], .018, 8) # lighting jumper
            b.box('ST', (.012, .07, .11), E(sg * 1.12, 2.92, .012), .003); b.box('ST', (.05, .05, .012), E(sg * 1.12, 2.87, .035), .003); b.box('A', (.014, .06, 1.9), E(sg * .80, 2.30, .007), .005) # lamp iron, stiffener
            b.tube('ST', [E(sg * 1.38, 1.5, 0), E(sg * 1.38, 1.5, .06), E(sg * 1.38, 2.5, .06), E(sg * 1.38, 2.5, 0)], .013, 8)
        for i in range(7): z = 1.62 + i * .27; b.tube('ST', [E(-1.10, z, 0), E(-1.10, z, .055), E(-.86, z, .055), E(-.86, z, 0)], .010, 6)
        cu = b.cur; b.cur = 'cbc_head_icf' # own coupling: tells the train not to draw a centre buffer coupler
        b.box('U', (.05, .34, .30), E(0, 1.105, .05), .012); b.cyl('ST', .038, .20, E(0, 1.105, .15), 'X', 14); b.tube('ST', [E(0, 1.10, .20), E(0, 1.06, .28), E(0, 1.09, .345), E(0, 1.16, .34)], .032, 10)
        b.tube('ST', [E(-.055, 1.08, .29), E(-.055, .98, .36), E(-.05, .93, .46)], .017, 8); b.tube('ST', [E(.055, 1.08, .29), E(.055, .98, .36), E(.05, .93, .46)], .017, 8); b.cyl('ST', .030, .17, E(0, .985, .355), 'Y', 12); b.tube('ST', [E(0, .98, .36), E(.02, .80, .40), E(.05, .74, .40)], .012, 6); b.cur = cu
    def buffer(s, E, sg):
        b = s.b; r = .225; X = [(.0, .4795), (.08, .4785), (.16, .474), (.215, .466), (.225, .458), (.222, .448), (.16, .442), (.075, .425)]; n = 26; V = [E(sg * .978 + q * math.cos(2 * math.pi * k / n), 1.105 + q * math.sin(2 * math.pi * k / n), d) for q, d in X[1:] for k in range(n)]; m = len(X) - 1
        sx = 1 if E(0, 0, 1)[0] > 0 else -1; f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]; c = [list(range(n))]; f += c
        # face outward: ring faces point away from the axis or forward
        P = [Vector(v) for v in V]; g = lambda q: (P[q[1]] - P[q[0]]).cross(P[q[2]] - P[q[1]]); F = [q if g(q).x * sx > 0 else q[::-1] for q in f[:3 * n] + c] + [q if g(q).x * sx < 0 else q[::-1] for q in f[4 * n:-1]]
        F += [q if g(q).dot(P[q[0]] - Vector(E(sg * .978, 1.105, .46))) > 0 else q[::-1] for q in f[3 * n:4 * n]]; b.add('ST', V, F)
    def floor_and_lining(s):
        b = s.b; FL = L.FL; X_ = L.X_; b.cur = 'body'; hw = L._p[2][1]
        # trough floor: corrugated sheet seen from below
        P = [];
        for x in np.linspace(-X_, X_, 14): P.append([(x, y, L.Z0 + .13 + (.045 if k % 4 in (1, 2) else 0)) for k, y in enumerate(np.linspace(-hw + .08, hw - .08, 49))])
        b.grid('U', P, (0, 0, -1)); b.cur = 'interior_simple'; CH = FL + L.S['ceiling_h']; b.grid('F', [[(x, y, FL) for y in np.linspace(-hw + .08, hw - .08, 9)] for x in np.linspace(-X_, X_, 50)], (0, 0, 1)); zt = L.ZC - .02
        for sd in (1, -1):
            V, F = cdt([(-X_, FL + .001), (X_, FL + .001), (X_, zt), (-X_, zt)], [q[1:] for q in s.O], step=.24, n=5); P = [L.wall(sd, -L.WT)(u, v, 0) for u, v in V]; b.add('L', P, orient(P, F, (0, -sd, 0))); y = L.yo(zt) - L.WT
            c = [(y, zt), (y - .16, zt + .13), (y - .42, min(CH, zt + .24)), (y - .8, CH - .02), (.35, CH), (0, CH)]; b.grid('L', [[(x, sd * q, z) for q, z in c] for x in np.linspace(-X_, X_, 50)], (0, 0, -1))
        b.cur = 'body'
    # ------------------------------------------------ roof kit
    def torpedo(s, x, y):
        """Static exhaust ventilator: short neck, drum with a slotted waist and a domed lid."""
        b = s.b; z = L.roof_z(y) - .02; n = 18; pr = [(.115, 0), (.115, .055), (.170, .060), (.176, .070), (.176, .100), (.160, .104), (.160, .122), (.185, .126), (.188, .136), (.178, .158), (.13, .184), (.06, .197), (.004, .200)]; V = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z + h) for r, h in pr for k in range(n)]
        b.add('R', V, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(pr) - 1) for k in range(n)]); b.box('R', (.36, .36, .016), (x, y, z + .022), .004, 1)
        for u in (-1, 1):
            for v in (-1, 1): b.cyl('ST', .009, .012, (x + u * .15, y + v * .15, z + .034), 'Z', 6)
    def roof(s):
        b = s.b; b.cur = 'body'
        for i in range(10): s.torpedo(-7.65 + 1.7 * i, .62 if i % 2 else -.62)
        for sx in (1, -1):
            s.torpedo(sx * 9.6, 0)
            for y in (-.62, .62): # hatches over the roof tanks, with filler caps
                sl = math.atan((L.roof_z(abs(y) - .3) - L.roof_z(abs(y) + .3)) / .6); b.box('R', (1.05, .66, .034), (sx * 8.55, y, L.roof_z(abs(y)) + .004), .008, 1, (-math.copysign(sl, y), 0, 0)); b.box('U', (1.11, .72, .02), (sx * 8.55, y, L.roof_z(abs(y)) - .004), .004, 1, (-math.copysign(sl, y), 0, 0)); b.cyl('ST', .055, .05, (sx * 7.95, y * 1.25, L.roof_z(abs(y) * 1.25) + .02), 'Z', 14, .008)
                for u in (-.45, .45): b.cyl('ST', .010, .012, (sx * 8.55 + u, y, L.roof_z(abs(y)) + .026), 'Z', 6)
            for y in (-1.15, 1.15): b.box('K', (.12, .05, .06), (sx * 10.2, y, L.roof_z(y) + .02), .01)
    # ------------------------------------------------ underframe
    def frame(s, piv, keep):
        """Sole bars, cross members, centre pivots, pipes. piv: bogie pivot x. keep: clear length round the bogie."""
        b = s.b; b.cur = 'body'; X_ = L.X_; z = L.Z0 + .02; hw = L._p[0][1]
        for sd in (1, -1):
            b.box('U', (2 * L.EX - .1, .07, .19), (0, sd * (hw - .12), z), .008)
            for x in np.linspace(-X_ + .4, X_ - .4, 24): b.box('U', (.012, .10, .16), (x, sd * (hw - .18), z), 0, 0)
        for x in np.linspace(-X_ + .5, X_ - .5, 19):
            if abs(abs(x) - piv) < keep: continue
            b.box('U', (.07, 2 * hw - .2, .12), (x, 0, z + .03), .006, 1); b.box('U', (.12, 2 * hw - .2, .012), (x, 0, z - .03), .003, 1)
        for sx in (1, -1): b.box('U', (1.0, 2.4, .10), (sx * piv, 0, z + .06), .02); b.box('U', (L.HL - piv - 1.0, .5, .22), (sx * (L.HL + piv + 1.) / 2, 0, z), .02)
        P = lambda m, y, zz, r, e: b.tube(m, [(-e, y, zz), (-e / 2, y, zz), (0, y, zz), (e / 2, y, zz), (e, y, zz)], r, 8); P('PG', -.62, z - .06, .021, L.HL - .1); P('PW', -.50, z - .06, .018, L.HL - .1); P('K', hw - .3, z - .05, .028, L.HL - 1.6)
        for x in np.linspace(-4.6, 4.6, 8): b.box('ST', (.03, .22, .012), (x, -.56, z - .09), .002, 1)
        b.tube('ST', [(-piv + .8, .1, z - .28), (0, .1, z - .30), (piv - .8, .1, z - .28)], .018, 8) # brake pull rod
    def under(s):
        b = s.b; s.frame(7.3915, 1.75)
        for h in s.C['under']: getattr(s, 'u_' + h[0])(*h[1:])
        for sx in (1, -1):
            for sd in (1, -1): b.tube('U', [(sx * 8.72, sd * .95, 1.05), (sx * 8.72, sd * .95, .78), (sx * 8.70, sd * .98, .58)], .085, 14); b.box('U', (.24, .24, .02), (sx * 8.72, sd * .95, .98), .005, 1) # toilet chutes
    def u_cyl(s, x, y):
        """Brake cylinder with its levers."""
        b = s.b; b.cyl('K', .20, .42, (x, y, .80), 'X', 24, .02); b.cyl('ST', .035, .55, (x + .45, y, .80), 'X', 12); b.box('U', (.05, .75, .10), (x + .72, y * .4, .80), .01, 1); b.box('U', (.36, .10, .22), (x, y, 1.0), .01, 1)
        for a in np.linspace(0, 6.283, 9)[:-1]: b.cyl('ST', .013, .02, (x + .215, y + .165 * math.cos(a), .80 + .165 * math.sin(a)), 'X', 6)
    # ------------------------------------------------ inside, seen through the windows
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; FL = L.FL; CH = FL + L.S['ceiling_h']; bays = s.C['bays']; p = s.C['pitch']; ed = [bays[0] - p / 2 + i * p for i in range(len(bays) + 1)]; bz = L.S['berth_z']; g = s.k == 'general'
        for x in ed: b.box('L', (.035, 1.86, 1.90), (x, .56, FL + .95), .004, 1); b.box('L', (.035, .50, 1.90), (x, -1.23, FL + .95), .004, 1); b.box('L', (.03, 1.45, .24), (x, .36, FL + 2.03), .004, 1)
        for i, x in enumerate(bays):
            for sg in (-1, 1):
                for lv in ('lower', 'middle', 'upper'):
                    if lv == 'middle': b.box('BL', (.07, 1.80, .5), (x + sg * (p / 2 - .07), .55, FL + .85), .025)
                    else: b.box('BL' if not (g and lv == 'upper') else 'ST', (.56, 1.82, .07), (x + sg * (p / 2 - .30), .55, FL + bz[lv]), .022)
                b.tube('ST', [(x + sg * (p / 2 - .58), -.36, FL + .05), (x + sg * (p / 2 - .58), -.36, FL + 2.15)], .014, 6)
            for lv in ('side_lower', 'side_upper'): b.box('BL', (p - .12, .54, .07), (x, -1.24, FL + bz[lv]), .022)
            for y in (.35, 1.0): b.cyl('ST', .17, .05, (x, y, CH - .22), 'Z', 16, .01); b.cyl('K', .03, .2, (x, y, CH - .1), 'Z', 8)
        for sx in (1, -1):
            for sd in (1, -1): b.box('L', (1.36, .035, 2.2), (sx * 8.70, sd * .52, FL + 1.1), .004, 1); b.box('L', (.035, .98, 1.9), (sx * 9.39, sd * 1.01, FL + .95), .004, 1); b.box('AL', (.60, .02, 1.75), (sx * 8.7, sd * .495, FL + .9), .006)
        s.lamps = []
        for x in list(bays) + [9.9, -9.9]:
            for y in ((.62, -1.0) if abs(x) < 9 else (0,)): z = CH - .03; b.box('L', (.66, .10, .035), (x, y, z), .008); b.box('E', (.60, .05, .022), (x, y, z - .025), .008); s.lamps.append((x, y, z - .07))
        b.cur = 'body'
    # ------------------------------------------------ paint wear and lettering
    def decal(s, name, cx, cz, w, h, sd, off=.0035, nx=1, nz=1, m='D', flip=False, end=0):
        """A little prouder than on the LHB coaches, so that the lighter detail levels do not swallow the paint."""
        super().decal(name, cx, cz, w, h, sd, off * 1.4 + .006, nx, nz, m, flip, end)
    def wear(s, low=1.72):
        b = s.b; b.cur = 'decals'; EX, Z0 = L.EX, L.Z0; blocked = sorted((q[1] - q[3] / 2 - .046, q[1] + q[3] / 2 + .046) for q in s.O if q[2] - q[4] / 2 < low); u = s.R['grime']
        for sd in (1, -1):
            x = -EX; segs = []
            for a, c in blocked + [(s.x1, s.x1)]:
                while a - x > .05: e = min(a, x + 5.2); segs.append((x, e)); x = e
                x = c
            for i, (a, c) in enumerate(segs):
                f = (c - a) / 6.; o = s.rnd.uniform(0, 1 - f); s.R['_g'] = (u[0] + o * AT, u[1], u[0] + (o + f) * AT, u[3]); s.decal('_g', (a + c) / 2, (Z0 + .004 + low) / 2, c - a, low - Z0, sd, .0022, max(1, int((c - a) / .8)), 6, flip=bool(i % 2))
            for q in blocked: s.decal('_g', (q[0] + q[1]) / 2, (Z0 + L.FL - .03) / 2, q[1] - q[0], L.FL - .03 - Z0, sd, .0022, 1, 3)
            for kind, cx, cz, w, h, r in s.O:
                if kind in ('win', 'toilet') and s.rnd.random() < .85: s.decal('streak', cx, cz - h / 2 - .035 - .20, w * 1.08, .38, sd, .003, 2, 3, flip=s.rnd.random() < .5)
            n = 6; w = (EX + s.x1) / n
            for i in range(n): s.decal('streak', -EX + w * (i + .5), L.ZC - .165, w * .96, .25, sd, .003, 4, 2, flip=bool(i % 2))
        for sx in (1, -1): s.decal('soot', 0, 1.45, 2.9, .95, 1, .004, 6, 3, end=sx)
        n = 7
        for i in range(n): # soot and brake dust settle along the crown
            x = -EX + (i + .5) * 2 * EX / n; w = 2 * EX / n * 1.05; x0, y0, x1, y1 = s.R['soot']; uv = lambda q, v: ((x0 + 2 + (x1 - x0 - 4) * q) / AT, 1 - (y0 + 2 + (y1 - y0 - 4) * v) / AT); A = [(q, v) for v in np.linspace(0, 1, 14) for q in np.linspace(0, 1, 4)]
            b.grid('D', [[(x + (q - .5) * w, *L.roof_pt(math.pi * (.14 + .72 * v), .0215)) for q in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 14)], (0, 0, 1), [uv(*a) for a in A])
    def board(s, node, m, cx, cz, w, h, sd):
        b = s.b; b.cur = 'body'; b.box('AL', (w + .05, .012, h + .05), (cx, sd * (L.yo(cz) + .005), cz), .003); b.cur = node; b.grid(m, [[(cx - sd * (a - .5) * w, sd * (L.yo(cz) + .0125), cz + (c - .5) * h) for a in (0, 1)] for c in (0, 1)], (0, sd, 0), [(0, 0), (1, 0), (0, 1), (1, 1)]); b.cur = 'body'
    def decals(s):
        b = s.b; s.wear(); b.cur = 'decals'; g = s.k == 'general'; z1 = 1.78
        for sd in (1, -1):
            T = lambda n, x, z, w, h: s.decal(n, x, z, w, h, sd, .0055, max(1, int(w / .4)), 2)
            for x in s.C.get('numx', (6.4, -6.4)): T('num', x, z1, 1.50, .183); T('pit', x + .2, 1.36, .42, .178)
            for sx in (1, -1): T('cls', sx * 8.72, 1.80, .40, .25); T('cls2', sx * 8.72, 2.95, .50, .197); T('lift', sx * 5.2, 1.13, .17, .144)
            T('code', 3.4, z1, .58, .178); T('tare', -4.6 if 'numx' not in s.C else 4.6, 1.36, .40, .21)
            if g:
                for sx in (1, -1): T('stripes', sx * 9.25, 2.95, .34, .24); T('stripes', sx * 7.90, 2.95, .62, .24)
        for sx in (1, -1): s.decal('hv', sx * -1.02, 3.06, .17, .17, 1, .006, end=sx); s.decal('stripes', sx * 1.24, 1.42, .16, .16, 1, .006, end=sx)
        for sd in (1, -1):
            for sx in (1, -1): s.board('coachboard', 'CB', sx * 9.225, 2.36, .30, .25, sd)
            s.board('destboard', 'DB', 0, 1.62, 1.45, .227, sd)
    def warp(s):
        """The body narrows a little at the doors, as ICF coaches do."""
        x0, k = s.C.get('taper', (9.36, .042))
        for G in s.b.g.values():
            for i, v in enumerate(G['v']): v = v.copy(); t = np.clip((np.abs(v[:, 0]) - x0) / (L.HL - x0), 0, 1); v[:, 1] *= 1 - k * t * (.4 + .6 * t); G['v'][i] = v

ALLB = False
def copy_bake(src, dst):
    """Overlays take the light baked on the wall right behind them."""
    from mathutils.kdtree import KDTree
    me = src.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = np.empty(n * 4, np.float32); me.color_attributes[BAKE_ATTR].data.foreach_get('color', c); c = c.reshape(-1, 4); hw = L._p[2][1]; keep = np.where((np.abs(co[:, 1]) > hw - .12) | (np.abs(co[:, 0]) > L.HL - .12) | (co[:, 2] > L.ZC) | ALLB)[0]; kd = KDTree(len(keep))
    for i in keep: kd.insert(co[i], int(i))
    kd.balance()
    for o in dst:
        a = o.data.color_attributes.get(BAKE_ATTR) or o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = 0; out = np.zeros((len(o.data.vertices), 4), np.float32)
        for i, v in enumerate(o.data.vertices): near = kd.find_n(v.co, 6); w = np.array([1 / (d + .02) for _, _, d in near]); out[i] = (c[[j for _, j, _ in near]] * w[:, None]).sum(0) / w.sum()
        out[:, :3] = np.minimum(out[:, :3], .12); a.data.foreach_set('color', out.ravel())
def smap(C): # ordinary text for boards: the train is not named
    return C.get('dest', [('यात्री गाड़ी   PASSENGER', 1), ('पूर्व – पश्चिम   DAILY SERVICE', .8)])
def build(id, C, cls=Car):
    """--draft: two quick pictures, no bake, no export."""
    import time; t0 = time.time(); reset(3); s = cls(C); globals()['ALLB'] = C.get('all_bake', False); a, bb = C.get('livery', (BLUE, SKY)); L.RED, L.GREY = a, bb; s.atlas_png, s.R, s.boards = L.atlas(id, C)
    P = repaint(s.atlas_png, s.R, 'dest', smap(C), (20, 30, 90), (238, 232, 205), (20, 30, 90)); P.convert('RGB').save(s.boards['dest']); repaint(s.atlas_png, s.R, 'pit', C.get('pit', [('POH  PER  05/26', 1), ('RET DT  11/27', 1), ('BUILT 2009  ICF', .9)]), (236, 234, 226), None)
    if 'numtext' in C: repaint(s.atlas_png, s.R, 'num', [(C['numtext'], 1)], (236, 234, 226), None)
    s.shell(); s.windows(); s.roof(); s.under(); s.interior(); s.decals(); s.extra(); s.warp(); O = s.finish(); print(f'built {id}: {tris(O.values())} tris in {time.time()-t0:.0f}s'); draft = '--draft' in sys.argv
    warm = (1, .87, .68) if s.C.get('warm', True) else (1, .95, .86)
    for x, y, z in s.lamps: lamp('AREA', (x, y, z), 14, warm, .6, size_y=.08)
    if not draft:
        gp = box('GROUND', (60, 40, .02), (0, 0, -.25), mat('GROUNDM', '#6a6052', .95)); skip = [O[k] for k in ('glass', 'decals', 'glass_cab') if k in O]
        for o in skip: o.hide_render = True
        bake_light([o for o in O.values() if o not in skip and o.name not in ('coachboard', 'destboard')], samples=C.get('bake', 20), lamp_gain=1.15)
        for o in skip: o.hide_render = False
        bpy.data.objects.remove(gp); copy_bake(O['body'], [O[k] for k in ('decals', 'coachboard', 'destboard') if k in O]); print(f'baked in {time.time()-t0:.0f}s')
    for n, eye, at, env, ln in C.get('shots', SHOTS): preview(f'{id}-{n}', eye, at, env, ln, (1100, 620), 10)
    if draft: return O
    HX = L.DX + L.DW / 2 - .01
    for n in ('door_fl', 'door_fr', 'door_rl', 'door_rr'):
        if n not in O: continue
        o = O.pop(n); sx = 1 if n[5] == 'f' else -1; sd = 1 if n[6] == 'l' else -1; x0, k = C.get('taper', (9.36, .042)); t = max(0, min(1, (HX - x0) / (L.HL - x0))); pv = Vector((sx * HX, sd * (L.yo(2.2) * (1 - k * t * (.4 + .6 * t)) - .06), L.FL)); o.data.transform(Matrix.Translation(-pv)); o.name = n + '_mesh'; o.data.name = n + '_mesh'; h = link(bpy.data.objects.new(n, None)); h.location = pv; o.parent = h; h['open'] = round(sx * sd * 1.48, 3); O[n] = h; O[n + '_mesh'] = o
    for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    export(id, list(O.values())); return O
Car.extra = lambda s: None
SHOTS = [('d', (14.5, -7.0, 5.6), (7.4, 0, 2.3), 'day', 34), ('c', (3.2, 7.5, 2.5), (0.8, 0, 2.05), 'day', 30)]
