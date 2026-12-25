"""Hills, lakes, landmarks, tunnels, banks, cuttings, junctions and crossings. at = (station[, station, share][, compass, metres from the rails]) or (lat, lon)."""
W = 'https://en.wikipedia.org/wiki/'; GEN = 'place from general geography on the open station coordinates; size estimated'; TYP = 'typical spacing, not surveyed; may be a bridge or underpass today'
def P(t, name, at, L, src=GEN, ap=True, max=5000, **p): return dict(t=t, name=name, at=at, L=L, params=p, approx=ap, source=src, max=max)
def H(name, la, lo, L, h, r, rock, src=GEN + '; height and width estimated', max=11000, **p): return P('hill', name, (la, lo), L, src, True, max, height=h, radius=r, rock=rock, **p)
def M(name, at, node=None, L=60, src=GEN, ap=True, **p): return P('landmark', name, at, L, src, ap, **{**({'asset': 'lm_deccan' if node in DECCAN else 'lm_tamil', 'node': node} if node else {'note': 'no model used'}), **p})
def J(name, c, branches, L=600): return P('junction', name, (c,), L, 'general rail map knowledge', branches=branches)
def X(near, a, b, f): return P('levelcrossing', f'Village road crossing near {near}', (a, b, f), 10, TYP, gated=1, roadM=4, typical=1)
DECCAN = {'cement_plant', 'dam_wall', 'dargah_dome', 'dukes_nose_cliff', 'fort_hill', 'grain_silo', 'sugar_mill', 'temple_mh', 'thermal_plant', 'wind_turbine'}
PLACES = [
 # Mumbai, Central side
 M('Mumbai port and docks', ('SNRD', 'BY', .3, 'E', 900), None, 1500), M('Byculla station, 1892', ('BY', 'E', 30), None, 60, W + 'Byculla_railway_station'), M('Byculla zoo and gardens', (18.9790, 72.8365), None, 500), H('Sewri hill', 18.9990, 72.8580, 900, 40, 500, 'basalt'), H('Sion hill fort', 19.0470, 72.8680, 500, 55, 300, 'basalt'),
 H('Trombay hill', 19.0350, 72.9150, 5000, 290, 2200, 'basalt'), M('Mangroves of Vikhroli', ('VK', 'KJMG', .5, 'E', 1200), None, 2500), P('lake', 'Powai lake', (19.1270, 72.9050), 1500, areaHa=210),
 J('Kurla junction', 'CLA', 'harbour line, LTT'),
]
