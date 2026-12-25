"""veg_trees: eleven Indian trees, three hand-built LODs each. Needs blender/out/veg_trees_tex (run veg_trees_tex.py first).
Usage: python3 blender/assets/veg_trees.py [names,comma] [--draft]. Then: node blender/assets/veg_trees_pack.mjs
Skeleton: space colonisation towards leaf clumps, pipe-model radii. Leaves: twig cards + arched single leaves. Normals point out of the leaf clump.
COLOR_0 = (0,0,0, sky visibility) from a voxel light march through the crown. UV2 = (bend 0..1, phase per leaf)."""
import sys, json; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
TEX = f'{OUT}/veg_trees_tex'; CELL = json.load(open(f'{TEX}/cells.json')); DRAFT = '--draft' in sys.argv; NAMES = [a for a in sys.argv[1:] if not a.startswith('--')]
nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); Z = np.array([0, 0, 1.])

class Tree:
    def __init__(s, seed): s.R = np.random.default_rng(seed); s.P = []; s.par = []; s.rad = None; s.clump = np.zeros((0, 4)); s.tile = (.5, 1.); s.wood = [[], []]; s.leaf = [[], []]; s.extra = []
    def node(s, p, par): s.P.append(np.asarray(p, float)); s.par.append(par); return len(s.P) - 1
    def line(s, pts, par=-1, step=.4):
        """Append a polyline as nodes; returns the last index."""
        pts = [np.asarray(p, float) for p in pts]
        if par < 0: par = s.node(pts[0], -1)
        for a, b in zip(pts, pts[1:]):
            n = max(1, round(np.linalg.norm(b - a) / step)); 
            for i in range(1, n + 1): par = s.node(a + (b - a) * i / n, par)
        return par
    def curve(s, pts, par=-1, step=.4, jit=.0):
        """Catmull-Rom through control points."""
        p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
        for i in range(1, len(p) - 2):
            for t in np.linspace(0, 1, 6)[:-1]: a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        o.append(p[-2]); o = np.array(o); o[1:] += s.R.normal(0, jit, (len(o) - 1, 3)); return s.line(o, par, step)
    def colonise(s, A, di=6., dk=.7, step=.4, trop=(0, 0, .1), jit=.12, it=140, frm=0):
        A = np.asarray(A); best = np.full(len(A), 1e9); who = np.zeros(len(A), int); alive = np.ones(len(A), bool); new = list(range(frm, len(s.P))); kids = {}
        for _ in range(it):
            if new: Q = np.array([s.P[i] for i in new]); D = np.linalg.norm(A[:, None] - Q[None], axis=2); k = D.argmin(1); d = D[np.arange(len(A)), k]; b = d < best; best[b] = d[b]; who[b] = np.array(new)[k[b]]; alive &= best > dk
            act = alive & (best < di)
            if not act.any(): break
            new = []; dirs = nrm(A[act] - np.array(s.P)[who[act]]); w = who[act]
            for n in np.unique(w):
                d = dirs[w == n].mean(0); g = s.P[n] - s.P[s.par[n]] if s.par[n] >= 0 else Z; d = nrm(nrm(d) + .35 * nrm(g) + np.array(trop) + s.R.normal(0, jit, 3)); q = s.P[n] + d * step
                if any(np.linalg.norm(q - s.P[c]) < step * .4 for c in kids.get(n, ())): alive[(who == n) & alive] = False; continue
                m = s.node(q, n); kids.setdefault(n, []).append(m); new.append(m)
            if not new: break
    def finish(s, R0, tip=.007, smooth=2, sag=0., collar=True):
        P = np.array(s.P); par = np.array(s.par); n = len(P); kids = [[] for _ in range(n)]
        for i in range(n):
            if par[i] >= 0: kids[par[i]].append(i)
        cnt = np.array([0 if k else 1 for k in kids], float)
        for i in range(n - 1, 0, -1): 
            if par[i] >= 0: cnt[par[i]] += cnt[i]
        root = cnt[par < 0].max(); e = math.log(max(root, 3)) / math.log(R0 / tip); s.cnt = cnt; r = tip * cnt ** (1 / e)
        main = np.array([max(k, key=lambda c: cnt[c]) if k else -1 for k in kids])
        # taper along unbranched runs
        dep = np.zeros(n); 
        for i in range(n): 
            if par[i] >= 0: dep[i] = dep[par[i]] + np.linalg.norm(P[i] - P[par[i]])
        for i in range(n - 1, -1, -1):
            if main[i] >= 0: r[i] = max(r[i], r[main[i]] * 1.012)
        for i in range(n):      # collars: a limb leaves its parent thick and settles to its own size
            if collar and par[i] >= 0 and r[par[i]] > r[i]: st = np.linalg.norm(P[i] - P[par[i]]); r[i] += (r[par[i]] - r[i]) * (.80 if main[par[i]] == i else .42) ** (st / (.12 + 1.1 * r[par[i]]))
        for _ in range(smooth):
            Q = P.copy()
            for i in range(n):
                if par[i] >= 0 and main[i] >= 0 and P[i][2] > .3: Q[i] = P[i] * .5 + .25 * (P[par[i]] + P[main[i]])
            P = Q
        s.P, s.par, s.rad, s.main, s.kids, s.dep = P, par, r, main, kids, dep; s.maxdep = dep.max(); s.bend = np.clip((dep / s.maxdep), 0, 1) ** 1.6 * .55; s.dirn = nrm(np.array([P[i] - P[par[i]] if par[i] >= 0 else (P[main[i]] - P[i] if main[i] >= 0 else Z) for i in range(n)])); return s
    # ---- mesh pieces: (verts, faces, uv, uv2, normals or None)
    def chains(s, rmin):
        starts = [i for i in range(len(s.P)) if s.par[i] < 0 or s.main[s.par[i]] != i]
        for a in starts:
            if s.rad[a] < rmin and s.par[a] >= 0: continue
            c = [] if s.par[a] < 0 else [s.par[a]]; i = a
            while i >= 0 and (s.rad[i] >= rmin * .8 or len(c) < 2): c.append(i); i = s.main[i]
            if len(c) >= 2: yield c, s.par[a] < 0
    def build_wood(s, lod, rmin, sides, tol, flare=None, vscale=1., maxseg=1.2, base_rows=True):
        for c, root in s.chains(rmin):
            P = s.P[c]; r = s.rad[c].copy(); b = s.bend[c].copy()
            if not root: r[0] = min(r[0], r[1] * 1.25); P[0] = P[0] + (P[1] - P[0]) * min(.6, max(0, (s.rad[c[0]] - r[0])) / max(np.linalg.norm(P[1] - P[0]), 1e-3) * .8)
            keep = [0]; last = 0      # drop points on straight thin runs
            for i in range(1, len(P) - 1):
                d0 = nrm(P[i] - P[last]); d1 = nrm(P[i + 1] - P[i]); L = np.linalg.norm(P[i + 1] - P[last])
                if d0 @ d1 < 1 - tol or L > maxseg * (1 + 6 * r[i]) or r[last] / max(r[i], 1e-4) > 1.35: keep.append(i); last = i
            keep.append(len(P) - 1); P = P[keep]; r = r[keep]; b = b[keep]; r[-1] *= .55
            if root and flare and base_rows:   # extra rings through the root flare
                h = [-.15, 0, .08, .2, .4, .7, 1.1] if lod == 0 else [-.1, .1, .5]; k = [i for i in range(len(P)) if P[i][2] > h[-1] + .3]; d = nrm(P[k[0]] - P[0]); P = np.vstack([[P[0] + d * x for x in h], P[k]]); r = np.r_[[r[0]] * len(h), r[k]]; b = np.r_[[0] * len(h), b[k]]
            s.tube(lod, P, r, b, sides, flare if root else None)
    def tube(s, lod, P, r, b, sides, flare=None, phase=0., cap=False):
        n = max(3, next(k for lim, k in sides if r.max() >= lim)); T = nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T[0], [.31, .95, .05])); uv = []; V = []; N = []; a = np.linspace(0, 2 * np.pi, n + 1); rep = max(1, round(2 * math.pi * r.max() / s.tile[0])); v = 0
        for i in range(len(P)):
            u = nrm(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); rr = np.full(n + 1, r[i])
            if flare: 
                amp, h, lobes, flute, seedp = flare; z = max(P[i][2], 0); f = math.exp(-z / h); lob = .5 + .5 * np.cos(a * lobes + seedp + .6 * np.sin(2 * a)); rr = r[i] * (1 + amp * f * (.45 + 1.1 * lob ** 2) + flute * (np.cos(a * (lobes + 2) + 1.7 + z * .35) * .6 + np.cos(a * (lobes * 2 - 1) + z * .5) * .4)); rr[-1] = rr[0]
            if i: v += np.linalg.norm(P[i] - P[i - 1]) / max(2 * math.pi * max(r[i], r.max() * .25) / rep * s.tile[1], .02)
            d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; V.append(P[i] + d * rr[:, None]); N.append(d); uv.append(np.c_[a / (2 * np.pi) * rep, np.full(n + 1, v)])
        m = n + 1; V = np.vstack(V); F = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(P) - 1) for k in range(n)]
        if flare: g = np.zeros_like(V); f = np.array(F); fn = np.cross(V[f[:, 2]] - V[f[:, 0]], V[f[:, 3]] - V[f[:, 1]]); [np.add.at(g, f[:, k], fn) for k in range(4)]; g[0::m] += g[m - 1::m]; g[m - 1::m] = g[0::m]; NN = nrm(g)
        else: NN = np.vstack(N)
        s.wood[lod].append((V, F, np.vstack(uv), np.c_[np.repeat(b, m), np.full(len(V), phase)], NN))
    def outward(s, p, k=.55):
        """Direction out of the crown, mixed with out of the nearest leaf clump: gives lobed shading."""
        o = nrm((p - s.cc) / s.cr); 
        if len(s.clump): D = np.linalg.norm(p[:, None] - s.clump[None, :, :3], axis=2) / s.clump[None, :, 3]; o = nrm(o * (1 - k) + k * nrm(p - s.clump[D.argmin(1), :3]))
        return o
    def cards(s, lod, cell, pos, d, face, size, bend, wid=1., curl=.12, seg=1, fold=.0, nmix=.68, bendgain=.35):
        """Leaf cards: base at pos, growing along d, plane normal near face. seg>1 gives an arched folded strip (single real leaves)."""
        c = CELL[cell]; n = len(pos); d = nrm(d); si = nrm(np.cross(d, face)); no = np.cross(si, d); out = s.outward(pos + d * (c['h'] * size)[:, None] * .5); fl = np.sum(no * out, 1) < 0; no[fl] *= -1; si[fl] *= -1     # front face looks outward (si x d = no)
        H = c['h'] * size; W = c['w'] * size * wid; ph = s.R.random(n); xs = (-1, 1) if fold == 0 else (-1, 0, 1); rows = []; uv = []; b = []; nn = []; tw = s.R.normal(0, .12, n)
        for j in range(seg + 1):
            t = j / seg
            for x in xs: rows.append(pos + d * (H * t)[:, None] + si * (W * .5 * x)[:, None] - Z * (H * curl * t * t)[:, None] + no * ((abs(x) * fold * W * .5) + (x * tw * W * (t - .5) if fold == 0 else 0))[:, None]); uv.append((c['u0'] + (c['u1'] - c['u0']) * (x * .5 + .5), c['v0'] + (c['v1'] - c['v0']) * t)); b.append(t); nn.append(nrm(no * (1 - nmix) + out * nmix + (si * x * .28 + d * (t - .4) * .25)))
        k = len(rows); V = np.stack(rows, 1).reshape(-1, 3); N = np.stack(nn, 1).reshape(-1, 3); m = len(xs); q = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(seg) for i in range(m - 1)]
        F = (np.array(q)[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4); UV = np.tile(np.array(uv), (n, 1)); B = np.clip(bend[:, None] + np.array(b)[None] * bendgain, 0, 1).ravel(); s.leaf[lod].append((V, F, UV, np.c_[B, np.repeat(ph, k)], N))
    def sites(s, n, rmax, tipbias=1.):
        """Random points along thin twigs: positions, twig direction, bend."""
        i = np.where((s.rad < rmax) & (s.par >= 0))[0]; w = 1. / s.cnt[i] ** tipbias; w /= w.sum(); k = s.R.choice(i, n, p=w); t = s.R.random(n)[:, None]; return s.P[s.par[k]] * (1 - t) + s.P[k] * t, s.dirn[k], s.bend[k]
    def foliage(s, lod, A, B, L, n, rmax, size, droop=.15, spread=.8, up=.6, real=None, nreal=0, rsize=1.3, **kw):
        R = s.R; nb = int(n * kw.pop('mixb', .5)); na = n - nb; var = kw.pop('var', .22); curl = kw.pop('curl', .12)
        for cell, m, sg in ((A, na, 1), (B, nb, 1)):
            if m <= 0: continue
            p, d, b = s.sites(m, rmax); o = s.outward(p); d = nrm(d * .8 + o * .45 + R.normal(0, spread, (m, 3)) * .75 - Z * droop); f = nrm(o * .5 + Z * up + R.normal(0, .55, (m, 3))); H = size * R.uniform(1 - var, 1 + var, m); p = p - d * (H * CELL[cell]['h'] * .1)[:, None]; s.cards(lod, cell, p, d, f, H, b, curl=curl, seg=sg, **{k: v for k, v in kw.items() if k != 'rseg'})
        if nreal:   # single modelled leaves on the outer, lower crown where the eye gets close
            p, d, b = s.sites(nreal, rmax * .7, 1.3); o = s.outward(p); d = nrm(d * .5 + o * .8 + R.normal(0, .5, (nreal, 3)) - Z * droop * 1.6); s.cards(lod, L, p + o * size * .12, d, nrm(Z + o * .4 + R.normal(0, .35, (nreal, 3))), rsize * R.uniform(.8, 1.2, nreal), b, curl=.28, seg=kw.get('rseg', 3), fold=.35, nmix=.45)
    def crown(s):
        """Set crown centre and radii from the thin twigs."""
        q = s.P[s.rad < np.quantile(s.rad, .6)]; lo, hi = np.quantile(q, .03, 0), np.quantile(q, .97, 0); s.cc = (lo + hi) / 2 - Z * (hi[2] - lo[2]) * .18; s.cr = np.maximum((hi - lo) / 2, .5) * [1, 1, 1.25]

def clumps(R, n, c, r, size, zmin=-.6, flat=1., shell=(.62, .95), minsep=.75, phi=None):
    """Leaf clump centres spread over an ellipsoid shell. Returns (x, y, z, radius)."""
    o = []; c = np.array(c, float); r = np.array(r, float); t = 0
    while len(o) < n and t < 4000:
        t += 1; d = nrm(R.normal(size=3)); 
        if d[2] < zmin: continue
        q = c + d * r * R.uniform(*shell); z = size * R.uniform(.75, 1.25)
        if all(np.linalg.norm(q - p[:3]) > minsep * (z + p[3]) * (1 - t / 6000) for p in o): o.append((*q, z))
    return np.array(o)
def fill(R, C, per, flat=.75, hollow=.35):
    """Attractors inside clumps, denser near each clump's surface."""
    o = []
    for x, y, z, r in C: n = max(4, int(per * r ** 2)); d = nrm(R.normal(size=(n, 3))); o.append(np.array([x, y, z]) + d * (r * R.uniform(hollow, 1, (n, 1)) ** .6) * [1, 1, flat])
    return np.vstack(o)

S0 = ((.35, 22), (.16, 14), (.08, 9), (.035, 6), (.016, 4), (0, 3)); S1 = ((.3, 9), (.12, 6), (.04, 4), (0, 3))
# ---------------------------------------------------------------- species
def neem(seed, H=12.5, spread=5.3, bole=3., R0=.34, lean=.5, nc=38):
    t = Tree(seed); R = t.R; l = R.normal(0, lean, 2); e = t.curve([(0, 0, -.15), (l[0] * .25, l[1] * .25, bole * .5), (l[0] * .7, l[1] * .6, bole), (l[0], l[1], bole + H * .14)], jit=.02)
    cz = bole + (H - bole) * .5; t.clump = clumps(R, nc, (l[0], l[1], cz), (spread, spread, (H - bole) * .52), spread * .235, -.6, minsep=.8, shell=(.5, 1.)); t.colonise(fill(R, t.clump, 30), di=5, dk=.55, step=.38, trop=(0, 0, .18), frm=max(2, e - 6)); t.finish(R0, .008, sag=.1); t.crown()
    fl = (.65, .45, 5, .05, seed); t.build_wood(0, .011, S0, .02, fl); t.build_wood(1, .035, S1, .06, fl)
    t.foliage(0, 'neemA', 'neemB', 'neemL', 5600, .025, .86, droop=.3, up=.25, nreal=420, rsize=1.15); t.foliage(1, 'neemA', 'neemB', 'neemL', 1750, .04, 1.3, droop=.3, up=.25, mixb=.8); return t, 'fissure'
def tamarind(seed):
    t = Tree(seed); R = t.R; e = t.curve([(0, 0, -.15), (.1, .05, 1.2), (.05, .2, 2.4)], jit=.02); a0 = 0
    for k in range(4): a = a0 + k * 1.57 + R.normal(0, .3); t.curve([t.P[e], (1.0 * math.cos(a), 1.0 * math.sin(a), 3.6), (2.4 * math.cos(a), 2.4 * math.sin(a), 5.2), (3.4 * math.cos(a), 3.4 * math.sin(a), 7.0)], e, jit=.05)
    t.clump = np.vstack([clumps(R, 44, (0, 0, 7.0), (7.3, 7.3, 6.2), 1.75, -.42, minsep=.68), clumps(R, 14, (0, 0, 5.2), (7.6, 7.6, 2.2), 1.5, -.9, minsep=.7)]); t.colonise(fill(R, t.clump, 17), di=6, dk=.75, step=.45, trop=(0, 0, .02), frm=e); t.finish(.58, .008); t.crown()
    fl = (.55, .55, 6, .07, 1.); t.build_wood(0, .013, S0, .025, fl); t.build_wood(1, .05, S1, .07, fl)
    t.foliage(0, 'tamarindA', 'tamarindB', 'tamarindL', 8300, .035, 1.55, droop=.5, nreal=300, rsize=2.2, mixb=.6); t.foliage(1, 'tamarindA', 'tamarindB', 'tamarindL', 1900, .06, 2.7, droop=.45, mixb=1.)
    p, d, b = t.sites(300, .02); t.cards(0, 'tam_podL', p, nrm(-Z + R.normal(0, .18, (300, 3))), R.normal(size=(300, 3)), R.uniform(1.2, 1.7, 300), b, curl=0, bendgain=.3); return t, 'fissure'
def banyan(seed):
    t = Tree(seed); t.tile = (1., 1.); R = t.R; e = t.curve([(0, 0, -.15), (.1, .0, 1.4), (.15, .1, 2.8)], jit=.02); tips = []
    for k in range(6): a = k * 1.047 + R.normal(0, .22); h = R.uniform(.85, 1.2); tips.append(t.curve([t.P[e], (1.4 * math.cos(a), 1.4 * math.sin(a), 4.0 * h), (4.2 * math.cos(a + .1), 4.2 * math.sin(a + .1), 5.7 * h), (7.4 * math.cos(a + .05), 7.4 * math.sin(a + .05), 6.6 * h)], e, jit=.08))
    t.clump = np.vstack([clumps(R, 46, (0, 0, 7.2), (10.6, 10.2, 6.6), 2.3, -.25, minsep=.66, shell=(.7, .97)), clumps(R, 14, (0, 0, 9), (5.5, 5.5, 4), 2.0, .1, minsep=.7)]); t.colonise(fill(R, t.clump, 9.5), di=7, dk=1.0, step=.6, trop=(0, 0, .05), frm=e); t.finish(1.15, .011); t.crown()
    fl = (.6, .8, 7, .14, 2.); t.build_wood(0, .032, ((.6, 30), (.35, 16), (.16, 10), (.08, 7), (.04, 5), (0, 4)), .045, fl, maxseg=2.2); t.build_wood(1, .13, S1, .1, fl)
    t.foliage(0, 'banyanA', 'banyanB', 'banyanL', 6600, .06, 1.75, droop=.12, up=.8, nreal=480, rsize=1.9, mixb=.62); t.foliage(1, 'banyanA', 'banyanB', 'banyanL', 1850, .09, 2.9, mixb=1., droop=.1)
    ok = [i for i in range(len(t.P)) if .05 < t.rad[i] < .45 and 3 < t.P[i][2] < 8.5 and np.linalg.norm(t.P[i][:2]) > 1.7]; pil = 0
    for q in R.permutation(ok)[:46]:   # aerial roots: pillars that reached the ground, and hanging bundles
        p = t.P[q] - Z * t.rad[q] * .6; far = np.linalg.norm(p[:2])
        if pil < 11 and far > 2.4 and all(np.linalg.norm(p[:2] - x) > 1.3 for x in t.extra):
            pil += 1; t.extra.append(p[:2]); r = R.uniform(.05, .17)
            for k in range(1 + int(R.random() < .7)): 
                o = R.normal(0, .12 * k, 2); z = np.linspace(p[2], -.12, 9); w = np.c_[p[0] + o[0] + np.cumsum(R.normal(0, .035, 9)), p[1] + o[1] + np.cumsum(R.normal(0, .035, 9)), z]; w[0] = p; rr = r * (.55 if k else 1) * (1 + .5 * np.exp(-(p[2] - z) / .4) + .9 * np.exp(-z.clip(0) / .3)); t.tube(0, w, rr, np.linspace(t.bend[q], 0, 9), S0); 
                if k == 0: t.tube(1, w[[0, 1, 4, 7, 8]], rr[[0, 1, 4, 7, 8]], np.linspace(t.bend[q], 0, 5), ((0, 4),))
        else:
            for k in range(R.integers(2, 5)):
                L = min(R.uniform(.7, 3.6), p[2] - .6); m = 5; g = np.linspace(0, 1, m); w = np.c_[p[0] + R.normal(0, .1) * g ** .5 + np.r_[0, np.cumsum(R.normal(0, .03, m - 1))], p[1] + R.normal(0, .1) * g ** .5 + np.r_[0, np.cumsum(R.normal(0, .03, m - 1))], p[2] - L * g]; t.tube(0, w, R.uniform(.012, .028) * (1 - .7 * g), t.bend[q] + g * .3, ((0, 3),), phase=R.random())
    for k in range(13):   # roots fused down the trunk
        a = k * .483 + R.normal(0, .15); z = np.array([3.0, 2.3, 1.5, .8, .3, -.1]); rr = 1.13 * (1 + .55 * np.exp(-z.clip(0) / .8) * .8) * np.array([.72, .92, 1, 1, 1, 1]); aa = a + np.cumsum(R.normal(0, .06, 6)); t.tube(0, np.c_[.1 + rr * np.cos(aa), rr * np.sin(aa), z], R.uniform(.05, .12) * np.array([.7, .9, 1, 1.1, 1.4, 1.9]), z * 0, S0)
    return t, 'smooth'
def prosopis(seed, H=5.4, spread=4.2, stems=4, nc=24):
    t = Tree(seed); t.tile = (.22, 1.); R = t.R; C = clumps(R, nc, (.2, 0, H * .62), (spread, spread, H * .36), spread * .23, -.3, minsep=.72, shell=(.55, 1.)); root = t.node((0, 0, -.12), -1); base = t.node((0, 0, .1), root)
    for k in range(stems): a = k * 6.283 / stems + R.normal(0, .4); q = spread * R.uniform(.22, .4); t.curve([t.P[base], (.12 * math.cos(a) + .1 * q * math.cos(a), .12 * math.sin(a) + .1 * q * math.sin(a), H * .12), (q * .6 * math.cos(a + .4), q * .6 * math.sin(a + .4), H * .28), (q * 1.1 * math.cos(a), q * 1.1 * math.sin(a), H * .45)], base, step=.25, jit=.05)
    t.clump = C; t.colonise(fill(R, C, 34, .6), di=3.6, dk=.42, step=.27, trop=(0, 0, .02), jit=.3, frm=2); t.finish(.17 * H / 5, .0055, smooth=1); t.crown()
    fl = (.5, .25, 4, .08, 1.); t.build_wood(0, .0062, ((.35, 22), (.1, 11), (.05, 8), (.022, 5), (0, 3)), .035, fl, maxseg=.8); t.build_wood(1, .022, S1, .09, fl)
    t.foliage(0, 'prosopisA', 'prosopisB', 'prosopisL', 3600, .015, .82, droop=.5, up=.3, nreal=420, rsize=1.3); t.foliage(1, 'prosopisA', 'prosopisB', 'prosopisL', 1600, .02, 1.2, droop=.45, up=.3, mixb=.85)
    p, d, b = t.sites(700, .03, .6); s = nrm(np.cross(d, R.normal(size=(700, 3)))); q = nrm(np.cross(d, s)); L = R.uniform(.03, .065, 700)[:, None]; r = .004     # thorns: thin blades standing off the twigs
    V = np.stack([p - d * r, p + d * r, p + s * L + d * L * .3], 1).reshape(-1, 3); t.wood[0].append((V, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(700)], np.tile([(.1, .1), (.12, .1), (.11, .3)], (700, 1)), np.c_[np.repeat(b, 3), np.zeros(2100)], np.repeat(q, 3, 0))); return t, 'fissure'
