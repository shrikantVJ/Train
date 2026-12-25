"""int_ac3: LHB AC 3-tier interior. 9 bays, 72 berths, bay pitch 1.80 m, first bay centre x = -7.2 (bay n centre = -7.2 + (n-1)*1.8; bay 5 is x = 0).
Vehicle frame as specs.LHB: Blender +X front, +Y left (main berths), origin rail top. Everything is written floor-relative and lifted by floor_h.
Run: tools/slot.sh python3 blender/assets/int_ac3.py [--quick] [--view name] ; then tools/slot.sh node tools/asset.mjs int_ac3
Interaction nodes are EMPTIES at the hinge with mesh children, so mesh quantisation cannot move the pivots. Limits sit in node extras (userData)."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
from specs import LHB
from PIL import Image, ImageDraw, ImageFont
FZ = LHB['floor_h']; LG = 1.; PITCH = 1.80; X0 = -7.2; NB = 9; HERO = (4, 5); W = 1.545; PT = .0175
QUICK = '--quick' in sys.argv; SAFE = '--safe' in sys.argv; log = lambda *a: print(*a, flush=True); TEXD = '/tmp/ac3'; os.makedirs(TEXD, exist_ok=True)
rng = random.Random(22102); reset(22102); I4 = np.eye(4)

# ------------------------------------------------------------------ mesh accumulator
B = {}          # B[group][material] = list of (V, quads, tris, uv or None, cos threshold)
NODES = {}      # group -> dict(pivot, rot, extras)
CUR = ['static_b']; STK = [I4]; LD = [2]   # LD: detail level, 2 = hero bays, 1 = neighbours and ends, 0 = far bays
class grp:
    def __init__(s, name, pivot=None, rot=(0, 0, 0), **extras):
        s.n = name
        if pivot is not None: NODES[name] = dict(pivot=tuple(pivot), rot=rot, extras=extras)
    def __enter__(s): CUR.append(s.n)
    def __exit__(s, *a): CUR.pop()
class tf:
    """Push a transform: move, scale signs (mirror) and euler."""
    def __init__(s, at=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0)):
        s.m = np.array(Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1)))
    def __enter__(s): STK.append(STK[-1] @ s.m)
    def __exit__(s, *a): STK.pop()
def emit(m, V, Q=(), T=(), uv=None, ang=50, weld=False):
    V = np.asarray(V, float).reshape(-1, 3); Q = np.asarray(Q, int).reshape(-1, 4); T = np.asarray(T, int).reshape(-1, 3)
    if weld:
        _, ix, inv = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); V = V[ix]; Q = inv[Q]; T = inv[T]
    if len(Q) and uv is None:
        d = np.stack([Q[:, k] == Q[:, (k + 1) % 4] for k in range(4)], 1) if weld else np.stack([np.abs(V[Q[:, k]] - V[Q[:, (k + 1) % 4]]).max(1) < 1e-7 for k in range(4)], 1); bad = d.any(1)
        if bad.any(): T = np.concatenate([T] + [np.delete(q, k)[None] for q, dd in zip(Q[bad], d[bad]) if dd.sum() == 1 for k in [int(dd.argmax())]]).astype(int); Q = Q[~bad]
    M = STK[-1]; V = V @ M[:3, :3].T + M[:3, 3]
    if np.linalg.det(M[:3, :3]) < 0:
        Q = Q[:, ::-1]; T = T[:, ::-1]
        if uv is not None: uv = (uv[0][:, ::-1], uv[1][:, ::-1])
    B.setdefault(CUR[-1], {}).setdefault(m, []).append((V, Q, T, uv, math.cos(math.radians(ang))))

# ------------------------------------------------------------------ primitives
def cbox(m, size, at=(0, 0, 0), c=.003, rot=(0, 0, 0)):
    """Chamfered box, 44 triangles."""
    h = np.array(size) / 2; c = min(c, h.min() * .8); V = []; S = [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; ID = {}
    for s in S:
        for a in range(3): p = h - c; p = p * s; p[a] = s[a] * h[a]; ID[s, a] = len(V); V.append(p)
    Q = []; T = []; V = np.array(V)
    def orient(f): 
        p = V[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); return f if n @ p.mean(0) > 0 else f[::-1]
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            f = []
            for sb, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1)): t = [0] * 3; t[a] = s; t[b] = sb; t[d] = sd; f.append(ID[tuple(t), a])
            Q.append(orient(tuple(f)))
        for sb in (-1, 1):
            for sd in (-1, 1):
                t = [0] * 3; t[b] = sb; t[d] = sd; t[a] = -1; u = tuple(t); t[a] = 1; v = tuple(t); Q.append(orient((ID[u, b], ID[v, b], ID[v, d], ID[u, d])))
    for s in S: T.append(orient((ID[s, 0], ID[s, 1], ID[s, 2])))
    with tf(at, rot=rot): emit(m, V, Q, T)
def rbox(m, size, at=(0, 0, 0), r=.01, s=2, div=None, xs=None, ys=None, zs=None, rot=(0, 0, 0), disp=None, skip=()):
    """Rounded box with chosen interior divisions; disp(P, N) moves points (soft goods)."""
    if disp is None:
        if LD[-1] == 0 and not div or LD[-1] < 2 and max(size) < .12: return cbox(m, size, at, r * .7, rot)
        s = 1 if LD[-1] < 2 or max(size) < .25 else s; div = div and div * (2.2, 1.5, 1)[LD[-1]]
    elif LD[-1] < 2: s = max(1, s - 1); div = div and div * (2.2 - .8 * LD[-1])
    h = np.array(size) / 2; r = min(r, h.min() * .98); L = []
    for a, ex in enumerate((xs, ys, zs)):
        i = h[a] - r
        if ex is None: n = max(1, int(math.ceil(2 * i / div))) if div else 1; ex = np.linspace(-i, i, n + 1)
        ex = np.clip(np.asarray(ex, float), -i, i); o = [math.tan(math.pi / 4 * k / s) for k in range(s, 0, -1)]
        L.append((np.concatenate([[-i] * s, ex, [i] * s]), np.concatenate([[-v for v in o], [0] * len(ex), o[::-1]])))
    V = []; Q = []; Nn = []; n0 = 0
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; cb, ob = L[b]; cd, od = L[d]; nb, nd = len(cb), len(cd)
        for sg in (-1, 1):
            if (a, sg) in skip: continue
            C = np.zeros((nb, nd, 3)); D = np.zeros((nb, nd, 3)); C[..., a] = sg * (h[a] - r); D[..., a] = sg; C[..., b] = cb[:, None]; D[..., b] = ob[:, None]; C[..., d] = cd[None]; D[..., d] = od[None]
            D /= np.linalg.norm(D, axis=2, keepdims=True); V.append((C + D * r).reshape(-1, 3)); Nn.append(D.reshape(-1, 3))
            g = n0 + np.arange(nb * nd).reshape(nb, nd); q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); Q.append(q if sg > 0 else q[:, ::-1]); n0 += nb * nd
    V = np.concatenate(V); Q = np.concatenate(Q); Nn = np.concatenate(Nn)
    if disp: V = disp(V, Nn)
    with tf(at, rot=rot): emit(m, V, Q, ang=62, weld=True)
def sheet(m, P, facing=None, cu=False, cv=False, uv=None, ang=50, flip=None):
    """Grid of points [i][j]. `facing` is a direction (or a callable centre->direction) the normals should look at."""
    P = np.asarray(P, float); a, b = P.shape[:2]; g = np.arange(a * b).reshape(a, b)
    if cu: g = np.concatenate([g, g[:1]])
    if cv: g = np.concatenate([g, g[:, :1]], 1)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3)
    if facing is not None:
        n = np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 0]]).sum(0); flip = n @ np.array(facing, float) < 0
    if flip: q = q[:, ::-1]
    u = None
    if uv is not None: U = np.asarray(uv, float).reshape(-1, 2); u = (U[q], np.zeros((0, 3, 2)))
    emit(m, V, q, uv=u, ang=ang); return flip
def lathe(m, prof, at=(0, 0, 0), seg=16, axis='Z', ang=40):
    """prof: [(r, z)] bottom to top, outward normals."""
    seg = max(5, int(round(seg * (.55, .75, 1)[LD[-1]])))
    t = np.linspace(0, 2 * math.pi, seg, endpoint=False); P = np.array([[(r * math.cos(a), r * math.sin(a), z) for a in t] for r, z in prof]); g = np.arange(len(prof) * seg).reshape(-1, seg); g2 = np.roll(g, -1, 1)
    q = np.stack([g[:-1], g2[:-1], g2[1:], g[1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3); T = []
    ring = abs(prof[0][1] - prof[-1][1]) < .006 and prof[0][0] > 1e-6 and prof[-1][0] > 1e-6
    for k, f in ((0, -1), (len(prof) - 1, 1)):
        if prof[k][0] > 1e-6 and not ring: V = np.vstack([V, [0, 0, prof[k][1]]]); c = len(V) - 1; T += [(c, *( (g[k, i], g2[k, i]) if f > 0 else (g2[k, i], g[k, i]) )) for i in range(seg)]
    R = {'Z': (0, 0, 0), 'X': (0, math.pi / 2, 0), 'Y': (-math.pi / 2, 0, 0)}[axis]
    with tf(at, rot=R): emit(m, V, q, T, ang=max(ang, 360 / seg + 4))
def plate(m, size, at):
    """Unchamfered open-backed box for slots and tiny insets, 10 triangles."""
    h = np.array(size) / 2; V = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * h + at; emit(m, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def cylr(m, r, h, at=(0, 0, 0), seg=14, axis='Z', b=.002):
    lathe(m, [(r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2)], at, seg, axis, 50)
def fil(pts, rad=.03, n=4):
    """Round the corners of a polyline."""
    n = max(1, n - (2, 1, 0)[LD[-1]]); P = [np.array(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; k = min(rad, lu * .49, lv * .49)
        for t in np.linspace(0, 1, n + 1): out.append((1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t * t * (b + v * k))
    return out + [P[-1]]
def pipe(m, pts, r, seg=8, closed=False, cap=True):
    seg = max(4, int(round(seg * (.6, .8, 1)[LD[-1]]))); P = np.array(pts, float); n = len(P); d = np.roll(P, -1, 0) - P; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    if closed: t = d + np.roll(d, 1, 0)
    else: d[-1] = d[-2]; t = d + np.vstack([d[:1], d[:-1]])
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); u = np.cross(t[0], [0, 0, 1] if abs(t[0][2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); R = []; a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    for i in range(n):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); R.append(P[i] + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    R = np.array(R); g = np.arange(n * seg).reshape(n, seg)
    if closed: g = np.concatenate([g, g[:1]])
    g2 = np.roll(g, -1, 1); q = np.stack([g[:-1], g2[:-1], g2[1:], g[1:]], -1).reshape(-1, 4); V = R.reshape(-1, 3); T = []
    if cap and not closed: V = np.vstack([V, P[0], P[-1]]); T = [(n * seg, (i + 1) % seg, i) for i in range(seg)] + [(n * seg + 1, (n - 1) * seg + i, (n - 1) * seg + (i + 1) % seg) for i in range(seg)]
    emit(m, V, q, T, ang=360 / seg + 5)
def rr(hw, hh, r, kw=8, kh=6, ka=4):
    """Rounded rectangle loop with constant topology, counter-clockwise in (x, z)."""
    r = min(r, hw, hh); o = []
    for cx, cz, a0, L, k in ((hw - r, hh - r, 0, (-1, 0), kw), (-hw + r, hh - r, 90, (0, -1), kh), (-hw + r, -hh + r, 180, (1, 0), kw), (hw - r, -hh + r, 270, (0, 1), kh)):
        for t in range(ka + 1): a = math.radians(a0 + 90 * t / ka); o.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        x, z = o[-1]; ln = 2 * (hw - r) if L[0] else 2 * (hh - r)
        for t in range(1, k): o.append((x + L[0] * ln * t / k, z + L[1] * ln * t / k))
    return np.array(o)
def screw(at, n=(0, -1, 0), r=.0045, m=None):
    if LD[-1] == 0: return
    q = Vector((0, 0, 1)).rotation_difference(Vector(n)).to_euler()
    with tf(at, rot=q): lathe(m or STEEL, [(r, 0), (r * .7, r * .5)], seg=7, ang=60)
def sign(cell, at, n, w, h, back=True):
    """Printed plate in WORLD (floor-relative) space so text never mirrors. cell = (u0, v0, u1, v1) in atlas."""
    n = np.array(n, float); up = np.array((0, 0, 1.)); r = np.cross(up, n); c = np.array(at, float) + n * .0032
    if back: s = np.abs(r) * (w + .006) + np.abs(up) * (h + .006) + np.abs(n) * .005; cbox(PLATE, s, np.array(at) + n * .0005, .0015)
    P = np.array([[c - r * w / 2 - up * h / 2, c - r * w / 2 + up * h / 2], [c + r * w / 2 - up * h / 2, c + r * w / 2 + up * h / 2]]); u0, v0, u1, v1 = cell
    sheet('signage', P, facing=n, uv=[[(u0, v0), (u0, v1)], [(u1, v0), (u1, v1)]])
def noise(x, y, k=1., s=0):
    return (np.sin(x * 7.1 * k + 1.3 * np.sin(y * 5.3 * k + s) + s) + np.sin(y * 8.7 * k + 1.7 * np.sin(x * 4.1 * k - s) + 2.1 * s) + .6 * np.sin((x + y) * 13.3 * k + 2 * np.sin(x * 9 * k + s))) / 2.6

# ------------------------------------------------------------------ materials (T_ = shared tiling sets, UV in metres)
WALL = 'T_painted_metal__frp_wall'; WALL2 = 'T_painted_metal__frp_lower'; CEIL = 'T_painted_metal__ceiling'; LAM = 'T_laminate__partition'; LAM2 = 'T_laminate__table'; BLUE = 'T_rexine__berth_blue'; GREY = 'T_rexine__berth_grey'
PIPING = 'piping'; TRAY = 'T_painted_metal__tray'; ALU = 'T_aluminium__trim'; STEEL = 'T_steel_brushed__tube'; DARK = 'T_rubber__black'; FLOOR = 'T_vinyl_floor__floor'; CARPET = 'T_fabric__carpet'; CURT = 'T_fabric__curtain'; BLIND = 'T_fabric__blind'
SHEETW = 'T_fabric__linen'; BLNK = 'T_fabric__blanket'; BLNK2 = 'T_fabric__blanket_stripe'; PLATE = 'plate_white'; RED = 'red_enamel'; GLASS = 'GLASS_window'; BAGR = 'bag_shell'; BAGN = 'T_fabric__bag'; PLAST = 'plastic_dark'; PERF = 'perforated'; WATER = 'GLASS_bottle'
def materials():
    def m(n, c, r=.5, me=0., **k): x = mat(n, c, r, me, **k); return x
    m(WALL, '#cfccc2', .42); m(WALL2, '#8f9aa1', .45); m(CEIL, '#d8d7d0', .5); m(LAM, '#aab4b6', .35); m(LAM2, '#8d8579', .3); m(BLUE, '#27436b', .42); m(GREY, '#6f7f92', .45); m(PIPING, '#9fb0c2', .5); m(TRAY, '#9aa1a4', .4)
    m(ALU, '#c9ccce', .32, 1.); m(STEEL, '#c4c6c6', .25, 1.); m(DARK, '#23252a', .75); m(FLOOR, '#7f868c', .4); m(CARPET, '#3a4660', .95); m(CURT, '#4f6684', .9); m(BLIND, '#a9b1ae', .85); m(SHEETW, '#dcdad2', .9); m(BLNK, '#6b4630', .97); m(BLNK2, '#a98a63', .97)
    m(PLATE, '#cfd0cb', .4); m(RED, '#a81f1a', .32, coat=.4); m(BAGR, '#6a2230', .33, coat=.3); m(BAGN, '#4a5048', .92); m(PLAST, '#2b2e33', .4); m('bag_blue', '#1e3a52', .35, coat=.3); m('leather_brown', '#4b2f1e', .55); m('tea', '#8a5530', .2); m('paper_cup', '#d9cfbd', .8); m('screen_black', '#07080a', .08); m('mirror', '#e6e9ea', .04, 1.); m('blue_plastic', '#1f5fa8', .35)
    m(GLASS, '#b9c9c6', .05, transmission=.0, alpha=.16); m(WATER, '#bcd6e4', .05, alpha=.3)
    m('EMIT_led', '#f4f0e6', .5, emit=(1, .93, .82), emit_strength=5.5); m('EMIT_night', '#4060ff', .5, emit=(.12, .28, 1), emit_strength=1.6); m('EMIT_reading', '#fff2d8', .5, emit=(1, .82, .58), emit_strength=4); m('EMIT_dot', '#40ff70', .5, emit=(.2, 1, .4), emit_strength=2)
    # perforated ceiling: 80 mm tile, 5 mm holes at 10 mm staggered pitch
    n = 256; yy, xx = np.mgrid[0:n, 0:n] / n * 8; k = np.minimum(np.hypot((xx % 1) - .5, (yy % 1) - .5), 9); hole = np.clip((.27 - k) / .07 + .5, 0, 1); al = np.array([205, 204, 198]) * (1 - .86 * hole[..., None]); Image.fromarray(al.astype(np.uint8)).save(f'{TEXD}/perf_a.png')
    h = -hole; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); N = np.stack([-gx * 1.2, gy * 1.2, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).astype(np.uint8)).save(f'{TEXD}/perf_n.png')
    tex(PERF, 'perf_a.png', 'perf_n.png', .45); atlas(); tex('signage', 'sign.png', None, .38)
def tex(name, a, n, rough):
    m = mat(name, (.8, .8, .8), rough); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEXD}/{a}'); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if n: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEXD}/{n}'); t.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
CELL = {}
def atlas():
    S = 1024; im = Image.new('RGB', (S, S), '#cfd0cb'); d = ImageDraw.Draw(im); LB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; F = lambda z: ImageFont.truetype(LB, z)
    try: ImageFont.truetype(f'{TEXD}/deva.ttf', 20); deva = True
    except OSError: deva = False
    H = lambda z: ImageFont.truetype(f'{TEXD}/deva.ttf', z)
    kinds = [('LOWER', 'लोअर'), ('MIDDLE', 'मिडिल'), ('UPPER', 'अपर')] * 2 + [('SIDE LOWER', 'साइड लोअर'), ('SIDE UPPER', 'साइड अपर')]
    def reg(k, x, y, w, h): CELL[k] = (x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S)
    for i in range(72):
        x, y = (i % 8) * 128, (i // 8) * 64; e, hi = kinds[i % 8]; d.rectangle((x + 1, y + 1, x + 126, y + 62), fill='#1d3557'); d.text((x + 8, y + 32), str(i + 1), font=F(40), fill='#f2f1ea', anchor='lm')
        if deva: d.text((x + 92, y + 19), hi, font=H(15), fill='#f2f1ea', anchor='mm')
        d.text((x + 92, y + 42), e, font=F(10 if ' ' in e else 13), fill='#f2f1ea', anchor='mm'); reg(i + 1, x, y, 128, 64)
    def lab(k, x, y, w, h, bg, fg, lines):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg); d.rectangle((x + 4, y + 4, x + w - 5, y + h - 5), outline=fg, width=2)
        for (t, z, dv), yy in zip(lines, np.linspace(0, h, len(lines) + 2)[1:-1]):
            if dv and not deva: continue
            d.text((x + w / 2, y + yy), t, font=(H if dv else F)(z), fill=fg, anchor='mm')
        reg(k, x, y, w, h)
    lab('alarm', 0, 580, 384, 128, '#b3201a', '#f6efe2', [('गाड़ी खड़ी करने के लिए जंजीर खींचिए', 21, 1), ('TO STOP TRAIN PULL CHAIN', 25, 0), ('Penalty for use without reasonable cause', 16, 0)])
    lab('exit', 384, 580, 320, 128, '#14623a', '#f3f5ee', [('आपातकालीन खिड़की', 30, 1), ('EMERGENCY WINDOW', 27, 0)])
    lab('socket', 704, 580, 256, 64, '#d6d5cf', '#22262b', [('110 V  MOBILE / LAPTOP', 17, 0)]); lab('push', 704, 644, 128, 64, '#1d3557', '#f2f1ea', [('धक्का दें', 18, 1), ('PUSH', 20, 0)]); lab('pull', 832, 644, 128, 64, '#1d3557', '#f2f1ea', [('खींचें', 18, 1), ('PULL', 20, 0)])
    lab('fire', 0, 712, 256, 96, '#b3201a', '#f6efe2', [('अग्निशामक', 26, 1), ('FIRE EXTINGUISHER', 21, 0)]); lab('wcw', 256, 712, 256, 96, '#1d3557', '#f2f1ea', [('शौचालय', 30, 1), ('TOILET  -  WESTERN', 20, 0)]); lab('wci', 512, 712, 256, 96, '#1d3557', '#f2f1ea', [('शौचालय', 30, 1), ('TOILET  -  INDIAN', 20, 0)])
    lab('linen', 768, 712, 256, 96, '#d6d5cf', '#22262b', [('LINEN', 30, 0), ('ATTENDANT ONLY', 17, 0)]); lab('nosmoke', 0, 812, 256, 96, '#d6d5cf', '#a81f1a', [('धूम्रपान निषेध', 26, 1), ('NO SMOKING', 26, 0)]); lab('elec', 256, 812, 256, 96, '#e0b02c', '#1b1b1b', [('DANGER  415 V', 27, 0), ('SWITCH PANEL', 20, 0)]); lab('berths', 512, 812, 384, 96, '#1d3557', '#f2f1ea', [('AC 3 TIER', 32, 0), ('BERTHS 1 - 72', 22, 0)])
    # a worn newspaper-like page (invented blocks, no text copied)
    x, y = 896, 812; d.rectangle((x, y, x + 127, y + 211), fill='#d8d2c2'); r = random.Random(4); d.rectangle((x + 8, y + 8, x + 119, y + 24), fill='#3a3834')
    for c in range(3):
        for l in range(26):
            yy = y + 32 + l * 6.6
            if c == 1 and l < 10: continue
            d.line((x + 8 + c * 38, yy, x + 8 + c * 38 + r.randint(22, 34), yy), fill='#7d786c', width=2)
    d.rectangle((x + 46, y + 32, x + 80, y + 92), fill='#8b8679'); reg('paper', 896, 812, 128, 212)
    im.save(f'{TEXD}/sign.png')

# ------------------------------------------------------------------ cross-section
AZ = 2.225   # aisle duct underside
def ceil_z(y):
    y = float(y)
    if y > 1.12: t = min(1, (y - 1.12) / (W - 1.12)); return 1.90 + .43 * math.sqrt(max(0, 1 - t * t))
    if y < -1.25: t = min(1, (-1.25 - y) / (W - 1.25)); return 1.98 + .32 * math.sqrt(max(0, 1 - t * t))
    if y > -.30: return 2.33
    if y > -.38: return AZ + (y + .38) / .08 * .105
    if y > -1.00: return AZ
    if y > -1.06: return AZ + (-1.00 - y) / .06 * .075
    return 2.30

# ------------------------------------------------------------------ soft goods
def pad(m, L, w, t, at, rot=(0, 0, 0), seams=(), seed=0, crown=.012, r=.024, nx=11, ny=24, piping=True, wrinkle=1., back=False):
    """Upholstered cushion: long axis Y (L), depth X (w). Stitched seams across, edge puckers, crown."""
    ld = LD[-1]; nx = (3, 5, max(4, int(nx * .8)))[ld]; ny = int(ny * (.25, .5, .72)[ld]); wrinkle *= (.5, .8, 1)[ld]; i = L / 2 - r; ys = np.linspace(-i, i, ny + 1); ys = np.unique(np.round(np.concatenate([[y for y in ys if all(abs(y - s) > .02 for s in seams)]] + [([s - .012, s, s + .012] if ld < 2 else [s - .013, s - .004, s + .004, s + .013]) for s in seams]), 5)); xs = np.linspace(-(w / 2 - r), w / 2 - r, nx + 1)
    def disp(P, N):
        x, y = P[:, 0] / (w / 2), P[:, 1] / (L / 2); up = np.clip(N[:, 2], 0, 1); e = np.minimum(w / 2 - np.abs(P[:, 0]), L / 2 - np.abs(P[:, 1])); z = crown * (1 - np.abs(x) ** 3) * (1 - np.abs(y) ** 8)
        z += wrinkle * (.0022 * noise(P[:, 0], P[:, 1], .8, seed) + .0035 * np.exp(-e / .045) * np.sin(P[:, 1] * 46 + 2 * np.sin(P[:, 1] * 9 + seed)) * (np.abs(x) > np.abs(y) * .6))
        for s in seams: z -= .0075 * np.exp(-((P[:, 1] - s) / .006) ** 2) + .003 * np.exp(-np.abs(P[:, 1] - s) / .03)
        P = P.copy(); P[:, 2] += z * up; return P
    rbox(m, (w, L, t), at, r, 2, xs=xs, ys=ys, zs=[0], rot=rot, disp=disp, skip=() if back else ((2, -1),))
    if piping:
        q = rr(w / 2 - .0045, L / 2 - .0045, r, 2 + ld, (4, 6, 9)[ld], 1 + ld)
        with tf(at, rot=rot): pipe(PIPING, [(x, y, t / 2 - .0045) for x, y in q], .0032, 5 if ld == 2 else 4, True)
def pillow(at, rot=(0, 0, 0), sx=.42, sy=.30, t=.10, seed=0, m=SHEETW):
    n, k = ((8, 6), (8, 6), (14, 10))[LD[-1]]; u = np.linspace(-1, 1, n + 1); v = np.linspace(-1, 1, k + 1)
    for sg in (1, -1):
        P = []
        for a in u:
            row = []
            for b in v: e = (1 - abs(a) ** 2.6) * (1 - abs(b) ** 2.6); z = max(0, e) ** .55; pinch = 1 - .07 * (a * a * b * b) - .045 * (1 - abs(a * b)) * (abs(a) ** 6 + abs(b) ** 6); w_ = .06 * float(noise(np.array(a * .9), np.array(b * .7), 1, seed)) * z; row.append((a * sx / 2 * pinch, b * sy / 2 * pinch, sg * t / 2 * (z + w_) + (.12 * t * z if sg > 0 else 0)))
            P.append(row)
        with tf(at, rot=rot): sheet(m, P, facing=(0, 0, sg), ang=80)
def folded(m, size, at, layers=4, rz=0., seed=0, stripe=None):
    layers = min(layers, 2 + LD[-1])
    r = random.Random(seed); sx, sy, sz = size; t = sz / layers
    for i in range(layers):
        o = lambda P, N, i=i: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .003 * noise(P[:, 0], P[:, 1], 1.5, seed + i)], 1)
        if LD[-1] < 2: cbox(m, (sx - r.random() * .014, sy - r.random() * .012, t * 1.05), (at[0], at[1] + r.uniform(-.004, .004), at[2] + t * (i + .5)), t * .42, (0, 0, rz + r.uniform(-.03, .03))); continue
        rbox(stripe if stripe and i == layers - 1 else m, (sx - r.random() * .014, sy - r.random() * .012, t * 1.05), (at[0] + r.uniform(-.004, .004), at[1] + r.uniform(-.004, .004), at[2] + t * (i + .5)), t * .5, 1, rot=(0, 0, rz + r.uniform(-.02, .02)), disp=o)
def bedroll(at, rz=0., seed=0):
    """Railway bed roll: two folded sheets, brown blanket, pillow."""
    with tf(at, rot=(0, 0, rz)):
        folded(BLNK, (.40, .30, .075), (0, 0, 0), 4, 0, seed); folded(SHEETW, (.36, .27, .045), (.01, 0, .075), 4, .05, seed + 9); pillow((0, 0, .165), (0, .05, .06), seed=seed)
def spread(L, w, at, rot=(0, 0, 0), seed=0, head=1, drop=.17):
    """Slept-in berth: linen, blanket with folds falling over the edge. Local X depth (edge at +), Y length."""
    def surf(y0, y1, lift, ny, body, m, facing=(0.4, 0, 1)):
        P = []; ny = int(ny * (.45, .65, 1)[LD[-1]])
        for y in np.linspace(y0, y1, ny + 1):
            row = []
            for u in np.linspace(0, w + drop, (9, 12, 17)[LD[-1]]):
                over = max(0, u - w + .02); x = min(u, w - .02) + ((.050 + lift * .9) * math.sin(min(over / .045, math.pi / 2))); z = lift - (over - .012 if over > .02 else over * .4)
                b = body * math.exp(-((x - w * .48) / (w * .27)) ** 2) * (.75 + .25 * math.sin(y * 3.2 + seed)) * min(1, max(0, (y - y0) / .25)) if over == 0 else 0
                f = float(noise(np.array(x * 1.1 + .5 * y), np.array(y * 1.15), 1.25, seed)); z += b + (.010 + .10 * b) * f * (1 if over == 0 else .4); x += (.013 * (1 + math.sin(y * 17 + 2.2 * math.sin(y * 6 + seed))) * min(1, over / .06)) if over else 0
                row.append((x - w / 2, y, z))
            P.append(row)
        sheet(m, P, facing=facing, ang=80)
    with tf(at, rot=rot):
        h = L / 2 - .02; surf(-h, h, .006, 26, 0, SHEETW) if drop < .1 else None
        surf(-h, h - .42, .014, 44, .11, BLNK); surf(h - .56, h - .40, .021, 6, .095, SHEETW); pillow((.0, h - .20, .062), (0, 0, 1.57), seed=seed + 3)
        P = [[(x, y, .008 + .002 * math.sin(x * 40 + y * 30)) for x in np.linspace(-w / 2 + .01, w / 2 - .005, 9)] for y in np.linspace(h - .45, h, 9)]; sheet(SHEETW, P, facing=(0, 0, 1), ang=80)
def curtain(m, w, h, seed=0, amp=.02, folds=6, nx=44, nz=11, tie=False):
    """Pleated drape in local XZ hanging from z=0, x from 0 to w, facing -Y, one double-sided sheet."""
    nx = int(nx * (.75, .9, 1)[LD[-1]])
    P = []
    for j in range(nz + 1):
        v = j / nz; z = -h * v; row = []
        for i in range(nx + 1):
            u = i / nx; k = 1 - (.42 * math.exp(-((v - .62) / .16) ** 2) if tie else 0); a = amp * (.55 + .5 * v) * (1 - .5 * (1 - k)); ph = u * folds * 2 * math.pi + .35 * math.sin(v * 4 + seed + u * 5)
            row.append((u * w * k + .006 * math.sin(v * 7 + i * .6 + seed) * v, -a * math.sin(ph) - .3 * a * math.sin(2.3 * ph + seed), z - .004 * math.cos(ph)))
        P.append(row)
    sheet(m, P, facing=(0, -1, 0), ang=85)

# ------------------------------------------------------------------ wall and window (built for +Y, mirrored for -Y)
WZ = LHB['window_sill'] + LHB['window_h'] / 2; WHW, WHH = LHB['window_w'] / 2, LHB['window_h'] / 2
def window(c, hero, sg, bay):
    y = W
    ld = LD[-1]
    def loop(hw, hh, r, yy, kw=0): return [(c + a, yy, WZ + b) for a, b in rr(hw, hh, r, (6, 7, 10)[ld], (4, 5, 6)[ld], (2, 3, 4)[ld])]
    R = [loop(.8985, .475, .012, y - .001), loop(.8955, .472, .012, y - .006), loop(.80, .435, .05, y - .006), loop(WHW + .095, WHH + .055, .10, y - .006)]
    fl = sheet(WALL, R, facing=(0, -1, 0), cv=True)
    # raised moulded surround, aluminium bezel, reveal, rubber, glass
    sheet(WALL, [loop(WHW + .095, WHH + .055, .10, y - .006), loop(WHW + .088, WHH + .048, .10, y - .018), loop(WHW + .07, WHH + .04, .10, y - .024), loop(WHW + .028, WHH + .022, .095, y - .024)], cv=True, flip=fl)
    sheet(ALU, [loop(WHW + .028, WHH + .022, .095, y - .024), loop(WHW + .026, WHH + .020, .093, y - .030), loop(WHW + .004, WHH + .002, .085, y - .030), loop(WHW, WHH, .083, y - .025)], cv=True, flip=fl)
    sheet(WALL2, [loop(WHW, WHH, .083, y - .025), loop(WHW - .002, WHH - .002, .081, y + .006), loop(WHW - .004, WHH - .004, .08, y + .032)], cv=True, flip=fl)
    sheet(DARK, [loop(WHW - .004, WHH - .004, .08, y + .032), loop(WHW - .010, WHH - .010, .075, y + .027), loop(WHW - .022, WHH - .022, .065, y + .027), loop(WHW - .026, WHH - .026, .062, y + .034)], cv=True, flip=fl)
    G = np.array(loop(WHW - .02, WHH - .02, .066, y + .033)); emit(GLASS, np.vstack([G, [(c, y + .033, WZ)]]), T=[(len(G), (i + 1) % len(G), i) if fl else (len(G), i, (i + 1) % len(G)) for i in range(len(G))])
    for a, b in ((-.72, .40), (.72, .40), (-.72, -.40), (.72, -.40), (0, .428), (0, -.428), (-.86, 0), (.86, 0)): screw((c + a, y - .006, WZ + b))
    # roller blind: cassette, side guides, cloth and pull bar
    top = WZ + WHH; fall = {4: .15, 5: .12}.get(bay, rng.choice((.10, .16, .30, .46, .13))) if sg > 0 else {4: .24, 5: .07}.get(bay, rng.choice((.10, .22, .08, .40)))
    rbox(ALU, (2 * WHW - .05, .034, .042), (c, y + .001, top - .024), .012, 2); 
    for s in (-1, 1): cbox(ALU, (.010, .018, 2 * WHH - .13), (c + s * (WHW - .020), y + .012, WZ - .01), .002)
    nm = f'blind_{bay}_' + ('L' if sg > 0 else 'R'); full = .60; fall = full if hero else fall     # hero blinds are modelled fully down; runtime scales Y from the roller
    def cloth():
        n = 8 if hero else 4; P = [[(x, .0025 * math.sin(x * 5) * v, -v * fall) for x in np.linspace(-WHW + .03, WHW - .03, 15)] for v in np.linspace(0, 1, n)]; sheet(BLIND, P, facing=(0, -1, 0))
        P = [[(p[0], p[1] + .001, p[2]) for p in r] for r in P]; sheet(BLIND, P, facing=(0, 1, 0))
    def bar(): rbox(ALU, (2 * WHW - .065, .012, .022), (0, 0, -.006), .005, 2); rbox(PLAST, (.09, .016, .012), (0, -.010, -.008), .005, 2)
    piv = (c, sg * (y + .012), top - .035)
    if hero:
        with grp(nm, piv, kind='blind', axis='y', scale_up=.08, scale_down=1):
            with local(sg):
                cloth()
                with tf((0, 0, -fall)): bar()
    else:
        with tf((c, y + .012, top - .035)): cloth()
        with tf((c, y + .012, top - .035 - fall)): bar()
class local:
    """Inside an interactive group: geometry is relative to the pivot; keep only the mirror."""
    def __init__(s, sg=1, sx=1): s.sg = sg; s.sx = sx
    def __enter__(s): STK.append(np.diag([s.sx, s.sg, 1, 1.]))
    def __exit__(s, *a): STK.pop()
def wall(c, sg):
    y = W; xs = np.linspace(-.8985, .8985, 11)
    # lower wall with rolled edge, upper wall and ceiling curve, dado rail, skirting heater duct
    zz = [(0, 0), (0, .10), (0, .20), (0, .36), (0, .50), (0, .626), (-.004, .632), (0, .638)]
    sheet(WALL2, [[(c + x, y + a, z) for x in xs] for a, z in zz], facing=(0, -1, 0))
    ys = [(W, 1.592), (W - .005, 1.598), (W - .005, 1.70), (W - .005, 1.80)] + [(W * 1. if False else v, ceil_z(v)) for v in ((1.54, 1.50, 1.44, 1.36, 1.26, 1.12) if sg > 0 else (1.54, 1.51, 1.46, 1.38, 1.30, 1.24))] if sg > 0 else [(W, 1.592), (W - .005, 1.598), (W - .005, 1.75), (W - .005, 1.88)] + [(v, ceil_z(-v)) for v in (1.54, 1.51, 1.46, 1.38, 1.30, 1.24)]
    sheet(WALL, [[(c + x, a, z) for x in xs] for a, z in ys], facing=(0, -1, 0), ang=60)
    cbox(ALU, (1.797, .012, .022), (c, y - .005, .632), .003); cbox(ALU, (1.797, .010, .010), (c, y - .004, 1.594), .002)
    # convector duct along the skirting with louvres
    rbox(TRAY, (1.79, .075, .135), (c, y - .036, .075), .008, 2, div=.4)
    n = 15 if LD[-1] == 2 else 5
    for i in range(n): u = c - .75 + 1.5 * (i + .5) / n; plate(DARK, (1.5 / n - .025, .004, .010), (u, y - .0730, .100)); plate(DARK, (1.5 / n - .025, .004, .010), (u, y - .0730, .078))
    for a in (-.82, .82): screw((c + a, y - .074, .04)); screw((c + a, y, .30)); screw((c + a, y, .56)); screw((c + a, y - .005, 1.66)); screw((c + a, y - .005, 1.82))

# ------------------------------------------------------------------ partitions and ceiling
def partition(x, faces=(-1, 1)):
    for y0, y1, edge in ((-.395, W, -.395), (-W, -.985, -.985)):
        n = 9 if y1 > 0 else 4; ys = np.linspace(y0 + (0 if y1 < 0 else .02), y1 - (.02 if y1 < 0 else 0), n + 1); ys = np.array([-.395 + .02, -.30, -.05, .25, .55, .85, 1.12, 1.26, 1.36, 1.44, 1.50, W] if y1 > 0 else [-W, -1.51, -1.46, -1.38, -1.25, -1.12, -.985 - .02])
        for s in faces:
            P = [[(x + s * PT, y, z * ceil_z(y) if k else z * ceil_z(y)) for k, z in enumerate((0, .09, .2, .31, .42, .53, .64, .75, .86, .95, 1.002))] for y in ys]; sheet(LAM, P, facing=(s, 0, 0))
            cbox(ALU, (.008, y1 - y0 - .03, .055), (x + s * (PT + .003), (y0 + y1) / 2, .03), .002)
        # aluminium nose post at the aisle, wall and ceiling trims
        zt = ceil_z(edge + (.03 if y1 > 0 else -.03)) + .02
        with tf((x, edge, zt / 2)): rbox(ALU, (2 * PT + .022, .042, zt), (0, 0, 0), .017, 3, zs=np.linspace(-zt / 2, zt / 2, 9))
        for s in faces: cbox(ALU, (.012, .014, ceil_z(y1 if y1 > 0 else y0) - .02), (x + s * (PT + .004), (y1 - .006) if y1 > 0 else (y0 + .006), .95), .003)
    # headboard bridge over the aisle
def ceiling(c, bay):
    xs = np.linspace(c - .9, c + .9, 9)
    def strip(m, ys, uv=None): 
        P = [[(x, y, ceil_z(y)) for x in xs] for y in ys]; sheet(m, P, facing=(0, 0, -1), ang=30, uv=None if uv is None else [[(x / uv, y / uv) for x in xs] for y in ys])
    strip(CEIL, (1.13, .95, .775)); strip(CEIL, (.425, .22, .02, -.16, -.299)); strip(CEIL, (-.301, -.379)); strip(PERF, (-.395, -.52, -.69, -.86, -.985), .08); strip(CEIL, (-1.001, -1.059)); strip(CEIL, (-1.061, -1.15, -1.25))
    P = [[(x, y, 2.33) for x in np.linspace(c - .9, c + .9, 9)] for y in (.775, .6, .425)]; sheet(CEIL, P, facing=(0, 0, -1))
    for y in (-.387, -.993): cbox(ALU, (1.8, .018, .014), (c, y, AZ + .002), .003)
    # continuous LED coves either side of the aisle duct
    for y, a in ((-.335, .92), (-1.036, -.90)): rbox('EMIT_led', (1.70, .040, .014), (c, y, AZ + .038), .006, 2, rot=(a, 0, 0)); 
    for y in (-.335, -1.036):
        for e in (-.87, .87): cbox(ALU, (.03, .055, .05), (c + e, y, AZ + .045), .004)
    # bay light: bezel, prismatic diffuser; slot diffusers both sides; speaker; smoke detector
    rbox(ALU, (.70, .165, .022), (c, .60, 2.326), .010, 2); rbox('EMIT_led', (.655, .120, .018), (c, .60, 2.320), .008, 2)
    for y in (.335, .865):
        cbox(ALU, (1.30, .070, .012), (c, y, 2.327), .004); cbox(DARK, (1.26, .050, .004), (c, y, 2.3195), .001)
        for k in (-.0165, 0, .0165): cbox(ALU, (1.262, .0045, .012), (c, y + k, 2.316), .001, rot=(.5, 0, 0))
    lathe(CEIL, [(0, -.004), (.055, -.004), (.062, 0), (.062, .008)], (c - .60, .60, 2.322), 20, ang=30)
    for k in range(3 if LD[-1] == 2 else 0):
        for i in range(6 + 5 * k): a = i / (6 + 5 * k) * 2 * math.pi; lathe(DARK, [(0, -.0008), (.0032, 0)], (c - .60 + .013 * (k + .6) * math.cos(a) * 1.25, .60 + .013 * (k + .6) * math.sin(a) * 1.25, 2.3178), 5)
    lathe('EMIT_night', [(0, -.012), (.018, -.009), (.024, 0)], (c + .60, .60, 2.324), 16); lathe(ALU, [(.024, -.004), (.034, -.003), (.036, .004)], (c + .60, .60, 2.326), 18)
    for a in (-.84, -.28, .28, .84):
        for y in (-.44, -.94): screw((c + a, y, AZ), (0, 0, -1), .004)
        for y in (.12, 1.04): screw((c + a, y, 2.33), (0, 0, -1), .004)
    if bay % 3 == 2:
        lathe(PLATE, [(0, -.045), (.030, -.045), (.038, -.034), (.040, -.018), (.052, -.014), (.054, 0)], (c, -.69, AZ), 22, ang=30); lathe('EMIT_dot', [(0, -.003), (.003, 0)], (c + .02, -.69, AZ - .044), 6)

# ------------------------------------------------------------------ berths
BL = 1.83; BY = -.385 + BL / 2 + .005      # main berth length and centre
def berth_body(w, L, seed, seams, along='Y', nx=10, ny=22):
    """Origin at hinge line on the pad surface, body towards +X, below z=0."""
    pad(BLUE, L - .012, w - .02, .066, (w / 2, 0, -.034), seams=seams, seed=seed, nx=nx, ny=ny)
    rbox(TRAY, (w - .012, L, .030), (w / 2, 0, -.083), .006, 2, div=.22); pipe(ALU, [(w + .002, -L / 2 + .01, -.076), (w + .002, 0, -.076), (w + .002, L / 2 - .01, -.076)], .0165, 10)
    for y in np.linspace(-L / 2 + .2, L / 2 - .2, (2, 3, 4)[LD[-1]]): cbox(TRAY, (w - .08, .035, .014), (w / 2, y, -.104), .004)
    for s in (-1, 1): rbox(ALU, (w - .01, .012, .045), (w / 2 + .002, s * (L / 2 + .002), -.078), .005, 2)
def ladder(x, s):
    a, b = x + s * (PT + .035), x + s * (PT + .325); y = -.418
    for p, top in ((a, 1.66), (b, 1.98)):
        e = [(p, y, .02), (p, y, top)] if p == a else [(p, y, .02), (p, y, top), (p - s * .0, y + .16, top)]; pipe(STEEL, fil(e, .05, 4), .0135, 9); lathe(STEEL, [(.030, 0), (.030, .004), (.018, .010), (.0136, .014)], (p, y, .001), 12)
    for z in (.70, 1.00, 1.30, 1.60):
        pipe(STEEL, [(a, y, z), (b, y, z)], .0125, 8); cbox(DARK, (.19, .030, .010), ((a + b) / 2, y, z + .011), .004)
        for p in (a, b) if LD[-1] else (): lathe(STEEL, [(.0165, -.012), (.0165, .012)], (p, y, z), 9, 'X')
def reading(at, n, name=None, hero=False, aim=(0, -.5, -1)):
    """Swivel reading lamp on a wall. n: wall normal."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(n)).to_euler(); d = Vector(aim).normalized(); sg = 16 if hero else 10
    def base():
        with tf(rot=q): lathe(ALU, [(.026, 0), (.027, .005), (.022, .010), (.009, .013), (.0075, .034), (.0, .038)] if hero else [(.027, 0), (.022, .010), (.008, .012), (.0075, .036)], seg=sg)
    def head():
        with tf(Vector(n) * .040, rot=Vector((0, 0, 1)).rotation_difference(d).to_euler()):
            lathe(ALU, [(0, -.026), (.012, -.024), (.017, -.012), (.0185, .020), (.0205, .030), (.0205, .034), (.0165, .034), (.0155, .026)] if hero else [(.010, -.025), (.0175, -.010), (.0205, .034), (.0160, .033)], seg=sg, ang=30); lathe('EMIT_reading', [(.0162, .0275), (0, .029)], seg=sg)
    if name:
        with tf(at): base()
        with grp(name, at, kind='reading', watts=1):
            with local(): head()
    else:
        with tf(at): base(); head()
