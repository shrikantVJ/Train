"""Helpers for props_life: palette painting, numpy SDF modelling (surface nets), planar textures, packing. Owner: props_life."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *

# ---------------------------------------------------------------- palette: one draw call for every solid colour, v = dust amount
COLS, ROWS, CELL = 16, 16, 32
_cells, _keys = [], {}
DUST = np.array([.30, .225, .15])
def lin(h):
    if not isinstance(h, str): return np.array(h[:3], float)
    h = h.lstrip('#'); return np.array([(int(h[k:k+2], 16) / 255) ** 2.2 for k in (0, 2, 4)])
def col(h, rough=.55, metal=0., dusty=1.):
    k = (h if isinstance(h, str) else tuple(h), rough, metal, dusty)
    if k not in _keys: assert len(_cells) < COLS * ROWS, 'palette full'; _keys[k] = len(_cells); _cells.append((lin(h), rough, metal, dusty))
    return _keys[k]
def paint_mat():
    m = bpy.data.materials.get('life_paint')
    if not m: m = mat('life_paint', (.5, .5, .5), .6)
    return m
def image(name, arr, srgb=True):
    """arr: h,w,3 float, bottom row first. sRGB images take LINEAR input."""
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(arr, 0, 1) ** (1 / 2.2) if srgb else np.clip(arr, 0, 1)
    im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); return im
def tex_mat(name, arr, rough=.8, metal=0., img=None, coat=0.):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = mat(name, (.5, .5, .5), rough, metal, coat=coat); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img or image(name, arr); nt.links.new(t.outputs[0], b.inputs['Base Color']); return m
def finish_palette():
    """Build the palette images. Metal is linked after the light bake."""
    H, W = ROWS * CELL, COLS * CELL; A = np.full((H, W, 3), .3); R = np.zeros((H, W, 3)); R[..., 0] = 1; R[..., 1] = .7
    for i, (c, r, me, du) in enumerate(_cells):
        x, y = (i % COLS) * CELL, (i // COLS) * CELL; d = np.clip((np.arange(CELL) - 4) / (CELL - 9), 0, 1)[:, None]; k = d ** .9 * .8 * du
        A[y:y+CELL, x:x+CELL] = (c[None] * (1 - k) + DUST * k)[:, None, :]; R[y:y+CELL, x:x+CELL, 1] = (r * (1 - k) + .92 * k); R[y:y+CELL, x:x+CELL, 2] = me * (1 - k)
    m = paint_mat(); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image('life_paint_a', A); nt.links.new(t.outputs[0], b.inputs['Base Color']); return R
def unlink_orm():
    nt = paint_mat().node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for k in ('Roughness', 'Metallic'):
        for l in list(b.inputs[k].links): nt.links.remove(l)
def link_orm(R):
    m = paint_mat(); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image('life_paint_orm', R, False); s = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
def setuv(o, uv):
    me = o.data; l = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
def loopv(o):
    a = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', a); return a
def co(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def paint(o, c):
    """Solid palette colour for the whole object. c = col(...)"""
    o.data.materials.clear(); o.data.materials.append(paint_mat()); n = len(o.data.loops); setuv(o, np.tile([[(c % COLS + .5) / COLS, (c // COLS)]], (n, 1))); return o
def repaint(o, c, test):
    """Recolour faces whose centre passes test(cx,cy,cz)."""
    uv = o.data.uv_layers['UVMap'].data
    for p in o.data.polygons:
        if test(*(o.matrix_world @ p.center)):
            for li in p.loop_indices: uv[li].uv = ((c % COLS + .5) / COLS, (c // COLS))
    return o
def noise3(P, f=1., seed=0, oct=3):
    r = np.random.RandomState(seed); s = 0.; a = 1.; t = 0.
    for _ in range(oct):
        for _ in range(4):
            d = r.normal(size=3); d /= np.linalg.norm(d); s = s + a * np.sin(P @ d * f * 6.28 + r.rand() * 6.28 + 1.3 * np.sin(P @ np.roll(d, 1) * f * 4.1 + r.rand() * 6)); t += a * 1.6
        a *= .5; f *= 2.03
    return s / t

# ---------------------------------------------------------------- sdf
def nrm(v): v = np.asarray(v, float); return v / max(1e-9, np.linalg.norm(v))
def spline(pts, n):
    """Catmull-Rom through rows (any columns)."""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = p[i-1:i+3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2]); return np.array(out)
def chain(pts, rw, rh=None, side=(0, 1, 0), n=5):
    """Tube through points; rw = half size along `side`, rh = half size across it."""
    rw = np.broadcast_to(np.asarray(rw, float), (len(pts),)); rh = rw if rh is None else np.broadcast_to(np.asarray(rh, float), (len(pts),))
    q = np.column_stack([np.asarray(pts, float), rw, rh]); q = spline(q, n) if len(q) > 2 else q; q[:, 3:] = np.maximum(q[:, 3:], .001); side = np.asarray(side, float); iso = np.allclose(rw, rh)
    def f(P):
        best = np.full(len(P), 1e9)
        for a, b in zip(q[:-1], q[1:]):
            ab = b[:3] - a[:3]; L = max(1e-12, ab @ ab); t = np.clip((P - a[:3]) @ ab / L, 0, 1); d = P - a[:3] - t[:, None] * ab; l = np.sqrt((d * d).sum(1)); w = a[3] + (b[3] - a[3]) * t
            if iso: best = np.minimum(best, l - w); continue
            h = a[4] + (b[4] - a[4]) * t; s = nrm(side - (side @ ab) / L * ab); dn = d @ s; k = np.sqrt(dn * dn / w ** 2 + np.maximum(l * l - dn * dn, 0) / h ** 2)
            best = np.minimum(best, np.where(k < .05, -np.minimum(w, h), l * (1 - 1 / np.maximum(k, 1e-3))))
        return best
    return f
def ell(c, r, rot=None):
    c = np.asarray(c, float); r = np.asarray(r, float); R = np.eye(3) if rot is None else np.array(Euler(rot).to_matrix())
    def f(P): d = (P - c) @ R; k = np.sqrt(((d / r) ** 2).sum(1)); l = np.sqrt((d * d).sum(1)); return np.where(k < .05, -r.min(), l * (1 - 1 / np.maximum(k, 1e-3)))
    return f
def plane(p, n): p = np.asarray(p, float); n = nrm(n); return lambda P: (P - p) @ n
class S:
    """Ordered smooth SDF: S().add(prim, k).sub(prim, k).cut(prim)"""
    def __init__(s): s.o = []; s.d = []
    def add(s, f, k=.02): s.o.append(('a', f, k)); return s
    def sub(s, f, k=.01): s.o.append(('s', f, k)); return s
    def cut(s, f): s.o.append(('c', f, 0)); return s
    def disp(s, f): s.d.append(f); return s
    def __call__(s, P):
        v = np.full(len(P), 1e3)
        for op, f, k in s.o:
            d = f(P)
            if op == 'c': v = np.maximum(v, d); continue
            if op == 's': h = np.clip(.5 - .5 * (v + d) / k, 0, 1); v = v * (1 - h) - d * h + k * h * (1 - h); continue
            h = np.clip(.5 + .5 * (v - d) / k, 0, 1); v = v * (1 - h) + d * h - k * h * (1 - h)
        for f in s.d: v = v - f(P)
        return v
def nets(f, lo, hi, h):
    """Surface nets in numpy: quads on the zero surface."""
    lo = np.asarray(lo, float) - 2 * h; n = np.ceil((np.asarray(hi, float) + 2 * h - lo) / h).astype(int) + 1
    K = 4; nb = (n + K - 1) // K; n = nb * K; ca = [lo[i] + np.arange(nb[i] + 1) * K * h for i in range(3)]; CG = np.stack(np.meshgrid(*ca, indexing='ij'), -1).reshape(-1, 3); CV = f(CG).reshape(nb + 1)
    cs = np.stack([CV[i:i + nb[0], j:j + nb[1], k:k + nb[2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); act = (np.abs(cs).min(0) < K * h * 1.7) | ((cs < 0).any(0) & (cs >= 0).any(0))      # only refine blocks near the surface
    VB = np.where(cs[0] < 0, -1., 1.)[..., None, None, None] * np.ones((K, K, K)); bi = np.argwhere(act); off = np.stack(np.meshgrid(*[np.arange(K)] * 3, indexing='ij'), -1).reshape(-1, 3); pts = lo + (bi[:, None] * K + off[None]).reshape(-1, 3) * h
    VB[act] = np.concatenate([f(g) for g in np.array_split(pts, max(1, len(pts) // 60000))]).reshape(-1, K, K, K); V = VB.transpose(0, 3, 1, 4, 2, 5).reshape(n); I = V < 0
    m = n - 1; acc = np.zeros((*m, 3)); cnt = np.zeros(m)
    C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda c: tuple(slice(c[i], c[i] + m[i]) for i in range(3))
    for a in C:
        for d in range(3):
            if a[d]: continue
            b = list(a); b[d] = 1; va, vb = V[sl(a)], V[sl(b)]; x = (va < 0) != (vb < 0); t = np.where(x, va / np.where(x, va - vb, 1), 0)
            for k in range(3): acc[..., k] += np.where(x, a[k] + (t if k == d else 0), 0)
            cnt += x
    act = cnt > 0; idx = np.full(m, -1); idx[act] = np.arange(act.sum()); cell = np.argwhere(act); P = lo + (cell + acc[act] / cnt[act][:, None]) * h; F = []
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3; s0 = [slice(1, n[i] - 1) for i in range(3)]; s0[d] = slice(0, n[d] - 1); s1 = list(s0); s1[d] = slice(1, n[d]); A, B = I[tuple(s0)], I[tuple(s1)]
        for flag, order in ((A & ~B, 1), (~A & B, -1)):
            e = np.argwhere(flag)
            if not len(e): continue
            e[:, u] += 1; e[:, v] += 1; q = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): c = e.copy(); c[:, u] -= du; c[:, v] -= dv; q.append(idx[c[:, 0], c[:, 1], c[:, 2]])
            F.append(np.stack(q[::order], 1))
    for _ in range(2):
        e = h * .3; v = f(P); g = np.stack([(f(P + d) - f(P - d)) / (2 * e) for d in np.eye(3) * e], 1); st = (v / np.maximum((g * g).sum(1), .2))[:, None] * g; P = P - np.clip(st, -h * .5, h * .5)
    return P, np.vstack(F)
def sculpt(name, f, lo, hi, h, target=None, c=None, material=None):
    P, F = nets(f, lo, hi, h); o = obj(name, P, F.tolist(), None, True); n = len(F) * 2
    if target and target < n: mod(o, 'DECIMATE', ratio=target / n); o = apply(o); o.data.shade_smooth()
    if c is not None: paint(o, c)
    elif material: o.data.materials.append(material)
    return o
def ik(a, c, l1, l2, pole):
    """Middle joint of a two-bone limb; also returns the reachable end."""
    a, c = np.asarray(a, float), np.asarray(c, float); d = c - a; L = min(np.linalg.norm(d), (l1 + l2) * .998); u = nrm(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = math.sqrt(max(0, l1 * l1 - x * x)); p = np.asarray(pole, float); p = nrm(p - (p @ u) * u); return a + u * x + p * y, a + u * L
def side_uv(o, x0, x1, z0, z1, centre_y=0.):
    """Planar side projection; left half of the texture = left side (+Y)."""
    l = loopv(o); v = co(o)[l]; f = np.empty(len(o.data.polygons) * 3, np.float32); o.data.polygons.foreach_get('center', f); cy = f.reshape(-1, 3)[:, 1]
    tot = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('loop_total', tot); right = np.repeat(cy < centre_y, tot); u = np.clip((v[:, 0] - x0) / (x1 - x0), .01, .99) * .5 + .5 * right; setuv(o, np.stack([u, np.clip((v[:, 2] - z0) / (z1 - z0), .01, .99)], 1)); return o
def side_tex(name, fn, x0, x1, z0, z1, w=512, h=256, rough=.8):
    """fn(X, Z, side[-1/1], P) -> h,w,3 linear"""
    u = (np.arange(w) + .5) / w; z = z0 + (np.arange(h) + .5) / h * (z1 - z0); U, Z = np.meshgrid(u, z); side = np.where(U < .5, 1, -1); X = x0 + (U % .5) * 2 * (x1 - x0); P = np.stack([X, side * .8 + 0 * X, Z], -1).reshape(-1, 3); return tex_mat(name, fn(X, Z, side, P), rough)
def cyl_uv(o, c, R, sx=1., sz=1.):
    """Cylindrical UVs in metres about a vertical axis through c, no seam smear."""
    l = loopv(o); v = co(o)[l]; th = np.arctan2(v[:, 1] - c[1], v[:, 0] - c[0]); tot = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('loop_total', tot); st = np.concatenate([[0], np.cumsum(tot)[:-1]]); mx = np.maximum.reduceat(th, st); mx = np.repeat(mx, tot); th = np.where(mx - th > math.pi, th + 2 * math.pi, th); setuv(o, np.stack([th * R / sx, v[:, 2] / sz], 1)); return o
def grid(name, P, closed_u=False, material=None, c=None, uv=None, thick=0.):
    """P: rows(v) x cols(u) x 3 -> quads"""
    nv, nu = P.shape[:2]; F = []; UV = []; m = nu if closed_u else nu - 1
    for j in range(nv - 1):
        for i in range(m): k = (i + 1) % nu; F.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i)); UV += [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)] if uv is not None else []
    o = obj(name, P.reshape(-1, 3), F, material, True)
    if uv is not None: UV = np.array(UV); setuv(o, uv(UV[:, 1] / m, UV[:, 0] / (nv - 1)))
    if c is not None: paint(o, c)
    if thick: mod(o, 'SOLIDIFY', thickness=thick, offset=0); o = apply(o)
    return o
def lathe(name, prof, c, at=(0, 0, 0), seg=32, axis='Z'):
    """prof: list of (r, z)"""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); P = np.array([[(r * math.cos(t), r * math.sin(t), z) for t in a] for r, z in prof]); o = grid(name, P, True, c=c); recalc(o); smooth_angle(o, 40)
    if axis == 'Y': o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, 0)
    o.location = at; return o

# ---------------------------------------------------------------- packing
PARTS = []
def pack(name, objs, dust=.12, low=.45, low_h=.35, extra=None):
    """Join, add dust to the palette v, parent to an empty called `name`."""
    o = join([x for x in objs if x], name + '_mesh'); me = o.data; V = co(o); N = np.empty(len(V) * 3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    d = dust + low * np.exp(-np.maximum(V[:, 2], 0) / low_h) + .16 * np.clip(N[:, 2], 0, 1) + .14 * noise3(V, 1.7, 3) + .06 * noise3(V, 9, 5)
    if extra: d = d + extra(V)
    d = np.clip(d, 0, 1); l = loopv(o); uv = np.empty(len(l) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); pi = [i for i, m in enumerate(me.materials) if m and m.name == 'life_paint']; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); tot = np.empty(len(mi), np.int32); me.polygons.foreach_get('loop_total', tot); is_p = np.repeat(np.isin(mi, pi), tot)
    uv[is_p, 1] = (uv[is_p, 1] + (4.5 + d[l][is_p] * (CELL - 10)) / CELL) / ROWS; me.uv_layers['UVMap'].data.foreach_set('uv', uv.ravel()); me.update()
    e = link(bpy.data.objects.new(name, None)); o.parent = e; PARTS.append((name, o)); print(f'PART {name}: {tris([o])} tris, {len(me.materials)} mats, bbox {V.min(0).round(2)} {V.max(0).round(2)}', flush=True); return o
def finish(id, R, samples=24, do_export=True, bake=True, lamps={}):
    unlink_orm(); n = len(PARTS); g = box('ground', (400, 400, .1), (0, 0, -.052), mat('gnd', (.3, .26, .2), .9)); g.scale = (1, 1, 1); nc = math.ceil(math.sqrt(n)); L = []
    for i, (name, o) in enumerate(PARTS):
        p = Vector(((i % nc) * 16, (i // nc) * 12, 0)); o.parent.location = p
        for a in lamps.get(name, []): L.append(lamp(at=Vector(a.pop('at')) + p, **a))
    bpy.context.view_layer.update()
    for _, o in PARTS: o.hide_render = False; o.parent.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    if bake: bake_light([o for _, o in PARTS], samples=samples)
    bpy.data.objects.remove(g); link_orm(R)
    for l in L: bpy.data.objects.remove(l)
    if do_export:
        for _, o in PARTS: o.parent.location = (0, 0, 0)
        bpy.context.view_layer.update(); export(id, [x for _, o in PARTS for x in (o, o.parent)])
