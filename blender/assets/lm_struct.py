"""Shared fast mesh builder for lm_bridges and lm_tunnels (numpy, no bpy.ops per part). Owner: lm_bridges agent.
Everything is appended to an MB as vertices + quads/tris with a material name, then built once into one object."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
import kit
R = np.random.default_rng(7)
RV = np.random.default_rng(70)
LOD = int(os.environ.get('LM_LOD', 0))  # 0 window distance, 1 middle, 2 far. Same layout and stone colours at every level.
A = lambda *v: np.array(v, float)
def reseed(k): 
    global _k; R.bit_generator.state = np.random.default_rng(k).bit_generator.state; RV.bit_generator.state = np.random.default_rng(k + 99).bit_generator.state
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# material name -> (albedo used while baking/previewing in Cycles, tint exported for the runtime texture set, roughness, metal)
MATS = {
    'T_painted_metal__girder': ('#8d9192', '#a3a7a6', .55, .0), 'T_painted_metal__oxide': ('#6b3a2b', '#7c4433', .7, .0), 'T_painted_metal__rail_yellow': ('#c89b2a', '#cfa02c', .5, .0),
    'T_painted_metal__walk': ('#6f7474', '#7f8584', .6, .0), 'T_rust__grime': ('#5b3a28', '#d8c8bc', .9, .0), 'T_steel_worn__bright': ('#8d8a84', '#d6d3cd', .4, .8), 'T_cast_iron_grime__bearing': ('#3a3733', '#cfcac4', .7, .3),
    'T_concrete__psc': ('#9a968c', '#e6e2d8', .85, 0), 'T_concrete_worn__pier': ('#86817a', '#dcd6ca', .9, 0), 'T_concrete__dark': ('#6b675f', '#a39d92', .9, 0), 'T_ballast__fill': ('#6d6863', '#ffffff', .95, 0),
    'T_concrete_worn__stone_a': ('#625c54', '', .9, 0), 'T_concrete_worn__stone_b': ('#6c655a', '', .9, 0), 'T_concrete_worn__stone_c': ('#57534c', '', .9, 0), 'T_concrete_worn__wet': ('#3d3a35', '', .6, 0), 'T_concrete_worn__moss': ('#535339', '', .95, 0), 'T_concrete_worn__dress': ('#7b7466', '', .85, 0),
    'T_rock_basalt__a': ('#67615a', '#eae2d6', .9, 0), 'T_rock_basalt__b': ('#6f685d', '#fdf5e8', .9, 0), 'T_rock_basalt__c': ('#5c5852', '#d8d1c6', .9, 0), 'T_rock_basalt__wet': ('#3f3c37', '#96918a', .6, 0), 'T_rock_basalt__moss': ('#50523a', '#b3b48c', .95, 0), 'T_rock_basalt__dress': ('#7a7365', '#fff6e6', .85, 0),
    'T_concrete_worn__mortar': ('#6a645a', '#b9b1a2', .95, 0), 'T_plaster__lime': ('#c9c4b6', '#e8e3d4', .9, 0), 'T_rubber__pad': ('#1c1c1d', '#ffffff', .8, 0), 'T_rubber__cable': ('#161617', '#ffffff', .6, 0),
    'T_gravel__floor': ('#5e5850', '#b8b0a4', .95, 0), 'T_grass_dry__tuft': ('#8a7a48', '#ffffff', .9, 0), 'T_soil_red__spill': ('#7a5238', '#e8dccf', .95, 0),
    'T_painted_metal__white': ('#c9c9c2', '#d6d6cf', .5, 0), 'T_painted_metal__black': ('#1d1d1e', '#232324', .5, 0), 'T_painted_metal__red': ('#9c2620', '#a82a22', .5, 0), 'T_wood_planks__old': ('#6b563f', '#d8cbb8', .85, 0),
}
def grime_mat():
    """4-column alpha atlas: rust runs, dark water runs, lime, moss. Original, generated here."""
    m = bpy.data.materials.get('DECAL_grime')
    if m: return m
    H, W = 512, 128; y, x = np.mgrid[0:H, 0:W]; y = 1 - y / (H - 1); x = x / (W - 1); cols = []  # y = 0 at the top edge
    for k, (c0, c1, p) in enumerate((((.23, .095, .04), (.42, .19, .08), 1.5), ((.055, .05, .044), (.11, .1, .085), 1.), ((.66, .63, .56), (.78, .76, .7), 1.6), ((.07, .085, .035), (.17, .18, .07), .9))):
        n = fbm(np.stack([x * 9 + 11 * k, y * .9, x * 0 + k * 3.3], -1), 5, .62); n2 = fbm(np.stack([x * 26, y * 3.5, x * 0 + k * 7.7], -1), 3); ln = .55 + .55 * fbm(np.stack([x * 7 + 5 * k, x * 0, x * 0 + 2.2], -1), 3); a = np.clip(.42 + n * 1.7 + .45 * n2, 0, 1) * np.clip((ln + .3 - y) * 2.2, 0, 1) * np.clip(np.sin(np.pi * x) * 2.2, 0, 1) * np.clip((1 - y) * 6, 0, 1) * np.clip(y * 40, 0, 1)
        if k == 3: a = np.clip(.5 + n * 1.2 + n2 * .9, 0, 1) * np.clip(np.sin(np.pi * x) * 1.8, 0, 1) * np.clip(np.sin(np.pi * np.clip(y, 0, 1)) * 2.4, 0, 1)
        t = np.clip(.5 + n2, 0, 1)[..., None]; rgb = A(*c0) * (1 - t) + A(*c1) * t; cols.append(np.concatenate([np.power(np.clip(rgb, 0, 1), 1 / 2.2), np.clip(a ** p, 0, .92)[..., None]], -1))
    im = bpy.data.images.new('lm_grime', W * 4, H, alpha=True); im.pixels.foreach_set(np.concatenate(cols, 1).astype(np.float32).ravel()); im.pack()
    m = kit.mat('DECAL_grime', (.5, .5, .5), .9, alpha=.99); nt = m.node_tree; b = next(k for k in nt.nodes if k.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); return m
def mats(name):
    if name == 'DECAL_grime': return grime_mat()
    if name.startswith('EMIT'): return kit.mat(name, (.9, .85, .75), .3, emit=(1, .86, .62), emit_strength=6)
    a, t, r, m = MATS[name]; x = kit.mat(name, a, r, m); x.use_backface_culling = not any(k in name for k in ('tuft', 'stone_', 'mortar', 'dress', 'worn__wet', 'worn__moss')); return x
def set_tints():
    """Export colours. The runtime multiplies base colour by the tiling set, so divide my target albedo by the set's mean; without the set the target colour itself is used."""
    import re; from PIL import Image
    for n, (a, t, r, m) in MATS.items():
        x = bpy.data.materials.get(n)
        if not x: continue
        c = np.array([(int(a.lstrip('#')[k:k+2], 16) / 255) ** 2.2 for k in (0, 2, 4)]); f = f"{ROOT}/public/textures/{re.match(r'T_([a-z0-9_]+?)__', n)[1]}_a.webp"
        if os.path.exists(f): mean = (np.asarray(Image.open(f).convert('RGB').resize((64, 64)), float) / 255) ** 2.2; c = c / np.maximum(mean.mean((0, 1)), .01); c = c / max(1, c.max()) * 1.
        next(k for k in x.node_tree.nodes if k.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*np.clip(c, 0, 1), 1)

