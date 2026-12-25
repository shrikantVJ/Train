"""Small numpy point-splat renderer for veg_trees: quick previews and the LOD2 impostor tiles, no Blender needed.
Usage: python3 blender/assets/veg_trees_soft.py preview neem_a,teak_a [lod] | imp"""
import sys, types, math, os, time; import numpy as np; from PIL import Image
if 'kit' not in sys.modules:
    k = types.ModuleType('kit'); k.np, k.math, k.os, k.sys = np, math, os, sys; k.ROOT = '/home/user/work/khidki'; k.OUT = k.ROOT + '/blender/out'; k.PREV = k.ROOT + '/blender/preview'; k.BAKE_ATTR = 'Baked'; sys.modules['kit'] = k
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); _a = sys.argv; sys.argv = ['x']; import veg_trees as vt; sys.argv = _a
nrm = vt.nrm; _T = {}
def tex(f, size=None):
    if (f, size) not in _T:
        im = Image.open(f'{vt.TEX}/{f}.png').convert('RGBA'); im = im.resize((size, size), Image.LANCZOS) if size else im; a = np.asarray(im).astype(np.float32) / 255; a = a.copy(); a[..., :3] **= 2.2; _T[(f, size)] = a
    return _T[(f, size)]
def quads(pieces):
    """Stack pieces into arrays of quads: positions, uv, normals, sky (4 corners)."""
    P, U, N, S = [], [], [], []
    for v, f, u, u2, n, s in pieces: f = np.asarray(f); f = f if f.shape[1] == 4 else np.c_[f, f[:, 2]]; P.append(v[f]); U.append(u[f]); N.append(n[f]); S.append(s[f])
    return [np.concatenate(x) for x in (P, U, N, S)]
