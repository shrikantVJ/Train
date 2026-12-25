"""Vector layers for the map screen -> public/data/india_map.json.gz, and named river crossings for the route builder -> public/data/rivers.json.gz.
Schema (all geometry: ints, degrees * 1e4, first point absolute then deltas, x = lon, y = lat):
 { v, scale: 10000, bbox: [w, s, e, n],
   india: [ring...],                outer rings of India incl. islands, India's official boundary (Natural Earth 'ind' point of view)
   land: [ring...],                 neighbouring land in view, coarser, for context
   states: [line...],               state boundaries (lines, no outer border)
   rivers: [{n: name, r: rank 1 big..9 small, p: line}], lakes: [{n, r, p: ring}],
   rails: [{t: timetabled trains using it (both directions), p: line}],   sorted by t ascending
   cities: [[name, lon, lat, rank 0 big..9, population]],                  lon/lat in degrees
   stations: [[code, name, lon, lat, trains that halt]] sorted busiest first, credits: [text...] }
python3 tools/data/build_map.py   (after build.py)"""
import json, gzip, math, os, sys, pickle, heapq, unicodedata
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from railnet import hv
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl'); NE = f'{DL}/ne/ne_10m_'
W = pickle.load(open(f'{ROOT}/data/build/work.pkl', 'rb')); S, E = W['S'], W['edges']; BB = (60, 3, 102, 40)
load = lambda n: json.load(open(f'{NE}{n}.json'))['features']
def simp(P, tol):
    if len(P) < 3: return P
    keep = [False] * len(P); keep[0] = keep[-1] = True; stk = [(0, len(P) - 1)]
    if P[0] == P[-1]: m = max(range(len(P)), key=lambda i: hv(P[0], P[i])); keep[m] = True; stk = [(0, m), (m, len(P) - 1)]
    while stk:
        a, b = stk.pop(); m, mi = tol, -1; ax, ay = P[a]; cs = math.cos(math.radians(ay)); dx, dy = (P[b][0] - ax) * cs, P[b][1] - ay; L2 = dx * dx + dy * dy
        for i in range(a + 1, b):
            x, y = (P[i][0] - ax) * cs, P[i][1] - ay; t = max(0, min(1, (x * dx + y * dy) / L2)) if L2 else 0; d = math.hypot(x - t * dx, y - t * dy) * 111195
            if d > m: m, mi = d, i
        if mi > 0: keep[mi] = True; stk += [(a, mi), (mi, b)]
    return [p for p, k in zip(P, keep) if k]
def enc(P):
    o, px, py = [], 0, 0
    for x, y in P:
        x, y = round(x * 1e4), round(y * 1e4)
        if o and x == px and y == py: continue
        o += [x - px, y - py]; px, py = x, y
    return o
def lines(f):
    g = f['geometry']
    if not g: return []
    t, c = g['type'], g['coordinates']; return {'LineString': lambda: [c], 'MultiLineString': lambda: c, 'Polygon': lambda: c[:1], 'MultiPolygon': lambda: [p[0] for p in c]}.get(t, lambda: [])()
inb = lambda l, b: any(b[0] < p[0] < b[2] and b[1] < p[1] < b[3] for p in l)
area = lambda r: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))) / 2
C = load('admin_0_countries_ind'); ind = next(f for f in C if f['properties'].get('ADM0_A3') == 'IND' or f['properties'].get('ADM0_A3_IN') == 'IND' or f['properties'].get('ADMIN') == 'India')
india_full = [[tuple(p[:2]) for p in r] for r in lines(ind)]; india = [r for r in india_full if area(r) > 2e-5]
def pip(p, rings=[(min(q[0] for q in r), max(q[0] for q in r), min(q[1] for q in r), max(q[1] for q in r), r) for r in india_full]):
    for x0, x1, y0, y1, r in rings:
        if not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1): continue
        c = False
        for a, b in zip(r, r[1:]):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
        if c: return True
    return False
