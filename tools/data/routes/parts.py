"""A train put together from routes that are already researched.   from routes.parts import sheet, joined
PARTS = [(route, from, to), ...] in riding order; a piece may run backwards. A stretch nobody researched is ('gap', from, to[, land type]): its stations come from the train's own row in the 2016 table (GAPWAY to list them by hand).
What is taken over: stations on the way and their places, the path, ghat grades and radii, land types, features (as BORROW does) and captions. When every piece is one slice of one route the rails are that route's own points."""
import csv, functools, glob, gzip, importlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
NEWCODE = {'VGLJ': 'JHS', 'RKMP': 'HBJ', 'PRYJ': 'ALD', 'DDU': 'MGS', 'NDPM': 'HBD', 'CSMT': 'CSTM', 'MCTM': 'UHP', 'PTKC': 'CHKB', 'MMCT': 'BCT', 'GJT': 'GJUT', 'SMVJ': 'SMBJ', 'SBIB': 'SBI', 'YJUD': 'JUD', 'NKOT': 'DKNT', 'KLBG': 'GR', 'BNRS': 'MUV'}  # today's code -> the one kept from the 2016 table
OWN = {'Coromandel Express', 'To the hills since 1995', 'Queen of the Deccan', 'Green for a queen', 'Bankers off', 'Karnataka Express', 'To the hill shrine', 'Named for a river', "Journey's end", 'Glass roof to Goa', 'Food Queen', 'Shatabdi south', 'Punjab Mail', 'As far as Peshawar', 'Vande Bharat', 'Twins', 'Longer than before', 'Tamil Nadu Express', 'First in the east', 'To Assam by day', 'One class for all', 'Turning back', 'This very train', 'The flood of 2021', 'Extra engines, please', 'All change ends'}  # captions about one train, not about the place
@functools.lru_cache(None)
def route(no): return json.loads(gzip.open(f'{ROOT}/public/data/route_{no}.json.gz').read())
@functools.lru_cache(None)
def names():
    o = {}
    for p in sorted(glob.glob(f'{ROOT}/tools/data/gaz/names*.tsv')):
        for r in csv.reader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            if len(r) > 2 and not r[0].startswith('#'): o[r[0]] = r[1].title().replace(' Jn', ' Junction')
    for p in sorted(glob.glob(f'{ROOT}/public/data/route_*.json.gz')):
        for q in route(re.search(r'route_(\w+)\.json', p)[1])['passing']: o[q['code']] = q['name']
    for p in sorted(glob.glob(f'{ROOT}/tools/data/routes/r*.py')):  # the spelling used in timetables already written wins
        for c, n in re.findall(r"^(?:T = parse\(''')?([A-Z]{1,5}) ([^|\n]+)\|\d+\|", open(p, encoding='utf-8').read(), re.M): o[c] = n
    o.update(GR='Kalaburagi Junction', KLBG='Kalaburagi Junction', UHP='Martyr Captain Tushar Mahajan (Udhampur)', PUNE='Pune Junction', PNVL='Panvel Junction', MAS='MGR Chennai Central', JAT='Jammu Tawi', CHI='Chiplun', LTT='Mumbai LTT', DCH='Dhariwal', MUV='Banaras'); return o
def sheet(txt, other='', who='etrain', keep=(), **nm):
    """CODE|km|arrives|departs|day|platform lines -> T and NOTES. other: 'BPL 3, NDLS 4' = platforms the second page prints."""
    T, notes = [], {}
    for l in txt.strip().split('\n'):
        c, k, a, d, day, p = l.strip().split('|'); c = c if c in keep else NEWCODE.get(c, c); T.append((c, nm.get(c) or names()[c], int(k), a or None, d or None, int(day), p or '1'))
        if not p: notes[c] = 'Platform not printed; platform 1 assumed.'
    for q in filter(None, other.split(', ')): c, p = q.split(' '); c = NEWCODE.get(c, c) if c not in keep else c; assert c in {t[0] for t in T}, c; notes[c] = f'{who} lists platform {p}.'
    for new, old in NEWCODE.items():
        if old in {t[0] for t in T} and old not in ('GJUT', 'SMBJ', 'JUD'): notes[old] = f'Code now {new}. ' + notes.get(old, '')
    return T, {c: n.strip() for c, n in notes.items()}
