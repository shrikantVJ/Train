"""Rivers and their bridges. at = (station, station, share of the way) or (lat, lon). Lengths without a page are estimates and say so."""
W = 'https://en.wikipedia.org/wiki/'; GEN = 'crossing between these stations from general geography; place and bridge size estimated'; NE = 'crossing from Natural Earth 10m river lines (public domain) and the rail alignment; bridge size estimated'
def R(name, at, L, span=18.3, pier=6, kind='girder', spans=None, dry=0, ap=True, src=GEN, **k): return dict(name=name, at=at, L=L, bridge=dict(kind=kind, pierHeightM=pier, river=name, spanM=span, spans=spans or max(1, round(L / span)), **({} if spans else {'spansEstimated': 1}), **k), dry=dry, approx=ap, source=src)
RIVERS = [
 R('Mithi river', ('SIN', 'CLA', .45), 60, 18.3, 4),
]
