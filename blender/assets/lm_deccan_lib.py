"""Shared modelling helpers for lm_deccan and bld_stations. Owner: lm_deccan agent.
A fast mesh builder (explicit normals, chamfered boxes, arched walls, mouldings, lathes, tiled roofs, 3D letters in any script)
plus a per-part bake that works when many parts of one kit share the same origin.
Axes: +X along track, platform side faces -Y, town side faces +Y, +Z up. Every node is an EMPTY with its meshes as children, so a kit part can be
placed by moving the node only."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
import kit
from contextlib import contextmanager
from mathutils.geometry import delaunay_2d_cdt
from PIL import Image, ImageDraw, ImageFont
import tempfile
TMP = tempfile.mkdtemp(prefix='lmd'); FONTS = f'{ROOT}/blender/assets/lm_deccan_fonts'  # Noto Sans, OFL
PI = math.pi; TAU = 2 * PI

# ---------------------------------------------------------------- noise
def _h(ix, iy, iz, s):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return ((h ^ (h >> 15)) & 0xffffff) / 0xffffff
def vnoise(p, seed=0):
    p = np.asarray(p, np.float64); i = np.floor(p).astype(np.int64); f = p - i; f = f * f * f * (f * (f * 6 - 15) + 10); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _h(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, seed) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o * 2 - 1
def fbm(p, oct=5, seed=0, gain=.5, ridged=False):
    p = np.asarray(p, np.float64); o = 0; a = 1; t = 0
    for k in range(oct):
        n = vnoise(p, seed + k * 17); n = (1 - 2 * np.abs(n)) if ridged else n; o = o + a * n; t += a; a *= gain; p = p * 2.03 + 11.7
    return o / t
def P3(x, y, z=0, s=1.): x, y, z = np.broadcast_arrays(x, y, z); return np.stack([x, y, z], -1) * s
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- images and materials
def img(name, arr, data=False):
    """float 0..1 array HxWx3 with row 0 at the TOP -> packed png image"""
    p = f'{TMP}/{name}.png'; Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)).save(p); i = bpy.data.images.load(p); i.name = name
    if data: i.colorspace_settings.name = 'Non-Color'
    i.pack(); return i
def tmat(name, albedo=None, normal=None, rough=None, emission=None, estrength=1., nstrength=1., color=(.8, .8, .8), roughness=.8, metal=0.):
    """Material with its own (non tiling-set) textures."""
    m = mat(name, color, roughness, metal); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def tx(i): n = nt.nodes.new('ShaderNodeTexImage'); n.image = i; return n
    if albedo: nt.links.new(tx(albedo).outputs[0], b.inputs['Base Color'])
    if emission: nt.links.new(tx(emission).outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = estrength
    if normal: k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = nstrength; nt.links.new(tx(normal).outputs[0], k.inputs['Color']); nt.links.new(k.outputs[0], b.inputs['Normal'])
    return m
def nmap(h, sx, sy):
    """height array (metres, row 0 top) -> tangent normal map; sx, sy metres per texel"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * sx); dy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * sy); dy[0] = dy[1]; dy[-1] = dy[-2]
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
def srgb(h): h = h.lstrip('#'); return np.array([int(h[k:k+2], 16) / 255 for k in (0, 2, 4)])

_win = {}
def windows_mat(kind='warm', strength=1.5):
    """4x2 atlas of room interiors: dark reflective glass by day, lit rooms (curtains, tube lights, shelves) at night through the lamp level."""
    if kind in _win: return _win[kind]
    r = np.random.RandomState({'warm': 3, 'cool': 5}.get(kind, 7)); W = 128; em = np.zeros((2 * W, 4 * W, 3)); al = np.zeros_like(em); base = {'warm': (1, .70, .38), 'cool': (.80, .93, 1.)}.get(kind, (1, .9, .7))
    y, x = np.mgrid[0:W, 0:W] / W
    for k in range(8):
        lit = r.uniform(.55, 1.15); lx = r.uniform(.25, .75); e = lit * (.35 + .65 * np.exp(-((x - lx) ** 2 * 3 + (y - .05) ** 2 * 2.2)))[..., None] * np.array(base)
        e = e * np.where(y > .72, .55, 1)[..., None]
        if k % 4 == 1: c = (np.abs(x - .5) > .24); e = np.where(c[..., None], e * (.55 + .25 * np.sin(x * 90))[..., None] * np.array([1, .75, .55]), e)
        if k % 4 == 2:
            for s in range(4): q = (np.abs(y - .35 - s * .15) < .012); e = np.where(q[..., None], e * .3, e)
        if k % 4 == 3: q = ((np.abs(x - .6) < .09) & (y > .45)) | (((x - .6) ** 2 + (y - .40) ** 2) < .004); e = np.where(q[..., None], e * .18, e)
        if k in (2, 5): q = (np.abs(y - .13) < .018) & (np.abs(x - lx) < .28); e = np.where(q[..., None], 1.6, e)
        if k in (0, 6): e = e * .10
        iy, ix = divmod(k, 4); em[iy*W:(iy+1)*W, ix*W:(ix+1)*W] = e; al[iy*W:(iy+1)*W, ix*W:(ix+1)*W] = np.array([.10, .125, .14]) * (1 + .5 * (1 - y))[..., None] + .05 * r.rand()
    _win[kind] = tmat(f'EMIT_windows_{kind}', img(f'win_{kind}_a', al), emission=img(f'win_{kind}_e', em), estrength=strength, roughness=.09); return _win[kind]

