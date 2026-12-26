"""Light level of veg_palms (level 2, about 60 to 75 m and beyond until the far pictures): the same trees with the same fronds in the same places, but each frond is a comb of a few wide leaflets.
Opaque, and it reads the leaf picture of level 1, so it carries none. Usage: tools/slot.sh python3 blender/assets/veg_palms_low.py && node blender/assets/veg_palms_pack.mjs"""
import sys; sys.argv = ['x']; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import veg_palms as P; from veg_palms import *
def tri(g, a, b, c, ua, ub, uc, w0, w1, ph): i = [g.add(a, ua, (w0, ph)), g.add(b, ub, (w0, ph)), g.add(c, uc, (w1, ph))]; g.face(*i)
def feather(g, base, az, e0, bend, L, q, rng):
    n = 5; Pp, F = rachis(az, e0, bend, L, n, q.get('pow', 1.5), rng.uniform(-.35, .35), rng.uniform(-1, 1) * q['twist']); Pp = [p + base for p in Pp]; ph = rng.random(); var = q['var']; pet = q['petiole']; N = 12; prev = None
    for k in range(n + 1):      # midrib as a thin ribbon
        t, u, s = F[k]; r = q['r0'] * 1.5 * (1 - .85 * k / n); row = [g.add(Pp[k] - s * r, leaf_uv(q['rcol'], var, 0, k / n), ((k / n) ** 1.6 * .7, ph)), g.add(Pp[k] + s * r, leaf_uv(q['rcol'], var, 1, k / n), ((k / n) ** 1.6 * .7, ph))]
        if prev: g.face(prev[0], prev[1], row[1], row[0])
        prev = row
    for i in range(N):
        f = pet + (1 - pet) * ((i + .5) / N) ** .94; h = (f - pet) / (1 - pet); p, t, u, s = along(Pp, F, f); ln = q['len'] * min(1, .45 + 2.6 * h) * (1 - .62 * max(0, h - .45) / .55); a = math.radians(q['a0'] + (q['a1'] - q['a0']) * h ** 1.3); w = L * (1 - pet) / N * .47
        for sd in (-1, 1):
            if rng.random() < q['miss'] * .5: continue
            dih = q['dih'] + rng.uniform(-.15, .15); d = t * math.cos(a) + (s * sd * math.cos(dih) + u * math.sin(dih)) * math.sin(a); tip = p + d * ln * rng.uniform(.88, 1.08) - UP * ln * q['droop'] * rng.uniform(.25, .6); w0 = f ** 1.6 * .7; c = q['col'] if rng.random() > .22 else q.get('col2', q['col']); A, B = p - t * w, p + t * w
            tri(g, *((A, B, tip) if sd < 0 else (B, A, tip)), leaf_uv(c, var, .1, .1), leaf_uv(c, var, .9, .1), leaf_uv(c, var, .5, .95), w0, w0 + .3, ph)
def fan(g, base, az, e0, R0, pet, q, rng, dry=False, age=1.):
    ph = rng.random(); var = rng.randint(0, 3); Pp, F = rachis(az, e0, math.radians((6 + 14 * age) if not dry else 30), pet, 2); p = Pp[-1] + base; t, u, s = F[-1]; roll = rng.uniform(-.75, .75); s = rot(s, t, roll); u = cross(s, t); tilt = rng.uniform(-.42, -.02) * (.25 + .75 * age) if not dry else rng.uniform(-1.2, -.6); t = nrm(t * math.cos(tilt) + u * math.sin(tilt)); u = cross(s, t)
    N = 9 if not dry else 6; span = math.radians(305 if not dry else 200); dl = span / N; cup = .28 if not dry else .7; col = 'dry' if dry else 'palmy'; c0 = g.add(p, leaf_uv(col, var, .5, .05), (.25, ph)); arm = lambda a, l: p + nrm(t * math.cos(a) + s * math.sin(a) + u * cup * (.35 + .65 * abs(math.sin(a / 2)))) * R0 * l - UP * R0 * l * l * (.12 + .15 * age + (1.0 if dry else 0))
    a_ = [g.add(arm(-span / 2 + dl * i, .62), leaf_uv(col, var, .1 if i % 2 else .9, .5), (.45, ph)) for i in range(N + 1)]
    for i in range(N): b = g.add(arm(-span / 2 + dl * (i + .5), rng.uniform(.95, 1.05)), leaf_uv(col, var, .5, 1), (.8, ph)); g.face(c0, a_[i], b, a_[i + 1])
    r = .035; q0 = base; i = [g.add(q0 - s * r, leaf_uv('palmy_r', var, 0, 0), (0, ph)), g.add(q0 + s * r, leaf_uv('palmy_r', var, 1, 0), (0, ph)), g.add(p + s * r, leaf_uv('palmy_r', var, 1, 1), (.25, ph)), g.add(p - s * r, leaf_uv('palmy_r', var, 0, 1), (.25, ph))]; g.face(*i)
def banana_leaf(g, base, az, e0, bend, L, W, var, lod, R, dry=False):
    n = 5 if not dry else 3; Pp, F = rachis(az, e0, bend, L, n, 1.35, R.uniform(-.3, .3), R.uniform(-.5, .5)); ph = R.random(); prev = None; c = 'ban' if not dry else 'bandry'
    for k in range(n + 1):
        x = k / n; t, u, s = F[k]; p = Pp[k] + base; w = W * (max(0, math.sin(math.pi * min(1, .06 + .92 * x) ** .82)) ** .55) * (.12 if k == 0 else 1) * R.uniform(.85, 1.1); lift = .28 * w if not dry else -.2 * w; uv = (lambda f: leaf_uv(c, var, f, x, 4)) if not dry else (lambda f: leaf_uv(c, var, f, x)); wt = x ** 1.5 * .75
        row = [g.add(p - s * w + u * lift - UP * w * R.uniform(.1, .5), uv(1), (wt + .2, ph)), g.add(p, uv(0), (wt, ph)), g.add(p + s * w + u * lift - UP * w * R.uniform(.1, .5), uv(1), (wt + .2, ph))]
        if prev: g.face(prev[0], prev[1], row[1], row[0]); g.face(prev[1], prev[2], row[2], row[1])
        prev = row
_sweep = P.sweep
def sweep(g, pts, *a, **k): return None
P.feather, P.fan, P.banana_leaf, P.sweep, P.blob = feather, fan, banana_leaf, sweep, lambda *a, **k: None
_trunk = P.trunk
def trunk(g, pts, rad, sides, strip, rep, *a, **k): P.sweep = _sweep; _trunk(g, [pts[0], pts[max(1, len(pts) // 3)], pts[2 * len(pts) // 3], pts[-1]] if len(pts) > 4 else pts, [rad[0], rad[max(1, len(pts) // 3)], rad[2 * len(pts) // 3], rad[-1]] if len(pts) > 4 else rad, 5, strip, rep); P.sweep = sweep
P.trunk = trunk
if __name__ == '__main__': reset(5); T.build() if not os.path.exists(f'{T.OUT}/leaf_a.png') else None; o = P.build_lod(1, NAMES); export(f'{ID}_lod2')
