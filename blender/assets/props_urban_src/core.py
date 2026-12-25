"""Mesh builder for props_urban: writes facade geometry with atlas UVs and exact normals, at three authored levels of detail."""
import math, random, zlib, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CELLS = json.load(open(f'{HERE}/atlas/cells.json'))
ROW = {'heavy': (0, 3.2), 'patch': (3.2, 3.2), 'clean': (6.4, 3.2), 'dado': (9.6, 3.2), 'conc': (12.8, 1.6), 'brick': (14.4, 1.6)}
def rng(*k): return random.Random(zlib.crc32(repr(k).encode()))
SZ = {'X': (2048, 2048), 'E': (2048, 1024), 'K': (512, 512)}

class Paint:
    """mat key + uv(a, b, wa, wb): a, b local metres on the face, wa/wb the face size."""
    def __init__(s, mat, uv, front=None): s.mat = mat; s.uv = uv; s.front = front
def wall(mat, row='heavy', off=0., v0=0.):
    y0, h = ROW[row]
    def f(a, b, *_):
        t = min(max(b - v0, .03), h - .03); return ((a + off) / 16, 1 - (y0 + h - t) / 16)
    return Paint(mat, f)
def band(mat, off=0.):
    """Painted slab bands, sills, coping: moderately weathered part of the plaster sheet."""
    return Paint(mat, lambda a, b, *_: ((a + off) / 16, 1 - (1.7 + (b * .7) % .8) / 16))
def conc(mat='W_conc', off=0.):
    return Paint(mat, lambda a, b, *_: ((a + off) / 16, 1 - (12.8 + 1.6 - min(max(b % 3.2 if b % 3.2 < 1.6 else 3.2 - b % 3.2, .03), 1.57)) / 16))
def cell(name, mat='X', inset=1.5, flip=False):
    x, y, w, h = CELLS[name]; W, H = SZ[mat]
    def f(a, b, wa, wb): u, v = a / max(wa, 1e-6), b / max(wb, 1e-6); u = 1 - u if flip else u; return ((x + inset + (w - 2 * inset) * u) / W, 1 - (y + h - inset - (h - 2 * inset) * v) / H)
    return Paint(mat, f)
def sw(name):
    x, y, w, h = CELLS['s_' + name]; return Paint('X', lambda a, b, *_: ((x + 14 + (a * 9) % 36) / 2048, 1 - (y + 14 + (b * 9) % 36) / 2048))
def glow(name): x, y, w, h = CELLS[name]; return Paint('E', lambda a, b, *_: ((x + 128) / 2048, 1 - (y + 128) / 1024))
def tile(mat, s=1.): return Paint(mat, lambda a, b, *_: (a * s, b * s))

class Fr:
    """Local frame: u right along the wall, v up, w outwards."""
    def __init__(s, o, u, v, w): s.o, s.u, s.v, s.w = (np.array(x, float) for x in (o, u, v, w))
    def p(s, a, b, c): return s.o + s.u * a + s.v * b + s.w * c
    def at(s, a=0, b=0, c=0): return Fr(s.p(a, b, c), s.u, s.v, s.w)
    def yaw(s, t): c, k = math.cos(t), math.sin(t); return Fr(s.o, s.u * c - s.w * k, s.v, s.w * c + s.u * k)
    def pitch(s, t): c, k = math.cos(t), math.sin(t); return Fr(s.o, s.u, s.v * c - s.w * k, s.w * c + s.v * k)
    def roll(s, t): c, k = math.cos(t), math.sin(t); return Fr(s.o, s.u * c + s.v * k, s.v * c - s.u * k, s.w)
def side(x, y, d):
    """Wall frame whose outside faces d: '+x' '-x' '+y' '-y'; origin at ground centre of that face."""
    w = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0)}[d]; u = np.cross((0, 0, 1), w); return Fr((x, y, 0), u, (0, 0, 1), w)
WORLD = Fr((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))