# ---------------------------------------------------------------- mesh builder
class B:
    def __init__(s, seed=1): s.parts = []; s.mats = []; s.T = [np.eye(4)]; s.lamps = []; s.r = random.Random(seed); s.grid = 3.
    # transform stack
    @contextmanager
    def at(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, sc=1., mx=False):
        sx, sy, sz = (sc,) * 3 if isinstance(sc, (int, float)) else sc
        M = Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Diagonal((-sx if mx else sx, sy, sz, 1)); s.T.append(s.T[-1] @ np.array(M)); yield s; s.T.pop()
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, V, F, m, N=None, smooth=False, uv=None):
        """F: (n,3) or (n,4) array or list of those. smooth: False flat, True full, number = crease angle in degrees."""
        V = np.asarray(V, np.float64).reshape(-1, 3); Fs = F if isinstance(F, list) and len(F) and isinstance(F[0], np.ndarray) else [np.asarray(F, np.int64)]
        T = s.T[-1]; flip = np.linalg.det(T[:3, :3]) < 0; V = V @ T[:3, :3].T + T[:3, 3]
        if flip: Fs = [f[:, ::-1] for f in Fs]
        if N is not None: N = np.asarray(N) @ np.linalg.inv(T[:3, :3]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); s.parts.append((V, N, Fs, s.mi(m), uv)); return
        fn = []
        for f in Fs: a, b, c = V[f[:, 0]], V[f[:, 1]], V[f[:, 2]]; q = np.cross(b - a, c - a) if f.shape[1] == 3 else np.cross(V[f[:, 2]] - a, V[f[:, 3]] - b); fn.append(q)
        if smooth is True:
            N = np.zeros_like(V)
            for f, q in zip(Fs, fn):
                for k in range(f.shape[1]): np.add.at(N, f[:, k], q)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); s.parts.append((V, N, Fs, s.mi(m), uv)); return
        vc = np.concatenate([f.ravel() for f in Fs]); cn = np.concatenate([np.repeat(q, f.shape[1], 0) for f, q in zip(Fs, fn)]); fid = np.concatenate([np.repeat(np.arange(len(f)) + 10**7 * i, f.shape[1]) for i, f in enumerate(Fs)])
        un = cn / np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-12)
        if smooth is False: nn = un
        else:
            o = np.argsort(vc, kind='stable'); sv = vc[o]; st = np.r_[0, np.flatnonzero(np.diff(sv)) + 1]; ct = np.diff(np.r_[st, len(sv)]); k = np.repeat(ct, ct); A = np.repeat(np.arange(len(sv)), k); off = np.arange(len(A)) - np.repeat(np.cumsum(k) - k, k); Bx = np.repeat(np.repeat(st, ct), k) + off
            ok = (un[o[A]] * un[o[Bx]]).sum(1) > math.cos(math.radians(smooth)); nn = np.zeros_like(un); np.add.at(nn, o[A[ok]], cn[o[Bx[ok]]]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
        key = np.c_[vc, np.round(nn * 200)].astype(np.int64); _, ui, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); out = []; p = 0
        for f in Fs: out.append(inv[p:p + f.size].reshape(f.shape)); p += f.size
        s.parts.append((V[vc[ui]], nn[ui], out, s.mi(m), None if uv is None else np.asarray(uv)[vc[ui]]))
    # primitives
    def box(s, size, at=(0, 0, 0), m=None, bev=.015, rz=0, rx=0, ry=0, div=None):
        """chamfered box with face normals kept flat and rounded highlights on the chamfers. `at` = centre."""
        h = np.array(size, float) / 2; g = div or max(s.grid, 4.); bev = 0 if (h.min() < .03 or (bev < .013 and h.min() < .06)) else bev; b = min(bev, h.min() * .45); inn = h - b
        n = [max(1, int(math.ceil(2 * q / g - 1e-6))) for q in inn]; L = [np.linspace(-q, q, k + 1) for q, k in zip(inn, n)]; V = []; N = []; F = []; ix = {}; c = 0
        for a in range(3):
            u, w = (a + 1) % 3, (a + 2) % 3
            for sg in (1, -1):
                U, Wv = np.meshgrid(L[u], L[w], indexing='ij'); q = np.zeros(U.shape + (3,)); q[..., a] = sg * h[a]; q[..., u] = U; q[..., w] = Wv; k = np.arange(U.size).reshape(U.shape) + c; c += U.size; V.append(q.reshape(-1, 3)); nn = np.zeros((U.size, 3)); nn[:, a] = sg; N.append(nn); ix[a, sg] = k; f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); F.append(f if sg > 0 else f[:, ::-1])
        V = np.concatenate(V); N = np.concatenate(N); Fs = [np.concatenate(F)]
        if b > 0:
            def edge(a, sg, c_, sc):  # verts of face (a,sg) along its border toward (c_,sc)
                k = ix[a, sg]; u = (a + 1) % 3; e = -1 if sc > 0 else 0; return k[e, :] if u == c_ else k[:, e]
            q4 = []; 
            for a in range(3):
                c_ = (a + 1) % 3
                for sa in (1, -1):
                    for sc in (1, -1): A, C = edge(a, sa, c_, sc), edge(c_, sc, a, sa); q4.append(np.stack([A[:-1], C[:-1], C[1:], A[1:]], -1))
            q4 = np.concatenate(q4); nq = np.cross(V[q4[:, 2]] - V[q4[:, 0]], V[q4[:, 3]] - V[q4[:, 1]]); bad = (nq * N[q4].sum(1)).sum(1) < 0; q4[bad] = q4[bad][:, ::-1]; Fs[0] = np.concatenate([Fs[0], q4]); t3 = []
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1): 
                        sg = (sx, sy, sz); t3.append([ix[a, sg[a]][-1 if sg[(a+1) % 3] > 0 else 0, -1 if sg[(a+2) % 3] > 0 else 0] for a in range(3)])
            t3 = np.array(t3); nq = np.cross(V[t3[:, 1]] - V[t3[:, 0]], V[t3[:, 2]] - V[t3[:, 0]]); bad = (nq * N[t3].sum(1)).sum(1) < 0; t3[bad] = t3[bad][:, ::-1]; Fs.append(t3)
        with s.at(*at, rz=rz, rx=rx, ry=ry): s.add(V, Fs, m, N)
    def bx(s, x0, x1, y0, y1, z0, z1, m, bev=.015, div=None): s.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, div=div)
    def surf(s, P, m, smooth=40, closed_u=False, uv=None, flip=False):
        """grid of points P[i,j] -> quads. CCW when i goes right and j goes up as seen from outside."""
        P = np.asarray(P, float); ni, nj = P.shape[:2]; k = np.arange(ni * nj).reshape(ni, nj)
        if closed_u: k = np.r_[k, k[:1]]
        f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
        if flip: f = f[:, ::-1]
        s.add(P.reshape(-1, 3), f, m, smooth=smooth, uv=None if uv is None else np.asarray(uv).reshape(-1, 2))
    def lathe(s, prof, m, at=(0, 0, 0), seg=24, crease=35, a0=0, a1=TAU, flute=None, uvr=None, sq=False):
        """prof [(r,z)] bottom to top. flute(theta)->radius factor. uvr: (u_repeats, v_scale) gives cylindrical UVs in metres when None -> auto."""
        full = abs(a1 - a0 - TAU) < 1e-6; pr = np.array(prof, float); th = np.linspace(a0, a1, seg + 1); R = pr[:, 0][None] * np.ones((seg + 1, 1))
        if flute is not None: R = R * np.array([flute(t) for t in th])[:, None]
        P = np.stack([np.cos(th)[:, None] * R, np.sin(th)[:, None] * R, np.repeat(pr[:, 1][None], seg + 1, 0)], -1); rr = max(.05, pr[:, 0].max()); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
        uv = np.stack([np.repeat((th * rr)[:, None], len(pr), 1), np.repeat(arc[None], seg + 1, 0)], -1)
        if uvr: uv = np.stack([np.repeat((th / TAU * uvr[0])[:, None], len(pr), 1), np.repeat((arc / arc[-1] * uvr[1])[None], seg + 1, 0)], -1)
        # drop degenerate quads at poles by nudging
        P[..., :2] += (np.abs(P[..., :2]).sum(-1, keepdims=True) < 1e-6) * 1e-4 * np.stack([np.cos(th), np.sin(th)], -1)[:, None]
        # crease along profile: split profile where it turns sharply so each band is smooth
        d = np.diff(pr, axis=0); an = np.arctan2(d[:, 1], d[:, 0]); cut = [0] + [i + 1 for i in range(len(an) - 1) if abs((an[i + 1] - an[i] + PI) % TAU - PI) > math.radians(crease)] + [len(pr) - 1]
        with s.at(*at):
            for a, b in zip(cut[:-1], cut[1:]):
                if b > a: q = P[:, a:b + 1]; k = np.arange(q.shape[0] * q.shape[1]).reshape(q.shape[:2]); f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); n = s._ringn(q, full); s.add(q.reshape(-1, 3), f, m, n.reshape(-1, 3), uv=uv[:, a:b + 1].reshape(-1, 2))
    @staticmethod
    def _ringn(q, full):
        du = np.gradient(q, axis=0); 
        if full: du[0] = du[-1] = (q[1] - q[-2]) / 2
        dv = np.gradient(q, axis=1) if q.shape[1] > 1 else 0; n = np.cross(du, dv); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def cyl(s, r, h, at=(0, 0, 0), m=None, seg=16, r2=None, bev=.01, cap=True):
        """vertical, `at` is the BASE centre"""
        r2 = r if r2 is None else r2; b = min(bev, r * .3, h * .3); n = max(1, int(h / s.grid)); body = [(r + (r2 - r) * t, b + (h - 2 * b) * t) for t in np.linspace(0, 1, n + 1)]
        s.lathe(([(0, 0), (r - b, 0)] if cap else []) + body + ([(r2 - b, h), (0, h)] if cap else []), m, at, seg, 30)
    def tube(s, pts, r, m, seg=8, caps=True):
        """pipe through points with mitred joints"""
        p = np.array(pts, float); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.r_[d[:1], (d[:-1] + d[1:]) if len(d) > 1 else np.zeros((0, 3)), d[-1:]]; t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(d[0, 2]) < .9 else np.array([1., 0, 0]); th = np.linspace(0, TAU, seg + 1); R = []; Ns = []
        for i in range(len(p)): u = np.cross(up, t[i]); u /= np.linalg.norm(u) + 1e-12; w = np.cross(t[i], u); k = 1 / max(.35, abs(t[i] @ d[min(i, len(d) - 1)])); nn = np.cos(th)[:, None] * u + np.sin(th)[:, None] * w; R.append(p[i] + nn * r * k); Ns.append(nn)
        R = np.stack(R, 1); Ns = np.stack(Ns, 1); k = np.arange(R.shape[0] * R.shape[1]).reshape(R.shape[:2]); f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); s.add(R.reshape(-1, 3), f, m, Ns.reshape(-1, 3))
        if caps:
            for e, sg in ((0, -1), (-1, 1)): q = R[:-1, e]; f = np.array([[0, i, i + 1] for i in range(1, seg - 1)]); s.add(q, f if sg > 0 else f[:, ::-1], m, np.repeat(t[e][None] * sg, seg, 0))
    def beam(s, a, b, w, h, m, bev=0.):
        """rectangular member between two points"""
        a, b = Vector(a), Vector(b); d = b - a; L = d.length; q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); s.T.append(s.T[-1] @ np.array(Matrix.Translation((a + b) / 2) @ q)); s.box((L, w, h), (0, 0, 0), m, bev); s.T.pop()
    def ibeam(s, a, b, w, h, m, t=.02):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length; q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); s.T.append(s.T[-1] @ np.array(Matrix.Translation((a + b) / 2) @ q)); s.box((L, w, t), (0, 0, h / 2), m, 0); s.box((L, w, t), (0, 0, -h / 2), m, 0); s.box((L, t, h), (0, 0, 0), m, 0); s.T.pop()
    def prism(s, prof, a, b, m, axis='X', smooth=30):
        """closed 2D profile extruded a..b. X: (y,z); Y: (x,z); Z: (x,y)"""
        pr = np.array(prof, float); 
        ar = (pr[:, 0] * np.roll(pr[:, 1], -1) - np.roll(pr[:, 0], -1) * pr[:, 1]).sum(); pr = pr if ar > 0 else pr[::-1]; n = max(1, int(abs(b - a) / s.grid)); ts = np.linspace(a, b, n + 1); f3 = lambda t: np.stack({'X': (np.full(len(pr), t), pr[:, 0], pr[:, 1]), 'Y': (pr[:, 0], np.full(len(pr), t), pr[:, 1]), 'Z': (pr[:, 0], pr[:, 1], np.full(len(pr), t))}[axis], -1)
        P = np.stack([f3(t) for t in ts], 1); s.surf(P, m, smooth, True, flip=(axis == 'Y'))
        _, _, tri, _, _, _ = delaunay_2d_cdt([Vector(q) for q in pr], [], [list(range(len(pr)))], 1, 1e-6); tri = np.array([t for t in tri if len(t) == 3])
        if len(tri):
            for t, sg in ((a, 1), (b, -1)): g = tri if (sg > 0) == (axis == 'Y') else tri[:, ::-1]; s.add(f3(t), g, m)
    def mould(s, prof, path, m, closed=True, z=0, crease=30, cap=True):
        """sweep profile [(out,z)] along XY path; outward is to the RIGHT of travel (CCW closed path = outward)."""
        p = [np.array(q, float) for q in path]; pr = np.array(prof, float); n = len(p); q = []
        # resample long legs
        P = []; 
        legs = n if closed else n - 1; 
        for i in range(legs):
            a, b = p[i], p[(i + 1) % n]; k = max(1, int(np.linalg.norm(b - a) / max(s.grid, 2.)));
            for t in range(k): P.append((a + (b - a) * t / k, t == 0, i))
        if not closed: P.append((p[-1], True, n - 1))
        def nrm(i): a, b = p[i % n], p[(i + 1) % n]; d = (b - a) / np.linalg.norm(b - a); return np.array([d[1], -d[0]])
        rings = []
        for pt, corner, i in P:
            if corner and (closed or 0 < i < n - 1): n0, n1 = nrm(i - 1), nrm(i); k = n0 + n1; o = k / max(.3, (k @ k) / 2)
            else: o = nrm(min(i, legs - 1)) if (closed or i < n - 1) else nrm(n - 2)
            rings.append(np.c_[pt + pr[:, :1] * o, pr[:, 1:] + z])
        R = np.stack(rings, 0); s.surf(R, m, crease, closed)
        if cap and not closed:
            for e, fl in ((0, False), (-1, True)):
                v = R[e]; _, _, tri, _, _, _ = delaunay_2d_cdt([Vector(x) for x in pr], [], [list(range(len(pr)))], 1, 1e-6); tri = np.array([t for t in tri if len(t) == 3])
                if len(tri):
                    a2 = np.cross(np.append(pr[tri[0][1]] - pr[tri[0][0]], 0), np.append(pr[tri[0][2]] - pr[tri[0][0]], 0))[2]; s.add(v, tri[:, ::-1] if fl == (a2 > 0) else tri, m)
    def wall(s, w, h, ops, t, m, rm=None, back=True, g=None, z0=-.1, edge=True):
        """wall in XZ, x -w/2..w/2, front at y=0 facing -Y, thickness t to +Y, with real openings (list of polygons, CCW)."""
        g = g or s.grid; x0, x1 = -w / 2, w / 2; pts = []; F = []
        def ring(q, mx):
            o = []; 
            for i in range(len(q)):
                a, b = np.array(q[i]), np.array(q[(i + 1) % len(q)]); k = max(1, int(np.linalg.norm(b - a) / mx))
                for j in range(k): o.append(tuple(a + (b - a) * j / k))
            return o
        R = [ring([(x0, z0), (x1, z0), (x1, h), (x0, h)], g)] + [ring(o, g) for o in ops]; E = []
        for r in R: n0 = len(pts); pts += r; E += [(n0 + i, n0 + (i + 1) % len(r)) for i in range(len(r))]
        def inside(px, pz, poly):
            c = False; q = poly; j = len(q) - 1
            for i in range(len(q)):
                if (q[i][1] > pz) != (q[j][1] > pz) and px < (q[j][0] - q[i][0]) * (pz - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]: c = not c
                j = i
            return c
        bb = [(min(q[0] for q in o), max(q[0] for q in o), min(q[1] for q in o), max(q[1] for q in o)) for o in ops]
        for gx in np.arange(x0 + g / 2, x1, g):
            for gz in np.arange(g / 2, h, g):
                if not any(a - .15 < gx < b + .15 and c - .15 < gz < d + .15 for a, b, c, d in bb): pts.append((gx, gz))
        V, _, T, _, _, _ = delaunay_2d_cdt([Vector(q) for q in pts], E, [], 0, 1e-5); V = np.array([tuple(q) for q in V]); keep = []
        for tr in T:
            c = V[list(tr)].mean(0); a = V[tr[1]] - V[tr[0]]; b = V[tr[2]] - V[tr[0]]
            if abs(a[0] * b[1] - a[1] * b[0]) < 1e-7: continue
            if any(bq[0] < c[0] < bq[1] and bq[2] < c[1] < bq[3] and inside(c[0], c[1], o) for bq, o in zip(bb, ops)): continue
            keep.append(tr if a[0] * b[1] - a[1] * b[0] > 0 else tr[::-1])
        keep = np.array(keep); Vf = np.c_[V[:, 0], np.zeros(len(V)), V[:, 1]]; s.add(Vf, keep, m, np.tile([0, -1., 0], (len(V), 1)))
        if back: Vb = Vf + [0, t, 0]; s.add(Vb, keep[:, ::-1], m, np.tile([0, 1., 0], (len(V), 1)))
        for o in ops: q = np.array(R[1 + ops.index(o)]); Pg = np.stack([np.c_[q[:, 0], np.zeros(len(q)), q[:, 1]], np.c_[q[:, 0], np.full(len(q), t), q[:, 1]]], 1); s.surf(Pg, rm or m, 35, True)
        if edge: q = np.array(R[0]); Pg = np.stack([np.c_[q[:, 0], np.zeros(len(q)), q[:, 1]], np.c_[q[:, 0], np.full(len(q), t), q[:, 1]]], 1); s.surf(Pg, m, 35, True, flip=True)
    def trim(s, poly, w, d, m, y=0, skip_bottom=True, mold=True):
        """raised architrave / archivolt following an opening outline (open at the bottom) on a wall front (facing -Y)"""
        q = np.array(poly); 
        # start at bottom right, go up and over to bottom left
        z = q[:, 1]; zmin = z.min(); n = len(q); lo = [i for i in range(n) if z[i] < zmin + 1e-6]; 
        i0 = max(lo, key=lambda i: q[i, 0]); q = np.roll(q, -i0, 0); q = q if q[1, 1] > zmin + 1e-6 else np.roll(q[::-1], 1, 0); 
        if not skip_bottom: pass
        T = np.gradient(q, axis=0); 
        T[0] = q[1] - q[0]; T[-1] = q[-1] - q[-2]; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; nr = np.stack([T[:, 1], -T[:, 0]], -1)
        k = 1 / np.clip([abs(np.dot(nr[i], np.array([(q[i] - q[i-1])[1], -(q[i] - q[i-1])[0]]) / (np.linalg.norm(q[i] - q[i-1]) + 1e-9))) if i else 1 for i in range(len(q))], .6, 1)
        pr = [(0, 0), (0, d), (w * .55, d), (w * .62, d * .6), (w, d * .6), (w, 0)] if mold else [(0, 0), (0, d), (w, d), (w, 0)]
        P = np.stack([np.c_[q[:, 0] + nr[:, 0] * a * k, np.full(len(q), y - b), q[:, 1] + nr[:, 1] * a * k] for a, b in pr], 1); s.surf(P, m, 30, flip=True)
    def voussoirs(s, cx, zs, r, w, d, n, mats, y=0, key=1.25, rise=1., a0=0., a1=PI):
        """ring of individual wedge stones"""
        for i in range(n):
            t0 = a0 + (a1 - a0) * (i + .035) / n; t1 = a0 + (a1 - a0) * (i + .965) / n; kk = i == n // 2; ro = r + w * (key if kk else 1); dd = d * (1.5 if kk else 1); c = .02
            f = lambda t, R, yy: (cx + math.cos(t) * R, yy, zs + math.sin(t) * R * rise)
            am = c / r; A = [f(t0, r, y), f(t1, r, y), f(t1, ro, y), f(t0, ro, y)]; C = [f(t0, r, y - dd + c), f(t1, r, y - dd + c), f(t1, ro, y - dd + c), f(t0, ro, y - dd + c)]; D = [f(t0 + am, r + c, y - dd), f(t1 - am, r + c, y - dd), f(t1 - am, ro - c, y - dd), f(t0 + am, ro - c, y - dd)]
            s.add(A + C + D, [[8, 11, 10, 9], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 9, 8], [5, 6, 10, 9], [6, 7, 11, 10], [7, 4, 8, 11]] if False else [[8, 9, 10, 11][::-1] if False else [8, 11, 10, 9], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [4, 8, 9, 5], [5, 9, 10, 6], [6, 10, 11, 7], [7, 11, 8, 4]], mats[i % len(mats)])
    def roof(s, x0, x1, y0, y1, z, rise, m, hip=(True, True), over=.7, t=.10, cap=None, ends=True, eave=None, ridge_axis='X'):
        """hipped or gabled tiled roof with thickness, ridge/hip cappings and round eave tiles. ridge along X."""
        X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over; hw = (Y1 - Y0) / 2; cy = (Y0 + Y1) / 2; ra = X0 + (hw if hip[0] else 0); rb = X1 - (hw if hip[1] else 0)
        if rb < ra: ra = rb = (ra + rb) / 2
        sl = math.hypot(hw, rise); R = [(ra, cy, z + rise), (rb, cy, z + rise)]
        def plane(a, b, c, d, n=None):  # eave a->b, top d..c ; uv u along eave, v up the slope
            L = math.dist(a, b); nu = max(1, int(L / 2.)); nv = max(2, int(sl / 1.6)); U, Vv = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); a, b, c, d = map(np.array, (a, b, c, d)); P = (a + (b - a) * U[..., None]) * (1 - Vv[..., None]) + (d + (c - d) * U[..., None]) * Vv[..., None]; e = (b - a) / L; uv = np.stack([(P - a) @ e, Vv * sl], -1); s.surf(P, m, False if False else True, uv=uv); s.surf(P - [0, 0, t], m, True, uv=uv, flip=True); s.surf(np.stack([np.linspace(a, b, nu + 1) - [0, 0, t], np.linspace(a, b, nu + 1)], 1), m, False)
        plane((X0, Y0, z), (X1, Y0, z), R[1], R[0]); plane((X1, Y1, z), (X0, Y1, z), R[0], R[1])
        if hip[0]: plane((X0, Y1, z), (X0, Y0, z), R[0], R[0])
        if hip[1]: plane((X1, Y0, z), (X1, Y1, z), R[1], R[1])
        cap = cap or m; lines = [(R[0], R[1])] if rb > ra + .1 else []
        for k, xe, r_ in ((0, X0, R[0]), (1, X1, R[1])):
            for ye in (Y0, Y1): lines.append(((xe, ye, z), r_))
        for a, b in lines:
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n = max(1, int(L / .5)); d = (b - a) / n
            for i in range(n): s.tube([a + d * i + [0, 0, .035], a + d * (i + 1.08) + [0, 0, .06]], .14, cap, 5, False)
        def eav(a, b):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n = int(L / .36); d = (b - a) / L; o = np.array([d[1], -d[0], 0]); dn = -rise / hw
            for i in range(n):
                p = a + d * (i + .5) * L / n; s.tube([p - o * .35 + [0, 0, .01 - dn * .35], p + o * .07 + [0, 0, .01 + dn * .07]], .115, eave or m, 5, True)
        if ends: eav((X0, Y0, z), (X1, Y0, z)); eav((X1, Y1, z), (X0, Y1, z)); 
        if ends and hip[0]: eav((X0, Y1, z), (X0, Y0, z))
        if ends and hip[1]: eav((X1, Y0, z), (X1, Y1, z))
        return X0, X1, Y0, Y1
    def pane(s, x0, x1, z0, z1, y, m, cell=None, face=-1):
        """glass pane with an interior from the window atlas; faces -Y"""
        c = s.r.randrange(8) if cell is None else cell; u0, v0 = (c % 4) / 4, 1 - (c // 4 + 1) / 2; e = .004; uv = [(u0 + e, v0 + e), (u0 + .25 - e, v0 + e), (u0 + .25 - e, v0 + .5 - e), (u0 + e, v0 + .5 - e)]; V = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; s.add(V, [[0, 1, 2, 3]], m, np.tile([0, -1., 0], (4, 1)), uv=np.array(uv))
    def window(s, cx, z0, w, h, y, frame, glass, nx=2, nz=2, fw=.06, fd=.07, sill=None, arch=None, cell=None):
        """framed window set at depth y in a wall; panes share one room so the light reads as one interior"""
        c = s.r.randrange(8) if cell is None else cell; x0, x1 = cx - w / 2, cx + w / 2; s.pane(x0, x1, z0, z0 + h, y + fd * .5 if y > .05 else y - .004, glass, c)
        for i in range(nx + 1): x = x0 + w * i / nx; q = fw if i in (0, nx) else fw * .6; x = min(max(x, x0 + q / 2), x1 - q / 2); s.bx(x - q / 2, x + q / 2, y - fd / 2, y + fd / 2, z0, z0 + h, frame, 0, 99)
        for i in range(nz + 1): z = z0 + h * i / nz; q = fw if i in (0, nz) else fw * .6; z = min(max(z, z0 + q / 2), z0 + h - q / 2); s.bx(x0, x1, y - fd / 2, y + fd / 2, z - q / 2, z + q / 2, frame, 0, 99)
        if sill: s.bx(x0 - .12, x1 + .12, y - .26, y + .02, z0 - .09, z0, sill, .015, 99)
    def lamp(s, kind, at, power, color=(1, .86, .66), size=.15, rot=(0, 0, 0), **k): p = s.T[-1] @ np.array([*at, 1]); s.lamps.append((kind, tuple(p[:3]), power, color, size, rot, k))
    def tubelight(s, at, em, body, L=1.2, along='X', power=70, color=(.86, .95, 1)):
        x, y, z = at; a = (L, .06, .05) if along == 'X' else (.06, L, .05); s.box(a, (x, y, z), body, .005, div=99); q = L / 2 - .04; d = (q, 0, 0) if along == 'X' else (0, q, 0); s.tube([(x - d[0], y - d[1], z - .045), (x + d[0], y + d[1], z - .045)], .018, em, 6); s.lamp('POINT', (x, y, z - .2), power, color, .2)
    def text(s, txt, h, at, m, depth=.06, font='latin', bold=700, center=True, face=-1, spacing=0, px=72):
        """extruded letters of any script, traced from shaped text (HarfBuzz via Pillow). Faces -Y, or +Y when face=1. h = cap-ish em height in metres."""
        fn = {'latin': 'NotoSans', 'ta': 'NotoSansTamil', 'hi': 'NotoSansDevanagari'}[font]; f = ImageFont.truetype(f'{FONTS}/{fn}%5Bwdth%2Cwght%5D.ttf', px, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([100, bold] if f.get_variation_axes()[0]['name'] in (b'Width',) else [bold, 100]); bb = f.getbbox(txt); W, H = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
        im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, 255, f); a = np.array(im, float) / 255; k = h / px; loops = contours(a); pts = []; E = []; rings = []
        for lp in loops:
            q = simplify_loop(lp, .32)
            if len(q) < 3: continue
            n0 = len(pts); pts += [tuple(p) for p in q]; E += [(n0 + i, n0 + (i + 1) % len(q)) for i in range(len(q))]; rings.append(q)
        V, _, T, _, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], E, [], 0, 1e-4); V = np.array([tuple(v) for v in V]); keep = []
        for t in T:
            c = V[list(t)].mean(0)
            if a[min(H - 1, max(0, int(c[1] + .5))), min(W - 1, max(0, int(c[0] + .5)))] > .5:
                u, v = V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]; keep.append(t if u[0] * v[1] - u[1] * v[0] < 0 else t[::-1])
        ox = W / 2 if center else 0; cv = lambda q, yy: np.c_[(q[:, 0] - ox) * k, np.full(len(q), yy), (H - q[:, 1]) * k]
        with s.at(*at, rz=PI if face > 0 else 0):
            s.add(cv(V, -depth), np.array(keep), m, np.tile([0, -1., 0], (len(V), 1)))
            for q in rings: q = np.array(q); s.surf(np.stack([cv(q, 0), cv(q, -depth)], 1), m, 40, True)
        return W * k, H * k
    def signs(s, y, z, band_h, W, items, m, h=.6, face=1, depth=.05, gap=.7, board=None):
        """a row of names in several scripts, fitted into width W and centred in a band. items: [(text, font, rel_size)]"""
        def dim(t, fn, hh): f = ImageFont.truetype(f"{FONTS}/{ {'latin': 'NotoSans', 'ta': 'NotoSansTamil', 'hi': 'NotoSansDevanagari'}[fn]}%5Bwdth%2Cwght%5D.ttf", 72, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([100, 700] if f.get_variation_axes()[0]['name'] in (b'Width',) else [700, 100]); b = f.getbbox(t); return (b[2] - b[0] + 8) * hh / 72, (b[3] - b[1] + 8) * hh / 72
        D = [dim(t, f, h * q) for t, f, q in items]; tot = sum(d[0] for d in D) + gap * (len(D) - 1); k = min(1, (W - .4) / tot, (band_h * .86) / max(d[1] for d in D)); x = -tot * k / 2; sg = -1 if face > 0 else 1
        if board: s.bx(-W / 2, W / 2, y - (.12 if face > 0 else 0), y + (0 if face > 0 else .12), z, z + band_h, board, .02)
        for (t, f, q), (w, hh) in zip(items, D): s.text(t, h * q * k, (sg * (x + w * k / 2), y, z + (band_h - hh * k) / 2), m, depth, f, face=face); x += (w + gap) * k
    # finish
    def tris(s): return sum(sum(len(f) * (f.shape[1] - 2) for f in p[2]) for p in s.parts)
    def build(s, name):
        V = []; N = []; UV = []; loops = []; sizes = []; mi = []; o = 0
        for v, n, Fs, m, uv in s.parts:
            for f in Fs:
                if not len(f): continue
                loops.append((f + o).ravel()); sizes.append(np.full(len(f), f.shape[1])); mi.append(np.full(len(f), m))
                if uv is None:
                    p0 = v[f]; fn = np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]) if f.shape[1] == 3 else np.cross(p0[:, 2] - p0[:, 0], p0[:, 3] - p0[:, 1]); ax = np.abs(fn).argmax(1)[:, None]; UV.append(np.where((ax == 0)[..., None], p0[..., [1, 2]], np.where((ax == 1)[..., None], p0[..., [0, 2]], p0[..., [0, 1]])).reshape(-1, 2))
                else: UV.append(np.asarray(uv)[f].reshape(-1, 2))
            V.append(v); N.append(n); o += len(v)
        V = np.concatenate(V); N = np.concatenate(N); loops = np.concatenate(loops); sizes = np.concatenate(sizes); mi = np.concatenate(mi); UV = np.concatenate(UV); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops.astype(np.int32)); me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start', (np.cumsum(sizes) - sizes).astype(np.int32))
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(sizes), bool)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', UV.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(N.astype(np.float32)); me.update(); return link(bpy.data.objects.new(name, me))

