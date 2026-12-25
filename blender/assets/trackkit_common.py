"""Shared helpers for track_kit, ohe_kit and signal_kit. Owner: trackkit.

Every kit part is an EMPTY with the public node name and one or more meshes `<name>_m` below it. The mesh nodes carry the
quantisation offset after tools/asset.mjs, so always take the part by its empty (library.part does).
"""
import sys
sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *            # noqa: F401,F403
from specs import TRACK      # noqa: F401
import json

PARTS, _tint, _uv, ANCHORS = {}, {}, {}, {}


# ---------- materials ----------
def T(tex, use, look, tint=(1, 1, 1), rough=.6, metal=0.):
    """Tiling-set material: `look` is the colour in Cycles previews, `tint` multiplies the texture at runtime."""
    m = mat(f'T_{tex}__{use}', look, rough, metal)
    _tint[m.name] = tint
    return m


def paint(use, col, rough=.42):
    """Painted steel: the painted_metal set is near-white, so look and tint are the same colour."""
    m = mat(f'T_painted_metal__{use}', col, rough)
    _tint[m.name] = tuple(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value[:3])
    return m


def runtime_colours():
    """Swap preview colours and runtime tints (call once before export and once after)."""
    for m in bpy.data.materials:
        if m.name in _tint:
            i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; old = tuple(i.default_value[:3])
            i.default_value = (*_tint[m.name], 1); _tint[m.name] = old


# ---------- shapes ----------
def V(*a): return Vector(a)


def aim(o, a, b, up='Z'):
    """Place an object built along +Z (base at 0) so it runs from a towards b."""
    a, b = Vector(a), Vector(b)
    o.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return o


