"""Fast mesh builder for stn_kit: every primitive is a loft of rings, gathered per part, then turned into one Blender mesh. Owner: stnkit."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
V = lambda *a: np.array(a, float)
def unit(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def rotz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rotx(a): c, s = math.cos(a), math.sin(a); return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])
def frame(d, up=(0, 0, 1)):
    d = unit(d); up = np.asarray(up, float)
    if abs(np.dot(d, up)) > .99: up = V(1, 0, 0) if abs(d[0]) < .9 else V(0, 1, 0)
    a = unit(np.cross(up, d)); return a, np.cross(d, a)       # a = side, b = up
def octo(w, h, b):
    x, y = w / 2, h / 2; b = min(b, x * .8, y * .8); return [(-x + b, -y), (x - b, -y), (x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b)]
def ibeam(w, h, tf=.012, tw=.008): x, y, t = w / 2, h / 2, tw / 2; return [(-x, -y), (x, -y), (x, -y + tf), (t, -y + tf), (t, y - tf), (x, y - tf), (x, y), (-x, y), (-x, y - tf), (-t, y - tf), (-t, -y + tf), (-x, -y + tf)]
def chan(w, h, t=.004, lip=.018): x, y = w, h / 2; return [(0, -y), (x, -y), (x, -y + lip), (x - t, -y + lip), (x - t, -y + t), (t, -y + t), (t, y - t), (x - t, y - t), (x - t, y - lip), (x, y - lip), (x, y), (0, y)]
def angle(a, t=.007): return [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)]
class MB:
    def __init__(s, name): s.name = name; s.v = []; s.n = 0; s.f = []; s.fm = []; s.fuv = []; s.mats = []; s.M = np.eye(3); s.T = V(0, 0, 0); s.anch = []; s.screens = []; s.subs = []; s.warp = None
    def at(s, t=(0, 0, 0), M=None): s.T = np.asarray(t, float); s.M = np.eye(3) if M is None else M; return s
    def add(s, v, faces, mat, uv=None):
        v = np.asarray(v, float) @ s.M.T + s.T
        if mat not in s.mats: s.mats.append(mat)
        k = s.mats.index(mat); o = s.n; s.v.append(v); s.n += len(v)
        for i, f in enumerate(faces): s.f.append(tuple(j + o for j in f)); s.fm.append(k); s.fuv.append(uv[i] if uv else None)
    def loft(s, R, mat, caps=True, closed=True, flip=False):
        R = np.asarray(R, float); r, n = R.shape[:2]; v = R.reshape(-1, 3); f = []
        for i in range(r - 1):
            for j in range(n if closed else n - 1): k = (j + 1) % n; f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        if caps and closed: f.append(tuple(range(n))[::-1]); f.append(tuple((r - 1) * n + j for j in range(n)))
        if closed:
            vol = sum(np.dot(v[q[0]], np.cross(v[q[a]], v[q[a + 1]])) for q in f for a in range(1, len(q) - 1)) if not caps else 0
            c = v.mean(0); w = v - c; vol = sum(np.dot(w[q[0]], np.cross(w[q[a]], w[q[a + 1]])) for q in f for a in range(1, len(q) - 1)); flip = flip ^ (vol < 0)
        if flip: f = [q[::-1] for q in f]
        s.add(v, f, mat)
    def sweep(s, prof, p, q, mat, up=(0, 0, 1), n=1, s0=(1, 1), s1=(1, 1), end=0.):
        """Straight sweep of a 2D profile (side, up) from p to q; end = chamfer length at both ends."""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; L = np.linalg.norm(d); a, b = frame(d, up); P = np.asarray(prof, float); ts = list(np.linspace(0, 1, n + 1)); R = []; w = np.ptp(P[:, 0]); h = np.ptp(P[:, 1])
        def ring(t, k=0.): 
            sx = s0[0] + (s1[0] - s0[0]) * t; sy = s0[1] + (s1[1] - s0[1]) * t; Q = P * (sx * (1 - 2 * k / max(w, 1e-6)), sy * (1 - 2 * k / max(h, 1e-6))); return p + d * t + Q[:, :1] * a + Q[:, 1:] * b
        if end: e = min(end, L * .3) / L; R = [ring(0, end), ring(e)] + [ring(t) for t in ts[1:-1]] + [ring(1 - e), ring(1, end)]
        else: R = [ring(t) for t in ts]
        s.loft(R, mat)
    def box(s, c, size, mat, b=.005, n=1, R=None):
        c = np.asarray(c, float); sz = np.asarray(size, float); ax = int(np.argmax(sz)); o = [k for k in range(3) if k != ax]; d = np.zeros(3); d[ax] = sz[ax] / 2; b = min(b, sz.min() * .3); u, w = o
        O = np.asarray(octo(sz[u], sz[w], b) if b else [(-sz[u]/2, -sz[w]/2), (sz[u]/2, -sz[w]/2), (sz[u]/2, sz[w]/2), (-sz[u]/2, sz[w]/2)]); ts = np.linspace(-1, 1, n + 1); rs = []
        def ring(x, k):
            q = np.zeros((len(O), 3)); q[:, ax] = x; q[:, u] = O[:, 0] * (1 - 2 * k / sz[u]); q[:, w] = O[:, 1] * (1 - 2 * k / sz[w]); return q
        h = sz[ax] / 2
        rs = [ring(-h, b), ring(-h + b, 0)] + [ring(t * h, 0) for t in ts[1:-1]] + [ring(h - b, 0), ring(h, b)] if b else [ring(t * h, 0) for t in ts]
        rs = np.asarray(rs); 
        if R is not None: rs = rs @ np.asarray(R).T
        s.loft(rs + c, mat)
    def bar(s, p, q, w, h, mat, up=(0, 0, 1), b=.004, n=1): s.sweep(octo(w, h, b), p, q, mat, up, n, end=b)
    def cyl(s, p, q, r, mat, seg=16, r2=None, b=0., n=1):
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False); P = np.stack([np.cos(a), np.sin(a)], 1) * r; k = 1 if r2 is None else r2 / r; s.sweep(P, p, q, mat, n=n, s1=(k, k), end=b)
    def rod(s, pts, r, mat, seg=8, closed=False, fillet=0., fn=4):
        P = [np.asarray(p, float) for p in pts]
        if fillet and len(P) > 2:
            Q = [P[0]]
            for i in range(1, len(P) - 1):
                A, B, C = P[i - 1], P[i], P[i + 1]; l = min(fillet, np.linalg.norm(A - B) * .49, np.linalg.norm(C - B) * .49); a, c = B + unit(A - B) * l, B + unit(C - B) * l
                Q += [(1 - t) ** 2 * a + 2 * t * (1 - t) * B + t * t * c for t in np.linspace(0, 1, fn + 1)]
            P = Q + [P[-1]]
        n = len(P); T = [unit(P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[(i - 1) % n if closed else max(i - 1, 0)]) for i in range(n)]; a, b = frame(T[0]); th = np.linspace(0, 2 * math.pi, seg, endpoint=False); R = []
        for p, t in zip(P, T): a = unit(a - t * np.dot(a, t)); b = np.cross(t, a); R.append(p + r * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b))
        if closed: R.append(R[0])
        s.loft(R, mat, caps=not closed)
    def lathe(s, prof, at, mat, seg=20, axis=(0, 0, 1), caps=True):
        ax = unit(axis); a, b = frame(ax); th = np.linspace(0, 2 * math.pi, seg, endpoint=False); at = np.asarray(at, float)
        s.loft([at + ax * z + max(r, 1e-4) * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) for r, z in prof], mat, caps)
    def bolt(s, p, n, r=.012, mat='bolt', h=None): n = unit(n); p = np.asarray(p, float); h = h or r * 1.1; s.cyl(p, p + n * r * .3, r * 1.55, mat, 8); s.cyl(p + n * r * .3, p + n * h, r, mat, 6, b=r * .2)
    def ball(s, c, r, mat, seg=14, k=(1, 1, 1)):
        c = np.asarray(c, float); th = np.linspace(0, 2 * math.pi, seg, endpoint=False); s.loft([c + np.stack([np.cos(th) * math.sin(p) * r * k[0], np.sin(th) * math.sin(p) * r * k[1], np.full(seg, math.cos(p) * r * k[2])], 1) for p in np.linspace(.04, math.pi - .04, seg // 2 + 1)], mat)
    def quad(s, a, b, c, d, mat, uv=None): s.add([a, b, c, d], [(0, 1, 2, 3)], mat, [uv] if uv else None)
    def grid(s, fn, nu, nv, mat, flip=False):
        v = [fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; w = nv + 1; f = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nu) for j in range(nv)]; s.add(v, [q[::-1] for q in f] if flip else f, mat)
    def sign(s, c, w, h, rect, mat='sign', yaw=0., tilt=0.):
        """Atlas quad facing -Y (yaw turns it about Z). rect = u0,v0,u1,v1, v up."""
        R = rotz(yaw) @ rotx(tilt); c = np.asarray(c, float); P = [c + R @ V(x * w / 2, 0, z * h / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; u0, v0, u1, v1 = rect; s.quad(*P, mat, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def screen(s, c, w, h, mat, yaw=0., tag=''): 
        R = rotz(yaw); c = np.asarray(c, float); s.screens.append((f'screen{tag}__{s.name}', [s.M @ (c + R @ V(x * w / 2, 0, z * h / 2)) + s.T for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat))
    def anchor(s, name, p, yaw=0.): s.anch.append((f'{name}__{s.name}', tuple(s.M @ np.asarray(p, float) + s.T), yaw))
    def build(s, matf):
        v = np.concatenate(s.v); 
        if s.warp: v = s.warp(v)
        me = bpy.data.meshes.new(s.name + '_m'); me.from_pydata(v.tolist(), [], s.f)
        for m in s.mats: me.materials.append(matf(m))
        me.polygons.foreach_set('material_index', s.fm); me.update(); uv = me.uv_layers.new(name='UVMap'); nv = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', nv); nv = nv.reshape(-1, 3); out = np.empty((len(me.loops), 2)); k = 0
        for i, f in enumerate(s.f):
            m = len(f)
            if s.fuv[i]: out[k:k + m] = s.fuv[i]
            else: c = v[list(f)]; a = np.argmax(np.abs(nv[i]) * (1, 1, 1.02)); out[k:k + m] = c[:, (1, 2)] if a == 0 else c[:, (0, 2)] if a == 1 else c[:, (0, 1)]
            k += m
        uv.data.foreach_set('uv', out.ravel()); o = link(bpy.data.objects.new(s.name + '_m', me)); select([o]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=80); bpy.ops.object.convert(target='MESH')
        root = link(bpy.data.objects.new(s.name, None)); o.parent = root; kids = [o]
        for n, P, m in s.screens:
            q = bpy.data.meshes.new(n); P = [np.asarray(p) for p in P]; nu, nv = (12, 7) if m.startswith('face') else (1, 1); vv = [(1 - v) * ((1 - u) * P[0] + u * P[1]) + v * ((1 - u) * P[3] + u * P[2]) for v in np.linspace(0, 1, nv + 1) for u in np.linspace(0, 1, nu + 1)]; ff = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; q.from_pydata([tuple(p) for p in vv], [], ff); q.materials.append(matf(m)); l = q.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [c for f in ff for k in f for c in ((k % (nu + 1)) / nu, (k // (nu + 1)) / nv)]); q.update(); qo = link(bpy.data.objects.new(n, q)); qo.parent = root; kids.append(qo)
        for n, p, y in s.anch: e = link(bpy.data.objects.new(n, None)); e.location = p; e.rotation_euler = (0, 0, y); e.parent = root
        for sub, p in s.subs: r2, k2 = sub.build(matf); r2.parent = root; r2.location = p; kids += k2
        return root, kids