class MB:
    def __init__(s, lv): s.lv = lv; s.V = []; s.F = []; s.UV = []; s.N = []; s.M = []; s.mats = []; s.lamps = []
    def mi(s, k):
        if k not in s.mats: s.mats.append(k)
        return s.mats.index(k)
    def poly(s, pts, uvs, mat, ns):
        i = len(s.V); s.V += [tuple(p) for p in pts]; s.F.append(tuple(range(i, i + len(pts)))); s.UV += uvs; s.N += [tuple(n) for n in ns]; s.M.append(s.mi(mat))
    def quad(s, fr, a0, a1, b0, b1, c, P, back=False, oa=0., ob=0.):
        """Quad on the plane w=c of a frame. A paint with .per=(start, step) is split so mirrored rows do not stretch."""
        if getattr(P, 'per', None):
            z0, st = P.per; k = math.floor((b0 - z0) / st + 1e-3) + 1; e = z0 + k * st
            if e < b1 - 1e-3: s.quad(fr, a0, a1, b0, e, c, P, back, oa, ob); s.quad(fr, a0, a1, e, b1, c, P, back, oa, ob); return
        q = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; q = q[::-1] if back else q; n = -fr.w if back else fr.w
        s.poly([fr.p(a, b, c) for a, b in q], [P.uv(a - a0 + (oa if oa else 0) if P.mat in 'XEK' else a + oa, b - b0 if P.mat in 'XEK' else b + ob, a1 - a0, b1 - b0) for a, b in q], P.mat, [n] * 4)
    def free(s, pts, P, n=None, two=False, ns=None, uvs=None):
        """Any planar polygon given in world points; unit cell uv for quads."""
        pts = [np.array(p, float) for p in pts]; e = pts[1] - pts[0]; f = pts[-1] - pts[0]
        if n is None: n = np.cross(e, f); n = n / (np.linalg.norm(n) + 1e-9)
        la, lb = np.linalg.norm(e), np.linalg.norm(f); ea = e / (la + 1e-9); eb = np.cross(n, ea)
        if P.mat == 'K' and len(pts) == 4 and not uvs: uvs = [P.uv(0, 0, 1, 1), P.uv(1, 0, 1, 1), P.uv(1, 1, 1, 1), P.uv(0, 1, 1, 1)]
        uv = uvs or [P.uv(float(np.dot(p - pts[0], ea)), float(np.dot(p - pts[0], eb)), la, max(1e-6, max(float(np.dot(q - pts[0], eb)) for q in pts))) for p in pts]
        s.poly(pts, uv, P.mat, ns or [n] * len(pts))
        if two: s.poly([p - n * .004 for p in pts[::-1]], uv[::-1], P.mat, [-x for x in (ns or [n] * len(pts))][::-1])
    def box(s, fr, a0, a1, b0, b1, c0, c1, P, ch=0., skip='', front=None):
        """Box in a frame. ch>0 adds a rounded chamfer (24 shared verts, face-weighted normals). skip: letters f b l r u d."""
        if s.lv > 0 or (ch < .04 and fr.o[2] + fr.v[2] * b0 > 11): ch = 0  # rounded edges only where the train passenger can see them
        ch = min(ch, (a1 - a0) * .45, (b1 - b0) * .45, (c1 - c0) * .45); X = (a0, a1); Y = (b0, b1); Z = (c0, c1); wallish = P.mat not in 'XEK'
        faces = {'f': (2, 1), 'b': (2, 0), 'r': (0, 1), 'l': (0, 0), 'u': (1, 1), 'd': (1, 0)}; vid = {}; base = len(s.V)
        ax = [fr.u, fr.v, fr.w]; lim = [X, Y, Z]
        for k, (d, hi) in faces.items():
            if k in skip and not ch: continue
            o1, o2 = [(1, 2), (0, 2), (0, 1)][d]; q = [(0, 0), (1, 0), (1, 1), (0, 1)]; n = ax[d] * (1 if hi else -1)
            co = []
            for i, j in q:
                c = [0, 0, 0]; c[d] = lim[d][hi]; c[o1] = lim[o1][i] + (ch if i == 0 else -ch); c[o2] = lim[o2][j] + (ch if j == 0 else -ch); co.append((c, (i, j)))
            if np.dot(np.cross(ax[o1], ax[o2]), n) < 0: co = co[::-1]
            PP = front if (front and k == 'f') else P; ids = []; uvs = []
            for c, (i, j) in co:
                s.V.append(tuple(fr.p(*c))); ids.append(len(s.V) - 1); key = [0, 0, 0]; key[d] = hi; key[o1] = i; key[o2] = j; vid[(k, tuple(key))] = (len(s.V) - 1, n)
                if wallish: uv = PP.uv(c[0] if d != 0 else c[2] + a0, c[1] if d != 1 else b1 - .4 - abs(c[2] - c1) * .5, 1, 1)
                elif d == 2: uv = PP.uv(c[0] - a0 if hi else a1 - c[0], c[1] - b0, a1 - a0, b1 - b0)
                elif d == 0: uv = PP.uv(c[2] - c0, c[1] - b0, c1 - c0, b1 - b0)
                else: uv = PP.uv(c[0] - a0, c[2] - c0, a1 - a0, c1 - c0)
                uvs.append(uv); vid[(k, tuple(key))] += (uv, PP.mat)
            if k in skip or k.upper() in skip: continue
            s.F.append(tuple(ids)); s.UV += uvs; s.N += [tuple(n)] * 4; s.M.append(s.mi(PP.mat))
        if ch:
            L = 'lr', 'du', 'bf'
            def add(vs):
                p = [np.array(s.V[v[0]]) for v in vs]; n = np.cross(p[1] - p[0], p[2] - p[0]); m = sum(v[1] for v in vs)
                if np.dot(n, m) < 0: vs = vs[::-1]
                s.F.append(tuple(v[0] for v in vs)); uv = vs[0][2]; s.UV += [v[2] if v[3] == vs[0][3] and abs(v[2][0] - uv[0]) + abs(v[2][1] - uv[1]) < .03 else uv for v in vs]; s.N += [tuple(v[1]) for v in vs]; s.M.append(s.mi(P.mat))
            for d1, d2, d3 in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
                for i in (0, 1):
                    for j in (0, 1):
                        f1, f2 = L[d1][i], L[d2][j]
                        if f1 in skip or f2 in skip: continue
                        def key(k): q = [0, 0, 0]; q[d1] = i; q[d2] = j; q[d3] = k; return tuple(q)
                        add([vid[(f1, key(0))], vid[(f1, key(1))], vid[(f2, key(1))], vid[(f2, key(0))]])
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        t = L[0][i], L[1][j], L[2][k]
                        if not any(x in skip for x in t): add([vid[(x, (i, j, k))] for x in t])
    def bar(s, p, q, r, P, seg=4, caps=False, r2=None):
        """Round rod between two world points, smooth normals."""
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d = d / (L + 1e-9); h = np.array((0, 0, 1.)) if abs(d[2]) < .9 else np.array((1., 0, 0)); a = np.cross(d, h); a /= np.linalg.norm(a); b = np.cross(d, a); r2 = r if r2 is None else r2; i = len(s.V); dirs = [a * math.cos(t) + b * math.sin(t) for t in (2 * math.pi * k / seg + .785 for k in range(seg))]
        s.V += [tuple(p + v * r) for v in dirs] + [tuple(q + v * r2) for v in dirs]; m = s.mi(P.mat); w = P.mat not in 'XEK'
        for k in range(seg):
            j = (k + 1) % seg; s.F.append((i + k, i + j, i + seg + j, i + seg + k)); s.N += [tuple(dirs[k]), tuple(dirs[j]), tuple(dirs[j]), tuple(dirs[k])]; cu = 2 * math.pi * r / seg; s.UV += [P.uv(k * cu, 0, 1, 1), P.uv((k + 1) * cu, 0, 1, 1), P.uv((k + 1) * cu, L, 1, 1), P.uv(k * cu, L, 1, 1)] if w else [P.uv(.2, .2, 1, 1), P.uv(.5, .2, 1, 1), P.uv(.5, .5, 1, 1), P.uv(.2, .5, 1, 1)]; s.M.append(m)
        if caps: s.poly([p + v * r for v in dirs[::-1]], [P.uv(.2, .2, 1, 1)] * seg, P.mat, [-d] * seg); s.poly([q + v * r2 for v in dirs], [P.uv(.2, .2, 1, 1)] * seg, P.mat, [d] * seg)
    def path(s, pts, r, P, seg=4):
        for a, b in zip(pts, pts[1:]): s.bar(a, b, r, P, seg)
    def rev(s, at, prof, seg, P, P2=None):
        """Surface of revolution about +z through `at`; prof = [(r, z)...] bottom to top, smooth."""
        at = np.array(at, float); n = len(prof); i = len(s.V); T = [2 * math.pi * k / seg for k in range(seg + 1)]; Ns = []
        for j, (r, z) in enumerate(prof):
            a, b = prof[max(0, j - 1)], prof[min(n - 1, j + 1)]; dr, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dr, dz) or 1; Ns.append((dz / l, -dr / l))
        L = [0.]
        for a, b in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        R = max(p[0] for p in prof)
        for j, (r, z) in enumerate(prof): s.V += [tuple(at + (r * math.cos(t), r * math.sin(t), z)) for t in T]
        for j in range(n - 1):
            for k in range(seg):
                ids = [(j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)]; s.F.append(tuple(i + a * (seg + 1) + b for a, b in ids)); s.M.append(s.mi(P.mat))
                for a, b in ids: t = T[b]; s.N.append((math.cos(t) * Ns[a][0], math.sin(t) * Ns[a][0], Ns[a][1])); s.UV.append(P.uv(t * R, L[a], 1, 1) if P.mat not in 'XEK' else P.uv(.2 + .1 * b, .2 + .1 * a, 1, 1))
    # ---- facade pieces
    def holes(s, fr, a0, a1, b0, b1, hs, P, depth=.16, reveal=None, oa=0.):
        """Wall quad grid with rectangular openings and their reveals."""
        xs = sorted({a0, a1, *(h[0] for h in hs), *(h[1] for h in hs)}); fulls = s.lv == 2 and len({(h[2], h[3]) for h in hs}) == 1
        if fulls:
            y0, y1 = hs[0][2], hs[0][3]
            if y0 > b0 + 1e-4: s.quad(fr, a0, a1, b0, y0, 0, P, oa=oa)
            if y1 < b1 - 1e-4: s.quad(fr, a0, a1, y1, b1, 0, P, oa=oa)
            for x0, x1 in zip(xs, xs[1:]):
                if not any(h[0] - 1e-4 <= x0 and x1 <= h[1] + 1e-4 for h in hs): s.quad(fr, x0, x1, y0, y1, 0, P, oa=oa)
        else:
            for x0, x1 in zip(xs, xs[1:]):
                hh = sorted((h[2], h[3]) for h in hs if h[0] - 1e-4 <= x0 and x1 <= h[1] + 1e-4); y = b0
                for h0, h1 in hh:
                    if h0 > y + 1e-4: s.quad(fr, x0, x1, y, h0, 0, P, oa=oa)
                    y = h1
                if y < b1 - 1e-4: s.quad(fr, x0, x1, y, b1, 0, P, oa=oa)
        if s.lv < 2 and depth:
            R = reveal or P
            for h0, h1, y0, y1 in hs:
                f = lambda pts, n: s.free([fr.p(*p) for p in pts], R, n, uvs=[R.uv(p[0] + p[2] + oa, p[1], 1, 1) for p in pts]); d = -depth
                f([(h0, y0, 0), (h0, y0, d), (h0, y1, d), (h0, y1, 0)][::-1], fr.u); f([(h1, y0, 0), (h1, y0, d), (h1, y1, d), (h1, y1, 0)], -fr.u)
                f([(h0, y1, 0), (h0, y1, d), (h1, y1, d), (h1, y1, 0)][::-1], -fr.v); f([(h0, y0, 0), (h0, y0, d), (h1, y0, d), (h1, y0, 0)], fr.v)
    def pane(s, fr, a0, a1, b0, b1, name, depth=.16, frame=None):
        d = -depth if s.lv < 2 else 0; s.quad(fr, a0, a1, b0, b1, d, cell(name, 'E'))
        if frame and s.lv == 0:
            t = .045; f = sw(frame); m = (a0 + a1) / 2
            for q in ((a0, a0 + t, b0, b1), (a1 - t, a1, b0, b1), (a0, a1, b0, b0 + t), (a0, a1, b1 - t, b1), (m - t * .7, m + t * .7, b0, b1)): s.box(fr, *q, d, d + .05, f, skip='b')
    def build(s, name, matf):
        import bpy
        k = 0
        for fi, f in enumerate(s.F): # make winding agree with the normals (engine culls back faces)
            n = len(f); a, b, c = s.V[f[0]], s.V[f[1]], s.V[f[2]]; e = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); g = (c[0] - a[0], c[1] - a[1], c[2] - a[2]); m = s.N[k]; m2 = s.N[k + 2]
            if (e[1] * g[2] - e[2] * g[1]) * (m[0] + m2[0]) + (e[2] * g[0] - e[0] * g[2]) * (m[1] + m2[1]) + (e[0] * g[1] - e[1] * g[0]) * (m[2] + m2[2]) < 0: s.F[fi] = f[::-1]; s.UV[k:k + n] = s.UV[k:k + n][::-1]; s.N[k:k + n] = s.N[k:k + n][::-1]
            k += n
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(s.UV, np.float32).ravel()); me.polygons.foreach_set('material_index', np.array(s.M, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(s.F), bool))
        for k in s.mats: me.materials.append(matf(k))
        me.update(); N = np.array(s.N, np.float32); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; assert len(N) == len(me.loops), (len(N), len(me.loops)); me.normals_split_custom_set(N.tolist())
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    def tris(s): return sum(len(f) - 2 for f in s.F)