@functools.lru_cache(None)
def limits(r):
    """ghat radii, grades, relief and reversals of a researched train, those of its own pieces included"""
    if r == '22102': return dict(TIGHT=[('KJT', 'LNL', 230, 3)], GRADE=[('KJT', 'LNL', 37)], RELIEF=[('KJT', 'LNL', 0), ('KYN', 'KJT', .3), ('LNL', 'DD', .2)], TURN=[])
    if r == '12951': return dict(TIGHT=[], GRADE=[], RELIEF=[('BCT', 'GDA', .2)], TURN=[])
    m = importlib.import_module(f'routes.r{r}'); o = {k: list(getattr(m, k, ())) for k in ('TIGHT', 'GRADE', 'RELIEF', 'TURN')}
    if not hasattr(m, 'COVER'):
        for q, a, b, *x in getattr(m, 'PARTS', ()):
            if q == 'gap': continue
            allc = [p['code'] for p in sorted(route(q)['passing'], key=lambda p: p['s'])]; cs = {p['code'] for p in seg(q, a, b)[0]}; o['TURN'] += [t for t in limits(q)['TURN'] if t in cs]
            for k in ('TIGHT', 'GRADE', 'RELIEF'):
                for u, w, *z in limits(q)[k]:
                    if u in allc and w in allc: i, j = sorted((allc.index(u), allc.index(w))); c = [c for c in allc[i:j + 1] if c in cs]; len(c) > 1 and o[k].append((c[0], c[-1], *z))
    return o
@functools.lru_cache(None)
def vias(r):
    """stations that hold the path of a researched train on the right rails"""
    m = importlib.import_module(f'routes.r{r}') if os.path.exists(f'{HERE}/r{r}.py') else None; v = {t['code'] for t in route(r)['stops']} | set(getattr(m, 'GAPVIA', ()))
    if not hasattr(m, 'COVER') and hasattr(m, 'PARTS'): return v.union(*(vias(q) for q, *_ in m.PARTS if q != 'gap'))
    return v | set(getattr(m, 'VIA', ()))
def seg(r, a, b):
    """stations of a piece in riding order: ([passing...], runs backwards)"""
    q = sorted(route(r)['passing'], key=lambda p: p['s']); c = [p['code'] for p in q]; i, j = c.index(a), c.index(b); return (q[i:j + 1], False) if i < j else (q[j:i + 1][::-1], True)