# ---------- noise ----------
_P = R.random((64, 64, 64)).astype(np.float32)
def vnoise(p, wrap=None):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                ix = i[..., 0] + dx
                if wrap: ix = ix % wrap
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                o = o + w * _P[ix % 64, (i[..., 1] + dy) % 64, (i[..., 2] + dz) % 64]
    return o * 2 - 1
def fbm(p, oct=4, gain=.5):
    p = np.asarray(p, float); s = 0; a = 1; t = 0
    for k in range(oct): s = s + a * vnoise(p * (2 ** k) + 17.3 * k); t += a; a *= gain
    return s / t

class MB:
    def __init__(s): s.v = []; s.q = []; s.t = []; s.n = 0; s.m = []; s.dq = []; s.duv = []
    def mi(s, name):
        if name not in s.m: s.m.append(name)
        return s.m.index(name)
    def add(s, V, Q=None, T=None, mat=None):
        V = np.asarray(V, float).reshape(-1, 3); k = s.mi(mat) if isinstance(mat, str) else mat
        if Q is not None and len(Q): Q = np.asarray(Q, int).reshape(-1, 4); s.q.append(np.c_[Q + s.n, np.broadcast_to(k, len(Q))])
        if T is not None and len(T): T = np.asarray(T, int).reshape(-1, 3); s.t.append(np.c_[T + s.n, np.broadcast_to(k, len(T))])
        s.v.append(V); s.n += len(V)
    # -- primitives
    def cbox(s, at, size, mat, c=.006, rot=None):
        """chamfered box; rot = 3x3 with columns as local axes"""
        if LOD and (LOD > 1 or c < .02):
            sz = np.asarray(size, float); r3 = np.eye(3) if rot is None else np.asarray(rot, float); at = np.asarray(at, float)
            if LOD > 1 and sz.max() < .16: return
            return s.bar(at - r3[:, 0] * sz[0] / 2, at + r3[:, 0] * sz[0] / 2, sz[1], sz[2], mat, r3[:, 2])
        h = np.asarray(size, float) / 2; c = min(c, h.min() * .8); V = []; idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3):
                        p = A(sx, sy, sz) * h; d = A(sx, sy, sz) * c; d[ax] = 0; idx[(sx, sy, sz, ax)] = len(V); V.append(p - d)
        V = np.array(V); Q = []; T = []
        for ax in range(3):
            a, b = [k for k in range(3) if k != ax]
            for sg in (-1, 1):
                q = []
                for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = [0, 0, 0]; k[ax] = sg; k[a] = i; k[b] = j; q.append(idx[(*k, ax)])
                Q.append(q)
            # edges along ax
            for i in (-1, 1):
                for j in (-1, 1):
                    k0 = [0, 0, 0]; k0[ax] = -1; k0[a] = i; k0[b] = j; k1 = k0[:]; k1[ax] = 1
                    Q.append([idx[(*k0, a)], idx[(*k1, a)], idx[(*k1, b)], idx[(*k0, b)]])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): T.append([idx[(sx, sy, sz, k)] for k in range(3)])
        Q = np.array(Q); T = np.array(T)
        # orient outward
        n = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); fl = (n * V[Q].mean(1)).sum(1) < 0; Q[fl] = Q[fl][:, ::-1]
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fl = (n * V[T].mean(1)).sum(1) < 0; T[fl] = T[fl][:, ::-1]
        if rot is not None: V = V @ np.asarray(rot).T
        s.add(V + np.asarray(at, float), Q, T, mat)
    def pbox(s, p0, p1, w, h, mat, up=(0, 0, 1), c=.004):
        """flat bar / chamfered beam from p0 to p1: w across, h along up"""
        p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); up = A(*up); sd = unit(np.cross(up, d)); u = np.cross(d, sd); s.cbox((p0 + p1) / 2, (np.linalg.norm(p1 - p0), w, h), mat, c, np.c_[d, sd, u])
    def sweep(s, poly, p0, p1, up, mat, segs=1, caps=True):
        """closed 2D section (a = side, b = up) from p0 to p1. side = up x dir (left of travel)."""
        p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); sd = unit(np.cross(A(*up), d)); u = np.cross(d, sd); P = np.asarray(poly, float); n = len(P); segs = max(1, int(np.ceil(segs / (1, 2, 4)[LOD]))); caps = caps and LOD < 2
        if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0: P = P[::-1]
        base = P[:, :1] * sd + P[:, 1:] * u; t = np.linspace(0, 1, segs + 1); V = (base[None] + (p0 + (p1 - p0) * t[:, None])[:, None]).reshape(-1, 3); i = np.arange(n); j = (i + 1) % n
        Q = np.concatenate([np.c_[i + k * n, j + k * n, j + (k + 1) * n, i + (k + 1) * n] for k in range(segs)]); s.add(V, Q, None, mat)
        if caps:
            T = earclip(P)
            s.add(V[:n], None, T[:, ::-1], mat); s.add(V[-n:], None, T, mat)
    def tube(s, pts, r, mat, seg=8, closed=False):
        P = np.asarray(pts, float); seg = (seg, max(4, seg * 5 // 8), 3)[LOD]
        if LOD > 1 and r < .012: return
        if LOD and len(P) > 5: P = P[np.unique(np.r_[np.arange(0, len(P), 2 * LOD), len(P) - 1])]
        n = len(P); T = np.gradient(P, axis=0) if n > 2 else np.repeat((P[1] - P[0])[None], 2, 0); T = unit(T); ref = np.where(np.abs(T[:, 2:]) > .9, A(1, 0, 0), A(0, 0, 1)); a = unit(np.cross(T, ref)); b = np.cross(T, a)
        th = np.arange(seg) / seg * 2 * np.pi; V = P[:, None] + r * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None]); i = np.arange(seg); j = (i + 1) % seg
        Q = np.concatenate([np.c_[i + k * seg, i + (k + 1) * seg, j + (k + 1) * seg, j + k * seg] for k in range(n - 1)])
        s.add(V, Q, None, mat); f = np.c_[np.zeros(seg - 2, int), np.arange(1, seg - 1), np.arange(2, seg)]; s.add(V[0], None, f, mat); s.add(V[-1], None, f[:, ::-1], mat)
    def cyl(s, a, b, r, mat, seg=20, r2=None, ch=.008, rings=1):
        """chamfered cylinder a->b"""
        a, b = A(*a), A(*b); L = np.linalg.norm(b - a); r2 = r if r2 is None else r2; prof = [(0, r - ch), (ch, r)] + [(ch + (L - 2 * ch) * k / rings, r + (r2 - r) * k / rings) for k in range(1, rings)] + [(L - ch, r2), (L, r2 - ch)]; s.revolve(a, b - a, prof, mat, seg)
    def revolve(s, o, axis, prof, mat, seg=24, caps=True):
        seg = (seg, max(5, seg * 5 // 8), max(4, seg // 3))[LOD]
        if LOD > 1 and max(r for _, r in prof) < .05: return
        if LOD and len(prof) == 4: prof = [(prof[0][0], prof[1][1]), (prof[3][0], prof[2][1])]
        d = unit(A(*axis)); ref = A(1, 0, 0) if abs(d[2]) > .9 else A(0, 0, 1); a = unit(np.cross(ref, d)); b = np.cross(d, a); th = np.arange(seg) / seg * 2 * np.pi; ringd = np.cos(th)[:, None] * a + np.sin(th)[:, None] * b
        V = np.concatenate([np.asarray(o, float) + d * z + ringd * r for z, r in prof]); i = np.arange(seg); j = (i + 1) % seg
        s.add(V, np.concatenate([np.c_[i + k * seg, j + k * seg, j + (k + 1) * seg, i + (k + 1) * seg] for k in range(len(prof) - 1)]), None, mat)
        if caps: f = np.c_[np.zeros(seg - 2, int), np.arange(1, seg - 1), np.arange(2, seg)]; s.add(V[:seg], None, f[:, ::-1], mat); s.add(V[-seg:], None, f, mat)
    def plate(s, poly, o, ax, ay, t, mat):
        """polygon plate; poly in (ax, ay) from o, thickness t centred along ax x ay"""
        ax, ay = A(*ax), A(*ay); nz = np.cross(ax, ay); P = np.asarray(poly, float)
        if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0: P = P[::-1]
        c = A(*o); f = c + P[:, :1] * ax + P[:, 1:] * ay; n = len(P); T = earclip(P); i = np.arange(n); j = (i + 1) % n
        s.add(np.r_[f + nz * t / 2, f - nz * t / 2], np.c_[i + n, j + n, j, i], np.r_[T, T[:, ::-1] + n], mat)
    def rivets(s, P, N, mat, r=.017, h=.012, seg=5):
        P = np.asarray(P, float).reshape(-1, 3)
        if not len(P) or LOD: return
        N = unit(np.broadcast_to(np.asarray(N, float), P.shape))
        if mat == 'T_painted_metal__girder' and len(P) > 5:
            k = RV.random(len(P)) < .13; s.rivets(P[k], N[k], 'T_rust__grime', r, h, seg); P, N = P[~k], N[~k]
            if not len(P): return
        ref = np.where(np.abs(N[:, 2:]) > .9, A(1, 0, 0), A(0, 0, 1)); a = unit(np.cross(ref, N)); b = np.cross(N, a); th = np.arange(seg) / seg * 2 * np.pi
        if h > .004:  # six smooth-shaded triangles read as a dome at window distance
            seg = 6; th = np.arange(6) / 6 * 2 * np.pi; c, q = np.cos(th)[None, :, None], np.sin(th)[None, :, None]; V = np.concatenate([P[:, None] + (c * a[:, None] + q * b[:, None]) * r, P[:, None] + N[:, None] * h * 1.05], 1); i = np.arange(6); T = np.c_[i, (i + 1) % 6, np.full(6, 6)]
            s.add(V, None, (T[None] + (np.arange(len(P)) * 7)[:, None, None]).reshape(-1, 3), mat); return
        c, q = np.cos(th)[None, :, None], np.sin(th)[None, :, None]; ring = c * a[:, None] + q * b[:, None]; V = np.concatenate([P[:, None] + ring * r, P[:, None] + ring * r * .62 + N[:, None] * h], 1); n = len(P); i = np.arange(seg); j = (i + 1) % seg
        Q = np.c_[i, j, j + seg, i + seg]; T = np.c_[np.full(seg - 2, seg), seg + np.arange(1, seg - 1), seg + np.arange(2, seg)]; o = (np.arange(n) * 2 * seg)[:, None, None]
        s.add(V, (Q[None] + o).reshape(-1, 4), (T[None] + o).reshape(-1, 3), mat)
    def bar(s, p0, p1, w, h, mat, up=(0, 0, 1)):
        """plain flat, 12 tris: for lacing and small parts where a chamfer can not be seen"""
        p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); sd = unit(np.cross(A(*up), d)); u = np.cross(d, sd); c = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]; V = [p + sd * a + u * b for p in (p0, p1) for a, b in c]
        s.add(V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0], [4, 5, 6, 7]], None, mat)
    def bolt(s, p, r, h, mat, n=(0, 0, 1), seg=6):
        if LOD: return
        s.revolve(p, n, [(0, r), (h * .8, r), (h, r * .72)], mat, seg, False); s.rivets([A(*p) + unit(A(*n)) * (h - .001)], n, mat, r * .72, .001, seg)
    def decal(s, G, col, flip=False, fu=False):
        """alpha decal over a (n, m, 3) patch. G[:, 0] is the top edge, G[:, -1] the bottom. col: 0 rust, 1 dark water, 2 lime, 3 moss"""
        n, m = G.shape[:2]; k = np.arange(n * m).reshape(n, m); Q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); Q = Q[:, ::-1] if flip else Q; U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(1, 0, m), indexing='ij')
        U = 1 - U if fu else U; uv = np.stack([(col + .02 + .96 * U) / 4, V * .98 + .01], -1).reshape(-1, 2); s.dq.append(np.c_[Q + s.n, np.full(len(Q), s.mi('DECAL_grime'))]); s.duv.append(uv[Q].reshape(-1, 2)); s.v.append(np.asarray(G, float).reshape(-1, 3)); s.n += n * m
    def streak(s, top, across, down, w, h, col, n=None):
        """flat decal hanging from `top` (centre of its upper edge); n = outward normal, used only to face it the right way"""
        t, a, d = A(*top), unit(A(*across)), unit(A(*down)); G = np.array([[t + a * w * i + d * h * j for j in (0, .5, 1)] for i in (-.5, .5)]); nn = np.cross(a, d); s.decal(G, col, flip=n is not None and np.dot(nn, A(*n)) < 0, fu=RV.random() < .5)
    def grid(s, G, mat, flip=False):
        """G: (n, m, 3) points"""
        if LOD: G = G[np.unique(np.r_[np.arange(0, G.shape[0], LOD + 1), G.shape[0] - 1])] if G.shape[0] > 6 else G; G = G[:, np.unique(np.r_[np.arange(0, G.shape[1], LOD + 1), G.shape[1] - 1])] if G.shape[1] > 6 else G
        n, m = G.shape[:2]; k = np.arange(n * m).reshape(n, m); Q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); s.add(G, Q[:, ::-1] if flip else Q, None, mat)
    def blocks(s, rects, f, names, nu=4, nv=3, joint=.012, bulge=.03, rough=.018, back=.05, nscale=5., flip=False, draft=.035, weights=None, weather=None):
        """Dressed stones. rects (N,4) = u0,u1,v0,v1 on a surface; f(u, v, d) -> xyz with d = height out of the surface."""
        r = np.asarray(rects, float)
        if not len(r): return
        if LOD: nu, nv = 1, 1
        N = len(r); t = (lambda n: A(0, 1)) if LOD > 1 else (lambda n: np.r_[0, 0, np.linspace(0, 1, n + 1)[1:-1], 1, 1]); tu, tv = t(nu), t(nv); L = (r[:, 1] - r[:, 0]); H = (r[:, 3] - r[:, 2])
        j = joint / 2; U = r[:, 0, None] + j + (L[:, None] - 2 * j) * tu; W = r[:, 2, None] + j + (H[:, None] - 2 * j) * tv
        # second ring sits a drafted margin inside the edge
        if nu > 2: U[:, 2] = U[:, 1] + np.minimum(draft, L * .15); U[:, -3] = U[:, -2] - np.minimum(draft, L * .15)
        if nv > 2: W[:, 2] = W[:, 1] + np.minimum(draft, H * .2); W[:, -3] = W[:, -2] - np.minimum(draft, H * .2)
        nU, nW = len(tu), len(tv); UU = np.broadcast_to(U[:, :, None], (N, nU, nW)); VV = np.broadcast_to(W[:, None, :], (N, nU, nW)); D = np.zeros((N, nU, nW)); inn = np.zeros((nU, nW)); inn[2:-2, 2:-2] = 1; inn = inn if not LOD else np.full((nU, nW), .7)
        seed = R.random((N, 1, 1)) * 50; ns = fbm(np.stack([UU * nscale + seed, VV * nscale, seed + 0 * UU], -1), 3)
        tilt = (R.random((N, 1, 1)) - .5) * bulge * .5; D = D + inn * (bulge * (.75 + .5 * R.random((N, 1, 1))) + rough * 1.6 * ns + tilt * (tu[None, :, None] - .5) * 2) + (1 - inn) * (rough * .25 * ns + (R.random((N, 1, 1)) - .5) * rough * .5)
        if LOD > 1: D[:] = bulge * .6
        edge = np.zeros((nU, nW), bool); edge[0] = edge[-1] = True; edge[:, 0] = edge[:, -1] = True; D[:, edge] = -back if LOD < 2 else D[:, edge]
        V = f(UU, VV, D).reshape(-1, 3); k = np.arange(nU * nW).reshape(nU, nW); Q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
        V0 = V.reshape(N, nU, nW, 3)[0]; a, b, c, e = (V0[1, 1], V0[-2, 1], V0[-2, -2], V0[1, -2]) if LOD < 2 else (V0[0, 0], V0[1, 0], V0[1, 1], V0[0, 1]); z1 = lambda M: M[:1, 1:2, 1:2]; g = f(z1(UU), z1(VV), z1(D) * 0 + 1.) - f(z1(UU), z1(VV), z1(D) * 0)
        if np.dot(np.cross(c - a, e - b), g.ravel()) < 0: Q = Q[:, ::-1]
        o = np.arange(N) * nU * nW; m = R.choice(len(names), N, p=weights)
        if weather is not None:  # wet and mossy stones gather in vertical runs
            uc, vc = r[:, :2].mean(1), r[:, 2:].mean(1); a = fbm(np.stack([uc * .55 + 3, vc * .13, uc * 0 + weather], -1), 3); b = fbm(np.stack([uc * .35 + 30, vc * .3, uc * 0 + weather], -1), 3); names = list(names) + ['T_concrete_worn__wet', 'T_concrete_worn__moss']; g = R.random(N); m = np.where((a > .12) & (g < .85), len(names) - 2, m); m = np.where((b > .27) & (g > .4), len(names) - 1, m)
        ids = np.array([s.mi(x) for x in names])[m]
        s.add(V, (Q[None] + o[:, None, None]).reshape(-1, 4), None, np.repeat(ids, len(Q)))
    def build(s, name, deg=38):
        V = np.concatenate(s.v); nq = sum(len(x) for x in s.q); q = np.concatenate(s.q + s.dq) if s.q else np.zeros((0, 5), int); t = np.concatenate(s.t) if s.t else np.zeros((0, 4), int); me = bpy.data.meshes.new(name); nl = len(q) * 4 + len(t) * 3
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(nl); me.loops.foreach_set('vertex_index', np.r_[q[:, :4].ravel(), t[:, :3].ravel()].astype(np.int32)); me.polygons.add(len(q) + len(t))
        st = np.r_[np.arange(len(q)) * 4, len(q) * 4 + np.arange(len(t)) * 3]; me.polygons.foreach_set('loop_start', st.astype(np.int32)); me.polygons.foreach_set('material_index', np.r_[q[:, 4], t[:, 3]].astype(np.int32)); me.update(calc_edges=True); me.validate(clean_customdata=False)
        for m in s.m: me.materials.append(mats(m))
        o = link(bpy.data.objects.new(name, me)); me.shade_smooth(); smooth_angle(o, deg); uv_fast(o)
        if s.dq: uv = me.uv_layers['UVMap']; U = np.empty(nl * 2, np.float32); uv.data.foreach_get('uv', U); D = np.concatenate(s.duv); U[nq * 8:nq * 8 + len(D) * 2] = D.ravel(); uv.data.foreach_set('uv', U)
        return o

