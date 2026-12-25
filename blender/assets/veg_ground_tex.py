"""Leaf atlas for veg_ground: painted procedurally (original). Output blender/assets/veg_ground_src/leaf.png + leaf_n.png (2048).
CELLS maps a name to its (x, y, w, h) in atlas pixels, top-left origin. Strips are opaque; the rest are alpha cut-outs growing from bottom centre."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 2048; SS = 2; SRC = '/home/user/work/khidki/blender/assets/veg_ground_src'
STRIPS = ['paddy', 'paddy_gold', 'cane', 'cane_dry', 'jowar', 'straw', 'grass_dry', 'grass_green', 'reed', 'agave', 'cane_stem', 'stem_green', 'wheat', 'twig', 'stem_straw', 'stem_red']
CELLS = {n: (i * 128, 0, 128, 1024) for i, n in enumerate(STRIPS)}
CELLS.update({n: (i * 256, 1024, 256, 512) for i, n in enumerate(['tuft_dry', 'tuft_dry2', 'tuft_green', 'tuft_paddy', 'tur', 'tur_fl', 'cane_plume', 'thorn'])})
CELLS.update({n: (i * 256, 1536, 256, 256) for i, n in enumerate(['cotton_leaf', 'lotus_leaf', 'mustard_fl', 'marigold_leaf', 'lantana', 'parthenium'])})
CELLS.update(calotropis=(1536, 1536, 128, 256), mustard_leaf=(1664, 1536, 128, 256), pan_green=(1792, 1536, 128, 256), pan_gold=(1920, 1536, 128, 256),
  wheat_ear=(0, 1792, 64, 256), jowar_head=(64, 1792, 128, 256), boll=(192, 1792, 128, 128), cotton_fl=(192, 1920, 128, 128), marigold_o=(320, 1792, 128, 128), marigold_y=(320, 1920, 128, 128),
  petal=(448, 1792, 128, 256), reed_plume=(576, 1792, 128, 256), lotus_pod=(704, 1792, 128, 128), pods=(704, 1920, 128, 128), dry_leaf=(832, 1792, 128, 256), broad=(960, 1792, 128, 256),
  seedhead=(1088, 1792, 128, 256), zizi=(1216, 1792, 256, 256), calo_fl=(1472, 1792, 128, 128), stamen=(1472, 1920, 128, 128), tuft_paddy_gold=(1600, 1792, 192, 256), tuft_wheat=(1792, 1792, 192, 256))
R = random.Random(7); NR = np.random.default_rng(7)
def hx(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def jit(c, v=10, hue=5): c = hx(c) if isinstance(c, str) else np.array(c, float); return tuple(int(np.clip(x + k, 0, 255)) for x, k in zip(c, R.gauss(0, v) + np.array([R.gauss(0, hue) for _ in range(3)])))
def mix(a, b, t): a = hx(a) if isinstance(a, str) else np.array(a, float); b = hx(b) if isinstance(b, str) else np.array(b, float); return a + (b - a) * t
def noise(h, w, sy, sx, oct=3):
    out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct):
        gy, gx = max(2, int(h / sy * 2 ** o)), max(2, int(w / sx * 2 ** o)); g = NR.random((gy + 1, gx + 1)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)); tot += amp; amp *= .55
    return out / tot

A = np.zeros((S * SS, S * SS, 4), np.float32); H = np.full((S * SS, S * SS), .5, np.float32)   # colour and height

def strip(name, stops, rib=None, ribw=.05, veins=9, vein_amt=.08, streak=.16, dry=None, dry_amt=.0, edge=None, spots=0, bands=None, round_=0., fold=.10):
    x, y, w, h = [v * SS for v in CELLS[name]]; v = np.linspace(1, 0, h)[:, None]; u = np.linspace(-1, 1, w)[None, :]
    st = sorted(stops); c = np.stack([np.interp(v[:, 0], [s[0] for s in st], [hx(s[1])[k] for s in st]) for k in range(3)], -1)[:, None, :].repeat(w, 1)
    c *= (1 + (noise(h, w, 260, 7, 3) - .5) * 2 * streak)[..., None]; c *= (1 + (noise(h, w, 90, 40, 3) - .5) * .28)[..., None]
    c *= (1 + vein_amt * np.cos(u * math.pi * veins))[..., None]; c *= (1 - fold * np.sign(u) * (np.abs(u) > .02))[..., None]
    ht = .5 + .12 * np.cos(u * math.pi * veins) * np.ones((h, 1)) + .15 * (noise(h, w, 200, 8) - .5)
    if dry:
        n = noise(h, w, 120, 30, 4); m = np.clip((n + .55 * np.abs(u) ** 3 + .75 * np.clip(v - .55, 0, 1) - 1.12 + dry_amt) * 7, 0, 1)[..., None]; c = c * (1 - m) + hx(dry) * (1 + (noise(h, w, 60, 8)[..., None] - .5) * .5) * m
    if edge: m = np.clip((np.abs(u) - .86) * 14, 0, 1)[..., None]; c = c * (1 - m * .8) + hx(edge) * m * .8
    if rib: m = np.exp(-(u / (ribw * (1.15 - .75 * v))) ** 2)[..., None]; c = c * (1 - m * .85) + hx(rib) * m * .85; ht -= .3 * m[..., 0]
    for _ in range(spots): cy, cx, r = R.random() * h, R.random() * w, R.uniform(3, 11) * SS / 2; Y, X = np.ogrid[:h, :w]; m = np.exp(-(((Y - cy) / 1.8) ** 2 + (X - cx) ** 2) / r ** 2)[..., None] * .55; c = c * (1 - m) + hx('#6b5434') * m
    if bands:
        n, col, pale = bands
        for i in range(n):
            t = (i + .5) / n; m = np.exp(-((v - t) / .0045) ** 2)[..., None]; c = c * (1 - m * .8) + hx(col) * m * .8; m = np.exp(-((v - t + .013) / .009) ** 2)[..., None]; c = c * (1 - m * .6) + hx(pale) * m * .6; ht += .4 * np.exp(-((v - t) / .007) ** 2)
    if round_: c *= (1 - round_ * (u ** 2))[..., None]
    A[y:y + h, x:x + w, :3] = np.clip(c, 0, 255); A[y:y + h, x:x + w, 3] = 255; H[y:y + h, x:x + w] = ht

strip('paddy', [(0, '#a49a58'), (.18, '#7f9443'), (.6, '#7d9a3f'), (1, '#97a552')], rib='#aebb6c', ribw=.06, dry='#b9a05c', dry_amt=.02)
strip('paddy_gold', [(0, '#a38c4c'), (.4, '#b59f50'), (1, '#c9aa5b')], rib='#d3bd7a', dry='#a98548', dry_amt=.05)
strip('cane', [(0, '#93a35c'), (.3, '#728f45'), (.75, '#6f8e44'), (1, '#a3a262')], rib='#dfe2bb', ribw=.1, veins=13, dry='#b79b67', dry_amt=.08, edge='#a0ad70')
strip('cane_dry', [(0, '#a58c61'), (.5, '#b89f70'), (1, '#a68a5c')], rib='#d3c094', ribw=.09, streak=.3, spots=24)
strip('jowar', [(0, '#93a05a'), (.3, '#76904a'), (.7, '#7e9550'), (1, '#b1a467')], rib='#e2e2bf', ribw=.1, veins=11, dry='#b89a63', dry_amt=.1, spots=18)
strip('straw', [(0, '#a58d5e'), (.5, '#c3ab76'), (1, '#b59a63')], rib='#d9c592', streak=.28, spots=10)
strip('grass_dry', [(0, '#8e7a4d'), (.3, '#b89e66'), (1, '#cfb67f')], rib='#d8c18c', streak=.25)
strip('grass_green', [(0, '#a09a5b'), (.2, '#748c40'), (.7, '#73903c'), (1, '#a3a357')], rib='#a5b56a', dry='#b8a062', dry_amt=.08)
strip('reed', [(0, '#97a067'), (.4, '#74894c'), (1, '#a09b61')], rib='#b8c08a', dry='#b59d68', dry_amt=.12)
strip('agave', [(0, '#a7b092'), (.25, '#8a9c82'), (.85, '#84977e'), (.965, '#8b8b66'), (.985, '#4a3322'), (1, '#35241a')], veins=5, vein_amt=.03, streak=.08, edge='#6d5a3b', spots=16, fold=.03)
strip('cane_stem', [(0, '#7c6a4d'), (.3, '#9a8f5c'), (.65, '#8d9156'), (1, '#8ea05a')], bands=(9, '#4e3a2b', '#d9d6b8'), round_=.35, fold=0, streak=.1)
strip('stem_green', [(0, '#8b8a52'), (.5, '#849852'), (1, '#90a258')], bands=(6, '#6a6b3a', '#b7bd88'), round_=.3, fold=0)
strip('wheat', [(0, '#a29e5c'), (.2, '#83994a'), (.7, '#8b9d4d'), (1, '#b4aa62')], rib='#aeb86f', dry='#c2aa68', dry_amt=.06)
strip('twig', [(0, '#6d5c4a'), (.5, '#7d6a54'), (1, '#8d7a5e')], streak=.35, veins=3, round_=.3, fold=0, spots=30)
strip('stem_straw', [(0, '#a08c5e'), (.5, '#bfa973'), (1, '#c9b47e')], bands=(4, '#8d7548', '#dccb9c'), round_=.3, fold=0)
strip('stem_red', [(0, '#6f5a43'), (.5, '#84624a'), (1, '#8a7a4c')], round_=.3, fold=0, streak=.25)

# ---- cut-outs: painter over PIL, one layer per cell -------------------------------------------------
class Cell:
    def __init__(s, name): s.n = name; s.x, s.y, s.w, s.h = [v * SS for v in CELLS[name]]; s.im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.k = SS
    def P(s, p): return (p[0] * s.k, s.h - p[1] * s.k)                                   # y up from the bottom, atlas px
    def poly(s, pts, c): s.d.polygon([s.P(p) for p in pts], fill=(*[int(v) for v in c], 255))
    def line(s, pts, c, w): s.d.line([s.P(p) for p in pts], fill=(*[int(v) for v in c], 255), width=max(1, int(round(w * s.k))), joint='curve')
    def dot(s, p, r, c): x, y = s.P(p); r *= s.k; s.d.ellipse((x - r, y - r, x + r, y + r), fill=(*[int(v) for v in c], 255))
    def leaf(s, base, ang, L, W, col, shape='ovate', rib=None, veins=5, shade=.16, curl=0., teeth=0):
        """ang degrees from up, clockwise. Two shaded halves, midrib and side veins."""
        f = {'ovate': lambda t: math.sin(math.pi * t ** .72) ** .9, 'lance': lambda t: math.sin(math.pi * t ** .6) ** 1.1, 'obovate': lambda t: math.sin(math.pi * t ** 1.35) ** .8, 'ellip': lambda t: math.sin(math.pi * t) ** .75, 'grass': lambda t: min(1, .55 + 3 * t) * (1 - t ** 2.2)}[shape]
        n = 14; a = math.radians(ang); cx, cy = base; mid = []; le = []; ri = []
        for i in range(n + 1):
            t = i / n; aa = a + math.radians(curl) * t; nx, ny = math.cos(aa), -math.sin(aa); w = W / 2 * f(t) * (1 + teeth * (i % 2)); mid.append((cx, cy)); le.append((cx - nx * w, cy - ny * w)); ri.append((cx + nx * w, cy + ny * w)); cx += math.sin(aa) * L / n; cy += math.cos(aa) * L / n
        c = np.array(col, float); s.poly(le + mid[::-1], np.clip(c * (1 + shade), 0, 255)); s.poly(ri + mid[::-1], np.clip(c * (1 - shade), 0, 255)); rc = rib if rib is not None else np.clip(c * 1.3 + 12, 0, 255)
        if W > 7:
            for k in range(1, veins + 1):
                i = int(k / (veins + 1) * n); j = min(n, i + 3); vc = np.clip(c * 1.13 + 6, 0, 255)
                for sd in (le, ri): q = sd[j]; s.line([mid[i], (mid[i][0] + (q[0] - mid[i][0]) * .85, mid[i][1] + (q[1] - mid[i][1]) * .85)], vc, max(.5, W * .02))
        if W > 3: s.line(mid[:-1], rc, max(.5, W * .05))
        return mid[-1]
    def done(s, tex=.16):
        a = np.asarray(s.im).astype(np.float32).copy(); a[..., :3] *= (1 + (noise(s.h, s.w, 26, 18, 3) - .5) * 2 * tex)[..., None]; a[..., :3] = np.clip(a[..., :3], 0, 255)
        A[s.y:s.y + s.h, s.x:s.x + s.w] = a; g = a[..., :3].mean(-1) / 255; H[s.y:s.y + s.h, s.x:s.x + s.w] = .5 + (g - .5) * .8

def tuft(name, n, cols, wid=(5, 9), lmin=.55, spread=30, curl=40, heads=None, hn=0, basew=.2):
    c = Cell(name); W, Hh = CELLS[name][2:]
    for i in range(n):
        q = i / n; L = Hh * R.uniform(lmin, .97) * (.8 + .2 * q); an = R.gauss(0, spread * .5); cu = R.gauss(0, 1) * curl * .5 + an * .7; x = W / 2 + R.gauss(0, W * basew * .35); L *= math.cos(math.radians(an)); k = .62 + .45 * q
        reach = x + math.sin(math.radians(an + cu * .5)) * L
        if reach < 8 or reach > W - 8: an *= .35; cu *= .4
        c.leaf((x, -4), an, L, R.uniform(*wid), np.array(jit(R.choice(cols), 9)) * k, 'grass', curl=cu, shade=.1)
    for _ in range(hn): x = W / 2 + R.gauss(0, W * .12); an = R.gauss(0, 9); L = Hh * R.uniform(.72, .86); e = (x + math.sin(math.radians(an)) * L, math.cos(math.radians(an)) * L); c.line([(x, 0), e], jit('#b79d69'), 1.8); heads(c, e, an)
    c.done()
def head_dry(c, e, an):
    for k in range(16): t = k / 15; p = (e[0] + math.sin(math.radians(an)) * t * 62, e[1] + math.cos(math.radians(an)) * t * 62); c.leaf(p, an + (28 if k % 2 else -28), 17 * (1.1 - t * .6), 4.2, jit('#a98858', 14), 'lance')
tuft('tuft_dry', 40, ['#c4aa70', '#b4985e', '#d0b983', '#a98f5a'], heads=head_dry, hn=5); tuft('tuft_dry2', 46, ['#bda269', '#a88d58', '#c9b079', '#96894f'], spread=44, curl=80, lmin=.4)
tuft('tuft_green', 44, ['#71893d', '#7f9646', '#65803a', '#a09a55', '#8a9a4c'], spread=34, curl=60); tuft('tuft_paddy', 40, ['#7c983f', '#87a146', '#6f8c3b', '#9aa14f'], wid=(6, 10), spread=20, curl=44)
tuft('tuft_paddy_gold', 34, ['#bda352', '#a9964b', '#c9ae60', '#97924a'], wid=(5, 8), spread=24, curl=50); tuft('tuft_wheat', 34, ['#8b9f4c', '#7d9446', '#a0a655', '#b8ac65'], wid=(4, 7), spread=18, curl=36)

def spray(name, flowers, leafcol, leaflet=(46, 17), n=17, stemc='#7d7348', fl=None):
    c = Cell(name); W, Hh = CELLS[name][2:]; x0 = W / 2; pts = [(x0 + 10 * math.sin(t * 5), t * Hh * .93) for t in np.linspace(0, 1, 12)]; c.line(pts, hx(stemc), 4)
    for i in range(n):
        t = .05 + .9 * i / n; p = pts[min(11, int(t * 11.5))]; p = (p[0], t * Hh * .93); sd = 1 if i % 2 else -1; a = sd * R.uniform(48, 78) * (1 - .35 * t); L = R.uniform(24, 46) * (1.1 - .45 * t); q = (p[0] + math.sin(math.radians(a)) * L, p[1] + math.cos(math.radians(a)) * L); c.line([p, q], hx(stemc), 1.8)
        for da, m in ((-50, .88), (50, .88), (0, 1.1)):                                                    # trifoliate leaf
            l = leaflet[0] * R.uniform(.85, 1.15) * m * (1.08 - .3 * t); c.leaf(q, a + da + R.gauss(0, 9), l, leaflet[1] * R.uniform(.85, 1.15), np.array(jit(R.choice(leafcol), 8)) * R.uniform(.8, 1.08), 'lance', veins=6)
        if flowers and t > .42 and fl: fl(c, (p[0] + sd * R.uniform(8, 34), p[1] + R.uniform(4, 24)))
    c.done()
def tur_flower(c, p):
    for _ in range(R.randint(2, 4)): q = (p[0] + R.gauss(0, 9), p[1] + R.gauss(0, 10)); a = R.uniform(-70, 70); c.leaf(q, a, 17, 13, jit('#e0b02c', 9), 'obovate', veins=2); c.leaf(q, a + 45, 12, 9, jit('#d08c26', 10), 'obovate', veins=0)
    if R.random() < .5: c.leaf(p, R.uniform(120, 220), 34, 7.5, jit('#8d8a4e'), 'ellip', rib=hx('#6e5b3a'))
TL = ['#7b8b55', '#6c7f4b', '#889660', '#939660']; spray('tur', False, TL); spray('tur_fl', True, TL, fl=tur_flower, n=15)

c = Cell('cane_plume')                                                                                         # silky arrow, hairs hang to one side
for i in range(420):
    t = R.random(); y = 40 + 440 * t; L = R.uniform(.55, 1) * 92 * max(0, math.sin(math.pi * min(1, .12 + t * .92))) ** .8 + 12; sd = 1 if i % 2 else -1; p = (128 + 6 * math.sin(t * 3), y); a = math.radians(R.uniform(28, 62)); q = [(p[0] + sd * math.sin(a) * L * k * .8, p[1] + math.cos(a) * L * k - 26 * k * k) for k in np.linspace(0, 1, 6)]; q = [(min(250, max(6, u)), min(506, v)) for u, v in q]; c.line(q, jit('#cfc0a6', 10), 2.2)
    for k in range(2, 6): c.dot(q[k], R.uniform(1.2, 2.8), jit(R.choice(['#e0d5c2', '#cdbfa8', '#d6c9b4']), 10))
c.line([(128, 0), (130, 470)], hx('#a8a06c'), 3.4); c.done(.1)
def bare(c, p, a, L, w, dep):
    if dep == 0 or L < 12: return
    q = (p[0] + math.sin(math.radians(a)) * L, p[1] + math.cos(math.radians(a)) * L); W, Hh = CELLS[c.n][2:]
    if not (6 < q[0] < W - 6 and q[1] < Hh - 6): return
    c.line([p, q], jit('#86745c', 9), w)
    for k in range(3): t = R.random(); b = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); s = a + R.choice((-65, 65)); c.line([b, (b[0] + math.sin(math.radians(s)) * 9, b[1] + math.cos(math.radians(s)) * 9)], hx('#a08c6c'), 1.1)
    if dep < 4 and R.random() < .55:
        for _ in range(3): c.leaf((p[0] + (q[0] - p[0]) * R.random(), p[1] + (q[1] - p[1]) * R.random()), a + R.choice((-1, 1)) * R.uniform(30, 90), R.uniform(12, 19), R.uniform(7, 11), jit(R.choice(['#87895a', '#9a8c58', '#7c8053']), 9), 'ellip', veins=2)
    for s in (-1, 1): bare(c, q, a + s * R.uniform(14, 42) - a * .12, L * R.uniform(.68, .9), max(1.3, w * .72), dep - 1)
    if R.random() < .55: bare(c, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), a + R.choice((-1, 1)) * R.uniform(35, 65), L * .7, max(1.3, w * .6), dep - 1)
c = Cell('thorn'); bare(c, (128, 0), 0, 105, 7, 7); c.done()

c = Cell('cotton_leaf')                                                                                        # palmate, 5 lobes, reddening
for a, L in ((-108, 62), (108, 62), (-58, 104), (58, 104), (0, 132)): c.leaf((128, 92), a, L, L * .72, jit(['#7a8a4c', '#84894c', '#7f7f48'][abs(a) % 3], 5), 'ovate', veins=5, shade=.07)
c.poly([(128 + 30 * math.sin(k), 92 + 30 * math.cos(k)) for k in np.linspace(0, 6.28, 18)], hx('#7c884a'))
for a, L in ((-108, 50), (108, 50), (-58, 92), (58, 92), (0, 122)): c.line([(128, 92), (128 + math.sin(math.radians(a)) * L, 92 + math.cos(math.radians(a)) * L)], hx('#b3aa72'), 2.6)
c.line([(128, 0), (128, 92)], hx('#8f6b4c'), 5); 
for _ in range(9): c.dot((128 + R.gauss(0, 45), 115 + R.gauss(0, 38)), R.uniform(3, 8), hx('#86604a')) if False else None
c.done(.3)
c = Cell('lotus_leaf')
for r, k in ((124, .86), (119, 1), (60, 1.05)): c.dot((128, 128), r, np.clip(hx('#7f9a6a') * k, 0, 255))
for i in range(20): a = i / 20 * 6.283; c.line([(128, 128), (128 + math.cos(a) * 116, 128 + math.sin(a) * 116)], hx('#a9ba90'), 2.2); [c.line([(128 + math.cos(a) * 70, 128 + math.sin(a) * 70), (128 + math.cos(a + d) * 117, 128 + math.sin(a + d) * 117)], hx('#9bae82'), 1.4) for d in (-.12, .12)]
c.dot((128, 128), 9, hx('#c3cba4')); c.done(.18)
c = Cell('mustard_fl')
for i in range(30): 
    a = R.uniform(-62, 62); L = R.uniform(120, 205) * (1 - abs(a) / 160); q = (128 + math.sin(math.radians(a)) * L * .8, 12 + math.cos(math.radians(a)) * L); c.line([(128, 0), (128 + (q[0] - 128) * .45, q[1] * .6), q], jit('#8a9a4e'), 2.4)
    r = R.uniform(9, 13)
    for k in range(4): c.leaf(q, k * 90 + R.uniform(0, 60), r * 1.35, r * 1.15, jit('#e6c62e', 8), 'obovate', veins=0)
    c.dot(q, 3, hx('#a8a030'))
c.done(.08)
c = Cell('marigold_leaf'); c.line([(128, 0), (128, 215)], hx('#6d7a42'), 5)                                     # pinnate, toothed
for i in range(9):
    y = 14 + i * 23
    for sd in (-1, 1):
        a = sd * (62 - i * 3); L = 100 - i * 6; q = (128 + math.sin(math.radians(a)) * L * .5, y + math.cos(math.radians(a)) * L * .5); c.line([(128, y), (128 + math.sin(math.radians(a)) * L * .9, y + math.cos(math.radians(a)) * L * .9)], hx('#6d8046'), 2)
        for k in range(5): t = .25 + k * .16; b = (128 + math.sin(math.radians(a)) * L * t, y + math.cos(math.radians(a)) * L * t); [c.leaf(b, a + s * 42, 25, 9, jit('#5f7a3b', 9), 'lance', veins=2) for s in (-1, 1)]
c.done()
c = Cell('lantana')
def bush_leaf(c, n, cols, size, base=(128, 0), rad=112, shape='ovate', teeth=.1):
    L = []
    for _ in range(n): a = R.uniform(-80, 80); r = rad * R.random() ** .55; L.append((r, a))
    for r, a in sorted(L, key=lambda v: -v[0]):
        p = (128 + math.sin(math.radians(a)) * r, 20 + math.cos(math.radians(a)) * r * 1.55); p = (min(214, max(42, p[0])), min(206, p[1])); c.line([base, ((base[0] + p[0]) / 2, p[1] * .6), p], hx('#776a49'), 1.8); s = size * R.uniform(.75, 1.2)
        for da in (-70, 70, 5): c.leaf(p, a * .6 + da + R.gauss(0, 15), s, s * .62, np.array(jit(R.choice(cols), 9)) * R.uniform(.72, 1.08), shape, teeth=teeth)
bush_leaf(c, 30, ['#6e7d43', '#7c8649', '#617440', '#8c8b50'], 40)
for _ in range(4):
    p = (R.uniform(45, 212), R.uniform(95, 236)); 
    for k in range(22): a, r = R.random() * 6.28, 10 * R.random() ** .5; c.dot((p[0] + math.cos(a) * r, p[1] + math.sin(a) * r), 2.8, jit('#d98a4a' if r > 6 else '#dcb44c', 10))
c.done()
c = Cell('parthenium')
for i in range(34):
    a = R.gauss(0, 34); L = R.uniform(110, 225); q = [(128 + math.sin(math.radians(a)) * L * k, math.cos(math.radians(a)) * L * k) for k in np.linspace(0, 1, 5)]; q = [(min(246, max(10, u)), v) for u, v in q]; c.line(q, jit('#8b9660'), 1.8)
    for k in range(1, 4): [c.leaf(q[k], a + s * R.uniform(35, 75), R.uniform(20, 38) * (1.2 - k * .2), 8, jit('#80905a', 9), 'lance', veins=2) for s in (-1, 1)]
    if i > 8:
        for _ in range(3): c.dot((q[-1][0] + R.gauss(0, 7), q[-1][1] + R.gauss(0, 7)), R.uniform(2.6, 4), jit('#dcdac8', 6))
c.done()
c = Cell('calotropis'); c.leaf((64, 0), 0, 252, 122, hx('#8f9d80'), 'ellip', rib=hx('#cdd2b6'), veins=7, shade=.06); c.done(.2)
c = Cell('mustard_leaf'); [c.leaf((64, 20 + 34 * i), s * 72, 44, 28, jit('#758a4a', 6), 'ovate') for i in range(4) for s in (-1, 1)]; c.leaf((64, 80), 0, 172, 104, hx('#7b8f4e'), 'ellip', rib=hx('#c3cba0'), veins=6); c.line([(64, 0), (64, 110)], hx('#b3bd8b'), 4); c.done(.24)
def panicle(name, cols, stem):
    c = Cell(name)
    for i in range(13):
        t = i / 12; x = 64 + (i % 2 * 2 - 1) * R.uniform(0, 4); y = 24 + 190 * t; sd = (i % 2 * 2 - 1); a = sd * R.uniform(8, 30) * (1.15 - t); L = R.uniform(60, 96) * (1.05 - .5 * t); q = [(x + math.sin(math.radians(a)) * L * k, y + math.cos(math.radians(a)) * L * k) for k in np.linspace(0, 1, 9)]; q = [(min(119, max(9, u)), min(249, v)) for u, v in q]; c.line(q, stem, 1.4)
        for k in range(1, 9): [c.leaf(q[k], a + s * 24, 13, 6.4, jit(R.choice(cols), 10), 'ellip', veins=0) for s in (-1, 1)]
    c.line([(64, 0), (64, 210)], stem, 2.6); c.done(.12)
panicle('pan_green', ['#a9ab5c', '#9aa552', '#bdb067'], hx('#93a053')); panicle('pan_gold', ['#cfa851', '#c1963f', '#dcb964'], hx('#b89d57'))
c = Cell('wheat_ear'); c.line([(32, 0), (32, 200)], hx('#a9a55c'), 3)
for i in range(17):
    y = 26 + i * 9.4
    for s in (-1, 1): c.line([(32 + s * 5, y), (32 + s * (17 + i * .3), min(253, y + 80))], hx('#c5b878'), 1.1); c.leaf((32 + s * 3, y), s * 24, 23, 11, jit('#b5ae62', 9), 'ellip', veins=1)
c.done(.1)
c = Cell('jowar_head'); [c.dot((64, 34 + t * 208), 40 * math.sin(math.pi * (.06 + .9 * t) ** .85) ** .7, hx('#a8976a')) for t in np.linspace(0, 1, 40)]; c.line([(64, 0), (64, 60)], hx('#a9a868'), 6)
for i in range(620): t = R.random(); r = 44 * math.sin(math.pi * (.06 + .9 * t) ** .85) ** .7; x = R.uniform(-1, 1); c.dot((64 + x * r, 34 + t * 208), R.uniform(3, 4.6), np.array(jit(R.choice(['#d3c79a', '#c4b482', '#ded4ae', '#b3a16b']), 8)) * (1 - .3 * x * x))
c.done(.16)
c = Cell('boll')
for a in range(5): c.leaf((64, 60), a * 72 + 20, 58, 26, jit('#7a6244', 8), 'lance', veins=2)
for a in range(4):
    a = a * 90 + 40; p = (64 + 21 * math.sin(math.radians(a)), 64 + 21 * math.cos(math.radians(a))); c.dot(p, 25, hx('#cfcabc'))
    for _ in range(26): c.dot((p[0] + R.gauss(0, 9.5), p[1] + R.gauss(0, 9.5)), R.uniform(4, 9), jit(R.choice(['#e9e5da', '#dedaca', '#efece3']), 4, 2))
c.done(.1)
c = Cell('cotton_fl'); [c.leaf((64, 40), a, 66, 52, jit('#dfd29a', 6), 'obovate', veins=4, shade=.05) for a in (-75, 75, -36, 36, 0)]; c.dot((64, 46), 10, hx('#a86a52')); c.done(.08)
def mari(name, cols):
    c = Cell(name); c.dot((64, 64), 56, hx(cols[0]) * .72)
    for ring in range(6):
        r = 54 - ring * 9; n = max(5, 21 - ring * 3)
        for k in range(n): a = k / n * 360 + ring * 13 + R.gauss(0, 5); p = (64 + math.sin(math.radians(a)) * r * .5, 64 + math.cos(math.radians(a)) * r * .5); c.leaf(p, a, max(8, r * .58), 19 - ring * 1.6, np.array(jit(cols[min(ring // 2, 2)], 7)) * R.uniform(.82, 1.05), 'obovate', veins=1, shade=.12)
    c.done(.1)
mari('marigold_o', ['#d9741c', '#e08522', '#c8601a']); mari('marigold_y', ['#e0aa22', '#e8b92e', '#cf9120'])
c = Cell('petal'); x, y, w, h = [v * SS for v in CELLS['petal']]; c.leaf((64, 0), 0, 252, 120, hx('#dba0ae'), 'ellip', rib=hx('#e6b9c2'), veins=0, shade=.04); a = np.asarray(c.im).astype(np.float32).copy(); t = np.linspace(1, 0, h)[:, None, None]; a[..., :3] = a[..., :3] * (.55 * t + .0) + (hx('#e9d6c8') * (1 - t) * .45 + hx('#c9768c') * t * .45) + a[..., :3] * .45 * (1 - t) + a[..., :3] * .0; a[..., :3] = np.clip(a[..., :3] * 1.0, 0, 255)
for k in range(-6, 7): pass
c.im = Image.fromarray(a.astype(np.uint8), 'RGBA'); c.d = ImageDraw.Draw(c.im); c.done(.07)
c = Cell('reed_plume')
for i in range(520): t = R.random(); y = 16 + 205 * t; r = 50 * math.sin(math.pi * min(1, .15 + .85 * t)) ** .7; a = R.gauss(0, 1) * .5; e = (min(121, max(7, 64 + math.sin(a) * r)), min(252, y + 34)); c.line([(64, y), e], jit(R.choice(['#c9b795', '#b7a27c', '#d8cab0']), 9), 2.1); c.dot(e, 2.2, jit('#d9ccb4', 8))
c.done(.12)
c = Cell('lotus_pod'); c.dot((64, 64), 58, hx('#a7a45a')); c.dot((64, 64), 51, hx('#bdb668')); [c.dot((64 + r * math.cos(a), 64 + r * math.sin(a)), 7, hx('#7c7a40')) for r, n in ((0, 1), (20, 6), (39, 11)) for a in np.linspace(0, 6.283, n, endpoint=False)]; c.done()
c = Cell('stamen'); [c.line([(64, 64), (64 + math.cos(a) * R.uniform(38, 60), 64 + math.sin(a) * R.uniform(38, 60))], jit('#dcb544', 12), 2.6) for a in np.linspace(0, 6.28, 90)]; c.dot((64, 64), 24, hx('#b9b257')); c.done()
c = Cell('pods'); [c.leaf((20 + 22 * i, 6), R.gauss(0, 12), 112, 17, jit('#8f8450', 10), 'ellip', veins=0) for i in range(5)]; c.done()
c = Cell('dry_leaf'); c.leaf((64, 0), 0, 250, 112, hx('#9d7a4e'), 'ovate', rib=hx('#bfa173'), veins=6, teeth=.12); c.done(.35)
c = Cell('broad'); c.leaf((64, 0), 0, 250, 116, hx('#6f8344'), 'ovate', rib=hx('#a5b17a'), veins=6, teeth=.05); c.done(.24)
c = Cell('seedhead')
for f in range(5):
    a = (f - 2) * 17; L = 200 - abs(f - 2) * 16; q = [(64 + math.sin(math.radians(a)) * L * k, 22 + math.cos(math.radians(a)) * L * k) for k in np.linspace(0, 1, 15)]; c.line([(64, 0)] + q, hx('#a58d5c'), 1.6); [c.leaf(p, a + s * 26, 15, 5.4, jit('#b3986a', 13), 'lance', veins=0) for p in q[2:] for s in (-1, 1)]
c.done(.12)
c = Cell('zizi'); bush_leaf(c, 40, ['#7f8655', '#8d8c57', '#71794b', '#9c8f5c'], 21, shape='ellip', teeth=0); bare(c, (128, 0), -14, 58, 4, 5); c.done()
c = Cell('calo_fl')
for i in range(15):
    p = (64 + R.gauss(0, 20), 64 + R.gauss(0, 18)); [c.leaf(p, k * 72 + i * 20, 17, 13, jit('#cfc3cf', 6), 'ovate', veins=0) for k in range(5)]; c.dot(p, 5.5, hx('#8a5f86'))
c.done(.08)

# ---- finish: clean downsample, bleed colour under alpha, normal map -----------------------------------
def finish(a4, size):
    p = a4.copy(); al = p[..., 3:] / 255; p[..., :3] *= al; k = p.shape[0] // size; q = p.reshape(size, k, size, k, 4).mean((1, 3)); al = q[..., 3:] / 255; rgb = np.where(al > .02, q[..., :3] / np.maximum(al, .02), 0); w = (al > .02).astype(np.float32); return rgb, al[..., 0], w
def bleed(rgb, w):
    lv = [(rgb * w, w)]
    while lv[-1][0].shape[0] > 4 and lv[-1][0].shape[1] > 4: c, m = lv[-1]; h, wd = c.shape[0] // 2, c.shape[1] // 2; lv.append((c[:h * 2, :wd * 2].reshape(h, 2, wd, 2, 3).sum((1, 3)), m[:h * 2, :wd * 2].reshape(h, 2, wd, 2, 1).sum((1, 3))))
    f = lv[-1][0] / np.maximum(lv[-1][1], 1e-3)
    for c, m in lv[-2::-1]: up = f.repeat(2, 0).repeat(2, 1)[:c.shape[0], :c.shape[1]]; f = np.where(m > 0, c / np.maximum(m, 1e-3), up)
    return f
if __name__ == '__main__':
    os.makedirs(SRC, exist_ok=True); rgb, al, w = finish(A, S); rgb = bleed(rgb, w); Image.fromarray(np.concatenate([rgb, al[..., None] * 255], -1).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{SRC}/leaf.png')
    h = H.reshape(S, SS, S, SS).mean((1, 3)); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(f'{SRC}/leaf_n.png')
    bg = np.full((S, S, 3), (70, 80, 110), float); Image.fromarray((bg * (1 - al[..., None]) + rgb * al[..., None]).clip(0, 255).astype(np.uint8)).save('/home/user/work/khidki/shots/veg_ground-atlas.png'); print('atlas ok')
