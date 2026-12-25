"""Packs every train of the open timetable, the station table and the rail geometry between stations into public/data/india.bin.gz,
and a small elevation grid into public/data/dem.bin.gz.   python3 tools/data/build.py
Inputs (see docs/DATA.md) are read as data only."""
import json, gzip, math, os, re, struct, sys, time, statistics as st, pickle
from collections import defaultdict, Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from railnet import RailNet, hv
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl')
OUT = f'{ROOT}/public/data'; BLD = f'{ROOT}/data/build'; os.makedirs(OUT, exist_ok=True); os.makedirs(BLD, exist_ok=True)
SRC = f'{ROOT}/data/source/route22102'; T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
def mins(t): return None if t in (None, '', 'None') else int(t[:2]) * 60 + int(t[3:5])

# ---- load
S = {}
for f in json.load(open(f'{DL}/dm/stations.json'))['features']:
    p, g = f['properties'], f['geometry']; S[p['code']] = dict(code=p['code'], name=p['name'], state=p.get('state'), zone=p.get('zone'), ll=tuple(g['coordinates'][:2]) if g else None)
props = {f['properties']['number']: f['properties'] for f in json.load(open(f'{DL}/dm/trains.json'))['features']}
rows = defaultdict(list)
for c in json.load(open(f'{DL}/dm/schedules.json')): rows[c['train_number']].append(c)
for s in S.values():  # outside India's box is a geocoding error
    if s['ll'] and not (67 < s['ll'][0] < 98 and 6 < s['ll'][1] < 37): s['ll'] = None
stats = Counter()