land = [simp([tuple(p[:2]) for p in r], 2500) for f in C if f is not ind for r in lines(f) if inb(r, BB) and area(r) > 0.01]
def clip(l, b=(55, 0, 108, 45)): return [(min(b[2], max(b[0], x)), min(b[3], max(b[1], y))) for x, y in l]
land = [r for r in (simp(clip(r), 2000) for r in land) if len(r) > 3]
st_ln = [f for f in load('admin_1_states_provinces_lines') if f['properties'].get('ADM0_A3') == 'IND' or f['properties'].get('adm0_a3') == 'IND']
states = [simp([tuple(p[:2]) for p in l], 500) for f in st_ln for l in lines(f)]
RN = {'Cauvery': 'Kaveri', 'Kolidam': 'Kollidam', 'Mahana Nadi': 'Mahanadi', 'Tista': 'Teesta', 'Sapt': 'Kosi', 'Penner': 'Penna', 'Dihang': 'Siang', 'Luhit': 'Lohit', 'Mamas': 'Manas', 'Ganges': 'Ganga', 'Shiquan': 'Indus'}
def rn(f):
    n = f['properties'].get('name_en') or f['properties'].get('name'); 
    if not n: return None
    n = ''.join(c for c in unicodedata.normalize('NFD', n) if not unicodedata.combining(c)); return RN.get(n, n)
rivers, rawr = [], []
for f in load('rivers_lake_centerlines'):
    for l in lines(f):
        l = [tuple(p[:2]) for p in l]
        if not inb(l, (67.5, 6, 98, 37)): continue
        r = max(1, int(f['properties']['scalerank'])); rawr.append((rn(f), r, l)); rivers.append(dict(n=rn(f), r=r, p=enc(simp(l, 400))))
lakes = [dict(n=(f['properties'].get('name_en') or f['properties'].get('name')), r=int(f['properties']['scalerank']), p=enc(simp([tuple(p[:2]) for p in l], 250))) for f in load('lakes') for l in lines(f) if inb(l, (67.5, 6, 98, 37)) and area(l) > 4e-4]
# rails: an express hop that a chain of shorter hops already draws is dropped and its trains counted on the chain
key = lambda a, b: (a, b) if (a, b) in E else (b, a)
cnt, halt = Counter(), Counter()
for no, q in W['trains']:
    for a, b in zip(q, q[1:]): cnt[key(a[0], b[0])] += 1
    for i, x in enumerate(q): halt[x[0]] += i in (0, len(q) - 1) or x[1] is not None and x[2] > x[1]
EL = {k: sum(hv(a, b) for a, b in zip(P, P[1:])) for k, P in E.items()}; adj = defaultdict(dict)
for (a, b), l in EL.items(): adj[a][b] = adj[b][a] = l
def alt(a, b, L):
    best, prev, q = {a: 0}, {}, [(0, a)]
    while q:
        c, u = heapq.heappop(q)
        if u == b: break
        for v, l in adj[u].items():
            if (u == a and v == b) or (v == a and u == b): continue
            if c + l < min(best.get(v, 1e18), L): best[v] = c + l; prev[v] = u; heapq.heappush(q, (c + l, v))
    if b not in prev: return None
    o = [b]
    while o[-1] != a: o.append(prev[o[-1]])
    return o
drop = 0
for k in sorted(E, key=lambda k: -EL[k]):
    if EL[k] < 2500: continue
    c = alt(*k, EL[k] * 1.03 + 250)
    if c:
        for a, b in zip(c, c[1:]): cnt[key(a, b)] += cnt[k]
        del adj[k[0]][k[1]]; del adj[k[1]][k[0]]; cnt[k] = 0; drop += 1
live = {k: P for k, P in E.items() if cnt[k] and k[1] in adj[k[0]]}; print('hops', len(E), 'covered by shorter ones', drop, 'drawn', len(live), 'km', round(sum(EL[k] for k in live) / 1000))
bucket = lambda n: [i for i, v in enumerate((0, 4, 10, 20, 40, 80, 160, 400)) if n > v][-1]
nb = defaultdict(list)
for k in live: nb[k[0]].append(k); nb[k[1]].append(k)
done, rails = set(), []
for k in sorted(live, key=lambda k: -cnt[k]):  # join hops of like traffic into long lines
    if k in done: continue
    done.add(k); P = list(live[k]); tot, n = cnt[k], 1
    for end in (1, 0):
        u = k[end]
        while True:
            c = [q for q in nb[u] if q not in done and bucket(cnt[q]) == bucket(cnt[k])]
            if not c: break
            q = max(c, key=lambda q: cnt[q]); Q = live[q]; v = q[1] if q[0] == u else q[0]; Q = Q if q[0] == u else Q[::-1]; done.add(q); tot += cnt[q]; n += 1
            P = P + list(Q) if end else list(Q)[::-1] + P; u = v
    rails.append(dict(t=round(tot / n), p=enc(simp(P, 60))))
