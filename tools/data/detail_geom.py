"""Track geometry for a hand-detailed route: rails between the given stations, smoothed to railway curves and resampled every 100 m.
Same method as tools/data12951/geom.py, with the lead-in, tail and curve limits as arguments. Results are cached in data/build/geom_<no>.pkl."""
import heapq, json, math, os, pickle, sys, tempfile
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl'); sys.path.insert(0, f'{ROOT}/tools/data')
from railnet import RailNet, hv
D2R = math.pi / 180; R = 6371008.8; STEP = 100

def corridor(P, add=()):
    """survey lines within a few km of the stations: a small file, so the network loads in seconds"""
    pts = []
    for a, b in zip(P, P[1:]): n = int(hv(a, b) // 1000) + 1; pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    c = 0.05; near = {(int(x / c) + i, int(y / c) + j) for x, y in pts + P[-1:] for i in (-1, 0, 1) for j in (-1, 0, 1)}; keep = []
    for f in json.load(open(f'{DL}/rw/dr.geojson'))['features']:
        g = f.get('geometry')
        if not g: continue
        for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            run = []
            for q in l + [None]:
                if q is not None and (int(q[0] / c), int(q[1] / c)) in near: run.append(q[:2]); continue
                if len(run) > 1: keep.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=run)))
                run = []
    keep += [dict(type='Feature', geometry=dict(type='LineString', coordinates=[list(q) for q in l])) for l in add]  # short links drawn by us where the survey has a hole
    t = os.path.join(tempfile.mkdtemp(prefix='khidki-net'), 'rail.json'); json.dump(dict(type='FeatureCollection', features=keep), open(t, 'w')); return t

def rails(ll, codes, reach=700, add=()):
    """cheapest continuous path along surveyed track through candidate nodes at every listed station"""
    net = RailNet(corridor([ll[c] for c in ll], add)); cand = lambda c: {i: d * 1.5 for d, i in net.near(ll[c], reach)[:70] if net.size[net.comp[i]] > 200}
    def layer(srcn, dst, goal):
        best, prev, q, done, first = {}, {}, [], {}, None; h = lambda i: max(0.0, hv(net.xy[i], goal) - 2500)
        for n, c in srcn.items(): best[n] = c; prev[n] = -1; heapq.heappush(q, (c + h(n), c, n))
        while q:
            f, c, u = heapq.heappop(q)
            if c > best[u]: continue
            if u in dst: done[u] = c + dst[u]; first = first or f
            if first and (f > first + 1800 or len(done) == len(dst)): break
            for v, w in net.adj[u]:
                if c + w < best.get(v, 1e18): best[v] = c + w; prev[v] = u; heapq.heappush(q, (c + w + h(v), c + w, v))
        return done, prev
    lay, cur = [], cand(codes[0]); assert cur, codes[0]
    for c in codes[1:]:
        done, prev = layer(cur, cand(c), ll[c]); assert done, c; lay.append(prev); cur = done
    u = min(cur, key=cur.get); path = [u]
    for prev in lay[::-1]:
        while prev[u] != -1: u = prev[u]; path.append(u)
    return [net.xy[i] for i in path[::-1]]

def fwd(P):
    x, z = [0.0], [0.0]
    for (lo, la), (po, pa) in zip(P[1:], P): x.append(x[-1] + math.cos((la + pa) / 2 * D2R) * R * (lo - po) * D2R); z.append(z[-1] + R * (la - pa) * D2R)
    return np.array(x), np.array(z)
def inv(x, z, p0):
    la = p0[1] + z / R / D2R; lo = np.empty_like(la); lo[0] = p0[0]; mid = np.cos((la[1:] + la[:-1]) / 2 * D2R); lo[1:] = p0[0] + np.cumsum(np.diff(x) / R / D2R / mid); return lo, la
