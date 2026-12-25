"""Hand-detailed route file for 12951 Mumbai Central - New Delhi.   python3 tools/data12951/build.py [--fresh]
geom.py finds the rails, sources.py holds the facts and writes data/source/route12951/*.json, this file fits heights and packs public/data/route_12951.json.gz.
Needs tools/data/build.py to have run (data/build/work.pkl, dem.npy). --fresh recomputes the alignment instead of using data/build/geom_12951.pkl."""
import gzip, json, os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom, sources
from geom import ROOT, STEP, gauss
from nice import nice
W = pickle.load(open(f'{ROOT}/data/build/work.pkl', 'rb')); S = W['S']; seq = [q[0] for t in W['trains'] if t[0] == '12951' for q in t[1] if q[0] in S]; ll = {c: S[c]['ll'] for c in seq}
VIA = ['BCT', 'BVI', 'VR', 'DRD', 'BL', 'ST', 'BH', 'BRC', 'GDA', 'DHD', 'RTM', 'NAD', 'SGZ', 'KOTA', 'SWM', 'BXN', 'MTJ', 'PWL', 'NDLS']
L = geom.load(ll, VIA, '--fresh' in sys.argv); N, LEN = L.N, L.len; sv = np.arange(N) * STEP

# ---- national highways that cross the line; kept in roads.json so the 100 MB download is only needed once
RF = f'{sources.OUT}/roads.json'; HW = os.environ.get('KHIDKI_NH', '/tmp/d12951/INDIA_NATIONAL_HIGHWAY.geojson')
def highways():
    if os.path.exists(RF) and '--fresh' not in sys.argv: return [(r['ref'], r['s']) for r in json.load(open(RF))]
    if not os.path.exists(HW): return []
    P = np.stack([L.lon[::3], L.lat[::3]], 1); o = []
    lo0, la0, lo1, la1 = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
    for f in json.load(open(HW))['features']:
        g = f.get('geometry'); pr = {k.lower(): v for k, v in f['properties'].items()}
        if not g: continue
        ref = next((str(pr[k]) for k in ('ref', 'new_nh_no', 'nh_no', 'nh_no_new', 'nh', 'name', 'road_name', 'nhnumber') if pr.get(k)), None)
        for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            q = np.array([p[:2] for p in l], float)
            if q[:, 0].max() < lo0 or q[:, 0].min() > lo1 or q[:, 1].max() < la0 or q[:, 1].min() > la1: continue
            for a, b in zip(q, q[1:]):
                m = np.where((P[:, 0] > min(a[0], b[0]) - .004) & (P[:, 0] < max(a[0], b[0]) + .004) & (P[:, 1] > min(a[1], b[1]) - .004) & (P[:, 1] < max(a[1], b[1]) + .004))[0]
                for i in m:
                    if i + 1 >= len(P): continue
                    c, d = P[i], P[i + 1]; X = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
                    if X(a, b, c) * X(a, b, d) < 0 and X(c, d, a) * X(c, d, b) < 0: t = X(a, b, c) / (X(a, b, c) - X(a, b, d)); o.append((ref or 'Highway', float((i + t) * 3 * STEP)))
    o.sort(key=lambda r: r[1]); k = []
    for r in o:
        if not k or r[1] - k[-1][1] > 900: k.append(r)
    json.dump([dict(ref=a, s=round(s)) for a, s in k], open(RF, 'w'), indent=1); return k
import re
def ref(t): m = re.search(r'\d+\s*-?\s*[A-Z]*', t); return 'NH ' + m.group(0).strip() if m else 'Highway'
roads = [(ref(a), s) for a, s in highways()]; D = sources.make(L, S, roads); ch, stops, st = D['ch'], D['stops'], D['st']; codes = [q['code'] for q in stops]