def uv_fast(o):
    me = o.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    n = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', n); n = np.abs(n.reshape(-1, 3)); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); ax = np.repeat(np.argmax(n, 1), lt); c = V[vi]
    U = np.where(ax[:, None] == 0, c[:, [1, 2]], np.where(ax[:, None] == 1, c[:, [0, 2]], c[:, [0, 1]])); U = np.round(U * 256) / 256; uv.data.foreach_set('uv', U.astype(np.float32).ravel())

def earclip(P):
    from mathutils.geometry import tessellate_polygon
    T = np.array(tessellate_polygon([[Vector((x, y, 0)) for x, y in P]])); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; neg = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0; T[neg] = T[neg][:, ::-1]; return T
def chamf(P, c):
    P = np.asarray(P, float); n = len(P)
    if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0: P = P[::-1]
    if LOD and (LOD > 1 or c < .02): return P
    o = []
    for i in range(n):
        a, b, d = P[i - 1], P[i], P[(i + 1) % n]; e, f = a - b, d - b; le, lf = np.linalg.norm(e), np.linalg.norm(f); cr = -(e[0] * f[1] - e[1] * f[0]); k = min(c, le * .45, lf * .45)
        if cr > 0: o += [b + e / le * k, b + f / lf * k]
        else: o.append(b)
    return np.array(o)
