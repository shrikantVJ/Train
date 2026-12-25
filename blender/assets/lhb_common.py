"""Parametric LHB coach exterior. Owner: coaches. One build(kind) makes lhb_sleeper / lhb_general / lhb_ac3 / lhb_ac2 / lhb_eog.
Dimensions come from specs.LHB. Equipment layout, window pitch of AC cars and the generator car plan are approximate; numbers are invented.
Nodes: body, glass, interior_simple, coachboard, destboard, door_fl/fr/rl/rr (hinge empties, extras.open = radians about glTF Y), EOG adds tail_lamps and lv_board.
"""
import sys, os, math; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
from specs import LHB as S
from mathutils.geometry import delaunay_2d_cdt
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HL = S['body_len'] / 2; FL = S['floor_h']; WT = S['side_wall_t']; Z0 = S['skirt_z']; ZC = 3.31; TOP = S['roof_h']; BAND = (1.955, 2.90)
WZ = FL + S['window_sill'] + S['window_h'] / 2; WW, WH = S['window_w'], S['window_h']; DX, DW, DH = S['door_x'], S['door_w'], S['door_h']; DZ = FL + DH / 2; EX = HL - .07
_p = [(.95, 1.596), (1.2, 1.612), (1.45, 1.62), (2.1, 1.62), (2.76, 1.603), (3.05, 1.578), (3.31, 1.54)]
def _tab():
    z = np.array([a for a, _ in _p]); y = np.array([b for _, b in _p]); m = np.gradient(y, z); q = np.linspace(z[0], z[-1], 400); i = np.clip(np.searchsorted(z, q) - 1, 0, len(z) - 2); h = z[i + 1] - z[i]; t = (q - z[i]) / h
    return q, (2*t**3-3*t**2+1)*y[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*y[i+1] + (t**3-t**2)*h*m[i+1]
_Q = _tab(); yo = lambda z: float(np.interp(z, *_Q))
def roof_pt(a, add=0.):
    """a in 0..pi: 0 is the left (+Y) cantrail, pi the right one."""
    A, B, n = 1.54, TOP - ZC, 2.35; c, s = math.cos(a), math.sin(a); y = A * math.copysign(abs(c) ** (2 / n), c); z = B * abs(s) ** (2 / n); nx, nz = y / A ** 2, z / B ** 2 + 1e-6; l = math.hypot(nx, nz); return y + nx / l * add, ZC + z + nz / l * add
def roof_z(y): return ZC + (TOP - ZC) * (1 - min(1, abs(y) / 1.54) ** 2.35) ** (1 / 2.35)

# ------------------------------------------------------------------ mesh accumulator
class MB:
    def __init__(s): s.g = {}; s.cur = 'body'; s.cache = {}
    def add(s, m, v, f, uv=None):
        G = s.g.setdefault(s.cur, dict(v=[], n=0, f=[], m=[], uv=[])); v = np.asarray(v, np.float64).reshape(-1, 3); b = G['n']; G['v'].append(v); G['n'] += len(v)
        for k, q in enumerate(f): G['f'].append([i + b for i in q]); G['m'].append(m if isinstance(m, str) else m[k]); G['uv'].append(uv[k] if uv else None)
    def _place(s, m, key, make, at, rot):
        if key not in s.cache:
            bm = make(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); s.cache[key] = (np.array([v.co[:] for v in bm.verts]), [[v.index for v in q.verts] for q in bm.faces]); bm.free()
        v, f = s.cache[key]
        if rot != (0, 0, 0): v = v @ np.array(Euler(rot).to_matrix()).T
        s.add(m, v + np.array(at), f)
    def box(s, m, size, at, bevel=.006, seg=1, rot=(0, 0, 0)):
        def mk():
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); w = min(bevel, min(size) * .45)
            if w > 1e-5 and seg: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w, segments=seg, profile=.5, affect='EDGES')
            return bm
        s._place(m, ('b', *[round(q, 5) for q in size], bevel, seg), mk, at, rot)
    def cyl(s, m, r, h, at, axis='Z', seg=20, bevel=0., r2=None, bs=2):
        def mk():
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
            if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8], offset=bevel, segments=bs, profile=.5, affect='EDGES')
            return bm
        s._place(m, ('c', r, round(h, 5), seg, bevel, r2, bs), mk, at, {'Z': (0, 0, 0), 'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0)}[axis])
    def tube(s, m, pts, r, seg=8, cap=True):
        P = [Vector(p) for p in pts]; n = len(P); v = []; T = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]; a = Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((1, 0, 0)); u = T[0].cross(a).normalized()
        for i in range(n):
            u = (u - T[i] * u.dot(T[i])).normalized(); w = T[i].cross(u)
            for k in range(seg): q = 2 * math.pi * k / seg; v.append(P[i] + (u * math.cos(q) + w * math.sin(q)) * r)
        f = [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(n - 1) for k in range(seg)]
        if cap: f += [list(range(seg))[::-1], [(n - 1) * seg + k for k in range(seg)]]
        s.add(m, v, f)
    def grid(s, m, P, want=None, uv=None):
        """P: rows x cols points. want: vector the normals should face (or None)."""
        P = np.asarray(P, np.float64); R, C = P.shape[:2]; f = [[i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j] for i in range(R - 1) for j in range(C - 1)]
        if want is not None:
            i, j = (R - 1) // 2, (C - 1) // 2; n = np.cross(P[i, j + 1] - P[i, j], P[i + 1, j] - P[i, j])
            if np.dot(n, want) < 0: f = [q[::-1] for q in f]
        U = None
        if uv is not None: UV = np.asarray(uv).reshape(-1, 2); U = [[tuple(UV[k]) for k in q] for q in f]
        s.add(m, P.reshape(-1, 3), f, U)
    def sweep(s, m, rect, prof, mp, n=5):
        """Sweep a profile [(offset outward, depth outward)] round a rounded rectangle (cu, cv, w, h, r). Surface faces (dd, -do)."""
        cu, cv, w, h, r = rect; L = [rr(cu, cv, w + 2 * o, h + 2 * o, max(r + o, .002), n) for o, _ in prof]; N = len(L[0]); v = [mp(u, q, d) for l, (_, d) in zip(L, prof) for u, q in l]
        f = [[i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k] for i in range(len(prof) - 1) for k in range(N)]
        i = max(range(len(prof) - 1), key=lambda i: math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1])); do, dd = prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]
        k = n - 1 # right-hand edge region
        k = max(range(N), key=lambda k: math.dist(L[0][k], L[0][(k + 1) % N])); a, b = L[i][k], L[i][(k + 1) % N]; mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); e = Vector((b[0] - a[0], b[1] - a[1])).normalized(); no = Vector((e.y, -e.x))
        p0 = Vector(mp(*mid, prof[i][1])); ex = Vector(mp(mid[0] + no.x * dd, mid[1] + no.y * dd, prof[i][1] - do)) - p0; q = [Vector(v[z]) for z in f[i * N + k]]; g = (q[1] - q[0]).cross(q[3] - q[0])
        if g.dot(ex) < 0: f = [z[::-1] for z in f]
        s.add(m, v, f)
def rr(cu, cv, w, h, r, n=5):
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4); P = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); P.append((cu + sx * (w / 2 - r) + r * math.cos(a), cv + sy * (h / 2 - r) + r * math.sin(a)))
    return P
def in_rr(u, v, R, pad=0.):
    cu, cv, w, h, r = R; w += 2 * pad; h += 2 * pad; r = max(0, r + pad); dx, dy = abs(u - cu) - (w / 2 - r), abs(v - cv) - (h / 2 - r)
    return (dx <= r and dy <= 0) or (dy <= r and dx <= 0) or (dx > 0 and dy > 0 and dx * dx + dy * dy < r * r)
def cdt(outer, holes, lines=(), step=.16, n=5, near=.05):
    """Triangulate a convex outline with rounded-rect holes, constraint lines [(u0,v0,u1,v1)] and interior sample points."""
    V = []; E = []
    def loop(P): b = len(V); V.extend(P); E.extend([(b + i, b + (i + 1) % len(P)) for i in range(len(P))])
    loop(outer)
    for h in holes: loop(rr(*h, n))
    for a, b, c, d in lines:
        N = max(1, int(math.hypot(c - a, d - b) / step)); q = len(V); V.extend([(a + (c - a) * i / N, b + (d - b) * i / N) for i in range(N + 1)]); E.extend([(q + i, q + i + 1) for i in range(N)])
    us = [p[0] for p in outer]; vs = [p[1] for p in outer]; u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs); nu, nv = max(2, int((u1 - u0) / step)), max(2, int((v1 - v0) / step))
    for i in range(1, nu):
        for j in range(1, nv):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * (j + (.5 if i % 2 else 0) * .6) / nv
            if v < v1 - .03 and not any(in_rr(u, v, h, near) for h in holes) and not any(abs(v - b) < .04 for a, b, c, d in lines if abs(b - d) < 1e-6): V.append((u, v))
    r = delaunay_2d_cdt([Vector(p) for p in V], E, [], 0, 1e-5); P = [tuple(p) for p in r[0]]; F = []
    for f in r[2]:
        cu, cv = sum(P[i][0] for i in f) / 3, sum(P[i][1] for i in f) / 3
        if not any(in_rr(cu, cv, h, -1e-5) for h in holes): F.append(list(f))
    used = sorted({i for f in F for i in f}); ix = {a: b for b, a in enumerate(used)}; return [P[i] for i in used], [[ix[i] for i in f] for f in F]
def orient(V, F, want):
    a, b, c = (Vector(V[i]) for i in F[0]); return F if (b - a).cross(c - a).dot(Vector(want)) > 0 else [f[::-1] for f in F]
def wall(sd, off=0.): return lambda u, v, d: (u, sd * (yo(v) + d + off), v)