def teak(seed):
    t = Tree(seed); R = t.R; top = t.curve([(0, 0, -.15), (.08, .02, 3), (-.05, .12, 6), (.12, .05, 9), (.1, .2, 12), (.2, .1, 14.6)], jit=.02); P = np.array(t.P); C = clumps(R, 38, (.1, .1, 10.6), (4.0, 4.0, 5.4), .98, -.85, minsep=.6, shell=(.5, 1.)); t.clump = C; low = int(np.argmax(P[:, 2] > 5.4)); t.colonise(fill(R, C, 26, .8), di=3.4, dk=.6, step=.35, trop=(0, 0, .3), jit=.1, frm=low); t.finish(.23, .011); t.crown()
    fl = (.75, .4, 5, .06, 0.); t.build_wood(0, .011, S0, .02, fl); t.build_wood(1, .03, S1, .06, fl); n = 1300
    p, d, b = t.sites(n, .03); a = R.uniform(0, 6.283, n); side = np.c_[np.cos(a), np.sin(a), R.uniform(-.7, .25, n)]; keep = (np.sin(p[:, 0] * 1.3 + 1) + np.sin(p[:, 1] * 1.7) + np.sin(p[:, 2] * 1.1) + R.normal(0, .6, n)) > -.35; p, d, b, side = p[keep], d[keep], b[keep], side[keep]; m = len(p)   # patchy leaf fall
    t.cards(0, 'teakL', p, nrm(side + d * .4 - Z * .35), nrm(Z + R.normal(0, .3, (m, 3))), R.uniform(.75, 1.25, m), b, curl=.35, seg=3, fold=.22, nmix=.4)
    k = m // 2; j = R.choice(m, k); t.cards(0, 'teakA', p[j], nrm(d[j] + R.normal(0, .5, (k, 3))), R.normal(size=(k, 3)) + Z, R.uniform(.7, 1., k), b[j], nmix=.5); j = R.choice(m, min(m, 700)); k = len(j); t.cards(0, 'teakB', p[j], nrm(d[j] + R.normal(0, .5, (k, 3)) - Z * .2), R.normal(size=(k, 3)) + Z * .6, R.uniform(.75, 1.05, k), b[j], nmix=.5)
    j = R.choice(m, 1500); t.cards(1, 'teakB', p[j], nrm(d[j] + R.normal(0, .6, (1500, 3)) - Z * .25), R.normal(size=(1500, 3)) + Z * .6, R.uniform(.9, 1.35, 1500), b[j], nmix=.55)
    tips = np.array([i for i in range(len(t.P)) if t.main[i] < 0 and t.P[i][2] > 9.5]); tips = R.permutation(tips)[:110]; q = t.P[tips]; w = nrm(t.dirn[tips] * .4 + Z)
    for a in (0, 1.57): t.cards(0, 'panicleL', q, w, np.tile([math.cos(a), math.sin(a), 0], (len(q), 1)), np.full(len(q), 1.35), t.bend[tips], curl=0, nmix=.5)
    t.cards(1, 'panicleL', q, w, np.tile([1., .3, 0], (len(q), 1)), np.full(len(q), 1.6), t.bend[tips], curl=0, nmix=.5); return t, 'fissure'