rails.sort(key=lambda r: r['t'])
cities = []
for f in load('populated_places_simple'):
    p = f['properties']
    if p['adm0_a3'] != 'IND': continue
    n = {'Bangalore': 'Bengaluru', 'Trivandrum': 'Thiruvananthapuram', 'Trichy': 'Tiruchchirappalli', 'Cochin': 'Kochi', 'Mysore': 'Mysuru', 'Mangalore': 'Mangaluru', 'Allahabad': 'Prayagraj', 'Gulbarga': 'Kalaburagi', 'Gurgaon': 'Gurugram', 'Vishakhapatnam': 'Visakhapatnam', 'Belgaum': 'Belagavi', 'Hubli': 'Hubballi', 'Bellary': 'Ballari', 'Aurangabad': 'Chhatrapati Sambhajinagar' if p['latitude'] < 22 else 'Aurangabad'}.get(p['name'], p['name'])
    n = ''.join(c for c in unicodedata.normalize('NFD', n) if not unicodedata.combining(c)); cities.append([n, round(p['longitude'], 4), round(p['latitude'], 4), int(p['scalerank']), int(p['pop_max'])])
cities.sort(key=lambda c: (c[3], -c[4]))
from nice import nice, junk
stations = sorted(([c, nice(S[c]['name']), round(S[c]['ll'][0], 4), round(S[c]['ll'][1], 4), n] for c, n in halt.items() if n and not junk(c, S[c]['name'])), key=lambda q: -q[4])
M = dict(v=1, scale=10000, bbox=[68.1, 6.7, 97.4, 37.1], india=[enc(simp(r, 350)) for r in india], land=[enc(r) for r in land], states=[enc(l) for l in states], rivers=rivers, lakes=lakes, rails=rails, cities=cities, stations=stations,
    credits=['Boundaries, rivers, lakes, cities: Natural Earth (public domain), India point of view', 'Rail geometry: INDIAN-SHAPEFILES by datta07 (MIT)', 'Stations and timetable: DataMeet railways (CC0), about 2016'])
def out(n, o):
    raw = json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
    with open(f'{ROOT}/public/data/{n}', 'wb') as fh:
        with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(raw)
    print(n, len(raw), '->', os.path.getsize(f'{ROOT}/public/data/{n}'))
out('india_map.json.gz', M); print({k: len(v) for k, v in M.items() if isinstance(v, list)}, 'india bbox', min(p[0] for r in india for p in r), min(p[1] for r in india for p in r), max(p[0] for r in india for p in r), max(p[1] for r in india for p in r), 'stations outside India', [s[0] for s in stations if not pip(s[2:4])][:40])
# named river crossings of rails: position on the ground; the route builder looks up the ones near its own line
grid = defaultdict(list)
for i, (n, r, l) in enumerate(rawr):
    for a, b in zip(l, l[1:]):
        for x in range(int(min(a[0], b[0]) * 10), int(max(a[0], b[0]) * 10) + 1):
            for y in range(int(min(a[1], b[1]) * 10), int(max(a[1], b[1]) * 10) + 1): grid[(x, y)].append((i, a, b))
X = []
for k, P in live.items():
    for a, b in zip(P, P[1:]):
        seen = set()
        for x in range(int(min(a[0], b[0]) * 10), int(max(a[0], b[0]) * 10) + 1):
            for y in range(int(min(a[1], b[1]) * 10), int(max(a[1], b[1]) * 10) + 1): seen.update(grid.get((x, y), ()))
        for i, c, d in seen:
            D = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0])
            if not D: continue
            t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / D; u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / D
            if 0 <= t < 1 and 0 <= u < 1: X.append([rawr[i][0] or '', rawr[i][1], round(a[1] + (b[1] - a[1]) * t, 4), round(a[0] + (b[0] - a[0]) * t, 4)])
X.sort(key=lambda q: (q[0], q[2])); out('rivers.json.gz', X); print(len(X), Counter(x[0] for x in X).most_common(12))