# ------------------------------------------------------------------ materials
RED, GREY = '#93171b', '#b4b6b3'
def materials():
    M = dict(
        A=mat('T_painted_metal__livery_a', RED, .38, 0, coat=.25), B=mat('T_painted_metal__livery_b', GREY, .4, 0, coat=.2), R=mat('T_painted_metal__roof', '#8b8e8d', .55), U=mat('T_cast_iron_grime__under', '#34322f', .8, .1), K=mat('T_painted_metal__box', '#4b4e4f', .6),
        ST=mat('T_steel_brushed__tank', '#b9b7b0', .38, .9), AL=mat('T_aluminium__frame', '#c3c6c8', .36, .85), RB=mat('T_rubber__bellows', '#262626', .85), L=mat('T_laminate__lining', '#cfd0c4', .5), F=mat('T_vinyl_floor__floor', '#74777a', .7), BL=mat('T_rexine__berth', '#1f4a78', .55),
        Y=mat('SAFETY_yellow', '#c99a1c', .5), E=mat('EMIT_tube', '#ffffff', .5, emit=(1, .93, .8), emit_strength=6), ET=mat('EMIT_tail', '#500000', .4, emit=(1, .03, .02), emit_strength=8), C=mat('CURTAIN', '#5d6f7f', .9), DK=mat('DARK_void', '#0c0c0c', .95),
        G=mat('GLASS_clear', '#c9d6d2', .05, alpha=.2), T=mat('TINT_window', '#0d1518', .05, alpha=.54, spec=.8), FR=mat('FROST_glass', '#c8d2cf', .55, alpha=.86))
    for k, m in M.items(): m.use_backface_culling = k not in ('G', 'T', 'FR', 'C')
    return M

# ------------------------------------------------------------------ decal atlas
AT = 2048
FB, FR_, FS = ('/usr/share/fonts/truetype/freefont/' + n for n in ('FreeSansBold.ttf', 'FreeSans.ttf', 'FreeSerifBold.ttf'))
def fnt(text): return FR_ if any('\u0b80' <= c <= '\u0bff' for c in text) else FB
def text_in(d, box, text, fill, align='c', font=None, bold=0):
    if not text: return
    x0, y0, x1, y1 = box; lo, hi = 6, 400; f = font or fnt(text)
    while lo < hi - 1:
        s = (lo + hi) // 2; b = d.textbbox((0, 0), text, font=ImageFont.truetype(f, s)); lo, hi = (s, hi) if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0 else (lo, s)
    F = ImageFont.truetype(f, lo); b = d.textbbox((0, 0), text, font=F); w, h = b[2] - b[0], b[3] - b[1]; x = x0 if align == 'l' else (x0 + x1 - w) / 2; d.text((x - b[0], (y0 + y1 - h) / 2 - b[1]), text, font=F, fill=fill, stroke_width=bold or (1 if f == FR_ and h > 24 else 0), stroke_fill=fill)
def fbm(w, h, sx, sy, seed, oct=5):
    r = np.random.RandomState(seed); o = np.zeros((h, w)); a = 1; t = 0
    for k in range(oct):
        nx, ny = max(2, int(sx * 2 ** k)), max(2, int(sy * 2 ** k)); g = r.rand(ny, nx); g = np.concatenate([g, g[:, :1]], 1); o += a * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255; t += a; a *= .55
    return o / t