def eucalyptus(seed):
    t = Tree(seed); t.tile = (1.3, 2.2); R = t.R; t.curve([(0, 0, -.15), (.2, 0, 4), (.05, .25, 8), (.45, .15, 12), (.25, .5, 16), (.5, .4, 20.5)], jit=.025); P = np.array(t.P); low = int(np.argmax(P[:, 2] > 8.2)); C = []
    for i in range(23): h = 9.5 + 12 * (i + R.uniform(0, .8)) / 23; q = (2.9 * (1 - ((h - 13.5) / 9.5) ** 2)) * R.uniform(.5, 1.25); a = i * 2.4 + R.normal(0, .3); C.append((.3 + q * math.cos(a), .3 + q * math.sin(a), h, R.uniform(.6, 1.05)))
    t.clump = np.array(C); t.colonise(fill(R, t.clump, 40, 1.1), di=4.2, dk=.5, step=.35, trop=(0, 0, .5), jit=.1, frm=low); t.finish(.25, .0065); t.crown()
    fl = (.4, .35, 4, .025, 0.); t.build_wood(0, .009, S0, .02, fl); t.build_wood(1, .024, S1, .05, fl)
    t.foliage(0, 'eucalyptusA', 'eucalyptusB', 'eucalyptusL', 3000, .015, .92, droop=1.7, spread=.45, up=0, nreal=750, rsize=1.2, nmix=.55, rseg=2); t.foliage(1, 'eucalyptusA', 'eucalyptusB', 'eucalyptusL', 1500, .03, 1.4, droop=1.6, spread=.45, up=0, mixb=.75, nmix=.6); return t, 'peel'
