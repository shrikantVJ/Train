"""Hand-tuned route file for 22102: full-resolution rails, real stops, layouts, features, biomes, elevation.   python3 tools/data/build_route.py
Reads data/source/route22102/*.json (other agents) when present and falls back honestly when not. Run build.py first."""
import json, gzip, math, os, sys, pickle, heapq, bisect
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from railnet import RailNet, hv
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl'); SRC = f'{ROOT}/data/source/route22102'
W = pickle.load(open(f'{ROOT}/data/build/work.pkl', 'rb')); S, E = W['S'], W['edges']; D2R = math.pi / 180; STEP = 100; LEAD = 1500; TAIL = 350
def src(n):
    try: return json.load(open(f'{SRC}/{n}.json'))
    except Exception as e: print('missing', n, type(e).__name__); return None
tt, stn, con, geo, bio = src('timetable'), src('stations'), src('consist'), src('geography'), src('biomes')
tt = tt.get('stops') if isinstance(tt, dict) else tt; stops = tt; codes = [s['code'] for s in stops]; km = [s['km'] for s in stops]
ll = lambda c: S[c]['ll']

# ---- 1. every station on the way: shortest chain through the hops slow trains make
G = {}
for (a, b), P in E.items(): d = sum(hv(p, q) for p, q in zip(P, P[1:])) / 1000; w = d + 0.0006 * d * d; G.setdefault(a, []).append((b, w)); G.setdefault(b, []).append((a, w))
def chain(a, b):
    best, prev, q = {a: 0}, {}, [(0, a)]
    while q:
        c, u = heapq.heappop(q)
        if u == b: break
        if c > best[u]: continue
        for v, w in G.get(u, ()):
            if c + w < best.get(v, 1e9): best[v] = c + w; prev[v] = u; heapq.heappush(q, (c + w, v))
    o = [b]
    while o[-1] != a: o.append(prev[o[-1]])
    return o[::-1]
way = [codes[0]]
for a, b in zip(codes, codes[1:]): way += chain(a, b)[1:]

# ---- 2. rails: cheapest continuous path through candidate track nodes at every halt
net = RailNet(f'{DL}/rw/dr.geojson')
def cand(c, r=700): return {i: d * 1.5 for d, i in net.near(ll(c), r)[:70] if net.size[net.comp[i]] > 200}
def layer(srcn, dst, goal):
    best, prev, q = {}, {}, []; h = lambda i: max(0.0, hv(net.xy[i], goal) - 2500); done = {}; first = None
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
for c in codes[1:]: done, prev = layer(cur, cand(c), ll(c)); assert done, c; lay.append(prev); cur = done
u = min(cur, key=cur.get); path = [u]
for prev in lay[::-1]:
    while prev[u] != -1: u = prev[u]; path.append(u)
path = path[::-1]; P = [net.xy[i] for i in path]
def extend(i, frm, dist):  # keep following the rails straight on past the end
    o, prev, d = [], frm, 0
    while d < dist:
        a, b = net.xy[prev], net.xy[i]; bx = None
        for v, w in net.adj[i]:
            if v == prev or w > 400: continue
            p = net.xy[v]; cs = math.cos(b[1] * D2R); v1 = ((b[0] - a[0]) * cs, b[1] - a[1]); v2 = ((p[0] - b[0]) * cs, p[1] - b[1]); k = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2) + 1e-15)
            if k > 0.8 and (bx is None or k > bx[0]): bx = (k, v, w)
        if bx: prev, i, d = i, bx[1], d + bx[2]; o.append(net.xy[i])
        else:
            L = hv(a, b); r = dist - d; o.append((b[0] + (b[0] - a[0]) / L * r, b[1] + (b[1] - a[1]) / L * r)); break
    return o
P = extend(path[0], path[1], LEAD)[::-1] + P + extend(path[-1], path[-2], TAIL)

