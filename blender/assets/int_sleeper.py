"""int_sleeper: complete LHB non-AC sleeper interior (LSCN, 80 berths). Owner: int_sleeper agent.
Run: tools/slot.sh python3 blender/assets/int_sleeper.py [--fast] [--nobake]
All parts are written with numpy into a few builders, then turned into meshes. z in this file is metres ABOVE THE COACH FLOOR."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
from kit import *
from specs import LHB
from int_sleeper_atlas import make_atlas
import itertools
FAST = '--fast' in sys.argv; FL = LHB['floor_h']; W = 1.545; P = LHB['bay_pitch']; CEIL = LHB['ceiling_h']; HERO = (5, 6); PART_Y = -.40; AISLE = -.98
WW, WH, SILL = LHB['window_w'], LHB['window_h'], LHB['window_sill']; WZ = SILL + WH / 2; bx = lambda b: LHB['first_bay_x'] + (b - 1) * P
reset(7); rng = np.random.default_rng(7); ATLAS = f'{PREV}/int_sleeper_atlas.png'; os.makedirs(PREV, exist_ok=True); UVR = make_atlas(ATLAS)

# ------------------------------------------------------------------ materials
def M_(k, *a, **kw): MATS[k] = mat(k, *a, **kw); return k
MATS = {}
WALL = M_('T_laminate__wall', '#d8d1bd', .42); PART = M_('T_laminate__partition', '#c9c6b8', .4); DADO = M_('T_laminate__dado', '#8f9a9f', .45)
CEILM = M_('T_painted_metal__ceiling', '#dcdbd2', .5); FLOOR = M_('T_vinyl_floor__floor', '#8b8c8a', .55); REX = M_('T_rexine__berth', '#193672', .42); PIPE = M_('T_rexine__piping', '#5f7fb8', .4)
RAIL = M_('T_steel_brushed__rail', '#c4c6c8', .26, 1.); FRAME = M_('T_painted_metal__frame', '#7f8b94', .42); ALU = M_('T_aluminium__trim', '#c2c4c4', .38, 1.); RUB = M_('T_rubber__black', '#1c1c1d', .8)
WHT = M_('plastic_white', '#dcdad0', .35); DRK = M_('plastic_dark', '#26282b', .4); RED = M_('T_painted_metal__red', '#b3160f', .35)
LED = M_('EMIT_led', '#fff6e6', .4, emit=(1, .95, .86), emit_strength=5.); BLUE = M_('EMIT_nightlamp', '#3048ff', .3, emit=(.12, .22, 1), emit_strength=1.2)
GLS = M_('GLASS_window', '#cfe0dc', .05, alpha=.16); PET = M_('GLASS_pet', '#d6ecf4', .08, alpha=.25)
BAG = M_('T_fabric__bag_grey', '#3a4148', .85); BAG2 = M_('T_fabric__bag_maroon', '#6b2026', .85); BAG3 = M_('T_fabric__bag_olive', '#5b5c36', .85); CASE = M_('case_teal', '#1d5c60', .38); LEA = M_('leather_brown', '#5a3018', .5)
DEC = M_('DECAL_print', (1, 1, 1), .45)
nt = MATS[DEC].node_tree; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(ATLAS); nt.links.new(ti.outputs[0], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
for m in MATS.values(): m.use_backface_culling = True
MID = {k: i for i, k in enumerate(MATS)}; ML = list(MATS.values())

# ------------------------------------------------------------------ builder
class Build:
    def __init__(s): s.v = []; s.q = []; s.t = []; s.qm = []; s.tm = []; s.uv = []; s.d = []; s.n = 0
CUR = Build(); XF = [Matrix.Identity(4)]
class at:
    """with at(x, y, z, rot=(rx, ry, rz), sx=-1): nested placement; sx=-1 mirrors in x."""
    def __init__(s, x=0, y=0, z=0, rot=(0, 0, 0), sx=1, sy=1, m=None): s.m = m if m is not None else Matrix.Translation((x, y, z)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, 1, 1))
    def __enter__(s): XF.append(XF[-1] @ s.m)
    def __exit__(s, *a): XF.pop()
def add(v, q, t, m, uv=None, dirt=1.):
    v = np.asarray(v, np.float64).reshape(-1, 3); A = np.array(XF[-1]); w = v @ A[:3, :3].T + A[:3, 3]; q = np.asarray(q, np.int64).reshape(-1, 4); t = np.asarray(t, np.int64).reshape(-1, 3)
    if np.linalg.det(A[:3, :3]) < 0: q = q[:, ::-1]; t = t[:, ::-1]
    c = CUR; c.v.append(w); c.q.append(q + c.n); c.t.append(t + c.n); c.qm.append(np.full(len(q), MID[m])); c.tm.append(np.full(len(t), MID[m])); c.uv.append(np.full((len(v), 2), np.nan) if uv is None else np.asarray(uv)); c.d.append(np.full(len(v), dirt, float) if np.isscalar(dirt) else np.asarray(dirt)); c.n += len(v)

_topo = {}; LOW = [False]; FAR = [False]   # FAR: bays 1-3 and 8-10, at least 3.6 m from any seat view
# LOW: cheaper primitives for bays you never sit in
def topo(n):
    if n in _topo: return _topo[n]
    idx = {}; q = []
    def I(p): return idx.setdefault(p, len(idx))
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        for side in (0, n[ax] - 1):
            for i in range(n[a] - 1):
                for j in range(n[b] - 1):
                    f = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): p = [0] * 3; p[ax] = side; p[a] = i + di; p[b] = j + dj; f.append(I(tuple(p)))
                    q.append(f if side else f[::-1])
    _topo[n] = (np.array(list(idx)), np.array(q)); return _topo[n]
def rbox(size, c, m, r=.003, s=1, div=(1, 1, 1), rot=None, fn=None, dirt=1.):
    """Rounded box. s: corner segments (0 = sharp-ish chamfer). div: splits of the flat parts. fn(v): local deformation."""
    if LOW[0]:
        if s <= 2 and fn is None and max(div) <= 6 and len(CUR.v) >= 0: return cbox(size, c, m, max(r * .7, .001), rot, dv=max(1, max(div) // 2) if max(size) > .9 else 1)
        s = 1; div = tuple(max(1, math.ceil(k * .5)) for k in div)
    size = np.array(size, float); r = min(r, size.min() * .49); h = size / 2 - r; C = []; U = []; s_ = max(s, 1)
    for k in range(3):
        cs = [-h[k]] * (s_ + 1) + list(np.linspace(-h[k], h[k], div[k] + 1)[1:-1]) + [h[k]] * (s_ + 1); us = list(np.linspace(-1, 0, s_ + 1)) + [0] * (div[k] - 1) + list(np.linspace(0, 1, s_ + 1)); C.append(np.array(cs)); U.append(np.array(us))
    g, q = topo(tuple(len(x) for x in C)); cc = np.stack([C[k][g[:, k]] for k in range(3)], 1); u = np.stack([U[k][g[:, k]] for k in range(3)], 1); v = cc + r * u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    if fn is not None: v = fn(v)
    if rot is not None: v = v @ np.array(Euler(rot).to_matrix()).T
    add(v + np.array(c), q, [], m, dirt=dirt)
def cbox(size, c, m, r=.002, rot=None, dv=1):
    """Cheap 44-triangle chamfered box; dv > 1 splits it along its longest side so baked light has somewhere to live."""
    if dv > 1:
        a = int(np.argmax(size)); L = size[a] / dv
        for k in range(dv): z = list(size); z[a] = L; o = np.zeros(3); o[a] = (k + .5) * L - size[a] / 2; o = o if rot is None else np.array(Euler(rot).to_matrix()) @ o; cbox(z, np.array(c) + o, m, r * .5, rot)
        return
    h = np.array(size, float) / 2; r = min(r, h.min() * .95); v = []; ix = {}
    for sg in itertools.product((-1, 1), repeat=3):
        for ax in range(3): p = np.array(sg) * (h - r); p[ax] = sg[ax] * h[ax]; ix[(sg, ax)] = len(v); v.append(p)
    q = []; t = []
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        for sd in (-1, 1):
            f = []
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = [0] * 3; p[ax] = sd; p[a] = i; p[b] = j; f.append(ix[(tuple(p), ax)])
            q.append(f if sd > 0 else f[::-1])
        for i, j in itertools.product((-1, 1), repeat=2):
            p = [0] * 3; p[a] = i; p[b] = j; p[ax] = -1; lo = tuple(p); p[ax] = 1; hi = tuple(p); f = [ix[(lo, a)], ix[(hi, a)], ix[(hi, b)], ix[(lo, b)]]; q.append(f[::-1] if i * j > 0 else f)
    for sg in itertools.product((-1, 1), repeat=3): f = [ix[(sg, k)] for k in range(3)]; t.append(f if np.prod(sg) > 0 else f[::-1])
    v = np.array(v)
    if rot is not None: v = v @ np.array(Euler(rot).to_matrix()).T
    add(v + np.array(c), q, t, m)
def grid(P3, m, flip=False, uv=None, dirt=1.):
    """P3: (nu, nv, 3) array of points -> sheet."""
    nu, nv = P3.shape[:2]; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); a = (i * nv + j).ravel(); q = np.stack([a, a + nv, a + nv + 1, a + 1], 1); add(P3.reshape(-1, 3), q[:, ::-1] if flip else q, [], m, None if uv is None else uv.reshape(-1, 2), dirt)
def lathe(prof, c, m, seg=20, ax='Z', arc=None):
    """prof: [(r, z)] from bottom to top. Outside faces outward when z rises on the outer side."""
    if LOW[0]: seg = max(4, int(seg * .6))
    pr = np.array(prof, float); th = np.arange(seg) / seg * 2 * math.pi; n = len(pr); v = np.stack([np.outer(pr[:, 0], np.cos(th)), np.outer(pr[:, 0], np.sin(th)), np.repeat(pr[:, 1:2], seg, 1)], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); i = i.ravel(); j = j.ravel(); k = (j + 1) % seg; q = np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], 1)
    v = {'Z': v, 'X': v[:, [2, 0, 1]], 'Y': v[:, [1, 2, 0]]}[ax]; add(v + np.array(c), q, [], m)
def cylp(r, h, b=.001, r2=None): r2 = r if r2 is None else r2; return [(1e-5, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r2, h / 2 - b), (r2 - b, h / 2), (1e-5, h / 2)]
def cyl_(c, r, h, m, seg=16, ax='Z', b=.001, r2=None): lathe(cylp(r, h, b, r2), c, m, seg, ax)
def fillet(pts, r, n=5, closed=False):
    pts = [np.array(p, float) for p in pts]; out = []; N = len(pts)
    for i, p in enumerate(pts):
        if not closed and i in (0, N - 1): out.append(p); continue
        a = pts[i - 1] - p; b = pts[(i + 1) % N] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb; cs = np.clip(a @ b, -1, 1)
        if cs < -.999: out.append(p); continue
        ang = math.acos(cs); t = min(r / math.tan(ang / 2), la * .49, lb * .49); rr = t * math.tan(ang / 2); bis = (a + b) / np.linalg.norm(a + b); cn = p + bis * rr / math.sin(ang / 2); s0 = p + a * t - cn; s1 = p + b * t - cn; tot = math.pi - ang
        for k in range(n + 1): f = k / n; out.append(cn + (s0 * math.sin((1 - f) * tot) + s1 * math.sin(f * tot)) / math.sin(tot))
    return out
def tubep(pts, r, m, seg=8, closed=False, cap=True):
    if LOW[0]: seg = min(seg, 5 if np.max(r) > .011 else 4 if np.max(r) > .005 else 3)
    p = np.array(pts, float); n = len(p); T = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); N = np.cross(up, T[0]); N /= np.linalg.norm(N); V = []; th = np.arange(seg) / seg * 2 * math.pi; r = np.broadcast_to(r, n)
    for i in range(n): N = N - T[i] * (N @ T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N); V.append(p[i] + r[i] * (np.outer(np.cos(th), N) + np.outer(np.sin(th), B)))
    V = np.concatenate(V); q = []; m_ = n if closed else n - 1; i, j = np.meshgrid(np.arange(m_), np.arange(seg), indexing='ij'); i = i.ravel(); j = j.ravel(); k = (j + 1) % seg; i2 = (i + 1) % n; q = np.stack([i * seg + j, i * seg + k, i2 * seg + k, i2 * seg + j], 1); t = []
    if not closed and cap: t = [(0, k + 1, k) for k in range(1, seg - 1)] + [((n - 1) * seg, (n - 1) * seg + k, (n - 1) * seg + k + 1) for k in range(1, seg - 1)]
    add(V, q, t, m)
def rrect(w, h, r, n=6):
    """Rounded rectangle, counter-clockwise, (N, 2) plus outward normals."""
    o = []; nn = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); o.append((cx + r * math.cos(a), cy + r * math.sin(a))); nn.append((math.cos(a), math.sin(a)))
    return np.array(o), np.array(nn)
def ringframe(w, h, r, sect, m, n=6, y=0., sgn=1, edge=1):
    """Sweep a profile round a rounded rectangle in the local XZ plane. sect: [(outward, depth)], depth along -sgn*Y (into the room for a wall at +Y)."""
    p, nn = rrect(w, h, r, n); p, nn = dens(p, nn, .16); N = len(p); S = len(sect); V = np.zeros((N, S, 3))
    for j, (o, d) in enumerate(sect): V[:, j, 0] = p[:, 0] + nn[:, 0] * o; V[:, j, 2] = p[:, 1] + nn[:, 1] * o; V[:, j, 1] = y - sgn * d
    i, j = np.meshgrid(np.arange(N), np.arange(S if edge == 2 else S - 1), indexing='ij'); i = i.ravel(); j = j.ravel(); a = (i + 1) % N; b = (j + 1) % S; q = np.stack([i * S + j, a * S + j, a * S + b, i * S + b], 1); add(V, q[:, ::-1] if sgn > 0 else q, [], m)
def dens(p, nn, mx):
    if LOW[0]: mx = max(mx * 2.2, .30)
    P_, Q = [], []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; k = max(1, int(np.ceil(np.linalg.norm(b - a) / mx)))
        for t in range(k): P_.append(a + (b - a) * t / k); Q.append(nn[i])
    return np.array(P_), np.array(Q)
def holed(x0, x1, z0, z1, w, h, r, cz, m, y, sgn, rings=(0, .15, .45, 1), cx=0.):
    """Wall panel in the XZ plane at y with a rounded window opening. sgn=+1: wall at +Y seen from inside."""
    p, nn = rrect(w, h, r, 5); p, _ = dens(p, nn, .12); p = p + np.array([cx, cz]); c = np.array([cx, cz]); out = []
    for a in p:
        d = (a - c) / np.array([w / 2, h / 2]); e = np.array([(x1 - cx) if d[0] > 0 else (cx - x0), (z1 - cz) if d[1] > 0 else (cz - z0)]); k = 1 / max(abs(d[0]), abs(d[1])); out.append(c + d * k * e)
    out = np.array(out)
    for X, Z in itertools.product((x0, x1), (z0, z1)): out[np.argmin(((out - (X, Z)) ** 2).sum(1))] = (X, Z)
    N = len(p); V = np.stack([np.stack([p[:, 0] + (out[:, 0] - p[:, 0]) * t, np.full(N, y), p[:, 1] + (out[:, 1] - p[:, 1]) * t], 1) for t in rings]); V = np.concatenate([V, V[:, :1]], 1); grid(V, m, flip=sgn < 0)
def flat(o, u, v, nu, nv, m, dirt=1.):
    """Subdivided rectangle from corner o along u and v; faces u x v."""
    o, u, v = (np.array(k, float) for k in (o, u, v)); a = np.linspace(0, 1, nu + 1)[:, None, None]; b = np.linspace(0, 1, nv + 1)[None, :, None]; grid(o + a * u + b * v, m, dirt=dirt)
def decal(k, c, w, h, n, up=(0, 0, 1), plate=.0015, pm=None):
    """Printed plate. Never mirrored, even inside a mirrored placement."""
    A = XF[-1]; c = A @ Vector(c); n = (A.to_3x3() @ Vector(n)).normalized(); up = (A.to_3x3() @ Vector(up)).normalized(); r = up.cross(n); XF.append(Matrix.Identity(4))
    R = Matrix((r, up, n)).transposed().to_4x4(); R.translation = c
    with at(m=R):
        if plate: cbox((w + .004, h + .004, plate * 2), (0, 0, 0), pm or ALU, .001)
        u0, v0, u1, v1 = UVR[k]; z = plate + .0006; add([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [(0, 1, 2, 3)], [], DEC, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    XF.pop()
def screw(c, n, r=.0045, m=None, seg=6):
    """Dome screw head; n is the axis it faces."""
    if LOW[0]: return
    R = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); R.translation = Vector(c)
    with at(m=R): lathe([(r, 0), (r * .8, r * .45), (1e-5, r * .6)], (0, 0, 0), m or RAIL, seg)
def chainp(p0, p1, m, L=.022, w=.0062, r=.0019, a=6, b=4):
    if FAR[0]: return tubep([p0, p1], .0032, m, 3, cap=False)
    p0, p1 = Vector(p0), Vector(p1); D = p1 - p0; n = max(2, int(D.length / (L * .74))); R0 = D.to_track_quat('Z', 'Y').to_matrix().to_4x4(); st = [(w * math.cos(t), max(-1, min(1, 1.6 * math.sin(t))) * (L / 2 - r) * (.92 + .08 * abs(math.sin(t)))) for t in [k / a * 2 * math.pi + .26 for k in range(a)]]
    for i in range(n):
        R = R0.copy(); R.translation = p0 + D * ((i + .5) / n)
        with at(m=R @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, 'Z')): tubep([(x, 0, z) for x, z in st], r, m, b, closed=True)
def noise(x, y, z=0, s=1.):
    x, y, z = x * s, y * s, z * s; return (np.sin(x * 1.7 + 1.3 * np.sin(y * 2.1 + z)) + np.sin(y * 1.9 + 1.7 * np.sin(x * 1.3 - z * 1.1) + 2) + np.sin((x + y) * 2.9 + 1.1 * np.sin(z * 2.3 + x) + 4) * .6) / 2.6

# ------------------------------------------------------------------ furniture parts
def cushion(sx, sy, c, t=.07, seams=(), hero=False, wear=1., seed=0, ax='z'):
    """Rexine pad lying flat, long side along y: crowned, sagging, with seams, puckers and sewn piping."""
    dv = (6, 21, 1) if hero else (6, 9, 1); h = t / 2
    def fn(v):
        x, y, z = v.T; e = np.clip(1 - (2 * x / sx) ** 4, 0, 1) * np.clip(1 - (2 * y / sy) ** 8, 0, 1); top = np.clip(z / h, 0, 1); dz = .010 * e * top - .009 * wear * top * np.exp(-((x + .04) / (sx * .3)) ** 2) * np.exp(-((y - .25 * sy) / .24) ** 2)
        dz += .0028 * wear * top * noise(x * 3 + seed, y * 9 + seed * 2, 0, 3.2) + (.0016 * top * noise(x * 14 + seed, y * 26, 0, 2.) if hero else 0)
        for s in seams: g = np.exp(-((y - s) / .011) ** 2); dz -= .007 * g * top; dz += .0022 * top * np.exp(-((y - s) / .06) ** 2) * np.sin(x * 105 + seed) * (1 - g) * hero
        z = z + dz; bulge = .004 * np.cos(np.clip(v[:, 2] / h, -1, 1) * 1.5); return np.stack([x + np.sign(x) * bulge * (abs(x) > sx * .45), y + np.sign(y) * bulge * (abs(y) > sy * .47), z], 1)
    if seams and hero:
        rbox((sx, sy, t), c, REX, .018, 2, dv, fn=fn)
    else: rbox((sx, sy, t), c, REX, .018, 1, dv, fn=fn)
    p, nn = rrect(sx - .006, sy - .006, .022, 4 if hero else 2); p, nn = dens(p, nn, (.15 if hero else .7))
    for zz in (h - .011,): tubep([(c[0] + a, c[1] + b, c[2] + zz + (.0007 * math.sin(b * 60) if hero else 0)) for a, b in p + nn * .0012], 0.0036, PIPE, 5 if hero else 3, closed=True)
    if hero:   # stitching beside the piping and across the seams
        for s in seams:
            for k in range(int(sx / .012) - 3): x = -sx / 2 + .024 + k * .012; zz = c[2] + h + .0085 * (1 - (2 * x / sx) ** 4) - .0012; xx = c[0] + x; yy = c[1] + s + .012; add([(xx, yy, zz), (xx + .008, yy, zz), (xx + .008, yy + .0018, zz), (xx, yy + .0018, zz)], [(0, 1, 2, 3)], [], PIPE)
def angle_frame(sx, sy, c, m=None, hgt=.045):
    m = m or FRAME; t = .004; x, y, z = c
    if FAR[0]: return cbox((sx, sy, hgt), c, m, .003)
    for s in (-1, 1): rbox((.028, sy, hgt), (x + s * (sx / 2 - .014), y, z), m, .004, 1, (1, 4, 1)); rbox((sx - .05, .028, hgt), (x, y + s * (sy / 2 - .014), z), m, .004, 1, (2, 1, 1))
def slab(sx, sy, hero, seed, seams, t=.062):
    """Swinging or fixed berth. Local origin at the hinge line, slab along +x, top is the cushion."""
    angle_frame(sx, sy, (sx / 2, 0, .0225)); rbox((sx - .05, sy - .05, .004), (sx / 2, 0, -.001 if FAR[0] else .008), CEILM, .001, 1, (3, 8, 1))
    for k in range(4 if hero else 0 if FAR[0] else 3): y = -sy / 2 + sy * (k + .5) / (4 if hero else 3); rbox((sx - .06, .034, .012), (sx / 2, y, .002), FRAME, .004, 1)
    if hero:
        for y in np.linspace(-sy / 2 + .05, sy / 2 - .05, 9):
            for x in (.014, sx - .014): screw((x, y, 0), (0, 0, -1), .005)
    cushion(sx - .012, sy - .012, (sx / 2, 0, .045 + t / 2), t, seams, hero, .6, seed)
def bracket(c, m=None): rbox((.004, .05, .11), c, m or RAIL, .0015, 1)
def flange(c, m=None, seg=16, r=.034): lathe([(r, 0), (r, .004), (r - .003, .006), (.021, .008), (.0205, .02)], c, m or RAIL, seg)

def main_berths(b, side, hero, deployed):
    """Three berths against one partition; built for side a, mirrored for b. Local x: 0 = bay centre, partition at -0.9."""
    sd = b * 3 + (side == 'b'); ys, y0 = 1.86, .565; seams = (-.31, .31) if hero else ()
    # lower berth: cushion, frame, legs, stretcher, luggage rings
    cushion(.575, ys, (-.590, y0, .437), .072, seams, hero, 1.3, sd); angle_frame(.565, ys - .01, (-.590, y0, .378), hgt=.046); rbox((.50, ys - .06, .004), (-.590, y0, .395), CEILM, .001, 1, (2, 6, 1))
    for y in ((-.30, y0, 1.42) if hero else (-.30, 1.42)):
        rbox((.032, .032, .355), (-.325, y, .178), FRAME, .005, 1, (1, 1, 3)); rbox((.07, .07, .005), (-.325, y, .003), FRAME, .0015, 1); rbox((.50, .022, .034), (-.59, y, .345), FRAME, .003, 1)
        if hero:
            for dx, dy in ((.024, .024), (-.024, -.024)): screw((-.325 + dx, y + dy, .0055), (0, 0, 1), .006)
    tubep([(-.325, -.30, .12), (-.325, 1.42, .12)], .009, RAIL, 6)
    for y in (.15, .98): tubep([(-.306 + .018 * math.cos(t), y, .335 + .02 * math.sin(t)) for t in np.linspace(0, 6.28, 9 if hero else 6)[:-1]], .003, RAIL, 5 if hero else 4, closed=True)
    # upper berth, brackets and guard rail
    with at(-.878, y0, 1.572): slab(.565, 1.84, hero, sd + 9, seams)
    for y in (-.25, 1.38): rbox((.42, .022, .028), (-.665, y, 1.556), RAIL, .004, 1); rbox((.018, .03, .10), (-.875, y, 1.52), RAIL, .003, 1); 
    tubep(fillet([(-.33, -.02, 1.60), (-.33, -.02, 1.775), (-.33, .62, 1.775), (-.33, .62, 1.60)], .04, 5 if hero else 3), .0095, RAIL, 8 if hero else 6)
    # chains with hooks
    for y in (-.20, 1.33):
        z1 = 1.585; zz = 1.075; 
        chainp((-.322, y, z1), (-.322, y, zz + .035), RAIL, a=7 if hero else 5, b=4 if hero else 3, L=.022 if hero else .05, r=.0019 if hero else .0022, w=.0062 if hero else .008)
        tubep([(-.322, y, zz + .036), (-.322, y, zz + .012), (-.316, y, zz), (-.306, y, zz), (-.302, y, zz + .010)], .0028, RAIL, 5); rbox((.012, .03, .03), (-.316, y, 1.592), RAIL, .003, 1)
    # ladder on the aisle end
    lx, ly = -.60, -.415; tubep(fillet([(lx, ly, .36), (lx, ly, 1.86), (-.885, ly, 1.86)], .06, 6 if hero else 3), .0125, RAIL, 10 if hero else 6)
    for z in (.66, .92, 1.18, 1.44): rbox((.27, .03, .012), (-.742, ly, z), RAIL, .005, 1); [rbox((.22, .0025, .003), (-.742, ly + d, z + .007), RUB, .001, 1) for d in ((-.007, 0, .007) if hero else ())]
    for z in (.385, 1.60): cbox((.05, .03, .05), (lx + .004, ly + .012, z), RAIL, .003)
    # middle berth: hinge brackets always, slab folded as a backrest or up
    for y in (-.22, .56, 1.34): rbox((.022, .05, .06), (-.878, y, 1.035), RAIL, .003, 1); cyl_((-.866, y, 1.05), .010, .075, RAIL, 10 if hero else 6, 'Y')
    def mid():
        slab(.545, 1.80, hero, sd + 4, seams)
        for y in (-.77, .77): cyl_((.552, y, .02), .006, .022, RAIL, 8, 'X'); cyl_((.566, y, .02), .010, .005, RAIL, 8, 'X')
    return mid

FOLD = math.radians(84)
def partition(xb, hero, end=0):
    """Laminated bulkhead between bays with trims, ventilation slats above and the pole on the aisle."""
    y0, y1 = PART_Y + .03, W; zt = 1.98
    for s in (-1, 1): flat((xb + s * .013, y0 if s > 0 else y1, .06), (0, (y1 - y0) * s, 0), (0, 0, zt - .06), 13, 12, PART)
    # edges
    rbox((.034, y1 - y0, .06), (xb, (y0 + y1) / 2, .03), DADO, .003, 1, (1, 6, 1)); rbox((.032, y1 - y0, .022), (xb, (y0 + y1) / 2, zt), ALU, .004, 1, (1, 6, 1)); rbox((.032, .018, zt), (xb, y0, zt / 2), ALU, .004, 1, (1, 1, 6))
    for s in (-1, 1):   # cover strips and screws
        for z in (.52, 1.515): cbox((.003, y1 - y0 - .03, .026), (xb + s * .0143, (y0 + y1) / 2, z), ALU, .001); [screw((xb + s * .0158, y, z), (s, 0, 0), .0045 if hero else .005, seg=6 if hero else 4) for y in np.linspace(y0 + .06, y1 - .08, 9 if hero else 5)]
    # slats to the ceiling
    n = 9 if hero else 6
    for k in range(n): z = 2.02 + (k + .5) * .27 / n; yy = 1.50 - max(0, z - 2.02) * 1.35; cbox((.004, yy - y0, .017), (xb, (y0 + yy) / 2, z), ALU, .001, (0, .6, 0))
    for y in (y0 + .02, .4, 1.1): cbox((.022, .016, .33), (xb, y, 2.15), ALU, .002)
    tubep([(xb, -.415, .0), (xb, -.415, CEIL)], .019, RAIL, 14 if hero else 8); flange((xb, -.415, 0), seg=16 if hero else 8)
    with at(xb, -.415, CEIL, (math.pi, 0, 0)): flange((0, 0, 0), seg=16 if hero else 8)
    for z in (.30, 1.0, 1.75): cbox((.03, .04, .03), (xb, -.392, z), RAIL, .003)
def side_partition(xb, hero):
    y0, y1 = -W, AISLE - .02; zt = 1.98
    for s in (-1, 1): flat((xb + s * .013, y0 if s > 0 else y1, .06), (0, (y1 - y0) * s, 0), (0, 0, zt - .06), 5, 12, PART)
    rbox((.034, y1 - y0, .06), (xb, (y0 + y1) / 2, .03), DADO, .003); rbox((.032, y1 - y0, .022), (xb, (y0 + y1) / 2, zt), ALU, .004); rbox((.032, .018, zt), (xb, y1, zt / 2), ALU, .004, 1, (1, 1, 6))
    tubep([(xb, AISLE, 0), (xb, AISLE, CEIL)], .019, RAIL, 14 if hero else 8); flange((xb, AISLE, 0), seg=16 if hero else 8)
    with at(xb, AISLE, CEIL, (math.pi, 0, 0)): flange((0, 0, 0), seg=16 if hero else 8)
    for s in (-1, 1):
        for z in (1.30,): cbox((.003, y1 - y0 - .03, .026), (xb + s * .0143, (y0 + y1) / 2, z), ALU, .001); [screw((xb + s * .0158, y, z), (s, 0, 0), .0045, seg=6 if hero else 4) for y in np.linspace(y0 + .06, y1 - .05, 4)]
    # climbing steps on the pole
    for z in (.62, .95, 1.22): rbox((.19, .034, .012), (xb, AISLE - .004, z), RAIL, .005, 1, (3, 1, 1))
def side_berths(b, hero):
    yc = (AISLE - .02 - W) / 2 - .004; sy = .50
    for s in (-1, 1):
        with at(sx=s):
            with at(-.585, yc, .437, (0, 0, math.pi / 2)): cushion(sy, .54, (0, 0, 0), .072, (), hero, 1.2, b + 20 + s)
            angle_frame(.54, sy - .01, (-.585, yc, .378), hgt=.046); rbox((.48, sy - .06, .004), (-.585, yc, .395), CEILM, .001)
            for y in (yc - .20, yc + .20): rbox((.028, .028, .355), (-.345, y, .178), FRAME, .005, 1, (1, 1, 2)); rbox((.06, .06, .005), (-.345, y, .003), FRAME, .0015)
            tubep([(-.345, yc - .2, .13), (-.345, yc + .2, .13)], .008, RAIL, 6)
            # backrest pad, leaning
            with at(-.868, yc, .50, (0, math.radians(84) - math.pi, 0)): pass
            with at(-.80, yc, .80, (0, math.radians(97 - 14), 0)): cushion(.52, sy - .02, (0, 0, .005), .055, (), hero, .5, b + 31 + s); rbox((.50, sy - .04, .012), (0, 0, -.028), FRAME, .003, 1, (3, 2, 1))
            for y in (yc - .19, yc + .19): cbox((.05, .024, .03), (-.862, y, 1.02), RAIL, .003); cyl_((-.848, y, .545), .009, .03, RAIL, 8, 'X')
    # side upper berth along x
    with at(0, yc + .262, 1.362, (0, 0, -math.pi / 2)): slab(.525, 1.755, hero, b + 40, (-.29, .29) if hero else ())
    for x in (-.55, .55): tubep(fillet([(x, -W + .004, 1.17), (x, -W + .05, 1.17), (x, AISLE - .06, 1.345)], .03, 4), .010, RAIL, 8 if hero else 5); rbox((.05, .006, .07), (x, -W + .003, 1.17), RAIL, .002)
    tubep(fillet([(-.42, AISLE - .035, 1.38), (-.42, AISLE - .035, 1.565), (.42, AISLE - .035, 1.565), (.42, AISLE - .035, 1.38)], .04, 5 if hero else 3), .0095, RAIL, 8 if hero else 6)

LINING = [(0, -.054), (0, -.030), (0, -.004), (0, .006), (.003, .009), (.030, .009), (.034, .006), (.034, 0)]
def window(b, sg, hero):
    """Everything fixed round one opening: frame, runners, sill ledge, bars, the dark pocket the shutters slide into."""
    with at(0, 0, WZ):
        ringframe(WW, WH, .055, LINING, ALU, 6 if hero else 3, sg * W, sg); ringframe(WW - .001, WH - .001, .054, [(.03, -.052), (-.014, -.052), (-.014, -.0555), (.03, -.0555)], FRAME, 6 if hero else 3, sg * W, sg)
        for x in (-WW / 2 + .008, WW / 2 - .008):   # runners
            for d in (.009, .027, .044): cbox((.016, .003, WH - .06), (x, sg * (W + d), 0), ALU, .001)
        p, nn = rrect(WW + .036, WH + .036, .07, 3); pp, _ = dens(p, nn, .30); 
        for a in pp[:: 1 if hero else 2]: screw((a[0], sg * (W - .009), a[1]), (0, -sg, 0), .0045, seg=6 if hero else 4)
        for k in range(6): z = -WH / 2 + WH * (k + 1) / 7; tubep([(-WW / 2 - .01, sg * (W + .062), z), (0, sg * (W + .062), z), (WW / 2 + .01, sg * (W + .062), z)], .0065, RAIL, 10 if hero else 6)
        flat((-WW / 2 - .03, sg * (W + .058), WH / 2 - .01) if sg > 0 else (WW / 2 + .03, sg * (W + .058), WH / 2 - .01), (sg * (WW + .06), 0, 0), (0, 0, .74), 4, 3, DRK)
        rbox((WW - .05, .05, .010), (0, sg * (W + .026), -WH / 2 + .003), ALU, .003, 1, (8, 1, 1)); 
def glass_shutter(sg, hero=True):
    """Closed pose, centred on the opening."""
    y = sg * (W + .018); w, h = WW - .034, WH - .014
    for z in (-h / 2 + .018, h / 2 - .018): rbox((w, .013, .036), (0, y, z), ALU, .003, 1, (6, 1, 1))
    for x in (-w / 2 + .015, w / 2 - .015): rbox((.03, .013, h - .06), (x, y, 0), ALU, .003, 1, (1, 1, 4))
    p, nn = rrect(w - .058, h - .070, .012, 3); tubep([(a, y - sg * .0045, c) for a, c in dens(p, nn, .3)[0]], .003, RUB, 5, closed=True); rbox((w - .056, .004, h - .068), (0, y, 0), GLS, .001)
    for x in (-.30, .30): latch(x, y - sg * .007, -h / 2 + .018, sg)
def latch(x, y, z, sg):
    rbox((.075, .004, .024), (x, y - sg * .001, z), RAIL, .001); rbox((.05, .012, .010), (x, y - sg * .009, z + .002), RAIL, .004); [screw((x + d, y - sg * .003, z), (0, -sg, 0), .003) for d in (-.031, .031)]
def metal_shutter(sg, hero=True):
    y = sg * (W + .036); w, h = WW - .034, WH - .014
    for z in (-h / 2 + .018, h / 2 - .018): rbox((w, .013, .036), (0, y, z), ALU, .003, 1, (6, 1, 1))
    for x in (-w / 2 + .015, 0, w / 2 - .015): rbox((.03, .013, h - .06), (x, y, 0), ALU, .003, 1, (1, 1, 4))
    n = 17 if hero else 10
    for k in range(n): z = -h / 2 + .036 + (h - .072) * (k + .5) / n; [cbox((w / 2 - .036, .0025, (h - .072) / n * 1.18), (s * (w / 4 - .001), y, z), ALU, .001, (sg * -.55, 0, 0)) for s in (-1, 1)]
    for x in (-.30, .30): latch(x, y - sg * .007, -h / 2 + .018, sg)
def table(sg, w=.40, d=.30, hero=True):
    """Fold-down snack table. Origin on the hinge at the wall, open pose, reaching into the room (-sg*Y)."""
    f = -sg; rbox((w, d, .016), (0, f * (d / 2 + .012), .006), PART, .007, 2 if hero else 1, (5, 4, 1)); 
    p, nn = rrect(w - .004, d - .004, .010, 3); tubep([(a, f * (d / 2 + .012) + c, .006) for a, c in dens(p, nn, .2)[0]], .0085, ALU, 6, closed=True)
    cyl_((0, f * .004, 0), .006, w - .04, RAIL, 10, 'X')
    if FAR[0]: return
    for x in (-w / 2 + .05, w / 2 - .05): rbox((.026, d - .10, .010), (x, f * (d / 2), -.007), RAIL, .003); tubep([(x, f * .20, -.010), (x, f * .012, -.125)], .005, RAIL, 6)
    # bottle ring
    cx, cy = w / 2 + .052, f * .085
    for z in (.004, -.075): tubep([(cx + .042 * math.cos(t), cy + .042 * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 18 if hero else 10, False)], .003, RAIL, 6 if hero else 4, closed=True)
    for t in np.linspace(0, 2 * math.pi, 6, False): tubep([(cx + .042 * math.cos(t), cy + .042 * math.sin(t), .004), (cx + .042 * math.cos(t), cy + .042 * math.sin(t), -.078), (cx, cy, -.092)], .0022, RAIL, 4)
def sockets(c, sg, hero):
    """Charging panel on the side wall with two universal sockets, USB pair and a phone shelf."""
    x, y, z = c; f = -sg
    with at(x, y, z):
        rbox((.17, .010, .095), (0, f * .005, 0), WHT, .004, 2 if hero else 1); [screw((dx, f * .010, dz), (0, f, 0), .003) for dx in (-.076, .076) for dz in (-.038, .038)]
        for dx in (-.042, .030):
            rbox((.056, .004, .052), (dx, f * .0115, .004), WHT, .003)
            if hero: [cyl_((dx + a, f * .0137, .004 + c_), r, .0015, DRK, 10, 'Y') for a, c_, r in ((-.010, -.006, .0036), (.010, -.006, .0036), (0, .013, .0044))]
        for dz in (-.008, .016): cbox((.006, .002, .013), (.069, f * .0112, dz), DRK, .0004)
        cyl_((.069, f * .0112, .034), .0025, .002, LED, 6, 'Y')
        decal('charge', (0, f * .001, .064), .085, .030, (0, f, 0), plate=.0008)
        rbox((.17, .062, .003), (0, f * .033, -.105), RAIL, .001); tubep(fillet([(-.082, f * .003, -.082), (-.082, f * .062, -.082), (.082, f * .062, -.082), (.082, f * .003, -.082)], .012, 4), .0028, RAIL, 6)
        for dx in (-.082, .082): cbox((.003, .06, .024), (dx, f * .032, -.094), RAIL, .001)
def hooks(c, sg, n=2):
    x, y, z = c; f = -sg
    if FAR[0]: return cbox((.10, .03, .03), (x, y + f * .015, z), RAIL, .008)
    with at(x, y, z):
        rbox((.055 * n, .005, .028), (0, f * .0025, 0), RAIL, .002)
        for k in range(n):
            dx = (k - (n - 1) / 2) * .055; tubep([(dx, f * .004, .006), (dx, f * .03, .010), (dx, f * .046, .026)], .0038, RAIL, 6); tubep([(dx, f * .004, -.004), (dx, f * .022, -.018), (dx, f * .036, -.012), (dx, f * .038, .002)], .0034, RAIL, 6); cyl_((dx, f * .047, .028), .006, .008, RAIL, 8, 'Y')
def alarm_fixed(hero):
    """Alarm box above the main window; the handle is a separate node in the hero bays."""
    with at(0, W, 1.80):
        rbox((.20, .045, .105), (0, -.022, 0), RED, .006, 2 if hero else 1); rbox((.17, .004, .062), (0, -.046, .008), DRK, .002); [screw((dx, -.045, dz), (0, -1, 0), .004) for dx in (-.088, .088) for dz in (-.04, .04)]
        decal('alarm', (0, -.003, -.112), .20, .10, (0, -1, 0))
        rbox((.36, .018, .018), (-.28, -.012, 0), ALU, .003); rbox((.36, .018, .018), (.28, -.012, 0), ALU, .003)
def alarm_handle(hero):
    for x in (-.045, .045): chainp((x, W - .058, 1.812), (x, W - .058, 1.772), RAIL, L=.016, w=.005, r=.0016, a=6 if hero else 5, b=4)
    tubep(fillet([(-.06, W - .058, 1.768), (-.045, W - .058, 1.772), (.045, W - .058, 1.772), (.06, W - .058, 1.768)], .01, 2), .0085, RED, 10 if hero else 6)
def fan_fixed(hero):
    """Hangs from local origin on the ceiling, spin centre at z = -0.165."""
    lathe([(1e-5, 0), (.055, 0), (.055, -.006), (.050, -.014), (.018, -.022), (.013, -.03), (.013, -.075), (1e-5, -.075)][::-1], (0, 0, 0), CEILM, 20 if hero else 10)
    n = 20 if hero else 12; lathe([(1e-5, -.060), (.045, -.063), (.058, -.074), (.062, -.095), (.062, -.118), (.055, -.132), (.024, -.138), (1e-5, -.138)][::-1], (0, 0, 0), FRAME, n)
    if hero: [cbox((.006, .003, .030), (.0625 * math.cos(a), .0625 * math.sin(a), -.106), DRK, .0005, (0, 0, a + math.pi / 2)) for a in np.linspace(0, 2 * math.pi, 14, False)]
    zc = -.165; R = .205; wires = 36 if hero else 13; sg = 4 if hero else 3
    def cage(r): q = min(1, r / R); return .052 * (1 - q ** 2.6)
    rs = (.052, .11, .165, R) if hero else (.052, .13, R)
    for sgn in (1, -1):
        for r in rs[1 if sgn > 0 else 0:-1]: tubep([(r * math.cos(t), r * math.sin(t), zc + sgn * cage(r)) for t in np.linspace(0, 2 * math.pi, 30 if hero else 14, False)], .0016 if hero else .002, RAIL, 4 if hero else 3, closed=True)
        for k in range(wires):
            t = 2 * math.pi * (k + .5 * (sgn > 0)) / wires; rr = np.array([.05, .10, .15, .18, .198, R]) if hero else np.array([.05, .13, .185, R]); tubep([(r * math.cos(t + .5 * (r / R - .5) * sgn), r * math.sin(t + .5 * (r / R - .5) * sgn), zc + sgn * cage(r)) for r in rr], .0013 if hero else .0018, RAIL, 3, cap=False)
    tubep([(R * math.cos(t), R * math.sin(t), zc) for t in np.linspace(0, 2 * math.pi, 48 if hero else 20, False)], .0042, RAIL, 6 if hero else 4, closed=True)
    lathe([(1e-5, -.058), (.040, -.057), (.050, -.053), (.052, -.048), (.050, -.046)], (0, 0, zc), CEILM, 24 if hero else 10)
def fan_blades(hero, spin=0.):
    """Three pressed-metal blades about local Z, origin on the spin axis."""
    lathe([(1e-5, -.026), (.022, -.025), (.032, -.016), (.034, .014), (.020, .026), (1e-5, .026)], (0, 0, 0), FRAME, 20 if hero else 10); nr, nw = (10, 8) if hero else (5, 3)
    for k in range(3):
        with at(rot=(0, 0, spin + k * 2 * math.pi / 3)):
            u = np.linspace(0, 1, nr)[:, None]; w = np.linspace(-1, 1, nw)[None, :]; r = .028 + .155 * u; hw = (.020 + .052 * np.sin(np.clip(u * 1.25, 0, 1) * math.pi / 2)) * np.sqrt(np.clip(1 - np.clip((u - .72) / .285, 0, 1) ** 2.4, .02, 1)); pitch = .62 - .28 * u; off = .012 * u
            y = hw * w + off; z = -np.sin(pitch) * hw * w - .010 * (1 - w ** 2) * u; T = np.stack([np.broadcast_to(r, y.shape), y * np.cos(pitch * .8), z], 2); lo = T.copy(); lo[..., 2] -= .0016; grid(T, CEILM); grid(lo, CEILM, flip=True)
            cbox((.05, .024, .004), (.045, 0, -.001), FRAME, .001, (.6, 0, 0))
def tube_light(hero, L=.60):
    """Twin LED tube fitting under the ceiling, long side along x. Origin on the ceiling."""
    rbox((L + .06, .15, .022), (0, 0, -.011), CEILM, .006, 2 if hero else 1, (6, 2, 1)); rbox((L + .02, .02, .016), (0, 0, -.028), CEILM, .006, 1, (3, 1, 1))
    for s in (-1, 1):
        rbox((L + .05, .012, .034), (0, s * .072, -.026), CEILM, .004, 1, (6, 1, 1), rot=(s * .5, 0, 0)); lathe(cylp(.0135, L - .03, .003), (0, s * .037, -.040), LED, 14 if hero else 8, 'X')
        for e in (-1, 1): cyl_((e * (L / 2 - .006), s * .037, -.040), .0145, .022, WHT, 12 if hero else 8, 'X'); cbox((.02, .016, .03), (e * (L / 2 - .002), s * .037, -.030), WHT, .003)
    if hero: [tubep(fillet([(x, -.078, -.022), (x, -.070, -.064), (x, .070, -.064), (x, .078, -.022)], .015, 3), .0014, RAIL, 4) for x in np.linspace(-L / 2 + .06, L / 2 - .06, 5)]
def night_lamp(hero):
    lathe([(1e-5, -.030), (.016, -.028), (.027, -.019), (.031, -.009)], (0, 0, 0), BLUE, 16 if hero else 8); lathe([(.030, -.012), (.040, -.010), (.043, -.004), (.043, 0)], (0, 0, 0), RAIL, 18 if hero else 8)
def vent(hero):
    for r in (.075, .058, .041, .024): lathe([(r - .009, -.004), (r - .002, -.016), (r, -.015), (r - .004, -.002)], (0, 0, 0), CEILM, 24 if hero else 12)
    lathe([(.076, -.010), (.092, -.008), (.096, -.003), (.096, 0)], (0, 0, 0), ALU, 24 if hero else 12); lathe([(1e-5, -.016), (.010, -.015), (.012, -.004)], (0, 0, 0), RAIL, 10); lathe([(1e-5, -.0012), (.075, -.001)], (0, 0, 0), DRK, 16)
def switch_fixed(c, n):
    """Switch plate facing n = +-x."""
    x, y, z = c; rbox((.010, .125, .085), (x + n * .005, y, z), WHT, .004, 2); [screw((x + n * .010, y + d, z), (n, 0, 0), .003) for d in (-.054, .054)]; rbox((.002, .092, .058), (x + n * .0105, y, z), DRK, .001)
    for k in (-1, 1): rocker((x, y + k * .029, z), n, k)
def rocker(c, n, k=0): rbox((.010, .026, .050), (c[0] + n * .0125, c[1], c[2]), WHT, .003, 2, rot=(0, .13 * n * (1 if k >= 0 else -1), 0)); cbox((.0015, .004, .010), (c[0] + n * .0178, c[1], c[2] + .012), RED if k == 0 else DRK, .0004)

# ------------------------------------------------------------------ luggage and life
def bottle(c, lvl=.7, rot=(0, 0, 0), hero=True):
    pr = [(1e-5, .004), (.028, .001), (.036, .006), (.037, .016)]; [pr.extend([(.037, z), (.0345, z + .006), (.037, z + .012)]) for z in np.arange(.022, .085, .014)]; pr += [(.037, .108), (.0375, .112), (.0375, .168), (.037, .172), (.036, .186), (.030, .212), (.0165, .236), (.0135, .244), (.0135, .254)]
    with at(*c, rot=rot):
        lathe(pr, (0, 0, 0), PET, 20 if hero else 10); lathe([(.0155, .250), (.0155, .266), (.014, .268), (1e-5, .268)], (0, 0, 0), WHT, 16)
        th = np.linspace(0, 2 * math.pi, 21); z = np.array([.112, .168]); u0, v0, u1, v1 = UVR['bottle']; V = np.stack([np.stack([.0379 * np.cos(th), .0379 * np.sin(th), np.full(21, zz)], 1) for zz in z], 1); uv = np.stack([np.stack([u0 + (u1 - u0) * th / 6.2832, np.full(21, vv)], 1) for vv in (v0, v1)], 1); grid(V, DEC, uv=uv)
def tiffin(c):
    with at(*c):
        for k in range(3): z = k * .068; lathe([(1e-5, z + .002), (.056, z + .001), (.060, z + .005), (.060, z + .056), (.063, z + .058), (.063, z + .064), (.060, z + .066)], (0, 0, 0), RAIL, 28)
        lathe([(.063, .200), (.063, .206), (.050, .214), (1e-5, .218)], (0, 0, 0), RAIL, 28)
        for s in (-1, 1): cbox((.004, .018, .215), (s * .066, 0, .110), RAIL, .001)
        tubep(fillet([(-.066, 0, .20), (-.066, 0, .258), (.066, 0, .258), (.066, 0, .20)], .02, 5), .0035, RAIL, 8); cbox((.05, .012, .007), (0, 0, .259), DRK, .003)
def backpack(c, rot=(0, 0, 0), m=None):
    m = m or BAG
    def fn(v): x, y, z = v.T; f = 1 - .22 * np.clip(z / .22, -1, 1) ** 2 * (z > 0); return np.stack([x * f + .006 * noise(y * 9, z * 11), y * (1 - .10 * np.clip(z / .2, 0, 1)) + .008 * noise(x * 8, z * 9, 3), z], 1)
    with at(*c, rot=rot):
        rbox((.20, .31, .44), (0, 0, .22), m, .075, 3, (3, 5, 7), fn=fn); rbox((.08, .24, .19), (.105, 0, .135), m, .035, 3, (1, 4, 3), fn=lambda v: v + np.stack([.004 * noise(v[:, 1] * 14, v[:, 2] * 15), 0 * v[:, 0], 0 * v[:, 0]], 1))
        tubep(fillet([(.146, -.10, .20), (.150, -.09, .214), (.150, .09, .214), (.146, .10, .20)], .01, 2), .0028, RAIL, 5); tubep(fillet([(.095, -.12, .30), (.075, -.11, .40), (.06, 0, .428), (.075, .11, .40), (.095, .12, .30)], .05, 4), .003, DRK, 5)
        for s in (-1, 1): sweepstrap([(-.095, s * .07, .41), (-.135, s * .08, .33), (-.145, s * .09, .20), (-.115, s * .10, .08), (-.09, s * .11, .04)], .045, DRK)
        tubep(fillet([(-.06, -.03, .43), (-.06, -.03, .475), (-.06, .03, .475), (-.06, .03, .43)], .015, 4), .006, DRK, 6)
def sweepstrap(pts, w, m, t=.004, side=(0, 1, 0)):
    p = np.array(fillet(pts, .05, 3)); s = np.array(side, float) * w / 2; T = np.gradient(p, axis=0); n = np.cross(T, s); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= t / 2; V = np.stack([p - s - n, p + s - n, p + s + n, p - s + n, p - s - n], 1); grid(V, m); grid(V, m, flip=True) if False else None
def suitcase(c, rot=(0, 0, 0)):
    def fn(v): x, y, z = v.T; g = .0035 * np.cos(np.clip(y / .15, -1, 1) * math.pi * 5) * (abs(x) > .07); return np.stack([x + np.sign(x) * g, y, z], 1)
    with at(*c, rot=rot):
        rbox((.20, .34, .50), (0, 0, .29), CASE, .035, 3, (1, 22, 5), fn=fn); p, nn = rrect(.342, .502, .035, 5); tubep([(0, a, b + .29) for a, b in p], .0045, DRK, 5, closed=True)
        for x, y in itertools.product((-.07, .07), (-.13, .13)): cyl_((x, y, .022), .022, .016, DRK, 14, 'X'); cbox((.03, .03, .02), (x, y, .042), DRK, .004)
        tubep(fillet([(0, -.05, .54), (0, -.05, .565), (0, .05, .565), (0, .05, .54)], .012, 4), .007, DRK, 8); cbox((.03, .012, .05), (.104, .0, .46), RAIL, .002)
def duffel(c, rot=(0, 0, 0), m=None, L=.52):
    m = m or BAG2
    def fn(v): x, y, z = v.T; q = noise(x * 7, y * 6, z * 7); sag = 1 - .10 * np.cos(y / L * math.pi * 3); return np.stack([x * (1 + .05 * q), y, z * sag + .012 * noise(x * 9, y * 12) * (z > 0)], 1)
    with at(*c, rot=rot):
        rbox((.27, L, .25), (0, 0, .125), m, .09, 4, (2, 12, 1), fn=fn); tubep([(0, -L / 2 + .05, .246), (.004, -.1, .238), (0, .1, .240), (.003, L / 2 - .05, .246)], .003, RAIL, 5)
        for s in (-1, 1): sweepstrap([(s * .13, -.11, .05), (s * .137, -.11, .18), (s * .07, -.06, .30), (s * .05, 0, .325), (s * .07, .06, .30), (s * .137, .11, .18), (s * .13, .11, .05)], .028, DRK, side=(0, 1, 0))
def chappal(c, a=0, m=None):
    for s in (-1, 1):
        with at(c[0], c[1], c[2], (0, 0, a)):
            with at(s * .058, .012 * s, 0, (0, 0, -.12 * s)):
                y = np.linspace(-.128, .128, 14); hw = .034 + .011 * np.sin((y + .03) * 14) ; hw = hw * np.sqrt(np.clip(1 - (y / .131) ** 6, .03, 1)); 
                for z0, z1, mm in ((0, .012, RUB), (.012, .017, m or LEA)): V = np.stack([np.stack([-hw, y, 0 * y + z0], 1), np.stack([-hw, y, 0 * y + z1 + .004 * (y < -.06)], 1), np.stack([0 * hw, y, 0 * y + z1 + .002], 1), np.stack([hw, y, 0 * y + z1 + .004 * (y < -.06)], 1), np.stack([hw, y, 0 * y + z0], 1)], 1); grid(V, mm, flip=False)
                for q in (-1, 1): sweepstrap([(0, .075, .018), (q * .018, .05, .040), (q * .036, .0, .034), (q * .038, -.03, .014)], .014, m or LEA, .003, (0, .5, .5))
def cloth_drape(pts, w, key, folds=5, amp=.012, nseg=26, ax=(0, 1, 0), seed=0.):
    """Cloth hanging over an edge along pts; width along ax. Two-sided."""
    p = np.array(fillet(pts, .02, 4)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, d[-1], nseg); p = np.stack([np.interp(t, d, p[:, k]) for k in range(3)], 1); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.array(ax, float); N = np.cross(T, A); u = np.linspace(-.5, .5, folds * 8 + 1); s = t / t[-1]
    off = amp * (np.sin(u[None] * folds * 2 * math.pi + seed + 1.2 * np.sin(s[:, None] * 3)) + .4 * np.sin(u[None] * folds * 4.6 * math.pi + s[:, None] * 5 + seed)) * (.35 + .65 * abs(s[:, None] - .35)); V = p[:, None] + A * (u[None, :, None] * w * (1 - .06 * s[:, None, None])) + N[:, None] * (off[..., None] + amp * .9); V[..., 2] += .012 * np.sin(u * 9 + seed)[None] * (s[:, None] > .9)
    u0, v0, u1, v1 = UVR[key]; uv = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * (u[None] + .5), v0 + (v1 - v0) * s[:, None]), 2); grid(V, DEC, uv=uv); grid(V - N[:, None] * .0022, DEC, flip=True, uv=uv)
def folded_blanket(c, sx=.34, sy=.26, n=5, rot=(0, 0, 0)):
    u0, v0, u1, v1 = UVR['blanket']
    with at(*c, rot=rot):
        for k in range(n):
            t = .020; g, q = topo((8, 8, 6)); L0 = len(CUR.v); rbox((sx - .01 * (k % 2), sy - .006 * k, t), (.004 * (k % 3), 0, t * (k + .5)), DEC, .009, 1, (5, 5, 1), fn=lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], .004 * noise(v[:, 0] * 11 + k, v[:, 1] * 12)], 1)); V = CUR.v[L0]; m = np.array(XF[-1].inverted()); l = V @ m[:3, :3].T + m[:3, 3]; CUR.uv[L0] = np.stack([u0 + (u1 - u0) * np.clip(l[:, 0] / sx + .5, 0, 1) * .9, v0 + (v1 - v0) * np.clip((l[:, 1] / sy + .5) * .5 + .45 * (k % 2) + l[:, 2] * .4, 0, 1)], 1)
def pillow(c, rot=(0, 0, 0), m=None):
    def fn(v): x, y, z = v.T; e = np.clip(1 - (x / .19) ** 4, 0, 1) * np.clip(1 - (y / .27) ** 4, 0, 1); return np.stack([x, y, z * (.25 + 1.35 * np.sqrt(e)) + .006 * noise(x * 12, y * 10)], 1)
    with at(*c, rot=rot): rbox((.34, .50, .10), (0, 0, .05), m or WHT, .03, 2, (7, 9, 1), fn=fn)
def newspaper(c, rot=(0, 0, 0)):
    u0, v0, u1, v1 = UVR['paper']
    with at(*c, rot=rot):
        for k in range(3): a = np.linspace(0, 1, 9); X, Y = np.meshgrid(a, a, indexing='ij'); V = np.stack([(X - .5) * .27 + k * .004, (Y - .5) * .36 - k * .003, .003 + .0025 * k + .006 * np.sin(X * 4 + k) * (Y > .4) + .010 * (1 - X) ** 6], 2); grid(V, DEC, uv=np.stack([u0 + (u1 - u0) * X, v0 + (v1 - v0) * Y], 2))
def phone(c, rot=(0, 0, 0)):
    with at(*c, rot=rot): rbox((.072, .150, .008), (0, 0, .004), DRK, .004, 2); u0, v0, u1, v1 = UVR['phone']; add([(-.033, -.071, .0083), (.033, -.071, .0083), (.033, .071, .0083), (-.033, .071, .0083)], [(0, 1, 2, 3)], [], DEC, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def biscuit(c, rot=(0, 0, 0)):
    with at(*c, rot=rot):
        L0 = len(CUR.v); rbox((.055, .15, .028), (0, 0, .015), DEC, .010, 2, (2, 6, 1), fn=lambda v: v * np.array([1, 1, 1]) * np.stack([1 + 0 * v[:, 0], 1 + 0 * v[:, 0], 1 - .6 * (abs(v[:, 1]) > .066)], 1)); u0, v0, u1, v1 = UVR['biscuit']; m = np.array(XF[-1].inverted()); l = CUR.v[L0] @ m[:3, :3].T + m[:3, 3]; CUR.uv[L0] = np.stack([u0 + (u1 - u0) * np.clip(l[:, 0] / .055 + .5, 0, 1), v0 + (v1 - v0) * np.clip(l[:, 1] / .15 + .5, 0, 1)], 1)
def hanging_bag(c, m=None):
    """Cloth jhola on a hook; c is the hook point."""
    def fn(v): x, y, z = v.T; f = 1 - .35 * np.clip(z / .16, 0, 1); return np.stack([x * f + .008 * noise(y * 11, z * 9), y * (1 - .10 * np.clip(z / .16, 0, 1)) + .006 * noise(x * 9, z * 14), z + .01 * np.cos(y * 14)], 1)
    with at(*c): rbox((.085, .27, .30), (0, 0, -.40), m or BAG3, .040, 3, (2, 7, 7), fn=fn); [sweepstrap([(s * .02, -.10, -.28), (s * .012, -.05, -.10), (0, 0, 0), (s * .012, .05, -.10), (s * .02, .10, -.28)], .022, m or BAG3, .004, (1, 0, 0)) for s in (-1, 1)]

# ------------------------------------------------------------------ shell
XA = 11.72
def ceil_prof(n=15):
    a = np.linspace(0, 1, n); q = []
    for t in np.linspace(0, math.pi / 2, 8): q.append((W - .47 * (1 - math.cos(t)), 1.98 + (CEIL - .012 - 1.98) * math.sin(t)))
    for y in np.linspace(W - .47, 0, 8)[1:]: q.append((y, CEIL - .012 * (abs(y) / (W - .47)) ** 2))
    q = np.array(q); return np.concatenate([q, (q * [-1, 1])[::-1][1:]])
def shell_slice(x0, x1, hero):
    """Floor, dado, ceiling between two x positions."""
    n = max(2, round((x1 - x0) / (.12 if hero else .20))); cp = ceil_prof(); xs = np.linspace(x0, x1, n + 1); V = np.zeros((n + 1, len(cp), 3)); V[..., 0] = xs[:, None]; V[..., 1:] = cp[None]; grid(V, CEILM, flip=False)
    ny = 26 if hero else 20; ys = np.linspace(-W, W, ny + 1); F = np.zeros((n + 1, ny + 1, 3)); F[..., 0] = xs[:, None]; F[..., 1] = ys[None]; grid(F, FLOOR)
    for s in (-1, 1): V = np.zeros((n + 1, 5, 3)); V[..., 0] = xs[:, None]; V[..., 1:] = np.array([(s * (W - .035), .0008), (s * (W - .022), .003), (s * (W - .008), .014), (s * (W - .003), .035), (s * (W - .002), .10)])[None]; grid(V, DADO, flip=s < 0)
def ceiling_joint(x, hero):
    cp = ceil_prof(); d = np.gradient(cp, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn *= np.sign((np.array([0, 1.2]) - cp)[:, 0] * nn[:, 0] + (1.2 - cp[:, 1]) * nn[:, 1])[:, None]; V = np.stack([np.stack([np.full(len(cp), x + dx), cp[:, 0] + nn[:, 0] * o, cp[:, 1] + nn[:, 1] * o], 1) for dx, o in ((-.018, 0), (-.017, .003), (.017, .003), (.018, 0))]); grid(V, ALU)
    for i in range(1, len(cp) - 1, 2 if hero else 4): screw((x, *(cp[i] + nn[i] * .003)), (0, *nn[i]), .0042, seg=6 if hero else 4)
def wall_bay(b, sg, hero):
    holed(-P / 2, P / 2, .10, 1.98, WW + .02, WH + .02, .06, WZ, WALL, sg * W, sg, (0, .12, .35, .65, 1) if hero else (0, .3, 1)); 
    cbox((P, .003, .028), (0, sg * (W - .0015), .62), ALU, .001); [screw((x, sg * (W - .003), .62), (0, -sg, 0), .0045, seg=6 if hero else 4) for x in np.linspace(-.8, .8, 9 if hero else 5)]
    cbox((P, .003, .022), (0, sg * (W - .0015), 1.98), ALU, .001)
    window(b, sg, hero)
def door_leaf(w, h, m=FRAME, glass=True):
    """Hinge at local origin, leaf along +x, thickness along y, bottom at z=0."""
    t = .034; wz = 1.42
    for s in (-1, 1): holed(.0, w, 0, h, .34, .46, .05, wz, m, s * t / 2, -s, (0, .3, .7, 1), cx=w / 2)
    with at(w / 2, 0, wz): ringframe(.34, .46, .05, [(.028, -t / 2 - .004), (0, -t / 2 - .005), (0, 0), (0, t / 2 + .005), (.028, t / 2 + .004), (.028, t / 2)], ALU, 5, 0, 1); rbox((.345, .004, .465), (0, 0, 0), GLS, .001)
    for z in np.linspace(-.19, .19, 5): tubep([(w / 2 - .17, .028, wz + z), (w / 2 + .17, .028, wz + z)], .0045, RAIL, 6)
    for x in (.0, w): rbox((.008, t, h), (x, 0, h / 2), ALU, .002, 1, (1, 1, 6))
    for z in (0.004, h): rbox((w, t, .008), (w / 2, 0, z), ALU, .002, 1, (3, 1, 1))
    for s in (-1, 1): rbox((w - .08, .003, .30), (w / 2, s * (t / 2 + .0015), .20), RAIL, .001, 1, (3, 1, 1)); rbox((.03, .006, .17), (w - .055, s * (t / 2 + .003), .98), RAIL, .002); tubep(fillet([(w - .055, s * (t / 2), 1.02), (w - .055, s * (t / 2 + .045), 1.02), (w - .17, s * (t / 2 + .045), 1.02)], .015, 4), .008, RAIL, 8)
    for z in (.20, .95, 1.72): cyl_((0, .0, z), .012, .10, RAIL, 10)
def wbox(x0, x1, y0, y1, z0, z1, m, faces, d=.16):
    """Selected inner-room faces of a solid block. faces from '+x -x +y -y'."""
    for f in faces.split():
        s = 1 if f[0] == '+' else -1
        if f[1] == 'y': y = y1 if s > 0 else y0; flat((x1 if s > 0 else x0, y, z0), ((x0 - x1) * s, 0, 0), (0, 0, z1 - z0), max(1, round((x1 - x0) / d)), max(1, round((z1 - z0) / d)), m)
        else: x = x1 if s > 0 else x0; flat((x, y0 if s > 0 else y1, z0), (0, (y1 - y0) * s, 0), (0, 0, z1 - z0), max(1, round((y1 - y0) / d)), max(1, round((z1 - z0) / d)), m)
def end_module():
    """Vestibule end at +x (mirrored for the other end): toilets block, fuse panel, wash basin, doors."""
    X0, X1 = 9.02, 10.45; yb = -.36; H = 2.33; dx, dw = LHB['door_x'], LHB['door_w']
    wbox(X0, X1, yb, W, 0, H, WALL, '-y +x'); wbox(X0, X0 + .68, -W, AISLE, 0, H, WALL, '+y'); wbox(X1 - .03, X1, -W, AISLE, 0, H, WALL, '+x +y'); wbox(X0 + .68, X0 + .71, -W, AISLE, 0, H, WALL, '+x'); wbox(X1 - .03, X1, -W, AISLE, 0, H, WALL, '-x')
    flat((X1 - .03, -W + .01, 0), (-(X1 - .03 - X0 - .71), 0, 0), (0, 0, H), 5, 14, WALL)
    for x, y in ((X1, yb), (X1, AISLE), (X0 + .68, AISLE), (X1 - .03, AISLE)): rbox((.03, .03, H), (x - .008, y + (.008 if y == yb else -.008), H / 2), ALU, .004, 1, (1, 1, 8))
    for a, b_, y in ((X0, X1, yb - .004), (X0, X0 + .68, AISLE + .004)): rbox((b_ - a, .010, .09), ((a + b_) / 2, y, .045), DADO, .003, 1, (5, 1, 1))
    # side walls and body doors
    for sg in (-1, 1):
        flat((X1, sg * W, 0) if sg < 0 else (dx - dw / 2, sg * W, 0), ((dx - dw / 2 - X1) * -sg, 0, 0), (0, 0, 1.98), 2, 12, WALL); a, c = dx + dw / 2, XA; flat((a if sg < 0 else c, sg * W, 0), ((a - c) * sg, 0, 0), (0, 0, 1.98), 2, 12, WALL); flat((dx - dw / 2 if sg < 0 else dx + dw / 2, sg * W, 1.95), (-sg * dw, 0, 0), (0, 0, .03), 3, 1, WALL)
        # outer jambs and threshold
        for x in (dx - dw / 2, dx + dw / 2): rbox((.03, .085, 1.96), (x, sg * (W + .035), .98), ALU, .006, 1, (1, 1, 8)); hx = x + (.075 if x > dx else -.075); hx = min(max(hx, X1 + .05), XA - .05); tubep(fillet([(hx, sg * W, .55), (hx, sg * (W - .06), .55), (hx, sg * (W - .06), 1.55), (hx, sg * W, 1.55)], .03, 5), .014, RAIL, 10); [cyl_((hx, sg * (W - .003), z), .028, .006, RAIL, 14, 'Y') for z in (.55, 1.55)]
        rbox((dw, .085, .03), (dx, sg * (W + .035), 1.965), ALU, .005); rbox((dw, .22, .008), (dx, sg * (W - .03), .005), RAIL, .002, 1, (4, 2, 1))
        for j in range(6): cbox((dw - .06, .010, .003), (dx, sg * (W - .12 + j * .032), .0098), RAIL, .001)
        decal('door', (dx, sg * (W - .002), 2.0), .30, .10, (0, -sg, -.02))
    # end wall with gangway
    gw, gh = .43, 1.95
    for a, c in ((-W, -gw), (gw, W)): flat((XA, c, 0), (0, a - c, 0), (0, 0, 2.34), 7, 14, WALL)
    flat((XA, gw, gh), (0, -2 * gw, 0), (0, 0, .4), 5, 2, WALL)
    for s in (-1, 1): rbox((.05, .05, gh), (XA - .005, s * gw, gh / 2), ALU, .006, 1, (1, 1, 8))
    rbox((.05, 2 * gw + .05, .05), (XA - .005, 0, gh), ALU, .006, 1, (1, 5, 1)); rbox((.16, 2 * gw, .010), (XA - .07, 0, .006), RAIL, .003, 1, (1, 5, 1))
    with at(XA + .03, -gw + .02, .01, (0, 0, math.pi / 2)): door_leaf(2 * gw - .04, gh - .03)
    rbox((.05, .30, .40), (XA - .025, .85, 1.35), RED, .012, 2, (1, 2, 2)); decal('danger', (XA - .052, .85, 1.36), .16, .08, (-1, 0, 0))   # equipment box
    # two fire extinguishers
    for y in (-.75, -.92): lathe([(1e-5, .0), (.055, .002), (.062, .012), (.062, .36), (.050, .40), (.022, .42), (.020, .445), (1e-5, .446)], (XA - .075, y, .42), RED, 20); rbox((.05, .03, .02), (XA - .075, y, .875), DRK, .004); tubep(fillet([(XA - .075, y, .87), (XA - .14, y, .86), (XA - .15, y, .62)], .03, 4), .008, DRK, 8); cbox((.03, .14, .02), (XA - .02, y, .70), RAIL, .003)
    decal('nosmoke', (XA - .002, -.83, 1.45), .34, .085, (-1, 0, 0)); decal('litter', (XA - .002, .86, 1.75), .34, .085, (-1, 0, 0))
    # toilet doors: one on the corridor, one on the vestibule
    def wc_door(): 
        rbox((.60, .012, 1.86), (0, .006, .95), PART, .004, 1, (4, 1, 11)); [rbox((.035, .022, 1.92), (s * .315, .008, .96), ALU, .005, 1, (1, 1, 8)) for s in (-1, 1)]; rbox((.665, .022, .04), (0, .008, 1.92), ALU, .005, 1, (4, 1, 1)); rbox((.50, .004, .22), (0, .0135, .20), RAIL, .001, 1, (3, 1, 1))
        for k in range(7): cbox((.30, .006, .020), (0, .016, .42 + k * .026), ALU, .001, (.5, 0, 0))
        rbox((.032, .006, .15), (-.25, .015, .98), RAIL, .002); tubep(fillet([(-.25, .012, 1.01), (-.25, .055, 1.01), (-.14, .055, 1.01)], .014, 4), .008, RAIL, 8); lathe([(.016, 0), (.016, .004), (1e-5, .005)], (-.25, .018, .94), RED, 14, 'Y'); decal('wc', (0, .0125, 1.55), .20, .10, (0, 1, 0)); [cyl_((.303, .02, z), .010, .09, RAIL, 8) for z in (.25, 1.0, 1.7)]
    with at(X0 + .78, yb, 0, (0, 0, math.pi)): wc_door()
    with at(X1, .72, 0, (0, 0, -math.pi / 2)): wc_door()
    decal('lug', (X1 + .002, .1, 1.62), .30, .075, (1, 0, 0))
    # fuse panel cabinet on the right
    with at(X0 + .34, AISLE, 0):
        for z0, z1 in ((.12, .92), (.95, 2.05)): rbox((.60, .014, z1 - z0), (0, .007, (z0 + z1) / 2), FRAME, .004, 2, (3, 1, 6)); [cyl_((-.295, .014, z), .008, .07, RAIL, 8) for z in (z0 + .1, z1 - .1)]; [lathe([(.012, 0), (.012, .005), (.008, .007), (1e-5, .007)], (.265, .014, z), RAIL, 14, 'Y') for z in (z0 + .12, z1 - .12)]
        rbox((.42, .006, .34), (0, .016, 1.52), DRK, .004); rbox((.40, .004, .32), (0, .0185, 1.52), WHT, .003, 1, (3, 1, 3)); decal('fuse', (0, .021, 1.635), .34, .075, (0, 1, 0), plate=.0004)
        for r_ in range(2):
            for k in range(8): x = -.15 + k * .043; z = 1.55 - r_ * .11; rbox((.030, .022, .062), (x, .028, z), DRK, .003); rbox((.012, .016, .020), (x, .044, z + (.008 if (k * 3 + r_) % 5 else -.010)), WHT if (k + r_) % 3 else RED, .003, 1, rot=(.35, 0, 0))
        for k, mm in enumerate((LED, RED, BLUE)): cyl_((-.10 + k * .10, .022, 1.725), .008, .010, mm, 12, 'Y')
        [cbox((.42, .006, .008), (0, .015, .30 + k * .022), DRK, .001, (.5, 0, 0)) for k in range(10)]; decal('danger', (0, .015, .74), .18, .09, (0, 1, 0)); decal('coach', (0, .0155, 1.90), .30, .075, (0, 1, 0))
    # wash basin niche
    bxx = (X0 + .71 + X1 - .03) / 2
    with at(bxx, -W + .30, .86):
        pr = [(.045, -.17), (.10, -.165), (.165, -.12), (.200, -.05), (.215, -.004), (.222, .0), (.215, .004), (.205, 0), (.185, -.05), (.145, -.112), (.07, -.142), (.018, -.146), (1e-5, -.150)]; lathe(pr, (0, 0, 0), RAIL, 36); rbox((.70, .52, .012), (0, .0, -.012), RAIL, .003, 1, (1, 1, 1)) if False else None
        th = np.linspace(0, 2 * math.pi, 33); inn = np.stack([.218 * np.cos(th), .218 * np.sin(th)], 1); q = np.maximum(abs(np.cos(th)) / .345, abs(np.sin(th)) / .27); ou = np.stack([np.cos(th) / q, np.sin(th) / q], 1); V = np.stack([np.concatenate([inn + (ou - inn) * t, np.full((33, 1), z)], 1) for t, z in ((0, -.001), (.5, .0), (1, .0), (1, -.05))]); grid(V, RAIL)
        tubep(fillet([(0, -.24, .0), (0, -.24, .17), (0, -.10, .17), (0, -.10, .13)], .04, 6), .011, RAIL, 12); lathe([(.024, 0), (.024, .010), (.014, .016), (.012, .05)], (0, -.24, 0), RAIL, 16); rbox((.05, .012, .012), (0, -.24, .19), RAIL, .004)
        tubep(fillet([(0, 0, -.16), (0, 0, -.36), (0, -.20, -.36), (0, -.28, -.36)], .05, 6), .02, WHT, 12); rbox((.10, .09, .15), (.27, -.24, .24), WHT, .012, 2); rbox((.05, .02, .02), (.27, -.185, .18), DRK, .004)
        rbox((.44, .006, .56), (0, -.292, .58), RAIL, .003, 1, (3, 1, 3)); p, nn = rrect(.44, .56, .02, 4); tubep([(a, -.288, c + .58) for a, c in p], .008, ALU, 6, closed=True); decal('water', (0, -.288, .245), .24, .08, (0, 1, 0))
        rbox((.70, .012, .80), (0, .235, -.455), FRAME, .004, 1, (4, 1, 5)); [cbox((.36, .006, .008), (0, .243, -.65 + k * .022), DRK, .001, (.5, 0, 0)) for k in range(8)]; rbox((.03, .012, .08), (.29, .245, -.30), RAIL, .003)
    with at(bxx, -W + .28, CEIL - .02): tube_light(True, .30)
    with at(dx, .0, CEIL): tube_light(True)
    # door leaf nodes are built by the caller
END_LAMPS = [(10.95, 0., .60), (10.08, -W + .28, .28)]

if '--stat' in sys.argv:   # triangle use per part
    USE = {}
    def wrap(k, f):
        def g(*a, **kw):
            n0 = sum(len(q) * 2 for q in CUR.q) + sum(map(len, CUR.t)); r = f(*a, **kw); d = sum(len(q) * 2 for q in CUR.q) + sum(map(len, CUR.t)) - n0; u = USE.setdefault((k, LOW[0]), [0, 0]); u[0] += 1; u[1] += d; return r
        return g
    for k in 'cushion angle_frame slab main_berths partition side_partition side_berths window glass_shutter metal_shutter table sockets hooks alarm_fixed alarm_handle fan_fixed fan_blades tube_light night_lamp vent switch_fixed bottle tiffin backpack suitcase duffel chappal cloth_drape folded_blanket pillow newspaper hanging_bag shell_slice ceiling_joint wall_bay door_leaf end_module chainp decal flange'.split(): globals()[k] = wrap(k, globals()[k])
# ------------------------------------------------------------------ assemble
CH = {'A': Build(), 'M': Build(), 'B': Build()}; NODES = []   # (node name, origin, builder, extras, rotation, parent)
def node(name, origin, fn, extras=None, rot=None, parent=None):
    """Movable part: fn builds in coach coordinates (or local ones when rot is given); an empty holds the pivot, a mesh hangs below it."""
    global CUR
    keep = CUR; CUR = Build(); XF.append(Matrix.Identity(4) if rot is not None or fn.__name__ == 'local' else XF[-1]); fn(); XF.pop(); NODES.append((name, Vector(origin), CUR, extras or {}, rot, parent, fn.__name__ == 'local')); CUR = keep
LIGHTS = []
def fan_at(b, n, x, y, tilt, hero):
    X = bx(b) + x; z = CEIL - .004; sp = rng.random() * 2
    with at(X, y, z, tilt):
        fan_fixed(hero)
        if b not in HERO:
            with at(0, 0, -.165): fan_blades(False, sp)
    if b in HERO:
        R = Euler(tilt).to_matrix(); o = Vector((X, y, z)) + R @ Vector((0, 0, -.165))
        def local(): fan_blades(True)
        node(f'fan_blades_{b}_{n}', o, local, dict(spin_axis='y', note='spin rotation.y'), tilt, 'axis')
TRAVEL = WH + .02
def bay(b):
    hero = b in HERO; LOW[0] = not hero; FAR[0] = b not in (4, 5, 6, 7); X = bx(b); far = abs(b - 5.5) > 2.6
    with at(X):
        for sg in (1, -1):
            wall_bay(b, sg, hero); S = 'L' if sg > 0 else 'R'
            # shutters: hero ones are nodes, open pose (raised into the wall)
            state = {(1, 1): 'g', (2, -1): 'm', (3, 1): 'o', (4, -1): 'g', (7, 1): 'h', (8, -1): 'g', (9, 1): 'm', (10, -1): 'h'}.get((b, sg), 'o')
            for kind, f in (('glass', glass_shutter), ('metal', metal_shutter)):
                up = TRAVEL if hero or not (state == kind[0] or (state == 'h' and kind == 'metal')) else (0 if state != 'h' else .33)
                def build():
                    with at(0, 0, WZ + up): f(sg, hero)
                if hero: node(f'shutter_{kind}_{b}_{S}', (X, sg * W, WZ + up - WH / 2), build, dict(slide_axis='y', closed_offset=-round(TRAVEL, 4), state='open'))
                elif up < TRAVEL - .01: build()
                else:   # only the bottom rail shows below the pocket
                    y = sg * (W + (.018 if kind == 'glass' else .036)); rbox((WW - .034, .013, .036), (0, y, WZ + WH / 2 + .006), ALU, .003)
            hooks((.70, sg * W, 1.50 if sg > 0 else 1.27), sg); hooks((-.70, sg * W, 1.50 if sg > 0 else 1.27), sg)
            if hero or b % 2: sockets((.70, sg * W, .93 if sg > 0 else .90), sg, hero)
            else: sockets((-.70, sg * W, .93 if sg > 0 else .90), sg, hero)
            if sg > 0:
                if hero: node(f'table_{b}', (X, W - .010, .690), lambda: with_at((0, W - .010, .690), lambda: table(1)), dict(fold_axis='x', folded=1.5708, state='open'))
                else: with_at((0, W - .010, .690), lambda: table(1, hero=False))
            else:
                if hero: node(f'table_{b}_R', (X, -W + .010, .690), lambda: with_at((0, -W + .010, .690), lambda: table(-1, .36, .28)), dict(fold_axis='x', folded=-1.5708, state='open'))
                else: with_at((0, -W + .010, .690), lambda: table(-1, .36, .28, False))
            if b in (3, 8) or (b == 5 and sg < 0) or (b == 6 and sg > 0): decal('emwin', (0 if sg < 0 else -.33, sg * (W - .002), 1.565 if sg < 0 else 1.535), .24, .055, (0, -sg, 0))
        # berths
        for side, s in (('a', 1), ('b', -1)):
            up = (b, side) in ((2, 'a'), (2, 'b'), (8, 'b'), (9, 'a'), (3, 'b'))
            with at(sx=s):
                mid = main_berths(b, side, hero, up); piv = (-.866, .565, 1.05)
                if hero:
                    o = XF[-1] @ Vector(piv)
                    def build():
                        with at(*piv, rot=(0, FOLD, 0)): mid()
                    node(f'berth_middle_{b}_{side}', o, build, dict(fold_axis='z', deploy=round(s * FOLD, 4), state='backrest'))
                else:
                    with at(*piv, rot=(0, 0 if up else FOLD, 0)): mid()
        side_berths(b, hero); 
        # plates
        for side, s in (('a', 1), ('b', -1)):
            decal(f'p{side}{b}', (-s * .8845, -.17, 1.33), .11, .1375, (s, 0, 0)); n0 = (b - 1) * 8 + (1 if side == 'a' else 4)
            for k, z in enumerate((.378, None, 1.594)):
                if z: decal(f'n{n0 + k}', (-s * .47, PART_Y + .0335, z), .058, .036, (0, -1, 0), plate=.001)
        decal(f'ps{b}', (.8845, -1.16, 1.18), .105, .131, (-1, 0, 0)); decal(f'n{b*8}', (.62, AISLE - .0165, 1.384), .058, .036, (0, 1, 0), plate=.001); decal(f'n{b*8-1}', (-.585, AISLE - .0315, .378), .058, .036, (0, 1, 0), plate=.001)
        alarm_fixed(hero)
        if hero: node(f'chain_{b}', (X, W - .058, 1.772), lambda: alarm_handle(True), dict(slide_axis='y', pulled=-.03))
        else: alarm_handle(False)
        # switches on partition b facing the bay
        sp = (.8855, -.17, 1.20)
        switch_fixed(sp, -1) if hero else rbox((.010, .125, .085), (.8805, -.17, 1.20), WHT, .004)
        if hero: node(f'switch_{b}', (X + .873, -.17, 1.20), lambda: rocker((.8855, -.17, 1.20), -1), dict(rock_axis='z', on=.26))
        # ceiling
        for k, (y, L) in enumerate(((.62, .60),)):
            with at(0, y, CEIL - .006, (0, 0, math.pi / 2)): tube_light(hero, L)
            LIGHTS.append((X, y, L, 'Y', 1.))
        with at(P / 2 - .45, -.69, CEIL - .004): tube_light(hero, .45)
        LIGHTS.append((X + P / 2 - .45, -.69, .45, 'X', .55))
        with at(-.62, -.69, CEIL - .002): night_lamp(hero)
        with at(-.52, .30, CEIL): vent(hero)
        with at(.52, .95, CEIL - .006): vent(hero)
        ceiling_joint(0.001, hero)
    fan_at(b, 1, 0, .10, (.10, .10, 0), hero); fan_at(b, 2, 0, 1.02, (-.22, -.06, 0), hero); fan_at(b, 3, -.12, -.80, (.24, 0, 0), hero)
def with_at(p, f):
    with at(*p): f()

def chunk_of(x): return 'A' if x < -1.81 else 'B' if x > 1.81 else 'M'
MAIN = __name__ == '__main__'   # imported by int_chair and int_emu for its parts; only a direct run builds the sleeper
if MAIN:
  for b in range(1, 11): CUR = CH[chunk_of(bx(b))]; bay(b); shell_slice(bx(b) - P / 2, bx(b) + P / 2, b in HERO)
  for k in range(11):
      x = -9 + k * P; CUR = CH[chunk_of(x * .99)]; hero = k in (4, 5, 6); LOW[0] = not hero; FAR[0] = False; partition(x, hero); side_partition(x, hero); ceiling_joint(x, hero)
  # conduit and grab rail along the aisle
  for c, (x0, x1) in dict(A=(-9., -1.8), M=(-1.8, 1.8), B=(1.8, 9.)).items():
      CUR = CH[c]; LOW[0] = c != 'M'; n = int((x1 - x0) / .45)
      for y in (-.375, -1.02): rbox((x1 - x0, .052, .030), ((x0 + x1) / 2, y, CEIL - .016), CEILM, .006, 1, (n, 1, 1))
      for y in (-.47, -.93): tubep([(x, y, 2.20) for x in np.linspace(x0, x1, n + 1)], .0125, RAIL, 10 if c == 'M' else 6, cap=False)
      for x in np.arange(x0 + .45, x1, .9): [tubep([(x, y, 2.20), (x, y, CEIL)], .008, RAIL, 6) for y in (-.47, -.93)]; [cyl_((x, y, 2.20), .017, .03, RAIL, 10, 'X') for y in (-.47, -.93)]
  for c, s in (('B', 1), ('A', -1)):
      CUR = CH[c]
      LOW[0] = True
      with at(sx=s): shell_slice(9.0, XA, False); end_module(); ceiling_joint(10.45, False)
      E = 'F' if s > 0 else 'R'
      for sg in (-1, 1):
          S = 'L' if sg > 0 else 'R'; opened = (E, S) == ('F', 'R') or (E, S) == ('R', 'L'); hx = s * (LHB['door_x'] + LHB['door_w'] / 2 - .02)
          rot = (0, 0, (math.pi if s > 0 else 0) + (0 if not opened else (sg * s * math.radians(88))))
          def local(): door_leaf(LHB['door_w'] - .04, 1.93)
          node(f'door_{E}_{S}', (hx, sg * (W + .02), .012), local, dict(swing_axis='y', state='open' if opened else 'closed'), rot)

  # ---- life in the bays
  CUR = CH['M']; LOW[0] = False
  with at(bx(5)):
      bottle((.252, W - .095, .610)); tiffin((-.62, 1.28, .478)); newspaper((-.52, .62, .492), (0, 0, .25)); backpack((-.80, .95, .115), (0, math.pi / 2, .15)); suitcase((.86, .55, .105), (0, -math.pi / 2, 0)); duffel((-.60, .15, .005), (0, 0, .06)); chappal((-.12, .92, .002), .3)
      folded_blanket((.62, 1.18, .478), rot=(0, 0, .08)); pillow((.60, 1.20, .575), (0, 0, .1)); hanging_bag((.70 - .027, W - .072, 1.505)); phone((.70, -W + .036, .800), (0, 0, math.pi / 2)); biscuit((-.10, W - .13, .706), (0, 0, .5)); bottle((.232, -W + .095, .610), rot=(0, 0, 2))
      cloth_drape([(.36, .92, 1.46), (.335, .92, 1.695), (.42, .92, 1.700), (.66, .92, 1.698)], .46, 'gamcha', 5, .010, 30); duffel((.62, .10, 1.695), (0, 0, .05), BAG3, .50); backpack((-.82, -1.27, .115), (0, math.pi / 2, .08), BAG2)
  with at(bx(6)):
      backpack((.80, 1.0, .115), (0, -math.pi / 2, .1), BAG3); duffel((-.60, .85, .005), (0, 0, 0), BAG, .55); suitcase((-.86, .18, .105), (0, math.pi / 2, 0)); chappal((.14, .60, .002), -.4, DRK); bottle((.252, W - .095, .610)); newspaper((.10, W - .16, .705), (0, 0, 1.4)); pillow((-.60, 1.18, 1.69)); folded_blanket((-.60, .55, 1.690)); hanging_bag((-.70 + .027, W - .072, 1.505), BAG2); tiffin((.60, 1.30, .478)); cloth_drape([(-.36, -.0, 1.40), (-.335, 0, 1.695), (-.42, 0, 1.70), (-.6, 0, 1.698)], .40, 'blanket', 4, .012, 24, (0, 1, 0), 2.)
      duffel((.58, -1.27, .005), (0, 0, 1.57), BAG2, .42)
  for b in (1, 2, 3, 4, 7, 8, 9, 10):
      CUR = CH[chunk_of(bx(b))]; LOW[0] = True
      with at(bx(b)):
          r = lambda a=.1: float(rng.uniform(-a, a)); k = b % 4
          duffel((-.60, .95 + r(), .008), (0, 0, r()), (BAG, BAG2, BAG3)[b % 3]); (suitcase((.86, .40 + r(), .105), (0, -math.pi / 2, r())) if k in (1, 2) else backpack((.80, .40 + r(), .115), (0, -math.pi / 2, r())))
          if k != 2: folded_blanket((.60, .9 + r(.3), 1.690)); pillow((.60, 1.22, 1.69))
          if k in (1, 3): cloth_drape([(.36, .5, 1.42), (.335, .5, 1.695), (.42, .5, 1.700), (.62, .5, 1.698)], .42, 'gamcha' if k == 1 else 'blanket', 4, .011, 14, seed=b)
          if k in (0, 2): hanging_bag((.70 - .027, W - .072, 1.505), (BAG3, BAG)[b % 2])
          bottle((.252, W - .095, .610), hero=False); chappal((r(.1), .5 + r(.3), .002), r(.8), (LEA, DRK, BAG)[b % 3])

# ------------------------------------------------------------------ to meshes
def to_obj(B, name, origin=(0, 0, 0)):
    v = np.concatenate(B.v) - np.array(origin); q = np.concatenate(B.q); t = np.concatenate(B.t); qm = np.concatenate(B.qm); tm = np.concatenate(B.tm); uv = np.concatenate(B.uv); d = np.concatenate(B.d); me = bpy.data.meshes.new(name); nq, nt_ = len(q), len(t); loops = np.concatenate([q.ravel(), t.ravel()]).astype(np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(nq + nt_); me.polygons.foreach_set('loop_start', np.concatenate([np.arange(nq) * 4, nq * 4 + np.arange(nt_) * 3]).astype(np.int32))
    mi = np.concatenate([qm, tm]); used = np.unique(mi); remap = np.zeros(len(ML), np.int32); remap[used] = np.arange(len(used)); [me.materials.append(ML[i]) for i in used]; me.polygons.foreach_set('material_index', remap[mi].astype(np.int32)); me.update(calc_edges=True)
    n = np.empty((nq + nt_) * 3, np.float32); me.polygons.foreach_get('normal', n); n = abs(n.reshape(-1, 3)); ax = np.repeat(n.argmax(1), np.concatenate([np.full(nq, 4), np.full(nt_, 3)])); w = v[loops] + np.array(origin); U = np.where((ax == 0)[:, None], w[:, [1, 2]], np.where((ax == 1)[:, None], w[:, [0, 2]], w[:, [0, 1]])); rx = np.isin(np.repeat(mi, np.concatenate([np.full(nq, 4), np.full(nt_, 3)])), (MID[REX], MID[PIPE])); U[rx] *= 3.5   # finer leather grain than the set's own scale
    own = uv[loops]; ok = ~np.isnan(own[:, 0]); U[ok] = own[ok]
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', U.astype(np.float32).ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(48)); a = me.attributes.new('dirt', 'FLOAT', 'POINT'); a.data.foreach_set('value', d.astype(np.float32)); me.validate()
    o = link(bpy.data.objects.new(name, me)); mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=60); return to_mesh(o)
def empty(name, loc, parent=None, extras=None, rot=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None)); e.empty_display_size = .1; e.location = loc; e.rotation_euler = rot; e.parent = parent
    for k, val in (extras or {}).items(): e[k] = val
    return e
UP = Vector((0, 0, FL)); MESH = []
def build_nodes():
    """Static chunks, moving parts at their hinges."""
    static = empty('static', UP)
    for k, B in CH.items(): o = to_obj(B, f'static_{k}'); o.parent = static; MESH.append(o)
    for name, org, B, ex, rot, par, loc in NODES:
        if par == 'axis': p = empty(name.replace('blades', 'axis'), org + UP, rot=rot); e = empty(name, (0, 0, 0), p, ex)
        else: e = empty(name, org + UP, None, ex, rot or (0, 0, 0))
        o = to_obj(B, 'mesh_' + name, (0, 0, 0) if loc else org); o.parent = e; MESH.append(o)
if MAIN:
  build_nodes()
  for b in HERO:
      X = bx(b); empty(f'cup_spot_{b}', Vector((X + .06, W - .20, .706)) + UP); empty(f'cup_spot_{b}_R', Vector((X + .03, -W + .19, .706)) + UP)
      for S, sg in (('L', 1), ('R', -1)):   # eye of a passenger with their back to the rear partition, turned to the glass; three.js cameras look along local -Z
          eye = Vector((X - .47, sg * (W - .40), 1.17)); tgt = Vector((X + .35, sg * (W + .9), 1.10)); empty(f'seat_window_{b}_{S}', eye + UP, None, dict(eye_above_floor=1.17), ((tgt - eye).to_track_quat('-Z', 'Y') @ Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_quaternion()).to_euler())
  bpy.context.view_layer.update()
  for k in CH: print('TRIS', k, tris([bpy.data.objects[f'static_{k}']]))
  print('TRIS total', tris(MESH))
  if '--stat' in sys.argv:
      for (k, l), (n, t) in sorted(USE.items(), key=lambda x: -x[1][1]): print(f'USE {k:16s} {"low" if l else "HERO"} n={n:4d} each={t // n:6d} total={t}')
      for k, B in CH.items():
          cnt = np.bincount(np.concatenate(B.qm), minlength=len(ML)) * 2 + np.bincount(np.concatenate(B.tm), minlength=len(ML)); print(k, {ML[i].name: int(c) for i, c in enumerate(cnt) if c})

# ------------------------------------------------------------------ light
LK = 1.0; SEAT_LAMP = .78   # lamp irradiance on a lower berth after normalising
def add_lights(scale=1.):
    for X, y, L, ax, p in LIGHTS: lamp('AREA', (X, y, CEIL - .075 + FL), 9 * p * scale, (1, .95, .86), L if ax == 'X' else .12, (0, 0, 0), .12 if ax == 'X' else L)
    for s in (-1, 1): [lamp('AREA', (s * x, y, CEIL - .09 + FL), 6 * L / .6 * scale, (1, .95, .86), L, (0, 0, 0), .12) for x, y, L in END_LAMPS]
def repair(objs):
    """Ends of long trims sit inside other parts and bake black, then darken the whole strip. Give such vertices the light of their lit neighbours."""
    from mathutils import kdtree
    pts, col = [], []
    for o in objs:
        n = len(o.data.vertices); c = np.empty(n * 4, np.float32); o.data.color_attributes[BAKE_ATTR].data.foreach_get('color', c); w = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', w); M4 = np.array(o.matrix_world); pts.append(w.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]); col.append(c.reshape(-1, 4))
    L = np.concatenate(col)[:, :3].max(1) ** 2; thr = np.percentile(L, 60) * .10; A = np.concatenate(pts); C = np.concatenate(col); lit = np.nonzero(L > thr)[0]; kd = kdtree.KDTree(len(lit))
    for i in lit: kd.insert(A[i], i)
    kd.balance(); fixed = 0
    for o, p, c in zip(objs, pts, col):
        for i in np.nonzero(c[:, :3].max(1) ** 2 <= thr)[0]:
            f = kd.find_n(p[i], 5)
            if f[0][2] < .30: v = C[[k[1] for k in f]].mean(0) * (.85 if f[0][2] < .1 else .6); c[i] = np.maximum(c[i], v); fixed += 1
        o.data.color_attributes[BAKE_ATTR].data.foreach_set('color', c.ravel())
    print('REPAIR', fixed, 'of', len(A))
def finish_bake(objs, gain=None):
    """Lift daylight for a readable room, add grime at the floor and under the berths (stored in the light, so it needs no texture)."""
    ref = bpy.data.objects['static_M']; rc = np.empty(len(ref.data.vertices) * 4, np.float32); ref.data.color_attributes[BAKE_ATTR].data.foreach_get('color', rc); rc = rc.reshape(-1, 4); rv = np.empty(len(rc) * 3, np.float32); ref.data.vertices.foreach_get('co', rv); rv = rv.reshape(-1, 3)
    seat = (rv[:, 2] > .46) & (rv[:, 2] < .50) & (abs(rv[:, 1]) < 1.5); kl = gain or SEAT_LAMP / max(float(np.median(rc[seat, 1] ** 2 * 4)), 1e-4); ks = max(float(np.percentile(rc[:, 3], 96)), 1e-3); print('LIGHT gain lamp', round(kl, 3), 'sky p96', round(ks, 3), 'sky median', round(float(np.median(rc[:, 3])), 3))
    for o in objs:
        me = o.data; n = len(me.vertices); c = np.empty(n * 4, np.float32); at_ = me.color_attributes[BAKE_ATTR].data; at_.foreach_get('color', c); c = c.reshape(-1, 4); w = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', w); M4 = np.array(o.matrix_world); w = w.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]; x, y, z = w[:, 0], w[:, 1], w[:, 2] - FL
        g = .5 + .5 * noise(x * 3, y * 3, z * 3, 1.7); g2 = .5 + .5 * noise(x * 11, y * 11, z * 9, 1.3); low = np.clip(1 - z / .45, 0, 1) ** 1.5; f = 1 - low * (.18 + .22 * g + .10 * g2)
        fl = z < .006; aisle = np.exp(-((y + .69) / .22) ** 2); f = np.where(fl, 1 - .30 * g2 * (1 - aisle) - .12 * g - .22 * np.clip((abs(y) - 1.35) / .15, 0, 1), f)
        top = np.clip((z - 2.2) / .12, 0, 1); f = f * (1 - .10 * top * g)
        sill = np.exp(-((z - SILL + .05) / .10) ** 2) * (abs(y) > W - .06); f = f * (1 - .20 * sill * g2)
        c[:, :3] = np.clip(c[:, :3] * np.sqrt(f * kl)[:, None], 0, 1); c[:, 3] = np.clip(np.power(np.clip(c[:, 3] / ks, 0, 1), .47) * .98, 0, 1) * f; at_.foreach_set('color', c.ravel()); me.update()
        a = me.attributes.get('dirt'); a and me.attributes.remove(a)
        print('BAKE', o.name, 'lamp', np.round(np.percentile(c[:, 1] ** 2 * 4, (10, 50, 90)), 2), 'sky', np.round(np.percentile(c[:, 3], (10, 50, 90)), 2)) if o.name.startswith('static') else None
if MAIN:
  if '--nobake' not in sys.argv:
      add_lights(LK); bake_light(MESH, samples=28 if FAST else 48, lamp_gain=.3, smooth_iters=2); bpy.ops.wm.save_as_mainfile(filepath=f'{PREV}/int_sleeper_baked.blend'); repair(MESH); finish_bake(MESH)
      for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
  export('int_sleeper')
  if '--prev' in sys.argv:
      add_lights(); vs = dict(seat=((-1.37, 1.10, 2.47), (.6, -.3, 2.25), 22), up=((-1.2, -.5, 2.4), (-.7, .9, 3.2), 20), aisle=((-3.6, -.7, 2.85), (4, -.62, 2.35), 24))
      for k, (e, t, l) in vs.items(): preview(f'int_sleeper_{k}', e, t, 'day', l, (960, 600), 24)