def gulmohar(seed):
    t = Tree(seed); R = t.R; t.tile = (.8, 1.); e = t.curve([(0, 0, -.15), (.25, .05, .9), (.1, .3, 2.1)], jit=.02)
    for k in range(5): a = k * 1.257 + R.normal(0, .25); t.curve([t.P[e], (1.1 * math.cos(a), 1.1 * math.sin(a), 3.2), (2.6 * math.cos(a + .25), 2.6 * math.sin(a + .25), 4.6), (4.4 * math.cos(a + .1), 4.4 * math.sin(a + .1), 5.7)], e, jit=.07)
    C = clumps(R, 46, (0, 0, 4.6), (6.6, 6.4, 3.7), 1.15, .06, minsep=.62, shell=(.82, 1.)); t.clump = C; t.colonise(fill(R, C, 26, .4), di=5, dk=.6, step=.4, trop=(0, 0, .06), jit=.16, frm=e); t.finish(.36, .009); t.crown()
    fl = (.9, .4, 5, .08, .5); t.build_wood(0, .011, S0, .025, fl); t.build_wood(1, .035, S1, .07, fl)
    t.foliage(0, 'gulmoharA', 'gulmoharB', 'gulmoharL', 3900, .03, 1.15, droop=.12, spread=.6, up=1.5, nreal=650, rsize=1.25, curl=.25); t.foliage(1, 'gulmoharA', 'gulmoharB', 'gulmoharL', 1650, .05, 1.65, droop=.1, spread=.6, up=1.5, mixb=.85, curl=.2)
    p, d, b = t.sites(170, .03, .7); t.cards(0, 'gul_podL', p, nrm(-Z + R.normal(0, .15, (170, 3))), R.normal(size=(170, 3)), R.uniform(.95, 1.3, 170), b, curl=0, bendgain=.25); j = np.arange(60); t.cards(1, 'gul_podL', p[j], nrm(-Z + R.normal(0, .15, (60, 3))), R.normal(size=(60, 3)), np.full(60, 1.5), b[j], curl=0); return t, 'smooth'
