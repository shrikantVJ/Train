"""Fast numpy mesh builder and Dravidian ornament parts for lm_tamil. Owner: lm_tamil. Blender axes, metres, z up, parts face -Y."""
import numpy as np, math, random, os, sys
sys.path.insert(0, '/home/user/work/khidki/blender/lib'); sys.path.insert(0, '/home/user/work/khidki/blender/assets')
from kit import *
from lm_tamil_tex import NAMES, ROWS, D, W
IDX = {n: i for i, n in enumerate(NAMES)}
R = random.Random(22102)
MATS = ['atlas', 'gold', 'granite', 'plaster_w', 'plaster_c', 'rock', 'emit_w', 'emit_r', 'tile', 'conc']
MI = {n: i for i, n in enumerate(MATS)}

def materials():
    def tex(name, a, n, rough, ns=1.):
        m = mat(name, (1, 1, 1), rough, spec=.35); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
        i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{D}/{a}'); nt.links.new(i.outputs[0], b.inputs['Base Color'])
        j = nt.nodes.new('ShaderNodeTexImage'); j.image = bpy.data.images.load(f'{D}/{n}'); j.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value = ns; nt.links.new(j.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal']); return m
    return [tex('lmt_painted_stucco', 'atlas_a.png', 'atlas_n.png', .78), mat('lmt_gilded_copper', (.86, .52, .16), .34, 1.), mat('T_granite__temple_base', (.62, .56, .48), .85), mat('T_plaster__limewash', (.86, .83, .75), .85), mat('T_plaster__cream', (.84, .70, .47), .85),
            tex('lmt_rock', 'rock_a.png', 'rock_n.png', .92, 1.3), mat('EMIT_warm_bulb', (1, .8, .5), .4, emit=(1, .72, .38), emit_strength=6), mat('EMIT_beacon_red', (1, .1, .05), .4, emit=(1, .05, .02), emit_strength=8), mat('T_roof_tile_clay__roof', (.55, .25, .16), .85), mat('T_concrete_worn__walk', (.58, .55, .49), .9)]

class Part:
    """Triangle soup template. F verts split where hard. slot: per-face int, uvm: 0 swatch (uv local 0..1), 1 = final uv."""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.sl = []; s.sm = []; s.n = 0; s.names = []
    def slot(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def quad_grid(s, P, slot, smooth=True, closed=False, uv=None):
        """P: rows x cols x 3."""
        P = np.asarray(P, float); r, c = P.shape[:2]; z0, z1 = P[..., 2].min(), P[..., 2].max(); k = s.slot(slot); C = c if closed else c - 1
        def add(i, j, i2, j2, idx):
            for t in ((0, 1, 2), (0, 2, 3)):
                q = [idx[x] for x in t]; p = [P[a] for a in q]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-9: continue
                s.f.append([(q0[0] * c + q0[1] + s.n) for q0 in q]); s.uv.append([(.5, (P[a][2] - z0) / max(z1 - z0, 1e-6)) for a in q]); s.sl.append(k); s.sm.append(smooth)
        if smooth:
            for i in range(r - 1):
                for j in range(C): add(i, j, 0, 0, [(i, j), (i, (j + 1) % c), (i + 1, (j + 1) % c), (i + 1, j)])
            s.v += P.reshape(-1, 3).tolist(); s.n += r * c
        else:
            for i in range(r - 1):
                for j in range(C):
                    q = [P[i, j], P[i, (j + 1) % c], P[i + 1, (j + 1) % c], P[i + 1, j]]
                    for t in ((0, 1, 2), (0, 2, 3)):
                        p = [q[x] for x in t]
                        if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-9: continue
                        s.v += [list(x) for x in p]; s.f.append([s.n, s.n + 1, s.n + 2]); s.n += 3; s.uv.append([(.5, (x[2] - z0) / max(z1 - z0, 1e-6)) for x in p]); s.sl.append(k); s.sm.append(False)
    def poly(s, pts, slot, z=None):
        """flat convex-ish fan"""
        k = s.slot(slot); pts = [list(map(float, p)) for p in pts]; zs = [p[2] for p in pts]; z0, z1 = min(zs), max(zs); c = np.mean(pts, 0).tolist(); m = len(pts); s.v += pts + [c]
        for i in range(m): j = (i + 1) % m; s.f.append([s.n + i, s.n + j, s.n + m]); s.uv.append([(.5, (p[2] - z0) / max(z1 - z0, 1e-6)) for p in (pts[i], pts[j], c)]); s.sl.append(k); s.sm.append(False)
        s.n += m + 1
    def ring(s, secs, slot, n=6, smooth=True, sq=0., cap=True, rot=0.):
        """lathe with elliptical sections [(z, rx, ry, cx, cy)]; sq>0 squares it"""
        a = np.arange(n) / n * 2 * math.pi + rot; ca, sa = np.cos(a), np.sin(a)
        if sq: k = (np.abs(ca) ** (2 / (1 - sq) if sq < 1 else 99) + np.abs(sa) ** (2 / (1 - sq) if sq < 1 else 99)) ** (-(1 - sq) / 2); ca, sa = ca * k, sa * k
        P = [[(x[3] + x[1] * ca[i], x[4] + x[2] * sa[i], x[0]) for i in range(n)] for x in [(*y, 0, 0)[:5] if len(y) == 3 else y for y in secs]]
        s.quad_grid(P, slot, smooth, True)
        if cap: s.poly(P[-1], slot)
    def box(s, x0, x1, y0, y1, z0, z1, slot, top=True, back=False, bottom=False, tp=0.):
        A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; B = [(x0 + tp, y0 + tp), (x1 - tp, y0 + tp), (x1 - tp, y1 - tp), (x0 + tp, y1 - tp)]
        for i in range(4):
            if i == 2 and not back: continue
            j = (i + 1) % 4; s.quad_grid([[(*A[i], z0), (*A[j], z0)], [(*B[i], z1), (*B[j], z1)]], slot, False)
        if top: s.quad_grid([[(*B[0], z1), (*B[1], z1)], [(*B[3], z1), (*B[2], z1)]], slot, False)
        if bottom: s.quad_grid([[(*A[3], z0), (*A[2], z0)], [(*A[0], z0), (*A[1], z0)]], slot, False)
    def arch(s, w, h, y0, y1, slot, inner=None, base=0., n=10, thick=.2, cx=0., leg=.35):
        """horseshoe / prabhavali ring facing -Y; width 2w, height h, optional filled inner slot recessed"""
        t = np.linspace(-.18 * math.pi, 1.18 * math.pi, n + 1) if leg == 0 else np.linspace(0, math.pi, n + 1)
        def curve(k): 
            pts = [(cx + w * k * math.cos(a), base + (h * leg if leg else h * .40) + (h * (1 - leg) if leg else h * .60) * math.sin(a) * (1 if k == 1 else (h * (1 - leg) - w * (1 - k)) / (h * (1 - leg)))) for a in t]
            return ([(cx + w * k, base)] + pts + [(cx - w * k, base)]) if leg else pts
        o, i = curve(1.), curve(1 - thick); 
        s.quad_grid([[(x, y0, z) for x, z in i], [(x, y0, z) for x, z in o]][::-1] if False else [[(x, y0, z) for x, z in o], [(x, y0, z) for x, z in i]], slot, False)
        s.quad_grid([[(x, y1, z) for x, z in o], [(x, y0, z) for x, z in o]], slot, True)
        ym = y0 + (y1 - y0) * .6
        if n > 7: s.quad_grid([[(x, y0, z) for x, z in i], [(x, ym, z) for x, z in i]], slot, True)
        else: ym = y0 + .01
        if inner: s.poly([(x, ym, z) for x, z in i], inner)
    def fin(s):
        s.V = np.array(s.v); s.F = np.array(s.f); s.UV = np.array(s.uv); s.SL = np.array(s.sl); s.SM = np.array(s.sm); return s

# ---------- templates per detail level ----------
def figure(L, seat=False, arms=2, arch=True):
    p = Part(); n = [6, 4, 3][L]
    if L == 2:
        p.box(-.14, .14, -.1, .05, 0, .5, 'cloth', False, tp=.02); p.box(-.12, .12, -.1, .05, .5, .74, 'skin'); p.box(-.06, .06, -.09, .02, .74, 1, 'crown', tp=.03); return p.fin()
    if L == 1:
        if arch: p.arch(.30, .99, .02, .10, 'arch', None, .05, 5, .26, leg=.45)
        p.box(-.2, .2, -.16, .1, 0, .07, 'ped'); b = .22 if seat else .47; k = 1.28 if seat else 1; z = lambda t: b + t * k; q4 = math.pi / 4
        p.ring([(.07, .30, .19), (b, .17, .13)] if seat else [(.07, .15, .10), (b, .13, .11)], 'cloth', 4, cap=False, rot=q4); p.ring([(b, .12, .10), (z(.19), .17, .11), (z(.27), .05, .05)], 'skin', 4, cap=False, rot=q4)
        p.ring([(z(.25), .06, .07), (z(.34), .085, .085), (z(.38), .06, .06)], 'skin', 5, cap=False); p.ring([(z(.36), .09, .09), (z(.45), .055, .055), (z(.53), .01, .01)], 'crown', 5, cap=False)
        for q in (-1, 1): p.quad_grid([[(q * .13, -.10, z(.20)), (q * .24, -.06, z(.13)), (q * .13, .02, z(.22))][::q], [(q * .16, -.19, z(.04)), (q * .22, -.15, z(.04)), (q * .19, -.06, z(.06))][::q]][::-1], 'skin', True)
        return p.fin()
    p.box(-.21, .21, -.17, .12, 0, .07, 'ped')
    if arch: p.arch(.30, .99, .02, .10, 'arch', None, .05, [7, 5][L], .26, leg=.45)
    if seat: p.ring([(.07, .27, .15, 0, -.04), (.17, .26, .14, 0, -.04), (.26, .13, .10)], 'cloth', n); b = .22; k = 1.28
    else:
        for q in (-1, 1): p.ring([(.07, .075, .075, q * .065, -.03), (.47, .085, .09, q * .045, -.01)], 'cloth', 5, cap=False)
        p.ring([(.42, .125, .10), (.51, .115, .09)], 'gold', n, cap=False); b = .47; k = 1
    z = lambda t: b + t * k
    p.ring([(z(0), .10, .08), (z(.10), .088, .07), (z(.20), .125, .085), (z(.255), .10, .07), (z(.275), .04, .04)] if L == 0 else [(z(0), .10, .08), (z(.2), .13, .08), (z(.27), .05, .04)], 'skin', n)
    if L == 0: p.ring([(z(.20), .115, .095), (z(.235), .095, .085)], 'gold', n, cap=False)
    p.ring([(z(.265), .035, .04, 0, -.01), (z(.30), .062, .065, 0, -.015), (z(.35), .066, .066, 0, -.01), (z(.385), .045, .045, 0, -.01)] if L == 0 else [(z(.265), .05, .05), (z(.33), .068, .066), (z(.385), .05, .05)], 'skin', n)
    p.ring([(z(.365), .073, .072, 0, -.008), (z(.40), .062, .06), (z(.47), .042, .042), (z(.53), .008, .008)], 'crown', n)
    if L == 0:
        for q in (-1, 1):
            for a in range(arms // 2):
                up = a == 1; e = (q * (.21 + .02 * a), .0 if up else -.03, z(.13 if not up else .19)); h = (q * (.23 if up else .13), -.05 if up else -.17, z(.30) if up else z(.10 if q > 0 else .20)); sh = (q * .115, 0, z(.215))
                for u, v, r0, r1 in ((sh, e, .034, .026), (e, h, .027, .022)):
                    u, v = np.array(u), np.array(v); d = (v - u) / np.linalg.norm(v - u); s1 = np.cross(d, (0, 1, .01)); s1 /= np.linalg.norm(s1); s2 = np.cross(d, s1); p.quad_grid([[c + r * (s1 * math.cos(t) + s2 * math.sin(t)) for t in (0, 2.09, 4.19)] for c, r in ((u, r0), (v, r1))], 'skin', True, True)
                if up: p.ring([(h[2] - .02, .02, .02, h[0], h[1]), (h[2] + .03, .035, .012, h[0], h[1]), (h[2] + .07, .01, .01, h[0], h[1])], 'gold', 4)
    else:
        for q in (-1, 1): p.box(q * .17 - .03, q * .17 + .03, -.10, .02, z(.02), z(.22), 'skin')
    return p.fin()
def pilaster(L):
    """unit height, unit-ish width .1"""
    p = Part(); b = lambda w, d, z0, z1, s: p.box(-w, w, -d, .02, z0, z1, s, L < 2)
    if L == 2: b(.05, .05, 0, 1, 'shaft'); return p.fin()
    if L == 1:
        p.box(-.05, .05, -.055, .02, 0, .80, 'shaft', False); p.box(-.09, .09, -.10, .02, .78, .87, 'gold', bottom=True); p.quad_grid([[(-.06, -.075, .87), (.06, -.075, .87)], [(-.06, -.075, 1), (.06, -.075, 1)]], 'cap', False); return p.fin()
    b(.075, .085, 0, .09, 'cap'); b(.048, .055, .09, .70, 'shaft')
    if L == 0: b(.06, .068, .40, .44, 'cap'); p.ring([(.70, .05, .05), (.74, .075, .075), (.79, .078, .078), (.83, .045, .045)], 'gold', 8, cap=False)
    else: b(.07, .07, .72, .82, 'gold')
    b(.10, .11, .84, .885, 'cap'); b(.055, .07, .885, 1, 'shaft'); 
    if L == 0: p.box(-.13, .13, -.075, .0, .94, 1, 'cap')
    return p.fin()
def nasi(L):
    """kudu horseshoe window, unit width 1, height ~1.15"""
    p = Part(); n = [12, 6, 4][L]; p.arch(.5, 1., -.10, .1, 'arch', 'inner', 0, n, .22, leg=0)
    if L == 0:
        p.arch(.34, .70, -.16, .0, 'gold', None, .12, n - 2, .20, leg=0); p.ring([(.98, .10, .06), (1.05, .13, .07), (1.16, .05, .04), (1.25, .005, .005)], 'gold', 5, cap=False)
        p.ring([(.24, .13, .06, 0, -.05), (.42, .10, .07, 0, -.06), (.50, .05, .05, 0, -.07), (.58, .07, .06, 0, -.07), (.68, .02, .02, 0, -.06)], 'skin', 5)
        for q in (-1, 1): p.box(q * .47 - .09, q * .47 + .09, -.13, .08, .02, .14, 'gold')
    if L == 1: p.ring([(.97, .11, .07), (1.06, .12, .07), (1.24, .005, .005)], 'gold', 4, cap=False); p.quad_grid([[(-.13, -.02, .18), (0, -.12, .22), (.13, -.02, .18)], [(-.04, -.02, .66), (0, -.06, .68), (.04, -.02, .66)]], 'skin', True)
    return p.fin()
def kuta(L):
    """square corner shrine, unit width 1, height 1.9"""
    p = Part(); n = [16, 8, 4][L]; rot = math.pi / n if L else 0
    p.box(-.46, .46, -.46, .46, 0, .10, 'trim', back=True); p.box(-.36, .36, -.36, .36, .10, .62, 'body', False, True)
    if L < 1:
        for x in (-1, 1):
            for y in (-1, 1): p.box(x * .37 - .055, x * .37 + .055, y * .37 - .055, y * .37 + .055, .10, .62, 'pil', False, True)
        if L == 0:
            for a in range(4): 
                c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]; q = Part(); q.arch(.17, .42, -.40, -.34, 'gold', 'inner', .12, 6, .24, leg=.5); _merge(p, q, a)
    p.box(-.52, .52, -.52, .52, .62, .68, 'trim', back=True, bottom=True); p.box(-.47, .47, -.47, .47, .68, .78, 'eave', back=True, tp=.12)
    p.ring([(.78, .30, .30), (.92, .32, .32)] if L < 2 else [(.78, .32, .32), (.92, .32, .32)], 'body', n, sq=.5, cap=False, rot=rot)
    p.ring([(.90, .44, .44), (.98, .50, .50), (1.12, .48, .48), (1.28, .39, .39), (1.42, .24, .24), (1.50, .12, .12)] if L < 1 else [(.90, .46, .46), (1.06, .50, .50), (1.28, .39, .39), (1.5, .12, .12)] if L < 2 else [(.9, .47, .47), (1.12, .48, .48), (1.5, .12, .12)], 'roof', n, sq=.45, rot=rot)
    if L < 2:
        for a in range(4): q = Part(); q.arch(.22, .44, -.54, -.36, 'gold', 'inner', .92, [8, 4][L], .25, leg=0); _merge(p, q, a)
        p.ring([(1.50, .15, .15), (1.55, .06, .06), (1.62, .10, .10), (1.70, .09, .09), (1.76, .03, .03), (1.90, .004, .004)] if L == 0 else [(1.5, .06, .06), (1.64, .11, .11), (1.9, .004, .004)], 'fin', [8, 4][L], cap=False)
    return p.fin()
def shala(L, ratio=2.):
    """oblong wagon-roof shrine; length = ratio, depth 1, height ~1.9"""
    p = Part(); w = ratio / 2; p.box(-w, w, -.46, .4, 0, .10, 'trim'); p.box(-w + .1, w - .1, -.36, .4, .10, .62, 'body', False)
    if L < 2:
        m = max(3, int(ratio * (1.6 if L == 0 else 1.) + 1))
        for i in range(m): x = (-w + .14) + (2 * w - .28) * i / (m - 1); p.box(x - .05, x + .05, -.43, -.3, .10, .62, 'pil', False)
        q = Part(); q.arch(.22, .46, -.42, -.35, 'gold', 'inner', .10, [8, 4][L], .22, leg=.5); _merge(p, q, 0)
    p.box(-w - .06, w + .06, -.52, .4, .62, .68, 'trim', bottom=True); p.box(-w - .02, w + .02, -.47, .4, .68, .80, 'eave', tp=.1)
    n = [10, 5, 3][L]; sec = [(-.40 * math.cos(math.pi * t) * (1 + .14 * math.sin(math.pi * min(1, 2 * min(t, 1 - t)))), .80 + .66 * math.sin(math.pi * t) ** .8) for t in np.linspace(0, 1, n + 1)]
    xs = np.linspace(-w + .08, w - .08, [max(2, int(ratio * 3)), 2, 2][L] + (L == 0)); p.quad_grid([[(x, y, z) for y, z in sec] for x in xs][::-1], 'roof', True)
    if L < 2:
        for e in (-1, 1):
            q = Part(); q.arch(.50, .84, -w - .02, -w + .16, 'gold', 'inner', .74, [10, 5][L], .22, leg=0); _merge(p, q, 1 if e > 0 else 3)
        q = Part(); q.arch(.34, .62, -.56, -.30, 'gold', 'inner', .80, [10, 5][L], .24, leg=0); _merge(p, q, 0)
        for i in range(3): x = (i - 1) * w * .62; p.ring([(1.44, .08, .08, x, 0), (1.50, .035, .035, x, 0), (1.57, .075, .075, x, 0), (1.65, .03, .03, x, 0), (1.80, .003, .003, x, 0)] if L == 0 else [(1.44, .04, .04, x, 0), (1.57, .09, .09, x, 0), (1.80, .003, .003, x, 0)], 'fin', [6, 4][L], cap=False)
    else:
        for e in (-1, 1): p.poly([(e * (w - .08), -y * e, z) for y, z in sec], 'gold')
    return p.fin()
def _merge(p, q, quarter):
    a = quarter * math.pi / 2; c, s = round(math.cos(a)), round(math.sin(a)); m = [p.slot(n) for n in q.names]
    p.v += [[x * c - y * s, x * s + y * c, z] for x, y, z in q.v]; p.f += [[i + p.n for i in f] for f in q.f]; p.uv += q.uv; p.sl += [m[k] for k in q.sl]; p.sm += q.sm; p.n += q.n
def kalasam(L):
    p = Part(); p.ring([(0, .30, .30), (.05, .34, .34), (.10, .20, .20), (.14, .16, .16), (.20, .34, .34), (.30, .48, .48), (.40, .46, .46), (.48, .28, .28), (.52, .20, .20), (.55, .30, .30), (.58, .22, .22), (.64, .15, .15), (.70, .20, .20), (.76, .13, .13), (.90, .05, .05), (1, .004, .004)] if L < 1 else [(0, .3, .3), (.14, .16, .16), (.32, .48, .48), (.5, .2, .2), (.58, .28, .28), (.7, .16, .16), (1, .01, .01)], 'fin', [16, 8, 5][L]); return p.fin()
def yali(L):
    """rearing lion-bracket / bull silhouette: couchant Nandi, unit length 1, faces -Y"""
    p = Part(); n = [8, 5, 4][L]
    p.box(-.28, .28, -.5, .5, 0, .10, 'ped', back=True); P = [(-.42, .12, .14, .30), (-.30, .20, .22, .32), (.0, .22, .24, .32), (.30, .22, .22, .30), (.44, .08, .10, .26)]
    a = np.arange(n) / n * 2 * math.pi; p.quad_grid([[(rx * math.cos(t), y, z + rz * math.sin(t)) for t in a] for y, rx, rz, z in P][::-1], 'skin', True, True)
    p.ring([(.40, .12, .14, 0, -.28), (.60, .10, .12, 0, -.38), (.76, .10, .15, 0, -.44), (.84, .05, .06, 0, -.40)], 'skin', n); p.ring([(.50, .13, .10, 0, -.12), (.62, .07, .07, 0, -.10)], 'skin', n)
    if L < 2:
        for q in (-1, 1): p.ring([(.80, .03, .03, q * .08, -.38), (.96, .008, .008, q * .13, -.36)], 'gold', 4); p.box(q * .20 - .06, q * .20 + .06, -.52, -.10, .10, .20, 'skin')
        p.ring([(.42, .15, .17, 0, -.29), (.46, .14, .16, 0, -.31)], 'cloth', n, cap=False)
    return p.fin()

# ---------- mesh accumulator ----------
class Mesh:
    def __init__(s): s.V = []; s.F = []; s.UV = []; s.M = []; s.S = []; s.n = 0
    def raw(s, V, F, UV, M, S):
        s.V.append(np.asarray(V, float)); s.F.append(np.asarray(F) + s.n); s.UV.append(np.asarray(UV, float)); s.M.append(np.full(len(F), M) if np.isscalar(M) else np.asarray(M)); s.S.append(np.full(len(F), S) if np.isscalar(S) else np.asarray(S)); s.n += len(V)
    def put(s, P, T, cols):
        """T: 4x4; cols: slot -> swatch name, or '@gold' etc for a material"""
        V = P.V @ T[:3, :3].T + T[:3, 3]; F = P.F
        if np.linalg.det(T[:3, :3]) < 0: F = F[:, ::-1]
        uv = np.empty_like(P.UV); m = np.zeros(len(F), int)
        for k, n in enumerate(P.names):
            c = cols.get(n, cols.get('*', 'cream')); w = P.SL == k
            if c[0] == '@': m[w] = MI[c[1:]]; q = (P.V[P.F[w]] @ T[:3, :3].T); uv[w] = q[..., [0, 2]] + q[..., [1, 1]] * [1, 0]; continue
            i = IDX[c]; ju = R.uniform(-.12, .12); uv[w, :, 0] = ((i % 16) + .5 + ju) / 16; uv[w, :, 1] = 1 - ((i // 16) + .64 - .28 * P.UV[w][..., 1]) / 16
        if np.linalg.det(T[:3, :3]) < 0: uv = uv[:, ::-1]
        s.raw(V, F, uv, m, P.SM)
    def grid(s, P, tag, u=None, v=None, smooth=True, closed=False, flip=False):
        """rows x cols points. tag: swatch, 'S:strip' (u metres along cols, v 0..1 per row) or '@mat' (uv metres)"""
        P = np.asarray(P, float); r, c = P.shape[:2]
        if closed: P = np.concatenate([P, P[:, :1]], 1); c += 1
        if u is None: u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))])
        lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]); H = lv[-1] or 1; v = lv / H if v is None else np.asarray(v, float)
        if np.ndim(u) == 1: u = np.tile(u, (r, 1))
        vv = np.tile(v[:, None], (1, c)); i, j = np.meshgrid(np.arange(r - 1), np.arange(c - 1), indexing='ij'); a = (i * c + j).ravel(); q = np.stack([a, a + 1, a + c + 1, a + c], 1)
        if flip: q = q[:, ::-1]
        F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); V = P.reshape(-1, 3); m = 0
        ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = F[ar > 1e-8]; U = u.ravel()[F]; VV = vv.ravel()[F]
        if tag[0] == '@': m = MI[tag[1:]]; uv = np.stack([U, VV * H], -1)
        elif tag[:2] == 'S:': y, h = ROWS[tag[2:]]; uv = np.stack([U / H * h / W, 1 - (y + h - 1.5 - VV * (h - 3)) / W], -1)
        else: k = IDX[tag]; uv = np.stack([np.full_like(U, ((k % 16) + .5 + R.uniform(-.1, .1)) / 16), 1 - ((k // 16) + .64 - .28 * VV) / 16], -1)
        if not smooth:
            V = V[F].reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3)
        s.raw(V, F, uv, m, smooth)
    def slab(s, pts, z, tag, up=True):
        """flat polygon (convex or star from centroid) at height z"""
        P = np.array([(x, y, z) for x, y in pts], float); c = P.mean(0); V = np.concatenate([P, c[None]]); n = len(P); F = np.array([(i, (i + 1) % n, n) if up else ((i + 1) % n, i, n) for i in range(n)])
        if tag[0] == '@': uv = V[F][..., :2]; m = MI[tag[1:]]
        else: k = IDX[tag]; uv = np.tile([((k % 16) + .5) / 16, 1 - ((k // 16) + .45) / 16], (n, 3, 1)); m = 0
        s.raw(V, F, uv, m, False)
    def box(s, x0, x1, y0, y1, z0, z1, tag, top=None, bottom=False, tp=0., b=0.):
        """bevel b gives a chamfered top edge"""
        A = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); N = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]); rows = [(0, z0), (tp, z1 - b)] + ([(tp + b, z1)] if b else [])
        for i in range(4): j = (i + 1) % 4; s.grid([[(*(A[i] + N[i] * o), z), (*(A[j] + N[j] * o), z)] for o, z in rows], tag, smooth=False)
        s.slab(A + N * rows[-1][0], z1, top or tag)
        if bottom: s.slab(A, z0, tag, False)
    def loft(s, plan, prof, flip=False):
        """plan: CCW axis-aligned polygon; prof: [(offset, z, tag of the segment ABOVE this point, smooth)]"""
        P = np.asarray(plan, float); n = len(P); e = np.roll(P, -1, 0) - P; L = np.linalg.norm(e, axis=1); nn = np.stack([e[:, 1], -e[:, 0]], 1) / L[:, None]; mit = nn + np.roll(nn, 1, 0); par = np.abs((nn * np.roll(nn, 1, 0)).sum(1)) > .9; mit[par] = nn[par]
        dot = (nn * np.roll(nn, 1, 0)).sum(1); gen = (np.abs(dot) > 1e-3) & ~par; mit[gen] = mit[gen] / (1 + dot[gen])[:, None]
        cu = np.concatenate([[0], np.cumsum(L)]); k = 0
        while k < len(prof) - 1:
            m = k + 1
            while prof[k][3] and m < len(prof) - 1 and prof[m][3] and prof[m][2] == prof[k][2]: m += 1
            rows = prof[k:m + 1]; z = np.array([(q[0], q[1]) for q in rows]); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]); lv /= lv[-1] or 1
            for i in range(n):
                j = (i + 1) % n; seg = max(1, int(L[i] / 6)); f = np.linspace(0, 1, seg + 1)
                s.grid([[tuple((P[i] + mit[i] * o) * (1 - t) + (P[j] + mit[j] * o) * t) + (zz,) for t in f] for o, zz in z], prof[k][2], u=cu[i] + L[i] * f, v=lv, smooth=len(rows) > 2)
            k = m
    def build(s, name):
        V = np.concatenate(s.V); F = np.concatenate(s.F); UV = np.concatenate(s.UV); M = np.concatenate(s.M); S = np.concatenate(s.S); m = materials(); used = sorted(set(M.tolist())); me = bpy.data.meshes.new(name)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); me.polygons.foreach_set('use_smooth', S.astype(bool))
        for k in used: me.materials.append(m[k])
        me.polygons.foreach_set('material_index', np.searchsorted(used, M).astype(np.int32)); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', UV.astype(np.float32).ravel()); me.update(calc_edges=True); me.validate(); o = link(bpy.data.objects.new(name, me)); print(name, len(F), 'tris', [MATS[k] for k in used]); return o

def TR(x=0, y=0, z=0, s=1., rz=0., sx=None, sy=None, sz=None):
    c, k = math.cos(rz), math.sin(rz); m = np.eye(4); m[:3, :3] = np.array([[c, -k, 0], [k, c, 0], [0, 0, 1]]) @ np.diag([sx or s, sy or s, sz or s]); m[:3, 3] = (x, y, z); return m
def side(a, b, k, t, z, out=0., s=1., sx=None, sy=None, sz=None):
    """Transform on side k of a rectangle half-size a,b (0 front -Y, 1 right +X, 2 back, 3 left), t metres along the face, facing outward."""
    x, y, r = [(t, -b - out, 0), (a + out, t, math.pi / 2), (-t, b + out, math.pi), (-a - out, -t, -math.pi / 2)][k]; return TR(x, y, z, s, r, sx, sy, sz)
def plan(a, b, long, short):
    """Rectangle with stepped projections. long/short: [(centre, half width, projection)] sorted, for the +-Y and +-X faces."""
    P = []
    def face(items, half, f):
        out = []; 
        for c, w, p in items:
            for t, q in ((c - w, 0), (c - w, p), (c + w, p), (c + w, 0)): out.append(f(t, q))
        return out
    P.append((-a, -b)); P += face(long, a, lambda t, q: (t, -b - q)); P.append((a, -b)); P += face(short, b, lambda t, q: (a + q, t)); P.append((a, b)); P += face(long, a, lambda t, q: (-t, b + q)); P.append((-a, b)); P += face(short, b, lambda t, q: (-a - q, -t)); return P