def splat(sets, proj, W, H, need, extra=True):
    """sets: [(quads, texture, tint, wrap)]. proj(points) -> x, y (pixels), depth. Returns depth, colour, normal, sky, hit."""
    Zb = np.full(W * H, np.inf, np.float32); best = np.zeros(W * H, np.int64); C = np.zeros((W * H, 3), np.float32); Nn = np.zeros((W * H, 3), np.float32); Sk = np.zeros(W * H, np.float32); wp = np.zeros((W * H, 3), np.float32)
    for (P, U, N, S), T, tint, cut in sets:
        x, y, z = proj(P.reshape(-1, 3)); x, y = x.reshape(-1, 4), y.reshape(-1, 4); la = np.maximum(np.hypot(x[:, 1] - x[:, 0], y[:, 1] - y[:, 0]), np.hypot(x[:, 2] - x[:, 3], y[:, 2] - y[:, 3])); lb = np.maximum(np.hypot(x[:, 3] - x[:, 0], y[:, 3] - y[:, 0]), np.hypot(x[:, 2] - x[:, 1], y[:, 2] - y[:, 1])); na = np.clip(np.ceil(1.5 ** np.ceil(np.log(np.maximum(la * need, 1)) / .405)), 1, 512).astype(int); nb = np.clip(np.ceil(1.5 ** np.ceil(np.log(np.maximum(lb * need, 1)) / .405)), 1, 512).astype(int); h, w = T.shape[:2]; vis = (x.max(1) > 0) & (x.min(1) < W) & (y.max(1) > 0) & (y.min(1) < H) & (z.reshape(-1, 4).max(1) > .3); na = np.where(vis, na, 0)
        for ka in np.unique(na[na > 0]):
            for kb in np.unique(nb[na == ka]):
                idx = np.where((na == ka) & (nb == kb))[0]; a = (np.arange(ka) + .5) / ka; b = (np.arange(kb) + .5) / kb; a, b = [q.ravel() for q in np.meshgrid(a, b)]; wt = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 1).astype(np.float32); st = max(1, int(3e6 // len(wt)))
                for j in range(0, len(idx), st):
                    ii = idx[j:j + st]; uv = np.einsum('sk,qkc->qsc', wt, U[ii]).reshape(-1, 2); tx = (uv[:, 0] * w).astype(int) % w; ty = ((1 - uv[:, 1]) * h).astype(int) % h; c = T[ty, tx]; ok = np.where(c[:, 3] > cut)[0]
                    if not len(ok): continue
                    p = np.einsum('sk,qkc->qsc', wt, P[ii]).reshape(-1, 3)[ok]; X, Y, D = proj(p); X = X.astype(int); Y = Y.astype(int); g = (X >= 0) & (X < W) & (Y >= 0) & (Y < H) & (D > .05); ok = ok[g]; q = Y[g] * W + X[g]; D = D[g].astype(np.float32); o = np.argsort(-D, kind='stable'); q, ok, D = q[o], ok[o], D[o]; best[q] = np.arange(len(q)); px = q[best[q] == np.arange(len(q))]; k = best[px]; n = D[k] < Zb[px]; px, k = px[n], k[n]; Zb[px] = D[k]
                    if extra: s = ok[k]; qi, si = s // len(wt), s % len(wt); C[px] = c[s, :3] * tint; Nn[px] = np.einsum('nk,nkc->nc', wt[si], N[ii[qi]]); Sk[px] = np.einsum('nk,nk->n', wt[si], S[ii[qi]]); wp[px] = np.einsum('nk,nkc->nc', wt[si], P[ii[qi]])
    return Zb, C, Nn, Sk, wp
def prepare(t, lod, bark, tint):
    out = []
    for pc, k in ((t.wood[lod], 0), (t.leaf[lod], 1)):
        V = np.vstack([p[0] for p in pc]); N = np.vstack([p[4] for p in pc]); s = vt.sky_vis(t, V, N, k == 1); o = 0; q = []
        for p in pc: q.append((*p, s[o:o + len(p[0])])); o += len(p[0])
        out.append((quads(q), tex(f'bark_{bark}_a') if k == 0 else tex('leaf_a', 2048 if lod == 0 else 1024), np.array(tint) if k == 0 else np.ones(3), -1 if k == 0 else .36))
    return out
def ortho(o, r, u, f, sc, W, H): return lambda p: ((p - o) @ r * sc + W / 2, H / 2 - (p - o) @ u * sc, (p - o) @ f + 200)
def agx(x): x = np.clip(x, 1e-6, None); x = x * (2.2 * x + .1) / (x * (2.1 * x + .75) + .22); return np.clip(x, 0, 1) ** (1 / 2.2)
def shade(sets, eye, at, fov=38, W=700, H=700, sun=(.55, -.6, .62), ss=1, exposure=.95):
    W *= ss; H *= ss; eye, at = np.array(eye, float), np.array(at, float); f = nrm(at - eye); r = nrm(np.cross(f, [0, 0, 1.])); u = np.cross(r, f); k = H / 2 / math.tan(math.radians(fov) / 2)
    def proj(p): d = p - eye; z = d @ f; zz = np.maximum(z, .05); return (d @ r) / zz * k + W / 2, H / 2 - (d @ u) / zz * k, z
    Zb, C, N, S, P = splat(sets, proj, W, H, 1.15); sun = nrm(np.array(sun)); sr = nrm(np.cross(sun, [0, 0, 1.])); su = np.cross(sr, sun); ext = max(np.ptp(q[0].reshape(-1, 3), 0).max() for q, *_ in sets) * 1.05; c = at.copy(); SM = 900; sp = ortho(c, sr, su, -sun, SM / ext / 1.3, SM, SM); sz = splat(sets, sp, SM, SM, 1.0, False)[0]
    def lit(p, bias): x, y, d = sp(p); x = np.clip(x.astype(int), 1, SM - 2); y = np.clip(y.astype(int), 1, SM - 2); return np.mean([(sz[(y + b) * SM + x + a] > d - bias) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))], 0)
    hit = np.isfinite(Zb) & (P[:, 2] > 0); im = np.zeros((W * H, 3)); yy, xx = np.mgrid[0:H, 0:W]; ray = nrm(f + r * ((xx.ravel() - W / 2) / k)[:, None] + u * ((H / 2 - yy.ravel()) / k)[:, None]); e = np.clip(ray[:, 2] * 1.6, 0, 1)[:, None]; im[:] = np.array([.62, .74, .86]) * (1 - e) + np.array([.2, .4, .74]) * e; g = ~hit & (ray[:, 2] < -.01); gp = eye + ray[g] * (-eye[2] / ray[g, 2])[:, None]; near = np.abs(gp - at).max(1) < ext * .62; L = np.ones(len(gp)); L[near] = lit(gp[near], .05); hz = np.exp(-np.linalg.norm(gp - eye, axis=1) / 260)[:, None]; im[g] = (np.array([.34, .24, .155]) * (L[:, None] * sun[2] * 3.6 * np.array([1, .93, .82]) + np.array([.5, .62, .8]) * .55) / 3) * hz + np.array([.62, .7, .76]) * (1 - hz)
    n = nrm(N[hit]); vb = -nrm(P[hit] - eye); nd = np.clip(n @ sun, 0, 1); tr = np.clip(-(n @ sun), 0, 1) * .25; lt = lit(P[hit], .12); amb = (np.array([.5, .62, .8]) * (.5 + .5 * n[:, 2:3]) + np.array([.34, .26, .18]) * (.5 - .5 * n[:, 2:3])) * S[hit][:, None]; im[hit] = C[hit] * ((nd + tr)[:, None] * lt[:, None] * np.array([1, .93, .82]) * 3.6 + amb * 1.5) / 1.5
    im = agx(im * exposure).reshape(H, W, 3); im = im.reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3)); return Image.fromarray((im * 255).astype(np.uint8))