def contours(a, iso=.5):
    """marching squares with linear interpolation; closed loops of (x, y) in pixel units"""
    H, W = a.shape; seg = {}
    def ip(p, q, u, v): t = (iso - u) / (v - u); return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    b = a > iso; code = b[:-1, :-1] * 1 + b[:-1, 1:] * 2 + b[1:, 1:] * 4 + b[1:, :-1] * 8; ys, xs = np.nonzero((code > 0) & (code < 15))
    tb = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 2), (1, 0)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 3), (2, 1)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}; P = {}
    for y, x in zip(ys, xs):
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]; v = [a[q[1], q[0]] for q in c]; key = [(x, y, 0), (x + 1, y, 1), (x, y + 1, 0), (x, y, 1)]
        for e0, e1 in tb[int(code[y, x])]:
            for e in (e0, e1): P[key[e]] = ip(c[e], c[(e + 1) % 4], v[e], v[(e + 1) % 4])
            seg[key[e0]] = key[e1]
    out = []
    while seg:
        k, n = seg.popitem(); lp = [P[k]]; s0 = k
        while n != s0 and n in seg: lp.append(P[n]); n = seg.pop(n)
        if len(lp) > 6: out.append(np.array(lp))
    return out
def simplify_loop(q, eps):
    def dp(a):
        if len(a) < 3: return [a[0]]
        d = a[-1] - a[0]; L = np.linalg.norm(d); r = a - a[0]; dist = np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]) / L if L > 1e-9 else np.linalg.norm(r, axis=1); i = int(dist.argmax()); return dp(a[:i + 1]) + dp(a[i:]) if dist[i] > eps else [a[0]]
    k = len(q) // 2; return np.array(dp(q[:k + 1]) + dp(np.r_[q[k:], q[:1]]))