def pine(seed):
    t = Tree(seed); R = t.R; H = 19.; t.curve([(0, 0, -.15), (.1, .05, 5), (0, .15, 10), (.12, .1, 15), (.1, .1, H)], step=.35, jit=.012); T = np.array(t.P); z = 5.2; k0 = 0; C = []
    while z < H - .5:
        u = (z - 5.2) / (H - 5.2); n = R.integers(4, 7); a0 = R.uniform(0, 6.28); L0 = 3.9 * (1 - u) ** .75 * (.55 + .45 * min(1, u * 4)) + .5; i0 = int(np.argmin(abs(T[:, 2] - z)))
        for k in range(n):
            if R.random() < .16 * (1 - u): continue
            a = a0 + k * 6.283 / n + R.normal(0, .2); L = L0 * R.uniform(.65, 1.12); up = .15 + .75 * u; c = np.array([math.cos(a), math.sin(a), 0]); b = t.P[i0]; g = [b, b + c * L * .35 + Z * L * (up * .3 - .05), b + c * L * .75 + Z * L * (up * .55 - .06), b + c * L + Z * L * (up * .8 + .12)]; s0 = len(t.P); t.curve(g, i0, step=.32, jit=.03); own = list(range(s0, len(t.P)))
            for m in own[max(1, len(own) // 3):]:
                if R.random() < .5:
                    sd = nrm(np.cross(c, Z)) * R.choice([-1, 1]); q = t.P[m]; l = R.uniform(.35, .8) * min(1, L / 2); t.curve([q, q + (sd * .7 + c * .6) * l * .5, q + (sd * .8 + c * .9) * l + Z * l * .45], m, step=.3, jit=.02)
            C.append((*(b + c * L * .75 + Z * L * up * .6), max(.6, L * .35)))
        z += R.uniform(.62, .95)
    t.clump = np.array(C); t.finish(.3, .010, smooth=1, collar=False); t.crown(); fl = (.35, .4, 5, .03, 0.); t.tile = (.7, 1.); t.build_wood(0, .014, ((.2, 16), (.08, 9), (.035, 5), (.018, 4), (0, 3)), .02, fl); t.build_wood(1, .03, S1, .06, fl)
    tips = np.array([i for i in range(len(t.P)) if t.main[i] < 0]); n = len(tips); 
    for a in (0, 1): t.cards(0, 'pineA', t.P[tips] - t.dirn[tips] * .22, nrm(t.dirn[tips] + Z * .35), nrm(np.cross(t.dirn[tips], R.normal(size=(n, 3)))), R.uniform(1., 1.35, n), t.bend[tips], curl=.02, nmix=.6)
    m = max(0, 9000 - 2 * n - 2000); m = min(m, 4200); p, d, b = t.sites(m, .024, .5); t.cards(0, 'pineA', p, nrm(d + Z * .35 + R.normal(0, .3, (m, 3))), R.normal(size=(m, 3)), R.uniform(.8, 1.15, m), b, curl=.05, nmix=.62); m = 1300; p, d, b = t.sites(m, .024, .5); t.cards(0, 'pineB', p - d * .3, nrm(d + Z * .3 + R.normal(0, .25, (m, 3))), R.normal(size=(m, 3)) + Z * .5, R.uniform(.75, 1., m), b, curl=.05, nmix=.62)
    m = 1750; p, d, b = t.sites(m, .03, .7); t.cards(1, 'pineB', p - d * .3, nrm(d + Z * .3 + R.normal(0, .25, (m, 3))), R.normal(size=(m, 3)) + Z * .5, R.uniform(1., 1.45, m), b, curl=.05, nmix=.62); return t, 'plate'
def bamboo(seed):
    t = Tree(seed); R = t.R; t.P = [np.zeros(3)]; t.par = [-1]; B = []; nC = 44
    for k in range(nC):
        a = k * 2.399; rb = .16 * math.sqrt(k) + R.uniform(0, .08); b = np.array([rb * math.cos(a), rb * math.sin(a), 0]); L = R.uniform(11., 16.5) * (1 - .22 * (rb / 1.1)); lean = .03 + .13 * rb + R.uniform(0, .07); dv = np.array([math.cos(a + R.normal(0, .35)), math.sin(a + R.normal(0, .35)), 0]); n = 13; g = np.linspace(0, 1, n); arch = R.uniform(.12, .3)
        x = lean * g * L + arch * L * g ** 3.4; z = L * g - (arch * 1.15 * L) * g ** 4.2; P = b + dv * x[:, None] + Z * z[:, None]; P[0, 2] = -.1; r0 = R.uniform(.032, .05); r = r0 * (1 - .82 * g ** 1.3); dead = k % 11 == 5; B.append((P, r, dead))
        for lod, idx in ((0, slice(None)), (1, slice(None, None, 3))): t.tube_b(lod, P[idx], r[idx], g[idx] ** 2 * .7, 6 if lod == 0 else 3)
        if dead: continue
        par = 0
        for i in range(1, n): 
            par = t.node(P[i], par)
            if g[i] > .34: 
                for _ in range(3): c = nrm(np.r_[R.normal(size=2), .25]); l = R.uniform(.5, 1.25) * (1.15 - .5 * g[i]); q = t.node(P[i] + c * l * .55 + Z * l * .1, par); t.node(P[i] + c * l - Z * l * .22, q)
    t.finish(.04, .004, smooth=0); t.rad[:] = np.where(t.cnt <= 2, .004, .05); t.cc = np.array([0, 0, 5.]); t.cr = np.array([4.5, 4.5, 6.5]); h = t.P[:, 2]; t.bend = np.clip(h / 12, 0, 1) ** 2 * .7 + .05
    for i in np.where(t.rad < .01)[0]:
        if t.rad[t.par[i]] > .01 and i % 5 < 2: t.tube(0, np.array([t.P[t.par[i]], t.P[i], t.P[t.main[i]] if t.main[i] >= 0 else t.P[i] + .1]), np.array([.009, .006, .003]), t.bend[[t.par[i], i, i]], ((0, 3),))
    ch = clumps(R, 26, (0, 0, 8.5), (3.6, 3.6, 5.6), 1.4, -.6, minsep=.6); t.clump = ch; t.foliage(0, 'bambooA', 'bambooB', 'bambooL', 5200, .01, .95, droop=.62, spread=.55, up=.3, nreal=500, rsize=1.1, mixb=.5); t.foliage(1, 'bambooA', 'bambooB', 'bambooL', 1750, .01, 1.55, droop=.6, spread=.55, up=.3, mixb=.9)
    m = 60; a = R.uniform(0, 6.28, m); rr = R.uniform(.2, 1.25, m); p = np.c_[rr * np.cos(a), rr * np.sin(a), np.zeros(m)]; t.cards(0, 'bambooB', p, nrm(np.c_[np.cos(a), np.sin(a), R.uniform(.7, 2, m)]), R.normal(size=(m, 3)), R.uniform(.5, .9, m), np.full(m, .05), nmix=.5); return t, 'bamboo'
def tube_b(s, lod, P, r, b, n):
    """Bamboo culm: one texture repeat per internode, so nodes land every ~0.38 m; swollen node rings in LOD0 come from the normal map."""
    k = len(s.wood[lod]); s.tube(lod, P, r, b, ((0, n),)); V, F, uv, u2, N = s.wood[lod][k]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv[:, 1] = np.repeat(L / .38, n + 1); s.wood[lod][k] = (V, F, uv, u2, N)
Tree.tube_b = tube_b

SPECIES = dict(neem_a=lambda: neem(3), neem_b=lambda: neem(12, 8.6, 3.7, 2.1, .21, 1.1, 24), tamarind_a=lambda: tamarind(5), banyan=lambda: banyan(8), prosopis_a=lambda: prosopis(21), prosopis_b=lambda: prosopis(34, 3.4, 2.7, 6, 17), teak_a=lambda: teak(4), eucalyptus_a=lambda: eucalyptus(6), bamboo_clump=lambda: bamboo(9), gulmohar=lambda: gulmohar(15), pine_a=lambda: pine(2))
TINT = dict(neem_a=(.86, .84, .82), neem_b=(.9, .88, .85), tamarind_a=(.72, .68, .64), prosopis_a=(.95, .74, .6), prosopis_b=(.95, .74, .6), teak_a=(1.05, .96, .82), gulmohar=(1.05, 1., .95))

def sky_vis(t, pts, nrmls, leafpart, dens=1.):
    """March 26 directions through a leaf density grid; ground bounce is a constant."""
    cell = .5; L = np.vstack([v for v, *_ in t.leaf[0]]); lo = L.min(0) - 1; dim = np.ceil((L.max(0) + 1 - lo) / cell).astype(int); G = np.zeros(dim)
    for V, F, *_ in t.leaf[0]: 
        F = np.asarray(F); c = V[F].mean(1); ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]), axis=1) if F.shape[1] == 4 else 0; i = ((c - lo) / cell).astype(int); np.add.at(G, tuple(i.T), ar * .38)
    G = G / cell ** 3 * .5 * dens; g = (3 - math.sqrt(5)) * math.pi; D = np.array([(math.sqrt(1 - z * z) * math.cos(g * k), math.sqrt(1 - z * z) * math.sin(g * k), z) for k, z in enumerate(np.linspace(-.25, .98, 26))]); tot = np.zeros(len(pts)); ws = np.zeros(len(pts)); steps = np.arange(.25, 9, .6)
    for d in D:
        tau = np.zeros(len(pts))
        for s in steps: q = ((pts + d * s - lo) / cell).astype(int); ok = np.all((q >= 0) & (q < dim), 1); tau[ok] += G[tuple(q[ok].T)] * .6
        w = np.clip(nrmls @ d * (.5 if leafpart else 1.) + (.5 if leafpart else .0), .0, 1); tot += w * np.exp(-tau) * (1 if d[2] > 0 else .45); ws += w
    return np.clip(.10 + .92 * tot / np.maximum(ws, 1e-3), 0, 1)