def view(sets, lod=0, res=560, **kw):
    P = np.concatenate([q[0].reshape(-1, 3) for q, *_ in sets]); lo, hi = P.min(0), P.max(0); h = hi[2]; w = max(h, np.ptp(P[:, 0])); return shade(sets, (w * .55, -w * 1.45, 1.7), (0, 0, h * .5), W=res, H=res, **kw)
def impostors(sets, name, t, ss=2):
    """Albedo x sky visibility seen from -Y, +X and above, orthographic."""
    P = np.concatenate([q[0].reshape(-1, 3) for q, *_ in sets]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; sz = hi - lo; r = sz.max() * 1.02; rt = max(sz[:2]) * 1.02; X, Y, Zz = np.eye(3)
    for tag, o, rr, uu, ff, e, px in (('f', (c[0], c[1], lo[2] + r / 2), X, Zz, Y, r, 384), ('s', (c[0], c[1], lo[2] + r / 2), Y, Zz, -X, r, 384), ('t', (c[0], c[1], 0), X, Y, -Zz, rt, 192)):
        W = px * ss; z, C, N, S, _ = splat(sets, ortho(np.array(o), rr, uu, ff, W / e, W, W), W, W, 1.15); hit = np.isfinite(z); f = .42 + .66 * np.clip((S - .1) / .6, 0, 1); f *= .8 + .28 * np.clip(-(nrm(N + 1e-9) @ ff), -.3, 1); col = C * f[:, None]; col = col.reshape(px, ss, px, ss, 3).sum((1, 3)); a = hit.reshape(px, ss, px, ss).sum((1, 3)); col = col / np.maximum(a, 1)[..., None]; Image.fromarray((np.dstack([np.clip(col, 0, 1) ** (1 / 2.2), a / ss ** 2]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{vt.TEX}/imp_{name}_{tag}.png')
    np.savez(f'{vt.TEX}/imp_{name}.npz', lo=lo, hi=hi, r=r, rt=rt, crown=np.r_[t.cc, t.cr])
def count(pc): return sum(len(p[1]) * (np.asarray(p[1]).shape[1] - 2) for p in pc)
if __name__ == '__main__':
    names = vt.ORDER if len(sys.argv) < 3 or sys.argv[2] == 'all' else sys.argv[2].split(','); lods = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0').split(',')]; ims = []
    for n in names:
        t0 = time.time(); t, bark = vt.SPECIES[n](); print(n, 'nodes', len(t.P), 'wood', count(t.wood[0]), 'leaf', count(t.leaf[0]), '| lod1', count(t.wood[1]), count(t.leaf[1]), 'h %.1f' % max(p[0][:, 2].max() for p in t.leaf[0]), '%.1fs' % (time.time() - t0), flush=True)
        if sys.argv[1] == 'imp': impostors(prepare(t, 0, bark, vt.TINT.get(n, (1, 1, 1))), n, t); print('  impostor %.1fs' % (time.time() - t0), flush=True); continue
        for l in lods: ims.append(view(prepare(t, l, bark, vt.TINT.get(n, (1, 1, 1)))))
        print('  render %.1fs' % (time.time() - t0), flush=True)
    if sys.argv[1] == 'imp': vt.impostor_atlas(); sys.exit()
    c = min(len(ims), 4); s = ims[0].width; o = Image.new('RGB', (c * s, -(-len(ims) // c) * s)); [o.paste(i, (k % c * s, k // c * s)) for k, i in enumerate(ims)]; o.save(f'/tmp/vt_{"_".join(names)[:40]}.png')
