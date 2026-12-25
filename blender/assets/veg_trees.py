"""veg_trees: 21 Indian trees, three hand-built LODs each; far trees come from veg_far (baked from LOD0). Needs veg_trees_tex.py and veg_spray.py run first.
Usage: python3 blender/assets/veg_trees.py [names,comma] [--draft]. Then: node blender/assets/veg_trees_pack.mjs
Skeleton: space colonisation towards leaf clumps, pipe-model radii. Leaves: twig cards + arched single leaves. Normals point out of the leaf clump.
COLOR_0 = (0,0,0, sky visibility) from a voxel light march through the crown. UV2 = (bend 0..1, phase per leaf)."""
import sys, json; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
TEX = f'{OUT}/veg_trees_tex'; CELL = {**json.load(open(f'{TEX}/cells.json')), **json.load(open(f'{TEX}/sprays.json'))}; DRAFT = '--draft' in sys.argv; NAMES = [a for a in sys.argv[1:] if not a.startswith('--')]
nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); Z = np.array([0, 0, 1.])

class Tree:
    def __init__(s, seed): s.R = np.random.default_rng(seed); s.P = []; s.par = []; s.rad = None; s.clump = np.zeros((0, 4)); s.tile = (.5, 1.); s.wood = [[], []]; s.leaf = [[], []]; s.extra = []; s.spr = [[], [], []]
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
    def cards(s, lod, cell, pos, d, face, size, bend, wid=1., curl=.12, seg=1, fold=.0, nmix=.68, bendgain=.35, into=None):
        """Leaf cards: base at pos, growing along d, plane normal near face. seg>1 gives an arched folded strip (single real leaves)."""
        c = CELL[cell]; n = len(pos); d = nrm(d); si = nrm(np.cross(d, face)); no = np.cross(si, d); out = s.outward(pos + d * (c['h'] * size)[:, None] * .5); fl = np.sum(no * out, 1) < 0; no[fl] *= -1; si[fl] *= -1     # front face looks outward (si x d = no)
        H = c['h'] * size; W = c['w'] * size * wid; ph = s.R.random(n); xs = (-1, 1) if fold == 0 else (-1, 0, 1); rows = []; uv = []; b = []; nn = []; tw = s.R.normal(0, .12, n)
        for j in range(seg + 1):
            t = j / seg
            for x in xs: rows.append(pos + d * (H * t)[:, None] + si * (W * .5 * x)[:, None] - Z * (H * curl * t * t)[:, None] + no * ((abs(x) * fold * W * .5) + (x * tw * W * (t - .5) if fold == 0 else 0))[:, None]); uv.append((c['u0'] + (c['u1'] - c['u0']) * (x * .5 + .5), c['v0'] + (c['v1'] - c['v0']) * t)); b.append(t); nn.append(nrm(no * (1 - nmix) + out * nmix + (si * x * .28 + d * (t - .4) * .25)))
        k = len(rows); V = np.stack(rows, 1).reshape(-1, 3); N = np.stack(nn, 1).reshape(-1, 3); m = len(xs); q = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(seg) for i in range(m - 1)]
        F = (np.array(q)[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4); UV = np.tile(np.array(uv), (n, 1)); B = np.clip(bend[:, None] + np.array(b)[None] * bendgain, 0, 1).ravel(); (into or s.leaf)[lod].append((V, F, UV, np.c_[B, np.repeat(ph, k)], N))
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

    def spray(s, lod, names, n, size, droop=.25, up=.5, spread=.35, back=.5, seg=2, curl=.12, nmix=.86, var=.2, rmax=.03, mind=1., wid=1., low=0.):
        """Whole-branch cards at the ends of the real twigs, evenly spread so no clump goes bald and gaps stay open."""
        R = s.R; tip = np.where((s.main < 0) & (s.par >= 0) & (s.P[:, 2] > low))[0]; mid = np.where((s.rad < rmax) & (s.par >= 0) & (s.main >= 0) & (s.P[:, 2] > low))[0]; cand = np.r_[R.permutation(tip), R.permutation(np.repeat(mid, 3)), R.permutation(tip)]; f_ = np.r_[np.ones(len(tip)), R.random(len(mid) * 3), R.uniform(.2, .7, len(tip))][:, None]; Q = s.P[s.par[cand]] * (1 - f_) + s.P[cand] * f_; got = []; dist = mind * size * .8
        while len(got) < n and dist > .02:      # Poisson-like: strict spacing first, then relax
            for j in range(len(cand)):
                if len(got) >= n: break
                if not got or np.min(np.sum((Q[got] - Q[j]) ** 2, 1)) > dist * dist: got.append(j)
            dist *= .8
        i = cand[np.array(got[:n])]; m = len(i); p = Q[np.array(got[:n])]; o = s.outward(p, .5); z = size * R.uniform(1 - var, 1 + var, m); k = R.integers(len(names), size=m); d = nrm(s.dirn[i] * .75 + o * .55 + R.normal(0, spread, (m, 3)) - Z * droop); f = nrm(o * .55 + Z * up + R.normal(0, .5, (m, 3)))
        for a, nm in enumerate(names):
            q = k == a
            if q.any(): s.cards(lod, nm, p[q] - d[q] * (z[q] * CELL[nm]['h'] * back)[:, None], d[q], f[q], z[q], s.bend[i][q], wid=wid, curl=curl, seg=seg, nmix=nmix, into=s.spr)

def crownset(R, n, c, r, size, zmin=-.6, shell=(.6, 1.), minsep=.95, amp=.2, gaps=3, gapw=.42, inner=.12):
    """Leaf masses of an uneven crown: lobed outline, a few directions left open to the sky. Returns (x, y, z, radius)."""
    c = np.array(c, float); r = np.array(r, float); L = nrm(R.normal(size=(5, 3))); a = R.uniform(.4, 1, 5) * amp; G = nrm(R.normal(size=(gaps, 3)) * [1, 1, .6] + [0, 0, .1]) if gaps else np.zeros((0, 3)); o = []; t = 0
    while len(o) < n and t < 6000:
        t += 1; d = nrm(R.normal(size=3))
        if d[2] < zmin or (len(G) and (G @ d).max() > 1 - gapw * .32): continue
        m = 1 + np.sum(a * np.maximum(0, L @ d) ** 3) - amp * .5 + R.normal(0, amp * .22); k = R.uniform(*shell) if R.random() > inner else R.uniform(.2, shell[0]); q = c + d * r * m * k; z = size * R.uniform(.65, 1.3)
        if all(np.linalg.norm(q - p[:3]) > minsep * (z + p[3]) * (1 - t / 9000) for p in o): o.append((*q, z))
    return np.array(o)
def fill(R, C, per, flat=.75, hollow=.3):
    """Attractors inside the leaf masses."""
    o = []
    for x, y, z, r in C: n = max(4, int(per * r ** 2)); d = nrm(R.normal(size=(n, 3))); o.append(np.array([x, y, z]) + d * (r * R.uniform(hollow, 1, (n, 1)) ** .6) * [1, 1, flat])
    return np.vstack(o)

S0 = ((.35, 22), (.16, 14), (.08, 9), (.035, 6), (.016, 4), (0, 3)); S1 = ((.3, 9), (.12, 6), (.05, 4), (0, 3)); S2 = ((.2, 5), (0, 3))
def wood(t, r0, r1, r2, fl, tol=.02, maxseg=1.2):
    t.build_wood(0, r0, S0, tol, fl, maxseg=maxseg); t.build_wood(1, r1, S1, .06, fl, maxseg=2.); k = len(t.wood[0]); keep = t.wood; t.wood = [[], [], []]; t.build_wood(1, r2, S2, .14, None, maxseg=3.2); far = t.wood[1]; t.wood = keep; c = CELL['bark']
    for V, F, uv, u2, N in far:      # far wood uses the bark patch of the spray atlas, mirrored back and forth
        m = next(i for i in range(1, len(uv)) if uv[i, 0] < uv[i - 1, 0]) if len(uv) > 4 and (np.diff(uv[:, 0]) < 0).any() else len(uv); ring = np.arange(len(uv)) // m; a = (uv[:, 0] % 1.0001) if uv[:m, 0].max() <= 1 else uv[:, 0] / uv[:m, 0].max(); q = 1 - np.abs(2 * a - 1); t.spr[2].append((V, F, np.c_[c['u0'] + (c['u1'] - c['u0']) * q, c['v0'] + (c['v1'] - c['v0']) * (ring % 2)], u2, N))

def broad(seed, sp, H, W, bole, R0, lean=.4, limbs=4, nc=34, cs=.22, amp=.22, gaps=3, gapw=.42, zr=.5, zc=.52, zmin=-.55, flat=.75, trop=.12, sep=.92, shell=(.6, 1.), inner=.12, per=26, flare=(.65, .45, 5, .05), n=(495, 0.61, 169, 1.08), droop=.3, up=.45, twig=None, ntwig=1300, tsize=1., bark='fissure', jit=.12, wob=.03, step=.4, kink=0., names=None, rtip=.008, curl=.14, spread=.35, wide=1.):
    """A branching broadleaf: bent trunk, a few heavy limbs, then growth towards uneven leaf masses."""
    t = Tree(seed); R = t.R; l = R.normal(0, lean, 2); e = t.curve([(0, 0, -.15), (l[0] * .25 + R.normal(0, kink), l[1] * .25, bole * .5), (l[0] * .7, l[1] * .6 + R.normal(0, kink), bole)], jit=wob); a0 = R.uniform(0, 6.28); ch = H - bole
    for k in range(limbs):
        a = a0 + k * 6.283 / limbs + R.normal(0, .3); q = W * R.uniform(.3, .5) * wide; z = bole + ch * R.uniform(.35, .6); t.curve([t.P[e], (l[0] + .3 * q * math.cos(a), l[1] + .3 * q * math.sin(a), bole + (z - bole) * .4), (l[0] + q * math.cos(a + .2) + R.normal(0, kink), l[1] + q * math.sin(a + .2) + R.normal(0, kink), z)], e, jit=wob * 1.6)
    C = crownset(R, nc, (l[0], l[1], bole + ch * zc), (W, W, ch * zr), W * cs, zmin, shell, sep, amp, gaps, gapw, inner); t.clump = C; t.colonise(fill(R, C, per, flat), di=max(5, W), dk=.55 * step / .38, step=step, trop=(0, 0, trop), jit=jit, frm=max(2, e - 3)); t.finish(R0, rtip); t.crown(); wood(t, .011, .035, .07, (*flare, seed)); names = names or (sp + '1', sp + '2'); low = bole * .75
    t.spray(1, names, n[0], n[1], droop, up, spread, curl=curl, low=low); t.spray(2, names, n[2], n[3], droop, up, spread, seg=1, curl=0, low=low, back=.55); t.spray(0, names, int(n[0] * .85), n[1], droop, up, spread, curl=curl, low=low)
    if twig: A, B, S = twig; t.foliage(0, A, B, S, ntwig, .03, tsize, droop=droop, up=up, mixb=.5, nreal=250 if S else 0, rsize=1.15)
    return t, bark
neem = lambda seed, H, W, bole, R0, **k: broad(seed, 'neem', H, W, bole, R0, **{**dict(twig=('neemA', 'neemB', 'neemL'), tsize=.8, droop=.18, up=.35, gaps=4, amp=.3), **k})
mango = lambda seed, H, W, bole, R0, **k: broad(seed, 'mango', H, W, bole, R0, **{**dict(gaps=2, gapw=.3, amp=.16, cs=.2, nc=52, sep=.84, zc=.5, zr=.52, zmin=-.7, droop=.18, up=.6, n=(645, 0.61, 202, 1.12), shell=(.7, 1.), inner=.05), **k})
def tamarind(seed, H=13.5, W=7.4, **k):
    return broad(seed, 'tamarind', H, W, 2.3, .56, **{**dict(limbs=5, nc=60, cs=.17, amp=.25, gaps=4, gapw=.36, zr=.55, zc=.46, zmin=-.6, flat=.7, trop=.03, step=.48, per=14, n=(840, 0.67, 256, 1.22), droop=.3, up=.4, twig=('tamarindA', 'tamarindB', 'tamarindL'), ntwig=1800, tsize=1.5, flare=(.55, .55, 6, .07)), **k})
def banyan(seed):
    t = Tree(seed); t.tile = (1., 1.); R = t.R; e = t.curve([(0, 0, -.15), (.1, .0, 1.4), (.15, .1, 2.8)], jit=.02)
    for k in range(7): a = k * .9 + R.normal(0, .22); h = R.uniform(.85, 1.25); t.curve([t.P[e], (1.4 * math.cos(a), 1.4 * math.sin(a), 4.0 * h), (4.2 * math.cos(a + .1), 4.2 * math.sin(a + .1), 5.7 * h), (7.4 * math.cos(a + .05), 7.4 * math.sin(a + .05), 6.6 * h)], e, jit=.08)
    t.clump = np.vstack([crownset(R, 58, (0, 0, 7.0), (10.4, 9.6, 6.6), 1.75, -.3, (.66, 1.), .86, .26, 4, .3), crownset(R, 12, (0, 0, 9), (5.5, 5.5, 4), 1.7, .1, amp=.1, gaps=0)]); t.colonise(fill(R, t.clump, 9.5), di=7, dk=1.0, step=.6, trop=(0, 0, .05), frm=e); t.finish(1.05, .011); t.crown(); wood(t, .032, .09, .15, (.6, .8, 7, .14, 2.), .045, 2.2)
    for lod, n, z, sg in ((0, 900, .75, 2), (1, 950, .75, 2), (2, 320, 1.25, 1)): t.spray(lod, ('banyan1', 'banyan2'), n, z, .15, .7, seg=sg, rmax=.06, low=2.6)
    t.foliage(0, 'banyanA', 'banyanB', 'banyanL', 1700, .06, 1.6, droop=.12, up=.8, nreal=300, rsize=1.9)
    ok = [i for i in range(len(t.P)) if .05 < t.rad[i] < .45 and 3 < t.P[i][2] < 8.5 and np.linalg.norm(t.P[i][:2]) > 1.7]; pil = 0
    for q in R.permutation(ok)[:44]:   # aerial roots: pillars that reached the ground, and hanging bundles
        p = t.P[q] - Z * t.rad[q] * .6; far = np.linalg.norm(p[:2])
        if pil < 10 and far > 2.4 and all(np.linalg.norm(p[:2] - x) > 1.4 for x in t.extra):
            pil += 1; t.extra.append(p[:2]); r = R.uniform(.05, .17); z = np.linspace(p[2], -.12, 9); w = np.c_[p[0] + np.cumsum(R.normal(0, .035, 9)), p[1] + np.cumsum(R.normal(0, .035, 9)), z]; w[0] = p; rr = r * (1 + .5 * np.exp(-(p[2] - z) / .4) + .9 * np.exp(-z.clip(0) / .3)); t.tube(0, w, rr, np.linspace(t.bend[q], 0, 9), S0); t.tube(1, w[[0, 1, 4, 7, 8]], rr[[0, 1, 4, 7, 8]], np.linspace(t.bend[q], 0, 5), ((0, 4),))
        else:
            for k in range(R.integers(2, 5)): L = min(R.uniform(.7, 3.6), p[2] - .6); g = np.linspace(0, 1, 5); w = np.c_[p[0] + R.normal(0, .1) * g ** .5 + np.r_[0, np.cumsum(R.normal(0, .03, 4))], p[1] + R.normal(0, .1) * g ** .5 + np.r_[0, np.cumsum(R.normal(0, .03, 4))], p[2] - L * g]; t.tube(0, w, R.uniform(.012, .028) * (1 - .7 * g), t.bend[q] + g * .3, ((0, 3),), phase=R.random())
    return t, 'smooth'
def thorn(seed, sp, H, W, stems, nc, R0, n, zc=.62, zr=.36, cs=.23, zmin=-.35, droop=.2, up=.35, twig=None, jit=.28, gaps=3, amp=.35, ntwig=900, tile=(.22, 1.), low=.3):
    """Many-stemmed thorn trees: prosopis thickets and low babul."""
    t = Tree(seed); t.tile = tile; R = t.R; C = crownset(R, nc, (.2, 0, H * zc), (W, W, H * zr), W * cs, zmin, (.5, 1.), .85, amp, gaps, .4); root = t.node((0, 0, -.12), -1); base = t.node((0, 0, .1), root)
    for k in range(stems): a = k * 6.283 / stems + R.normal(0, .4); q = W * R.uniform(.22, .4); t.curve([t.P[base], (.12 * math.cos(a) + .1 * q * math.cos(a), .12 * math.sin(a) + .1 * q * math.sin(a), H * .12), (q * .6 * math.cos(a + .4), q * .6 * math.sin(a + .4), H * .28), (q * 1.1 * math.cos(a), q * 1.1 * math.sin(a), H * .45)], base, step=.25, jit=.05)
    t.clump = C; t.colonise(fill(R, C, 34, .6), di=3.6, dk=.42, step=.27, trop=(0, 0, .02), jit=jit, frm=2); t.finish(R0, .0055, smooth=1); t.crown(); wood(t, .0065, .018, .035, (.5, .25, 4, .08, 1.), .035, .8); nm = (sp + '1', sp + '2')
    t.spray(1, nm, n[0], n[1], droop, up, .5, low=low, mind=.9); t.spray(2, nm, n[2], n[3], droop, up, .5, seg=1, curl=0, low=low); t.spray(0, nm, n[0], n[1], droop, up, .5, low=low)
    if twig: t.foliage(0, *twig, ntwig, .015, .82, droop=droop, up=up, nreal=200, rsize=1.3)
    return t, 'fissure'
def teak(seed, H=14.6, W=3.6, n=(225, 0.58, 81, 0.94), names=('teak1', 'teak2', 'teak2')):
    t = Tree(seed); R = t.R; f = H / 14.6; t.curve([(0, 0, -.15), (.08, .02, 3 * f), (-.05, .12, 6 * f), (.15, .05, 9 * f), (.05, .25, 12 * f), (.2, .1, H)], jit=.03); P = np.array(t.P); C = crownset(R, 30, (.1, .1, H * .7), (W, W, H * .33), W * .24, -.9, (.5, 1.), .8, .3, 4, .4); t.clump = C; low = int(np.argmax(P[:, 2] > H * .37)); t.colonise(fill(R, C, 24, .8), di=3.4, dk=.62, step=.36, trop=(0, 0, .3), jit=.1, frm=low); t.finish(.21 * f, .011); t.crown(); wood(t, .011, .022, .05, (.75, .4, 5, .06, 0.))
    for lod, a, z, sg in ((0, n[0], n[1], 2), (1, n[0], n[1], 2), (2, n[2], n[3], 1)): t.spray(lod, names, a, z, 0., .5, .3, seg=sg, low=H * .3)
    q = R.permutation(np.where((t.main < 0) & (t.P[:, 2] > H * .62))[0])[:70]; w = nrm(t.dirn[q] * .4 + Z)
    for a in (0, 1.57): t.cards(0, 'panicleL', t.P[q], w, np.tile([math.cos(a), math.sin(a), 0], (len(q), 1)), np.full(len(q), 1.35), t.bend[q], curl=0, nmix=.5)
    t.foliage(0, 'teakA', 'teakB', 'teakL', 420, .03, .9, droop=.1, up=.5, nreal=200, rsize=1.); return t, 'fissure'
def eucalyptus(seed, H=20.5, W=2.9, nc=20, n=(345, 0.54, 108, 1.01)):
    t = Tree(seed); t.tile = (1.3, 2.2); R = t.R; f = H / 20.5; k = R.normal(0, .22, 6); t.curve([(0, 0, -.15), (k[0], 0, 4 * f), (k[1], k[2], 8 * f), (k[3] + .2, .15, 12 * f), (k[4], .4, 16 * f), (k[5] + .3, .4, H)], jit=.03); P = np.array(t.P); low = int(np.argmax(P[:, 2] > 8 * f)); C = []
    for i in range(nc): h = (9.2 + 12 * (i + R.uniform(0, .9)) / nc) * f; q = W * (1.05 - ((h / f - 13.5) / 9.5) ** 2) * R.uniform(.35, 1.35); a = i * 2.4 + R.normal(0, .5); C.append((.2 + q * math.cos(a), .2 + q * math.sin(a), h, R.uniform(.5, .95)))
    t.clump = np.array(C); t.colonise(fill(R, t.clump, 40, 1.1), di=4.2, dk=.5, step=.35, trop=(0, 0, .5), jit=.1, frm=low); t.finish(.24 * f, .0065); t.crown(); wood(t, .009, .02, .045, (.4, .35, 4, .025, 0.)); nm = ('eucalyptus1', 'eucalyptus2')
    for lod, a, z, sg in ((0, n[0], n[1], 2), (1, n[0], n[1], 2), (2, n[2], n[3], 1)): t.spray(lod, nm, a, z, 1.3, .05, .3, seg=sg, nmix=.7, low=7 * f, back=.35)
    t.foliage(0, 'eucalyptusA', 'eucalyptusB', 'eucalyptusL', 1300, .015, .92, droop=1.7, spread=.45, up=0, nreal=450, rsize=1.2, nmix=.55, rseg=2); return t, 'peel'
def bamboo(seed, nC=44, S=1.):
    t = Tree(seed); R = t.R; t.P = [np.zeros(3)]; t.par = [-1]; t.spr3 = []; culm = []
    for k in range(nC):
        a = k * 2.399; rb = .16 * math.sqrt(k) + R.uniform(0, .08); b = np.array([rb * math.cos(a), rb * math.sin(a), 0]); L = R.uniform(9., 15.5) * S * (1 - .22 * (rb / 1.1)); lean = .03 + .15 * rb + R.uniform(0, .09); dv = np.array([math.cos(a + R.normal(0, .45)), math.sin(a + R.normal(0, .45)), 0]); g = np.linspace(0, 1, 13); arch = R.uniform(.14, .42)
        x = lean * g * L + arch * L * g ** 3.4; z = L * g - (arch * 1.15 * L) * g ** 4.2; P = b + dv * x[:, None] + Z * z[:, None]; P[0, 2] = -.1; r = R.uniform(.032, .05) * (1 - .82 * g ** 1.3)
        for lod, idx, sd in ((0, slice(None), 6), (1, slice(None, None, 3), 3)): t.tube_b(lod, P[idx], r[idx], g[idx] ** 2 * .7, sd)
        if k % 3 == 0: culm.append((P[::4], r[::4] * 1.8, g[::4] ** 2 * .7))
        if k % 11 == 5: continue
        par = 0
        for i in range(1, 13):
            par = t.node(P[i], par)
            if g[i] > .3:
                for _ in range(3): c = nrm(np.r_[R.normal(size=2), .25]); l = R.uniform(.5, 1.25) * (1.15 - .5 * g[i]); q = t.node(P[i] + c * l * .55 + Z * l * .1, par); t.node(P[i] + c * l - Z * l * .22, q)
    t.finish(.04, .004, smooth=0); t.rad[:] = np.where(t.cnt <= 2, .004, .05); t.cc = np.array([0, 0, 5.]); t.cr = np.array([4.5, 4.5, 6.5]); h = t.P[:, 2]; t.bend = np.clip(h / 12, 0, 1) ** 2 * .7 + .05; t.clump = crownset(R, 24, (0, 0, 8.), (3.6, 3.6, 5.2), 1.3, -.6, amp=.2, gaps=2)
    c = CELL['bark']; keep = t.wood; t.wood = [[], []]
    for P, r, b in culm: t.tube(1, P, r, b, ((0, 3),))
    for V, F, uv, u2, N in t.wood[1]: t.spr[2].append((V, F, np.c_[np.full(len(V), (c['u0'] + c['u1']) / 2), np.full(len(V), (c['v0'] + c['v1']) / 2)], u2, N))
    t.wood = keep; nm = ('bamboo1', 'bamboo2')
    for lod, a, z, sg in ((0, 480, .62, 2), (1, 500, .62, 2), (2, 165, 1.05, 1)): t.spray(lod, nm, a, z, .6, .3, .4, seg=sg, low=3. * S)
    t.foliage(0, 'bambooA', 'bambooB', 'bambooL', 1300, .01, .95, droop=.62, spread=.55, up=.3, nreal=300, rsize=1.1); return t, 'bamboo'
def tube_b(s, lod, P, r, b, n):
    k = len(s.wood[lod]); s.tube(lod, P, r, b, ((0, n),)); V, F, uv, u2, N = s.wood[lod][k]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv[:, 1] = np.repeat(L / .38, n + 1); s.wood[lod][k] = (V, F, uv, u2, N)
Tree.tube_b = tube_b
def pine(seed):
    t = Tree(seed); R = t.R; H = 17.; t.curve([(0, 0, -.15), (.1, .05, 5), (0, .15, 10), (.12, .1, 14), (.1, .1, H)], step=.35, jit=.012); T = np.array(t.P); z = 4.6; C = []
    while z < H - .5:
        u = (z - 4.6) / (H - 4.6); n = R.integers(4, 7); a0 = R.uniform(0, 6.28); L0 = 3.7 * (1 - u) ** .75 * (.55 + .45 * min(1, u * 4)) + .5; i0 = int(np.argmin(abs(T[:, 2] - z)))
        for k in range(n):
            if R.random() < .2 * (1 - u): continue
            a = a0 + k * 6.283 / n + R.normal(0, .2); L = L0 * R.uniform(.6, 1.15); up = .1 + .75 * u; c = np.array([math.cos(a), math.sin(a), 0]); b = t.P[i0]; t.curve([b, b + c * L * .35 + Z * L * (up * .3 - .05), b + c * L * .75 + Z * L * (up * .55 - .06), b + c * L + Z * L * (up * .8 + .12)], i0, step=.4, jit=.03); C.append((*(b + c * L * .75 + Z * L * up * .6), max(.6, L * .35)))
        z += R.uniform(.7, 1.05)
    t.clump = np.array(C); t.finish(.27, .010, smooth=1, collar=False); t.crown(); t.tile = (.7, 1.); wood(t, .012, .022, .05, (.35, .4, 5, .03, 0.)); nm = ('pine1', 'pine2')
    for lod, a, z, sg in ((0, 330, .6, 2), (1, 340, .6, 2), (2, 120, .95, 1)): t.spray(lod, nm, a, z, -.15, .7, .25, seg=sg, rmax=.04, low=3.5)
    t.foliage(0, 'pineA', 'pineB', 'pineL', 900, .024, 1.1, droop=-.3, up=.5); return t, 'plate'

SPECIES = dict(
    neem_a=lambda: neem(3, 11.5, 4.9, 2.7, .33, limbs=4), neem_b=lambda: neem(12, 8.2, 3.7, 1.9, .21, lean=.9, nc=22, cs=.25, n=(315, 0.58, 108, 1.01), gaps=3, limbs=3), neem_c=lambda: neem(27, 9.6, 5.3, 2.2, .28, lean=.7, nc=30, amp=.4, gaps=5, zr=.42, n=(435, 0.61, 148, 1.08)),
    mango_a=lambda: mango(5, 10., 5.2, 2., .42, limbs=5), mango_b=lambda: mango(16, 7.6, 3.8, 1.6, .27, nc=36, n=(435, 0.58, 142, 1.05), limbs=4),
    tamarind_a=lambda: tamarind(5), tamarind_b=lambda: tamarind(23, 10.5, 5.8, nc=44, n=(600, 0.64, 189, 1.19), gaps=3), banyan=lambda: banyan(8),
    peepal_a=lambda: broad(9, 'peepal', 13., 5.4, 3., .5, limbs=5, nc=40, cs=.2, amp=.28, gaps=4, gapw=.38, zr=.52, zc=.52, trop=.2, n=(600, 0.61, 189, 1.12), droop=.3, up=.45, bark='smooth', flare=(.7, .6, 7, .12)),
    babul_a=lambda: broad(31, 'babul', 6.8, 3.7, 1.7, .19, lean=.8, limbs=4, nc=24, cs=.24, amp=.35, gaps=4, gapw=.45, zr=.38, zc=.62, zmin=-.35, flat=.5, trop=.02, step=.32, per=30, n=(390, 0.54, 128, 0.98), droop=.05, up=.7, jit=.24, wob=.05, kink=.15, twig=('prosopisA', 'prosopisB', 'prosopisL'), ntwig=700, wide=1.2), babul_b=lambda: thorn(44, 'babul', 4.6, 2.9, 3, 17, .13, (240, .55, 85, .85), zc=.64, zr=.32, droop=.0, up=.6),
    prosopis_a=lambda: thorn(21, 'prosopis', 5.0, 3.9, 5, 24, .17, (360, .56, 120, .92), twig=('prosopisA', 'prosopisB', 'prosopisL')), prosopis_b=lambda: thorn(34, 'prosopis', 3.3, 2.7, 6, 17, .11, (250, .5, 84, .82), low=.15, zc=.56, zr=.4), prosopis_c=lambda: thorn(58, 'prosopis', 2.3, 2.3, 7, 14, .07, (180, .45, 62, .74), low=.1, zc=.5, zr=.46),
    teak_a=lambda: teak(4), teak_b=lambda: teak(19, 11.5, 3.0, (90, .85, 38, 1.3), ('teak2', 'bare1')), eucalyptus_a=lambda: eucalyptus(6), eucalyptus_b=lambda: eucalyptus(17, 16.5, 2.3, 15, (170, .8, 62, 1.35)), bamboo_clump=lambda: bamboo(9),
    gulmohar=lambda: broad(15, 'gulmohar', 7.6, 5.8, 2., .32, limbs=5, nc=38, cs=.18, amp=.25, gaps=4, zr=.36, zc=.55, zmin=-.05, flat=.4, trop=.05, shell=(.78, 1.), n=(450, 0.61, 142, 1.12), droop=.1, up=1.1, names=('gulmohar1',), bark='smooth', wide=1.5), bare_a=lambda: broad(71, 'bare', 7.4, 3.2, 1.9, .2, lean=.6, limbs=3, nc=22, cs=.26, amp=.35, gaps=4, zr=.46, n=(180, 0.51, 68, 0.91), droop=.0, up=.2, names=('bare1',), rtip=.007), pine_a=lambda: pine(2))
TINT = dict(neem=(.86, .84, .82), tamarind=(.72, .68, .64), mango=(.7, .68, .64), prosopis=(.95, .74, .6), babul=(.55, .47, .42), teak=(1.05, .96, .82), bare=(1.05, 1., .95), gulmohar=(1.05, 1., .95), peepal=(1.1, 1.05, 1.))

def sky_vis(t, pts, nrmls, leafpart, dens=1.):
    """March 26 directions through a leaf density grid; ground bounce is a constant."""
    cell = .5; src = t.spr[1]; L = np.vstack([v for v, *_ in src]); lo = L.min(0) - 1; dim = np.ceil((L.max(0) + 1 - lo) / cell).astype(int); G = np.zeros(dim)
    for V, F, *_ in src:      # scatter 6 points over every card so big cards fill the volume evenly
        F = np.asarray(F); a, b, c, d = (V[F[:, k]] for k in range(4)); ar = np.linalg.norm(np.cross(b - a, d - a), axis=1)
        for u, v in ((.2, .25), (.5, .25), (.8, .25), (.2, .75), (.5, .75), (.8, .75)): q = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; np.add.at(G, tuple(((q - lo) / cell).astype(int).T), ar * .5 / 6)
    G = G / cell ** 3 * .5 * dens; g = (3 - math.sqrt(5)) * math.pi; D = np.array([(math.sqrt(1 - z * z) * math.cos(g * k), math.sqrt(1 - z * z) * math.sin(g * k), z) for k, z in enumerate(np.linspace(-.25, .98, 26))]); tot = np.zeros(len(pts)); ws = np.zeros(len(pts)); steps = np.arange(.35, 9, .6)
    for d in D:
        tau = np.zeros(len(pts))
        for s in steps: q = ((pts + d * s - lo) / cell).astype(int); ok = np.all((q >= 0) & (q < dim), 1); tau[ok] += G[tuple(q[ok].T)] * .6
        w = np.clip(nrmls @ d * (.5 if leafpart else 1.) + (.5 if leafpart else .0), .0, 1); tot += w * np.exp(-tau) * (1 if d[2] > 0 else .45); ws += w
    return np.clip(.15 + .95 * tot / np.maximum(ws, 1e-3), 0, 1)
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


if __name__ == '__main__':
    import time
    names = NAMES[0].split(',') if NAMES else list(SPECIES); reset(1); leafm = tex_mat('LEAF_trees', f'{TEX}/leaf_a.png', None, rough=.62, alpha=True); sprm = tex_mat('LEAF_spray', f'{TEX}/spray_a.png', None, rough=.7, alpha=True); lods = [[], [], []]; x = 0
    for n in names:
        t0 = time.time(); t, bark = SPECIES[n](); k = n.split('_')[0]; bm_ = tex_mat(f'BARK_{bark}_{k}', f'{TEX}/bark_{bark}_a.png', f'{TEX}/bark_{bark}_n.png', TINT.get(k, (1, 1, 1)), .92); half = np.abs(np.vstack([p[0] for p in t.spr[1]])[:, 0]).max() + 1.; x += half; msg = []
        for l in (0, 1, 2):
            parts = [(t.spr[l], sprm)] if l == 2 else [(t.wood[l], bm_), (t.spr[l], sprm)] + ([(t.leaf[0], leafm)] if l == 0 and t.leaf[0] else []); o = mesh(f'{n}__{l}', parts, None, lambda p, q, i: sky_vis(t, p, q, l == 2 or i > 0), (x, 0, 0)); lods[l].append(o); msg.append(tris([o]))
        x += half; print(f'{n}: nodes {len(t.P)} tris {msg} height {max(p[0][:, 2].max() for p in t.spr[1]):.1f} {time.time() - t0:.1f}s', flush=True)
    if DRAFT:
        W = bpy.data.worlds.new('w'); g = box('g', (600, 600, .1), (0, 0, -.05), mat('g', (.3, .22, .15), .95)); L = int(sys.argv[sys.argv.index('--draft') + 1]) if len(sys.argv) > sys.argv.index('--draft') + 1 else 1
        for l in (0, 1, 2):
            for o in lods[l]: o.hide_render = l != L
        w = x; preview('veg_trees_draft', (w * .5, -w * 1.1, 2.4), (w * .5, 0, 4.6), res=(1500, 480), samples=16, lens=36); sys.exit()
    json.dump({m.name: list(m['tint']) for m in bpy.data.materials if 'tint' in m}, open(f'{TEX}/mats.json', 'w'))
    for l in (0, 1, 2):   # same node names in every LOD file
        for k in (0, 1, 2):
            for o, n in zip(lods[k], names): o.name = f'{n}__tmp{k}'
        for o, n in zip(lods[l], names): o.name = n
        select(lods[l]); p = f'{OUT}/veg_trees.lod{l}.glb'; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='NONE', export_extras=False); print('EXPORT', p, tris(lods[l]), os.path.getsize(p) // 1024, 'KB')
