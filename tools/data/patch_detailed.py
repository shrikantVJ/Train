"""Makes the map's timetable agree with the hand-detailed routes: overwrites times, running days and distance of those trains inside public/data/india.bin.gz.
Format, stations and rail geometry stay as build.py made them. Three things can change besides times: a train that got a new number since 2016 (RENUMBER), a run
that is longer today (EXTEND, stations added at the end) and a train that did not exist then (NEW, with its new stations and rails).   python3 tools/data/patch_detailed.py
Stations passed without a halt keep their place in time between the halts on either side. Run after build.py and after a new data/source/route<no>/timetable.json."""
import glob, gzip, json, os, re, struct
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); F = f'{ROOT}/public/data/india.bin.gz'
RENUMBER = {'16529': '11301', '16530': '11302'}  # https://en.wikipedia.org/wiki/Udyan_Express
EXTEND = {'12002': ['HBJ'], '12015': ['DOZ']}  # to Rani Kamlapati since 1 September 2014 per https://en.wikipedia.org/wiki/Rani_Kamalapati%E2%80%93New_Delhi_Shatabdi_Express; Ajmer Shatabdi to Daurai since 2018 per https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Daurai_(Ajmer)_Shatabdi_Express
NEW = {'22436': 'vandebharat', '26401': 'vandebharat', '22439': 'vandebharat', '22301': 'vandebharat', '22227': 'vandebharat', '22119': 'tejas', '22223': 'vandebharat', '22226': 'vandebharat', '22101': 'superfast', '22120': 'tejas', **{t: 'vandebharat' for t in ('22435', '26402', '22224', '22225', '22228', '22302', '22440', '22229', '22230', '20607', '20608', '20901', '20902', '20633', '20634')}, '22221': 'rajdhani', '22222': 'rajdhani', '12049': 'superfast', '12050': 'superfast'}  # started after 2016; their stations come from data/source/route<no>, and stations and rails the pack lacks are added (grow)
INSERT = {'58501': [('SUP', 'BDVR'), ('JDB', 'KMEZ')]}  # halts of today that the 2016 list lacks
MOVED = {'58501': ['KRDL']}  # Kirandul stands 13 km too far north in the open data, https://en.wikipedia.org/wiki/Kirandul_railway_station
DAYMASK = {'12951': 127}; ALIAS = {'DDCC': 'DDJA', 'SADP': 'NRPD', 'KLBG': 'GR'}
def JOINED():
    """trains put together from researched pieces (routes/parts.py) that have been built"""
    t = [re.search(r'r(\w+)\.py', p)[1] for p in sorted(glob.glob(f'{ROOT}/tools/data/routes/r[0-9]*.py')) if re.search(r'^PARTS = ', open(p, encoding='utf-8').read(), re.M)]; return [q for q in t if os.path.exists(f'{ROOT}/public/data/route_{q}.json.gz')]