def lathe(name, prof, material, seg=24, a=None, b=None):
    """Revolve (r, z) points round Z. Give a, b to stand it on a line."""
    v, f, n = [], [], len(prof)
    for i in range(seg):
        t = 2 * math.pi * i / seg
        v += [(r * math.cos(t), r * math.sin(t), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg
        f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    o = obj(name, v, f, material, True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return aim(o, a, b) if a is not None else o


def rod(name, a, b, r, material, seg=12, r2=None, bev=0.):
    """Straight round bar from a to b with closed ends."""
    L = (Vector(b) - Vector(a)).length; r2 = r if r2 is None else r2
    p = [(0, 0), (r - bev, 0), (r, bev), (r2, L - bev), (r2 - bev, L), (0, L)] if bev else [(0, 0), (r, 0), (r2, L), (0, L)]
    return lathe(name, p, material, seg, a, b)


def catmull(pts, n=6, closed=False):
    P = [Vector(p) for p in pts]; P = [P[-1], *P, P[0], P[1]] if closed else [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-2])
    return out


def sweep(name, pts, r, material, seg=8, closed=False):
    """Round tube along points with exact segment count (kit.tube rounds it)."""
    P = [Vector(p) for p in pts]; n = len(P); v, f = [], []; prev = None
    for i, p in enumerate(P):
        t = ((P[(i + 1) % n] if closed or i < n - 1 else p) - (P[i - 1] if closed or i > 0 else p)).normalized()
        if prev is None: prev = t.orthogonal().normalized()
        prev = (prev - t * prev.dot(t)).normalized(); w = t.cross(prev)
        v += [p + (prev * math.cos(2 * math.pi * k / seg) + w * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f += [(i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1) % seg, j * seg + k) for k in range(seg)]
    if not closed: f += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return obj(name, v, f, material, True)


_bolt = {}
def bolt(at, axis, material, s=.024, h=.014, stud=.012, washer=True):
    """Hex nut with washer and stud end. `s` is across flats, `axis` the outward direction."""
    key = (material.name, round(s, 4), round(h, 4), round(stud, 4), washer)
    if key not in _bolt:
        r = s / math.sqrt(3); z0 = .003 if washer else 0
        nut = lathe('b', [(0, z0), (r, z0), (r, z0 + h * .8), (r * .84, z0 + h), (0, z0 + h)], material, 6)
        P = [nut]
        if washer: P.append(lathe('b', [(r * 1.28, 0), (r * 1.25, .003), (r * .7, .003)], material, 12))
        if stud: P.append(lathe('b', [(s * .3, z0 + h), (s * .3, z0 + h + stud * .8), (s * .22, z0 + h + stud), (0, z0 + h + stud)], material, 8))
        o = join(P, 'bolt_src'); _bolt[key] = o.data.copy(); bpy.data.objects.remove(o)
    o = link(bpy.data.objects.new('bolt', _bolt[key]))
    return aim(o, at, Vector(at) + Vector(axis))


def plate(name, a, b, w, t, material, up=(0, 0, 1), bev=.0015):
    """Flat bar from a to b, width w across, thickness t along `up`."""
    a, b = Vector(a), Vector(b); d = b - a; x = d.normalized(); z = (Vector(up) - x * x.dot(Vector(up))).normalized(); y = z.cross(x)
    o = box(name, (d.length, w, t), (0, 0, 0), material, bev, 1)
    o.matrix_world = Matrix.Translation((a + b) / 2) @ Matrix((x, y, z)).transposed().to_4x4()
    return o


def section(name, prof, a, b, material, up=(0, 0, 1), cuts=0):
    """Rolled steel section: closed (y, z) profile swept straight from a to b; `up` is where profile z points."""
    a, b = Vector(a), Vector(b); x = (b - a).normalized(); z = (Vector(up) - x * x.dot(Vector(up))).normalized(); y = z.cross(x); n = len(prof)
    v, f = [], []
    for k in range(cuts + 2):
        o = a.lerp(b, k / (cuts + 1)); v += [o + y * p + z * q for p, q in prof]
    for k in range(cuts + 1): f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((cuts + 1) * n, (cuts + 2) * n))]
    o = obj(name, v, f, material); recalc(o); return o


def isec(d, b, tw, tf, r=.008):
    """I-section profile (y across flanges, z along depth) with root fillets."""
    q = []
    for sy, sz, rev in ((1, 1, 0), (-1, 1, 1), (-1, -1, 0), (1, -1, 1)):
        p = [(b / 2, d / 2 - .0008), (b / 2, d / 2 - tf + .002), (b / 2 - .002, d / 2 - tf), (tw / 2 + r, d / 2 - tf), (tw / 2 + r * .3, d / 2 - tf - r * .3), (tw / 2, d / 2 - tf - r)]
        p = [(sy * y, sz * z) for y, z in p]; q += p[::-1] if not rev else p
    return q


def channel(d, b, tw, tf, r=.005):
    """C-section: web on y=0, flanges towards +y, depth along z."""
    return [(0, -d / 2), (b, -d / 2), (b, -d / 2 + tf * .8), (tw + r, -d / 2 + tf), (tw, -d / 2 + tf + r), (tw, d / 2 - tf - r), (tw + r, d / 2 - tf), (b, d / 2 - tf * .8), (b, d / 2), (0, d / 2)]


def angle(w, t):
    """Equal angle with its heel at the origin."""
    return [(0, 0), (w, 0), (w, t * .7), (w - t * .3, t), (t * 1.5, t), (t, t * 1.5), (t, w - t * .3), (t * .7, w), (0, w)]


def text(s, size, material, at, face=(-1, 0, 0), depth=.0015, font=None, align='CENTER', space=1.):
    """Raised lettering standing upright and read from the side `face` points to."""
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = size; c.extrude = depth / 2; c.align_x = align; c.align_y = 'CENTER'; c.resolution_u = 2; c.space_character = space
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    o = to_mesh(link(bpy.data.objects.new('txt', c))); o.data.materials.clear(); o.data.materials.append(material)
    z = Vector(face).normalized(); y = V(0, 0, 1); x = y.cross(z)
    o.matrix_world = Matrix.Translation(Vector(at) + z * depth / 2) @ Matrix((x, y, z)).transposed().to_4x4()
    return o


def insulator(a, b, porcelain, metal, sheds=9, rs=.085, rc=.036, seg=28, cap=.07):
    """Solid-core porcelain insulator with alternating sheds and cast end caps, from a to b."""
    L = (Vector(b) - Vector(a)).length; p = [(rc * .9, cap * .8), (rc, cap)]; pitch = (L - 2 * cap) / sheds
    for i in range(sheds):
        z = cap + i * pitch; r = rs if i % 2 == 0 else rs * .82
        p += [(rc, z + pitch * .18), (rc * 1.3, z + pitch * .27), (r * .97, z + pitch * .30), (r, z + pitch * .38), (r * .96, z + pitch * .47), (rc * 1.5, z + pitch * .74), (rc, z + pitch * .88)]
    p += [(rc, L - cap), (rc * .9, L - cap * .8)]
    o = [lathe('ins', p, porcelain, seg, a, b)]
    c = [(0, 0), (rc * .8, 0), (rc * .9, .004), (rc * .9, cap * .3), (rc * 1.32, cap * .5), (rc * 1.38, cap * .92), (rc * 1.25, cap), (rc * .9, cap)]
    o += [lathe('cap', c, metal, 20, a, b), lathe('cap', c, metal, 20, b, a)]
    return o


def setuv(objs, scale, jitter=False):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): _uv[o.name] = (scale, jitter)
    return objs


