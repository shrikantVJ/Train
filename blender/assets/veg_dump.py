"""Grows the trees of veg_hills.py and the light palms of veg_palms_low.py with numpy alone (no Blender: only their pure geometry code runs) and writes plain arrays for veg_raw2glb.mjs.
Usage: python3 blender/assets/veg_dump.py hills|palms"""
import sys, json, os, time; from unittest.mock import MagicMock
WHAT = sys.argv[1] if len(sys.argv) > 1 else 'hills'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for m in ('bpy', 'bmesh', 'mathutils', 'mathutils.bvhtree'): sys.modules[m] = MagicMock()
sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']; import numpy as np
OUT = '/home/user/work/khidki/blender/out/veg_raw'; os.makedirs(OUT, exist_ok=True); index = {}
def put(name, lod, part, mat, V, F, uv, w, N, sky):
    """glTF axes: x, z, -y. Quads become two triangles."""
    V = np.asarray(V, np.float32); T = []
    for f in F: T += [(f[0], f[1], f[2])] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
    if N is None:
        T_ = np.array(T); n = np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T_[:, k], n) for k in range(3)]
    N = np.asarray(N, np.float32); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); uv = np.asarray(uv, np.float32); g = np.c_[V[:, 0], V[:, 2], -V[:, 1], N[:, 0], N[:, 2], -N[:, 1], uv[:, 0], 1 - uv[:, 1], np.asarray(w, np.float32), np.asarray(sky, np.float32)].astype('<f4')
    f = f'{name}.{lod}.{part}'; g.tofile(f'{OUT}/{f}.v'); np.array(T, '<u4').tofile(f'{OUT}/{f}.i'); index[f] = dict(name=name, lod=lod, part=part, mat=mat, verts=len(V), tris=len(T))
if WHAT == 'hills':
    import veg_hills as H; T = H.T
    for n, make in H.SPECIES.items():
        if ONLY and n not in ONLY: continue
        t0 = time.time(); t, bark = make(); k = n.split('_')[0]
        for l, pc in ((0, [('wood', f'BARK_{bark}_{k}', t.wood[1]), ('leaf', 'LEAF_spray', t.spr[1])]), (1, [('leaf', 'LEAF_spray', t.spr[2])])):
            for part, mat, P in pc:
                V = np.vstack([p[0] for p in P]); N = np.vstack([p[4] for p in P]); F = []; o = 0
                for p in P: F += [tuple(i + o for i in f) for f in np.asarray(p[1]).tolist()]; o += len(p[0])
                put(n, l, part, mat, V, F, np.vstack([p[2] for p in P]), np.vstack([p[3] for p in P]), N, H.sky_vis(t, V, N, part == 'leaf'))
        print(n, 'tris', sum(v['tris'] for v in index.values() if v['name'] == n and v['lod'] == 0), sum(v['tris'] for v in index.values() if v['name'] == n and v['lod'] == 1), 'height %.1f' % max(p[0][:, 2].max() for p in t.spr[1]), 'width %.1f' % (2 * max(abs(p[0][:, 0]).max() for p in t.spr[1])), f'{time.time() - t0:.1f}s', flush=True)
    json.dump({f'BARK_{b}_{k}': list(H.TINT.get(k, (1, 1, 1))) for b in ('fissure', 'plate', 'smooth') for k in H.TINT} | {'LEAF_spray': [1, 1, 1]}, open(f'{H.TEX}/mats.json', 'w'))
else:
    import veg_palms_low as L; P = L.P
    for n, make in P.SPECIES.items():
        leaf, bark = make(n, 1); A = np.array(leaf.v); lo, hi = A.min(0), A.max(0); c = (lo + hi) / 2; r = (hi - lo) / 2 + .1
        for part, mat, g in (('leaf', 'LEAF_palm', leaf), ('bark', 'BARK_palm', bark)): V = np.array(g.v); q = (V - c) / r; d = np.linalg.norm(q, axis=1); put(n, 2, part, mat, V, g.f, g.uv, g.w, None, np.clip(.30 + .55 * d + .25 * q[:, 2], .2, 1) if part == 'leaf' else np.clip(.95 - .5 * np.exp(-(hi[2] - V[:, 2]) / 1.5), .3, 1) * (.62 + .38 * np.clip(V[:, 2] / .5, 0, 1)))
        print(n, leaf.count() + bark.count(), 'tris', flush=True)
json.dump(index, open(f'{OUT}/{WHAT}.json', 'w'))