def mesh(name, parts, mats, sky, at=(0, 0, 0)):
    """parts: list of (pieces, material). One object, one primitive per material."""
    V = []; F = []; U = []; U2 = []; N = []; M = []; A = []; o = 0
    for mi, (pc, _) in enumerate(parts):
        a = o
        for v, f, u, u2, n in pc: V.append(v); f = np.asarray(f); F += (f + o).tolist(); M += [mi] * len(f); U.append(u); U2.append(u2); N.append(n); o += len(v)
        A.append(sky(np.vstack([p[0] for p in pc]), np.vstack([p[4] for p in pc]), mi))
    V = np.vstack(V); U = np.vstack(U); U2 = np.vstack(U2); N = np.vstack(N); A = np.concatenate(A); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); [me.materials.append(m) for _, m in parts]; me.polygons.foreach_set('material_index', np.array(M, np.int32)); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    a = me.uv_layers.new(name='UVMap'); a.data.foreach_set('uv', U[li].astype(np.float32).ravel()); a = me.uv_layers.new(name='UV2'); a.data.foreach_set('uv', np.c_[U2[:, 0], 1 - U2[:, 1]][li].astype(np.float32).ravel()); me.uv_layers.active_index = 0
    c = me.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.zeros((len(A), 3)), A].astype(np.float32).ravel()); me.color_attributes.active_color = c; me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(nrm(N).tolist()); me.update(); ob = link(bpy.data.objects.new(name, me)); ob.location = at; return ob

