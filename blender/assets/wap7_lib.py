"""Fast part builder for wap7: primitives are cached arrays, a Group gathers them into one mesh with material slots and metre UVs."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
import functools
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()
def basis(o, X, Y, Z): return Matrix(((X[0], Y[0], Z[0], o[0]), (X[1], Y[1], Z[1], o[1]), (X[2], Y[2], Z[2], o[2]), (0, 0, 0, 1)))
def _get(bm):
    bm.verts.index_update(); r = np.array([v.co[:] for v in bm.verts], np.float64).reshape(-1, 3), [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return r
@functools.lru_cache(None)
def pbox(x, y, z, b=.004, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    if b: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, min(x, y, z) * .45), segments=seg, profile=.5, affect='EDGES')
    return _get(bm)
@functools.lru_cache(None)
def pcyl(r, h, seg=20, r2=None, b=0.):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if b: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .8], offset=b, segments=2, profile=.5, affect='EDGES')
    return _get(bm)
@functools.lru_cache(None)
def plathe(prof, seg=24, cap=True):
    """Revolve (r, z) points about Z."""
    V = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for r, z in prof for k in range(seg)]; n = len(prof)
    Fc = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    if cap: Fc += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return np.array(V), Fc
def ptube(pts, r, seg=10, closed=False, cap=True):
    P = [Vector(p) for p in pts]; n = len(P); V = []; up = None
    for i, p in enumerate(P):
        a = P[i - 1] if (i or closed) else p; b = P[(i + 1) % n] if (i < n - 1 or closed) else p; t = ((p - a).normalized() + (b - p).normalized()) if a != p and b != p else (b - a); t = t.normalized() if t.length > 1e-6 else Vector((0, 0, 1))
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up); c = 1.
        if a != p and b != p: c = 1 / max(.5, math.cos((p - a).angle(b - p) / 2))
        V += [p + (up * math.cos(2 * math.pi * k / seg) + s * math.sin(2 * math.pi * k / seg)) * r * (c if c < 1.3 else 1.3) for k in range(seg)]
    Fc = [(i * seg + k, i * seg + (k + 1) % seg, ((i + 1) % n) * seg + (k + 1) % seg, ((i + 1) % n) * seg + k) for i in range(n if closed else n - 1) for k in range(seg)]
    if cap and not closed: Fc += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return np.array([v[:] for v in V]), Fc
def fillet(pts, r=.05, k=5):
    """Round the corners of a polyline."""
    P = [Vector(p) for p in pts]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d = min(r, (a - b).length * .45, (c - b).length * .45); s = b + (a - b).normalized() * d; e = b + (c - b).normalized() * d; o += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t in [j / k for j in range(k + 1)]]
    return o + [P[-1]]
def rrect(w, h, r=.03, k=4):
    o = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): o += [(cx + r * math.cos(math.radians(a + 90 * j / k)), cy + r * math.sin(math.radians(a + 90 * j / k))) for j in range(k + 1)]
    return tuple(o)
@functools.lru_cache(None)
def pext(prof, h, b=0.):
    """Extrude a closed XY outline from z=0 to h, optional bevel on the rims."""
    n = len(prof); bm = bmesh.new(); lo = [bm.verts.new((*p, 0)) for p in prof]; hi = [bm.verts.new((*p, h)) for p in prof]; rim = []
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    if b: bmesh.ops.bevel(bm, geom=[e for f in bm.faces if len(f.verts) == n for e in f.edges], offset=b, segments=2, profile=.5, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return _get(bm)
@functools.lru_cache(None)
def pring(w, h, t, d, r=.04, b=.004, k=4):
    """Rounded rectangular frame, outer size w x h, bar width t, depth d from z=0."""
    A = rrect(w, h, r, k); B = rrect(w - 2 * t, h - 2 * t, max(.004, r - t), k); C = [(A, 0), (A, d - b), (tuple((x * (1 - 2 * b / w), y * (1 - 2 * b / h)) for x, y in A), d), (tuple((x * (1 + 2 * b / w), y * (1 + 2 * b / h)) for x, y in B), d), (B, d - b), (B, 0)]
    n = len(A); V = [(x, y, z) for q, z in C for x, y in q]; Fc = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 6) * n + (j + 1) % n, ((i + 1) % 6) * n + j) for i in range(6) for j in range(n)]; return np.array(V), Fc
@functools.lru_cache(None)
def ptext(s, h, spacing=1., res=3):
    """Filled letters, cap height h, centred, facing +Z."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = h / .729; c.align_x = 'CENTER'; c.space_character = spacing; c.resolution_u = res; c.fill_mode = 'FRONT'
    o = link(bpy.data.objects.new('t', c)); me = o.to_mesh() if False else bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.array([v.co[:] for v in me.vertices]); V[:, 1] -= h / 2; Fc = [tuple(p.vertices) for p in me.polygons]
    nz = sum(p.normal.z * p.area for p in me.polygons)
    if nz < 0: Fc = [f[::-1] for f in Fc]
    bpy.data.objects.remove(o); return V, Fc