def joined(M, no, TR, S, junk, NAMES):
    """fills WAY, PLACE, VIA, TIGHT, GRADE, RELIEF, TURN, BORROW and COVER of a module that has PARTS"""
    stops = [t[0] for t in M.T]; way, place, via, cover, lim = [], {}, [], [], dict(TIGHT=[], GRADE=[], RELIEF=[]); turn = list(getattr(M, 'TURN', ()))
    for c, p in getattr(M, 'NEWST', {}).items(): S.setdefault(c, dict(code=c, name=c, approx=True)); S[c].setdefault('ll', p)  # opened after the 2016 table
    def put(c, p, v):
        if way and way[-1] == c: return
        assert c not in way, (c, 'twice'); way.append(c); place[c] = p
        if v or c in stops: via.append(c)
    for r, a, b, *x in M.PARTS:
        if r == 'gap':
            row = getattr(M, 'GAPWAY', {}).get((a, b)) or [c for c, *_ in TR[getattr(M, 'OLD_NO', no)]]; row = row if a in row else [a] + row; i, j = row.index(a), row.index(b)
            for c in row[i:j + 1]:
                if c in getattr(M, 'DROP', ()) or not S[c].get('ll') or c not in stops and junk(c, S[c]['name']) and c not in NAMES: continue
                put(c, place.get(c) or S[c]['ll'], c in (a, b) or c in getattr(M, 'GAPVIA', ()))
            continue
        D = route(r); q, back = seg(r, a, b); P = D['points']; at = lambda s: (P[3 * round(s / 100) + 1], P[3 * round(s / 100)]); m = importlib.import_module(f'routes.r{r}') if os.path.exists(f'{HERE}/r{r}.py') else None; v = vias(r); cs = [p['code'] for p in q]; allc = [p['code'] for p in sorted(D['passing'], key=lambda p: p['s'])]
        for p in q: p['code'] in getattr(M, 'DROP', ()) or put(p['code'], at(p['s']), p['code'] in v or p['code'] in (a, b))
        for k in lim:
            for u, w, *z in limits(r)[k]:
                if u not in allc or w not in allc: continue
                i, j = sorted((allc.index(u), allc.index(w))); c = [c for c in allc[i:j + 1] if c in cs]
                if len(c) > 1: lim[k].append((c[0], c[-1], *z))
        turn += [t for t in limits(r)['TURN'] if t in cs[1:-1]]; cover.append((r, cs[0], cs[-1]))
    for k, v in lim.items(): setattr(M, k, list(getattr(M, k, [])) + v)
    M.WAY, M.PLACE, M.VIA, M.TURN, M.COVER = way, {**place, **getattr(M, 'PLACE', {})}, via, turn, cover; M.BORROW = [(r, set(), [(a, b)]) for r, a, b in cover] + list(getattr(M, 'BORROW', [])); one = {p[0] for p in M.PARTS}
    if len(M.PARTS) == 1 and one != {'gap'}:
        r, a, b = M.PARTS[0]; q, back = seg(r, a, b); P = route(r)['points']; n = len(P) // 3; i, j = sorted((q[0]['s'], q[-1]['s'])); i, j = max(0, round(i / 100) - (M.TAIL if back else M.LEAD) // 100), min(n - 1, round(j / 100) + (M.LEAD if back else M.TAIL) // 100); pt = [(P[3 * k + 1], P[3 * k]) for k in range(i, j + 1)]; M.RAILS = pt[::-1] if back else pt
def land(M, L, ch, lab, sv):
    """land types of the pieces, laid on this line station by station"""
    for r, a, b in M.COVER:
        q, back = seg(r, a, b); x = [ch[p['code']] for p in q if p['code'] in ch]; y = [p['s'] for p in q if p['code'] in ch]; s = sv[(sv >= x[0] - (1e9 if a == M.WAY[0] else 0)) & (sv <= x[-1] + (1e9 if b == M.WAY[-1] else 0))]; import numpy as np
        t = np.interp(s, x, y); B = route(r)['biomes']; i0 = int(s[0] // 100)
        for k, u in enumerate(t): lab[i0 + k] = next((f['id'] for f in B if f['s0'] <= u <= f['s1']), B[-1]['id'])
def captions(M, L, ch, REVERSED):
    """(s, side, title, text, source) of every caption beside the pieces; what is written for the other direction only is left out and named"""
    out, seen, lost = [], set(), []; like = set(getattr(M, 'SAME', ()))
    for r, a, b in M.COVER:
        import numpy as np
        D = route(r); q, back = seg(r, a, b); x = [p['s'] for p in q if p['code'] in ch]; y = [ch[p['code']] for p in q if p['code'] in ch]; n = len(D['points']) // 3; tot = D['stops'][-1]['km']; lo, hi = sorted((x[0], x[-1]))
        if back: x, y = x[::-1], y[::-1]
        for f in json.load(open(f'{ROOT}/public/data/facts_{r}.json')):
            s = f['km'] / tot * (n - 1) * 100; e = 900
            if not lo - e <= s <= hi + e or f['title'] in seen or f['title'] in getattr(M, 'NOFACT', ()) or f['title'] in OWN and r not in like: continue
            u = REVERSED.get(f['title'], ()) if back else (); u = (u,) if isinstance(u, str) else u; tx = u[0] if u else f['text']
            if back and not u and re.search(r'\b(left(?! (?:for|on \d|Bombay|India|from|in))|right|ahead|you just passed|so far|(line|rails|train|we) (climbs?|drops?))\b', tx, re.I): lost.append(f['title'] + ': ' + tx); continue
            out.append((float(np.interp(s, x, y)), -f['side'] if back else f['side'], u[1] if len(u) > 1 else f['title'], tx, f['source'])); seen.add(f['title'])
    for t in lost: print('  caption left out, one way only:', t)
    return out
