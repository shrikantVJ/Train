"""Track geometry for 12951. Reuses RailNet, hv and the cleaned station table made by tools/data (import only, nothing there is changed).
Result (cached in data/build/geom_12951.pkl): evenly spaced centreline, station chainages, a projector from lat/lon to chainage."""
import heapq, math, os, pickle, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl'); sys.path.insert(0, f'{ROOT}/tools/data')
from railnet import RailNet, hv
D2R = math.pi / 180; R = 6371008.8; STEP = 100; LEAD = 420; TAIL = 700  # Mumbai Central is a dead end: only a short lead-in exists before the first stop
CACHE = f'{ROOT}/data/build/geom_12951.pkl'

def corridor(P, km=4.0):
    """survey lines that come within a few km of the stations: a small file, so the network loads in seconds instead of minutes"""
    import json, tempfile
    pts = []
    for a, b in zip(P, P[1:]): n = int(hv(a, b) // 1000) + 1; pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    c = 0.05; near = {(int(x / c) + i, int(y / c) + j) for x, y in pts for i in (-1, 0, 1) for j in (-1, 0, 1)}; keep = []
    for f in json.load(open(f'{DL}/rw/dr.geojson'))['features']:
        g = f.get('geometry')
        if not g: continue
        for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            run = []
            for q in l + [None]:
                if q is not None and (int(q[0] / c), int(q[1] / c)) in near: run.append(q[:2]); continue
                if len(run) > 1: keep.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=run)))
                run = []
    t = os.path.join(tempfile.mkdtemp(prefix='k12951'), 'rail.json'); json.dump(dict(type='FeatureCollection', features=keep), open(t, 'w')); print('corridor lines', len(keep)); return t

def rails(ll, codes):
    """cheapest continuous path along surveyed track through candidate nodes at every listed station"""
    net = RailNet(corridor([ll[c] for c in ll]))
    cand = lambda c, r=700: {i: d * 1.5 for d, i in net.near(ll[c], r)[:70] if net.size[net.comp[i]] > 200}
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
    lay, cur = [], cand(codes[0])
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
    k = int(sg * 3.5) + 1; w = np.exp(-0.5 * (np.arange(-k, k + 1) / sg) ** 2); w /= w.sum(); e = np.concatenate([2 * a[0] - a[k:0:-1], a, 2 * a[-1] - a[-2:-k - 2:-1]]); return np.convolve(e, w, 'valid')
def curv(x, y, m=3):
    h = np.unwrap(np.arctan2(y[m:] - y[:-m], x[m:] - x[:-m])); k = np.zeros(len(x)); kk = np.abs(h[m:] - h[:-m]) / (m * 20); k[m:m + len(kk)] = kk; return k
def straight(a, b, dist):
    L = hv(a, b); return (b[0] + (b[0] - a[0]) / L * dist, b[1] + (b[1] - a[1]) / L * dist)

def back(P, dist):
    """point `dist` metres into the path, so an end direction is not decided by one short survey segment"""
    d = 0
    for a, b in zip(P, P[1:]):
        d += hv(a, b)
        if d > dist: return b
    return P[-1]
def curve(P, rmin=400.0):
    P = [straight(back(P, 250), P[0], LEAD)] + P + [straight(back(P[::-1], 250), P[-1], TAIL)]
    x0, y0 = fwd(P); x, y = resample(x0, y0, 20.0); sx, sy = gauss(x, 5), gauss(y, 5)
    for it in range(80):
        bad = curv(sx, sy) > 1 / rmin
        if not bad.any(): break
        m = np.clip(gauss(np.convolve(bad, np.ones(15), 'same').clip(0, 1).astype(float), 6), 0, 1); sx, sy = sx * (1 - m) + gauss(sx, 5) * m, sy * (1 - m) + gauss(sy, 5) * m
    print('raw km', len(x) * .02, 'smoothing', it, 'max shift m', round(float(np.max(np.hypot(sx - x, sy - y)))), 'min R', round(float(1 / curv(sx, sy).max())))
    X, Y = resample(sx, sy, float(STEP))
    for _ in range(3): X, Y = resample(X, Y, float(STEP))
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

def load(ll=None, codes=None, fresh=False):
    if not fresh and os.path.exists(CACHE): lon, lat = pickle.load(open(CACHE, 'rb')); return Line(lon, lat)
    lon, lat = curve(rails(ll, codes)); pickle.dump((lon, lat), open(CACHE, 'wb')); return Line(lon, lat)