# ---- heights: coarse grid corrected to station heights, gentle railway grades (steepest here is 1 in 150)
dem = np.load(f'{ROOT}/data/build/dem.npy').astype(float); la0, lo0, ds = json.load(open(f'{ROOT}/data/build/dem.json')); fy, fx = (L.lat - la0) / ds, (L.lon - lo0) / ds; iy, ix = fy.astype(int), fx.astype(int); ty, tx = fy - iy, fx - ix
z = gauss(dem[iy, ix] * (1 - ty) * (1 - tx) + dem[iy, ix + 1] * (1 - ty) * tx + dem[iy + 1, ix] * ty * (1 - tx) + dem[iy + 1, ix + 1] * ty * tx, 25)
ctrl = {ch[q['code']]: float(q['elev']) for q in stops}; ctrl.update({ch[c]: float(e) for c, e in sources.ELEV.items() if c in ch}); ks = sorted(ctrl); print('grid minus station', [(round(k / 1000), round(z[int(k // STEP)] - ctrl[k])) for k in ks])
zz = z + np.interp(sv, ks, [ctrl[k] - z[int(k // STEP)] for k in ks]); G = 1 / 135
def lim(a, sg):
    a = a * sg
    for i in range(1, N): a[i] = min(a[i], a[i - 1] + G * STEP)
    for i in range(N - 2, -1, -1): a[i] = min(a[i], a[i + 1] + G * STEP)
    return a * sg
wob = gauss(np.random.default_rng(12951).normal(0, 1, N), 9); wob *= 1.6 / wob.std(); flat = np.ones(N)
for s in ch.values(): flat *= 1 - np.exp(-((sv - s) / 700.0) ** 2)
fl = np.interp(sv, [0, ch['VR'], ch['VAPI'], ch['ST'], ch['BRC'], LEN], [6, 6, 7, 9, 12, 12]); zz = np.maximum(zz + wob * flat, fl); zz = 0.5 * (lim(zz.copy(), 1) + lim(zz.copy(), -1))
for q in codes: s = ch[q]; m = np.exp(-((sv - s) / 450.0) ** 4); zz = zz * (1 - m) + m * np.interp(s, sv, zz)
zz = gauss(zz, 2.5); gr = np.abs(np.diff(zz)) / STEP; print('worst station error m', max((round(float(np.interp(k, sv, zz) - ctrl[k]), 1) for k in ks), key=abs), 'steepest 1 in', round(1 / gr.max()), 'height', round(zz.min(), 1), round(zz.max(), 1))

# ---- pack: same shape as route_22102.json.gz
B = []; k2s = lambda k: float(np.interp(k, [q['km'] for q in stops], [ch[c] for c in codes]))
for b in D['bio']: B.append(dict(s0=B[-1]['s1'] if B else 0, s1=round(k2s(b['kmTo'])), id=b['id']))
B[-1]['s1'] = LEN; F = []
for f in D['geo']:
    s = ch[codes[0]] + f['kmTrack'] * 1000; h = f['lengthM'] / 2; o = dict(type=f['type'], s0=round(max(0, s - h)), s1=round(min(LEN, s + h)), side=f['side'], name=f['name'], approx=f['approx']); par = {k: v for k, v in f['params'].items() if isinstance(v, (int, float, str))}; a = par.pop('asset', None)
    if a: o['asset'] = a
    if f['side']: o['d'] = abs(f['offsetM'])
    if par: o['params'] = par
    o['source'] = f['source']; F.append(o)
hard = [f for f in F if f['type'] in ('bridge', 'tunnel')]; moved = 0
for f in F:
    if f['type'] not in ('levelcrossing', 'road', 'cutting', 'embankment'): continue
    for t in hard:
        if f['s1'] <= t['s0'] or f['s0'] >= t['s1']: continue
        w = f['s1'] - f['s0']; moved += 1; fwd = f['s0'] + f['s1'] > t['s0'] + t['s1']
        if w > 60: f['s0'], f['s1'] = (t['s1'] + 4, max(f['s1'], t['s1'] + 20)) if fwd else (min(f['s0'], t['s0'] - 20), t['s0'] - 4)
        else: f['s0'] = t['s1'] + 60 if fwd else t['s0'] - 60 - w; f['s1'] = f['s0'] + w
for a in hard:
    for b in hard: assert a is b or a['s1'] <= b['s0'] or a['s0'] >= b['s1'], ('overlap', a['name'], b['name'])
F.sort(key=lambda f: f['s0']); so = []
for q in stops:
    la, lo = L.at(ch[q['code']]); so.append({**{k: v for k, v in q.items() if k in ('code', 'name', 'km', 'arr', 'dep', 'platform', 'elev', 'state', 'zone')}, 'lat': round(la, 6), 'lon': round(lo, 6)}); st[q['code']]['elev'] = round(float(np.interp(ch[q['code']], sv, zz)), 1)
title = {q['code']: q['name'] for q in st['passing']}; title.update({q['code']: q['name'] for q in stops})
R = dict(trainNo='12951', name='Mumbai Central - New Delhi Tejas Rajdhani Express', stops=so, step=STEP, points=[v for a, b, c in zip(L.lat, L.lon, zz) for v in (round(float(a), 6), round(float(b), 6), round(float(c), 2))], biomes=B, features=F, stations={k: v for k, v in st.items() if k != 'passing'}, consist=D['con'],
    passing=[dict(code=c, name=title[c], s=round(s)) for c, s in ch.items()], approxGeometry=False, sources=['Rail alignment: INDIAN_RAILWAYS.geojson, datta07/INDIAN-SHAPEFILES (MIT), smoothed to railway curves', 'Station positions: datameet/railways (CC0)', 'Times: ixigo and etrain tables for 12951, read 25 December 2026, see data/source/route12951/timetable.json', 'Elevation: ITU-R P.1511-2 grid (about 9 km cells) fitted to station heights; between stations it is an estimate', 'Bridges, hills, landmarks: data/source/route12951/geography.json, a source on each'])
raw = json.dumps(R, ensure_ascii=False, separators=(',', ':')).encode(); out = f'{ROOT}/public/data/route_12951.json.gz'
with open(out + '.tmp', 'wb') as fh:
    with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(raw)
os.replace(out + '.tmp', out); from collections import Counter
print('km', LEN / 1000, 'stops', [(q['code'], round(ch[q['code']] / 1000, 1), q['km']) for q in stops]); print('stations', len(ch), 'features', len(F), dict(Counter(f['type'] for f in F)), 'moved', moved, 'facts', len(D['facts']), 'biomes', len(B), 'bytes', len(raw), os.path.getsize(out))