# ---------- parts ----------
def finish(objs, name, uv=1., deg=50, weighted=True):
    """Join, give metre UVs and clean shading. Returns the mesh."""
    objs = [o for o in objs if o]; ready = []
    for o in objs:
        s, j = _uv.get(o.name, (uv, False))
        if o.data.users > 1: o.data = o.data.copy()
        o = apply(o); uv_box(o, s)
        if j:
            d = Vector((random.random(), random.random()))
            for l in o.data.uv_layers['UVMap'].data: l.uv = Vector(l.uv) + d
        ready.append(o)
    o = join(ready, name); smooth_angle(o, deg)
    if weighted: mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=60); o = apply(o)
    return o


def part(name, objs, extra=(), ground=None, uv=1., weighted=True, deg=50):
    """Register a kit part. `extra` is a list of (node name, objs, pivot) child nodes. `ground` is the z of the soil for baking."""
    e = link(bpy.data.objects.new(name, None)); e.empty_display_size = .2
    ms = []
    if objs:
        m = finish(objs, f'{name}_m', uv, deg, weighted); m.parent = e; ms.append(m)
    for n, os_, piv in extra:
        c = finish(os_, f'{n}_m', uv, deg, weighted); h = link(bpy.data.objects.new(n, None)); h.location = piv; h.parent = e
        c.data.transform(Matrix.Translation(-Vector(piv))); c.parent = h; ms.append(c)
    PARTS[name] = (e, ms, ground)
    print(f'PART {name}: {tris(ms)} tris', flush=True)
    return e


def show(names=None):
    for n, (e, ms, g) in PARTS.items():
        for m in ms: m.hide_render = bool(names is not None and n not in names)


def bake(samples=48, lit=()):
    """Bake each part alone, standing on its own ground, so parts at the same origin do not shade one another."""
    g = box('ground', (60, 60, .02), (0, 0, 0), mat('ground_tmp', (.3, .27, .22), .95)); bpy.context.view_layer.update()
    for n, (e, ms, gz) in PARTS.items():
        show([n]); g.hide_render = gz is None; g.location.z = (gz or 0) - .01; bpy.context.view_layer.update()
        L = [o for o in bpy.context.scene.objects if o.type == 'LIGHT']
        bake_light(ms, samples, lamps=n in lit, smooth_iters=1)
        for l in L: l.hide_render = False
    bpy.data.objects.remove(g); show()


def sheet(name, names, eye, target, spread=None, ground=0., **kw):
    """Preview some parts with a ground plane, spread along X or Y so they do not overlap."""
    g = box('ground', (80, 80, .02), (0, 0, ground - .01), mat('ground_tmp', (.3, .27, .22), .95)); show(names)
    for n in names:
        if spread and n in spread: PARTS[n][0].location = spread[n]
    bpy.context.view_layer.update(); preview(name, eye, target, **{'samples': 12, **kw})
    for n in names: PARTS[n][0].location = (0, 0, 0)
    bpy.data.objects.remove(g); show()


def ship(id):
    runtime_colours(); export(id, [e for e, _, _ in PARTS.values()] + [o for e, ms, _ in PARTS.values() for o in e.children_recursive]); runtime_colours()
    p = f'{ROOT}/public/assets/{id}_anchors.json'; os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({'axes': 'glTF: +X along the track, +Y up, +Z right. Metres.', 'tris': {n: tris(ms) for n, (e, ms, g) in PARTS.items()}, 'anchors': ANCHORS}, open(p, 'w'), indent=1)
    import subprocess
    r = subprocess.run(['node', 'blender/assets/trackkit_lods.mjs', id], cwd=ROOT, capture_output=True, text=True); print('LODS', r.stdout[-400:], r.stderr[-600:], flush=True)


def anchor(partname, **pts):
    """Named points for runtime code, stored in glTF axes (x, y up, z right) from Blender (x, y left, z up)."""
    ANCHORS.setdefault(partname, {}).update({k: ([round(v[0], 4), round(v[2], 4), round(-v[1], 4)] if isinstance(v, tuple) else v) for k, v in pts.items()})


FAST = '--draft' in sys.argv   # no bake


def soft(file):
    """Run a kit script one top-level statement at a time, so a mistake in one part is reported and the other parts still ship."""
    import ast, traceback
    if os.environ.get('TK_SOFT'): return
    os.environ['TK_SOFT'] = '1'; g = {'__name__': '__main__', '__file__': file}
    body = []
    for st in ast.parse(open(file).read()).body:
        main = isinstance(st, ast.If) and '__name__' in ast.dump(st.test); body += st.body if main else [st]
    for st in body:
        try: exec(compile(ast.Module([st], []), file, 'exec'), g)
        except Exception:
            print(f'SOFTERR line {st.lineno}:', traceback.format_exc(limit=-3).replace(chr(10), ' | '), flush=True)
            for t in getattr(st, 'targets', []):
                for n in ast.walk(t):
                    if isinstance(n, ast.Name): g[n.id] = []
    sys.exit(0)