def atlas(id, C):
    """Regions in px: returns dict name -> (x0, y0, x1, y1)."""
    I = np.zeros((AT, AT, 4), np.float32); R = {}
    def reg(n, x, y, w, h): R[n] = (x, y, x + w, y + h); return slice(y, y + h), slice(x, x + w)
    # grime strip: dust thick at the sole bar, ragged top, vertical runs
    w, h = AT, 320; s = reg('grime', 0, 0, w, h); v = np.linspace(0, 1, h)[:, None]; n = fbm(w, h, 9, 2, 3); runs = fbm(w, h, 220, 1, 5, 3); a = np.clip(v ** 1.7 * (.35 + 1.0 * n) + np.clip(runs - .52, 0, 1) * 1.6 * v ** .6, 0, 1) * .82; fade = np.clip(np.linspace(0, 1, h) / .12, 0, 1)[:, None]
    I[s][..., :3] = np.array([.36, .285, .20]) * (.75 + .5 * fbm(w, h, 40, 6, 8)[..., None]); I[s][..., 3] = a * fade
    # streaks under windows and rain runs from the gutter
    w, h = 1024, 256; s = reg('streak', 0, 330, w, h); r = fbm(w, h, 90, 1, 11, 4); ln = fbm(w, 8, 60, 2, 13, 2)[:1].repeat(h, 0); v = np.linspace(0, 1, h)[:, None]; e = np.clip(np.minimum(np.linspace(0, 1, w), np.linspace(1, 0, w)) / .05, 0, 1)[None]
    I[s][..., :3] = (.17, .14, .11); I[s][..., 3] = np.clip((r - .5) * 3.2, 0, 1) * np.clip(1 - v / (.25 + ln), 0, 1) ** .8 * .62 * e
    # soft dark contact/soot blotch
    w, h = 512, 256; s = reg('soot', 1034, 330, w, h); yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)); I[s][..., :3] = (.07, .062, .055); I[s][..., 3] = np.clip(1 - d, 0, 1) ** 1.1 * (.5 + .9 * fbm(w, h, 8, 5, 21)) * .8
    s = reg('stripes', 1560, 330, 256, 256); yy, xx = np.mgrid[0:256, 0:256]; k = ((xx + yy) // 64) % 2; I[s][..., :3] = np.where(k[..., None] == 0, (.86, .66, .06), (.86, .86, .82)); I[s][..., 3] = 1
    im = Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
    def txt(n, x, y, w, h, lines, fill=(236, 234, 226), bg=None, border=None):
        reg(n, x, y, w, h); L = Image.new('L', (w, h), 0); q = ImageDraw.Draw(L)
        if bg: L.paste(255, (0, 0, w, h))
        P = Image.new('RGB', (w, h), bg or fill); pd = ImageDraw.Draw(P); H = sum(t[1] for t in lines); y0 = 0; m = int(h * .06)
        for t, k in lines:
            hh = int((h - 2 * m) * k / H); b = (int(w * .04), m + y0 + int(hh * .08), int(w * .96), m + y0 + int(hh * .92)); text_in(pd if bg else q, b, t, fill if bg else 255); y0 += hh
        if border: pd.rectangle((2, 2, w - 3, h - 3), outline=border, width=max(3, h // 40))
        # worn paint: nibble the edges a little
        wr = fbm(w, h, 24, 10, len(n) + 7, 4); la = np.asarray(L, float) * np.clip(1.15 - np.clip(wr - .70, 0, 1) * 4, .55, 1); P.putalpha(Image.fromarray(np.clip(la, 0, 255).astype(np.uint8))); im.paste(P, (x, y))
    W = (238, 236, 228); K = (24, 24, 24); num = C['num']
    txt('num', 0, 610, 900, 110, [(f"{C['zone']}  {num}/C", 1)]); txt('code', 910, 610, 360, 110, [(C['code'], 1)]); txt('ir', 1280, 610, 760, 110, [('भारतीय रेल  INDIAN RAILWAYS', 1)])
    txt('cls', 0, 730, 480, 300, [(C['hi'], 1.05), (C['en'], .9), (C['ta'], .9)], K, (228, 196, 60) if C['kind'] == 'general' else (226, 226, 218), K)
    txt('cls2', 490, 730, 760, 300, [(C['hi2'], 1.05), (C['en2'], .9), (C['ta2'], .8)], W, C.get('bg2', (28, 62, 120)), W)
    txt('dest', 0, 1040, 1536, 240, [('22102   मदुरै – मुंबई लो.ति.ट.   மதுரை – மும்பை', 1), ('MADURAI – MUMBAI LTT   SUPERFAST EXPRESS', .9)], (20, 30, 90), (238, 232, 205), (20, 30, 90))
    txt('board', 1546, 1040, 480, 400, [(C['label'], 1)], (22, 22, 22), (242, 206, 60), (22, 22, 22))
    txt('emerg', 1260, 730, 380, 130, [('आपातकालीन खिड़की', 1), ('EMERGENCY WINDOW', .9)], W, (170, 22, 22), W); txt('hv', 1650, 730, 250, 250, [('', 1.3), ('खतरा 750 V', .6), ('DANGER', .6)], (190, 20, 20), (240, 236, 225), (190, 20, 20))
    ImageDraw.Draw(im).polygon([(1650 + x, 730 + y) for x, y in ((136, 14), (98, 72), (124, 72), (110, 122), (156, 58), (128, 58), (150, 14))], fill=(190, 20, 20, 255)); txt('tare', 0, 1290, 420, 220, [(f"TARE {C['tare']} t", 1), (C['cap'], 1), ('SPEED 130 KMPH' if C['kind'] in ('sleeper', 'general') else 'SPEED 160 KMPH', 1), ('RET DT 11/27', 1)]); txt('pit', 430, 1290, 520, 220, [('POH  MDUW  05/26', 1), ('SS-1  DUE  11/27', 1), ('RCF KAPURTHALA', .9)])
    txt('lift', 960, 1290, 260, 220, [('▲', 1.2), ('LIFT HERE', .7)], (235, 200, 60)); txt('water', 1230, 1290, 300, 220, [('पानी', 1), ('WATER', 1)], (120, 190, 240)); txt('push', 1650, 990, 250, 44, [('खींचिए PULL', 1)], W, (60, 60, 60)); txt('lv', 0, 1520, 400, 400, [('LV', 1)], (18, 18, 18), (238, 196, 30), (18, 18, 18))
    txt('aux1', 410, 1520, 620, 200, [('गार्ड  GUARD', 1)], W); txt('aux2', 1040, 1520, 620, 200, [('सामान  LUGGAGE', 1)], W); txt('aux3', 410, 1730, 900, 200, [('जनरेटर कक्ष  GENERATOR ROOM', 1), ('NO ENTRY  प्रवेश निषेध', .8)], W)
    a = np.asarray(im).copy(); a[..., 3] = np.maximum(a[..., 3], 2); im = Image.fromarray(a, 'RGBA'); p = f'/tmp/coach/{id}_atlas.png'; os.makedirs('/tmp/coach', exist_ok=True); im.save(p); b = {}
    for n in ('board', 'dest'): b[n] = f'/tmp/coach/{id}_{n}.png'; im.crop(R[n]).convert('RGB').save(b[n])
    return p, R, b
def tex_mat(name, path, alpha, rough=.6):
    m = mat(name, (1, 1, 1), rough); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    m.use_backface_culling = True; return m

# ------------------------------------------------------------------ builders
class Coach:
    def __init__(s, C): s.C = C; s.k = C['kind']; s.ac = s.k in ('ac3', 'ac2'); s.non = s.k in ('sleeper', 'general'); s.b = MB(); s.rnd = random.Random(C['num'])
    def layout(s):
        """openings per side: (kind, cx, cz, w, h, r). Same on both sides except where noted."""
        C, o = s.C, [];
        for x in (DX, -DX): o.append(('door', x, DZ, DW, DH, .05))
        if s.k == 'eog':
            o += [('win', 9.55, WZ, .62, WH, .06), ('win', 7.75, WZ, .9, WH, .06)] + [('louvre', x, 2.18, 1.62, 1.42, .03) for x in (5.55, 3.65, -.35, -2.25)] + [('sdoor', 1.65, DZ, .84, DH, .05), ('ldoor', -5.6, DZ, 1.5, DH, .05), ('win', -7.6, WZ + .1, .62, WH - .2, .06), ('ldoor', -9.13, DZ, 1.3, DH, .05)]
        else:
            o += [('win', x, WZ, WW, WH, .07) for x in C['wx']] + [('toilet', sx * 9.93, FL + 1.32, .36, .46, .05) for sx in (1, -1)]
        return o
    # -------------------------------------------------------------- shell
    def shell(s):
        b = s.b; O = s.O = s.layout(); X = EX
        for sd in (1, -1):
            holes = [q[1:] for q in O]; lines = []
            for z in BAND: # split band lines at the door openings
                cuts = [-X] + sorted(sum([[q[1] - q[3] / 2, q[1] + q[3] / 2] for q in O if abs(z - q[2]) < q[4] / 2 - q[5]], [])) + [X]; lines += [(cuts[i], z, cuts[i + 1], z) for i in range(0, len(cuts), 2)]
            V, F = cdt([(-X, Z0), (X, Z0), (X, ZC), (-X, ZC)], [(*h[:5],) for h in holes], lines, step=.17, n=4); P = [wall(sd)(u, v, 0) for u, v in V]; F = orient(P, F, (0, sd, 0))
            z = [sum(V[i][1] for i in f) / 3 for f in F]; b.add(['B' if BAND[0] < q < BAND[1] else 'A' for q in z], P, F)
            # lower return lip and gutter
            b.grid('A', [[(x, sd * yo(Z0), Z0), (x, sd * (yo(Z0) - .035), Z0 - .012), (x, sd * (yo(Z0) - .035), Z0 + .05)] for x in np.linspace(-X, X, 24)], (0, sd * .4, -1))
            y = yo(ZC); b.grid('R', [[(x, sd * (y + dy), ZC + dz)[:] for dy, dz in ((-.004, -.03), (.022, -.026), (.028, -.018), (.028, .012), (.022, .016), (.018, .0), (.0, .0), (-.03, .022))] for x in np.linspace(-X, X, 30)], (0, sd, 0))
            for x in C_seams(s, O):
                for m, za, zb in (('A', Z0 + .01, BAND[0]), ('B', *BAND), ('A', BAND[1], ZC - .035)): b.grid(m, [[(x + dx, sd * (yo(z) + dd), z) for dx, dd in ((-.007, .0002), (-.003, .0022), (.003, .0022), (.007, .0002))] for z in np.linspace(za, zb, 4)], (0, sd, 0))
            for x in np.linspace(-X + .25, X - .25, 2): b.tube('ST', [(x, sd * (yo(ZC) + .02), ZC - .02), (x, sd * (yo(2.9) + .03), 2.95), (x, sd * (yo(2.) + .024), 2.), (x, sd * (yo(1.) + .02), .9)], .014, 6)
        # roof with pressed ribs
        cols = []; ribs = 21
        for i in range(ribs):
            a0 = math.pi * (.17 + .66 * i / ribs); w = math.pi * .66 / ribs
            cols += [(a0, 0), (a0 + w * .42, 0), (a0 + w * .56, .013), (a0 + w * .86, .013)]
        cols = [(math.pi * q, 0) for q in (0, .02, .045, .08, .12)] + cols + [(math.pi * q, 0) for q in (.83, .88, .92, .955, .98, 1)]
        smooth = s.C.get('smooth_roof', []); xs = [(-X, 0), (-X + .30, 0), (-X + .36, 1)] + [(x, 1) for x in np.linspace(-10.6, 10.6, 25)] + [(X - .36, 1), (X - .30, 0), (X, 0)]
        P = [[(x, *roof_pt(a, h * k)) for a, h in cols] for x, k in xs]; b.grid('R', P, (0, 0, 1))
        for x in np.linspace(-9.6, 9.6, 9): b.grid('R', [[(x + dx, *roof_pt(a, .0165 + dh)) for dx, dh in ((-.03, -.017), (-.026, .003), (.026, .003), (.03, -.017))] for a in np.linspace(.12, math.pi - .12, 57)], (0, 0, 1)) # roof arch cover strips
        for sx in (1, -1): s.end(sx)
        s.floor_and_lining()
    def end(s, sx):
        b = s.b; zs = np.concatenate([np.linspace(Z0, BAND[0], 6), np.linspace(BAND[0], BAND[1], 6)[1:], np.linspace(BAND[1], ZC, 4)[1:]]); L = [(yo(z), z, 1., 0.) for z in zs[:-1]]
        for a in np.linspace(0, math.pi, 41): y, z = roof_pt(a); y2, z2 = roof_pt(a, .01); L.append((y, z, (y2 - y) / .01, (z2 - z) / .01))
        L += [(-y, z, -1., 0.) for y, z, _, _ in L[:len(zs) - 1][::-1]]; R = []
        for k in range(6): t = math.pi / 2 * k / 5; R.append([(sx * (EX + .07 * math.sin(t)), y - ny * .07 * (1 - math.cos(t)), z - nz * .07 * (1 - math.cos(t))) for y, z, ny, nz in L])
        m = []; N = len(L)
        for i in range(5):
            for j in range(N - 1): z = (R[0][j][2] + R[0][j + 1][2]) / 2; m.append('B' if BAND[0] < z < BAND[1] else 'A' if z < ZC else 'R')
        P = np.array(R); f = [[i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j] for i in range(5) for j in range(N - 1)]; V = P.reshape(-1, 3); q = f[5]; n = np.cross(V[q[1]] - V[q[0]], V[q[3]] - V[q[0]])
        if np.dot(n, (0, 1, 0)) < 0: f = [z[::-1] for z in f]
        b.add(m, V, f); last = [(p[1], p[2]) for p in R[-1]]; gw = (0, 2.33, .92, 2.02, .06); pk = (0, 1.10, .56, .28, .03)
        V, F = cdt(last, [gw, pk], [], step=.2, n=5); x = sx * HL; P = [(x, u, v) for u, v in V]; b.add('A', P, orient(P, F, (sx, 0, 0))); E = lambda u, v, d: (sx * (HL + d), u, v)
        # gangway: bolted frame, bellows, face plate, lit tunnel lining, inner door
        b.sweep('K', gw, [(.17, 0), (.17, .012), (.165, .018), (.055, .018), (.05, .012), (.05, 0)], E)
        fold = [(.05, .016)]
        for k in range(5): z = .02 + .19 * k / 5; fold += [(.06, z), (.135, z + .008), (.145, z + .019), (.135, z + .030), (.06, z + .038)]
        b.sweep('RB', gw, fold, E, 6); b.sweep('ST', gw, [(.15, .212), (.15, .226), (.144, .232), (.02, .232), (.014, .226), (.014, .212)], E, 5); b.sweep('RB', gw, [(.016, .23), (.016, .0), (.0, -.02), (0, -.07)], E, 5)
        for u, v, *_ in [(sg * .57, z) for sg in (1, -1) for z in np.linspace(1.5, 3.25, 7)] + [(q, z) for q in (-.3, 0, .3) for z in (3.45,)]: b.cyl('ST', .011, .012, E(u, v, .022), 'X', 6)
        b.box('B', (.03, .92, 2.02), E(0, 2.33, -.09), .004); b.box('AL', (.02, .40, .62), E(0, 2.62, -.072), .008); b.box('DK', (.01, .32, .54), E(0, 2.62, -.060), .003); b.tube('ST', [E(.33, 2.0, -.06), E(.33, 2.0, -.02), E(.33, 2.32, -.02), E(.33, 2.32, -.06)], .011, 6)
        b.box('ST', (.26, .86, .022), E(0, 1.335, .10), .005) # fall plate
        for y in np.linspace(-.36, .36, 7): b.box('ST', (.2, .012, .006), E(0, y, .11)[:2] + (1.349,), .002, 1)
        # coupler pocket and headstock
        b.sweep('U', pk, [(.09, 0), (.09, .022), (.084, .028), (.006, .028), (0, .022), (0, -.35)], E, 4); b.box('DK', (.02, .56, .28), E(0, 1.10, -.34), 0, 0)
        for u, v in [(sg * .325, z) for sg in (1, -1) for z in (.99, 1.10, 1.21)] + [(q, z) for q in (-.2, 0, .2) for z in (.915 + .0,)]: b.cyl('ST', .015, .016, E(u, v if v > .95 else 1.285, .032), 'X', 6)
        for sg in (1, -1):
            b.box('U', (.06, .92, .23), E(sg * .87, 1.085, .02), .012); b.box('U', (.10, .10, .26), E(sg * 1.30, 1.10, .035), .012) # headstock beam, lifting bracket
            for z in (1.03, 1.14): b.cyl('ST', .016, .014, E(sg * 1.15, z, .058), 'X', 6)
            # electrical couplers 2 a side with drooping jumpers that meet the neighbour's at the coupling plane
            for k, y in enumerate((.76, 1.03)):
                b.box('K', (.13, .20, .22), E(sg * y, 1.44, .065), .016); b.box('ST', (.03, .17, .19), E(sg * y, 1.44, .135), .012); b.cyl('ST', .012, .20, E(sg * y, 1.55, .15), 'Y', 8); b.cyl('RB', .052, .09, E(sg * y, 1.32, .09), 'Z', 14, .008); r = .021
                b.tube('RB', [E(sg * y, 1.29 - .0, .09), E(sg * y, 1.18, .092), E(sg * y, 1.04, .105), E(sg * y, .93, .135), E(sg * y, .86, .175), E(sg * y, .835, .23)], r, 8)
            b.box('A', (.016, .07, 1.75), E(sg * .80, 2.55, .008), .006); b.box('A', (.016, .07, 1.75), E(sg * 1.22, 2.45, .008), .006) # stiffeners
            b.tube('ST', [E(sg * 1.40, 1.55, 0), E(sg * 1.40, 1.55, .06), E(sg * 1.40, 2.35, .06), E(sg * 1.40, 2.35, 0)], .013, 8)
            for z in (1.55, 2.35): b.cyl('ST', .03, .008, E(sg * 1.40, z, .005), 'X', 10)
            b.box('ST', (.012, .07, .11), E(sg * 1.05, 3.08, .012), .003); b.box('ST', (.05, .05, .012), E(sg * 1.05, 3.03, .035), .003) # lamp bracket
        for i in range(6): z = 1.62 + i * .3; b.tube('ST', [E(-1.02 - .15, z, 0), E(-1.02 - .15, z, .055), E(-1.02 + .15, z, .055), E(-1.02 + .15, z, 0)], .010, 6) # rungs
        b.tube('K', [E(1.02, 1.5, .02), E(1.02, 2.9, .02), E(.9, 3.35, .02), E(.75, 3.62, .02)], .018, 8) # conduit
        for z in (1.8, 2.3, 2.8): b.box('ST', (.012, .07, .025), E(1.02, z, .03), .003, 1)
    def floor_and_lining(s):
        b = s.b; b.cur = 'body'; b.grid('U', [[(x, y, 1.165) for y in np.linspace(-1.56, 1.56, 7)] for x in np.linspace(-X_, X_, 30)], (0, 0, -1)); b.cur = 'interior_simple'
        b.grid('F', [[(x, y, FL) for y in np.linspace(-1.54, 1.54, 9)] for x in np.linspace(-X_, X_, 60)], (0, 0, 1)); CH = FL + S['ceiling_h']
        for sd in (1, -1):
            holes = [(q[1], q[2], q[3] + .0, q[4] + .0, q[5]) for q in s.O if q[0] in ('win', 'door', 'toilet', 'louvre', 'sdoor', 'ldoor')]
            V, F = cdt([(-X_, FL + .001), (X_, FL + .001), (X_, 3.30), (-X_, 3.30)], holes, step=.24, n=5); P = [wall(sd, -WT)(u, v, 0) for u, v in V]; b.add('L' if s.k != 'eog' else 'K', P, orient(P, F, (0, -sd, 0)))
            c = [(yo(3.30) - WT, 3.30), (1.30, 3.44), (1.10, 3.56), (.85, 3.63), (.5, CH), (0, CH)]; b.grid('L', [[(x, sd * y, z) for y, z in c] for x in np.linspace(-X_, X_, 60)], (0, 0, -1))
        b.cur = 'body'
    # -------------------------------------------------------------- windows
    def windows(s):
        b = s.b; f_al = [(.040, 0), (.040, .007), (.035, .011), (.006, .011), (.0, .006), (-.004, -.012), (-.004, -.016), (0, -.018), (0, -WT - .004), (.028, -WT - .006), (.028, -WT + .002)]
        f_ac = [(.055, 0), (.055, .005), (.050, .008), (.016, .008), (.012, .004), (.004, .006), (-.002, .003), (-.006, -.010), (0, -.018), (0, -WT - .004), (.03, -WT - .006), (.03, -WT + .002)]
        for sd in (1, -1):
            for i, (kind, cx, cz, w, h, r) in enumerate(s.O):
                R, mp = (cx, cz, w, h, r), wall(sd)
                if kind == 'win' and s.non:
                    b.sweep('AL', R, f_al, mp, 4)
                    for k in range(5): z = cz - h / 2 + h * (k + 1) / 6; b.tube('ST', [(cx - w / 2 - .003, sd * (yo(z) - .016), z), (cx + w / 2 + .003, sd * (yo(z) - .016), z)], .0065, 6, False)
                    for u in (-w / 6, w / 6): b.box('ST', (.018, .005, h), (cx + u, sd * (yo(cz) - .024), cz), .0015, 1)
                    # two sliding shutters in guide rails: outer glass, inner louvred metal
                    up = s.rnd.choice([.5, .5, .5, .42, .62, .1, 1.0, .5]); gb = cz - h / 2 + h * .96 * up * .98; gz = gb + (cz + h / 2 - gb) / 2 # visible part hangs from the top
                    gh = h * .96; zc = cz + gh * (up if up < 1 else .97) * .98; y = lambda z, d: sd * (yo(min(z, 3.2)) - d)
                    b.cur = 'body'; top = min(zc + gh / 2, FL + 1.85); bot = zc - gh / 2; ch = top - bot; zc = (top + bot) / 2
                    for z in (bot + .02,): b.box('AL', (w - .02, .014, .042), (cx, y(z, .046), z), .004)
                    b.box('AL', (.13, .012, .016), (cx, y(bot, .036), bot + .012), .004)
                    for u in (-1, 1): b.box('AL', (.032, .014, ch), (cx + u * (w / 2 - .024), y(zc, .046), zc), .004)
                    b.cur = 'glass'; b.grid('G', [[(cx + u * (w / 2 - .035), y(z, .046), z) for u in (-1, 0, 1)] for z in (bot + .03, (bot + top) / 2, top)], (0, sd, 0)); b.cur = 'body'
                    if s.rnd.random() < .3: # metal shutter part way down
                        q = s.rnd.uniform(.25, .7); z1 = cz + h / 2; z0 = z1 - h * q; n = int(h * q / .034); b.cur = 'body'; b.box('AL', (w - .02, .012, .035), (cx, y(z0, .064), z0 + .0), .003)
                        for k in range(n): z = z0 + .03 + k * .034; b.box('AL', (w - .05, .004, .034), (cx, y(z, .064), z), 0, 0, (sd * .5, 0, 0))
                    b.box('AL', (w + .06, .035, .012), (cx, sd * (yo(cz - h / 2) + .012), cz - h / 2 - .012), .004) # drip sill
                elif kind == 'win':
                    b.sweep('RB', R, f_ac, mp, 4); b.cur = 'glass'; g = lambda d, mt: b.grid(mt, [[mp(cx + u * w / 2 * .998, cz + v * h / 2 * .998, d) for u in np.linspace(-1, 1, 4)] for v in np.linspace(-1, 1, 4)], (0, sd, 0)); g(-.012, 'T'); b.cur = 'body'
                    b.sweep('DK', R, [(.001, -.013), (-.030, -.0125)], mp, 5) # printed black edge of the double glazing
                    if s.ac and i % 9 in (3, 9 - 2): # emergency window pull handles
                        b.box('ST', (.10, .012, .022), (cx, sd * (yo(cz - h / 2) + .010), cz - h / 2 - .085), .004)
                    if s.k == 'eog':
                        for k in range(4): z = cz - h / 2 + h * (k + 1) / 5; b.tube('ST', [(cx - w / 2, sd * (yo(z) + .022), z), (cx + w / 2, sd * (yo(z) + .022), z)], .007, 7, False)
                        for u in (-1, 1): b.box('ST', (.022, .03, h + .02), (cx + u * (w / 2 + .012), sd * (yo(cz) + .012), cz), .004)
                elif kind == 'toilet':
                    b.sweep('AL', R, f_al, mp, 4); b.cur = 'glass'; zz = np.linspace(-1, 1, 3); b.grid('FR', [[mp(cx + u * w / 2, cz + v * h / 2, -.022) for u in (-1, 0, 1)] for v in zz], (0, sd, 0)); b.cur = 'body'; b.box('AL', (w, .02, .024), mp(cx, cz + h * .18, -.016), .003)
                    for k in range(3): b.box('AL', (w - .02, .004, .035), mp(cx, cz + h * .28 + k * .035, -.008), 0, 0, (sd * .6, 0, 0))
                elif kind == 'louvre':
                    b.sweep('K', R, [(.055, 0), (.055, .014), (.049, .020), (.006, .020), (0, .014), (0, -WT)], mp, 3); n = 15
                    for k in range(n):
                        z = cz - h / 2 + h * (k + .5) / n; y = yo(z); q = [(.006, -.052), (.012, -.046), (-.052, .042), (-.058, .036), (-.060, .020), (-.054, .020)]
                        a = [(cx - w / 2, sd * (y + p), z + t) for p, t in q]; c = [(cx + w / 2, sd * (y + p), z + t) for p, t in q]; f = [[j, (j + 1) % 6, (j + 1) % 6 + 6, j + 6] for j in range(6)]; b.add('K', a + c, f if sd < 0 else [v[::-1] for v in f])
                    for u in (-w / 6, w / 6): b.box('K', (.03, .06, h), mp(cx + u, cz, -.045), .003, 1)
                    b.box('DK', (w, .01, h), (cx, sd * (1.62 - .13), cz), 0, 0)
                    for u in np.linspace(-w / 2 - .028, w / 2 + .028, 7):
                        for v in (-1, 1): b.cyl('ST', .008, .008, mp(cx + u, cz + v * (h / 2 + .03), .022), 'Y', 6)
                elif kind == 'door': s.door(sd, cx)
                elif kind in ('sdoor', 'ldoor'): s.static_door(sd, cx, w, kind)
        if s.non:
            for sd in (1, -1):
                for x in np.linspace(-X_ + .3, X_ - .3, 24): pass
    def door_frame(s, sd, cx, w):
        b = s.b; mp = wall(sd); R = (cx, DZ, w, DH, .05); b.sweep('AL', R, [(.045, 0), (.045, .006), (.040, .010), (.004, .010), (0, .006), (0, -.052), (.012, -.054), (.012, -WT - .004), (.05, -WT - .006), (.05, -WT + .002)], mp, 4)
        b.box('ST', (w - .01, .12, .016), (cx, sd * (yo(FL) - .045), FL + .012), .004)
        for k in range(8): b.box('ST', (.03, .085, .004), (cx - w / 2 + .08 + k * (w - .16) / 7, sd * (yo(FL) - .045), FL + .021), .0015, 1)
        for u in (-1, 1): # grab rails
            x = cx + u * (w / 2 + .11); zs = (1.50, 2.62); P = [(x, sd * (yo(zs[0]) + .0), zs[0]), (x, sd * (yo(zs[0]) + .045), zs[0] + .01), (x, sd * (yo(1.55) + .058), 1.56)] + [(x, sd * (yo(z) + .058), z) for z in (1.9, 2.25)] + [(x, sd * (yo(2.56) + .058), 2.56), (x, sd * (yo(zs[1]) + .045), zs[1] - .01), (x, sd * yo(zs[1]), zs[1])]; b.tube('ST', P, .0145, 10)
            for z in zs: b.cyl('ST', .034, .008, (x, sd * (yo(z) + .004), z), 'Y', 12, .003, bs=1)
    def leaf(s, sd, cx, w, rec=.045):
        """Door leaf in the same wall curve, recessed, with a glazed light."""
        b = s.b; mp = wall(sd, -rec); wn = (cx, WZ + .02, w * .52, .62, .05); z0, z1 = DZ - DH / 2 + .016, DZ + DH / 2 - .008; x0, x1 = cx - w / 2 + .006, cx + w / 2 - .006
        for d, sg in ((0, 1), (-.036, -1)):
            V, F = cdt([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [wn], [(x0, z, x1, z) for z in BAND], .17, 4, .04); P = [mp(u, v, d) for u, v in V]; F = orient(P, F, (0, sd * sg, 0)); b.add(['A' if sg < 0 else ('B' if BAND[0] < sum(V[i][1] for i in f) / 3 < BAND[1] else 'A') for f in F], P, F)
        for x, n in ((x0, -1), (x1, 1)): b.grid('ST', [[mp(x, z, 0), mp(x, z, -.036)] for z in np.linspace(z0, z1, 6)], (n, 0, 0))
        b.grid('ST', [[mp(x, z1, 0), mp(x, z1, -.036)] for x in (x0, x1)], (0, 0, 1)); b.sweep('ST', wn, [(.034, 0), (.034, .006), (.029, .010), (.004, .010), (0, .006), (0, -.042), (.03, -.044), (.03, -.036)], mp, 4)
        for k in range(4): z = wn[1] - wn[3] / 2 + wn[3] * (k + 1) / 5; b.tube('ST', [mp(cx - wn[2] / 2, z, -.004), mp(cx + wn[2] / 2, z, -.004)], .006, 6, False)
        cu = b.cur; b.grid('FR' if s.ac else 'G', [[mp(cx + u * wn[2] / 2, wn[1] + v * wn[3] / 2, -.02) for u in (-1, 1)] for v in (-1, 0, 1)], (0, sd, 0))
        b.box('ST', (w - .10, .004, .26), mp(cx, z0 + .17, .002), .0015, 1) # kick plate
        b.cur = cu
    def door(s, sd, cx):
        b = s.b; s.door_frame(sd, cx, DW); n = f"door_{'f' if cx > 0 else 'r'}{'l' if sd > 0 else 'r'}"; b.cur = n; s.leaf(sd, cx, DW); ox = math.copysign(1, cx); mp = wall(sd, -.045); lx = cx - ox * (DW / 2 - .085)
        b.box('ST', (.075, .010, .20), mp(lx, 2.02, .004), .004); b.tube('ST', [mp(lx, 2.06, .0), mp(lx, 2.06, .045), mp(lx + ox * .11, 2.06, .045), mp(lx + ox * .12, 2.05, .03)], .010, 8); b.cyl('ST', .012, .012, mp(lx, 1.97, .012), 'Y', 10)
        b.tube('ST', [mp(lx, 2.0, -.036), mp(lx, 2.0, -.08), mp(lx + ox * .12, 2.0, -.08)], .010, 8)
        for z in (1.55, 2.3, 3.05): b.cyl('ST', .013, .11, (cx + ox * (DW / 2 - .010), sd * (yo(z) - .045 + .004), z), 'Z', 10)
        b.cur = 'body'; s.steps(sd, cx, DW)
        # small lamp over the door
        b.box('K', (.16, .035, .05), (cx, sd * (yo(3.27) + .02), 3.275), .008)
    def steps(s, sd, cx, w, n=2):
        b = s.b; W = w * .92
        for u in (-1, 1): b.box('U', (.012, .20, .72), (cx + u * W / 2, sd * 1.47, .66), .003, 1); b.box('U', (.012, .06, .16), (cx + u * W / 2, sd * 1.55, .93), .003, 1)
        for z in (.76, .345):
            y = 1.50 if z > .5 else 1.53; b.box('ST', (W, .22, .012), (cx, sd * y, z), .003, 1); b.box('Y', (W, .010, .032), (cx, sd * (y + .112), z - .006), .003, 1)
            for i in range(9):
                for j in range(3): b.box('ST', (.036, .008, .004), (cx - W / 2 + .05 + i * (W - .1) / 8, sd * (y - .07 + j * .06), z + .0075), 0, 0, (0, 0, .7 if (i + j) % 2 else -.7))
    def static_door(s, sd, cx, w, kind):
        b = s.b; s.door_frame(sd, cx, w)
        if kind == 'sdoor': s.leaf(sd, cx, w); n = 1
        else: s.leaf(sd, cx - w / 4, w / 2); s.leaf(sd, cx + w / 4, w / 2); b.box('AL', (.05, .012, DH - .04), (cx, sd * (yo(2.2) - .032), DZ), .004)
        mp = wall(sd, -.045); b.tube('ST', [mp(cx + .1, 2.0, 0), mp(cx + .1, 2.0, .04), mp(cx + .1, 1.8, .04), mp(cx + .1, 1.8, 0)], .011, 8); b.box('K', (.05, .02, .09), mp(cx + .1, 1.7, .008), .004)
        if kind == 'sdoor': s.steps(sd, cx, w)
        for z in (1.6, 2.3, 3.0):
            for u in ((-1, 1) if kind == 'ldoor' else (1,)): b.cyl('ST', .012, .12, mp(cx + u * (w / 2 - .012), z, .006), 'Z', 8)
    # -------------------------------------------------------------- roof
    def roof(s):
        b = s.b; b.cur = 'body'
        if s.non:
            for i in range(11): # pressed extractor ventilators, staggered
                x = -8.4 + 1.68 * i; y = .52 if i % 2 else -.52; s.vent(x, y)
            for sx in (1, -1):
                for y in (-.75, .75): s.vent(sx * 10.0, y, .8)
        if s.ac:
            for sx in (1, -1): s.rmpu(sx * 9.0)
            for x in (-3.2, 0., 3.2): s.vent(x, .0, .7)
        if s.k == 'eog':
            for x in (4.6, -1.3): s.radiator(x)
            for x in (6.8, 1.65, -3.6): s.silencer(x)
            for x in (8.6, 9.8, -5.6, -7.2, -9.2): s.vent(x, .45 if x > 0 else -.45, .8)
        for sx in (1, -1): # lifting eyes, cable gland
            for y in (-1.15, 1.15): b.box('K', (.12, .05, .06), (sx * 11.2, y, roof_z(y) + .02), .01)
        b.box('K', (.35, .18, .05), (11.1, .0, TOP + .02), .012)
    def vent(s, x, y, k=1.):
        b = s.b; z = roof_z(y); t = -math.copysign(math.atan((roof_z(abs(y) - .05) - roof_z(abs(y) + .05)) / .1), y) if y else 0; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(t, 4, 'X')
        def ring(w, l, h, r, n=3): return [tuple(M @ Vector((p, q, h))) for p, q in rr(0, 0, l * k, w * k, r * k, n)]
        L = [ring(.46, .62, -.03, .08), ring(.46, .62, .012, .08), ring(.38, .54, .020, .07), ring(.34, .50, .030, .06), ring(.34, .50, .060, .06), ring(.46, .64, .062, .10), ring(.48, .66, .072, .11), ring(.48, .66, .088, .11), ring(.44, .62, .112, .10), ring(.34, .52, .132, .09), ring(.18, .36, .142, .06), ring(.02, .2, .145, .01)]; N = len(L[0]); v = sum(L, []); f = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(L) - 1) for j in range(N)]; b.add('R', v, f)
        for sx in (-1, 1):
            for sy in (-1, 1): p = M @ Vector((sx * .27 * k, sy * .19 * k, .02)); b.cyl('ST', .010, .012, tuple(p), 'Z', 6)
    def fan(s, x, y, z, r, m='K'):
        b = s.b; b.sweep('K', (x, y, 2 * r, 2 * r, r), [(.055, 0), (.055, .035), (.048, .045), (.006, .045), (0, .038), (0, -.05)], lambda u, v, d: (u, v, z + d), 8); b.cyl('DK', r, .01, (x, y, z + .004), 'Z', 28)
        for q in range(1, 6): rr_ = r * q / 5.4; b.tube('ST', [(x + rr_ * math.cos(a), y + rr_ * math.sin(a), z + .048) for a in np.linspace(0, 2 * math.pi, 25)], .0035, 4, False)
        for a in np.linspace(0, math.pi, 7)[:-1]: b.tube('ST', [(x + r * math.cos(a), y + r * math.sin(a), z + .044), (x, y, z + .056), (x - r * math.cos(a), y - r * math.sin(a), z + .044)], .0045, 4, False)
        b.cyl(m, .07, .05, (x, y, z + .02), 'Z', 14, .008)
        for k in range(6): a = 2 * math.pi * k / 6; b.box(m, (r * .78, .13, .006), (x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, z + .022), 0, 0, (.4, 0, a))
    def rmpu(s, x):
        """Roof mounted package unit: pressed casing, two condenser fans, louvred sides, lift lugs."""
        b = s.b; l, w = 2.36, 1.98; z0, z1 = 3.80, 4.20; prof = [(-w / 2, z0), (-w / 2, z0 + .22), (-w / 2 + .05, z1 - .07), (-w / 2 + .16, z1 - .01), (-.4, z1 + .02), (.4, z1 + .02), (w / 2 - .16, z1 - .01), (w / 2 - .05, z1 - .07), (w / 2, z0 + .22), (w / 2, z0)]
        xs = np.array([-l / 2, -l / 2 + .012, -l / 2 + .04, *np.linspace(-l / 2 + .2, l / 2 - .2, 7), l / 2 - .04, l / 2 - .012, l / 2]); ins = np.array([.045, .014, 0] + [0] * 7 + [0, .014, .045]); C = (0, 3.9); P = [[(x + dx, y * (1 - i), C[1] + (z - C[1]) * (1 - i * 1.2) if z > C[1] else z) for y, z in prof] for dx, i in zip(xs, ins)]; b.grid('R', P, (0, 0, 1))
        for e in (0, -1): v = P[e]; f = [list(range(len(v)))]; n = np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])); b.add('R', v, f if n[0] * (1 if e else -1) > 0 else [f[0][::-1]])
        b.box('K', (l + .10, w + .10, .03), (x, 0, 3.835), .01) if False else None
        for sy in (1, -1):
            for u in (-.62, .62): # condenser intake louvres on the flanks
                b.box('K', (.86, .02, .22), (x + u, sy * (w / 2 + .002), 3.965), .006, 1)
                for k in range(7): b.box('AL', (.80, .022, .006), (x + u, sy * (w / 2 + .012), 3.88 + k * .028), .0, 0, (sy * -.6, 0, 0))
            for u in np.linspace(-l / 2 + .1, l / 2 - .1, 8): b.cyl('ST', .009, .010, (x + u, sy * (w / 2 - .11), z1 - .016), 'Z', 6)
            for u in (-l / 2 + .16, l / 2 - .16): b.tube('ST', [(x + u - .05, sy * .70, z1 + .0), (x + u - .04, sy * .70, z1 + .055), (x + u + .04, sy * .70, z1 + .055), (x + u + .05, sy * .70, z1 + .0)], .011, 6)
        for u in (-.42, .42): s.fan(x + u, 0, z1 + .015, .34)
        for u in (-1, 1): b.box('R', (.24, 1.3, .012), (x + u * (l / 2 - .22), 0, z1 + .02), .004, 1)
        for u in (-1, 1): # flashing between unit and roof
            b.box('R', (.5, 1.5, .10), (x + u * (l / 2 + .22), 0, 3.985), .035, 2)
    def radiator(s, x):
        b = s.b; b.box('K', (2.5, 1.9, .30), (x, 0, 3.97), .035); 
        for u in (-.62, .62): s.fan(x + u, 0, 4.12, .46)
        for sy in (1, -1):
            for k in range(6): b.box('K', (2.3, .02, .008), (x, sy * .958, 3.88 + k * .035), 0, 0, (sy * -.6, 0, 0))
            for u in np.linspace(-1.15, 1.15, 7): b.cyl('ST', .011, .012, (x + u, sy * .86, 4.125), 'Z', 6)
    def silencer(s, x):
        b = s.b; b.cyl('ST', .19, 1.15, (x, .42, 4.05), 'X', 26, .03); b.cyl('ST', .19, 1.15, (x, -.42, 4.05), 'X', 26, .03)
        for y in (.42, -.42):
            for u in (-.38, .38): b.box('K', (.05, .42, .16), (x + u, y, 3.95), .006); b.cyl('K', .197, .04, (x + u, y, 4.05), 'X', 26)
            b.tube('U', [(x + .56, y, 4.05), (x + .68, y, 4.06), (x + .74, y, 4.10), (x + .76, y, 4.20)], .055, 12)
            b.cyl('DK', .045, .01, (x + .762, y, 4.203), 'Z', 12)
    # -------------------------------------------------------------- underframe
    def under(s):
        b = s.b; b.cur = 'body'
        for sd in (1, -1):
            b.box('U', (2 * EX - .1, .07, .20), (0, sd * 1.50, 1.055), .008)
            for x in np.linspace(-X_ + .4, X_ - .4, 26): b.box('U', (.012, .10, .17), (x, sd * 1.44, 1.06), 0, 0)
            b.tube('SEAMG', [(-11.3, sd * 1.30, 1.02), (11.3, sd * 1.30, 1.02)], .02, 6) if False else None
        for x in np.linspace(-X_ + .5, X_ - .5, 20):
            if 5.6 < abs(x) < 9.3 and abs(abs(x) - 7.45) < 1.4: continue
            b.box('U', (.07, 2.95, .13), (x, 0, 1.095), .006, 1); b.box('U', (.12, 2.95, .012), (x, 0, 1.032), .003, 1)
        for sx in (1, -1): b.box('U', (1.1, 2.5, .10), (sx * 7.45, 0, 1.11), .02); b.box('U', (2.2, .55, .22), (sx * 10.5, 0, 1.06), .02)
        for sx in (1, -1):
            for sd in (1, -1): b.box('Y', (.18, .10, .05), (sx * 5.35, sd * 1.50, .93), .008) # jacking pad
        pipe = lambda m, y, z, r, x0=-5.2, x1=5.2: b.tube(m, [(x0, y, z), (x0 / 2, y, z), (0, y, z), (x1 / 2, y, z), (x1, y, z)], r, 8)
        pipe('PG', -.62, 1.0, .021, -11.4, 11.4); pipe('PW', -.50, 1.0, .018, -11.4, 11.4); pipe('ST', .60, 1.0, .026, -9.6, 9.6); pipe('K', 1.36, .99, .03, -9.4, 9.4)
        for x in np.linspace(-5, 5, 9):
            b.box('ST', (.03, .22, .012), (x, -.56, .972), .002, 1); b.box('ST', (.03, .09, .012), (x, .60, .968), .002, 1)
        for h in s.C['under']: getattr(s, 'u_' + h[0])(*h[1:])
        if s.k != 'eog':
            for sx in (1, -1):
                for sd in (1, -1): s.u_bio(sx * 9.93, sd)
    def straps(s, x, l, sd, y0, y1, z0, z1=1.05):
        for u in (-l * .32, l * .32):
            for y in (y0, y1): s.b.box('U', (.05, .012, z1 - z0), (x + u, sd * y, (z0 + z1) / 2), .003, 1)
    def u_tank(s, x, l):
        """Stainless fresh water tank across the frame, with bands, dished ends and filler."""
        b = s.b; b._place('ST', ('tank', l), lambda: _tank(l), (x, 0, .705), (0, 0, 0))
        for u in (-l * .3, 0, l * .3):
            b.sweep('U', (0, .705, 2.32, .60, .20), [(0.002, -.025), (.010, -.025), (.010, .025), (.002, .025)], lambda y, z, d, u=u: (x + u, y, z) if False else (x + u + d, y, z), 5)
            for sd in (1, -1): b.box('U', (.05, .03, .22), (x + u, sd * 1.0, 1.02), .004, 1); b.cyl('ST', .012, .02, (x + u, sd * 1.178, .78), 'Y', 6)
        for sd in (1, -1):
            b.tube('ST', [(x + l * .42, sd * 1.05, .62), (x + l * .42, sd * 1.36, .62), (x + l * .42, sd * 1.44, .72)], .028, 10); b.cyl('Y', .042, .03, (x + l * .42, sd * 1.445, .735), 'Z', 12, .006); b.tube('ST', [(x - l * .4, sd * 1.0, .43), (x - l * .4, sd * 1.0, .33)], .018, 8)
            b.box('K', (.10, .014, .34), (x + l * .18, sd * 1.168, .70), .004, 1)
    def u_box(s, x, l, sd, kind='batt', h=.62, w=.80):
        """Equipment case hung from the frame: doors with gaps, hinges, latches, vents or fins."""
        b = s.b; z1 = 1.0; zc = z1 - h / 2; y = 1.44 - w / 2; b.box('K', (l, w, h), (x, sd * y, zc), .018, 3); s.straps(x, l * 1.2, sd, 1.44 - w + .05, 1.36, z1 - .05); f = sd * 1.44
        n = max(1, round(l / .62)); dw = (l - .06) / n
        for i in range(n):
            cx = x - l / 2 + .03 + dw * (i + .5); b.box('K', (dw - .018, .022, h - .07), (cx, f + sd * .006, zc), .008)
            if kind == 'fins':
                for k in range(int((dw - .1) / .035)): b.box('AL', (.006, .07, h - .16), (cx - dw / 2 + .06 + k * .035, f + sd * .045, zc), 0, 0)
            else:
                for u in (-.3, .3): b.cyl('ST', .010, .07, (cx + u * dw, f + sd * .022, zc - h / 2 + .045), 'X', 8)
                for u in (-.25, .25): b.box('ST', (.035, .018, .075), (cx + u * dw, f + sd * .024, zc + h / 2 - .075), .004); b.cyl('ST', .008, .02, (cx + u * dw, f + sd * .034, zc + h / 2 - .06), 'Y', 6)
                if kind == 'batt':
                    for k in range(5): b.box('K', (dw * .5, .016, .010), (cx, f + sd * .024, zc - .02 + k * .028), .002, 1, (sd * .5, 0, 0))
        b.tube('RB', [(x + l / 2 - .05, sd * (y + .1), z1 - .1), (x + l / 2 + .10, sd * (y + .1), z1 - .12), (x + l / 2 + .16, sd * (y + .05), 1.0), (x + l / 2 + .17, sd * 1.2, 1.06)], .022, 8)
        b.tube('RB', [(x + l / 2 - .05, sd * (y - .1), z1 - .2), (x + l / 2 + .12, sd * (y - .1), z1 - .22), (x + l / 2 + .2, sd * (y - .1), 1.0), (x + l / 2 + .2, sd * 1.0, 1.06)], .022, 8)
    def u_res(s, x, l, sd, r=.19, y=1.12):
        b = s.b; b.cyl('K', r, l, (x, sd * y, .98 - r), 'X', 28, r * .32, bs=4)
        for u in (-l * .3, l * .3): b.cyl('ST', r + .005, .045, (x + u, sd * y, .98 - r), 'X', 28); b.box('U', (.05, .07, .12), (x + u, sd * y, 1.01), .004, 1)
        b.tube('ST', [(x + l / 2 - .03, sd * y, .98 - r), (x + l / 2 + .06, sd * y, .98 - r), (x + l / 2 + .09, sd * y, .92), (x + l / 2 + .09, sd * .62, 1.0)], .015, 8); b.tube('ST', [(x, sd * y, .98 - 2 * r + .01), (x, sd * y, .98 - 2 * r - .05)], .014, 8); b.box('Y', (.09, .012, .02), (x + .04, sd * y, .98 - 2 * r - .05), .003, 1)
    def u_panel(s, x, sd):
        """Brake control frame: distributor valve, isolating cocks, pipe work."""
        b = s.b; b.box('ST', (.9, .03, .60), (x, sd * 1.18, .70), .006); s.straps(x, 1.1, sd, 1.17, 1.17, .95)
        for u in (-.42, .42): b.box('U', (.05, .24, .60), (x + u, sd * 1.28, .70), .006)
        b.cyl('K', .075, .20, (x - .2, sd * 1.30, .72), 'Z', 18, .014); b.box('K', (.17, .16, .15), (x - .2, sd * 1.28, .56), .016); b.cyl('K', .055, .13, (x + .02, sd * 1.29, .78), 'Y', 16, .01); b.box('K', (.14, .12, .22), (x + .22, sd * 1.27, .66), .014)
        for i, u in enumerate((-.34, -.08, .08, .34)): b.tube('ST', [(x + u, sd * 1.22, .98), (x + u, sd * 1.24, .86), (x + u * .8, sd * 1.24, .60), (x + u * .8, sd * 1.24, .46), (x + u * .5, sd * 1.24, .44)], .010, 6); b.cyl('PG' if i % 2 else 'PW', .022, .05, (x + u, sd * 1.25, .88), 'Y', 10, .004); b.box('Y', (.07, .012, .014), (x + u + .02, sd * 1.285, .88), .003, 1)
    def u_bio(s, x, sd):
        """Bio-retention tank below each toilet."""
        b = s.b; b.box('ST', (.86, 1.02, .50), (x, sd * .93, .70), .05, 3); y = sd * 1.44
        for u in (-.3, 0, .3): b.box('ST', (.03, 1.04, .515), (x + u, sd * .93, .70), .006, 1)
        b.cyl('ST', .11, .02, (x - .15, y + sd * .008, .70), 'Y', 20, .004); [b.cyl('ST', .010, .014, (x - .15 + .088 * math.cos(a), y + sd * .02, .70 + .088 * math.sin(a)), 'Y', 6) for a in np.linspace(0, 6.283, 9)[:-1]]
        b.cyl('ST', .055, .12, (x, sd * .8, 1.0), 'Z', 14); b.tube('ST', [(x + .3, sd * 1.2, .46), (x + .3, sd * 1.2, .36), (x + .3, sd * 1.32, .34)], .035, 10); b.box('Y', (.03, .1, .012), (x + .3, sd * 1.25, .40), .003, 1)
        for u in (-.36, .36): b.box('U', (.05, .9, .06), (x + u, sd * .93, .98), .004, 1)
    def u_fuel(s, x, l):
        b = s.b; b.box('K', (l, 2.5, .62), (x, 0, .69), .05, 3)
        for sd in (1, -1):
            for u in np.linspace(-l * .36, l * .36, 4): b.box('U', (.05, .012, .60), (x + u, sd * 1.255, .70), .003, 1)
            b.cyl('Y', .05, .05, (x + l * .2, sd * 1.30, .90), 'Y', 14, .008); b.box('ST', (.06, .014, .36), (x - l * .1, sd * 1.262, .70), .004, 1)
    # -------------------------------------------------------------- simple interior
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; CH = FL + S['ceiling_h']
        if s.k == 'eog':
            for x in (4.6, -1.3): # alternator sets seen as dark mass behind louvres
                b.box('K', (2.7, 1.3, 1.2), (x, 0, FL + .75), .06); b.cyl('K', .5, .8, (x + 1.6, 0, FL + .8), 'X', 24, .04)
            for x in (8.55, 6.75, 2.6, .7, -3.9): b.box('L', (.05, 2.9, 1.98), (x, 0, FL + .99), .004, 1)
            b.box('BL', (.5, 1.1, .12), (10.0, .85, FL + .45), .03); b.box('BL', (.1, 1.1, .5), (9.72, .85, FL + .8), .03); b.box('K', (.6, .9, .06), (9.1, -.95, FL + .75), .01)
            for i in range(5): b.box(['Y', 'K', 'L', 'BL', 'U'][i], (.7, .6, .5 + .1 * i), (-6.4 - .55 * i, (.7, -.8, .75, -.6, .7)[i], FL + .28 + .05 * i), .02)
            lampx = [10.95, 9.5, 7.65, 5.4, 3.6, 1.6, -.4, -2.3, -5.6, -7.8, -9.6, -10.95]
        else:
            bays = s.C['wx']; p = s.C['pitch']; ed = [bays[0] - p / 2 + i * p for i in range(len(bays) + 1)]; bz = S['berth_z']
            for x in ed: # partitions either side of the aisle
                b.box('L', (.035, 1.90, 1.98), (x, .56, FL + .99), .004, 1); b.box('L', (.035, .52, 1.98), (x, -1.24, FL + .99), .004, 1); b.box('L', (.03, 1.5, .24), (x, .36, FL + 2.09), .004, 1)
            for i, x in enumerate(bays):
                for sg in (-1, 1): # facing berths
                    for lv in ('lower', 'middle', 'upper'):
                        if lv == 'middle' and (s.k in ('general', 'ac2') or (i * 7 + sg) % 3 == 0): b.box('BL', (.07, 1.85, .5), (x + sg * (p / 2 - .07), .57, FL + .85), .025); continue
                        b.box('BL', (.60, 1.88, .075), (x + sg * (p / 2 - .32), .585, FL + bz[lv] - (0 if s.k != 'ac2' or lv != 'upper' else .1)), .025)
                    b.tube('ST', [(x + sg * (p / 2 - .60), -.38, FL + .05), (x + sg * (p / 2 - .60), -.38, FL + 2.2)], .014, 6)
                    if s.k in ('ac3', 'ac2') : b.box('L', (.42, .28, .10), (x + sg * (p / 2 - .32), 1.36, FL + bz['lower'] + .09), .03) # pillow / linen
                for lv in ('side_lower', 'side_upper'): b.box('BL', (p - .12, .56, .075), (x, -1.26, FL + bz[lv]), .025)
                if s.ac: # part-drawn curtains read as soft shapes behind the tinted glass
                    for sg in (-1, 1):
                        w = s.rnd.uniform(.12, .34); b.grid('C', [[(x + sg * (WW / 2 - w * q), 1.50 + .012 * math.sin(q * 26), z) for q in np.linspace(0, 1, 13)] for z in np.linspace(WZ - WH / 2 - .02, WZ + WH / 2 + .03, 5)])
                        w = s.rnd.uniform(.12, .5); b.grid('C', [[(x + sg * (WW / 2 - w * q), -1.50 + .012 * math.sin(q * 26), z) for q in np.linspace(0, 1, 13)] for z in np.linspace(WZ - WH / 2 - .02, WZ + WH / 2 + .03, 5)])
                if s.non:
                    for y in (.35, 1.0): b.cyl('ST', .17, .05, (x, y, CH - .22), 'Z', 18, .01); b.cyl('K', .03, .2, (x, y, CH - .1), 'Z', 8)
            for sx in (1, -1): # toilets
                for sd in (1, -1): b.box('L', (1.42, .035, 2.3), (sx * 9.82, sd * .52, FL + 1.15), .004, 1); b.box('L', (.035, .98, 1.98), (sx * 10.53, sd * 1.01, FL + .99), .004, 1); b.box('L', (.03, .56, .30), (sx * 10.53, sd * .80, FL + 2.13), .004, 1); b.box('AL', (.62, .02, 1.8), (sx * 9.82, sd * .495, FL + .92), .006)
                b.box('ST', (.03, .5, .4), (sx * 10.555, 1.0, FL + 1.05), .01)
            lampx = list(bays) + [10.0, 10.95, -10.0, -10.95]
        warm = (1, .86, .66) if s.non else (1, .93, .82); s.lamps = []
        for x in lampx:
            for y in ((.62, -1.0) if s.k != 'eog' and abs(x) < 9 else (0,)):
                z = CH - .03; b.box('L', (.66, .10, .035), (x, y, z), .008); b.box('E', (.60, .05, .022), (x, y, z - .025), .008); s.lamps.append((x, y, z - .07))
        b.cur = 'body'
    # -------------------------------------------------------------- decals
    def decal(s, name, cx, cz, w, h, sd, off=.0035, nx=1, nz=1, m='D', flip=False, end=0):
        x0, y0, x1, y1 = s.R[name]; P = []; U = []; mg = .5
        for j in range(nz + 1):
            row = []
            for i in range(nx + 1):
                a, c = i / nx, j / nz; uu = (x0 + mg + (x1 - x0 - 2 * mg) * (1 - a if flip else a)) / AT; vv = 1 - (y1 - mg - (y1 - y0 - 2 * mg) * c) / AT; t = (a - .5) * w; z = cz + (c - .5) * h
                if end: row.append((end * (HL + off), end * t + cx, z))
                else: row.append((cx - sd * t, sd * (yo(z) + off), z))
                U.append((uu, vv))
            P.append(row)
        s.b.grid(m, P, (end, 0, 0) if end else (0, sd, 0), U)
    def decals(s):
        b, k = s.b, s.k; b.cur = 'decals'; blocked = sorted((q[1] - q[3] / 2 - .046, q[1] + q[3] / 2 + .046) for q in s.O if q[2] - q[4] / 2 < 1.72)
        for sd in (1, -1):
            x = -EX; segs = []
            for a, c in blocked + [(EX, EX)]:
                while a - x > .05: e = min(a, x + 5.2); segs.append((x, e)); x = e
                x = c
            for i, (a, c) in enumerate(segs): # grime runs along the sole bar
                u = s.R['grime']; f = (c - a) / 6.; o = s.rnd.uniform(0, 1 - f); R0 = dict(s.R); s.R['_g'] = (u[0] + o * AT, u[1], u[0] + (o + f) * AT, u[3]); s.decal('_g', (a + c) / 2, (Z0 + .004 + 1.74) / 2, c - a, 1.74 - Z0, sd, .0022, max(1, int((c - a) / .8)), 6, flip=bool(i % 2))
            for q in blocked:
                if q[0] > -EX: s.decal('_g', (q[0] + q[1]) / 2, (Z0 + FL - .03) / 2, q[1] - q[0], FL - .03 - Z0, sd, .0022, 1, 3)
            for kind, cx, cz, w, h, r in s.O:
                if kind in ('win', 'louvre', 'toilet'): s.decal('streak', cx, cz - h / 2 - .035 - .24, w * 1.05, .46, sd, .003, 3, 3, flip=s.rnd.random() < .5)
            for i in range(6): s.decal('streak', -EX + 1.9 + i * 3.9, 3.14, 3.7, .27, sd, .003, 4, 2, flip=bool(i % 2))
            T = lambda n, x, z, w, h: s.decal(n, x, z, w, h, sd, .0055, max(1, int(w / .4)), 2)
            if k != 'eog':
                for sx in (1, -1): T('num', sx * 8.1, 1.74, 1.55, .19); T('cls', sx * 9.34, 2.21, .40, .25); T('pit', sx * 6.6, 1.24, .42, .178)
                T('ir', 0, 3.10, 2.6, .20 * 1.05) if False else None; T('code', 4.9, 1.74, .62, .19); T('tare', -5.2, 1.27, .40, .21); T('cls2', 5.4, 3.06 - .0, .0, .0) if False else None
                for sx in (1, -1): T('cls2', sx * (9.34 if s.non else 8.9), 3.09, .52, .205)
                if k == 'general':
                    for sx in (1, -1): s.decal('stripes', sx * 10.22, 3.06, .50, .30, sd, .005, 2, 2); s.decal('stripes', sx * 11.52, 3.06, .30, .30, sd, .005, 2, 2)
                if s.ac:
                    for i in (2, len(s.C['wx']) - 3): T('emerg', s.C['wx'][i], WZ - WH / 2 - .175, .36, .12)
                T('water', s.C['under'][0][1] + .95, 1.12, .24, .176)
            else:
                T('num', 9.45, 1.74, 1.35, .165); T('num', -7.3, 1.74, 1.35, .165); T('code', 2.47, 1.74, .48, .147); T('aux1', 9.55, 3.06, .72, .232); T('aux2', -5.6 - 1.45, 3.08, .72, .232); T('aux3', 2.63, 2.5, .72, .16) if False else None; T('aux3', 4.6, 3.10, 1.05, .233); T('aux3', -1.3, 3.10, 1.05, .233); T('tare', -4.4, 1.27, .40, .21); T('hv', 2.47, 2.4, .24, .24); T('pit', -10.2, 1.24, .42, .178)
            for sx in (1, -1): T('lift', sx * 5.35, 1.11, .17, .144)
        for sx in (1, -1):
            s.decal('soot', 0, 1.4, 3.0, 1.0, 1, .004, 6, 3, end=sx); s.decal('num', sx * 1.02 if False else -1.13 * 1, 1.24, .0, .0, 1, end=sx) if False else None
            s.decal('hv', sx * -1.02 * 1, 3.32, .19, .19, 1, .006, end=sx)
        # roof soot
        for i in range(7):
            x = -9.6 + i * 3.2; x0, y0, x1, y1 = s.R['soot']; P = [[(x + (u - .5) * 3.6, *roof_pt(math.pi * (.06 + .88 * v), .0155)) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 18)]; b.grid('D', P, (0, 0, 1), [((x0 + (x1 - x0) * u) / AT, 1 - (y0 + (y1 - y0) * v) / AT) for v in np.linspace(0, 1, 18) for u in np.linspace(0, 1, 5)]) if False else None
        b.cur = 'body'
        # boards: opaque plates with UV 0..1 for runtime canvases
        def board(node, m, cx, cz, w, h, sd):
            b.cur = 'body'; b.box('AL', (w + .05, .012, h + .05), (cx, sd * (yo(cz) + .005), cz), .003); b.cur = node; P = [[(cx - sd * (a - .5) * w, sd * (yo(cz) + .0125), cz + (c - .5) * h) for a in (0, 1)] for c in (0, 1)]; b.grid(m, P, (0, sd, 0), [(0, 0), (1, 0), (0, 1), (1, 1)]); b.cur = 'body'
        for sd in (1, -1):
            bx = 9.34 if k != 'eog' else 0
            for sx in (1, -1): board('coachboard', 'CB', sx * (bx or 10.22), 2.555, .36, .30, sd)
            board('destboard', 'DB', 0 if k != 'eog' else -3.95, 1.735, 1.60 if k != 'eog' else 1.3, .25 if k != 'eog' else .203, sd)
        if k == 'eog':
            b.cur = 'tail_lamps'
            for sg in (1, -1): x = -(HL + .05); b.cyl('K', .085, .09, (x, sg * 1.28, 2.85), 'X', 22, .012); b.cyl('ET', .062, .02, (x - .045, sg * 1.28, 2.85), 'X', 22, .006)
            b.cur = 'lv_board'; s.decal('lv', 1.08, 2.45, .40, .40, 1, .075, end=-1); b.box('K', (.012, .43, .43), (-(HL + .066), 1.08, 2.45), .004); b.cur = 'body'
    # -------------------------------------------------------------- finish
    def finish(s):
        M = materials(); M['SEAM'] = M['A']; M['PG'] = M['Y']; M['PW'] = M['ST']; M['D'] = tex_mat('DECAL_coach', s.atlas_png, True, .7); M['CB'] = tex_mat('BOARD_coach', s.boards['board'], False, .5); M['DB'] = tex_mat('BOARD_dest', s.boards['dest'], False, .5); O = {}
        for n, G in s.b.g.items():
            V = np.concatenate(G['v']); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], G['f']); keys = sorted(set(id_ for id_ in (M[k].name for k in G['m']))); ix = {}
            for k in keys: ix[k] = len(me.materials); me.materials.append(bpy.data.materials[k])
            me.polygons.foreach_set('material_index', np.array([ix[M[k].name] for k in G['m']], np.int32)); me.update(); o = link(bpy.data.objects.new(n, me)); O[n] = o
            nl = len(me.loops); lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); pn = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', pn); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); ax = np.repeat(np.abs(pn.reshape(-1, 3)).argmax(1), lt); C = V[lv]; uv = np.where((ax == 0)[:, None], C[:, [1, 2]], np.where((ax == 1)[:, None], C[:, [0, 2]], C[:, [0, 1]])).astype(np.float32); p = 0
            for q, u in zip(G['f'], G['uv']):
                if u: uv[p:p + len(q)] = u
                p += len(q)
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); bad = me.validate(); smooth_angle(o, 38)
            if n not in ('decals', 'glass', 'coachboard', 'destboard'):
                if n == 'interior_simple': densify(o, 1.0, 3); smooth_angle(o, 38)
                mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=60); O[n] = apply(o)
            print(f'  {n}: {tris([O[n]])} tris')
        return O
