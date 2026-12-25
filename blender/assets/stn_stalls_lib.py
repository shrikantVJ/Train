"""Geometry builder for stn_stalls: collects primitives into one mesh per part (fast, few draw calls).
Material keys: names in MATS, or '@x' (matte) / '!x' (glossy) where x is an atlas swatch or picture. Customer side faces -Y."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
from kit import *
from contextlib import contextmanager
import stn_stalls_atlas as AT
RECT = {}; IMG = [None]; T = 2 * math.pi; rnd = random.Random(22102)
MATS = dict(
    steel=('T_steel_brushed__sheet', (.80, .80, .81), .3, 1), steelw=('T_steel_worn__frame', (.62, .62, .63), .45, 1), alu=('T_aluminium__pot', (.82, .82, .83), .36, 1),
    red=('T_painted_metal__red', '#a3211b', .45, 0), blue=('T_painted_metal__blue', '#1d4f94', .45, 0), cream=('T_painted_metal__cream', '#e6dabd', .5, 0), green=('T_painted_metal__green', '#1f6a40', .45, 0), grey=('T_painted_metal__grey', '#8b9094', .5, 0), white=('T_painted_metal__white', '#e4e4df', .45, 0), dark=('T_painted_metal__dark', '#26282b', .5, 0), yellow=('T_painted_metal__yellow', '#e2a51c', .45, 0),
    wood=('T_wood_varnished__stall', '#9a5c30', .4, 0), plank=('T_wood_planks__cart', '#b08a5c', .7, 0), granite=('T_granite__counter', '#8d8a88', .22, 0), rubber=('T_rubber__tyre', '#1c1c1c', .8, 0), iron=('T_cast_iron_grime__stove', '#3a3836', .7, .6), plaster=('T_plaster__wall', '#dfd3b4', .8, 0), dado=('T_painted_metal__dado', '#7c4a35', .5, 0), tile=('T_platform_tile__sill', '#a9a294', .5, 0), fabric=('T_fabric__jute', '#b8996a', .9, 0), fabw=('T_fabric__cotton', '#d8cfba', .9, 0),
    brass=('BRASS', (.78, .55, .22), .28, 1), chrome=('CHROME', (.86, .87, .88), .12, 1), wire=('WIRE_dark', (.03, .03, .035), .5, 0), copper=('FLAME_steel', (.42, .36, .34), .4, 1))
GL = dict(glass=(.9, .97, .95), jar=(.88, .95, .92), pet=(.75, .9, 1.))
EM = dict(bulb=((1, .62, .25), 5.), tube=((.93, .97, 1), 4.), ember=((1, .22, .03), 3.), ledr=((1, .08, .03), 3.), ledg=((.1, 1, .3), 3.))
def init():
    p, r = AT.build(); RECT.update(r); IMG[0] = bpy.data.images.load(p); IMG[0].pack()
def atlas_mat(name, rough, emit=0., coat=0.):
    m = mat(name, (1, 1, 1), rough, coat=coat)
    if m.get('ok'): return m
    m['ok'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = IMG[0]; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if emit: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
def getmat(k):
    if k[0] == '@': return atlas_mat('LABEL_matte', .62)
    if k[0] == '!': return atlas_mat('LABEL_gloss', .24)
    if k[0] == '~': return atlas_mat('EMIT_sign', .35, .85)
    if k[0] == '^': return atlas_mat('EMIT_led', .25, 2.4)
    if k[0] == '%': return atlas_mat('CLAY', .88)
    if k[0] == '&': return atlas_mat('TEA_surface', .05)
    if k in GL: return mat('GLASS_' + k, GL[k], .04, transmission=.95, alpha=.22 if k != 'pet' else .28)
    if k in EM: return mat('EMIT_' + k, EM[k][0] if k != 'tube' else (.95, .95, .95), .4, emit=EM[k][0], emit_strength=EM[k][1])
    n, c, r, me = MATS[k]; return mat(n, c, r, me)
TEXED = '@!~^%&'
def mx(at=(0, 0, 0), rot=(0, 0, 0), s=None): m = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4(); return m @ Matrix.Diagonal((*s, 1)) if s else m
_bc = {}
class P:
    def __init__(s, name): s.name = name; s.V = []; s.n = 0; s.F = []; s.FM = []; s.UV = []; s.mats = {}; s.M = Matrix(); s.kids = []; s.empt = []; s.uvk = 1.
    @contextmanager
    def at(s, at=(0, 0, 0), rot=(0, 0, 0), sc=None):
        o = s.M; s.M = o @ mx(at, rot, (sc,) * 3 if isinstance(sc, (int, float)) else sc)
        try: yield s
        finally: s.M = o
    def add(s, v, f, m, uv=None, metric=None, M=None):
        """v points, f faces, uv per-loop 0..1 lists, metric per-loop metres (for tiling sets)."""
        M = s.M @ M if M is not None else s.M; v = np.asarray(v, float).reshape(-1, 3); A = np.array(M); w = v @ A[:3, :3].T + A[:3, 3]; b = s.n; s.V.append(w); s.n += len(w); mi = s.mats.setdefault(m, len(s.mats)); flip = M.determinant() < 0
        rc = None
        if m[0] in TEXED: k = m[1:]; rc = RECT['sw_' + k] if 'sw_' + k in RECT else RECT[k]; sw = 'sw_' + k in RECT
        for i, q in enumerate(f):
            if rc:
                if sw or uv is None: L = [((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2)] * len(q)
                else: L = [(rc[0] + (rc[2] - rc[0]) * min(1, max(0, a)), rc[1] + (rc[3] - rc[1]) * min(1, max(0, c))) for a, c in uv[i]]
            elif metric is not None: L = [(a * s.uvk, c * s.uvk) for a, c in metric[i]]
            else:
                p0, p1, p2 = w[q[0]], w[q[1]], w[q[2]]; e, g = p1 - p0, p2 - p0; nn = (abs(e[1] * g[2] - e[2] * g[1]), abs(e[2] * g[0] - e[0] * g[2]), abs(e[0] * g[1] - e[1] * g[0])); ax = nn.index(max(nn)); u, t = ((1, 2), (0, 2), (0, 1))[ax]; L = [(w[k][u] * s.uvk, w[k][t] * s.uvk) for k in q]
            q = [b + k for k in q]
            if flip: q = q[::-1]; L = L[::-1]
            s.F.append(q); s.FM.append(mi); s.UV.extend(L)
    def box(s, size, at, m, b=.004, rot=(0, 0, 0), face=None):
        """Bevelled box. face: picture key to put on the -Y side."""
        x, y, z = (k / 2 for k in size); b = min(b, x * .49, y * .49, z * .49)
        if b <= 0:
            v = [(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        else:
            v = []; idx = {}
            for i in (-1, 1):
                for j in (-1, 1):
                    for k in (-1, 1):
                        for a in range(3): idx[i, j, k, a] = len(v); v.append((i * (x - (b if a != 0 else 0)), j * (y - (b if a != 1 else 0)), k * (z - (b if a != 2 else 0))))
            I = idx; f = []
            for g in (-1, 1):
                q = [I[g, -1, -1, 0], I[g, 1, -1, 0], I[g, 1, 1, 0], I[g, -1, 1, 0]]; f.append(q if g > 0 else q[::-1]); q = [I[-1, g, -1, 1], I[1, g, -1, 1], I[1, g, 1, 1], I[-1, g, 1, 1]]; f.append(q if g < 0 else q[::-1]); q = [I[-1, -1, g, 2], I[1, -1, g, 2], I[1, 1, g, 2], I[-1, 1, g, 2]]; f.append(q if g > 0 else q[::-1])
            for g in (-1, 1):
                for h in (-1, 1):
                    q = [I[-1, g, h, 1], I[1, g, h, 1], I[1, g, h, 2], I[-1, g, h, 2]]; f.append(q if g * h < 0 else q[::-1]); q = [I[g, -1, h, 0], I[g, 1, h, 0], I[g, 1, h, 2], I[g, -1, h, 2]]; f.append(q if g * h > 0 else q[::-1]); q = [I[g, h, -1, 0], I[g, h, 1, 0], I[g, h, 1, 1], I[g, h, -1, 1]]; f.append(q if g * h < 0 else q[::-1])
                    for k in (-1, 1): q = [I[g, h, k, 0], I[g, h, k, 1], I[g, h, k, 2]]; f.append(q if g * h * k > 0 else q[::-1])
        uv = [[(v[k][0] / (2 * x) + .5, v[k][2] / (2 * z) + .5) if abs(v[q[0]][1] - v[q[1]][1]) + abs(v[q[1]][1] - v[q[2]][1]) < 1e-6 or 1 else (0, 0) for k in q] for q in f]
        s.add(v, f, m, uv, None, mx(at, rot))
        if face: s.quad((at[0], at[1] - y - .0008, at[2]) if rot == (0, 0, 0) else tuple(mx(at, rot) @ Vector((0, -y - .0008, 0))), 2 * x - 2 * b, 2 * z - 2 * b, face, rot)
    def quad(s, at, w, h, m, rot=(0, 0, 0), nx=1, ny=1, fn=None, back=None, crop=(0, 0, 1, 1)):
        """Sheet in local XZ facing -Y. fn(u, v) -> (dx, dy, dz)."""
        v = []
        for j in range(ny + 1):
            for i in range(nx + 1): a, c = i / nx, j / ny; d = fn(a, c) if fn else (0, 0, 0); v.append(((a - .5) * w + d[0], d[1], (c - .5) * h + d[2]))
        f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; g = lambda k: ((k % (nx + 1)) / nx, (k // (nx + 1)) / ny); c0 = crop; uv = [[(c0[0] + (c0[2] - c0[0]) * g(k)[0], c0[1] + (c0[3] - c0[1]) * g(k)[1]) for k in q] for q in f]; me = [[(a * w, c * h) for a, c in q] for q in uv]
        s.add(v, f, m, uv, me, mx(at, rot))
        if back: s.add([(x, y + .0006, z) for x, y, z in v], [q[::-1] for q in f], back, [[(1 - a, c) for a, c in q][::-1] for q in uv], [q[::-1] for q in me], mx(at, rot))
    def lathe(s, prof, m, at=(0, 0, 0), rot=(0, 0, 0), seg=24, disp=None, rep=1, arc=T):
        """Revolve (r, z) points, outside on the right when going up. disp(angle, i, r, z) -> dr."""
        n = len(prof); v = []; full = abs(arc - T) < 1e-6; cols = seg if full else seg + 1
        for c in range(cols):
            a = arc * c / seg; ca, sa = math.cos(a), math.sin(a)
            for i, (r, z) in enumerate(prof): q = r + (disp(a, i, r, z) if disp else 0); v.append((q * ca, q * sa, z))
        L = [0.]
        for i in range(1, n): L.append(L[-1] + math.dist(prof[i], prof[i - 1]))
        R0 = max(r for r, _ in prof); f = []; uv = []; me = []
        for c in range(seg):
            d = (c + 1) % cols
            for i in range(n - 1):
                q = [c * n + i, d * n + i, d * n + i + 1, c * n + i + 1]; u = [(c / seg, L[i] / L[-1]), ((c + 1) / seg, L[i] / L[-1]), ((c + 1) / seg, L[i + 1] / L[-1]), (c / seg, L[i + 1] / L[-1])]
                if prof[i][0] < 1e-6: q.pop(1); u.pop(1)
                elif prof[i + 1][0] < 1e-6: q.pop(2); u.pop(2)
                f.append(q); uv.append([((a * rep) % 1.0000001 if rep > 1 else a, b) for a, b in u]); me.append([(a * R0 * arc, b * L[-1]) for a, b in u])
        s.add(v, f, m, uv, me, mx(at, rot))
    def cyl(s, r, h, at, m, rot=(0, 0, 0), seg=20, r2=None, b=.0): r2 = r if r2 is None else r2; s.lathe([(0, -h / 2), (r - b, -h / 2)] + ([(r, -h / 2 + b), (r2, h / 2 - b)] if b else [(r2, h / 2)]) + ([(r2 - b, h / 2)] if b else []) + [(0, h / 2)], m, at, rot, seg)
    def tube(s, pts, r, m, seg=8, closed=False, cap=True):
        """r is a number or f(t)."""
        p = [Vector(q) for q in pts]; n = len(p); up = None; v = []; L = 0.; Ls = []
        for i in range(n):
            a, b = p[(i - 1) % n if closed else max(0, i - 1)], p[(i + 1) % n if closed else min(n - 1, i + 1)]; t = (b - a).normalized()
            if up is None: up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
            up = (up - t * up.dot(t)).normalized(); sd = t.cross(up); q = r(i / max(1, n - 1)) if callable(r) else r; L += (p[i] - p[i - 1]).length if i else 0; Ls.append(L)
            for k in range(seg): a = T * k / seg; v.append(tuple(p[i] + (sd * math.cos(a) + up * math.sin(a)) * q))
        f = []; me = []; rr = r(0) if callable(r) else r
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for k in range(seg): l = (k + 1) % seg; f.append((i * seg + k, j * seg + k, j * seg + l, i * seg + l)); y0, y1 = Ls[i], Ls[j] if j else Ls[i] + .1; me.append([(k * T * rr / seg, y0), (k * T * rr / seg, y1), ((k + 1) * T * rr / seg, y1), ((k + 1) * T * rr / seg, y0)])
        if cap and not closed: f += [tuple(range(seg)), tuple((n - 1) * seg + k for k in range(seg))[::-1]]; me += [[(0, 0)] * seg] * 2
        s.add(v, f, m, [[(a % 1, b % 1) for a, b in q] for q in me], me)
    def ell(s, at, r, m, nu=10, nv=7, rot=(0, 0, 0), nz=0., prof=None):
        """Ellipsoid; nz = lumpiness; prof(t) scales the radius from pole (0) to pole (1)."""
        r = (r,) * 3 if isinstance(r, (int, float)) else r; ph = rnd.uniform(0, 9); pr = [(math.sin(math.pi * i / nv) * (prof(i / nv) if prof else 1), -math.cos(math.pi * i / nv)) for i in range(nv + 1)]
        d = (lambda a, i, q, z: q * nz * (math.sin(a * 3 + ph + z * 4) * .6 + math.sin(a * 5 - ph + z * 7) * .4)) if nz else None;
        with s.at(at, rot, r): s.lathe(pr, m, seg=nu, disp=d)
    def ext(s, prof, length, m, at=(0, 0, 0), rot=(0, 0, 0)):
        """Extrude a (y, z) outline along X, counter-clockwise seen from +X."""
        n = len(prof); v = [(x, a, b) for x in (-length / 2, length / 2) for a, b in prof]; f = [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; f = [q[::-1] for q in f]; f += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; s.add(v, f, m, None, None, mx(at, rot))
    def empty(s, name, at): s.empt.append((name, tuple(s.M @ Vector(at))))
    def kid(s, name): k = P(name); k.M = s.M.copy(); s.kids.append(k); return k
    # ---- finish
    def mesh(s, hero=False):
        glass = {i for k, i in s.mats.items() if k in GL}; V = np.concatenate(s.V); keys = list(s.mats); out = []; pos = 0; st = []
        for q in s.F: st.append(pos); pos += len(q)
        for tag, sel in (('', [i for i, m in enumerate(s.FM) if m not in glass]), ('_glass', [i for i, m in enumerate(s.FM) if m in glass])):
            if not sel: continue
            used = sorted({k for i in sel for k in s.F[i]}); mp = {k: j for j, k in enumerate(used)}; me = bpy.data.meshes.new(s.name + '_mesh' + tag); me.from_pydata(V[used].tolist(), [], [[mp[k] for k in s.F[i]] for i in sel]); ms = []; idx = []
            for i in sel:
                g = getmat(keys[s.FM[i]])
                if g not in ms: ms.append(g)
                idx.append(ms.index(g))
            for g in ms: me.materials.append(g)
            me.polygons.foreach_set('material_index', idx); uv = me.uv_layers.new(name='UVMap'); fl = [c for i in sel for u in s.UV[st[i]:st[i] + len(s.F[i])] for c in u]; uv.data.foreach_set('uv', fl); me.update(); assert not me.validate(verbose=False) or 1
            o = link(bpy.data.objects.new(me.name, me)); (densify(o, .24) if not hero else 0); smooth_angle(o, 50 if not hero else 58)
            if not tag and not hero: mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); select([o]); bpy.ops.object.convert(target='MESH')
            out.append(o)
        return out
    # ---- small goods shared by the stalls
    def bolt(s, at, r=.006, m='steelw', rot=(math.pi / 2, 0, 0)): s.lathe([(r, 0), (r * .8, r * .55), (0, r * .75)], m, at, rot, 6)
    def packet(s, at, w, h, m, rot=(0, 0, 0), d=.022, nx=4, ny=6):
        k = rnd.uniform(.8, 1.2); q = rnd.uniform(-1, 1); g = lambda sg: (lambda u, v: (math.sin(v * 9 + q) * .0015, sg * d * k * (max(0, math.sin(math.pi * u)) ** .6) * (max(0, math.sin(math.pi * min(1, max(0, (v - .05) / .9)))) ** .5) + .0012 * math.sin(u * 19 + v * 7 + q), 0)); s.quad(at, w, h, m, rot, nx, ny, g(-1)); M = mx(at, rot) @ mx((0, 0, 0), (0, 0, math.pi))
        s.quad(tuple(M.translation), w, h, m, tuple(M.to_euler()), nx, ny, g(-1))
    def jar(s, at, r, h, fill, lid='red', lab=None):
        s.lathe([(r * .92, 0), (r, .008), (r, h * .8), (r * .8, h * .9), (r * .8, h * .93)], 'jar', at, seg=20); s.lathe([(0, h * .92), (r * .84, h * .92), (r * .84, h), (r * .78, h * 1.02), (0, h * 1.02)], '!' + lid, at, seg=20)
        n = int(h * .72 / .012); x, y, z = at
        if fill == 'bis':
            for a in range(4):
                q = a * T / 4 + .4; cx, cy = x + r * .52 * math.cos(q), y + r * .52 * math.sin(q)
                for i in range(int(n * .72) - rnd.randint(0, 3)): s.cyl(r * .39, .0135, (cx + rnd.uniform(-.002, .002), cy + rnd.uniform(-.002, .002), z + .012 + i * .0165), '@f_biscuit', (rnd.uniform(-.06, .06), 0, 0), 8)
        else:
            for i in range(int(46 * (r / .065) ** 2 * h / .2)): a, q = rnd.uniform(0, T), r * .82 * math.sqrt(rnd.uniform(.35, 1)); s.ell((x + q * math.cos(a), y + q * math.sin(a), z + rnd.uniform(.012, h * .68)), (.012, .009, .009), '!' + rnd.choice(fill), 6, 4, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
        if lab: s.lathe([(r * 1.012, h * .25), (r * 1.012, h * .58)], '!' + lab, at, (0, 0, -math.pi / 2 - .75), 8, arc=1.5)
    def bottle(s, at, lab, cap='white', h=.24, r=.033, liq=None, seg=14):
        s.lathe([(r * .8, 0), (r, .008), (r, h * .28), (r * .93, h * .31), (r, h * .34), (r, h * .62), (r * .9, h * .72), (r * .42, h * .88), (r * .42, h * .93)], '!' + liq if liq else 'pet', at, seg=seg); s.cyl(r * .5, h * .07, (at[0], at[1], at[2] + h * .955), '!' + cap, seg=10); s.lathe([(r * 1.02, h * .35), (r * 1.02, h * .6)], '!' + lab, at, (0, 0, math.pi / 2 + rnd.uniform(-.4, .4)), seg, rep=2)
    def can(s, at, lab, r=.031, h=.115, seg=14): s.lathe([(0, .003), (r * .7, .003), (r * .78, 0), (r, .01)], 'alu', at, seg=seg); s.lathe([(r, .01), (r, h - .012)], '!' + lab, at, (0, 0, math.pi / 2 + rnd.uniform(-.5, .5)), seg, rep=2); s.lathe([(r, h - .012), (r * .84, h - .002), (r * .84, h), (r * .78, h), (r * .76, h - .004), (0, h - .004)], 'alu', at, seg=seg)
    def cupstack(s, at, n, seg=18):
        """Nested paper cups, mouths up."""
        s.lathe([(0, .004), (.0225, .004), (.025, 0), (.035, .072)], '@cup', at, seg=seg)
        for i in range(n): z = at[2] + .072 + i * .0065; s.lathe([(.0345, -.001), (.0366, .0002), (.0372, .0018), (.036, .0034), (.0342, .003), (.0325, -.004)], '@white', (at[0], at[1], z), seg=seg)
        s.lathe([(.0335, 0), (.025, -.066), (0, -.066)][::-1], '@white', (at[0], at[1], at[2] + .072 + (n - 1) * .0065), seg=seg)
    def kulhads(s, at, seg=14): s.lathe([(0, .002), (.02, 0), (.0225, .002), (.027, .03), (.034, .066), (.035, .07), (.0335, .0725), (.0315, .07), (.025, .03), (.019, .008), (0, .006)], '%clay', at, (0, 0, rnd.uniform(0, 6)), seg)
    def samosa(s, at, sz=.036, rot=None):
        rot = rot or (rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(0, 6)); n = 9; v = []; rows = [(1., 0), (1.06, .16), (.86, .42), (.52, .76), (.16, 1.06), (0, 1.14)]
        for r, z in rows:
            for k in range(n): a = T * k / n; c = r * (.72 + .3 * abs(math.cos(1.5 * a)) ** 1.4); v.append((sz * c * math.cos(a), sz * c * .82 * math.sin(a), sz * z * 1.25))
        f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(rows) - 1) for k in range(n)] + [tuple(range(n))[::-1]]; g = lambda k: (.5 + v[k][0] / sz * .4, .5 + v[k][1] / sz * .3 + v[k][2] / sz * .12); s.add(v, f, '@f_samosa', [[g(k) for k in q] for q in f], None, mx(at, rot))
    def vada(s, at, r=.026): s.ell(at, (r, r, r * .84), '@f_vada', 10, 6, (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 6)), .07)
    def pav(s, at, nx=3, ny=2, w=.062, h=.044):
        for i in range(nx):
            for j in range(ny):
                pr = [(.80, 0), (.99, .1), (1., .45), (.94, .72), (.7, .93), (.35, 1.), (0, 1.01)]; n = 12; v = []
                for r, z in pr[:-1]:
                    for k in range(n): a = T * k / n; c, q = math.cos(a), math.sin(a); e = .5; v.append((w * .505 * r * math.copysign(abs(c) ** e, c), w * .505 * r * math.copysign(abs(q) ** e, q), h * z))
                v.append((0, 0, h * 1.01)); f = [(l * n + k, l * n + (k + 1) % n, (l + 1) * n + (k + 1) % n, (l + 1) * n + k) for l in range(5) for k in range(n)] + [(5 * n + k, 5 * n + (k + 1) % n, 6 * n) for k in range(n)]; s.add(v, f, '@f_pav', [[(.1 + .8 * (k % n) / n, min(.98, v[k][2] / h)) for k in q] for q in f], None, mx((at[0] + (i - (nx - 1) / 2) * w, at[1] + (j - (ny - 1) / 2) * w, at[2]), (0, 0, rnd.uniform(-.02, .02))))
    def pile(s, at, fn, r, nx, ny, lv, dz=None):
        """Pyramid of round things: fn(at)."""
        for l in range(lv):
            for i in range(nx - l):
                for j in range(ny - l):
                    if l < lv - 1 and 1 < i < nx - l - 2 and 1 < j < ny - l - 2: continue
                    fn((at[0] + (i - (nx - l - 1) / 2) * r * 2 + rnd.uniform(-.1, .1) * r, at[1] + (j - (ny - l - 1) / 2) * r * 2 + rnd.uniform(-.1, .1) * r, at[2] + r + l * (dz or r * 1.45)))
    def tray(s, at, w, d, m='steel', h=.022): x, y, z = at; t = .0025; s.box((w, d, t), (x, y, z + t / 2), m, 0); [s.box((w, t, h), (x, y + q * (d / 2), z + h / 2), m, .001, (q * -.25, 0, 0)) for q in (-1, 1)]; [s.box((t, d, h), (x + q * (w / 2), y, z + h / 2), m, .001, (0, q * .25, 0)) for q in (-1, 1)]
    def frame(s, x0, x1, y0, y1, z0, z1, m='steel', t=.016):
        """Square-tube edges of a showcase."""
        for x in (x0, x1):
            for y in (y0, y1): s.box((t, t, z1 - z0), (x, y, (z0 + z1) / 2), m, .002)
        for z in (z0 + t / 2, z1 - t / 2):
            for y in (y0, y1): s.box((x1 - x0, t, t), ((x0 + x1) / 2, y, z), m, .002)
            for x in (x0, x1): s.box((t, y1 - y0, t), (x, (y0 + y1) / 2, z), m, .002)
    def case(s, x0, x1, y0, y1, z0, z1, shelves=1, m='steel'):
        s.frame(x0, x1, y0, y1, z0, z1, m); cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2; s.quad((cx, y0, cz), x1 - x0, z1 - z0, 'glass')
        for x, a in ((x0, -math.pi / 2), (x1, math.pi / 2)): s.quad((x, cy, cz), y1 - y0, z1 - z0, 'glass', (0, 0, a))
        s.box((x1 - x0, y1 - y0, .012), (cx, cy, z1), m, .003); s.box((x1 - x0, y1 - y0, .01), (cx, cy, z0 + .006), m, .002); s.box((x1 - x0 - .06, .014, .012), (cx, y0 + .03, z1 - .022), 'tube', .003); return [z0 + .012] + [z0 + (z1 - z0) * (k + 1) / (shelves + 1) + s.shelf(cx, cy, z0 + (z1 - z0) * (k + 1) / (shelves + 1), x1 - x0 - .02, y1 - y0 - .03) for k in range(shelves)]
    def shelf(s, x, y, z, w, d, m='steel'): s.box((w, d, .008), (x, y, z), m, .002); return .005
    def strings(s, a, b, n, sag=.1, bulbs=True, m='bulb'):
        a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); s.tube([f(i / 24) for i in range(25)], .0025, 'wire', 4)
        for i in range(n):
            p = f((i + .5) / n); s.lathe([(.007, -.03), (.0085, 0), (.006, .004), (0, .005)], 'wire', p, seg=8)
            if bulbs: s.ell(p - Vector((0, 0, .048)), (.017, .017, .023), m, 8, 6)
    def garland(s, a, b, n, sag=.12, r=.017):
        a, b = Vector(a), Vector(b)
        for i in range(n): t = (i + .5) / n; p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); s.ell(p, (r, r, r * .85), '@' + ('marigold' if i % 7 else 'yellow') if i % 11 else '@leaf', 6, 4, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0), .16)
    def valance(s, x0, x1, y, z, h, n, cols=('red', 'cream'), rot=0):
        w = (x1 - x0) / n
        for i in range(n):
            k = 6; v = []; ph = rnd.uniform(0, 6)
            for j in range(k + 1): u = j / k; d = h * (.62 + .38 * math.sin(math.pi * u) ** .7); o = .008 * math.sin(T * u + ph); v += [(x0 + (i + u) * w, y + o * .3, z), (x0 + (i + u) * w, y + o - .01, z - d * .5), (x0 + (i + u) * w, y + o * 1.6 - .012, z - d)]
            f = [(3 * j + a + 1, 3 * j + a + 4, 3 * j + a + 3, 3 * j + a) for j in range(k) for a in (0, 1)]; s.add(v, f, '@' + cols[i % len(cols)])
    def louvre(s, at, w, h, n, m='steel', rot=(0, 0, 0)):
        with s.at(at, rot):
            s.box((w, .004, h), (0, .004, 0), '@black', 0)
            for i in range(n): s.box((w * .94, .012, h / n * .55), (0, -.002, (i + .5) * h / n - h / 2), m, .001, (.6, 0, 0))
    def label(s, at, w, h, m, rot=(0, 0, 0), frame=None, t=.008):
        with s.at(at, rot):
            if frame: s.box((w + t * 2, .012, h + t * 2), (0, .006, 0), frame, .003)
            s.quad((0, -.0012, 0), w, h, m)
def arc3(c, r, a0, a1, n, ax='XZ', r2=None):
    o = []
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; u, v = r * math.cos(a), (r2 or r) * math.sin(a); o.append((c[0] + u, c[1], c[2] + v) if ax == 'XZ' else (c[0], c[1] + u, c[2] + v) if ax == 'YZ' else (c[0] + u, c[1] + v, c[2]))
    return o
def spl(pts, n=6):
    """Catmull-Rom through points."""
    p = [Vector(q) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for k in range(n): t = k / n; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [p[-2]]
