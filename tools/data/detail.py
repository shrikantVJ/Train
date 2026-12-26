"""Hand-detailed route files.   python3 tools/data/detail.py 12123 [12301 ...] [--fresh]
Facts live in tools/data/gaz/ (one gazetteer for all lines, tied to stations or to lat/lon, so two trains on one line share them) and in tools/data/routes/r<no>.py (times, coaches, land).
Writes data/source/route<no>/*.json, public/data/route_<no>.json.gz and public/data/facts_<no>.json. Needs data/build/work.pkl and dem.npy from build.py. --fresh finds the rails and the highway crossings again.
Afterwards run tools/data/patch_detailed.py so the map's timetable agrees, then add the number to public/data/detailed.json."""
import csv, glob, gzip, importlib, json, math, os, pickle, re, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import detail_geom as geom
from detail_geom import ROOT, STEP, gauss
from gaz import stations as GS, rivers as GR, places as GP, towns as GT, facts as GF
for m in ('east', 'south', 'satpura', 'central', 'karnataka', 'khandesh', 'punjab', 'konkan', 'west', 'kerala', 'coromandel', 'sahyadri', 'kashmir', 'palar', 'teesta', 'aravali', 'majha', 'shirdi', 'bastar', 'doab', 'vidarbha', 'joins', 'far', 'more'):  # one file a region, each may hold ST, NOW, ELEV_EST, GUESS, RIVERS, PLACES, TOWNS, CHECKED, FACTS
    if not os.path.exists(f'{ROOT}/tools/data/gaz/{m}.py'): continue
    q = importlib.import_module(f'gaz.{m}')
    for mod, names in ((GS, 'ST ELEV_EST GUESS NOW'), (GR, 'RIVERS'), (GP, 'PLACES'), (GT, 'TOWNS CHECKED'), (GF, 'FACTS')):
        for n in names.split():
            v = getattr(q, n, None); v and (getattr(mod, n).update(v) if isinstance(v, dict) else getattr(mod, n).extend(v))
W = pickle.load(open(f'{ROOT}/data/build/work.pkl', 'rb')); S = W['S']; TR = dict(W['trains']); WIKI = 'https://en.wikipedia.org/wiki/'
FRESH = '--fresh' in sys.argv; HWF = os.environ.get('KHIDKI_NH', '/tmp/d12951/INDIA_NATIONAL_HIGHWAY.geojson')
COMPASS = dict(N=(0, 1), S=(0, -1), E=(1, 0), W=(-1, 0), NE=(.7, .7), NW=(-.7, .7), SE=(.7, -.7), SW=(-.7, -.7))
hm = lambda t, d: (d - 1) * 1440 + int(t[:2]) * 60 + int(t[3:]); dump = lambda p, o: json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- shared tables: names in three scripts and sourced station facts, the two older routes included
NAMES, STN = {}, {}
for r in ('22102', '12951'):
    st = json.load(open(f'{ROOT}/data/source/route{r}/stations.json'))
    for c, q in st.items():
        if c == 'passing': continue
        NAMES.setdefault(c, q['names'])
        if 'http' in (q.get('source') or ''): STN.setdefault(c, dict(p=q['platforms'], e=q.get('elev'), src=q['source'].split(' (platform')[0], tier=q['tier'], bld=q.get('building'), roof=q.get('roof')))
for r in [r for p in sorted(glob.glob(f'{ROOT}/tools/data/gaz/names*.tsv')) for r in csv.reader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)]:
    if not r or r[0].startswith('#'): continue
    r += [''] * (5 - len(r)); NAMES[r[0]] = dict(en=r[1], hi=r[2], **(dict(local=r[3], localLang=r[4]) if r[3] else {}))
for c, q in GS.ST.items(): STN[c] = {**STN.get(c, {}), **q}
title = lambda e: ' '.join({'JN': 'Jn', 'KA': 'ka', 'KI': 'ki', 'II': 'II'}.get(w, w.capitalize() if '.' not in w[:-1] else w) for w in e.split())

# holes in the rail survey closed by hand, (lon, lat) points; approximate
LINKS = [[(74.536902, 18.467592), (74.54892, 18.46803), (74.55461, 18.47032), (74.55959, 18.47275), (74.56386, 18.47437), (74.56754, 18.474823)],  # Daund chord line, newer than the survey; place estimated
         [(80.3590, 26.4289), (80.3578, 26.4380), (80.3566, 26.4460), (80.3535, 26.4518), (80.3507, 26.4540), (80.3463, 26.45312)],  # Chandari to Kanpur Central
    [(77.36156, 15.17951), (77.36115, 15.1815), (77.36155, 15.1840), (77.36275, 15.18621)],  # north throat of Guntakal, where the survey only has a switchback
    [(75.595616, 31.3279), (75.595667, 31.327938)],  # Jalandhar City: joins the line from Cantt to the one through the platforms, 6 m apart in the survey
    [(74.468434, 20.153137), (74.469611, 20.150598)], [(74.442616, 20.251468), (74.444086, 20.251766), (74.445116, 20.251733)]]  # Manmad east throat; Ankai: crossover from the Manmad east curve to the Daund line, 45 m apart