def C_seams(s, O):
    """Weld seams of the side wall: between bays, clear of openings and boards."""
    xs = [x for x in np.arange(-10.3, 10.4, 1.8 if s.k in ('sleeper', 'general') else 1.72)] if s.k == 'eog' else [s.C['wx'][0] - s.C['pitch'] / 2 + i * s.C['pitch'] for i in range(0, len(s.C['wx']) + 1)] + [10.32, -10.32]
    return [x for x in xs if not any(abs(x - q[1]) < q[3] / 2 + .06 for q in O)]
def _tank(l):
    bm = bmesh.new(); L = []; pr = [(-l / 2 - .06, .55), (-l / 2 - .045, .75), (-l / 2 - .015, .92), (-l / 2 + .02, .985), (-l / 2 + .05, 1), (0, 1), (l / 2 - .05, 1), (l / 2 - .02, .985), (l / 2 + .015, .92), (l / 2 + .045, .75), (l / 2 + .06, .55)]
    for x, k in pr: q = (1 - k) * .6; L.append([bm.verts.new((x, y, z)) for y, z in rr(0, 0, 2.32 - q, .60 - q, max(.02, .20 - q / 2), 6)])
    n = len(L[0])
    for a, c in zip(L, L[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); return bm
X_ = 11.68

def build(id, C, bake=True, previews=True):
    import time; t0 = time.time(); reset(3); s = Coach(C); s.atlas_png, s.R, s.boards = atlas(id, C); s.shell(); s.windows(); s.roof(); s.under(); s.interior(); s.decals(); O = s.finish(); print(f'built {id}: {tris(O.values())} tris in {time.time()-t0:.0f}s')
    if "--quick" in sys.argv: bake = False
    for x, y, z in s.lamps: lamp('AREA', (x, y, z), 14 if s.k != 'eog' else 16, (1, .87, .68) if s.non else (1, .93, .82), .6, size_y=.08)
    if s.k != 'eog' or 1:
        for x in (DX, -DX): lamp('POINT', (x, 0, FL + 2.1), 5, (1, .87, .68), .08)
    if bake:
        g = [O[k] for k in O if k not in ('glass',)]; hid = [O[k] for k in ('glass', 'decals') if k in O]
        O['glass'].hide_render = True; O['decals'].hide_render = False
        # a ground plane catches the sky so undersides are not lit from below
        gp = box('GROUND', (60, 40, .02), (0, 0, -.25), mat('GROUNDM', '#6a6052', .95)); O['decals'].location.z = 0; dec = O['decals']; dec.hide_render = True
        bake_light([o for o in g if o is not dec], samples=C.get("bake", 20), lamp_gain=2.0 if s.ac else 1.15); dec.hide_render = False; bpy.data.objects.remove(gp); O['glass'].hide_render = False; copy_bake(O['body'], [dec, O['coachboard'], O['destboard']]); print(f'baked in {time.time()-t0:.0f}s')
    if previews:
        P = f'{id}'; e = '-q' if not bake else ''
        for n, eye, at, env, ln in C.get('shots', SHOTS): preview(f'{P}{e}-{n}', eye, at, env, ln, (960, 540), 10)
    for n in ('door_fl', 'door_fr', 'door_rl', 'door_rr'):
        o = O.pop(n); sx = 1 if n[5] == 'f' else -1; sd = 1 if n[6] == 'l' else -1; pv = Vector((sx * (DX + DW / 2 - .01), sd * (yo(2.2) - .06), FL)); o.data.transform(Matrix.Translation(-pv)); o.name = n + '_mesh'; o.data.name = n + '_mesh'; h = link(bpy.data.objects.new(n, None)); h.location = pv; o.parent = h; h['open'] = round(sx * sd * 1.48, 3); O[n] = h; O[n + '_mesh'] = o
    for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    export(id, list(O.values())); return O
def copy_bake(src, dst):
    """Give thin overlays the light baked on the wall behind them."""
    from mathutils.kdtree import KDTree
    me = src.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = np.empty(n * 4, np.float32); me.color_attributes[BAKE_ATTR].data.foreach_get('color', c); c = c.reshape(-1, 4); keep = np.where((np.abs(co[:, 1]) > 1.5) | (np.abs(co[:, 0]) > 11.6))[0]; kd = KDTree(len(keep))
    for i in keep: kd.insert(co[i], int(i))
    kd.balance()
    for o in dst:
        a = o.data.color_attributes.get(BAKE_ATTR) or o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = 0; out = np.zeros((len(o.data.vertices), 4), np.float32)
        for i, v in enumerate(o.data.vertices): near = kd.find_n(v.co, 6); w = np.array([1 / (d + .02) for _, _, d in near]); out[i] = (c[[j for _, j, _ in near]] * w[:, None]).sum(0) / w.sum()
        out[:, :3] = np.minimum(out[:, :3], .12); a.data.foreach_set('color', out.ravel())
SHOTS = [('d', (15.5, -7.5, 6.8), (8.0, 0, 2.6), 'day', 34)]
def bays(n, pitch, first): return [first + i * pitch for i in range(n)]
