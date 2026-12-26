"""Puts the Vande Bharat trainset, the WAP-5, the pantry car and the great bridges into the detailed routes: consist.json and geography.json in data/source/route<no>/, and the packed
public/data/route_<no>.json.gz. Run after detail.py has rebuilt one of these routes; safe to run twice.   python3 tools/data/patch_trainsets.py [no ...]
Trainset make-up (cab cars at both ends, pantograph cars 3, 6, 11, 14 or 15, 18): https://en.wikipedia.org/wiki/Vande_Bharat_(trainset)
Colours: 26401 is white and blue (outlookindia.com, first Kashmir trainset). The others are our estimate from the year the trainset came: third generation 20 car sets of 2024 and later saffron and grey, 2022 and 2023 sets white and blue."""
import glob, gzip, json, math, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SAFFRON = {'22436', '22439', '22226', '22435', '22440', '22225', '20633', '20634'}
VB_NOTE = ' Drawn as the real kind of trainset: a cab at each end, no separate engine. Which colours this rake wears is our estimate.'
def interior():
    p = json.load(open(f'{ROOT}/tools/pack.json')); return 'int_chair' if 'int_chair' in p and os.path.exists(f'{ROOT}/public/assets/int_chair.json') else 'int_ac3'
def trainset(co, no):
    c = [q for q in co['coaches'] if q['asset'] != 'wap7']; n = len(c); pan = (3, 6) if n <= 8 else (3, 6, 11, 14) if n <= 16 else (3, 6, 11, 15, 18); out = []
    for i, q in enumerate(c, 1):
        o = dict(label=q['label'], kind='loco' if i == 1 else 'chair', asset='vande_dtc' if i in (1, n) else 'vande_tc' if i in pan else 'vande_mc', real=('driving car' if i in (1, n) else 'pantograph car' if i in pan else 'saloon car') + (', executive class' if q['label'][0] == 'E' else ', chair car'), approx=True)
        if 1 < i < n: o['interior'] = interior()
        out.append(o)
    co['coaches'] = out; co['coachCount'] = n; co['livery'] = 'vandebharat_orange' if no in SAFFRON else 'vandebharat'
    co['source'] = re.sub(r'\s*The real train is one self-propelled unit[^.]*\.', '', co['source']).replace(VB_NOTE, '') + VB_NOTE
def swap(co, pick):
    for q in co['coaches']:
        a = pick(q)
        if a:
            q['asset'] = a
            if 'stand-in' in q.get('real', ''): q['real'] = q['real'].split(';')[0]
def have(a): return os.path.exists(f'{ROOT}/public/assets/{a}.json')
WAP5 = {'12002', '16345', '12015', '12009', '12001', '16346', '12016', '12010', '12049', '12050'}  # Wikipedia articles of these trains name the WAP-5 (12015 and 12009: WAP-5 or WAP-7)
def consist(co, no):
    if co['livery'].startswith('vandebharat') and have('vande_dtc'): trainset(co, no); return
    if no in WAP5 and have('wap5'):
        swap(co, lambda q: 'wap5' if q['kind'] == 'loco' else None)
        for q in co['coaches']:
            if q['kind'] == 'loco': q['label'] = 'WAP-5'
        co['source'] = re.sub(r'\s*[Aa] WAP-7 is drawn as stand-in\.?', '', co['source']).replace('all the way;', 'all the way.')
    if have('lhb_pantry'): swap(co, lambda q: 'lhb_pantry' if q['kind'] == 'pantry' and q['asset'].startswith('lhb_') else None)
    if no in ('12123', '12124'):
        co['livery'] = 'deccanqueen'; co['source'] = re.sub(r"\s*(The green livery here is the nearest one we have|Green livery: the nearest one we have)\.", ' Dark green with a cream and gold line, after the 2022 colours; the exact curves are approximate.', co['source'])
# ---------------------------------------------- great bridges: `great` picks the model in src/world/track/structures.ts, `height` is how deep the ground is cut, metres below the rails
def bridge(F, sub):
    return next((f for f in F if f['type'] == 'bridge' and sub in f['name'] and f['params'].get('great') != 'part'), None)