def secI(h, b, tf, tw, c=.004): return chamf([(-b/2, -h/2), (b/2, -h/2), (b/2, -h/2+tf), (tw/2, -h/2+tf), (tw/2, h/2-tf), (b/2, h/2-tf), (b/2, h/2), (-b/2, h/2), (-b/2, h/2-tf), (-tw/2, h/2-tf), (-tw/2, -h/2+tf), (-b/2, -h/2+tf)], c)
def secC(h, b, t, x=0., sgn=1, c=.004):
    """channel: web outer face at a = x, flanges go towards -sgn"""
    return chamf([(x, -h/2), (x, h/2), (x - sgn*b, h/2), (x - sgn*b, h/2-t), (x - sgn*t, h/2-t), (x - sgn*t, -h/2+t), (x - sgn*b, -h/2+t), (x - sgn*b, -h/2)], c)
def secL(a, b, t, x=0, y=0, sx=1, sy=1, c=.003): return chamf([(x, y), (x + sx*a, y), (x + sx*a, y + sy*t), (x + sx*t, y + sy*t), (x + sx*t, y + sy*b), (x, y + sy*b)], c)
def secR(w, h, c=.004): return chamf([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], c)
RAIL = np.array([(-.075, -.172), (.075, -.172), (.036, -.04), (.036, 0), (-.036, 0), (-.036, -.04)]) if LOD else np.array([(-.075, -.172), (.075, -.172), (.075, -.161), (.02, -.146), (.0085, -.13), (.0085, -.052), (.03, -.04), (.036, -.036), (.036, -.008), (.028, -.001), (0, 0), (-.028, -.001), (-.036, -.008), (-.036, -.036), (-.03, -.04), (-.0085, -.052), (-.0085, -.13), (-.02, -.146), (-.075, -.161)])