def highways(L, path):
    """where national highways cross the line; kept in roads.json so the 100 MB download is only needed once"""
    if os.path.exists(path) and not FRESH: return [(r['ref'], r['s']) for r in json.load(open(path))]
    if not os.path.exists(HWF): print('no highway file, crossings skipped'); return []
    seg = '/tmp/khidki-nh.pkl'
    if os.path.exists(seg): refs, A = pickle.load(open(seg, 'rb'))
    else:
        refs, A = [], []
        for f in json.load(open(HWF))['features']:
            g = f.get('geometry'); pr = {k.lower(): v for k, v in f['properties'].items()}
            if not g: continue
            ref = str(next((pr[k] for k in ('ref', 'new_nh_no', 'nh_no', 'nh_no_new', 'nh', 'name', 'road_name', 'nhnumber') if pr.get(k)), ''))
            for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
                q = np.array([p[:2] for p in l], np.float64); A.append(np.hstack([q[:-1], q[1:], np.full((len(q) - 1, 1), len(refs))]))
            refs.append(ref)
        A = np.vstack(A); pickle.dump((refs, A), open(seg, 'wb'))
    P = np.stack([L.lon, L.lat], 1); c = 0.02; cell = {}
    for i in range(len(P) - 1): cell.setdefault((int(P[i, 0] / c), int(P[i, 1] / c)), []).append(i)
    keys = np.array(list(cell)); K = set(map(tuple, keys.tolist())); lo, hi = P.min(0), P.max(0); B = A[(np.maximum(A[:, 0], A[:, 2]) > lo[0]) & (np.minimum(A[:, 0], A[:, 2]) < hi[0]) & (np.maximum(A[:, 1], A[:, 3]) > lo[1]) & (np.minimum(A[:, 1], A[:, 3]) < hi[1])]; o = []
    X = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    for ax, ay, bx, by, k in B:
        n = int(max(abs(bx - ax), abs(by - ay)) / c) + 1; seen = set()
        for t in range(n + 1):
            u, v = int((ax + (bx - ax) * t / n) / c), int((ay + (by - ay) * t / n) / c)
            for d in (-1, 0, 1):
                for e in (-1, 0, 1): seen.update(cell.get((u + d, v + e), ()))
        for i in seen:
            p, q = P[i], P[i + 1]
            if X((ax, ay), (bx, by), p) * X((ax, ay), (bx, by), q) < 0 and X(p, q, (ax, ay)) * X(p, q, (bx, by)) < 0: m = X((ax, ay), (bx, by), p); o.append((refs[int(k)], float((i + m / (m - X((ax, ay), (bx, by), q))) * STEP)))
    o.sort(key=lambda r: r[1]); k = []
    for r, s in o:
        m = re.search(r'\d+\s*-?\s*[A-Z]*', r); r = 'NH ' + m.group(0).strip() if m else 'Highway'
        if not k or s - k[-1][1] > 900: k.append((r, s))
    dump(path, [dict(ref=a, s=round(s)) for a, s in k]); return k

ASSET = dict(loco=('wap7', None), eog=('lhb_eog', None), general=('lhb_general', 'int_sleeper'), sleeper=('lhb_sleeper', 'int_sleeper'), ac3=('lhb_ac3', 'int_ac3'), ac2=('lhb_ac2', 'int_ac3'), ac1=('lhb_ac2', 'int_ac3'), chair=('lhb_chair', 'int_chair'), pantry=('lhb_ac3', None))
KIND = [(r'ENG', 'loco', None), (r'PWR|EOG', 'eog', 'generator car'), (r'HCP|VP|LPR', 'eog', 'high capacity parcel van; generator car body used as stand-in'), (r'RMS', 'eog', 'mail van; generator car body used as stand-in'), (r'GRD|SLR', 'general', 'guard, luggage and disabled-access coach'), (r'GN|GS', 'general', None), (r'D\d|DL', 'general', 'second sitting; general coach used as stand-in'), (r'S\d|SE', 'sleeper', None),
        (r'PC', 'pantry', 'pantry car; AC-3 body used as stand-in'), (r'DC', 'pantry', 'dining car; AC-3 body used as stand-in'), (r'M\d|BE|ME', 'ac3', 'AC 3-tier economy; ordinary AC-3 used as stand-in'), (r'B\d', 'ac3', None), (r'HA', 'ac1', 'AC first class and AC 2-tier in one coach; AC-2 body used as stand-in'), (r'H\d', 'ac1', 'AC first class; AC-2 body and AC-3 interior used as stand-in'), (r'A\d', 'ac2', None), (r'K\d', 'chair', 'Anubhuti, the top class of seat; AC chair car used as stand-in'), (r'EV', 'chair', 'Vistadome with glass roof; AC chair car used as stand-in'), (r'C\d|E\d', 'chair', 'AC chair car')]