def grow(H, X, D, points, move=()):
    """Adds the stations of one train that the pack does not know, and the rail between its stations where the pack has none (new lines such as Katra to Srinagar)."""
    ss0 = D['passing'][0]['s'] if D['passing'][0]['code'] == D['stops'][0]['code'] else next(q['s'] for q in D['passing'] if q['code'] == D['stops'][0]['code']); row = sorted((q['s'], q['code'], q['name']) for q in D['passing']); at = lambda s: points[min(len(points) - 1, max(0, round(s / 100)))]
    code = H['stCode'].split('|'); cols = [H[k].split('|') for k in ('stName', 'stState', 'stZone')]; lon, lat, flag = X['stLon'].tolist(), X['stLat'].tolist(), X['stFlag'].tolist(); sq = X['sqSt'].tolist(); state = {q['code']: q for q in D['stops']}
    ed, k, long = {}, 0, {}
    for a, b, n, l in zip(X['edA'].tolist(), X['edB'].tolist(), X['edN'].tolist(), X['edLen'].tolist()): long[(code[a], code[a + b])] = l
    for a, b, n in zip(X['edA'].tolist(), X['edB'].tolist(), X['edN'].tolist()):
        x, y, P = round(lon[a] / 10), round(lat[a] / 10), []
        for j in range(k, k + n): x += int(X['edX'][j]); y += int(X['edY'][j]); P.append((x, y))
        ed[(code[a], code[a + b])] = P; k += n
    for s, c, _ in row:
        if c in move: lat[code.index(c)], lon[code.index(c)] = (round(v * 1e5) for v in at(s)); ed = {e: P for e, P in ed.items() if c not in e}; long = {e: l for e, l in long.items() if c not in e}
    old = list(code); new = [c for _, c, _ in row if c not in code]
    for s, c, n in row:
        if c in new: p = at(s); code.append(c); cols[0].append(n.replace('|', ' ')); cols[1].append(state.get(c, {}).get('state', '')); cols[2].append('NR'); lon.append(round(p[1] * 1e5)); lat.append(round(p[0] * 1e5)); flag.append(1)
    o = sorted(range(len(code)), key=lambda i: code[i]); rank = {code[i]: r for r, i in enumerate(o)}; added = 0
    xy = {code[i]: (round(lon[i] / 10), round(lat[i] / 10)) for i in range(len(code))}
    for (s0, a, _), (s1, b, _) in zip(row, row[1:]):
        if (a, b) in ed or (b, a) in ed: continue
        P = [xy[a]] + [(round(at(s)[1] * 1e4), round(at(s)[0] * 1e4)) for s in range(int(s0) + 300, int(s1) - 200, 300)] + [xy[b]]; ed[(a, b)] = P; added += 1
    E = []
    for (a, b), P in ed.items(): E.append((rank[a], rank[b], P) if rank[a] < rank[b] else (rank[b], rank[a], P[::-1]))
    E.sort(key=lambda e: e[:2]); H['stCode'] = '|'.join(code[i] for i in o)
    for k, c in zip(('stName', 'stState', 'stZone'), cols): H[k] = '|'.join(c[i] for i in o)
    X['stLon'], X['stLat'], X['stFlag'] = (np.array([v[i] for i in o], X[k].dtype) for k, v in (('stLon', lon), ('stLat', lat), ('stFlag', flag))); X['sqSt'] = np.array([rank[old[i]] for i in sq], X['sqSt'].dtype); ex, ey, el = [], [], []
    for a, b, P in E:
        i = o[a]; px, py = round(lon[i] / 10), round(lat[i] / 10); el.append(long.get((code[o[a]], code[o[b]])) or round(sum(np.hypot((q[0] - r[0]) * np.cos(np.radians(q[1] / 1e4)), q[1] - r[1]) for q, r in zip(P, P[1:])) * 11.1195))
        for x, y in P: ex.append(x - px); ey.append(y - py); px, py = x, y
    X['edA'] = np.array([e[0] for e in E], X['edA'].dtype); X['edB'] = np.array([e[1] - e[0] for e in E], X['edB'].dtype); X['edN'] = np.array([len(e[2]) for e in E], X['edN'].dtype); X['edX'], X['edY'], X['edLen'] = np.array(ex, X['edX'].dtype), np.array(ey, X['edY'].dtype), np.array(el, X['edLen'].dtype); print('stations added', new, 'rail pieces added', added)