class Group:
    def __init__(s, name): s.name = name; s.V = []; s.F = []; s.mi = []; s.sm = []; s.uv = []; s.mats = []; s.n = 0
    def add(s, geo, mat, M=None, smooth=True, uv=None):
        """uv: function(local verts array) -> (n,2) per-vertex UV, else metre box UV."""
        V, Fc = geo
        if mat not in s.mats: s.mats.append(mat)
        U = uv(V) if uv else np.full((len(V), 2), np.nan)
        if M is not None:
            A = np.array(M); V = V @ A[:3, :3].T + A[:3, 3]
            if np.linalg.det(A[:3, :3]) < 0: Fc = [f[::-1] for f in Fc]
        n = s.n; s.V.append(V); s.F += [tuple(i + n for i in f) for f in Fc]; s.mi += [s.mats.index(mat)] * len(Fc); s.sm += [smooth] * len(Fc); s.uv.append(U); s.n += len(V); return s
    def box(s, size, M, mat, b=.004, seg=2): return s.add(pbox(*[round(float(x), 4) for x in size], b, 1 if b <= .008 and max(size) < 1 else seg), mat, M)
    def cyl(s, r, h, M, mat, seg=20, r2=None, b=0.): return s.add(pcyl(r, round(float(h), 4), seg, r2, b), mat, M)
    def tube(s, pts, r, mat, seg=10, fil=0., M=None, k=5): return s.add(ptube(fillet(pts, fil, k) if fil else pts, r, seg), mat, M)
    def bolt(s, M, mat, r=.009, h=.008): return s.add(pcyl(r, h, 6, r * .92), mat, M @ Matrix.Translation((0, 0, h / 2)), False)
    def bolts(s, M, mat, w, h, nx, ny, r=.008, rim=True):
        for i in range(nx):
            for j in range(ny):
                if not rim or i in (0, nx - 1) or j in (0, ny - 1): s.bolt(M @ Matrix.Translation(((i / max(1, nx - 1) - .5) * w, (j / max(1, ny - 1) - .5) * h, 0)), mat, r, r * .8)
    def absorb(s, o):
        """Take an existing object with its UVMap into the group."""
        me = o.data; n = s.n; V = np.array([v.co[:] for v in me.vertices]); mp = []
        for m in me.materials:
            if m not in s.mats: s.mats.append(m)
            mp.append(s.mats.index(m))
        s.V.append(V); s.F += [tuple(i + n for i in p.vertices) for p in me.polygons]; s.mi += [mp[p.material_index] for p in me.polygons]; s.sm += [True] * len(me.polygons); s.uv.append(np.full((len(V), 2), np.nan)); s.n += len(V); bpy.data.objects.remove(o)
    def build(s, parent=None, matrix=None, angle=40, dense=0., uvfix=None):
        me = bpy.data.meshes.new(s.name); V = np.concatenate(s.V); me.from_pydata(V.tolist(), [], s.F); me.polygons.foreach_set('material_index', s.mi); me.polygons.foreach_set('use_smooth', s.sm)
        for m in s.mats: me.materials.append(m)
        U = me.attributes.new('puv', 'FLOAT_VECTOR', 'POINT'); u = np.concatenate(s.uv); u = np.nan_to_num(np.concatenate([u, np.where(np.isnan(u[:, :1]), 0, 1)], 1), nan=0.); U.data.foreach_set('vector', u.ravel())
        o = link(bpy.data.objects.new(s.name, me))
        if dense: densify(o, dense)
        bm = bmesh.new(); bm.from_mesh(me)
        for e in bm.edges: e.smooth = e.calc_face_angle(0) < math.radians(angle)
        bm.to_mesh(me); bm.free(); me.update()
        np_uv(o, uvfix); mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=60); select([o]); bpy.ops.object.convert(target='MESH')
        if parent: o.parent = parent
        if matrix is not None: o.matrix_local = matrix
        return o
def np_uv(o, fix=None):
    me = o.data; L = len(me.loops); vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); P = len(me.polygons); tot = np.empty(P, np.int32); me.polygons.foreach_get('loop_total', tot); nr = np.empty(P * 3, np.float32); me.polygons.foreach_get('normal', nr); nr = np.repeat(nr.reshape(-1, 3), tot, 0); mi = np.empty(P, np.int32); me.polygons.foreach_get('material_index', mi); mi = np.repeat(mi, tot)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; ax = np.abs(nr).argmax(1); uv = np.where((ax == 0)[:, None], co[:, [1, 2]], np.where((ax == 1)[:, None], co[:, [0, 2]], co[:, [0, 1]]))
    pu = np.empty(len(me.vertices) * 3, np.float32); me.attributes['puv'].data.foreach_get('vector', pu); pu = pu.reshape(-1, 3)[vi]; uv = np.where(pu[:, 2:] > .5, pu[:, :2], uv); me.attributes.remove(me.attributes['puv'])
    if fix: uv = fix(uv, co, nr, mi, me)
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv.astype(np.float32).ravel())
def empty(name, parent=None, M=None):
    o = link(bpy.data.objects.new(name, None)); o.empty_display_size = .1; o.parent = parent
    if M is not None: o.matrix_local = M
    return o
