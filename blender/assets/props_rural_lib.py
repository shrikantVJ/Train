"""Fast mesh builder for props_rural: numpy chunks per material, exact bevel normals, metre UVs, atlas UVs, tubes, lathes, cloth, rocks."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
from contextlib import contextmanager
import props_rural_atlas as AT
X_, Y_, Z_ = np.eye(3)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)
def nrm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# ---------------- value noise 3D
_P = np.random.RandomState(77).rand(64, 64, 64).astype(np.float32)
def vnoise(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _P[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o
def fbm(p, oct=4, gain=.5):
    q = np.asarray(p, float) + 11.3; o = 0; a = 1.; t = 0
    for _ in range(oct): o = o + a * vnoise(q); t += a; a *= gain; q = q * 2.03 + 5.7
    return o / t
_ICO = {}
def ico(n):
    if n not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); bm.verts.ensure_lookup_table(); _ICO[n] = (np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])); bm.free()
    return _ICO[n]

class B:
    """Local frames have front +X, right-hand side as seen from the front +Y, up +Z."""
    def __init__(s): s.ch = {}; s.R = np.eye(3); s.T = np.zeros(3); s.rnd = random.Random(1); s.alias = {}; s.doors = []; s.lamps = []
    @contextmanager
    def at(s, x=0, y=0, z=0, rz=0, ry=0, rx=0, sc=1.):
        R, T = s.R, s.T; s.T = R @ np.array([x, y, z], float) + T; s.R = R @ rot('z', rz) @ rot('y', ry) @ rot('x', rx) * sc
        try: yield s
        finally: s.R, s.T = R, T
    def add(s, m, V, F, N=None, UV=None, smooth=False):
        """V (n,3); F array (k,3|4) or list of index lists; N per-vertex or per-loop; UV per-loop or per-vertex; atlas colour if m = 'sw:<name>'."""
        V = np.asarray(V, float); sw = None; m = s.alias.get(m, m)
        if m.startswith('sw:'): sw = AT.REG['sw_' + m[3:]]; m = 'ATLAS_rural'
        elif m.startswith('s2:'): sw = AT.REG['sw_' + m[3:]]; m = 'CLOTH_rural'   # double sided swatch
        sizes = np.array([len(f) for f in F]) if isinstance(F, list) else np.full(len(F), F.shape[1]); L = np.concatenate([np.asarray(f) for f in F]).astype(int) if isinstance(F, list) else F.reshape(-1).astype(int)
        st = np.concatenate([[0], np.cumsum(sizes)[:-1]]); fi = np.repeat(np.arange(len(sizes)), sizes); nx = np.arange(len(L)) + 1; nx[st + sizes - 1] = st
        cr = np.cross(V[L] - V[L[st]][fi], V[L[nx]] - V[L[st]][fi]); fn = np.zeros((len(sizes), 3)); np.add.at(fn, fi, cr); fnn = nrm(fn)
        if N is None:
            if smooth: vn = np.zeros_like(V); np.add.at(vn, L, fn[fi]); LN = nrm(vn)[L]
            else: LN = fnn[fi]
        else: N = np.asarray(N, float); LN = N if len(N) == len(L) and len(N) != len(V) else N[L]
        if sw: x, y, w, h = sw; p = V[L]; j = (np.abs(p[:, [1, 2]] * .9 + p[:, [0, 0]] * .35) % 2.); j = np.where(j > 1, 2 - j, j); LU = np.stack([(x + 6 + j[:, 0] * (w - 12)) / AT.S, 1 - (y + 6 + j[:, 1] * (h - 12)) / AT.S], 1)
        elif UV is None:
            ax = np.abs(fnn).argmax(1)[fi]; p = V[L]; LU = np.where((ax == 0)[:, None], p[:, [1, 2]], np.where((ax == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]]))
        else: UV = np.asarray(UV, float); LU = UV if len(UV) == len(L) and len(UV) != len(V) else UV[L]
        g = 8192 if m.startswith(('ATLAS', 'CLOTH', 'DECAL')) else 256; LU = np.round(LU * g) / g   # snapped UVs compress far better
        s.ch.setdefault(m, []).append((V @ s.R.T + s.T, L, sizes, nrm(LN @ s.R.T), LU))
    # ---- primitives
    def box(s, m, size, c=(0, 0, 0), b=.0, rz=0, ry=0, rx=0):
        if rz or ry or rx:
            with s.at(*c, rz=rz, ry=ry, rx=rx): return s.box(m, size, (0, 0, 0), b)
        h = np.asarray(size, float) / 2; b = min(b, h.min() * .8); V = []; N = []; F = []; idx = {}
        for a in range(3):
            for sg in (-1, 1):
                q = []; o = [k for k in range(3) if k != a]
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3); p[a] = sg * h[a]; p[o[0]] = u * (h[o[0]] - b); p[o[1]] = v * (h[o[1]] - b); k = [0, 0, 0]; k[a] = sg; k[o[0]] = u; k[o[1]] = v; idx[(a, *k)] = len(V); q.append(len(V)); V.append(p); n = np.zeros(3); n[a] = sg; N.append(n)
                if (sg > 0) == (a == 1): q = q[::-1]
                F.append(q)
        if b > 0:
            for a in range(3):   # edges parallel to axis a
                o = [k for k in range(3) if k != a]
                for u in (-1, 1):
                    for v in (-1, 1):
                        k0 = [0] * 3; k0[o[0]] = u; k0[o[1]] = v; k0[a] = -1; k1 = list(k0); k1[a] = 1; q = [idx[(o[0], *k0)], idx[(o[1], *k0)], idx[(o[1], *k1)], idx[(o[0], *k1)]]
                        c0 = np.cross(np.subtract(V[q[1]], V[q[0]]), np.subtract(V[q[2]], V[q[0]])); F.append(q if c0 @ (N[q[0]] + N[q[1]]) > 0 else q[::-1])
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1): q = [idx[(a, x, y, z)] for a in range(3)]; c0 = np.cross(np.subtract(V[q[1]], V[q[0]]), np.subtract(V[q[2]], V[q[0]])); F.append(q if c0 @ np.array([x, y, z]) > 0 else q[::-1])
        s.add(m, np.array(V) + np.asarray(c, float), F, np.array(N))
    def tube(s, m, pts, r, seg=8, caps=True, closed=False):
        P = np.asarray(pts, float); n = len(P); r = np.full(n, r) if np.isscalar(r) else np.asarray(r, float)
        T = nrm(np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)); up = Z_ if abs(T[0] @ Z_) < .9 else X_; u = nrm(np.cross(up, T[0])); V = []; N = []
        for i in range(n):
            u = nrm(u - (u @ T[i]) * T[i]); w = np.cross(T[i], u); a = np.arange(seg) * 2 * math.pi / seg; d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; V.append(P[i] + d * r[i]); N.append(d)
        k = n if closed else n - 1; F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j] for i in range(k) for j in range(seg)]; L = [seg * i + j for i in range(0)]
        V = np.concatenate(V); N = np.concatenate(N); s.add(m, V, np.array(F), N, UV=None)
        if caps and not closed and seg > 2: s.add(m, V[:seg], [list(range(seg))[::-1]]); s.add(m, V[-seg:], [list(range(seg))])
    def rod(s, m, a, b, r, seg=6, caps=False): s.tube(m, [a, b], r, seg, caps)
    def lathe(s, m, prof, seg=24, c=(0, 0, 0), sharp=.75, wob=0):
        """prof [(r,z)] bottom to top for outward normals."""
        P = np.asarray(prof, float); d = nrm(np.diff(P, axis=0)); sn = np.stack([d[:, 1], -d[:, 0]], 1); a = np.arange(seg + 1) * 2 * math.pi / seg; V = []; N = []; F = []; U = []; cs, sn_ = np.cos(a), np.sin(a); base = 0; lr = max(P[:, 0].max(), .05); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i in range(len(P) - 1):
            for e in (0, 1):
                j = i + e; nn = sn[i]; k = i - 1 + 2 * e
                if 0 <= k < len(sn) and sn[k] @ sn[i] > sharp: nn = nrm(sn[k] + sn[i])
                r, z = P[j]; V.append(np.stack([cs * r, sn_ * r, np.full_like(cs, z)], 1)); N.append(np.stack([cs * nn[0], sn_ * nn[0], np.full_like(cs, nn[1])], 1)); U.append(np.stack([a * lr, np.full_like(a, arc[j])], 1))
            q = base + np.arange(seg); F.append(np.stack([q, q + 1, q + seg + 2, q + seg + 1], 1)); base += 2 * (seg + 1)
        V = np.concatenate(V) + np.asarray(c, float); s.add(m, V, np.concatenate(F), np.concatenate(N), None if m[:3] in ('sw:', 's2:') else np.concatenate(U))
    def grid(s, m, P, UV=None, smooth=True, flip=False):
        P = np.asarray(P, float); a, b = P.shape[:2]; i = np.arange(a * b).reshape(a, b); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        s.add(m, P.reshape(-1, 3), F[:, ::-1] if flip else F, None, None if UV is None else np.asarray(UV).reshape(-1, 2), smooth)
    def rect(s, m, y0, y1, z0, z1, x=0., step=9., reg=None, flipu=False):
        """Quad facing +X. reg: atlas or grime region name."""
        ny, nz = max(1, round((y1 - y0) / step)), max(1, round((z1 - z0) / step)); y = np.linspace(y0, y1, ny + 1); z = np.linspace(z0, z1, nz + 1); P = np.stack([np.full((ny + 1, nz + 1), x), *np.meshgrid(y, z, indexing='ij')], -1); UV = None
        if reg: UV = s.uvreg(reg, (P[..., 1] - y0) / (y1 - y0), (P[..., 2] - z0) / (z1 - z0), m == 'ATLAS_rural')
        s.grid(m, P, UV, False)
    def uvreg(s, reg, u, v, atlas=False):
        SY = None
        if reg in AT.GR and not atlas: x, y, w, h = AT.GR[reg]; S = 1024; SY = AT.GH
        else: x, y, w, h = AT.REG[reg]; S = AT.S; x += 1; y += 1; w -= 2; h -= 2
        return np.stack([(x + u * w) / S, 1 - (y + (1 - v) * h) / (SY or S)], -1)
    def art(s, reg, y0, y1, z0, z1, x=.012, step=9.): s.rect('ATLAS_rural', y0, y1, z0, z1, x, step, reg)
    def grime(s, reg, y0, y1, z0, z1, x=.016, rep=None, step=1.2, off=0.):
        if rep:   # horizontally tiling bands: rep = metres per repeat; mud splash stops at doorways
            if reg == 'splash':
                for R, T, a, c in s.doors:
                    if a > y0 + .01 and c < y1 - .01 and np.allclose(R, s.R) and np.allclose(T, s.T): s.grime(reg, y0, a, z0, z1, x, rep, step, off); s.grime(reg, c, y1, z0, z1, x, rep, step, off); return
            ny = max(1, round((y1 - y0) / step)); y = np.linspace(y0, y1, ny + 1); z = np.array([z0, z1]); P = np.stack([np.full((ny + 1, 2), x), *np.meshgrid(y, z, indexing='ij')], -1); UV = s.uvreg(reg, (P[..., 1] + off) / rep, (P[..., 2] - z0) / (z1 - z0)); s.grid('DECAL_rural_grime', P, UV, False)
        else: s.rect('DECAL_rural_grime', y0, y1, z0, z1, x, step, reg)
    def extrude(s, m, poly, x0, x1, axis='x', smooth=False):
        """poly in the plane (y,z) for x; (x,z) for y; (x,y) for z. Any winding."""
        p = np.asarray(poly, float); n = len(p); ar = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if (ar < 0) != (axis == 'y'): p = p[::-1]
        f = {'x': lambda t: np.c_[np.full(n, t), p], 'y': lambda t: np.c_[p[:, 0], np.full(n, t), p[:, 1]], 'z': lambda t: np.c_[p, np.full(n, t)]}[axis]; V = np.r_[f(x0), f(x1)]; F = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]; s.add(m, V, np.array(F), smooth=smooth); s.add(m, V, [list(range(n))[::-1], list(range(n, 2 * n))])
    def ell(s, m, a, b, w=.1, t=.01, up=(0, 0, 1), side=1):
        """Rolled steel angle from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); up = np.asarray(up, float); up = up if abs(d @ nrm(up)) < .97 else X_; u = nrm(np.cross(up, d)) * side; v = np.cross(d, u) * side; pr = np.array([(0, 0), (w, 0), (w, t), (t, t), (t, w), (0, w)]); V = np.r_[[a + p * u + q * v for p, q in pr], [b + p * u + q * v for p, q in pr]]
        F = [[i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6] for i in range(6)]; F = [f[::-1] for f in F] if np.dot(np.cross(u, v), d) < 0 else F; s.add(m, V, np.array(F))
    def blades(s, m, P, D, W, bend=.25, up=.5, seg=1):
        """Tapered straws/leaves: P roots, D direction*length, W width."""
        P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); rs = np.random; sd = nrm(np.cross(D, rs.randn(n, 3))) * np.broadcast_to(W, n)[:, None] / 2; mid = P + D * .55; tip = P + D + np.array([0, 0, -1]) * np.linalg.norm(D, axis=1, keepdims=True) * bend; N0 = nrm(np.cross(sd, D)); sg = np.where(N0[:, 2:3] < 0, -1., 1.); N0 = N0 * sg; sd = sd * sg; N = nrm(N0 + up * Z_)
        ln = np.linalg.norm(D, axis=1); k = rs.rand(n) * 7; u0 = np.c_[k, k * .3]
        if seg == 1: V = np.stack([P - sd, P + sd, tip], 1).reshape(-1, 3); F = np.arange(3 * n).reshape(-1, 3); U = np.stack([u0, u0 + [.01, 0], u0 + np.c_[np.zeros(n), ln]], 1).reshape(-1, 2); s.add(m, V, F, np.repeat(N, 3, 0), U)
        else: V = np.stack([P - sd, P + sd, mid + sd * .8, mid - sd * .8, tip], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 5; F = np.r_[i + [0, 1, 2], i + [0, 2, 3], i + [3, 2, 4]]; U = np.stack([u0, u0 + [.01, 0], u0 + np.c_[np.full(n, .01), ln * .55], u0 + np.c_[np.zeros(n), ln * .55], u0 + np.c_[np.zeros(n), ln]], 1).reshape(-1, 2); s.add(m, V, F, np.repeat(N, 5, 0), U)
    def cloth(s, reg, p0, p1, drop, nu=8, nv=7, amp=.05, seed=0, m='CLOTH_rural', fold=0.):
        """Cloth hung over a line p0->p1, drop metres on the front side, with folds."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); u = np.linspace(0, 1, nu + 1); v = np.linspace(0, 1, nv + 1); U, W = np.meshgrid(u, v, indexing='ij'); d = p1 - p0; n = nrm(np.cross(d, Z_)); w = np.sin(U * (9 + seed % 5) + seed) * amp * (W * .9 + .1) + np.sin(U * 21 + seed * 2) * amp * .35 * W; P = p0 + U[..., None] * d + (w + .02)[..., None] * n - (W * drop * (1 + .05 * np.sin(U * 6 + seed)))[..., None] * Z_; s.grid(m, P, s.uvreg(reg, U, 1 - W)); 
        if fold: P2 = p0 + U[..., None] * d - (w * .6 + .02)[..., None] * n - (W * fold)[..., None] * Z_; s.grid(m, P2, s.uvreg(reg, U, 1 - W * .6), flip=True)
    def rock(s, m, r, c=(0, 0, 0), seed=0, sub=4, planes=11, p=9, rough=.05, flat=0., rz=None, cut=None, uvs=1.):
        """Weathered corestone: soft-min of random half-spaces, plus fractal pitting and a few exfoliation steps. r = (rx, ry, rz)."""
        rs = np.random.RandomState(seed); D, F = ico(sub); r = np.asarray(r, float); n = nrm(rs.randn(planes, 3)); n = np.r_[n, np.eye(3), -np.eye(3)]; h = np.r_[rs.uniform(.82, 1.08, planes), np.full(6, 1.)]; q = np.maximum(D @ n.T, 0) / h; R = (q ** p).sum(1) ** (-1 / p); V = D * R[:, None]
        f = fbm(V * 1.6 + seed * 3.1, 5, .55) - .5; R2 = 1 + f * rough * 4; st = fbm(V * .9 + seed, 2); R2 -= .028 * (np.clip((st - .52) * 40, 0, 1)) + .02 * np.clip((fbm(V * 1.3 - seed, 2) - .56) * 50, 0, 1); V = V * R2[:, None] * r
        if rz is None: rz = rs.rand() * 6.28
        V = V @ rot('z', rz).T
        if flat: V[:, 2] = np.where(V[:, 2] < -flat * r[2], -flat * r[2] + (V[:, 2] + flat * r[2]) * .1, V[:, 2])
        s.add(m, V + np.asarray(c, float), F, smooth=True)
    def floor_decal(s, reg, x0, x1, y0, y1, z=.03): 
        P = np.array([[(x, y, z) for y in np.linspace(y0, y1, 4)] for x in np.linspace(x0, x1, 4)]); U, V = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 4), indexing='ij'); s.grid('DECAL_rural_grime', P, s.uvreg(reg, U, V), False)
    # ---- walls
    def wall(s, L, H, t, ops, mo, mi, cell=.6, z0=0., inner=True, sidecaps=False):
        """Outer face at x=0 (front), inner at x=-t; y in [-L/2, L/2]. ops [(y0,y1,z0,z1)]. mo(z)->material, splits at mo.cuts."""
        cuts = getattr(mo, 'cuts', []); s.doors += [(s.R.copy(), s.T.copy(), o[0], o[1]) for o in ops if o[2] < z0 + .2]
        def lines(a, b, ex):
            k = sorted({round(v, 4) for v in [a, b, *ex] if a - 1e-6 <= v <= b + 1e-6}); o = [k[0]]
            for v in k[1:]: n = max(1, math.ceil((v - o[-1]) / cell - .2)); o += list(np.linspace(o[-1], v, n + 1)[1:])
            return np.array(o)
        for side in ((0, 1) if inner else (0,)):
            ins = t * side; ys = lines(-L / 2 + ins, L / 2 - ins, [v for o in ops for v in o[:2]]); zs = lines(z0, z0 + H, [v for o in ops for v in o[2:]] + (cuts if not side else [])); V = np.stack([np.full((len(ys), len(zs)), -ins), *np.meshgrid(ys, zs, indexing='ij')], -1).reshape(-1, 3); by = {}
            for j in range(len(zs) - 1):
                zc = (zs[j] + zs[j + 1]) / 2; mm = mi if side else mo(zc)
                for i in range(len(ys) - 1):
                    yc = (ys[i] + ys[i + 1]) / 2
                    if any(a < yc < b and c < zc < d for a, b, c, d in ops): continue
                    q = [i * len(zs) + j, (i + 1) * len(zs) + j, (i + 1) * len(zs) + j + 1, i * len(zs) + j + 1]; by.setdefault(mm, []).append(q[::-1] if side else q)
            for mm, F in by.items(): s.add(mm, V, np.array(F))
        for a, b, c, d in ops:
            V = np.array([(x, y, z) for x in (0, -t) for y, z in ((a, c), (b, c), (b, d), (a, d))]); s.add(mi if not callable(mi) else mi, V, np.array([[0, 4, 5, 1][::-1], [1, 5, 6, 2][::-1], [2, 6, 7, 3][::-1], [3, 7, 4, 0][::-1]]))
    # ---- finish
    def mesh(s, name):
        V, L, Z, N, U, M = [], [], [], [], [], []; base = 0; mats = []
        for k, (m, chs) in enumerate(s.ch.items()):
            mats.append(MAT(m))
            for v, l, z, n, u in chs:
                used, inv = np.unique(l, return_inverse=True); V.append(v[used]); L.append(inv + base); base += len(used); Z.append(z); N.append(n); U.append(u); M.append(np.full(len(z), k))
        V, L, Z, N, U, M = map(np.concatenate, (V, L, Z, N, U, M)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(Z)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(Z)[:-1]]).astype(np.int32)); me.polygons.foreach_set('material_index', M.astype(np.int32)); me.update(calc_edges=True)
        for m in mats: me.materials.append(m)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(Z), bool)); me.normals_split_custom_set(N.astype(np.float32)); me.update(); return link(bpy.data.objects.new(name, me))
def heal(o, fill=True, iters=2):
    """Clean the raw bake: vertices buried inside other pieces see no light at all and would drag whole faces to black, so they take
    the value of the nearest exposed vertices facing the same way. Then a light smooth along edges."""
    me = o.data; n = len(me.vertices); at = me.color_attributes[BAKE_ATTR].data; c = np.empty(n * 4, np.float32); at.foreach_get('color', c); c = c.reshape(-1, 4); lin = np.concatenate([c[:, :3] ** 2 * 4, c[:, 3:]], 1)
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    if fill:
        co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get('vector', no); no = no.reshape(-1, 3); bad = np.nonzero(lin[:, 3] < .006)[0]; good = np.nonzero(lin[:, 3] >= .02)[0]
        for k in range(0, len(bad), 256):
            i = bad[k:k + 256]; d2 = ((co[i, None] - co[None, good]) ** 2).sum(-1); d2 = np.where(no[i] @ no[good].T > .8, d2, 1e6) + 1e-4; j = np.argpartition(d2, 5, 1)[:, :6]; q = np.take_along_axis(d2, j, 1); wt = 1 / q; v = (lin[good][j] * wt[..., None]).sum(1) / wt.sum(1)[:, None]; near = q.min(1) < 2.2 ** 2; lin[i[near]] = v[near]
    cnt = np.maximum(np.bincount(ed.ravel(), minlength=n), 1)
    for _ in range(iters):
        s = np.stack([np.bincount(ed[:, 0], lin[ed[:, 1], k], n) + np.bincount(ed[:, 1], lin[ed[:, 0], k], n) for k in range(4)], 1) / cnt[:, None]; lin = np.where(np.bincount(ed.ravel(), minlength=n)[:, None] > 0, (lin + s) / 2, lin)
    c = np.concatenate([np.sqrt(np.clip(lin[:, :3] / 4, 0, 1)), np.clip(lin[:, 3:], 0, 1)], 1).astype(np.float32); at.foreach_set('color', c.ravel()); me.update()
# ---------------- materials
PAL = {}
def MAT(name):
    m = bpy.data.materials.get(name)
    if m: return m
    if name in ('ATLAS_rural', 'CLOTH_rural', 'DECAL_rural_grime'):
        m = mat(name, (1, 1, 1), .82 if name != 'CLOTH_rural' else .95, 0, spec=.3); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); f = AT.DIR + ('/grime.png' if 'grime' in name else '/atlas.png'); t.image = bpy.data.images.load(f, check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if 'DECAL' in name: nt.links.new(t.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        m.use_backface_culling = name != 'CLOTH_rural'; return m
    c, r, me, kw = PAL.get(name, ('#808080', .8, 0, {})); m = mat(name, c, r, me, **{k: v for k, v in kw.items() if k != 'two'}); m.use_backface_culling = not kw.get('two', False); return m