# ---------------------------------------------------------------- shapes
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def op_rect(cx, z0, w, h): return [(cx - w / 2, z0), (cx + w / 2, z0), (cx + w / 2, z0 + h), (cx - w / 2, z0 + h)]
def op_arch(cx, z0, w, zs, kind='round', n=14, rise=None):
    """opening with straight jambs up to zs then an arch: round, seg, pointed, ogee, lobed"""
    r = w / 2; L = []
    if kind == 'round': k = (rise or r) / r; L = [(cx + r * math.cos(t), zs + r * k * math.sin(t)) for t in np.linspace(0, PI, n + 1)]
    elif kind == 'seg': R0 = rise or w * .18; R = (r * r + R0 * R0) / (2 * R0); a = math.asin(r / R); L = [(cx + R * math.sin(t), zs + R0 - R + R * math.cos(t)) for t in np.linspace(a, -a, n + 1)]
    elif kind == 'pointed': R = w * .78; c = R - r; a = math.acos(c / R); q = [(cx - c + R * math.cos(t), zs + R * math.sin(t)) for t in np.linspace(0, a, n // 2 + 1)]; L = q + [(2 * cx - x, z) for x, z in q[-2::-1]]
    elif kind == 'ogee': q = [(cx + r * math.cos(t) , zs + r * .82 * math.sin(t)) for t in np.linspace(0, PI * .36, n // 2)]; x1, z1 = q[-1]; q += [(x1 + (cx - x1) * u, z1 + (zs + r * 1.18 - z1) * (u * .55 + u * u * u * .45)) for u in np.linspace(0, 1, n // 3 + 1)[1:]]; L = q + [(2 * cx - x, z) for x, z in q[-2::-1]]
    elif kind == 'lobed':
        k = 7; 
        for i in range(k):
            t0, t1 = PI * i / k, PI * (i + 1) / k; a = np.array([math.cos(t0) * r, math.sin(t0) * r * 1.05]); b = np.array([math.cos(t1) * r, math.sin(t1) * r * 1.05])
            for j in range(4): u = j / 4; p = a + (b - a) * u; o = p / np.linalg.norm(p); p = p - 0 * o + o * math.sin(u * PI) * r * .10; L.append((cx + p[0], zs + p[1]))
        L.append((cx - r, zs))
    return [(cx - r, z0), (cx + r, z0)] + [(float(x), float(z)) for x, z in L]
CORNICE = [(0, 0), (.05, 0), (.05, .06), (.10, .10), (.16, .13), (.22, .20), (.26, .22), (.26, .30), (.30, .30), (.30, .36), (0, .40)]
def cornice(sc=1.): return [(a * sc, b * sc) for a, b in CORNICE]
STRING = [(0, 0), (.06, .02), (.06, .10), (.03, .13), (0, .13)]
PLINTH = [(.10, -.1), (.10, .5), (.07, .56), (0, .60)]

# ---------------------------------------------------------------- parts, bake, export
def bake_part(o, lamps, samples=48, ground=True, gz=0., galb=.35, smooth_iters=2, gain=1.):
    """Like kit.bake_light for one object while every other part is hidden; buried vertices borrow light from their neighbours so columns do not go black."""
    others = [x for x in bpy.context.scene.objects if x is not o and x.type == 'MESH']; hid = [x.hide_render for x in others]
    for x in others: x.hide_render = True
    L = [kit.lamp(k, at, p, c, sz, rot, **kw) for k, at, p, c, sz, rot, kw in lamps]; G = None; ext = max(o.dimensions) * 2 + 20
    if ground: G = kit.obj('_g', [(-ext, -ext, gz), (ext, -ext, gz), (ext, ext, gz), (-ext, ext, gz)], [(0, 1, 2, 3)], mat('_ground', (galb, galb * .9, galb * .75), .9))
    ns = [(n, n.inputs['Metallic'].default_value, n.inputs['Emission Strength'].default_value) for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    for n, a, e in ns: n.inputs['Metallic'].default_value = 0; n.inputs['Emission Strength'].default_value = 0
    me = o.data; a = me.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0
    for l in L: l.hide_render = True
    kit.world((1, 1, 1), 1); S = kit._bake([o], samples)[o.name].mean(1)
    for l in L: l.hide_render = False
    for n, m_, e in ns: n.inputs['Emission Strength'].default_value = e
    kit.world((0, 0, 0), 0); P = kit._bake([o], samples)[o.name] * gain
    for n, m_, e in ns: n.inputs['Metallic'].default_value = m_
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); n = len(S)
    # weld coincident vertices for propagation only
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); bad = S < .012; ok = (~bad).astype(float); X = np.c_[S, P]
    nb = lambda q, w: np.bincount(ed[:, 0], q[ed[:, 1]] * w[ed[:, 1]], n) + np.bincount(ed[:, 1], q[ed[:, 0]] * w[ed[:, 0]], n)
    for _ in range(6):
        c = nb(np.ones(n), ok); f = bad & (c > 0)
        if not f.any(): break
        for k in range(4): X[f, k] = (nb(X[:, k], ok) / np.maximum(c, 1e-9))[f] * .8
        ok[f] = 1; bad = bad & ~f
    cnt = np.maximum(np.bincount(ed.ravel(), minlength=n), 1)
    for _ in range(smooth_iters):
        for k in range(4): X[:, k] = (X[:, k] + nb(X[:, k], np.ones(n)) / cnt) / 2
    c = np.concatenate([np.sqrt(np.clip(X[:, 1:] / 4, 0, 1)), np.clip(X[:, :1], 0, 1)], 1).astype(np.float32); me.color_attributes[BAKE_ATTR].data.foreach_set('color', c.ravel()); me.update()
    for l in L: bpy.data.objects.remove(l)
    if G: bpy.data.objects.remove(G)
    for x, h in zip(others, hid): x.hide_render = h
    return o
_bake0 = bake_part
def bake_part(o, lamps, samples=48, **k):
    """bake with an on-disk cache keyed by geometry and lamps, so a rebuild after a small change is quick"""
    import hashlib; me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); h = hashlib.md5(np.round(co, 3).tobytes() + repr((lamps, samples, k, [m.name for m in me.materials])).encode()).hexdigest()[:12]; d = '/tmp/lmd_bake'; os.makedirs(d, exist_ok=True); f = f'{d}/{o.name}_{h}.npy'
    if os.path.exists(f): a = me.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; a.data.foreach_set('color', np.load(f).astype(np.float32).ravel()); me.update(); return o
    _bake0(o, lamps, samples, **k); c = np.empty(n * 4, np.float32); me.color_attributes[BAKE_ATTR].data.foreach_get('color', c); np.save(f, c); return o
def node(name, at=(0, 0, 0), parent=None):
    e = link(bpy.data.objects.new(name, None)); e.location = at; e.parent = parent; return e
def finish(b, name, samples=48, **k):
    """build + bake a part and hang it under an empty called `name`"""
    import time; t = time.time(); o = b.build(name + '_mesh')
    try: bake_part(o, b.lamps, samples, **k)
    except Exception: import traceback; print('BAKE FAILED', name); traceback.print_exc()
    e = node(name); o.parent = e; print(f'PART {name}: {b.tris()} tris, {len(o.data.vertices)} verts, bake {time.time() - t:.1f}s', flush=True); return e

# ---------------------------------------------------------------- look development (Cycles, with the tiling sets wired in for the preview only)
def dress_preview():
    import json, re
    try: sets = json.load(open(f'{ROOT}/public/textures/sets.json'))
    except Exception: return
    for m in bpy.data.materials:
        k = re.match(r'^T_([a-z0-9_]+?)__', m.name)
        if not k or k[1] not in sets or m.get('dressed') or not os.path.exists(f'{ROOT}/public/textures/{k[1]}_a.webp'): continue
        m['dressed'] = 1; nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1 / sets[k[1]]['size'],) * 3
        def tx(s, data):
            n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{ROOT}/public/textures/{k[1]}_{s}.webp', check_existing=True); nt.links.new(mp.outputs[0], n.inputs[0])
            if data: n.image.colorspace_settings.name = 'Non-Color'
            return n
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = p.inputs['Base Color'].default_value[:]; nt.links.new(tx('a', False).outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx('n', True).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], p.inputs['Normal'])
def look(o, name, lamps, shots, res=(640, 400), samples=12):
    """shots: list of (tag, eye, target, env, lens)"""
    dress_preview(); os.makedirs(f'{PREV}/lmd', exist_ok=True); others = [x for x in bpy.context.scene.objects if x is not o and x.type == 'MESH' and x.parent is not o]
    for x in others: x.hide_render = True
    G = kit.obj('_g', [(-900, -900, -.35), (900, -900, -.35), (900, 900, -.35), (-900, 900, -.35)], [(0, 1, 2, 3)], mat('_look_ground', (.30, .26, .20), .95)); L = [kit.lamp(k, at, p, c, sz, rot, **kw) for k, at, p, c, sz, rot, kw in lamps]
    for l in L: l.data.energy *= .45
    for tag, eye, tgt, env, lens in shots:
        for l in L: l.hide_render = env == 'day'
        kit.preview(f'lmd/{name}_{tag}', eye, tgt, env, lens, res, samples, (52, 0, -35 if eye[1] < tgt[1] else 145))
    for l in L: bpy.data.objects.remove(l)
    bpy.data.objects.remove(G)
def sheet(names, out, cols=3, w=640):
    ims = [Image.open(f'{PREV}/lmd/{n}.png').convert('RGB') for n in names if os.path.exists(f'{PREV}/lmd/{n}.png')]
    if not ims: return
    h = int(ims[0].height * w / ims[0].width); rows = (len(ims) + cols - 1) // cols; S_ = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(ims): S_.paste(im.resize((w, h)), (i % cols * w, i // cols * h))
    S_.save(f'{PREV}/lmd/{out}.jpg', quality=88); print('SHEET', f'{PREV}/lmd/{out}.jpg', flush=True)
