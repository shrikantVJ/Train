#!/usr/bin/env python3
"""Builds the map screen's own assets into src/ui/map/assets.
  python3 dev/map.build.py [raster|vector]
Inputs (all open): basemap-data wheel: shadedrelief.jpg (Tom Patterson, public domain) and bmng.jpg (NASA Blue Marble, public domain);
three-globe earth-night.jpg and earth-topology.png (NASA, public domain); Natural Earth 10m GeoJSON (public domain, India point of view).
Rail lines and stations are not here: src/ui/map/net.ts reads them from public/data/india.bin.gz. Town glow is Natural Earth population splats: artistic, not measured."""
import json, math, sys, gzip, collections, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(os.path.dirname(__file__), '../src/ui/map/assets'); SRC = '/tmp/mapsrc'; NE = '/tmp/mapne'
L0, L1, B0, B1 = 48.0, 112.0, 1.0, 41.0
W = 3072
merc = lambda lat: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))
M0, M1 = float(merc(B0)), float(merc(B1)); H = int(round(W * (M1 - M0) / (L1 - L0) / 4) * 4)
unmerc = lambda m: np.degrees(2 * np.arctan(np.exp(np.radians(m))) - np.pi / 2)
load = lambda n: json.load(open(f'{NE}/{n}.geojson'))['features']

def polys(g):
    if g is None: return []
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
def lines(g):
    if g is None: return []
    return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []

def warp(path, w, h):
    """Equirectangular world picture -> mercator window, area-aware enough for upsampling."""
    im = Image.open(path).convert('RGB'); iw, ih = im.size; s = iw / 360
    box = (int((L0 + 180) * s) - 4, int((90 - B1) * s) - 4, int((L1 + 180) * s) + 4, int((90 - B0) * s) + 4); c = im.crop(box)
    k = max(1, round(w / c.size[0])); c = c.resize((c.size[0] * k, c.size[1] * k), Image.LANCZOS) if k > 1 else c
    a = np.asarray(c, np.float32); x = ((np.arange(w) + .5) / w * (L1 - L0) + L0 + 180) * s - box[0]; lat = unmerc(M1 - (np.arange(h) + .5) / h * (M1 - M0)); y = (90 - lat) * s - box[1]
    x = np.clip(x * k - .5, 0, a.shape[1] - 1.01); y = np.clip(y * k - .5, 0, a.shape[0] - 1.01); xi, yi = x.astype(int), y.astype(int); fx, fy = (x - xi)[None, :, None], (y - yi)[:, None, None]
    r0, r1 = a[yi], a[yi + 1]; return (r0[:, xi] * (1 - fx) + r0[:, xi + 1] * fx) * (1 - fy) + (r1[:, xi] * (1 - fx) + r1[:, xi + 1] * fx) * fy
