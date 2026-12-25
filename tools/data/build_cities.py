"""Cities with population from Natural Earth (public domain) -> public/data/cities.json: [name, lat, lon, people]. Used by the route builder for towns beside the line.   python3 tools/data/build_cities.py"""
import json, os, unicodedata
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); DL = os.environ.get('KHIDKI_DL', '/tmp/dl')
o = []
for f in json.load(open(f'{DL}/ne/ne_10m_populated_places_simple.json'))['features']:
    p, g = f['properties'], f['geometry']['coordinates']
    if p['adm0name'] != 'India' or not p['pop_max'] or p['pop_max'] < 1000: continue
    if p['name'] == 'Amaravati': continue  # its 5.8 million is not a city at that point
    n = ''.join(c for c in unicodedata.normalize('NFD', p['name']) if not unicodedata.combining(c)); o.append([n, round(g[1], 4), round(g[0], 4), int(p['pop_max'])])
o.sort(key=lambda c: -c[3]); json.dump(o, open(f'{ROOT}/public/data/cities.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(o), o[:6], os.path.getsize(f'{ROOT}/public/data/cities.json'))