def bake_one(o, helpers=(), samples=32, lamps=False, ground=None, galb=.36, lamp_gain=1., smooth_iters=2):
    """Bake one node alone, with optional helper objects and a neutral ground plane so undersides are not lit from below."""
    keep = {o, *helpers}; hid = [x for x in bpy.context.scene.objects if x not in keep and x.type == 'MESH']
    for x in hid: x.hide_render = True
    g = None
    if ground is not None: g = box('G', (400, 400, .1), (0, 0, ground), kit.mat('ground_tmp', (galb, galb * .9, galb * .75), 1))
    bake_light([o], samples=samples, lamps=lamps, sky=True, lamp_gain=lamp_gain, smooth_iters=smooth_iters)
    a = o.data.color_attributes[kit.BAKE_ATTR]; C = np.empty(len(o.data.vertices) * 4, np.float32); a.data.foreach_get('color', C); C[3::4] = np.clip(C[3::4], 0, 1) ** .78; a.data.foreach_set('color', C)
    if g: bpy.data.objects.remove(g)
    for x in hid: x.hide_render = False
def solo(*names):
    for x in bpy.context.scene.objects:
        if x.type == 'MESH': x.hide_render = x.name not in names and (x.parent is None or x.parent.name not in names)

def wrap(objs):
    """Parent every mesh to an empty carrying the public node name, so quantisation offsets live on the child and survive AssetLibrary.part()."""
    out = []
    for o in objs:
        n = o.name; o.name = n + '_mesh'; o.data.name = n + '_mesh'; e = link(bpy.data.objects.new(n, None)); o.parent = e
        for k in list(o.keys()):
            if isinstance(o[k], (int, float)): e[k] = o[k]; del o[k]
        out += [e, o]
    return out