def blur(a, r): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)
def fblur(a, r):
    """float gaussian by box passes"""
    n = max(1, int(r)); 
    for _ in range(3):
        for ax in (0, 1):
            p = np.pad(a, [(n + 1, n) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); c = np.cumsum(p, axis=ax, dtype=np.float64)
            a = ((np.take(c, range(2 * n + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * n - 1), ax)) / (2 * n + 1)).astype(np.float32)
    return a
def px(p, w, h): a = np.asarray(p, np.float64)[:, :2]; return list(zip((a[:, 0] - L0) / (L1 - L0) * w, (M1 - merc(np.clip(a[:, 1], -80, 80))) / (M1 - M0) * h))
def fill(rings_list, w, h):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for rings in rings_list:
        a = np.asarray(rings[0])
        if a[:, 0].max() < L0 or a[:, 0].min() > L1 or a[:, 1].max() < B0 - 1 or a[:, 1].min() > B1 + 1: continue
        d.polygon(px(rings[0], w, h), fill=255)
        for hole in rings[1:]: d.polygon(px(hole, w, h), fill=0)
    return im
def save(a, name, q=82, **k): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/{name}', quality=q, method=6, **k); print(name, a.shape, os.path.getsize(f'{OUT}/{name}'))

def raster():
    C = load('ne_10m_admin_0_countries_ind'); ind = [p for f in C if f['properties']['ADM0_A3'] == 'IND' or f['properties']['NAME'] == 'India' for p in polys(f['geometry'])]; allp = [p for f in C for p in polys(f['geometry'])]
    ss = 2; land = fill(allp, W * ss, H * ss)
    lakes = fill([p for f in load('ne_10m_lakes') for p in polys(f['geometry'])], W * ss, H * ss)
    la = np.asarray(land, np.float32) * (1 - np.asarray(lakes, np.float32) / 255)
    land = np.asarray(Image.fromarray(la.astype(np.uint8)).resize((W, H), Image.BOX), np.float32); india = np.asarray(fill(ind, W * ss, H * ss).resize((W, H), Image.BOX), np.float32)
    # near-field smooth edge in the top half of the code range, wide shelf falloff packed separately
    save(blur(land, 1.6), 'land.webp', 88); save(blur(india, 2.2), 'india.webp', 85)
    shelf = np.maximum(fblur(land, 10), fblur(land, 34) * 0.9); save(np.asarray(Image.fromarray(shelf.astype(np.uint8)).resize((W // 4, H // 4), Image.BOX), np.float32), 'shelf.webp', 88)
    r = warp(f'{SRC}/bm/x/mpl_toolkits/basemap_data/shadedrelief.jpg', W, H); lum = r @ np.array([.3, .59, .11], np.float32)
    m = land > 128; base = fblur(np.where(m, lum, 0), 16) / np.maximum(fblur(m.astype(np.float32), 16), .02); hs = np.where(m, lum - base, 0)
    # the plains are soft in the source: lift small slopes, hold the Himalaya back
    amp = np.sqrt(fblur(hs * hs, 40)) + 2.2; hs = hs / amp ** .55 * 3.4; save(128 + hs * 5.2 * .9, 'relief.webp', 84)
    t = warp(f'{SRC}/tg/package/example/img/earth-topology.png', W // 6, H // 6)[..., 0]; save(fblur(t, 1), 'height.webp', 92)
    b = warp(f'{SRC}/bm/x/mpl_toolkits/basemap_data/bmng.jpg', W // 2, H // 2); save(b, 'cover.webp', 80)
    n = warp(f'{SRC}/tg/package/example/img/earth-night.jpg', W // 2, H // 2); warm = np.clip(n[..., 0] - n[..., 2] * .42 - 4, 0, 255) * 1.9
    g = np.zeros((H // 2, W // 2), np.float32); hh, ww = g.shape
    for f in load('ne_10m_populated_places_simple'):
        p = f['properties']; lo, la_ = p['longitude'], p['latitude']
        if not (L0 < lo < L1 and B0 < la_ < B1): continue
        x, y = px([(lo, la_)], ww, hh)[0]; pop = max(p['pop_max'], 8000); a = 60 + 34 * math.log10(pop / 8000); s = .75 + .55 * max(0, math.log10(pop / 60000)) * 1.5; R = int(s * 5) + 2
        yy, xx = np.mgrid[max(0, int(y) - R):min(hh, int(y) + R + 1), max(0, int(x) - R):min(ww, int(x) + R + 1)]; d2 = (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2
        g[yy, xx] = np.maximum(g[yy, xx], a * (.75 * np.exp(-d2 / (2 * s * s * .45)) + .25 * np.exp(-np.sqrt(d2) / (s * 1.3))))
    save(np.maximum(warm, g * .9) + .25 * np.minimum(warm, g), 'lights.webp', 86)

def dp(p, tol):
    """Douglas-Peucker on an Nx2 array, tolerance in degrees."""
    p = np.asarray(p, np.float64)[:, :2]; n = len(p)
    if n < 3: return p
    keep = np.zeros(n, bool); keep[0] = keep[-1] = True; st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; q = p[a + 1:b] - p[a]; L = np.hypot(*d); e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-9 else np.hypot(q[:, 0], q[:, 1]); i = int(e.argmax())
        if e[i] > tol: keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return p[keep]
def enc(p):
    q = np.round(np.asarray(p) * 1e4).astype(int); q = q[np.r_[True, np.any(np.diff(q, axis=0) != 0, axis=1)]]; return None if len(q) < 2 else np.vstack([q[:1], np.diff(q, axis=0)]).ravel().tolist()
inbox = lambda a, x0=L0, x1=L1, y0=B0, y1=B1: not (a[:, 0].max() < x0 or a[:, 0].min() > x1 or a[:, 1].max() < y0 or a[:, 1].min() > y1)
def pack(ls, tol, minspan=0.0):
    o = []
    for l in ls:
        a = np.asarray([c[:2] for c in l], np.float64)
        if len(a) < 2 or not inbox(a) or max(np.ptp(a[:, 0]), np.ptp(a[:, 1])) < minspan: continue
        e = enc(dp(a, tol)); 
        if e: o.append(e)
    return o

def vector():
    C = load('ne_10m_admin_0_countries_ind'); isind = lambda f: f['properties']['ADM0_A3'] == 'IND' or f['properties']['NAME'] == 'India'
    # classify every ring edge on a mask: coast, India's land border, or another border. The India ring always wins over a neighbour's copy.
    w, h = W // 2, H // 2; grow = lambda im, k: np.asarray(im.filter(ImageFilter.MaxFilter(k)))
    mi = grow(fill([p for f in C if isind(f) for p in polys(f['geometry'])], w, h), 7); mo = grow(fill([p for f in C if not isind(f) for p in polys(f['geometry'])], w, h), 5)
    cnt = collections.Counter(); rings = []
    for f in C:
        for p in polys(f['geometry']):
            for r in p:
                a = np.asarray(r)[:, :2]
                if not inbox(a): continue
                k = [tuple(v) for v in np.round(a, 4)]; rings.append((isind(f), a, k))
                for u, v in zip(k, k[1:]): cnt[(min(u, v), max(u, v))] += 1
    out = {'coast': [], 'border': [], 'india': []}
    at = lambda m, x, y: (lambda q: m[min(h - 1, max(0, int(q[1]))), min(w - 1, max(0, int(q[0])))] > 127)(px([(x, y)], w, h)[0]) if L0 < x < L1 and B0 < y < B1 else False
    for isI, a, k in rings:
        run, kind = [a[0]], None
        def flush(run, kind):
            if kind and len(run) > 1: out[kind].append(run)
        for i, (u, v) in enumerate(zip(k, k[1:])):
            x, y = (u[0] + v[0]) / 2, (u[1] + v[1]) / 2; shared = cnt[(min(u, v), max(u, v))] > 1
            if isI: t = 'india' if shared or at(mo, x, y) else 'coast'
            else: t = None if (at(mi, x, y) and (shared or at(mo, x, y))) and at(mi, x, y) else 'border' if shared else 'coast'
            if t != kind: flush(run, kind); run = [a[i]]; kind = t
            run.append(a[i + 1])
        flush(run, kind)
    key = lambda r: tuple(sorted([tuple(np.round(r[0], 3)), tuple(np.round(r[-1], 3))])) + (len(r),); seen = set(); b2 = []
    for r in out['border']:
        if key(r) not in seen: seen.add(key(r)); b2.append(r)
    A = [l for f in load('ne_10m_admin_1_states_provinces_lines') if f['properties']['ADM0_NAME'] == 'India' for l in lines(f['geometry'])]
    R = [(f['properties'], l) for f in load('ne_10m_rivers_lake_centerlines') for l in lines(f['geometry'])]
    P = [f['properties'] for f in load('ne_10m_populated_places_simple')]; P = [p for p in P if L0 < p['longitude'] < L1 and B0 < p['latitude'] < B1 and (p['adm0name'] == 'India' or p['scalerank'] <= 3 or p['adm0cap'])]
    P.sort(key=lambda p: (p['adm0name'] != 'India', -p['pop_max']))
    d = dict(v=1, coast=pack(out['coast'], .006, .05), border=pack(b2, .015), india=pack(out['india'], .006), states=pack(A, .008), rivers=pack([l for p, l in R if p['scalerank'] <= 9], .012, .15), cities=[[p['name'], round(p['longitude'], 3), round(p['latitude'], 3), int(p['pop_max']), int(p['adm0name'] == 'India'), int(p['scalerank'])] for p in P])
    print({k: len(v) for k, v in d.items() if hasattr(v, '__len__')})
    b = gzip.compress(json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode(), 9, mtime=0); open(f'{OUT}/map.bin', 'wb').write(b); print('map.bin', len(b))

what = sys.argv[1] if len(sys.argv) > 1 else 'all'
if what in ('all', 'vector'): vector()
if what in ('all', 'raster'): raster()