BORROWED = {}
def consist(M):
    out, seen = [], Counter()
    for w in M.COACHES.split():
        m = re.fullmatch(r'([A-Z]+)(\d+)-[A-Z]*(\d+)', w); lab = [w] if not m else [f'{m[1]}{i}' for i in (range(int(m[2]), int(m[3]) + 1) if int(m[2]) <= int(m[3]) else range(int(m[2]), int(m[3]) - 1, -1))]
        for l in lab:
            _, kind, real = next(k for k in KIND if re.match(k[0], l)); a, i = ASSET[kind]; seen[l] += 1; multi = M.COACHES.split().count(l) > 1; o = dict(label=M.LOCO if kind == 'loco' else f'{l}{seen[l]}' if multi else l, kind=kind, asset=a)
            if i: o['interior'] = i
            if kind == 'loco': o['real'] = M.LOCO_REAL; o['approx'] = True
            elif real: o['real'] = real; o['approx'] = 'stand-in' in real
            out.append({k: v for k, v in o.items() if v is not False})
    return dict(coaches=out, livery=M.LIVERY, source=M.COACH_NOTE, approx=True, vmaxKmh=M.VMAX, coachCount=len(out) - 1, reversals=[], runningDays=M.DAYS_TEXT, days=M.DAYS, sources=M.COACH_SRC)