def tex_mat(name, img, nimg=None, tint=(1, 1, 1), rough=.85, alpha=False, ns=1.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, (1, 1, 1), rough); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = tint; nt.links.new(t.outputs[0], vm.inputs[0]); nt.links.new(vm.outputs[0], b.inputs['Base Color']); m['tint'] = list(tint)
    if alpha: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .4; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha']); b.inputs['Specular IOR Level'].default_value = .3
    if nimg: n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(nimg, check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value = ns; nt.links.new(n.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal'])
    return m

SPOT = {}; X = 0
def impostor_mesh(name, slot):
    """Two-sided crossed cards with rounded normals plus a top card, 104 triangles."""
    d = np.load(f'{TEX}/imp_{name}.npz'); lo, hi, r, rt, cr = (d[k] for k in ('lo', 'hi', 'r', 'rt', 'crown')); c = (lo + hi) / 2; cc, rr = cr[:3], np.maximum(cr[3:], .3); T = []; iu, iv = slot % 5, slot // 5
    def rect(k, half): x0, y0, s = k; return lambda a, b: ((x0 + a * s) / 2048, 1 - (y0 + (1 - b) * s) / 2048)
    from_ = SLOTS[name]
    for tag, ax, ay in (('f', np.array([1., 0, 0]), np.array([0, -1., 0])), ('s', np.array([0, 1., 0]), np.array([1., 0, 0])), ('f', np.array([.707, .707, 0]), np.array([.707, -.707, 0]))):
        x0, y0, px = from_[tag]; w = (hi - lo)[0 if tag == 'f' else 1]; hh = hi[2] - lo[2]; base = ax * (c[0] if tag == 'f' else c[1]) + Z * lo[2]     # every card passes through the trunk
        for sd in (1, -1):
            V = []; U = []; N = []; B = []; nx, ny = 2, 4
            for j in range(ny + 1):
                for i in range(nx + 1):
                    a = i / nx - .5; b = j / ny; p = base + ax * a * w + Z * b * hh; V.append(p); U.append(((x0 + (.5 + a * w / r) * px) / 2048, 1 - (y0 + (1 - b * hh / r) * px) / 2048)); N.append(nrm(nrm((p - cc) / rr) * .85 + ay * sd * .45 + Z * .15)); B.append(((b ** 1.6) * .8, .37))
            q = [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(ny) for i in range(nx)]; q = q if sd == 1 else [f[::-1] for f in q]; T.append((np.array(V), q, np.array(U), np.array(B), np.array(N)))
    x0, y0, px = from_['t']; z = cc[2] + rr[2] * .35; V = []; U = []; N = []; w = max(hi[0] - lo[0], hi[1] - lo[1])
    for j in range(3):
        for i in range(3): a, b = i / 2 - .5, j / 2 - .5; p = np.array([c[0] + a * w, c[1] + b * w, z - rr[2] * .5 * (a * a + b * b)]); V.append(p); U.append(((x0 + (.5 + a * w / rt) * px) / 2048, 1 - (y0 + (.5 - b * w / rt) * px) / 2048)); N.append(nrm(np.array([a, b, .9])))
    T.append((np.array(V), [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(2) for i in range(2)], np.array(U), np.tile([.6, .37], (9, 1)), np.array(N))); return T
ORDER = list(SPECIES); SLOTS = {}
for i, n in enumerate(ORDER): k = 2 * i; SLOTS[n] = dict(f=((k % 5) * 409, (k // 5) * 409, 384), s=(((k + 1) % 5) * 409, ((k + 1) // 5) * 409, 384), t=((22 + i // 4) % 5 * 409 + (i % 2) * 204, (22 + i // 4) // 5 * 409 + ((i // 2) % 2) * 204, 192))
def impostor_atlas():
    from PIL import Image
    im = Image.new('RGBA', (2048, 2048))
    for n, s in SLOTS.items():
        for tag, (x, y, px) in s.items():
            f = f'{TEX}/imp_{n}_{tag}.png'
            if os.path.exists(f): im.paste(Image.open(f).convert('RGBA').resize((px, px), Image.LANCZOS), (x, y))
    a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3:]; w = (al > .3).astype(np.float32); c = a[..., :3] * w
    for _ in range(20):
        cs = c.copy(); ws = w.copy()
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): cs += np.roll(c, d, ax); ws += np.roll(w, d, ax)
        f = (w == 0) & (ws > 0); c = np.where(f, cs / np.maximum(ws, 1), c); w = np.where(f, 1, w)
    c = np.where(w == 0, [.35, .36, .22], c) * .89; Image.fromarray((np.concatenate([c, np.clip(al * 1.25, 0, 1)], 2) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{TEX}/impostor_a.png')

if __name__ == '__main__':
    import time
    names = NAMES[0].split(',') if NAMES else ORDER; reset(1); leafm = tex_mat('LEAF_trees', f'{TEX}/leaf_a.png', None, rough=.62, alpha=True); lods = [[], [], []]; x = 0; made = {}
    for n in names:
        t0 = time.time(); t, bark = SPECIES[n](); tint = TINT.get(n, (1, 1, 1)); bm_ = tex_mat(f'BARK_{bark}_{n.split("_")[0]}', f'{TEX}/bark_{bark}_a.png', f'{TEX}/bark_{bark}_n.png', tint, .92); w = t.leaf[0][0][0]; half = np.abs(w[:, 0]).max() + 1.5; x += half; made[n] = x
        for l in (0, 1): o = mesh(n if l == 0 else f'{n}__1', [(t.wood[l], bm_), (t.leaf[l], leafm)], None, lambda p, q, k: sky_vis(t, p, q, k == 1), (x, 0, 0)); lods[l].append(o)
        x += half; print(f'{n}: nodes {len(t.P)} lod0 {tris([lods[0][-1]])} (wood {sum(len(p[1]) * (2 if len(p[1][0]) == 4 else 1) for p in t.wood[0])}) lod1 {tris([lods[1][-1]])} height {max(p[0][:, 2].max() for p in t.leaf[0]):.1f} {time.time() - t0:.1f}s', flush=True)
    if DRAFT:
        for o in lods[1]: o.hide_render = True
        g = box('g', (400, 400, .1), (0, 0, -.05), mat('g', (.3, .22, .15), .95))
        for o in lods[0]: h = o.bound_box[6][2]; X = o.location.x; w = max(h, o.dimensions.x); preview(f'veg_trees_{o.name}', (X + w * .5, -w * 1.75, 1.7), (X, 0, h * .5), res=(620, 620), samples=20, lens=38)
        sys.exit()
    impostor_atlas(); im = tex_mat('LEAF_impostor', f'{TEX}/impostor_a.png', None, rough=.85, alpha=True)
    for i, n in enumerate(names): lods[2].append(mesh(f'{n}__2', [(impostor_mesh(n, i), im)], None, lambda p, q, k: np.full(len(p), .85), (made[n], 0, 0)))
    json.dump({m.name: list(m['tint']) for m in bpy.data.materials if 'tint' in m}, open(f'{TEX}/mats.json', 'w'))
    for l in (0, 1, 2):   # same node names in every LOD file
        for k in (0, 1, 2):
            for o, n in zip(lods[k], names): o.name = f'{n}__tmp{k}'
        for o, n in zip(lods[l], names): o.name = n
        select(lods[l]); p = f'{OUT}/veg_trees.lod{l}.glb'; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='NONE', export_extras=False); print('EXPORT', p, tris(lods[l]), os.path.getsize(p) // 1024, 'KB')
