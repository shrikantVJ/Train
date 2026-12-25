"""For a train that runs back over a researched route: its stations, places on the line, and land types, turned round."""
import gzip, json, os
def back(no, stops, more):
    """(PLACE, WAY, VIA, BIO) for the way back of train `no`; stops = codes where the new train halts, more = extra codes that hold the path"""
    r = json.loads(gzip.open(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'public', 'data', f'route_{no}.json.gz')).read()); p = r['points']; q = r['passing'][::-1]; keep = set(stops) | set(more); bio, L = [], (len(p) // 3 - 1) * 100
    for b in r['biomes'][::-1]:
        if b['id'] in ('urban', 'mumbai_urban') and bio or bio and bio[-1][2] == b['id']: continue
        n = min(q, key=lambda q: abs(q['s'] - b['s1'])); bio.append((n['code'], (n['s'] - b['s1']) / 1000, b['id']))
    at = lambda s: (p[3 * round(s / 100) + 1], p[3 * round(s / 100)])
    return {n['code']: at(n['s']) for n in q}, [n['code'] for n in q], [n['code'] for n in q if n['code'] in keep], [(q[0]['code'], -1, bio[0][2])] + bio[1:]