# ---- 3. metric curve: resample 20 m, smooth, enforce railway radii
class Loc:  # same local metric as src/sim/routeTrack.ts
    def fwd(s, P):
        x, z = [0.0], [0.0]; R = 6371008.8
        for (lo, la), (po, pa) in zip(P[1:], P): x.append(x[-1] + math.cos((la + pa) / 2 * D2R) * R * (lo - po) * D2R); z.append(z[-1] + R * (la - pa) * D2R)
        return np.array(x), np.array(z)
    def inv(s, x, z, p0):
        R = 6371008.8; la = p0[1] + z / R / D2R; lo = np.empty_like(la); lo[0] = p0[0]; mid = np.cos((la[1:] + la[:-1]) / 2 * D2R); lo[1:] = p0[0] + np.cumsum(np.diff(x) / R / D2R / mid); return lo, la
loc = Loc()
def resample(x, y, ds):
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); keep = np.concatenate([[True], np.diff(d) > 1e-6]); d, x, y = d[keep], x[keep], y[keep]; n = int(d[-1] // ds) + 1; t = np.arange(n) * ds; return np.interp(t, d, x), np.interp(t, d, y)
def gauss(a, sg):
    if sg < 0.5: return a
    k = int(sg * 3.5) + 1; w = np.exp(-0.5 * (np.arange(-k, k + 1) / sg) ** 2); w /= w.sum(); e = np.concatenate([2 * a[0] - a[k:0:-1], a, 2 * a[-1] - a[-2:-k - 2:-1]]); return np.convolve(e, w, 'valid')
def radius(x, y, m=3):
    dx, dy = x[m:] - x[:-m], y[m:] - y[:-m]; h = np.unwrap(np.arctan2(dy, dx)); k = np.zeros(len(x)); kk = np.abs(h[m:] - h[:-m]) / (m * 20); k[m:m + len(kk)] = kk; return k
x0, y0 = loc.fwd(P); x, y = resample(x0, y0, 20.0); raw_len = (len(x) - 1) * 20
def cum_near(c, xs, ys, lo=0, hi=None):
    # position of a lat/lon in the local frame: offset from the closest path vertex
    pass
lonr, latr = loc.inv(x, y, P[0])
def idx(p, lon, lat, a=0, b=None):
    b = len(lon) if b is None else b; d = ((lon[a:b] - p[0]) * math.cos(p[1] * D2R)) ** 2 + (lat[a:b] - p[1]) ** 2; i = int(np.argmin(d)); return a + i, math.sqrt(d[i]) * 111195
ik, il = idx(ll('KJT'), lonr, latr)[0], idx(ll('LNL'), lonr, latr)[0]; g0, g1 = min(ik, il), max(ik, il)
ghat = np.zeros(len(x)); ghat[g0:g1] = 1
sx, sy = np.where(ghat > 0, gauss(x, 3), gauss(x, 5)), np.where(ghat > 0, gauss(y, 3), gauss(y, 5)); gm = gauss(ghat, 15); sx, sy = gauss(x, 5) * (1 - gm) + gauss(x, 3) * gm, gauss(y, 5) * (1 - gm) + gauss(y, 3) * gm
for it in range(60):
    lim = 1 / np.where(gm > 0.5, 230.0, 380.0); k = radius(sx, sy); bad = k > lim
    if not bad.any(): break
    m = np.clip(gauss(np.convolve(bad, np.ones(15), 'same').clip(0, 1), 6), 0, 1); sx, sy = sx * (1 - m) + gauss(sx, 5) * m, sy * (1 - m) + gauss(sy, 5) * m
print('raw km', raw_len / 1000, 'smooth iterations', it, 'max shift m', float(np.max(np.hypot(sx - x, sy - y))), 'min R', float(1 / radius(sx, sy).max()))
X, Y = resample(sx, sy, float(STEP))
for _ in range(3): X, Y = resample(X, Y, float(STEP))  # chords become even
lon, lat = loc.inv(X, Y, P[0]); N = len(X); LEN = (N - 1) * STEP
def proj(p, a=0, b=None):
    i, _ = idx(p, lon, lat, a, b); cs = math.cos(p[1] * D2R); best = (1e18, 0.0, 0.0)
    for j in (i - 1, i):
        if j < 0 or j + 1 >= N: continue
        ax, ay, bx, by = (lon[j + 1] - lon[j]) * cs, lat[j + 1] - lat[j], (p[0] - lon[j]) * cs, p[1] - lat[j]; t = min(1, max(0, (ax * bx + ay * by) / (ax * ax + ay * ay))); d = math.hypot(bx - t * ax, by - t * ay) * 111195; side = 1 if ax * by - ay * bx < 0 else -1
        if d < best[0]: best = (d, (j + t) * STEP, d * side)
    return best  # distance, s, signed offset (right positive)
sstop = []; a = 0
for c in codes: d, s, _ = proj(ll(c), a); sstop.append(s); a = int(s // STEP); print(f'{c}:{(s - sstop[0]) / 1000:.1f}/{km[len(sstop) - 1]} ({d:.0f} m)', end='  ')
print('\nlength', LEN / 1000, 'MDU-LTT', (sstop[-1] - sstop[0]) / 1000)
km2s = lambda k: float(np.interp(k, km, sstop))

# ---- 4. stations passed
seed = {q[0]: q for q in (src('passing_seed') or [])}; pas = {}; extra = (stn or {}).get('passing', []) if isinstance(stn, dict) else []
for i, c in enumerate(way): pas[c] = (S[c]['name'], ll(c))
for c, q in seed.items(): pas.setdefault(c, (q[1], (q[3], q[2])))
for q in extra:
    if q.get('lat') and q.get('lon'): pas.setdefault(q['code'], (q['name'], (q['lon'], q['lat'])))
from nice import nice, junk
nm = {q['code']: q['name'] for q in extra}; passing = []; used = []
for c, (n, p) in pas.items():
    if c in codes: continue
    d, s, _ = proj(p)
    if d < 900 and s > sstop[0] and s < sstop[-1]: junk(c, n) or passing.append(dict(code=c, name=nice(nm.get(c, n)), s=round(s)))
    else: used.append((c, round(d)))
passing += [dict(code=c, name=q['name'], s=round(s)) for c, q, s in zip(codes, stops, sstop)]; passing.sort(key=lambda q: q['s']); o = []
sim = lambda a, b: a[:4].lower() == b[:4].lower()
for q in passing:  # the same place under an old and a new code
    if o and (q['s'] - o[-1]['s'] < 450 and (q['code'] in codes or o[-1]['code'] in codes) or q['s'] - o[-1]['s'] < 900 and sim(q['name'], o[-1]['name'])):
        if q['code'] in codes: o[-1] = q
        continue
    o.append(q)
passing = o; print('passing', len(passing), 'off the line', used)

# ---- 5. elevation
dem = np.load(f'{ROOT}/data/build/dem.npy').astype(float); la0, lo0, ds = json.load(open(f'{ROOT}/data/build/dem.json'))
fy, fx = (lat - la0) / ds, (lon - lo0) / ds; iy, ix = fy.astype(int), fx.astype(int); ty, tx = fy - iy, fx - ix
z = dem[iy, ix] * (1 - ty) * (1 - tx) + dem[iy, ix + 1] * (1 - ty) * tx + dem[iy + 1, ix] * ty * (1 - tx) + dem[iy + 1, ix + 1] * ty * tx; z = gauss(z, 25)
ctrl = {}
for c, q, s in zip(codes, stops, sstop):
    e = q.get('elev') or (stn or {}).get(c, {}).get('elev')
    if e is not None: ctrl[s] = float(e)
# Bhor Ghat: published ruling grade 1 in 37 between Karjat and Lonavala; station heights from public station pages, see docs/DATA.md
for c, e in (('KJT', 61.0), ('KAD', 547.0), ('LNL', 622.0)): ctrl[proj(ll(c))[1]] = e
for q in extra:
    if q.get('elev') is not None:
        r = [p for p in passing if p['code'] == q['code']]
        if r: ctrl[float(r[0]['s'])] = float(q['elev'])
ks = sorted(ctrl); sv = np.arange(N) * STEP; res = np.interp(sv, ks, [ctrl[k] - z[int(k // STEP)] for k in ks]); zz = z + res; base = np.interp(sv, ks, [ctrl[k] for k in ks]); sp = proj(ll('PUNE'))[1]; sl0 = proj(ll('LNL'))[1]; wd = gauss(np.where((sv > sp) & (sv < sl0), 0.15, 1.0), 20); zz = base + (zz - base) * wd  # the coarse grid mixes ridge and valley west of Pune
print('DEM minus station', [(round(k / 1000), round(z[int(k // STEP)] - ctrl[k])) for k in ks])
sg, sl = sorted((proj(ll('KJT'))[1], proj(ll('LNL'))[1])); gi = (sv > sg) & (sv < sl); kk = [k for k in ks if sg - 1 <= k <= sl + 1]; zz[gi] = np.interp(sv[gi], kk, [ctrl[k] for k in kk])
gmax = np.where((sv > sg - 200) & (sv < sl + 200), 1 / 37, 1 / 110)
def lim(z, sgn):
    z = z * sgn
    for i in range(1, N): z[i] = min(z[i], z[i - 1] + gmax[i] * STEP)
    for i in range(N - 2, -1, -1): z[i] = min(z[i], z[i + 1] + gmax[i] * STEP)
    return z * sgn
rng = np.random.default_rng(22102); wob = gauss(rng.normal(0, 1, N), 9); wob *= 2.2 / wob.std(); flat = np.ones(N)
for p in passing: flat *= 1 - np.exp(-((sv - p['s']) / 700.0) ** 2)
zz = zz + wob * flat * np.where(gi, 0.0, 1.0); zz = 0.5 * (lim(zz.copy(), 1) + lim(zz.copy(), -1))
for s in sstop: m = np.exp(-((sv - s) / 450.0) ** 4); zz = zz * (1 - m) + m * np.interp(s, sv, zz)  # platforms are level
zz = gauss(zz, 2.0); zz = np.maximum(0.5 * (lim(zz.copy(), 1) + lim(zz.copy(), -1)), 2.5); gr = np.diff(zz) / STEP; ce = [float(np.interp(k, sv, zz) - ctrl[k]) for k in ks]; zz = np.maximum(zz - np.interp(sv, ks, ce), 2.5); gr = np.diff(zz) / STEP
print('station error m', {c: round(float(np.interp(s, sv, zz) - ctrl[s])) for c, s in zip(codes, sstop) if s in ctrl and abs(np.interp(s, sv, zz) - ctrl[s]) > 4}); print('max grade 1 in', round(1 / np.abs(gr[~gi[1:]]).max()), 'ghat 1 in', round(1 / np.abs(gr[gi[1:]]).max()), 'elev', zz.min(), zz.max())

# ---- 6. biomes, features
B = [dict(s0=round(km2s(b['kmFrom'])), s1=round(km2s(b['kmTo'])), id=b['id']) for b in bio] if bio else []
if B:
    B[0]['s0'] = 0; B[-1]['s1'] = LEN
    for a, b in zip(B, B[1:]): b['s0'] = a['s1']
    B = [b for b in B if b['s1'] > b['s0']]
F = []; far = []
for f in (geo.get('features', geo) if isinstance(geo, dict) else geo) or []:
    p = (f['lon'], f['lat']) if f.get('lat') is not None and f.get('lon') is not None else None; k = f.get('kmFromOrigin'); s = None; off = None
    side = f.get('side') or 0
    if p:
        kk = km2s(k) if k is not None else None; a, b = (max(0, int((kk - 25000) // STEP)), min(N, int((kk + 25000) // STEP))) if kk is not None else (0, N); d, s, off = proj(p, a, b)
        if side == 0 and d > 1500 or side and d > max(6000, 1.6 * (f.get('offsetM') or 0) + 3000):
            far.append((f.get('name'), f['type'], round(d))); s = None
    if s is None:
        if k is None: continue
        s = km2s(k)
    if f.get('lat2') is not None and f.get('lon2') is not None and f['type'] in ('tunnel', 'cutting', 'embankment', 'bridge', 'river', 'town'):
        d2, s2, _ = proj((f['lon2'], f['lat2']), max(0, int(s // STEP) - 300), min(N, int(s // STEP) + 300)); s0, s1 = (min(s, s2), max(s, s2)) if d2 < 900 else (s, s)
        s = (s0 + s1) / 2
    L = float(f.get('lengthM') or {'levelcrossing': 10, 'road': 24, 'landmark': 60, 'town': 3000, 'hill': 1500, 'lake': 800, 'river': 120, 'junction': 600}.get(f['type'], 100)); o = dict(type=f['type'], s0=round(max(0, s - L / 2)), s1=round(min(LEN, s + L / 2)), side=side, name=f.get('name'), approx=bool(f.get('approx', True)))
    par = {k: v for k, v in (f.get('params') or {}).items() if isinstance(v, (int, float, str))}; ast = f.get('asset') or par.pop('asset', None)
    if ast: o['asset'] = ast
    d = f.get('offsetM'); 
    if side and d is not None: o['d'] = abs(d)
    elif side and off is not None: o['d'] = round(abs(off))
    if par: o['params'] = par
    if f.get('source'): o['source'] = f['source']
    F.append(o)
solid = [f for f in F if f['type'] == 'tunnel'] ; moved = 0
for f in F:  # nothing may sit in a tunnel; roads and crossings also keep off bridges
    for t in solid + ([b for b in F if b['type'] == 'bridge'] if f['type'] in ('levelcrossing', 'road') else []):
        if t is f or f['type'] not in ('bridge', 'river', 'levelcrossing', 'cutting', 'embankment', 'road') or f['s1'] <= t['s0'] or f['s0'] >= t['s1'] or (f['type'] == 'road' and t['type'] == 'tunnel'): continue
        w = f['s1'] - f['s0']; moved += 1
        if f['type'] in ('bridge', 'river', 'cutting', 'embankment') and w > 60: # trim to the nearer side
            if f['s0'] + f['s1'] < t['s0'] + t['s1']: f['s1'] = max(f['s0'] + 10, t['s0'] - 4)
            else: f['s0'] = min(f['s1'] - 10, t['s1'] + 4)
        else: f['s0'] = t['s1'] + 60 if f['s0'] + f['s1'] > t['s0'] + t['s1'] else t['s0'] - 60 - w; f['s1'] = f['s0'] + w; f['approx'] = True
print('conflicts settled', moved)
F.sort(key=lambda f: f['s0']); print('biomes', len(B), 'features', len(F), 'moved to km because lat/lon is off the line', far[:20])

# ---- 7. write
st_out = {k: v for k, v in (stn or {}).items() if k != 'passing'}; so = []
for q, s, c in zip(stops, sstop, codes):
    i = min(N - 2, int(s // STEP)); t = s / STEP - i; q = {k: v for k, v in q.items() if k in ('code', 'name', 'km', 'arr', 'dep', 'platform', 'elev', 'state', 'zone', 'approx') and v is not None or k in ('arr', 'dep')}; q['lat'] = round(float(lat[i] + (lat[i + 1] - lat[i]) * t), 6); q['lon'] = round(float(lon[i] + (lon[i + 1] - lon[i]) * t), 6); so.append(q)
    if c in st_out: st_out[c]['elev'] = round(float(np.interp(s, sv, zz)), 1)
R = dict(trainNo='22102', name='Madurai - Mumbai LTT Superfast Express', stops=so, step=STEP, points=[v for a, b, c in zip(lat, lon, zz) for v in (round(float(a), 6), round(float(b), 6), round(float(c), 2))], biomes=B, features=F, stations=st_out, consist=con, passing=passing, approxGeometry=False,
    sources=['Rail alignment: INDIAN_RAILWAYS.geojson, datta07/INDIAN-SHAPEFILES (MIT), smoothed to railway curves', 'Station positions: datameet/railways (CC0) and data/source/route22102', 'Times: published 22102 timetable, see data/source/route22102/timetable.json', 'Elevation: ITU-R P.1511-2 grid (about 9 km cells) fitted to station heights; between stations it is an estimate'])
raw = json.dumps(R, ensure_ascii=False, separators=(',', ':')).encode()
with open(f'{ROOT}/public/data/route_22102.json.gz', 'wb') as fh:
    with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(raw)
print('route_22102.json.gz', len(raw), '->', os.path.getsize(f'{ROOT}/public/data/route_22102.json.gz'))