def build(no):
    M = importlib.import_module(f'routes.r{no}'); OUT = f'{ROOT}/data/source/route{no}'; os.makedirs(OUT, exist_ok=True); T = M.T; codes = [t[0] for t in T]; km = [t[2] for t in T]
    if hasattr(M, 'PARTS'): from nice import junk as jk; from routes import parts as PT; PT.joined(M, no, TR, S, jk, NAMES)
    old = getattr(M, 'OLD_NO', no); way = [c for c, *_ in TR[old] if S[c].get('ll')] if old in TR and not hasattr(M, 'COVER') else list(M.WAY); way = [c for c in way if c not in getattr(M, 'DROP', ())]; ll = {c: S[c]['ll'] if S.get(c, {}).get('ll') else M.PLACE[c] for c in way}
    for c in way: S.setdefault(c, dict(code=c, name=c, ll=ll[c], approx=True))
    way = way[way.index(M.FIRST) if hasattr(M, 'FIRST') else 0:way.index(M.LAST) + 1 if hasattr(M, 'LAST') else None]; ll = {c: ll[c] for c in way}  # a train that covers part of an older one's run
    for after, c, la, lo_ in getattr(M, 'ADD', ()): way.insert(way.index(after) + 1, c); ll[c] = (lo_, la); S.setdefault(c, dict(code=c, name=c, ll=(lo_, la), approx=True))
    ll.update({c: p for c, p in getattr(M, 'PLACE', {}).items()})
    L = geom.Line(*(np.array(v) for v in zip(*M.RAILS))) if hasattr(M, 'RAILS') else geom.load(no, {**ll, **getattr(M, 'PASS', {})}, getattr(M, 'VIA', codes), M.LEAD, M.TAIL, getattr(M, 'RMIN', 400.0), getattr(M, 'TIGHT', ()), FRESH, [l for l in LINKS if min(geom.hv(l[0], p) for p in ll.values()) < 8000], getattr(M, 'TURN', ())); N, LEN = L.N, L.len; sv = np.arange(N) * STEP
    for r in getattr(M, 'BORROW', ()):  # station names and layouts another route's researchers wrote, where the shared gazetteer has none
        for c, o in json.loads(gzip.open(f'{ROOT}/public/data/route_{r[0]}.json.gz').read())['stations'].items():
            if c in ll and c not in NAMES and o.get('names'): NAMES[c] = o['names']; BORROWED[c] = o
    # ---- stations on the way, in order
    from nice import junk
    cand, hint = [], 0
    for c in way:
        if c not in codes and junk(c, S[c]['name']) and c not in NAMES: continue
        d, s, _ = L.proj(ll[c], max(0, hint - 250), min(N, hint + 1500)); w = 1000 if c in codes else 3 if c in STN or c in GS.GUESS or c in GS.ELEV_EST else .4 if S[c].get('approx') else 1
        if d > (1500 if c in codes else 900): cand.append((c, None, 0)); assert c not in codes, (c, d); continue
        cand.append((c, s, w)); hint = int(s // STEP)
        if c not in NAMES: print('  no names for', c, S[c]['name'])
    ok = [i for i, q in enumerate(cand) if q[1] is not None]; best, prev = {}, {}  # heaviest run of stations whose places agree with the timetable order
    for i in ok:
        o = [(best[j], j) for j in ok if j < i and cand[j][1] + 250 < cand[i][1]]; m = max(o, default=(0, None)); best[i] = m[0] + cand[i][2]; prev[i] = m[1]
    i = max(best, key=best.get); keep = set()
    while i is not None: keep.add(i); i = prev[i]
    ch, wrong = {}, []
    for i, (c, s, w) in enumerate(cand):
        if i in keep: ch[c] = s; continue
        a = max((j for j in keep if j < i), default=None); b = min((j for j in keep if j > i), default=None); assert c not in codes, (c, s)
        if a is None or b is None or cand[b][1] - cand[a][1] < 3000 or any(j not in keep for j in range(a + 1, b) if j != i): wrong.append(c); continue
        ch[c] = (cand[a][1] + cand[b][1]) / 2; S[c]['approx'] = True; ll[c] = L.at(ch[c])[::-1]; wrong.append(c + ' (put halfway)')
    if wrong: print('  place does not fit the order:', *wrong)
    ss = [ch[c] for c in codes]; s2k = lambda s: float(np.interp(s, ss, km)) if s >= ss[0] else (s - ss[0]) / 1000
    print(f'{no}: curve {LEN / 1000:.1f} km, timetable {km[-1]} km;', ' '.join(f'{c}:{(s - ss[0]) / 1000:.0f}/{k}' for c, s, k in zip(codes, ss, km)))
    stops = []
    for t in T:
        c, n, k, a, d, day, p = t[:7]; la, lo_ = L.at(ch[c]); q = dict(code=c, name=n, km=k, kmTrack=round((ch[c] - ss[0]) / 1000, 2), arr=hm(a, day) if a else None, dep=hm(d, day + (1 if a and d < a else 0)) if d else None, platform=p, lat=round(la, 5), lon=round(lo_, 5), elev=STN.get(c, {}).get('e'), state=S[c].get('state'), zone=S[c].get('zone'))
        q = {k: v for k, v in q.items() if v is not None or k in ('arr', 'dep')}
        if c in M.NOTES: q['note'] = M.NOTES[c]
        if c in GS.NOW: q['codeNow'] = GS.NOW[c]
        stops.append(q)
    def place(at):
        """-> (s, lat, lon, side, offset) or None when the place is not on this line"""
        if isinstance(at[0], str):
            at = list(at); a = at.pop(0)
            if a not in ch: return None
            if at and isinstance(at[0], str) and at[0] not in COMPASS:
                b = at.pop(0)
                if b not in ch: return None
                s = ch[a] + (ch[b] - ch[a]) * at.pop(0)
            else: s = ch[a]
            s = min(LEN - 50, max(50, s)); la, lo_ = L.at(s)
            if not at: return s, la, lo_, 0, 0
            cx, cy = COMPASS[at[0]]; dx, dy = L.dir(s); side = 1 if dx * cy - dy * cx < 0 else -1; off = at[1]; h = math.hypot(dx, dy); la += -side * dx / h * off / 111195; lo_ += side * dy / h * off / 111195 / math.cos(la * geom.D2R); return s, la, lo_, side, off
        d, s, o = L.proj((at[1], at[0])); return s, at[0], at[1], 1 if o > 0 else -1, round(d)
    nearst = lambda s: min(ch, key=lambda c: abs(ch[c] - s)); G = []
    def add(t, n, s, la, lo_, side, off, ln, par, ap, src): G.append(dict(type=t, lat=round(la, 5), lon=round(lo_, 5), nearStation=nearst(s), kmFromOrigin=round(s2k(s), 2), kmTrack=round((s - ss[0]) / 1000, 2), lengthM=round(ln), side=side, offsetM=round(off), name=n, params=par, approx=ap, source=src))
    A0, A1 = ss[0] - 900, ss[-1] + 600
    for r in GR.RIVERS:
        p = place(r['at'])
        if not p or (not isinstance(r['at'][0], str) and p[4] > 450) or not A0 < p[0] < A1: continue
        la, lo_ = L.at(p[0]); add('river', r['name'], p[0], la, lo_, 0, 0, r['L'], {'dry': 1} if r['dry'] else {}, r['approx'], r['source']); add('bridge', r['name'] + ' bridge', p[0], la, lo_, 0, 0, r['L'], r['bridge'], r['approx'], r['source'])
    for q in GP.PLACES:
        p = place(q['at'])
        if not p or (not isinstance(q['at'][0], str) and p[4] > q['max']) or not A0 < p[0] < A1: continue
        s, la, lo_, sd, off = p; across = q['t'] in ('tunnel', 'cutting', 'embankment', 'viaduct', 'junction', 'levelcrossing')
        if across: la, lo_ = L.at(s); sd = off = 0
        if q['t'] == 'landmark' and q['params'].get('node'): off = max(off, 120 if q['L'] < 100 else 230)
        if q['t'] == 'hill': off = max(off, q['params'].get('radius', 0) * .75 + 120)
        add('bridge' if q['t'] == 'viaduct' else q['t'], q['name'], s, la, lo_, sd, off, q['L'], dict(q['params']), q['approx'], q['source'])
    have = {(g['type'], g['name']) for g in G}
    for r in getattr(M, 'BORROW', ()):  # features another route's researchers placed on track this train shares
        for f in json.load(open(f'{ROOT}/data/source/route{r[0]}/geography.json')):
            if f['type'] == 'road' and 'ref' not in f['params'] or (f['type'], f['name']) in have or f['nearStation'] not in ch and f['nearStation'] not in r[1]: continue
            if f['type'] in ('road', 'town') and f['type'] == 'road': continue
            la, lo_ = (f['lat'], f['lon']) if f.get('lat2') is None else ((f['lat'] + f['lat2']) / 2, (f['lon'] + f['lon2']) / 2); d, s, o = L.proj((lo_, la)); on = f['side'] == 0
            if not A0 < s < A1 or on and d > 250 or not on and abs(d - f['offsetM']) > 1200: continue
            if r[2] and not any(min(ch[a], ch[b]) - 1 <= s <= max(ch[a], ch[b]) + 1 for a, b in r[2]): continue
            if on: la, lo_ = L.at(s)
            add(f['type'], f['name'], s, la, lo_, 0 if on else 1 if o > 0 else -1, 0 if on else max(d, f['offsetM']), f['lengthM'], f['params'], f['approx'], f['source']); have.add((f['type'], f['name']))
    for c, n, pop, *x in GT.TOWNS:
        if c in ch and ('town', n) not in have:
            la, lo_ = L.at(ch[c]); ln = min(18000, 2600 * (pop / 30000) ** 0.43); chk = GT.CHECKED.get(n); add('town', n, ch[c], la, lo_, 0, 0, ln, dict(pop=pop, year=2011, **({'popChecked': 1} if chk else {})), not chk, chk or 'Census of India 2011 figure from general knowledge, not checked again'); have.add(('town', n))
    for ref, s in highways(L, f'{OUT}/roads.json'):
        if A0 < s < A1: la, lo_ = L.at(s); add('road', f'{ref} crossing', s, la, lo_, 0, 0, 24, dict(ref=ref, lanes=4 if re.fullmatch(r'NH (44|48|19|16|27|52|2|7|30|66|60)', ref) else 2, crossing='overbridge'), True, 'https://github.com/datta07/INDIAN-SHAPEFILES (INDIA_NATIONAL_HIGHWAY.geojson, MIT) crossed with the rail alignment; bridge type and lanes estimated')
    G.sort(key=lambda g: g['kmTrack'])
    # ---- station layouts
    st = {}
    for c, s in ch.items():
        if c in BORROWED and c not in STN: st[c] = dict(BORROWED[c]); continue
        nm = dict(NAMES.get(c) or dict(en=S[c]['name'].upper())); q = STN.get(c, {}); mum = c in GS.SUBURBAN; pl = q.get('p') or GS.GUESS.get(c, 4 if mum else 2); t = q.get('tier') or (1 if pl >= 7 and c in codes else 2 if pl >= 4 and not mum or c in codes else 3)
        o = dict(code=c, platforms=pl, ourSide=-1, platformLen=620 if t == 1 else 560 if t == 2 else 420, island=False, roof=q.get('roof') or ('peb' if t == 1 else 'shelters'), fob=q.get('fob', 3 if t == 1 else 1), building=q.get('bld') or ('stn_modern' if t == 1 else 'stn_small'), tier=t, names=nm, approx=True)
        if q.get('note'): o['notes'] = q['note']
        if q.get('e') is not None: o['elev'] = q['e']
        o['source'] = (q['src'] + ' (platform count)' if q.get('src') and q.get('p') else 'platform count estimated') + '; our side, building model and footbridges are estimates; local-script names written by us from the usual spelling'; st[c] = o
    # ---- heights
    dem = np.load(f'{ROOT}/data/build/dem.npy').astype(float); la0, lo0, ds = json.load(open(f'{ROOT}/data/build/dem.json')); fy, fx = (L.lat - la0) / ds, (L.lon - lo0) / ds; iy, ix = fy.astype(int), fx.astype(int); ty, tx = fy - iy, fx - ix
    z = gauss(dem[iy, ix] * (1 - ty) * (1 - tx) + dem[iy, ix + 1] * (1 - ty) * tx + dem[iy + 1, ix] * ty * (1 - tx) + dem[iy + 1, ix + 1] * ty * tx, 25)
    ctrl = {ch[c]: float(STN[c]['e']) for c in ch if STN.get(c, {}).get('e') is not None}; ctrl.update({ch[c]: float(o['elev']) for c, o in BORROWED.items() if c in ch and c in codes and o.get('elev') is not None}); ctrl.update({ch[c]: float(e) for c, e in GS.ELEV_EST.items() if c in ch and ch[c] not in ctrl}); ks = sorted(ctrl); assert ks; res = [ctrl[k] - z[int(k // STEP)] for k in ks]; print('  grid minus station', [(nearst(k), round(-r)) for k, r in zip(ks, res)])
    base = np.interp(sv, ks, [ctrl[k] for k in ks]); full = z + np.interp(sv, ks, res); wt = np.ones(N); gmax = np.full(N, 1 / 110); ghat = np.zeros(N)
    for a, b, w in getattr(M, 'RELIEF', ()): i, j = sorted((ch[a], ch[b])); wt[(sv > i) & (sv < j)] = w
    for a, b, g in getattr(M, 'GRADE', ()): i, j = sorted((ch[a], ch[b])); gmax[(sv > i - 300) & (sv < j + 300)] = 1 / g; ghat[(sv > i) & (sv < j)] = 1 if g < 60 else 0
    zz = base + (full - base) * gauss(wt, 20)
    def lim(a, sg):
        a = a * sg
        for i in range(1, N): a[i] = min(a[i], a[i - 1] + gmax[i] * STEP)
        for i in range(N - 2, -1, -1): a[i] = min(a[i], a[i + 1] + gmax[i] * STEP)
        return a * sg
    wob = gauss(np.random.default_rng(int(no)).normal(0, 1, N), 9); wob *= 1.7 / wob.std(); flat = np.ones(N)
    for s in ch.values(): flat *= 1 - np.exp(-((sv - s) / 700.0) ** 2)
    floor = min(3.5, min(ctrl.values())); zz = np.maximum(zz + wob * flat * (1 - ghat), floor); zz = 0.5 * (lim(zz.copy(), 1) + lim(zz.copy(), -1))
    for s in ss: m = np.exp(-((sv - s) / 450.0) ** 4); zz = zz * (1 - m) + m * np.interp(s, sv, zz)
    zz = gauss(zz, 2.0); zz = 0.5 * (lim(zz.copy(), 1) + lim(zz.copy(), -1)); gr = np.abs(np.diff(zz)) / STEP; er = [(nearst(k), round(float(np.interp(k, sv, zz) - ctrl[k]), 1)) for k in ks]; print('  station error over 4 m', [e for e in er if abs(e[1]) > 4], 'steepest 1 in', round(1 / gr.max()), 'height', round(zz.min(), 1), round(zz.max(), 1))
    for c in ch: st[c].setdefault('elev', round(float(np.interp(ch[c], sv, zz)), 1))
    for q in stops:
        if 'elev' not in q: q['elev'] = st[q['code']]['elev']; q['elevApprox'] = True
    # ---- land types: the base spans of the route file with towns laid over them
    BIO = getattr(M, 'BIO', None) or [(M.WAY[0], -1, next((x[0] for r, a, b, *x in M.PARTS if r == 'gap' and x), 'gangetic'))] + [(a, 0, x[0]) for r, a, b, *x in M.PARTS if r == 'gap' and x and a != M.WAY[0]]
    cut = [(max(0.0, ch[c] + k * 1000), b) for c, k, b in BIO]; cut[0] = (0.0, cut[0][1]); assert all(a[0] < b[0] for a, b in zip(cut, cut[1:])), cut
    lab = np.empty(N, object)
    for (a, b), (e, _) in zip(cut, cut[1:] + [(LEN + 1, '')]): lab[(sv >= a) & (sv < e)] = b
    if COV_LAND := getattr(M, 'COVER', None): PT.land(M, L, ch, lab, sv)
    for g in G:
        if g['type'] == 'town' and g['side'] == 0 and g['params'].get('pop', 0) >= 40000:
            s = g['kmTrack'] * 1000 + ss[0]; m = (sv > s - g['lengthM'] * .4) & (sv < s + g['lengthM'] * .4) & (lab != 'mumbai_urban'); lab[m] = 'urban'
    B, a = [], 0
    for i in range(1, N + 1):
        if i == N or lab[i] != lab[a]: B.append([a * STEP, min(LEN, i * STEP), str(lab[a])]); a = i
    k = 1
    while k < len(B):  # no slivers
        if B[k][1] - B[k][0] < 1500 or B[k][2] == B[k - 1][2]: B[k - 1][1] = B[k][1]; B.pop(k)
        else: k += 1
    B[-1][1] = LEN; bi = [dict(kmFrom=round(max(0, s2k(a)), 1), kmTo=round(s2k(min(b, ss[-1])), 1), id=t) for a, b, t in B]
    # ---- captions; km is a share of the whole curve, as the ride reads it
    fa = []
    def fact(s, side, ti, tx, src): assert len(tx) <= 140, (len(tx), tx); fa.append(dict(km=round(s / LEN * km[-1], 1), side=side, title=ti, text=tx, source=src))
    from gaz.joins import FACTS as JF; from gaz.far import FACTS as FF; JOIN = {f[1] for f in JF + FF} - {f[1] for f in GF.FACTS if f[4:] and 'only' in f[4]}
    COV = [(min(ch[a], ch[b]) - 900, max(ch[a], ch[b]) + 900) for _, a, b in getattr(M, 'COVER', ())]
    for f in PT.captions(M, L, ch, GF.REVERSED) if COV else (): fact(*f)
    for at, ti, tx, src, *opt in list(GF.FACTS) + [(*f[:4], {'own': 1}) for f in getattr(M, 'FACTS', ())]:
        o = opt[0] if opt else {}
        if no in o.get('skip', ()) or 'only' in o and no not in o['only']: continue
        p = place(at)
        if p and 'own' not in o and any(a <= p[0] <= b for a, b in COV) and (ti not in JOIN or any(abs(f['km'] - p[0] / LEN * km[-1]) < 1.5 for f in fa)): continue  # the pieces bring their own; what joins.py says is newer than most of them
        if p and (isinstance(at[0], str) or p[4] < o.get('max', 9000)) and A0 < p[0] < A1 and (p[4] < 30 or not isinstance(at[0], str) or True): fact(p[0], 0 if p[4] < 40 else p[3], ti, tx, src)
    for r, want in getattr(M, 'BORROW_FACTS', {}).items():
        rt = json.loads(gzip.open(f'{ROOT}/public/data/route_{r}.json.gz').read()); P = rt['points']; n = len(P) // 3; tot = rt['stops'][-1]['km']; fs = {f['title']: f for f in json.load(open(f'{ROOT}/public/data/facts_{r}.json'))}
        for w in want:
            f = fs[w]; i = min(n - 1, round(f['km'] / tot * (n - 1))); d, s, _ = L.proj((P[i * 3 + 1], P[i * 3])); assert d < 1500, (w, d); j = min(n - 1, i + 5); same = np.dot(L.dir(s), ((P[j * 3 + 1] - P[i * 3 + 1]) * math.cos(P[i * 3] * geom.D2R), P[j * 3] - P[i * 3])) > 0; back = () if same else GF.REVERSED.get(w, ()); back = (back,) if isinstance(back, str) else back; tx = back[0] if back else f['text']
            if not same and not back: assert not re.search(r'\b(left|right|ahead|you just passed)\b', tx, re.I), (w, tx, 'write what it says the other way round in gaz/facts.py REVERSED')
            fact(s, f['side'] if same else -f['side'], back[1] if len(back) > 1 else f['title'], tx, f['source'])
    fa.sort(key=lambda f: f['km']); co = consist(M)
    # ---- pack: same shape as route_22102.json.gz
    F = []
    for f in G:
        s = ss[0] + f['kmTrack'] * 1000; h = f['lengthM'] / 2; o = dict(type=f['type'], s0=round(max(0, s - h)), s1=round(min(LEN, s + h)), side=f['side'], name=f['name'], approx=f['approx']); par = {k: v for k, v in f['params'].items() if isinstance(v, (int, float, str))}; a = par.pop('asset', None)
        if a: o['asset'] = a
        if f['side']: o['d'] = abs(f['offsetM'])
        if par: o['params'] = par
        o['source'] = f['source']; F.append(o)
    hard = sorted((f for f in F if f['type'] in ('bridge', 'tunnel')), key=lambda f: f['s0']); moved = 0
    for a, b in zip(hard, hard[1:]):
        if a['s1'] + 12 > b['s0']:
            print('  overlap settled:', a['name'], '|', b['name']); m = (a['s1'] + b['s0']) / 2; a['s1'], b['s0'] = round(max(a['s0'] + 8, m - 6)), round(min(b['s1'] - 8, m + 6))
            for x in (a, b):
                for r in F:
                    if r['type'] == 'river' and x['name'] == r['name'] + ' bridge': r['s0'], r['s1'] = x['s0'], x['s1']
    for x in [f for f in hard if f['s1'] - f['s0'] > 30]:  # a platform cannot stand on a viaduct or in a tunnel: the crossing moves to the platform end when there is room
        for c, s in ch.items():
            h = st[c]['platformLen'] / 2 + 25; w = x['s1'] - x['s0']
            if x['s0'] >= s + h or x['s1'] <= s - h: continue
            for a in sorted((round(s + h), round(s - h - w)), key=lambda a: abs(a - x['s0'])):
                if abs(a - x['s0']) <= 480 and a > 0 and a + w < LEN and not any(o is not x and o['s0'] - 15 < a + w and o['s1'] + 15 > a for o in hard) and not any(k != c and abs(a + w / 2 - q) < st[k]['platformLen'] / 2 + w / 2 for k, q in ch.items()):
                    print('  off the platform:', x['name'], c, a - x['s0']); x['s0'], x['s1'] = a, a + w
                    for r in F:
                        if r['type'] == 'river' and x['name'] == r['name'] + ' bridge': r['s0'], r['s1'] = a, a + w
                    break
    hard.sort(key=lambda f: f['s0'])
    for f in F:
        if f['type'] not in ('levelcrossing', 'road', 'cutting', 'embankment'): continue
        for t in hard:
            if f['s1'] <= t['s0'] or f['s0'] >= t['s1'] or f['type'] == 'road' and t['type'] == 'tunnel': continue
            w = f['s1'] - f['s0']; moved += 1; ahead = f['s0'] + f['s1'] > t['s0'] + t['s1']
            if w > 60: f['s0'], f['s1'] = (t['s1'] + 4, max(f['s1'], t['s1'] + 20)) if ahead else (min(f['s0'], t['s0'] - 20), t['s0'] - 4)
            else: f['s0'] = t['s1'] + 60 if ahead else t['s0'] - 60 - w; f['s1'] = f['s0'] + w
    F = [f for f in F if 0 <= f['s0'] <= f['s1'] <= LEN]; F.sort(key=lambda f: f['s0'])
    pas = [dict(code=c, name=title(NAMES[c]['en']) if c in NAMES else S[c]['name'].title(), s=round(s)) for c, s in ch.items()]; stn = {t[0]: t[1] for t in T}
    for p in pas: p['name'] = stn.get(p['code'], p['name'])
    keep = ('code', 'name', 'km', 'arr', 'dep', 'platform', 'elev', 'state', 'zone', 'lat', 'lon'); so = [{k: v for k, v in q.items() if k in keep} for q in stops]
    R = dict(trainNo=no, name=M.NAME, stops=so, step=STEP, points=[v for a, b, c in zip(L.lat, L.lon, zz) for v in (round(float(a), 6), round(float(b), 6), round(float(c), 2))], biomes=[dict(s0=a, s1=b, id=t) for a, b, t in B], features=F, stations=st, consist=co, passing=pas, approxGeometry=False,
        sources=['Rail alignment: INDIAN_RAILWAYS.geojson, datta07/INDIAN-SHAPEFILES (MIT), smoothed to railway curves', 'Station positions: datameet/railways (CC0)', M.TIMES, 'Elevation: ITU-R P.1511-2 grid (about 9 km cells) fitted to published station heights; between stations it is an estimate', f'Bridges, hills, landmarks: data/source/route{no}/geography.json, a source on each'])
    dump(f'{OUT}/timetable.json', stops); dump(f'{OUT}/stations.json', {**st, 'passing': [dict(code=c, name=p['name'], lat=round(ll[c][1], 5), lon=round(ll[c][0], 5), km=round(s2k(ch[c]), 1), kmTrack=round((ch[c] - ss[0]) / 1000, 1), approx=bool(S[c].get('approx')), names=st[c]['names']) for c, p in zip(ch, pas) if c not in codes]}); dump(f'{OUT}/geography.json', G); dump(f'{OUT}/biomes.json', bi); dump(f'{OUT}/consist.json', co); dump(f'{ROOT}/public/data/facts_{no}.json', fa)
    raw = json.dumps(R, ensure_ascii=False, separators=(',', ':')).encode(); out = f'{ROOT}/public/data/route_{no}.json.gz'
    with open(out + '.tmp', 'wb') as fh:
        with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(raw)
    os.replace(out + '.tmp', out); print('  stations', len(ch), 'features', len(F), dict(Counter(f['type'] for f in F)), 'sourced', sum(not f['approx'] for f in F), 'with a page', sum('http' in f['source'] for f in F if f['type'] != 'road'), 'moved', moved, 'facts', len(fa), 'biomes', len(B), 'bytes', len(raw), os.path.getsize(out))
if __name__ == '__main__':
    for no in [a for a in sys.argv[1:] if a.isdigit()]: build(no)