def reshape(H, X, no, nm):
    """New numbers and longer runs; trains stay sorted by number. Does nothing the second time."""
    for t, cs in MOVED.items():
        f = f'{ROOT}/public/data/route_{t}.json.gz'
        if not os.path.exists(f): continue
        D = json.loads(gzip.open(f).read()); P = D['points']; w = {q['code']: P[3 * min(len(P) // 3 - 1, round(q['s'] / 100))] for q in D['passing']}; code = H['stCode'].split('|')
        if any(abs(X['stLat'][code.index(c)] / 1e5 - w[c]) > .005 for c in cs): grow(H, X, D, [(P[i], P[i + 1]) for i in range(0, len(P), 3)], cs)
    fresh = [t for t in NEW if t not in no and os.path.exists(f'{ROOT}/data/source/route{t}/stations.json')]; code = H['stCode'].split('|'); first = np.concatenate([[0], np.cumsum(X['trN'].astype(int))]); misfit = []
    for t in JOINED():  # a run that changed since 2016 (other ends, a halt the old list lacks): its whole list of stations is written again from the route
        if t not in no: fresh += [] if t in fresh else [t]; continue
        rows = [code[c] for c in X['sqSt'][first[no.index(t)]:first[no.index(t) + 1]]]; st = [ALIAS.get(q['code'], q['code']) if q['code'] not in rows else q['code'] for q in json.load(open(f'{ROOT}/data/source/route{t}/timetable.json'))]; k = [rows.index(c) if c in rows else -1 for c in st]
        if -1 in k or k != sorted(k) or k[0] or k[-1] != len(rows) - 1: misfit.append(t)
    fresh += misfit; print('station lists written again', misfit) if misfit else None
    if not fresh and not any(a in no for a in RENUMBER) and not any(X['sqSt'][int(X['trN'][:no.index(t) + 1].astype(int).sum()) - 1] != H['stCode'].split('|').index(c[-1]) for t, c in EXTEND.items() if t in no) and all(H['stCode'].split('|').index(c) in X['sqSt'][int(X['trN'][:no.index(t)].astype(int).sum()):int(X['trN'][:no.index(t) + 1].astype(int).sum())] for t, l in INSERT.items() if t in no for _, c in l): return
    for t in fresh:
        D = json.loads(gzip.open(f'{ROOT}/public/data/route_{t}.json.gz').read()); P = D['points']; known = H['stCode'].split('|')
        if any(q['code'] not in known for q in D['passing']): grow(H, X, D, [(P[i], P[i + 1]) for i in range(0, len(P), 3)])
    code = H['stCode'].split('|'); first = np.concatenate([[0], np.cumsum(X['trN'].astype(int))]); L = []; gone = []
    for i, t in enumerate(no):
        r = slice(first[i], first[i + 1]); q = [list(X[k][r]) for k in ('sqSt', 'sqTrv', 'sqDw')]
        for a, c in INSERT.get(t, ()):
            if code.index(c) not in q[0]: j = q[0].index(code.index(a)) + 1; q[0].insert(j, code.index(c)); q[1].insert(j, 1); q[2].insert(j, 0)
        for c in EXTEND.get(t, ()):
            if code.index(c) not in q[0]: q[0].append(code.index(c)); q[1].append(1); q[2].append(0)
        L.append((RENUMBER.get(t, t), nm[i], {k: X[k][i] for k in ('trDep', 'trKm', 'trType', 'trDays', 'trFlag')}, q))
    gone = [a for a in L if a[0] in fresh]; L = [a for a in L if a[0] not in fresh]
    for t in fresh:
        D = f'{ROOT}/data/source/route{t}/'; tt = json.load(open(D + 'timetable.json')); r = sorted([(q['kmTrack'], q['code']) for q in tt] + [(q['kmTrack'], q['code']) for q in json.load(open(D + 'stations.json'))['passing'] if q['code'] in code]); g = json.loads(gzip.open(f'{ROOT}/public/data/route_{t}.json.gz').read())['name']
        L.append((t, g.replace('|', ' '), dict(trDep=tt[0]['dep'], trKm=round(tt[-1]['km']), trType=H['types'].index(NEW.get(t, 'superfast')), trDays=0, trFlag=0), [[code.index(c) for _, c in r], [0] + [max(1, round(v[0] - u[0])) for u, v in zip(r, r[1:])], [0] * len(r)]))
    kinds = {a[0]: a[2]['trType'] for a in gone}
    for a in L: a[2]['trType'] = kinds.get(a[0], a[2]['trType'])
    L.sort(key=lambda a: a[0]); assert len({a[0] for a in L}) == len(L); H['trNo'] = '|'.join(a[0] for a in L); H['trName'] = '|'.join(a[1] for a in L); X['trN'] = np.array([len(a[3][0]) for a in L], X['trN'].dtype)
    for k in L[0][2]: X[k] = np.array([a[2][k] for a in L], X[k].dtype)
    for j, k in enumerate(('sqSt', 'sqTrv', 'sqDw')): X[k] = np.array([v for a in L for v in a[3][j]], X[k].dtype)
def main():
    raw = bytearray(gzip.open(F).read()); n = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n]); X = {k: np.frombuffer(raw, dtype='<' + t if t != 'u1' else 'u1', count=l, offset=4 + n + o).copy() for k, (o, l, t) in H['sections'].items()}
    no = H['trNo'].split('|'); nm = H['trName'].split('|'); reshape(H, X, no, nm); no = H['trNo'].split('|'); code = H['stCode'].split('|'); first = np.concatenate([[0], np.cumsum(X['trN'].astype(int))]); done = []
    for p in sorted(glob.glob(f'{ROOT}/data/source/route*/timetable.json')):
        t = re.search(r'route(\w+)', p)[1]
        if t == '22102' or t not in no: continue  # 22102 is packed by build.py itself
        i = no.index(t); a, b = first[i], first[i + 1]; tt = json.load(open(p)); tt = tt.get('stops', tt) if isinstance(tt, dict) else tt; rows = [code[X['sqSt'][r]] for r in range(a, b)]
        old, c = [], int(X['trDep'][i])
        for r in range(a, b):
            if X['sqTrv'][r] == 65535: old.append(None); continue
            c += int(X['sqTrv'][r]); x = c; c += int(X['sqDw'][r]); old.append((x, c))
        at, k = {}, 0
        for q in tt: k = rows.index(q['code'] if q['code'] in rows else ALIAS.get(q['code'], q['code']), k); at[k] = (q['arr'] if q['arr'] is not None else q['dep'], q['dep'] if q['dep'] is not None else q['arr'])
        assert 0 in at and len(rows) - 1 in at, t; ks = sorted(at); new = [None] * len(rows)
        for u, v in zip(ks, ks[1:]):
            new[u], new[v] = at[u], at[v]; old[u] = old[u] or next((old[j] for j in range(u - 1, -1, -1) if old[j])); old[v] = old[v] or next((old[j] for j in range(v + 1, len(old)) if old[j])); o0, o1 = old[u][1], old[v][0]; g = [j for j in range(u + 1, v) if old[j]]
            for j in g: f = ((old[j][0] + old[j][1]) / 2 - o0) / max(1, o1 - o0); m = round(at[u][1] + min(1, max(0, f)) * (at[v][0] - at[u][1])); new[j] = (m, m)
        pd = new[0][1]; assert pd < 1440; X['trDep'][i] = pd; X['trFlag'][i] = 0
        for j, w in enumerate(new):
            r = a + j
            if w is None: X['sqTrv'][r], X['sqDw'][r] = 65535, 0; continue
            assert w[0] >= (pd if j else 0) and w[1] >= w[0], (t, rows[j], w, pd); X['sqTrv'][r] = 0 if j == 0 else w[0] - pd; X['sqDw'][r] = 0 if j == 0 else w[1] - w[0]; pd = w[1]
        con = json.load(open(p.replace('timetable', 'consist'))); X['trKm'][i] = round(tt[-1]['km']); X['trDays'][i] = con.get('days', DAYMASK.get(t, 0)); done.append((t, int(X['trDep'][i]), new[-1][0] - new[0][1], int(X['trKm'][i]), int(X['trDays'][i])))
    buf = b''; idx = {}
    for k, (o, l, t) in H['sections'].items(): buf += b'\0' * (-len(buf) % 4); idx[k] = [len(buf), len(X[k]), t]; buf += X[k].tobytes()
    H['sections'] = idx; head = json.dumps(H, ensure_ascii=False).encode(); head += b' ' * (-(len(head) + 4) % 4); raw = struct.pack('<I', len(head)) + head + buf
    with open(F + '.tmp', 'wb') as fh:
        with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(bytes(raw))
    os.replace(F + '.tmp', F); print('train, departs, minutes, km, days', done, os.path.getsize(F))
if __name__ == '__main__': main()