def socket(at, n, rz=None):
    """Twin charging point: plate, two 3-pin sockets, USB pair, switch, indicator."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(n)).to_euler() if rz is None else rz
    with tf(at, rot=q):
        rbox(PLATE, (.150, .082, .010), (0, 0, .004), .004, 2)
        for x in (-.042, .012):
            cbox(PLATE, (.044, .052, .006), (x, 0, .0095), .002)
            if LD[-1] == 0: plate(DARK, (.022, .020, .001), (x, .002, .0125)); continue
            for a, b, r in ((0, .012, .0042), (-.0095, -.008, .0032), (.0095, -.008, .0032)): lathe(DARK, [(r, .0003), (0, .0004)][::-1] if False else [(r, 0), (r, .0004), (0, .0005)], (x + a, b, .0125), 8)
        cbox(PLATE, (.022, .052, .006), (.054, 0, .0095), .002); plate(DARK, (.010, .005, .002), (.054, .010, .0125)); plate(DARK, (.010, .005, .002), (.054, -.002, .0125)); lathe('EMIT_dot', [(.002, 0), (0, .001)], (.054, -.017, .0127), 6)
        for x in (-.069, .069): screw((x, 0, .009), (0, 0, 1), .0032)
def hook(at, n):
    if LD[-1] == 0 and at[2] > 1.5: return
    q = Vector((0, 0, 1)).rotation_difference(Vector(n)).to_euler()
    with tf(at, rot=q): rbox(ALU, (.030, .052, .007), (0, 0, .003), .003, 2); pipe(ALU, fil([(0, .010, .004), (0, .010, .040), (0, .034, .046)], .016, 3), .0050, 7); pipe(ALU, fil([(0, -.012, .004), (0, -.014, .026), (0, .002, .031)], .010, 3), .0042, 7)
def pouch(at, s):
    """Magazine and bottle net on a partition face. s: face direction in x."""
    x, y, z = at; w, h = .30, .19
    pipe(STEEL, fil([(x + s * .004, y - w / 2, z + h), (x + s * .055, y - w / 2, z + h), (x + s * .055, y + w / 2, z + h), (x + s * .004, y + w / 2, z + h)], .03, 3), .0042, 7)
    P = [[(x + s * (.004 + .050 * v ** .6 * (1 - abs(2 * u - 1) ** 6 * .35)), y - w / 2 + w * u, z + h * v) for u in np.linspace(0, 1, 13)] for v in np.linspace(0, 1, 6)]; sheet(BAGN, P, facing=(s, 0, 0))
def table(c, bay, hero):
    """Fold-down snack table at the main window, hinge along the wall."""
    piv = (c, W - .010, .700)
    def top():
        q = rr(.225, .17, .045, 5, 4, 4); A = np.array([(x, -.178 + y, 0) for x, y in q])
        for m, prof in ((LAM2, [(.0, .012, 1), (.0, .014, .985), (0, .014, .6), (0, .014, .2)]),): fl = sheet(m, [[(x * k, -.178 + (y) * k, z) for x, y in q] for _, z, k in prof], facing=(0, 0, 1), cv=True); emit(m, np.vstack([[(x * .2, -.178 + y * .2, .014) for x, y in q], [(0, -.178, .014)]]), T=[(len(q), i, (i + 1) % len(q)) for i in range(len(q))])
        sheet(DARK, [[(x * k, -.178 + y * k, z) for x, y in q] for k, z in ((1, .012), (1.012, .008), (1.012, -.006), (1, -.010))], cv=True, flip=fl, ang=70) if False else pipe(DARK, [(x, -.178 + y, .001) for x, y in q], .0125, 8, True); sheet(TRAY, [[(x * k, -.178 + y * k, -.010) for x, y in q] for k in (1, .5, .1)], cv=True, flip=fl)
        # raised lip, moulded cup rings
        for x in (-.145, .145): lathe(ALU, [(.040, .0142), (.040, .0172), (.0375, .0180), (.035, .0172), (.035, .0142)], (x, -.255, 0), 22, ang=60)
        for x in (-.17, .17): pipe(STEEL, fil([(x, -.012, -.150), (x, -.012, -.040), (x, -.24, -.012)], .02, 3), .0070, 7); rbox(ALU, (.034, .012, .060), (x, -.005, -.135), .004, 2)
        pipe(ALU, [(-.20, -.006, 0), (.20, -.006, 0)], .0065, 8)
    if hero:
        with grp(f'table_{bay}', piv, kind='table', axis='x', open=0, folded=1.45):
            with local(): top()
        NODES[f'cup_spot_{bay}'] = dict(pivot=(c - .06, W - .19, .7145), rot=(0, 0, 0), extras=dict(kind='cup_spot'))
    else:
        with tf(piv): top()
def side_table(c, bay, hero):
    piv = (c, W - .008, .690)
    if hero:
        with grp(f'table_{bay}_R', (c, -piv[1], piv[2]), kind='table', axis='x', open=0, folded=-1.45):
            with local(-1): side_top()
        NODES[f'cup_spot_{bay}_R'] = dict(pivot=(c - .06, -(W - .13), .700), rot=(0, 0, 0), extras=dict(kind='cup_spot'))
    else:
        with tf(sc=(1, -1, 1)):
            with tf(piv): side_top()
def side_top():
    if True:
        rbox(LAM2, (.34, .235, .018), (0, -.122, 0), .008, 2, div=.12); pipe(DARK, [(x, -.122 + y, 0) for x, y in rr(.172, .1195, .012, 3, 3, 3)], .0065, 6, True); lathe(ALU, [(.040, .0092), (.040, .012), (.0375, .013), (.035, .012), (.035, .0092)], (.10, -.17, 0), 22, ang=60)
        for x in (-.13, .13): pipe(STEEL, fil([(x, -.005, -.16), (x, -.17, -.014)], .02, 2), .0065, 7)

def main_stack(c, s, bay, hero):
    """One side of a bay. s=+1: hinge on the rear partition, body towards +X (passenger faces forward). Built with X mirrored for s=-1."""
    n0 = (bay - 1) * 8 + (1 if s > 0 else 4); side = 'a' if s > 0 else 'b'; x0 = c - s * (.9 - PT); sd = bay * 7 + (s > 0) * 3
    with tf((x0, 0, 0), (s, 1, 1)):
        with tf((.008, BY, .45)): berth_body(.610, BL, sd, (-.33, .33), ny=26)
        # lower berth legs and apron
        for y in (-.36, .55, 1.40): rbox(STEEL, (.030, .030, .35), (.575, y, .175), .008, 2); LD[-1] and lathe(STEEL, [(.034, 0), (.034, .005), (.022, .009)], (.575, y, 0), 12)
        cbox(TRAY, (.020, 1.76, .045), (.585, BY, .325), .004); cbox(TRAY, (.56, .022, .05), (.31, -.355, .325), .004); cbox(TRAY, (.56, .022, .05), (.31, 1.40, .325), .004)
        # upper berth, stays, guard rail
        with tf((.008, BY, 1.68)): berth_body(.610, BL, sd + 1, (-.33, .33), nx=6, ny=11)
        for y in (-.33, 1.30): pipe(STEEL, [(.600, y, 1.600), (.600, y, 2.332 if y < 1 else ceil_z(1.30) + .01)], .0085, 8); lathe(STEEL, [(.026, -.014), (.026, -.010), (.012, 0)][::-1] if False else [(.012, -.016), (.026, -.006), (.026, 0)], (.600, y, 2.330 if y < 1 else ceil_z(1.30)), 12); rbox(ALU, (.040, .050, .050), (.598, y, 1.605), .008, 2)
        pipe(STEEL, fil([(.600, -.02, 1.61), (.600, -.02, 1.865), (.600, .62, 1.865), (.600, .62, 1.61)], .06, 5), .0115, 9); pipe(STEEL, [(.600, -.02, 1.77), (.600, .62, 1.77)], .0075, 7)
        rbox(ALU, (.045, 1.70, .040), (.018, BY, 1.585), .006, 2)
        # latch catches for the middle berth
        for y in (-.30, 1.36): rbox(STEEL, (.040, .036, .070), (.022, y, 1.045), .008, 2); cylr(STEEL, .010, .060, (.040, y, 1.045), 10, 'Y')
        hook((0, .10, 1.42), (1, 0, 0)); hook((0, .22, 1.42), (1, 0, 0)); 
        for y in (-.30, 1.48): screw((0, y, 1.25), (1, 0, 0)); screw((0, y, 1.50), (1, 0, 0)); screw((0, y, 2.0), (1, 0, 0))
    down = hero or (bay not in (1, 2, 7, 8)); piv = (x0 + s * .108, BY, 1.075)
    ang = math.pi / 2 * s
    def mid():
        berth_body(.560, BL - .02, sd + 2, (-.33, .33), nx=9, ny=22)
        for y in (-.62, .62): rbox(ALU, (.05, .030, .028), (.010, y, -.086), .006, 2)
        rbox(DARK, (.022, .11, .010), (.560, 0, -.052), .004, 2)
    if hero:
        with grp(f'berth_middle_{bay}_{side}', piv, (0, ang, 0), kind='berth_middle', axis='z', up=0, down=-ang, rest='down'):
            with local(1, s): mid()
    else:
        with tf(piv, rot=(0, ang if down else 0, 0)):
            with tf(sc=(s, 1, 1)): mid()
    ladder(c - s * .9, s)
    # reading lamps (lower, middle, upper), number plates, pouch
    fx = c - s * (.9 - PT)
    for k, z in enumerate((1.22, 1.36, 1.96)):
        reading((fx, 1.36 if k != 1 else 1.18, z), (s, 0, 0), f'reading_{bay}_{(0 if s > 0 else 3) + k + 1}' if hero else None, hero, (s * .7, -.65, -.9)); sign(CELL[n0 + k], (fx, -.23, (1.20, 1.30, 1.90)[k]), (s, 0, 0), .104, .052)
    if s > 0 or bay % 2: pouch((fx, .62, 1.14), s)
    return dict(x0=x0, s=s, down=down, piv=piv)
def side_stack(c, bay, hero):
    """Side berths against -Y. Day position: two facing seats with backrests up; others made up as a bed."""
    day = hero or bay in (3, 6, 9); sd = 100 + bay * 5; yc = -(W + .985) / 2; w = .545; n0 = (bay - 1) * 8 + 7
    Ry = (0, 0, math.pi / 2)     # pad long axis along X
    def seat(x, L, z, seams=(), nx=9, ny=12, sd_=0):
        pad(BLUE, L, w - .02, .066, (x, yc, z - .034), rot=Ry, seams=seams, seed=sd + sd_, nx=nx, ny=ny); rbox(TRAY, (L + .006, w, .030), (x, yc, z - .083), .006, 2, div=.2); pipe(ALU, [(x - L / 2, yc + w / 2, z - .076), (x + L / 2, yc + w / 2, z - .076)], .0165, 10)
    if day:
        for s in (-1, 1):
            seat(c + s * .635, .475, .45, ny=9, sd_=s)
            with tf((c + s * .868, yc, .478), rot=(0, s * math.radians(82), 0)):
                with tf(sc=(s, 1, -1)): pad(BLUE, w - .05, .56, .060, (-.29, 0, .034), seams=(), seed=sd + 2, nx=11, ny=9); rbox(TRAY, (.56, w - .03, .020), (-.29, 0, -.006), .005, 2, div=.2)
            for y in (yc - .22, yc + .22): rbox(STEEL, (.030, .030, .35), (c + s * .43, y, .175), .008, 2)
            rbox(WALL2, (.030, w - .04, .33), (c + s * .455, yc, .180), .010, 2, div=.15)
    else:
        seat(c, 1.745, .45, (-.40, .40), ny=24)
        for x in (-.80, 0, .80): rbox(STEEL, (.030, .030, .35), (c + x, yc + .22, .175), .008, 2)
        cbox(TRAY, (1.72, .020, .045), (c, yc + .24, .325), .004)
    seat(c, 1.745, 1.45, (-.40, .40), nx=8, ny=20, sd_=4)
    for x in (-.62, .62): pipe(STEEL, [(c + x, yc + w / 2 - .005, 1.37), (c + x, yc + w / 2 - .005, 2.24)], .0085, 8); rbox(ALU, (.050, .040, .050), (c + x, yc + w / 2 - .007, 1.375), .008, 2)
    pipe(STEEL, fil([(c - .32, yc + w / 2 - .005, 1.38), (c - .32, yc + w / 2 - .005, 1.635), (c + .36, yc + w / 2 - .005, 1.635), (c + .36, yc + w / 2 - .005, 1.38)], .06, 5), .0115, 9)
    # ladder at the rear nose post
    a, b = c - .845, c - .60; y = -.968
    for p, top in ((a, 1.40), (b, 1.74)): pipe(STEEL, fil([(p, y, .02), (p, y, top), (p, y - .12, top)], .04, 4), .0125, 9); lathe(STEEL, [(.028, 0), (.028, .004), (.0126, .012)], (p, y, .001), 12)
    for z in (.72, 1.02, 1.32): pipe(STEEL, [(a, y, z), (b, y, z)], .0115, 8); cbox(DARK, (.15, .028, .010), ((a + b) / 2, y, z + .010), .004)
    for k, z in enumerate((1.20, 1.78)):
        reading((c + .9 - PT, -1.40, z), (-1, 0, 0), f'reading_{bay}_{7 + k}' if hero else None, hero, (-.7, .5, -.9)); sign(CELL[n0 + k], (c + .9 - PT, -1.09, (1.16, 1.74)[k]), (-1, 0, 0), .104, .052)
    hook((c - .9 + PT, -1.12, 1.30), (1, 0, 0)); return day

# ------------------------------------------------------------------ small props
def suitcase(at, rz=0., m=BAGR, lying=False, k=1.):
    with tf(at, rot=(0, 0, rz)):
        with tf((0, 0, .14 * k) if lying else (0, 0, .30 * k), sc=(k, k, k), rot=(math.pi / 2, 0, 0) if False else ((0, 0, 0) if lying else (math.pi / 2, 0, 0))):
            g = [-.107, -.053, 0, .053, .107] if LD[-1] == 2 else [-.08, 0, .08]; ys = np.unique(np.concatenate([[v - .010, v - .003, v + .003, v + .010] for v in g] + [[-.155, .155]]))
            def d(P, N): q = P.copy(); u = np.abs(N[:, 2]); q[:, 2] -= np.sign(N[:, 2]) * .006 * u * np.max([np.exp(-((P[:, 0] - v) / .006) ** 2) for v in g], 0); return q
            rbox(m, (.40, .56, .235), (0, 0, 0), .045, 3, xs=np.clip(ys, -.155, .155), ys=[-.2, 0, .2], zs=[0], disp=d)
            q = rr(.2015, .2815, .046, 3, 4, 4); pipe(DARK, [(x, y, 0) for x, y in q], .0055, 6, True); pipe(DARK, fil([(-.07, .278, .03), (-.07, .305, .03), (.07, .305, .03), (.07, .278, .03)], .015, 3), .008, 7)
            for x in (-.15, .15):
                for z in (-.08, .08): cylr(DARK, .022, .018, (x, -.292, z), 12, 'X'); cbox(DARK, (.034, .026, .034), (x, -.274, z), .006)
            rbox(ALU, (.05, .008, .020), (.03, .284, .0), .003, 2)
def duffel(at, rz=0., m=BAGN):
    with tf(at, rot=(0, 0, rz)):
        L = .52; t = np.linspace(0, 2 * math.pi, 20, endpoint=False); xs = [-1, -.985, -.95, -.86, -.6, -.3, 0, .3, .6, .86, .95, .985, 1]; R = [.55, .8, .92, 1, 1.02, .98, 1.0, .97, 1.02, 1, .92, .8, .55]
        P = [[(x * L / 2, (.145 * r + .004 * math.sin(6 * a + 9 * x)) * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), .135 + (.13 * r + .005 * math.sin(4 * a + 7 * x)) * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) - (.012 if abs(x) < .4 and math.sin(a) > .6 else 0)) for a in t] for x, r in zip(xs, R)]; sheet(m, P, cv=True, flip=True, ang=80)
        for s in (-1, 1): V = np.array(P[0 if s < 0 else -1]); emit(m, np.vstack([V, V.mean(0)]), T=[(20, i, (i + 1) % 20)[::s] for i in range(20)])
        for s in (-1, 1): pipe('leather_brown', fil([(-.13, s * .147, .10), (-.13, s * .10, .27), (-.09, s * .03, .36), (.09, s * .03, .36), (.13, s * .10, .27), (.13, s * .147, .10)], .05, 3), .009, 6)
        pipe(ALU, [(-.2, 0, .262), (0, 0, .254), (.2, 0, .262)], .004, 5)
def backpack(at, rz=0., tilt=0.):
    with tf(at, rot=(tilt, 0, rz)):
        d = lambda P, N: P * np.stack([1 - .22 * np.clip(P[:, 2] / .24, -1, 1) ** 3 * (P[:, 2] > 0), np.ones(len(P)), np.ones(len(P))], 1) + .006 * N * noise(P[:, 0], P[:, 2], 2)[:, None]
        rbox('bag_blue' if False else BAGN, (.32, .17, .46), (0, 0, .23), .07, 3, div=.07, disp=d); rbox(BAGN, (.25, .07, .22), (0, -.105, .15), .032, 3, div=.08, disp=d); pipe(ALU, fil([(-.13, -.088, .30), (-.10, -.088, .43), (.10, -.088, .43), (.13, -.088, .30)], .05, 4), .0035, 5); pipe(DARK, fil([(-.03, .05, .455), (-.03, .05, .50), (.03, .05, .50), (.03, .05, .455)], .015, 3), .007, 6)
def slippers(at, rz=0., m='leather_brown'):
    for s in (-1, 1):
        with tf(at, rot=(0, 0, rz + .08 * s)):
            q = [(.044 * math.sin(t) * (1 + .18 * math.cos(t)) + s * .06, .128 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]; fl = sheet(DARK, [[(x, y, z) for x, y in q] for z in (.0, .018)], cv=True, facing=None, flip=False); V = np.array([(x, y, .018) for x, y in q] + [(s * .06, 0, .017)]); emit(m, V, T=[(22, (i + 1) % 22, i) for i in range(22)])
            P = [[(s * .06 + .047 * math.cos(a), .035 + .055 * v, .018 + (.040 - .012 * v) * math.sin(a)) for a in np.linspace(0, math.pi, 9)] for v in (0, .5, 1)]; sheet(m, P, facing=(0, 0, 1), ang=80)
def bottle(at):
    lathe(WATER, [(.024, 0), (.031, .006), (.032, .05), (.030, .058), (.032, .066), (.032, .13), (.030, .138), (.032, .146), (.030, .165), (.016, .198), (.0135, .204), (.0135, .212)], at, 18); lathe('blue_plastic', [(.0155, .207), (.0155, .224), (.013, .226)], at, 16); lathe(PLATE, [(.0326, .070), (.0326, .125)], at, 18)
def cup(at):
    lathe('paper_cup', [(.022, 0), (.0225, .002), (.0305, .068), (.0318, .070), (.0318, .072), (.0300, .072), (.0288, .060)], at, 20, ang=60); lathe('tea', [(.0290, .0605), (.012, .0612), (0, .0608)], at, 20)
def tiffin(at):
    for k in range(3): lathe(STEEL, [(.052, .001), (.055, .004), (.055, .040), (.057, .043), (.057, .046), (.052, .047)], (at[0], at[1], at[2] + k * .047), 24, ang=40)
    lathe(STEEL, [(.057, 0), (.055, .006), (.035, .013), (0, .015)], (at[0], at[1], at[2] + .141), 24); pipe(STEEL, fil([(at[0] - .061, at[1], at[2] + .01), (at[0] - .061, at[1], at[2] + .185), (at[0] + .061, at[1], at[2] + .185), (at[0] + .061, at[1], at[2] + .01)], .02, 4), .0035, 6)
def phone(at, rz=0.):
    with tf(at, rot=(0, 0, rz)): rbox(PLAST, (.074, .155, .0085), (0, 0, .0043), .004, 2); rbox('screen_black', (.069, .149, .001), (0, 0, .0086), .0004, 2)
def paper(at, rz=0.):
    with tf(at, rot=(0, 0, rz)):
        n = 8; P = [[(-.13 + .26 * u, -.19 + .38 * v, .004 + .007 * math.sin(u * 3.1) + .003 * math.sin(v * 7 + u * 3)) for v in np.linspace(0, 1, n + 1)] for u in np.linspace(0, 1, n + 1)]; u0, v0, u1, v1 = CELL['paper']; sheet('signage', P, facing=(0, 0, 1), uv=[[(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j / n) for j in range(n + 1)] for i in range(n + 1)])
def towel(at, s):
    """Cotton towel (gamcha) thrown over the upper guard rail."""
    x, y, z = at; P = []
    for i in range(17):
        u = i / 16; row = []
        for v in np.linspace(-1, 1, 15): a = abs(v); dx = math.copysign(.016 + .012 * a, v) * s; row.append((x + dx + .010 * math.sin(u * 15 + v) * a, y + u * .34 + .012 * math.sin(a * 5 + u * 3), z + .014 * (1 - a ** .3) - (.30 if v > 0 else .20) * a + .006 * math.sin(u * 11)))
        P.append(row)
    sheet('T_fabric__towel', P, facing=(s, 0, .5), ang=80)

# ------------------------------------------------------------------ one bay
def bay(b):
    c = X0 + (b - 1) * PITCH; hero = b in HERO; LD[-1] = 2 if hero else 0; CUR[0] = CUR[-1] = 'static_a' if b <= 3 else 'static_b' if b <= 6 else 'static_c'
    ceiling(c, b)
    for sg in (1, -1):
        with tf(sc=(1, sg, 1)): wall(c, sg); window(c, hero, sg, b)
    st = {s: main_stack(c, s, b, hero) for s in (1, -1)}; day = side_stack(c, b, hero); table(c, b, hero)
    if day:
        side_table(c, b, hero)
    # window curtains, main side only (aisle curtains were withdrawn from Indian AC 3-tier coaches)
    pipe(STEEL, [(c - .84, W - .055, 1.552), (c + .84, W - .055, 1.552)], .0075, 8)
    for e in (-.84, 0, .84): cylr(STEEL, .009, .050, (c + e, W - .030, 1.552), 8, 'Y'); lathe(STEEL, [(.018, 0), (.018, .004), (.01, .007)][::1], (c + e, W - .006, 1.552), 10, 'Y')
    for s in (-1, 1):
        wd = (.34 if s < 0 else .235) if hero else rng.choice((.20, .24, .30, .55)); piv = (c + s * .825, W - .055, 1.545); nm = f'curtain_{b}' + ('' if s < 0 else '_b')
        if hero and s < 0:     # the runtime scales curtains from their -X edge, so only this drape moves; the other is static
            with grp(nm, piv, kind='curtain', axis='x', scaleX_open=1, scaleX_closed=round(.83 / wd, 2)):
                with local(1, -s): curtain(CURT, wd, .80, b + s, folds=8, nx=60, nz=14, tie=False)
        else:
            with tf(piv, (-s, 1, 1)): curtain(CURT, wd, .80, b + s * 2, folds=5, nx=30, nz=8)
        for i in range((4, 5, 7)[LD[-1]]):
            if not hero: break
            with tf((c + s * (.825 - wd * (i + .5) / 7), W - .055, 1.552)): lathe(ALU, [(.0125, -.0012), (.0125, .0012), (.0085, 0), (.0125, -.0012)], seg=10, axis='X')
    # chargers, switch bank, alarm
    socket((c - .46, W - .004, .54), (0, -1, 0), (math.pi / 2, 0, 0)); socket((c + .46, W - .004, .54), (0, -1, 0), (math.pi / 2, 0, 0)); sign(CELL['socket'], (c - .46, W - .001, .598), (0, -1, 0), .13, .026, False); sign(CELL['socket'], (c + .46, W - .001, .598), (0, -1, 0), .13, .026, False)
    socket((c + .33, -W + .004, .54), (0, 1, 0), (-math.pi / 2, math.pi, 0) if False else (math.pi / 2, 0, math.pi))
    sp = (c - .62, W - .006, 1.70)     # on the window wall: the runtime rocks switches about X
    with tf(sp, rot=(math.pi / 2, 0, 0)):
        cbox(PLATE, (.085, .125, .010), (0, 0, .004), .003)
        if not hero: rockers()
    if hero:
        with grp(f'switch_{b}', sp, kind='switch', axis='z', off=.12):
            STK.append(np.array(Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())); rockers(); STK.pop()
    # alarm chain pull above the main window
    ax, az = c + .0, 1.70; y = W - .006
    rbox(RED, (.20, .030, .070), (ax, y - .013, az), .010, 2); 
    def chain():
        rbox(RED, (.125, .018, .026), (0, -.012, -.012), .008, 3); pipe(STEEL, fil([(-.045, -.004, .004), (-.045, -.012, -.012), (.045, -.012, -.012), (.045, -.004, .004)], .006, 2), .003, 6)
        for i in range(5): pipe(STEEL, [( .078 + .0035 * math.cos(t) * (i % 2 == 0), -.006 + .0035 * math.cos(t) * (i % 2), .010 - i * .011 + .0075 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], .0013, 4, True)
    if hero:
        with grp(f'chain_{b}', (ax, y - .028, az - .012), kind='chain', axis='y', pull=-.02):
            with local(): chain()
    else:
        with tf((ax, y - .028, az - .012)): chain()
    sign(CELL['alarm'], (ax + .27, y + .001, az), (0, -1, 0), .22, .073)
    if b in (3, 7): sign(CELL['exit'], (c - .32, y + .001, 1.70), (0, -1, 0), .20, .08); sign(CELL['exit'], (c - .32, -y - .001, 1.75), (0, 1, 0), .20, .08)
    # eye points
    if hero: 
        for k, yy, zz in (('L', 1.00, 1.18), ('R', -1.13, 1.18)): NODES[f'seat_window_{b}_{k}'] = dict(pivot=(c - (.52 if k == 'L' else .50), yy, zz), rot=(0, 0, 0), extras=dict(kind='seat', look=[.45, 0, -1. if k == 'L' else 1.], berth=(b - 1) * 8 + (1 if k == 'L' else 7)))
    dress(b, c, st, day, hero)
def rockers():
    for i in range(3): rbox(PLATE, (.060, .028, .012), (0, .034 - i * .034, .011), .004, 2, rot=(.10 if i != 1 else -.10, 0, 0)); lathe(RED if i == 2 else 'blue_plastic', [(.0028, 0), (0, .001)], (.018, .034 - i * .034, .0172), 6)
def dress(b, c, st, day, hero):
    r = random.Random(b * 31); xa = c - .55; xb = c + .55
    # bedding: top berths carry rolls, some are slept in
    for s in (1, -1):
        d = st[s]; ux = d['x0'] + s * .31
        if (b, s) in ((2, 1), (4, -1), (7, -1), (8, 1)):
            with tf((d['x0'] + s * .008 + s * .305, BY, 1.694), (s, 1, 1)): spread(BL - .06, .615, (0, 0, 0), seed=b + s)
        elif (b, s) != (5, 1) or True: bedroll((ux, r.choice((1.05, 1.12, .95)), 1.690), r.uniform(-.2, .2) + 1.57, b * 3 + s)
        if not d['down']:
            if (b + s) % 2:
                with tf((d['piv'][0] + s * .28, BY, d['piv'][2] + .012), (s, 1, 1)): spread(BL - .08, .55, (0, 0, 0), seed=b * 2 + s)
            else: bedroll((d['piv'][0] + s * .27, 1.10, d['piv'][2] + .012), 1.6, b + 40)
    yc = -(W + .985) / 2
    if b in (1, 4, 8):
        with tf((c, yc + .004, 1.470), rot=(0, 0, math.pi / 2)): spread(1.68, .555, (0, 0, 0), seed=b, drop=.14)
    else: bedroll((c + .58, yc, 1.462), 1.57 + r.uniform(-.1, .1), b + 60)
    if not day: bedroll((c - .58, yc, .464), 1.5, b + 80)
    # luggage under the lower berths
    pick = {1: 'sd', 2: 'bs', 3: 'ds', 4: 'Bd', 5: 'sb', 6: 'dB', 7: 'Bs', 8: 'sd', 9: 'bd'}[b]
    for k, x in zip(pick, (xa, xb)):
        y = r.uniform(.05, .35)
        if k == 's': suitcase((x, y + .25, .0), r.uniform(-.06, .06), BAGR, True)
        if k == 'B': suitcase((x, y + .25, .0), r.uniform(-.06, .06), 'bag_blue', True)
        if k == 'd': duffel((x, y + .3, .0), 1.57 + r.uniform(-.1, .1))
        if k == 'b': 
            with tf((x + .05, y + .40, .10), rot=(math.pi / 2, 0, 0)): backpack((0, 0, 0))
    slippers((c - .13, .25 + r.random() * .3, .001), r.uniform(-.5, .5)); 
    if b % 2: slippers((c + .16, .75, .001), 2.8 + r.random() * .5, 'blue_plastic')
    tz = .7145
    # the runtime places its own cup, bottle and phone on hero tables, so those stay clear
    if b in (2, 7): bottle((c + .145, W - .010 - .255, tz))
    if b == 5: tiffin((c + .43, 1.33, .470)); bottle((c - .80 + .22, -1.44, .466)) if False else None
    if b == 4: paper((c - .56, .55, .468), .3)
    if b in (3, 8): cup((c - .145, W - .265, tz)); 
    if b == 5: paper((c + .52, .25, .468), 1.2)
    if b in (5, 7): towel((c - .9 + PT + .600, .05, 1.866), 1)

# ------------------------------------------------------------------ coach ends: glass aisle door, lobby, toilets, doors, gangway
def door_leaf(w, h, glass, m=TRAY):
    """Hinged leaf in local XZ? No: in YZ, hinge at y=0, body +Y, thickness in X. glass=(z0, z1) or None."""
    t = .034; fr = .062
    if glass:
        z0, z1 = glass; zc = (z0 + z1) / 2; hh = (z1 - z0) / 2; yc = w / 2; hw = w / 2 - fr
        for s in (-1, 1):
            f = [[(s * x, yc + a * 1., zc + b) for a, b in rr(p, q, rad, 5, 9, 4)] for x, p, q, rad in ((t / 2, w / 2, None, 0),)] if False else None
            L = lambda x, hw_, hh_, r_, zc_=zc: [(s * x, yc + a, zc_ + b) for a, b in rr(hw_, hh_, r_, 5, 9, 4)]
            sheet(m, [L(t / 2 - .004, w / 2, h / 2, .004, h / 2), L(t / 2, w / 2 - .004, h / 2 - .004, .004, h / 2), L(t / 2, hw + .012, hh + .012, .05), ], facing=(s, 0, 0), cv=True)
            sheet(DARK, [L(t / 2, hw + .012, hh + .012, .05), L(t / 2 + .003, hw + .006, hh + .006, .048), L(t / 2 + .002, hw - .006, hh - .006, .044), L(.004, hw - .010, hh - .010, .042)], cv=True, facing=(s, 0, 0))
        G = np.array([(0, yc + a, zc + b) for a, b in rr(hw - .006, hh - .006, .044, 5, 9, 4)]); emit(GLASS, np.vstack([G, [(0, yc, zc)]]), T=[(len(G), i, (i + 1) % len(G)) for i in range(len(G))])
        rbox(m, (t - .008, w, h), (0, w / 2, h / 2), .003, 1) if False else None
        for a, b, dy, dz in ((w / 2, .002, w, .004), (w / 2, h - .002, w, .004)): cbox(m, (t - .006, dy, dz), (0, a, b), .001)
        for a in (.002, w - .002): cbox(m, (t - .006, .004, h), (0, a, h / 2), .001)
    else:
        rbox(m, (t, w, h), (0, w / 2, h / 2), .006, 2, div=.24)
        for s in (-1, 1):
            for z, hh in ((h * .27, h * .42), (h * .74, h * .40)): rbox(m, (.008, w - .16, hh), (s * (t / 2 + .001), w / 2, z), .0035, 2, div=.24)
def lever(at, s):
    x, y, z = at; rbox(STEEL, (.008, .040, .15), (x + s * .004, y, z), .003, 2); pipe(STEEL, fil([(x, y, z + .02), (x + s * .052, y, z + .02), (x + s * .052, y - .11, z + .02)], .018, 4), .009, 9); lathe(DARK, [(.007, 0), (0, .002)], (x + s * .008, y, z - .04), 8, 'X') if s > 0 else None
def end(sx):
    """Built for +X, mirrored for the rear end."""
    LD[-1] = 1
    CUR[0] = CUR[-1] = 'static_c' if sx > 0 else 'static_a'; XB = 8.115; XT0, XT1 = 8.92, 10.42; XE = 11.69; PL, PR = .40, -.40; YA = (-.98, -.40)
    with tf(sc=(sx, 1, 1)):
        # bulkhead around the aisle door: header, both panels
        rbox(ALU, (.075, .050, 2.24), (XB, -.405 + .02, 1.12), .008, 2, div=.3); rbox(ALU, (.075, .050, 2.24), (XB, -.985 - .02, 1.12), .008, 2, div=.3); rbox(ALU, (.075, .62, .20), (XB, -.69, 2.10), .008, 2, div=.2)
        for f in (-1, 1):
            for y0, y1, n in ((-.385, W, 9), (-W, -.99, 4)): sheet(LAM, [[(XB + f * .02, y, z * ceil_z(y)) for z in np.linspace(0, 1.002, 11)] for y in (np.array([-.385, -.30, -.05, .25, .55, .85, 1.12, 1.26, 1.36, 1.44, 1.50, W]) if y1 > 0 else (-W, -1.51, -1.46, -1.38, -1.25, -1.12, -.99))], facing=(f, 0, 0))
        # lobby + vestibule shell: floor is shared; ceiling, walls
        for y0, y1 in ((-W, PR), (PL, W)): sheet(CEIL, [[(x, y, 2.20) for y in np.linspace(y0, y1, 5)] for x in np.linspace(XB, XE, 19)], facing=(0, 0, -1))
        sheet(CEIL, [[(x, y, 2.20) for y in np.linspace(PR, PL, 5)] for x in np.linspace(XB, XE, 19)], facing=(0, 0, -1))
        for x in (8.60, 9.65, 10.98): lathe(ALU, [(.088, -.006), (.105, -.004), (.108, .004)], (x, 0, 2.199), 26, ang=30); lathe('EMIT_led', [(0, -.012), (.050, -.010), (.088, -.004)], (x, 0, 2.199), 26)
        def panel(p0, p1, z0, z1, face, m=WALL, n=None):
            L = math.dist(p0, p1); n = n or max(2, int(L / .2)); sheet(m, [[(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z) for z in np.linspace(z0, z1, max(2, int((z1 - z0) / .22)) + 1)] for u in np.linspace(0, 1, n + 1)], facing=(*face, 0))
        for y, x0, x1 in ((W, XB, XT0), (-W, XB, XT0)): panel((x0, y), (x1, y), 0, 2.2, (0, -y))
        DW = .60; dx0 = 9.28
        for s, y in ((1, PL), (-1, PR)):        # toilet fronts with door opening
            f = (0, -s); panel((XT0, y), (dx0 - .03, y), 0, 2.2, f); panel((dx0 + DW + .03, y), (XT1, y), 0, 2.2, f); panel((dx0 - .03, y), (dx0 + DW + .03, y), 1.93, 2.2, f)
            for x in (dx0 - .02, dx0 + DW + .02): rbox(ALU, (.045, .05, 1.96), (x, y, .98), .008, 2, div=.4)
            rbox(ALU, (DW + .085, .05, .045), (dx0 + DW / 2, y, 1.945), .008, 2)
            with tf((dx0, y + s * .012, .012), rot=(0, 0, -math.pi / 2)):
                with tf(sc=(1, 1, 1)): door_leaf(DW, 1.90, None, WALL2)
            with tf((0, y - s * .006, 0), (1, 1, 1), rot=(0, 0, 0)):
                rbox(STEEL, (.045, .008, .15), (dx0 + DW - .07, 0, 1.02), .003, 2); pipe(STEEL, fil([(dx0 + DW - .07, 0, 1.04), (dx0 + DW - .07, -s * .05, 1.04), (dx0 + DW - .18, -s * .05, 1.04)], .018, 4), .009, 9)
                for i in range(7): plate(DARK, (.34, .006, .012), (dx0 + DW / 2, .0, .16 + i * .028))
            for z in (.30, 1.0, 1.70): cylr(STEEL, .009, .085, (dx0 - .004, y - s * .012, z), 10)
            panel((XT0, y), (XT0, s * W), 0, 2.2, (-1, 0)); panel((XT1, y), (XT1, s * W), 0, 2.2, (1, 0)); rbox(ALU, (.035, .035, 2.2), (XT0, y, 1.1), .012, 2, div=.4); rbox(ALU, (.035, .035, 2.2), (XT1, y, 1.1), .012, 2, div=.4)
            cbox(ALU, (XT1 - XT0, .008, .07), ((XT0 + XT1) / 2, y - s * .003, .035), .002)
            # vestibule: body-side door in a frame, window, handle, grab rails
            d0, d1 = LHB['door_x'] - .36, LHB['door_x'] + .36; yy = s * W; panel((XT1, yy), (d0 - .03, yy), 0, 2.2, (0, -s)); panel((d1 + .03, yy), (XE, yy), 0, 2.2, (0, -s)); panel((d0 - .03, yy), (d1 + .03, yy), 1.99, 2.2, (0, -s))
            for x in (d0 - .02, d1 + .02): rbox(STEEL, (.05, .06, 2.02), (x, yy, 1.01), .010, 2, div=.4); pipe(STEEL, fil([(x + (-.07 if x < 10.9 else .07), yy, .85), (x + (-.07 if x < 10.9 else .07), yy - s * .06, .85), (x + (-.07 if x < 10.9 else .07), yy - s * .06, 1.55), (x + (-.07 if x < 10.9 else .07), yy, 1.55)], .03, 4), .013, 9)
            rbox(STEEL, (.80, .06, .05), (10.95, yy, 1.995), .010, 2)
            with tf((d0, yy + s * .02, .015), rot=(0, 0, -math.pi / 2)): door_leaf(.72, LHB['door_h'], (1.0, 1.72), TRAY)
            for z in (1.02,): rbox(STEEL, (.09, .012, .19), (d1 - .09, yy - s * .004, .93), .004, 2); pipe(STEEL, fil([(d1 - .09, yy, .95), (d1 - .09, yy - s * .06, .95), (d1 - .22, yy - s * .06, .95)], .02, 4), .011, 9)
            rbox(STEEL, (.78, .20, .008), (10.95, yy - s * .10, .004), .003, 2)
            for i in range(9): plate(STEEL, (.72, .006, .005), (10.95, yy - s * (.03 + i * .018), .009))
        # end wall with gangway door
        for y0, y1 in ((-W, -.42), (.42, W)): panel((XE, y0), (XE, y1), 0, 2.2, (-1, 0))
        panel((XE, -.42), (XE, .42), 2.0, 2.2, (-1, 0))
        for y in (-.41, .41): rbox(STEEL, (.06, .05, 2.02), (XE, y, 1.01), .010, 2, div=.4)
        rbox(STEEL, (.06, .87, .05), (XE, 0, 2.005), .010, 2)
        with tf((XE + .01, -.385, .01)): door_leaf(.77, 1.96, (.95, 1.75), TRAY); lever((-.018, .69, .98), -1)
        # lobby left: linen cupboard and electrical panel; right: wash basin with mirror
        rbox(LAM, (.76, 1.13, 2.17), (XB + .42, .98, 1.09), .010, 2, div=.25)
        for y in (.71, 1.25): rbox(LAM, (.010, .50, 1.98), (XB + .036, y, 1.08), .004, 2) if False else None
        for x, w in ((XB + .23, .35), (XB + .61, .35)): rbox(WALL2, (w, .012, 1.30), (x, .412, .76), .005, 2, div=.2); rbox(WALL2, (w, .012, .62), (x, .412, 1.78), .005, 2, div=.2); cylr(STEEL, .011, .012, (x + .13, .402, .90), 12, 'Y'); cylr(STEEL, .011, .012, (x + .13, .402, 1.60), 12, 'Y')
        # basin
        bx, by = XB + .43, -W + .20
        prof = [(.0, .815), (.05, .800), (.13, .805), (.165, .84), (.185, .872), (.20, .878), (.205, .872), (.19, .83), (.12, .77), (.05, .76), (0, .76)][::-1]
        with tf((bx, by, 0), (1.15, .88, 1)): lathe(STEEL, prof, seg=30, ang=45)
        lathe(DARK, [(.018, 0), (0, .001)], (bx, by, .8165), 12); pipe(STEEL, fil([(bx, -W + .04, .87), (bx, -W + .04, 1.03), (bx, by - .03, 1.03), (bx, by - .03, .98)], .04, 5), .010, 10); cylr(STEEL, .016, .05, (bx + .05, -W + .04, .90), 12); pipe(STEEL, fil([(bx, by, .76), (bx, by, .58), (bx, -W, .58)], .05, 4), .016, 10)
        rbox(LAM2, (.62, .39, .03), (bx, -W + .20, .855), .010, 2) if False else None
        rbox(ALU, (.44, .014, .62), (bx, -W + .008, 1.42), .008, 2); sheet('mirror', [[(bx + a, -W + .0165, 1.42 + b) for b in (-.29, 0, .29)] for a in (-.20, 0, .20)], facing=(0, 1, 0)); rbox('EMIT_led', (.36, .030, .035), (bx, -W + .022, 1.79), .010, 2)
        lathe(STEEL, [(.10, 0), (.105, .004), (.115, .34), (.12, .345), (.11, .35)], (XB + .16, -W + .16, 0), 22); lathe(DARK, [(.108, .30), (0, .30)], (XB + .16, -W + .16, 0), 18)
        # extinguisher by the toilet front
        ex, ey = XT0 - .10, -.62
        lathe(RED, [(.055, 0), (.066, .008), (.066, .33), (.058, .365), (.030, .392), (.020, .40)], (ex, ey, .55), 22); lathe(STEEL, [(.020, .40), (.020, .425), (.012, .43)], (ex, ey, .55), 12); cbox(DARK, (.012, .10, .012), (ex, ey, .99), .003, rot=(.2, 0, 0)); pipe(DARK, fil([(ex, ey - .02, .965), (ex - .02, ey - .10, .93), (ex - .02, ey - .085, .66)], .04, 5), .008, 8); 
        for z in (.68, .84): pipe(STEEL, [(ex + .075 * math.cos(t), ey + .070 * math.sin(t), z) for t in np.linspace(-math.pi * .5, math.pi * .5 + math.pi, 13)], .004, 5)
        # aisle door leaf
    f = sx
    with grp('door_aisle_' + ('F' if sx > 0 else 'R'), (sx * XB, -.975, .012), kind='door', axis='y', closed=0, open=1.5 * -sx):
        with local(1, sx): door_leaf(.568, 1.97, (.30, 1.83), TRAY); [ (pipe(STEEL, fil([(s * .017, .50, .80), (s * .065, .50, .80), (s * .065, .50, 1.22), (s * .017, .50, 1.22)], .03, 4), .011, 9)) for s in (-1, 1)]
    # signs (world space)
    sign(CELL['berths'], (sx * (XB - .02), .20, 1.95), (-sx, 0, 0), .34, .085); sign(CELL['nosmoke'], (sx * (XB - .02), .66, 1.95), (-sx, 0, 0), .20, .075); sign(CELL['push'], (sx * (XB - .020), -.86 + .0, 1.92 + .18), (-sx, 0, 0), .12, .06) if False else None
    sign(CELL['fire'], (sx * XT0, -.62, 1.14), (-sx, 0, 0), .17, .064); sign(CELL['wcw'], (sx * (dx0 + .3), .400, 2.06), (0, -1, 0), .20, .075); sign(CELL['wci' if sx > 0 else 'wcw'], (sx * (dx0 + .3), -.400, 2.06), (0, 1, 0), .20, .075)
    sign(CELL['linen'], (sx * (XB + .23), .404, 1.80), (0, -1, 0), .16, .06); sign(CELL['elec'], (sx * (XB + .61), .404, 1.80), (0, -1, 0), .16, .06)
def floor():
    for g, x0, x1 in (('static_a', -11.72, -2.7), ('static_b', -2.7, 2.7), ('static_c', 2.7, 11.72)):
        CUR[0] = CUR[-1] = g; n = int(round((x1 - x0) / .225)); sheet(FLOOR, [[(x, y, 0) for y in (-W, -1.35, -1.15, -.99, -.93, -.69, -.45, -.39, -.15, .1, .35, .6, .85, 1.1, 1.35, W)] for x in np.linspace(x0, x1, n + 1)], facing=(0, 0, 1))
        a, b = max(x0, -8.05), min(x1, 8.05); n = int(round((b - a) / .2)); sheet(CARPET, [[(x, y, z) for y, z in ((-.955, .001), (-.952, .0055), (-.80, .006), (-.69, .006), (-.58, .006), (-.428, .0055), (-.425, .001))] for x in np.linspace(a, b, n + 1)], facing=(0, 0, 1))
        for y in (-.955, -.425): cbox(ALU, (b - a, .018, .006), ((a + b) / 2, y, .003), .002)

# ------------------------------------------------------------------ assembly
def build_mesh(name, mats, parent=None, off=(0, 0, 0)):
    V = []; Q = []; T = []; QU = []; TU = []; qm = []; tm = []; qc = []; tc = []; nv = 0
    for mi, m in enumerate(mats):
        for v, q, t, uv, c in B[name][m]:
            V.append(v); Q.append(q + nv); T.append(t + nv); nv += len(v); qm.append(np.full(len(q), mi)); tm.append(np.full(len(t), mi)); qc.append(np.full(len(q), c)); tc.append(np.full(len(t), c))
            for f, U, k in ((q, QU, 0), (t, TU, 1)):
                if uv is not None: U.append(np.asarray(uv[k]).reshape(len(f), f.shape[1], 2)); continue
                p = v[f]; n = np.abs(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) if len(f) else np.zeros((0, 3))); ax = n.argmax(1) if len(f) else np.zeros(0, int); ia = np.array([1, 0, 0])[ax]; ib = np.array([2, 2, 1])[ax]; r = np.arange(len(f))[:, None]; cc = np.arange(f.shape[1])[None]; U.append(np.stack([p[r, cc, ia[:, None]], p[r, cc, ib[:, None]]], -1))
    V = np.concatenate(V).astype(np.float64); Q = np.concatenate(Q); T = np.concatenate(T); nq, nt = len(Q), len(T); L = np.concatenate([Q.ravel(), T.ravel()]); tot = np.concatenate([np.full(nq, 4), np.full(nt, 3)]); start = np.concatenate([[0], np.cumsum(tot)[:-1]]); face = np.repeat(np.arange(nq + nt), tot); cosT = np.concatenate(qc + tc)
    # area-weighted, angle-limited corner normals
    def fn(F): p = V[F]; return np.cross(p[:, 2] - p[:, 0], p[:, 3 if F.shape[1] == 4 else 1] - p[:, 1]) / 2 if F.shape[1] == 4 else np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) / 2
    N = np.concatenate([fn(Q), fn(T)]); A = np.linalg.norm(N, axis=1); U = N / np.maximum(A, 1e-14)[:, None]; o = np.argsort(L, kind='stable'); val = np.bincount(L, minlength=len(V)); st = np.concatenate([[0], np.cumsum(val)[:-1]]); CN = np.zeros((len(L), 3)); mx = val.max()
    for k in range(mx):
        ok = val[L] > k; i = np.nonzero(ok)[0]; j = o[st[L[i]] + k]; w = (U[face[i]] * U[face[j]]).sum(1) >= cosT[face[i]]; CN[i[w]] += N[face[j[w]]] + U[face[j[w]]] * 1e-12
    CN /= np.maximum(np.linalg.norm(CN, axis=1, keepdims=True), 1e-14); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], Q.tolist() + T.tolist()); log('mesh', name, len(V), nq, nt)
    me.polygons.foreach_set('material_index', np.concatenate(qm + tm).astype(np.int32)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.concatenate([np.concatenate(QU).reshape(-1, 2), np.concatenate(TU).reshape(-1, 2)]).astype(np.float32).ravel())
    for m in mats: me.materials.append(bpy.data.materials.get(m) or mat(m, '#c04a3a' if 'towel' in m else (.8, 0, .8), .9))
    n0 = len(me.loops); bad = me.validate(verbose=False); log('REPAIRED', n0, len(me.loops)) if bad else None; me.update(); me.shade_smooth(); log('normals'); me.normals_split_custom_set(CN.tolist()) if len(me.loops) == len(CN) and not SAFE else None; o_ = link(bpy.data.objects.new(name, me)); return o_
def assemble():
    out = []; root = link(bpy.data.objects.new('static', None))
    for g in list(B):
        ms = list(B[g]); gl = [m for m in ms if m.startswith('GLASS')]; so = [m for m in ms if m not in gl]
        for part, suffix in ((so, ''), (gl, '_glass')):
            if not part: continue
            o = build_mesh(g, part); o.name = o.data.name = (g if g.startswith('static') else g + '_mesh') + suffix; o['glass'] = bool(suffix)
            if g in NODES: o.parent = node(g)
            else: o.parent = root; o.location = (0, 0, FZ)
            out.append(o)
    for g in NODES: node(g)
    for o in out:
        if 'glass' in o: g = o['glass']; del o['glass']; o.hide_render = False; o.name.endswith('_glass')
    bpy.context.view_layer.update(); return out
def bake_group(objs, samples):
    """Bake many objects as one mesh (one scene sync instead of dozens), then hand the vertex colours back."""
    V = []; F = []; M = []; mats = []; n = 0
    for o in objs:
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]); F += [[i + n for i in p.vertices] for p in me.polygons]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); M.append(mi + len(mats)); mats += list(me.materials); n += len(me.vertices)
    me = bpy.data.meshes.new('bake'); me.from_pydata(np.concatenate(V).tolist(), [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.concatenate(M).astype(np.int32)); me.update(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50)); b = link(bpy.data.objects.new('bake', me))
    for o in objs: o.hide_render = True
    bpy.context.view_layer.update(); log('bake group', len(objs), n); bake_light([b], samples=samples, lamp_gain=LG); d = np.empty(n * 4, np.float32); me.color_attributes[BAKE_ATTR].data.foreach_get('color', d); d = d.reshape(-1, 4); k = 0
    for o in objs:
        c = len(o.data.vertices); a = o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', d[k:k + c].ravel()); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = 0; k += c; o.hide_render = False
    bpy.data.objects.remove(b)
_N = {}
def node(g):
    if g not in _N:
        n = NODES[g]; e = link(bpy.data.objects.new(g, None)); p = n['pivot']; e.location = (p[0], p[1], p[2] + FZ); e.rotation_euler = n['rot']; e.empty_display_size = .1
        for k, v in n['extras'].items(): e[k] = v
        _N[g] = e
    return _N[g]
def lights():
    WARM = (1, .93, .84)
    for b in range(1, NB + 1):
        c = X0 + (b - 1) * PITCH; lamp('AREA', (c, .60, 2.305 + FZ), 11, WARM, .64, size_y=.12)
        lamp('AREA', (c, -.345, AZ + .02 + FZ), 5.5, WARM, 1.68, (math.radians(24), 0, 0), .04); lamp('AREA', (c, -1.026, AZ + .02 + FZ), 5.5, WARM, 1.68, (math.radians(-24), 0, 0), .04)
    for s in (-1, 1):
        for x in (8.60, 9.65, 10.98): lamp('AREA', (s * x, 0, 2.18 + FZ), 7, WARM, .16)
        lamp('AREA', (s * 8.545, -W + .06, 1.79 + FZ), 1.5, WARM, .34, (math.radians(-60), 0, 0), .03)

# ------------------------------------------------------------------ light finishing on the exported file (no rebake needed: `--finish` re-runs just this)
def finish_glb(raw, dst, seat_lamp=.95):
    """Give buried black vertices their neighbours' light, bring lamp and sky levels to the int_sleeper scale the runtime is tuned for, add grime near the floor."""
    import json, struct
    from mathutils import kdtree, Quaternion
    b = bytearray(open(raw, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); base = 28 + n; par = {c: i for i, nd in enumerate(j['nodes']) for c in nd.get('children', [])}
    def wm(i):
        nd = j['nodes'][i]; q = nd.get('rotation', (0, 0, 0, 1)); m = Matrix.LocRotScale(nd.get('translation', (0, 0, 0)), Quaternion((q[3], *q[:3])), nd.get('scale', (1, 1, 1))); return wm(par[i]) @ m if i in par else m
    DT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}
    def view(k): a = j['accessors'][k]; v = j['bufferViews'][a['bufferView']]; assert 'byteStride' not in v or v['byteStride'] == np.dtype(DT[a['componentType']]).itemsize * int(a['type'][-1]); w = int(a['type'][-1]); return np.frombuffer(b, DT[a['componentType']], a['count'] * w, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    J = []; seen = set()
    for i, nd in enumerate(j['nodes']):
        if 'mesh' not in nd: continue
        m = np.array(wm(i))
        for p in j['meshes'][nd['mesh']]['primitives']:
            k = p['attributes'].get('COLOR_0')
            if k is None or k in seen: continue
            seen.add(k); v = view(k); c = v.astype(np.float32); s = 1. if v.dtype == np.float32 else float(np.iinfo(v.dtype).max); P = view(p['attributes']['POSITION']) @ m[:3, :3].T + m[:3, 3]; N = view(p['attributes']['NORMAL']) @ m[:3, :3].T; J.append((v, s, c / s, np.stack([P[:, 0], -P[:, 2], P[:, 1] - FZ], 1), N[:, 1], j['materials'][p['material']]['name']))
    C = np.concatenate([q[2] for q in J]); A = np.concatenate([q[3] for q in J]); up = np.concatenate([q[4] for q in J]); blue = np.concatenate([np.full(len(q[2]), q[5] == BLUE) for q in J])
    L = C[:, :3].max(1) ** 2; thr = np.percentile(L, 55) * .12; lit = np.nonzero(L > thr)[0][::2]; kd = kdtree.KDTree(len(lit)); [kd.insert(A[i], int(i)) for i in lit]; kd.balance(); C2 = C.copy(); fixed = 0
    for i in np.nonzero(L <= thr)[0]:
        f = kd.find_n(A[i], 5)
        if f[0][2] < .30: C2[i] = np.maximum(C[i], C[[k[1] for k in f]].mean(0) * (.85 if f[0][2] < .1 else .6)); fixed += 1
    C = C2; seat = blue & (up > .8) & (A[:, 2] > .43) & (A[:, 2] < .48) & (np.abs(A[:, 1]) < 1.45); ref = float(np.median(C[seat, 1] ** 2 * 4)); ks = float(np.percentile(C[:, 3], 96)); lum = np.maximum(C[:, :3].mean(1) ** 2 * 4, 1e-5)
    g = seat_lamp / ref * (lum / ref) ** -.2; z = A[:, 2]; y = A[:, 1]; g1 = .5 + .5 * noise(A[:, 0] * .5, y * .5, .9, 1.7); g2 = .5 + .5 * noise(A[:, 0] * 1.7, y * 1.7, 1., 1.3); d = 1 - np.clip(1 - z / .45, 0, 1) ** 1.5 * (.16 + .2 * g1 + .1 * g2)
    aisle = np.exp(-((y + .69) / .22) ** 2); d = np.where(z < .004, 1 - .26 * g2 * (1 - aisle) - .10 * g1 - .2 * np.clip((np.abs(y) - 1.35) / .15, 0, 1), d)
    C[:, :3] = np.clip(C[:, :3] * np.sqrt(g * d)[:, None], 0, 1); C[:, 3] = np.clip(np.clip(C[:, 3] / ks, 0, 1) ** .40 * .98 * d, 0, 1); o = 0
    log('FINISH repaired', fixed, 'of', len(C), 'seat', round(ref, 4), 'sky p96', round(ks, 4), 'lamp', np.percentile(C[:, 1] ** 2 * 4, (10, 25, 50, 75, 90)).round(2), 'sky', np.percentile(C[:, 3], (10, 25, 50, 75, 90)).round(2))
    for v, s, c, *_ in J: r = C[o:o + len(c)]; o += len(c); v[:] = r if s == 1. else np.round(r * s).astype(v.dtype)
    open(dst, 'wb').write(b)
RAW, DST = f'{OUT}/int_ac3_raw.glb', f'{OUT}/int_ac3.glb'

VIEWS = {   # Blender coordinates, floor-relative z
    'seatL': ((-.52, .92, 1.20), (.55, 1.60, 1.02), 24), 'seatR': ((-.55, -1.12, 1.20), (.5, -1.62, 1.0), 24), 'bay': ((-.35, -.86, 1.42), (.12, 1.2, .95), 18), 'side': ((.1, .75, 1.35), (-.05, -1.5, 1.0), 20), 'aisle': ((-4.6, -.69, 1.62), (3, -.62, 1.25), 24), 'endF': ((6.4, -.69, 1.55), (9, -.66, 1.2), 26), 'vest': ((9.0, -.10, 1.6), (11.6, .1, 1.1), 20), 'table': ((-.45, .75, 1.05), (.1, 1.5, .72), 35), 'lobby': ((8.75, .25, 1.5), (8.5, -1.5, 1.15), 18), 'under': ((-1.2, -.7, .9), (-2.0, .9, .3), 22), 'wc': ((8.4, .0, 1.5), (9.6, .5, 1.1), 20), 'aisleR': ((-2.75, -.69, 1.55), (-1.2, -1.2, 1.35), 22), 'ceil': ((-.75, -.72, 1.25), (.5, .25, 2.3), 18)}
if __name__ == '__main__':
    if '--finish' in sys.argv: finish_glb(RAW, DST); sys.exit()
    log('materials'); materials(); log('geometry'); mat('T_fabric__towel', '#b0502f', .95)
    for b in range(1, NB + 1): bay(b)
    for i in range(1, NB):
        CUR[0] = CUR[-1] = 'static_a' if i <= 3 else 'static_b' if i <= 6 else 'static_c'; partition(X0 + (i - .5) * PITCH)
    for s in (-1, 1): CUR[0] = CUR[-1] = 'static_c' if s > 0 else 'static_a'; partition(s * 8.1, (-s,)); end(s)
    floor(); objs = assemble(); lights(); log('TRIS', tris(objs), {o.name: tris([o]) for o in objs if o.name.startswith('static')})
    by = {}
    for g in B:
        for m, l in B[g].items(): by[m] = by.get(m, 0) + sum(2 * len(q) + len(t) for _, q, t, _, _ in l)
    print(sorted(by.items(), key=lambda k: -k[1]))
    if '--view' in sys.argv:
        env = 'night' if '--night' in sys.argv else 'day'
        for v in sys.argv[sys.argv.index('--view') + 1].split(','): e, t, L = VIEWS[v]; preview(f'int_ac3_{v}', (e[0], e[1], e[2] + FZ), (t[0], t[1], t[2] + FZ), env, L, (960, 600), 24)
    if not QUICK:
        log('bake')
        solid = [o for o in objs if not o.name.endswith('_glass')]; gl = [o for o in objs if o.name.endswith('_glass')]
        blinds = [o for o in solid if o.name.startswith('blind_')]; solid = [o for o in solid if o not in blinds]
        for o in gl + blinds: o.hide_render = True      # daylight is baked with the hero blinds rolled up
        ns = int(sys.argv[sys.argv.index('--samples') + 1]) if '--samples' in sys.argv else 48
        bake_group(solid, ns)
        for o in blinds: o.hide_render = False
        bake_group(blinds, 16); log('baked')
        for o in solid:
            if o.name == 'static_b': a = o.data.color_attributes[BAKE_ATTR]; d = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', d); d = d.reshape(-1, 4); log('LAMP pct', np.percentile(d[:, :3].mean(1) ** 2 * 4, (5, 25, 50, 75, 95)), 'SKY', np.percentile(d[:, 3], (5, 25, 50, 75, 95)))
        for o in gl: o.hide_render = False
        for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
        export('int_ac3'); os.replace(DST, RAW); finish_glb(RAW, DST)