def resample(x, y, ds):
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); keep = np.concatenate([[True], np.diff(d) > 1e-6]); d, x, y = d[keep], x[keep], y[keep]; t = np.arange(int(d[-1] // ds) + 1) * ds; return np.interp(t, d, x), np.interp(t, d, y)
def gauss(a, sg):
    if sg < 0.5: return a
    k = int(sg * 3.5) + 1; w = np.exp(-0.5 * (np.arange(-k, k + 1) / sg) ** 2); w /= w.sum(); e = np.concatenate([2 * a[0] - a[k:0:-1], a, 2 * a[-1] - a[-2:-k - 2:-1]]); return np.convolve(e, w, 'valid')
def curv(x, y, m=3):
    h = np.unwrap(np.arctan2(y[m:] - y[:-m], x[m:] - x[:-m])); k = np.zeros(len(x)); kk = np.abs(h[m:] - h[:-m]) / (m * 20); k[m:m + len(kk)] = kk; return k
def straight(a, b, dist):
    L = hv(a, b); return (b[0] + (b[0] - a[0]) / L * dist, b[1] + (b[1] - a[1]) / L * dist)
def back(P, dist):
    d = 0
    for a, b in zip(P, P[1:]):
        d += hv(a, b)
        if d > dist: return b
    return P[-1]
def balloon(P, at, Q=430.0):
    """The train changes ends at `at` and goes back over the same rails. A rider cannot follow a hairpin, so past the platform it becomes a loop (artistic), as src/data/curve.ts does."""
    k = min((i for i in range(2, len(P) - 2) if hv(back(P[i::-1], 350), back(P[i:], 350)) < 150), key=lambda i: hv(P[i], at)); a = back(P[k::-1], 500); la, lo = P[k][1], P[k][0]; c = math.cos(la * D2R); x, y = (lo - a[0]) * c, la - a[1]; h = math.hypot(x, y); ux, uy = x / h, y / h
    put = lambda f, l: (lo + (f * ux - l * uy) / 111195 / c, la + (f * uy + l * ux) / 111195); g = lambda d: math.sin(d * D2R); w = lambda d: math.cos(d * D2R)
    o = [put(Q * g(d), Q * (1 - w(d))) for d in range(10, 61, 10)] + [put(math.sqrt(3) * Q + Q * w(d), Q * g(d)) for d in range(140, -141, -10)] + [put(Q * g(d), -Q * (1 - w(d))) for d in range(60, 9, -10)]; print('  turns back at', round(la, 4), round(lo, 4), 'drawn as a loop'); return P[:k + 1] + o + P[k:]
def curve(P, lead, tail, rmin, tight, ll):
    """tight: [(station a, station b, radius m, smoothing[, keep])] for ghat sections where the real line is sharper than rmin"""
    P = [straight(back(P, 250), P[0], lead)] + P + [straight(back(P[::-1], 250), P[-1], tail)]; x0, y0 = fwd(P); x, y = resample(x0, y0, 20.0); lo, la = inv(x, y, P[0])
    near = lambda c: int(np.argmin(((lo - ll[c][0]) * math.cos(ll[c][1] * D2R)) ** 2 + (la - ll[c][1]) ** 2)); lim = np.full(len(x), 1.0 / rmin); keep = any(len(t) > 4 for t in tight)  # keep: a line full of horseshoe curves, where averaging the points would shrink every bend
    sx, sy = gauss(x, 5), gauss(y, 5)
    for a, b, r, sg, *_ in tight:
        i, j = sorted((near(a), near(b))); m = np.zeros(len(x)); m[i:j] = 1; m = gauss(m, 15); sx, sy = sx * (1 - m) + gauss(x, sg) * m, sy * (1 - m) + gauss(y, sg) * m; lim = np.where(m > 0.5, 1.0 / r, lim)
    if keep:  # spread the turning along the line instead, then lay the line back on the survey
        sx, sy = gauss(x, 1.5), gauss(y, 1.5); top = 0.93 * gauss(lim, 6)
        for _ in range(6):
            h = np.unwrap(np.arctan2(np.diff(sy), np.diff(sx))); k = gauss(np.diff(h, prepend=h[0]) / 20, 2.5); w = top[:len(k)]
            for _ in range(600):
                c = np.clip(k, -w, w); e = k - c
                if np.abs(e).max() < 1e-6: break
                k = c + gauss(e, 3)
            h = h[0] + np.cumsum(k) * 20; px, py = np.concatenate([[sx[0]], sx[0] + np.cumsum(np.cos(h)) * 20]), np.concatenate([[sy[0]], sy[0] + np.cumsum(np.sin(h)) * 20]); sx, sy = px + gauss(x - px, 22), py + gauss(y - py, 22)
    for it in range(120):
        bad = curv(sx, sy) > lim
        if keep or not bad.any(): break
        m = np.clip(gauss(np.convolve(bad, np.ones(15), 'same').clip(0, 1).astype(float), 6), 0, 1); sx, sy = sx * (1 - m) + gauss(sx, 5) * m, sy * (1 - m) + gauss(sy, 5) * m
    sh = np.hypot(sx - x, sy - y); j = int(np.argmax(sh))
    if sh[j] > 60: print('  most shifted near', round(float(la[j]), 4), round(float(lo[j]), 4), min(ll, key=lambda c: hv(ll[c], (lo[j], la[j]))), 'km', round(j * .02, 1), 'still tight at', sorted({min(ll, key=lambda c: hv(ll[c], (lo[i], la[i]))) for i in np.where(curv(sx, sy) > lim)[0]}))
    print('raw km', round(len(x) * .02, 1), 'smoothing passes', it, 'max shift m', round(float(np.max(np.hypot(sx - x, sy - y)))), 'min radius', round(float(1 / curv(sx, sy).max())))
    if keep:  # walk the curve in straight steps of 100 m, so bends keep their radius
        X, Y = resample(sx, sy, 1.0); k = [0]
        while True:
            i = k[-1] + int(STEP); d = np.hypot(X[i:i + 40] - X[k[-1]], Y[i:i + 40] - Y[k[-1]]); j = np.nonzero(d >= STEP)[0]
            if not len(j): break
            k.append(i + int(j[0]))
        return inv(X[k], Y[k], P[0])
    X, Y = resample(sx, sy, float(STEP))
    for _ in range(12):
        X, Y = resample(X, Y, float(STEP))
        if np.hypot(np.diff(X), np.diff(Y)).min() > STEP - 1.5: break
    return inv(X, Y, P[0])

class Line:
    def __init__(s, lon, lat): s.lon, s.lat, s.N, s.len = lon, lat, len(lon), (len(lon) - 1) * STEP
    def proj(s, p, a=0, b=None):
        """(distance m, chainage m, signed offset m, right positive) of lon/lat p, searched in samples a..b"""
        a = max(0, a); b = s.N if b is None else min(s.N, b); cs = math.cos(p[1] * D2R); i = a + int(np.argmin(((s.lon[a:b] - p[0]) * cs) ** 2 + (s.lat[a:b] - p[1]) ** 2)); best = (1e18, 0.0, 0.0)
        for j in (i - 1, i):
            if j < 0 or j + 1 >= s.N: continue
            ax, ay, bx, by = (s.lon[j + 1] - s.lon[j]) * cs, s.lat[j + 1] - s.lat[j], (p[0] - s.lon[j]) * cs, p[1] - s.lat[j]; t = min(1, max(0, (ax * bx + ay * by) / (ax * ax + ay * ay))); d = math.hypot(bx - t * ax, by - t * ay) * 111195
            if d < best[0]: best = (d, (j + t) * STEP, d * (1 if ax * by - ay * bx < 0 else -1))
        return best
    def at(s, c): i = min(s.N - 2, max(0, int(c // STEP))); t = c / STEP - i; return float(s.lat[i] + (s.lat[i + 1] - s.lat[i]) * t), float(s.lon[i] + (s.lon[i + 1] - s.lon[i]) * t)
    def dir(s, c):
        i = min(s.N - 4, max(3, int(c // STEP))); return (s.lon[i + 3] - s.lon[i - 3]) * math.cos(s.lat[i] * D2R), s.lat[i + 3] - s.lat[i - 3]

def load(no, ll, codes, lead, tail, rmin=400.0, tight=(), fresh=False, add=(), turn=()):
    cache = f'{ROOT}/data/build/geom_{no}.pkl'
    if not fresh and os.path.exists(cache): lon, lat = pickle.load(open(cache, 'rb')); return Line(lon, lat)
    P = rails(ll, codes, add=add)
    for c in turn: P = balloon(P, ll[c])
    lon, lat = curve(P, lead, tail, rmin, tight, ll); pickle.dump((lon, lat), open(cache, 'wb')); return Line(lon, lat)