# ---- schedules -> monotonic minutes from origin midnight
SLOW = {'Pass', 'MEMU', 'DEMU', 'Hyd', 'Klkt', 'Del', 'Toy'}
trains = []
for no, rs in rows.items():
    p = props[no]; rs.sort(key=lambda c: c['id']); seq = []; last = None
    for i, c in enumerate(rs):
        code = c['station_code']
        if code not in S: S[code] = dict(code=code, name=c['station_name'], state=None, zone=None, ll=None)
        a, d = mins(c['arrival']), mins(c['departure'])
        def absm(t):
            global stats
            if t is None: return None
            if last is None: return t
            t += 1440 * ((last - 180) // 1440)
            while t < last - 180: t += 1440
            if t < last: stats['time_step_back_clamped'] += 1; t = last
            return t
        a = absm(a); last = a if a is not None else last; d = absm(d); last = d if d is not None else last
        if a is None: a = d
        if d is None: d = a
        if a is not None and d - a > 600: stats['dwell_over_10h_clamped'] += 1; d = last = a + 2
        if seq and seq[-1][0] == code: seq[-1][2] = d if d is not None else seq[-1][2]; stats['repeated_row_merged'] += 1; continue
        seq.append([code, a, d])
    known = [x for x in seq if x[1] is not None]
    if len(seq) < 2 or len(known) < 2: stats['dropped_no_times'] += 1; continue
    while seq[0][1] is None: seq.pop(0)
    while seq[-1][1] is None: seq.pop()
    seq[0][1] = seq[0][2]; seq[-1][2] = seq[-1][1]
    t0 = seq[0][2]
    if t0 >= 1440:
        k = t0 // 1440 * 1440
        for x in seq:
            if x[1] is not None: x[1] -= k; x[2] -= k
    if seq[-1][1] - seq[0][2] <= 0: stats['dropped_zero_duration'] += 1; continue
    trains.append(dict(no=no, p=p, seq=seq))
log('trains', len(trains), dict(stats))

# ---- bad coordinates: a station far off the way between its neighbours in most trains that use it
def ll(c): return S[c]['ll']
for it in range(4):
    votes = defaultdict(list)
    for t in trains:
        q = [x for x in t['seq'] if ll(x[0])]
        for a, b, c in zip(q, q[1:], q[2:]):
            d1, d2, d3 = hv(ll(a[0]), ll(b[0])), hv(ll(b[0]), ll(c[0])), hv(ll(a[0]), ll(c[0])); v = 0
            if min(d1, d2) > d3 + 6000:
                m1 = max(1, (b[1] or 0) - (a[2] or 0)) if b[1] is not None and a[2] is not None else 9; m2 = max(1, (c[1] or 0) - (b[2] or 0)) if c[1] is not None and b[2] is not None else 9
                v = max(d1 / m1, d2 / m2) / 16.67 > 130 or min(d1, d2) > d3 + 40000
            votes[b[0]].append(v)
        for a, b in ((q[0], q[1]), (q[-1], q[-2])) if len(q) > 2 else ():
            if a[1] is not None and b[1] is not None: votes[a[0]].append(hv(ll(a[0]), ll(b[0])) / max(1, abs(a[1] - b[1]), abs(a[2] - b[2])) / 16.67 > 260)
    bad = [k for k, v in votes.items() if sum(v) > 0.5 * len(v)]
    for k in bad: S[k]['ll'] = None; S[k]['fixed'] = True
    stats['bad_coordinates_removed'] += len(bad); log('bad coords pass', it, len(bad), bad[:12])
    if not bad: break

# ---- rail graph
net = RailNet(f'{DL}/rw/dr.geojson'); log('rail net', len(net.xy))
def cands(c, r=1500, k=40): return [(i, d * 1.3) for d, i in net.near(ll(c), r) if net.size[net.comp[i]] > 200][:k]
used = Counter(x[0] for t in trains for x in t['seq'])
missing = [c for c in used if not ll(c)]
trip = defaultdict(list)
for t in trains:
    q = t['seq']; good = [i for i, x in enumerate(q) if ll(x[0])]
    for a, b in zip(good, good[1:]):
        for i in range(a + 1, b):
            if len(trip[q[i][0]]) < 8:
                ta, tb = q[a][2], q[b][1]; ti = q[i][1]; f = (ti - ta) / (tb - ta) if None not in (ta, tb, ti) and tb > ta else (i - a) / (b - a)
                trip[q[i][0]].append((q[a][0], q[b][0], min(0.98, max(0.02, f))))
for c in missing:
    pos = []
    for a, b, f in trip.get(c, []):
        r = net.route(cands(a), dict(cands(b)), hv(ll(a), ll(b)) * 1.7 + 4000, ll(b)) if hv(ll(a), ll(b)) < 150e3 else None
        P = [net.xy[i] for i in r[1]] if r and len(r[1]) > 1 else [ll(a), ll(b)]; L = [0]
        for u, v in zip(P, P[1:]): L.append(L[-1] + hv(u, v))
        x = f * L[-1]; i = max(1, next((i for i, l in enumerate(L) if l >= x), len(L) - 1)); w = (x - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); u, v = P[i - 1], P[i]; pos.append((u[0] + (v[0] - u[0]) * w, u[1] + (v[1] - u[1]) * w))
    if pos: S[c]['ll'] = (st.median(p[0] for p in pos), st.median(p[1] for p in pos)); S[c]['approx'] = True; stats['stations_placed_by_interpolation'] += 1
    else: stats['stations_dropped_no_place'] += 1
for t in trains: t['seq'] = [x for x in t['seq'] if ll(x[0])]
trains = [t for t in trains if len(t['seq']) > 1 and t['seq'][-1][1] is not None and t['seq'][0][2] is not None]
log('missing', len(missing), dict(stats))

# ---- 22102, from its published timetable (stations agent's file when present, else the figures in the brief)
CODES = 'MDU DG TPJ VRI VM MLMR CGL CJ TRT RU RJP HX GY GTL AD MALM RC WADI SDB KLBG SUR DD PUNE KYN TNA LTT'.split()
TT = '16:00 16:55/17:00 18:25/18:30 20:00/20:02 21:13/21:15 22:08/22:10 22:38/22:40 23:13/23:15 00:03/00:05 01:00/01:10 02:09/02:10 02:58/03:00 05:19/05:20 05:50/06:00 06:43/06:45 07:18/07:20 07:58/08:00 10:10/10:15 10:27/10:28 10:52/10:55 12:20/12:25 15:05/15:10 16:30/16:35 19:27/19:30 19:52/19:55 20:30'.split()
KM = [0, 66, 161, 284, 338, 406, 441, 477, 524, 582, 656, 707, 863, 892, 943, 984, 1013, 1120, 1130, 1157, 1270, 1458, 1533, 1672, 1692, 1709]
def tt22102():
    o, last = [], 0
    for c, t in zip(CODES, TT):
        v = []
        for q in t.split('/'):
            m = int(q[:2]) * 60 + int(q[3:]); m += 1440 * (last // 1440); m += 1440 if m < last else 0; last = m; v.append(m)
        o.append([c, v[0], v[-1]])
    return o
ALIAS = {'MLMR': ['MLMR', 'MMK'], 'KLBG': ['KLBG', 'GR'], 'RU': ['RU'], 'MALM': ['MALM'], 'HX': ['HX', 'CDP'], 'GY': ['GY']}
FALL = {'MDU': (78.1105, 9.9197), 'KLBG': (76.823, 17.3165), 'MLMR': (79.753, 12.434)}
f = f'{SRC}/timetable.json'; seq22 = tt22102(); srcll = {}
if os.path.exists(f):
    try:
        j = json.load(open(f)); j = j.get('stops', j) if isinstance(j, dict) else j
        if len(j) == 26: seq22 = [[s['code'], s['arr'] if s['arr'] is not None else s['dep'], s['dep'] if s['dep'] is not None else s['arr']] for s in j]; srcll = {s['code']: (s['lon'], s['lat'], s['name']) for s in j if s.get('lat')}
    except Exception as e: log('timetable.json not usable', e)
for c, _, _ in seq22:
    if c in S and ll(c): continue
    old = next((o for o in ALIAS.get(c, []) if o in S and ll(o)), None)
    if old: S[c] = dict(S[old], code=c)
    else: S[c] = dict(code=c, name=c, state=None, zone=None, ll=srcll[c][:2] if c in srcll else FALL.get(c))
    log('22102 station', c, 'from', old, S[c]['ll'])
S['KLBG']['name'] = 'Kalaburagi'
trains = [t for t in trains if t['no'] != '22102']
trains.append(dict(no='22102', p=dict(name='Madurai - Mumbai LTT Superfast Express', type='SF', distance=1709), seq=seq22, days=1 << 5))

# ---- geometry of every hop, routed on the rails
pairs = Counter()
for t in trains:
    for a, b in zip(t['seq'], t['seq'][1:]): pairs[tuple(sorted((a[0], b[0])))] += 1
cc = {}
def cd(c):
    if c not in cc: cc[c] = cands(c) or cands(c, 4000, 12)
    return cc[c]
def hop(a, b, ca, cb):
    d = hv(ll(a), ll(b)); return net.route(ca, dict(cb), d * (1.8 if d < 30e3 else 1.5) + 5000, ll(b)) if ca and cb else None
r1 = {}; vote = defaultdict(Counter)
for k, n in pairs.items():
    r = r1[k] = hop(*k, cd(k[0]), cd(k[1]))
    if r: w = min(n, 40); vote[k[0]][r[1][0]] += w; vote[k[1]][r[1][-1]] += w
# a station whose trains run in and straight back out again without a long halt sits on the wrong track (a yard or a nearby branch): move it to the through line
tri = defaultdict(Counter); quick = defaultdict(Counter)
for t in trains:
    for a, b, c in zip(t['seq'], t['seq'][1:], t['seq'][2:]):
        if a[0] != c[0]: k = tuple(sorted((a[0], c[0]))); tri[b[0]][k] += 1; quick[b[0]][k] += (b[2] or 0) - (b[1] or 0) <= 5
moved = {}
for s_, ks_ in tri.items():
    tot = ex = 0; best = None
    for (a, c), n in ks_.most_common(6):
        r, q = r1.get(tuple(sorted((a, s_)))), r1.get(tuple(sorted((s_, c)))); tot += n
        if not r or not q or quick[s_][(a, c)] < 0.6 * n: continue
        L = r[0] + q[0]; d = hop(a, c, cd(a), cd(c))
        if not d or L - d[0] < 700: continue
        near = min(((hv(net.xy[i], ll(s_)), i) for i in d[1]), default=None)
        if near and near[0] < 6000: ex += n; best = best or (near, L - d[0])
    if best and ex > 0.5 * tot: moved[s_] = best
for c, ((d, i), e) in moved.items(): S[c]['ll'] = net.xy[i]; cc[c] = [(i, 0)]; S[c]['approx'] = S[c].get('approx') or d > 1500
stats['stations_moved_to_through_line'] = len(moved); log('moved to through line', len(moved), sorted(((round(v[0][0]), k) for k, v in moved.items()), reverse=True)[:25])
vote = defaultdict(Counter)
for k, n in pairs.items():
    if k[0] in moved or k[1] in moved: r1[k] = hop(*k, cd(k[0]), cd(k[1]))
    r = r1[k]
    if r: w = min(n, 40); vote[k[0]][r[1][0]] += w; vote[k[1]][r[1][-1]] += w
pref = {c: v.most_common(1)[0][0] for c, v in vote.items()}; log('pass 1', len(r1), 'failed', sum(1 for r in r1.values() if not r))
def simp(P, tol):
    keep = [False] * len(P); keep[0] = keep[-1] = True; stk = [(0, len(P) - 1)]
    while stk:
        a, b = stk.pop(); m, mi = tol, -1; ax, ay = P[a]; cs = math.cos(math.radians(ay)); dx, dy = (P[b][0] - ax) * cs, P[b][1] - ay; L = math.hypot(dx, dy)
        for i in range(a + 1, b):
            x, y = (P[i][0] - ax) * cs, P[i][1] - ay
            if L > 0: t = max(0, min(1, (x * dx + y * dy) / L / L)); d = math.hypot(x - t * dx, y - t * dy) * 111195
            else: d = math.hypot(x, y) * 111195
            if d > m: m, mi = d, i
        if mi > 0: keep[mi] = True; stk += [(a, mi), (mi, b)]
    return [p for p, k in zip(P, keep) if k]
edges = {}; straight = 0
for k in pairs:
    r = r1[k]; a, b = k
    if r:
        q = hop(a, b, [(pref[a], 0)], [(pref[b], 0)])
        if q and q[0] < r[0] * 1.12 + 300: r = q
        P = [net.xy[i] for i in r[1]]; P = simp(P, 22) if len(P) > 1 else [ll(a), ll(b)]
    else: P = [ll(a), ll(b)]; straight += 1
    edges[k] = P
log('edges', len(edges), 'straight', straight, 'pts', sum(map(len, edges.values()))); stats['hops_without_rail_geometry'] = straight
for c, i in pref.items():
    if hv(net.xy[i], ll(c)) < 1500: S[c]['ll'] = net.xy[i]
def elen(P): return sum(hv(a, b) for a, b in zip(P, P[1:]))
pickle.dump(dict(S=S, edges=edges, seq22=seq22, trains=[(t['no'], t['seq']) for t in trains]), open(f'{BLD}/work.pkl', 'wb'))

# ---- types, names
def ttype(no, p):
    m = {'Raj': 'rajdhani', 'Shtb': 'shatabdi', 'JShtb': 'shatabdi', 'Drnt': 'duronto', 'GR': 'garibrath', 'SF': 'superfast', 'Exp': 'express', 'Mail': 'express', 'SKr': 'express', 'Pass': 'passenger', 'MEMU': 'passenger', 'DEMU': 'passenger', 'Toy': 'passenger', 'Hyd': 'suburban', 'Klkt': 'suburban', 'Del': 'suburban'}
    n = p['name'].lower()
    if 'tejas' in n: return 'tejas'
    if 'vande' in n: return 'vandebharat'
    if no[0] == '0': return 'special'
    return m.get(p.get('type') or '', 'superfast' if no[0] in '12' and no[1] == '2' else 'express')
from nice import nice, junk, KEEP

# ---- pack
allc = sorted({x[0] for t in trains for x in t['seq']}); si = {c: i for i, c in enumerate(allc)}; trains.sort(key=lambda t: t['no'])
ek = sorted(edges, key=lambda k: (si[k[0]], si[k[1]])); sec = {}
def put(n, a, dt): sec[n] = np.asarray(a, dtype=dt)
q = lambda v: round(v * 1e4)
put('stLon', [round(ll(c)[0] * 1e5) for c in allc], '<i4'); put('stLat', [round(ll(c)[1] * 1e5) for c in allc], '<i4'); put('stFlag', [(1 if S[c].get('approx') else 0) | (2 if junk(c, S[c]['name']) else 0) for c in allc], 'u1')
ea, eb, en, ex, ey, el = [], [], [], [], [], []
for k in ek:
    a, b = sorted(k, key=lambda c: si[c]); P = edges[k] if (k[0], k[1]) == (a, b) else edges[k][::-1]; ea.append(si[a]); eb.append(si[b]); en.append(len(P)); el.append(round(elen(P))); px, py = q(ll(a)[0]), q(ll(a)[1])
    for x, y in P: ex.append(q(x) - px); ey.append(q(y) - py); px, py = q(x), q(y)
put('edA', ea, '<u2'); put('edB', np.asarray(eb) - np.asarray(ea), '<i4'); put('edN', en, '<u2'); put('edX', ex, '<i2'); put('edY', ey, '<i2'); put('edLen', el, '<u4')
elm = {tuple(sorted(k)): l for k, l in zip(ek, el)}
tn, td, tk, tt, tdy, tf, sq, trv, dw = [], [], [], [], [], [], [], [], []; TYPES = ['vandebharat', 'rajdhani', 'shatabdi', 'duronto', 'tejas', 'garibrath', 'superfast', 'express', 'passenger', 'suburban', 'special']; fast = []
for t in trains:
    s = t['seq']; p = t['p']; halts = sum(1 for x in s[1:-1] if x[1] is not None and x[2] > x[1]); slow = p.get('type') in SLOW or ('passenger' in p['name'].lower())
    allh = t['no'] == '22102' or (slow and halts < 0.3 * max(1, len(s) - 2)) or (halts == 0 and len(s) < 12)
    L = sum(elm[tuple(sorted((a[0], b[0])))] for a, b in zip(s, s[1:])) / 1000; off = p.get('distance'); 
    if off and abs(off - L) > 0.15 * L: stats['official_distance_differs_over_15pct'] += 1
    v = L / max(1, (s[-1][1] - s[0][2]) / 60)
    if v > 135 or (v < 8 and L > 30): fast.append((t['no'], round(v)))
    tn.append(len(s)); td.append(s[0][2]); tk.append(off if off and abs(off - L) <= 0.15 * L else round(L)); tt.append(TYPES.index(ttype(t['no'], p))); tdy.append(t.get('days', 0)); tf.append(1 if allh else 0); pd = s[0][2]
    for i, x in enumerate(s):
        sq.append(si[x[0]])
        if x[1] is None: trv.append(65535); dw.append(0); continue
        trv.append(0 if i == 0 else x[1] - pd); dw.append(min(65535, x[2] - x[1])); pd = x[2]
put('trN', tn, '<u2'); put('trDep', td, '<u2'); put('trKm', tk, '<u2'); put('trType', tt, 'u1'); put('trDays', tdy, 'u1'); put('trFlag', tf, 'u1'); put('sqSt', sq, '<u2'); put('sqTrv', trv, '<u2'); put('sqDw', dw, '<u2')
buf = b''; idx = {}
for n, a in sec.items(): buf += b'\0' * (-len(buf) % 4); idx[n] = [len(buf), len(a), a.dtype.str.strip('<|')]; buf += a.tobytes()
st_names = [nice(S[c]['name']) for c in allc]
head = json.dumps(dict(v=1, types=TYPES, sections=idx, stCode='|'.join(allc), stName='|'.join(n.replace('|', ' ') for n in st_names), stState='|'.join((S[c]['state'] or '') for c in allc), stZone='|'.join((S[c]['zone'] or '') for c in allc), trNo='|'.join(t['no'] for t in trains), trName='|'.join(nice(t['p']['name'], KEEP) for t in trains)), ensure_ascii=False).encode()
head += b' ' * (-(len(head) + 4) % 4); raw = struct.pack('<I', len(head)) + head + buf
def gz(path, b):
    with open(path, 'wb') as fh:
        with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(b)
    log(os.path.basename(path), len(b), '->', os.path.getsize(path))
gz(f'{OUT}/india.bin.gz', raw)

# ---- elevation grid (ITU-R P.1511-2, 1/12 degree)
D = f'{DL}/itold/itur/data/1511'; Z = np.load(f'{D}/v2_topo.npz')['arr_0']; la, lo = np.load(f'{D}/v2_lat.npz')['arr_0'][:, 0], np.load(f'{D}/v2_lon.npz')['arr_0'][0]
if la[0] > la[-1]: la, Z = la[::-1], Z[::-1]
i0, i1, j0, j1 = np.searchsorted(la, 5), np.searchsorted(la, 38), np.searchsorted(lo, 66), np.searchsorted(lo, 99); g = np.rint(Z[i0:i1, j0:j1]).astype('<i2'); dl = np.diff(g, axis=1, prepend=np.int16(0)).astype('<i2')
hd = json.dumps(dict(lat0=float(la[i0]), lon0=float(lo[j0]), step=float(la[1] - la[0]), rows=g.shape[0], cols=g.shape[1])).encode(); hd += b' ' * (-(len(hd) + 4) % 4); gz(f'{OUT}/dem.bin.gz', struct.pack('<I', len(hd)) + hd + dl.tobytes())
np.save(f'{BLD}/dem.npy', g); json.dump([float(la[i0]), float(lo[j0]), float(la[1] - la[0])], open(f'{BLD}/dem.json', 'w'))
log('odd speeds', len(fast), fast[:30]); log(dict(stats)); json.dump(dict(stats), open(f'{BLD}/clean_report.json', 'w'), indent=1)
import patch_detailed; patch_detailed.main()  # today's times for the hand-detailed trains