def great(no, D):
    F = D['features']
    if no in ('26401', '26402'):
        back = no == '26402'; b = bridge(F, 'Chenab')  # back: the way from Srinagar meets the arch first and the approach viaduct last
        if b:
            s0, s1 = b['s0'], b['s1']; a0 = s0 if back else s1 - 785; F[:] = [f for f in F if not (f.get('params', {}).get('great') == 'part' and f['name'].startswith('Chenab')) and not (f['type'] == 'river' and f['name'] == 'Chenab')]
            b['params'] = dict(kind='psc', great='chenab', spans=17, archM=467, archMid=a0 + 392.5, pierHeightM=359, height=52, viaduct=1, river='Chenab'); i = F.index(b)
            m = a0 + 392.5; F.insert(i + 1, dict(type='bridge', s0=m - 338, s1=m + 338, side=0, name='Chenab gorge', approx=True, params=dict(kind='psc', great='part', height=359, viaduct=1), source=b['source']))
            if not back: straighten(D, a0 + 392 - 330, a0 + 392 + 330)  # the way back is laid on the straightened points
        b = bridge(F, 'Anji')
        if b:
            F[:] = [f for f in F if not (f['type'] == 'river' and f['name'] == 'Anji Khad')]
            b['params'] = dict(kind='psc', great='anji', pylonAt=b['s0'] + 38 + 290, pylonM=193, cables=96, pierHeightM=186, height=14, viaduct=1, river='Anji Khad'); F[:] = [f for f in F if not (f.get('params', {}).get('great') == 'part' and f['name'].startswith('Anji'))]
            F.insert(F.index(b) + 1, dict(type='bridge', s0=b['s1'] - 420 if back else b['s0'], s1=b['s1'] if back else b['s0'] + 420, side=0, name='Anji gorge', approx=True, params=dict(kind='psc', great='part', height=186, viaduct=1), source=b['source']))
    if no in ('12841', '12842', '12839', '12840'):
        b = bridge(F, 'Godavari bridge')
        if b: b['params'] = {**{k: v for k, v in b['params'].items() if k not in ('node', 'note', 'spanM')}, 'kind': 'psc', 'great': 'godavari', 'greatSpanM': 97.55, 'spans': 28}
def straighten(D, a, b, ramp=300):
    """The real arch stands on a straight; the alignment from open data bends by some metres here. Points between a and b move onto their chord, fading out over `ramp`."""
    P, st = D['points'], D['step']
    if D.get('straightened'): return
    k = math.cos(math.radians(P[3 * round(a / st)])); q = lambda s: ((lambda i, f: (P[3 * i] * (1 - f) + P[3 * i + 3] * f, P[3 * i + 1] * (1 - f) + P[3 * i + 4] * f))(int(s // st), s / st - s // st)); A, B = q(a), q(b); L = b - a; mv = []
    for i in range(int((a - ramp) // st), int((b + ramp) // st) + 2):
        s = i * st; u = (s - a) / L; w = 1 if 0 <= u <= 1 else max(0, 1 - (a - s if u < 0 else s - b) / ramp); w = w * w * (3 - 2 * w); la, lo = A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u; dy, dx = (la - P[3 * i]) * 111195 * w, (lo - P[3 * i + 1]) * 111195 * k * w; mv.append(round(math.hypot(dx, dy), 1)); P[3 * i] = round(P[3 * i] + (la - P[3 * i]) * w, 6); P[3 * i + 1] = round(P[3 * i + 1] + (lo - P[3 * i + 1]) * w, 6)
    D['straightened'] = 1; print('  straightened, moved by (m):', mv)
def main():
    for p in sorted(glob.glob(f'{ROOT}/public/data/route_*.json.gz')):
        no = re.search(r'route_(\w+)\.json', p)[1]; src = f'{ROOT}/data/source/route{no}/consist.json'
        if sys.argv[1:] and no not in sys.argv[1:]: continue
        D = json.loads(gzip.open(p).read()); old = json.dumps(D, ensure_ascii=False); consist(D['consist'], no)
        if have('lm_great'): great(no, D)
        if json.dumps(D, ensure_ascii=False) == old: continue
        if os.path.exists(src):
            c = json.load(open(src)); consist(c, no); json.dump(c, open(src, 'w'), ensure_ascii=False, indent=1)
        tmp = p + '.tmp'
        with open(tmp, 'wb') as fh:
            with gzip.GzipFile('', 'wb', 9, fh, mtime=0) as g: g.write(json.dumps(D, ensure_ascii=False, separators=(',', ':')).encode())
        os.replace(tmp, p); print(no, D['consist']['livery'], ' '.join(f"{q['label']}:{q['asset']}" for q in D['consist']['coaches'])[:170])
if __name__ == '__main__': main()
