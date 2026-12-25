"""Procedural textures for lm_tamil. Original, drawn with numpy + pillow. Owner: lm_tamil.
atlas (2048 sq): top half 16x8 paint swatches, bottom half horizontal relief strips that repeat in U.
rock (2048x1024): weathered granite for the Rockfort, wraps in U."""
import numpy as np, os, math, random
from PIL import Image, ImageDraw, ImageFilter
D = '/home/user/work/khidki/blender/out/lm_tamil_tex'; W = 2048
SW = dict(cream='E8D9B4', white='E6E2D6', ivory='DCCBA0', yellow='E2B23C', ochre='C98A2C', orange='D2702E', terracotta='A9482F', red='A8281F', crimson='8C1C2A', pink='DE8E93', rose='C75C74', salmon='DE9A78', skin='CF9468', brown='7A4A2C', darkskin='5E3A26',
  sky='7DB4D2', blue='2F6FB4', navy='22407E', deity='3E77B8', turq='2FA0A6', aqua='8CCBC4', mint='A4CDA6', green='3C8B4E', leaf='5C9A3C', dkgreen='1F5B3C', violet='74508F', lilac='B49AC0', gold='D9A53A', brass='B98A34', grey='8E8A82', stone='8C8375', stoned='6B6459', stonel='A59B8A', dark='17130F', soot='2B2622', black='0C0A09',
  pcream='EADFC4', ppink='E3B4AC', paqua='B5D3CC', pyellow='E6D08E', pblue='A9C6D6', pmint='BFD6B8', ppeach='E4BC98', plilac='CDBBD0', whitew='EDEBE4', cyan='4FC0D0', ultramarine='2B4FA8', peacock='14707C', chilli='BE3A22', sandal='D8B27E', mustard='BF8E22', tile='9A4A32', tiled='7A3A2A', concrete='9C978C', bluew='4E8FB8', mosqueg='2E7D52')
NAMES = list(SW); ROWS = {}
STRIPS = [('gana', 192), ('panel', 256), ('lotus', 128), ('kudu', 128), ('stone', 128), ('scroll', 64), ('stripe', 64), ('dentil', 64)]
y = 1024
for n, h in STRIPS: ROWS[n] = (y, h); y += h
ROWS['panel_s'] = (512, 256); ROWS['gana_s'] = (768, 192)
rgb = lambda n: np.array([int(SW[n][k:k + 2], 16) for k in (0, 2, 4)], float)

def noise(w, h, cells, seed, octaves=5, sx=1.):
    """Tiling value noise 0..1."""
    r = np.random.RandomState(seed); out = np.zeros((h, w)); a = 1; t = 0
    for o in range(octaves):
        cy = max(1, int(cells * 2 ** o)); cx = max(1, int(cells * sx * 2 ** o * w / h))
        if cy > h or cx > w: break
        g = r.rand(cy, cx); ys = np.arange(h) * cy / h; xs = np.arange(w) * cx / w; yi = ys.astype(int); xi = xs.astype(int); fy = ys - yi; fx = xs - xi; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a00 = g[yi % cy][:, xi % cx]; a01 = g[yi % cy][:, (xi + 1) % cx]; a10 = g[(yi + 1) % cy][:, xi % cx]; a11 = g[(yi + 1) % cy][:, (xi + 1) % cx]
        out += a * ((a00 * (1 - fx) + a01 * fx) * (1 - fy[:, None]) + (a10 * (1 - fx) + a11 * fx) * fy[:, None]); t += a; a *= .5
    return out / t
def normal(hm, k):
    dx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) * k; dy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) * k
    n = np.dstack([-dx, dy, np.ones_like(hm)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8))

class Strip:
    """Draws the same shape to a colour image and a height image, wrapping in U."""
    def __init__(s, h, ground): s.S = 2; s.h = h; s.c = Image.new('RGB', (W * 2, h * 2), tuple(int(x) for x in rgb(ground))); s.z = Image.new('L', (W * 2, h * 2), 60); s.dc = ImageDraw.Draw(s.c); s.dz = ImageDraw.Draw(s.z)
    def _w(s, f, pts, col, z):
        c = tuple(int(x) for x in rgb(col))
        for o in (-W, 0, W):
            q = [((x + o) * 2, y * 2) for x, y in pts]
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > W * 2: continue
            getattr(s.dc, f)(q, fill=c); getattr(s.dz, f)(q, fill=z)
    def ell(s, x, y, rx, ry, c, z): s._w('ellipse', [(x - rx, y - ry), (x + rx, y + ry)], c, z)
    def rect(s, x0, y0, x1, y1, c, z): s._w('rectangle', [(x0, y0), (x1, y1)], c, z)
    def poly(s, p, c, z): s._w('polygon', p, c, z)
    def arch(s, x, base, w, h, c, z): s.rect(x - w, base - h * .5, x + w, base, c, z); s.ell(x, base - h * .5, w, h * .5, c, z)
    def fig(s, x, base, h, skin, cloth, crown='gold', seat=False, z=150):
        if seat: s.ell(x, base - h * .16, h * .30, h * .14, cloth, z); t = base - h * .2; k = 1.15
        else: s.poly([(x - h * .10, base), (x + h * .12, base), (x + h * .09, base - h * .46), (x - h * .09, base - h * .46)], cloth, z); t = base - h * .40; k = 1
        for q in (-1, 1): s.ell(x + q * h * .16 * k, t - h * .17, h * .04, h * .13, skin, z); s.ell(x + q * h * .19 * k, t - h * .30, h * .045, h * .06, skin, z + 15)
        s.poly([(x - h * .07, t + 2), (x + h * .07, t + 2), (x + h * .11 * k, t - h * .27), (x - h * .11 * k, t - h * .27)], skin, z + 30); s.ell(x, t - h * .10, h * .075, h * .1, skin, z + 45); s.rect(x - h * .08, t - h * .27, x + h * .08, t - h * .235, 'gold', z + 60)
        s.ell(x, t - h * .345, h * .062, h * .075, skin, z + 60); s.poly([(x - h * .07, t - h * .38), (x + h * .07, t - h * .38), (x + h * .02, t - h * .57), (x - h * .02, t - h * .57)], crown, z + 70)
    def done(s):
        c = np.asarray(s.c.resize((W, s.h), Image.LANCZOS), float); z = Image.fromarray(np.tile(np.asarray(s.z), (1, 1))); f = lambda r: np.asarray(z.filter(ImageFilter.GaussianBlur(r)).resize((W, s.h), Image.LANCZOS), float) / 255
        a, b, d = f(1.5), f(5), f(16); H = a * .45 + b * .55; cav = np.clip(1 + (H - d) * 1.6 - np.clip(d - a, 0, 1) * .8, .35, 1.25); return c * cav[..., None], H

def build():
    os.makedirs(D, exist_ok=True); R = random.Random(7); A = np.zeros((W, W, 3)); H = np.full((W, W), .5)
    n1 = noise(W, W, 24, 3); n2 = noise(W, W, 90, 4, 4)
    for i, n in enumerate(NAMES):
        x, y = (i % 16) * 128, (i // 16) * 128; v = np.linspace(0, 1, 128)[:, None]; t = np.clip((v - .36) / .28, 0, 1)  # gradient lives in the middle 36 px
        sh = 1.06 - .30 * t ** 2; c = rgb(n)[None, None] * sh[..., None]; dust = np.array([150, 128, 98.]); k = (.05 + .20 * t ** 3)[..., None]; A[y:y + 128, x:x + 128] = c * (1 - k) + dust * k
    A[len(NAMES) // 16 * 128 + 128:1024] = rgb('cream')
    A[:1024] *= (.90 + .2 * n1[:1024, :, None]) * (.95 + .1 * n2[:1024, :, None]); H[:1024] = n2[:1024] * .25 + .4
    skins = ['skin', 'deity', 'pink', 'green', 'turq', 'yellow', 'sandal', 'darkskin', 'rose', 'sky', 'cream']; cloths = ['red', 'yellow', 'orange', 'green', 'violet', 'navy', 'white', 'crimson', 'leaf', 'ultramarine', 'rose']
    grounds = ['turq', 'terracotta', 'navy', 'green', 'crimson', 'blue', 'peacock', 'violet']
    def put(n, s): y0, h = ROWS[n]; c, z = s.done(); A[y0:y0 + h] = c; H[y0:y0 + h] = z
    # gana frieze: seated and standing figures under arches
    h = 192; s = Strip(h, 'peacock'); N = 16; p = W / N
    for i in range(N):
        x = (i + .5) * p; g = grounds[i % 8]; s.rect(x - p / 2 + 5, 8, x + p / 2 - 5, h - 14, g, 40); s.arch(x, h - 14, p * .42, h * .84, ['gold', 'ivory', 'pink', 'mint'][i % 4], 110); s.arch(x, h - 14, p * .345, h * .75, g, 45); seat = i % 2 == 0
        s.fig(x, h - 20, h * (.86 if seat else .74), R.choice(skins), R.choice(cloths), seat=seat)
        s.rect(x - p / 2 - 6, 6, x - p / 2 + 6, h, ['cream', 'yellow'][i % 2], 170); s.ell(x - p / 2, 22, 11, 9, 'gold', 220); s.ell(x - p / 2, h * .8, 11, 7, 'red', 210)
        for q in (-1, 1): s.fig(x + q * p * .36, h - 14, h * .42, R.choice(skins), R.choice(cloths), z=140)
    s.rect(0, h - 14, W, h, 'ochre', 200); s.rect(0, 0, W, 8, 'cream', 220); put('gana', s)
    # wall panel: pilasters with standing figures between
    h = 256; s = Strip(h, 'blue'); N = 14; p = W / N
    for i in range(N):
        x = (i + .5) * p; s.rect(x - p / 2, 0, x + p / 2, h, grounds[(i * 3 + 1) % 8], 40); s.arch(x, h - 20, p * .33, h * .82, 'ivory', 100); s.arch(x, h - 20, p * .27, h * .75, grounds[(i * 5 + 2) % 8], 40); s.fig(x, h - 22, h * .70, R.choice(skins), R.choice(cloths))
        X = x - p / 2; s.rect(X - 9, 0, X + 9, h, 'cream', 170); s.ell(X, 48, 15, 12, 'yellow', 215); s.rect(X - 17, 24, X + 17, 34, 'red', 225); s.rect(X - 13, h - 44, X + 13, h - 20, 'orange', 210); s.rect(X - 4, 66, X + 4, h - 60, 'mint', 190)
    s.rect(0, h - 18, W, h, 'terracotta', 210); s.rect(0, 0, W, 14, 'yellow', 220); put('panel', s)
    skp = ['pcream', 'ppink', 'pblue', 'pmint', 'sandal', 'skin', 'sky']; clp = ['salmon', 'aqua', 'yellow', 'pink', 'mint', 'blue', 'terracotta', 'lilac']; gp = ['pblue', 'ppink', 'pmint', 'ppeach', 'paqua', 'pyellow']
    for nm, h, N in (('panel_s', 256, 14), ('gana_s', 192, 16)):
        s = Strip(h, 'pcream'); p = W / N
        for i in range(N):
            x = (i + .5) * p; s.rect(x - p / 2, 0, x + p / 2, h, gp[i % 6], 60); s.arch(x, h - 18, p * .34, h * .80, 'whitew', 110); s.arch(x, h - 18, p * .28, h * .73, ['turq', 'bluew', 'aqua', 'salmon'][i % 4], 45); s.fig(x, h - 20, h * .72, R.choice(skp), R.choice(clp), seat=nm == 'gana_s' and i % 2 == 0)
            X = x - p / 2; s.rect(X - 9, 0, X + 9, h, 'whitew', 170); s.ell(X, 40, 15, 11, 'pyellow', 215); s.rect(X - 15, 20, X + 15, 28, 'yellow', 225)
        s.rect(0, h - 18, W, h, 'ppeach', 210); s.rect(0, 0, W, 12, 'whitew', 220); put(nm, s)
    h = 128; s = Strip(h, 'crimson'); N = 32; p = W / N
    for i in range(N * 2):
        x = (i // 2 + (i % 2) * .5) * p; a = i % 2 == 0; w = p * .46
        for k, c, z in ((1, 'cream' if a else 'pink', 120), (.78, 'pink' if a else 'red', 160), (.45, 'rose' if a else 'orange', 200)): s.poly([(x - w * k, 6), (x + w * k, 6), (x + w * k * .95, 60), (x + w * k * .5, 60 + 48 * k), (x, 60 + 62 * k), (x - w * k * .5, 60 + 48 * k), (x - w * k * .95, 60)], c, z)
    s.rect(0, 0, W, 9, 'gold', 230); put('lotus', s)
    s = Strip(h, 'cream'); N = 20; p = W / N
    for i in range(N):
        x = (i + .5) * p; s.poly([(x - 8, 26), (x + 8, 26), (x, 2)], 'gold', 200); s.ell(x, 72, 40, 46, 'terracotta', 140); s.ell(x, 74, 32, 38, 'yellow', 190); s.ell(x, 78, 22, 27, 'navy' if i % 2 else 'dkgreen', 60); s.ell(x, 74, 11, 13, skins[i % len(skins)], 190); s.poly([(x - 10, 66), (x + 10, 66), (x, 48)], 'gold', 210)
        s.rect(x - 46, 108, x + 46, 116, 'terracotta', 170); s.ell(x + p / 2, 92, 8, 14, 'mint', 170)
    s.rect(0, 117, W, 128, 'ochre', 210); put('kudu', s)
    s = Strip(h, 'stone'); N = 18; p = W / N
    for i in range(N):
        x = (i + .5) * p; s.arch(x, h - 10, p * .3, h * .82, 'stonel', 110); s.arch(x, h - 10, p * .22, h * .70, 'stoned', 40)
        if i % 3: s.fig(x, h - 12, h * .66, 'stonel', 'stone', 'stonel')
        X = x - p / 2; s.rect(X - 9, 0, X + 9, h, 'stonel', 170); s.ell(X, 24, 15, 9, 'stonel', 210); s.rect(X - 15, 8, X + 15, 14, 'stonel', 225)
    s.rect(0, h - 9, W, h, 'stonel', 210); put('stone', s)
    h = 64; s = Strip(h, 'yellow')
    for i in range(32):
        x = (i + .5) * 64; u = i % 2; s.ell(x, 32, 26, 24, 'green', 150); s.ell(x, 32, 17, 16, 'yellow', 90); s.ell(x, 32, 9, 9, 'red', 200); s.ell(x + 32, 14 if u else 50, 12, 9, 'leaf', 170)
    s.rect(0, 0, W, 5, 'terracotta', 210); s.rect(0, 59, W, 64, 'terracotta', 210); put('scroll', s)
    s = Strip(h, 'whitew')
    for i in range(16): s.rect(i * 128, 0, i * 128 + 64, 64, 'terracotta', 62)
    put('stripe', s)
    s = Strip(h, 'terracotta')
    for i in range(64): s.rect(i * 32, 14, i * 32 + 19, 50, ['cream', 'yellow'][i % 2], 200)
    s.rect(0, 0, W, 10, 'cream', 220); s.rect(0, 54, W, 64, 'mint', 220); put('dentil', s)
    st = noise(W, W, 3, 9, 6, 12)  # vertical rain streaks
    A[512:1024] *= .96; A[1024:] *= (.80 + .30 * n1[1024:, :, None]) * (.84 + .28 * np.clip(st[1024:, :, None] * 1.5 - .3, 0, 1)); g = A[1024:].mean(2, keepdims=True); A[1024:] = A[1024:] * .94 + (g * np.array([1.04, 1., .92])) * .06
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(f'{D}/atlas_a.png'); normal(H, 9).save(f'{D}/atlas_n.png')
    # ---- rock ----
    h = 1024; a = noise(W, h, 3, 21, 8); b = noise(W, h, 9, 22, 7); fine = noise(W, h, 60, 23, 4); st = noise(W, h, 1.6, 24, 7, 14); st2 = noise(W, h, 2.2, 25, 6, 26); v = np.linspace(1, 0, h)[:, None]
    warp = (noise(W, h, 4, 26, 4) - .5) * .35; band = np.abs(((v + warp) * 9 + a * 2.2) % 1 - .5) * 2; crack = np.clip(1 - band * 26, 0, 1) * (b > .46)
    vx = np.arange(W)[None] / W; w2 = (noise(W, h, 3, 27, 6) - .5) * .10; bx = np.abs(((vx + w2) * 11) % 1 - .5) * 2; crack2 = np.clip(1 - bx * 40, 0, 1) * (a > .5)
    mix = lambda c, d, t: c * (1 - t[..., None]) + np.array(d, float) * t[..., None]
    c = np.ones((h, W, 3)) * np.array([176, 150, 118.]); c = mix(c, [150, 112, 82], np.clip(a * 2.6 - .95, 0, 1)); c = mix(c, [196, 176, 146], np.clip(b * 3 - 1.7, 0, 1) * .8); dk = np.clip(st * 3.6 - 1.75, 0, 1) * np.clip(.35 + a, 0, 1); c = mix(c, [62, 54, 48], dk * .80); c = mix(c, [205, 192, 168], np.clip(st2 * 4 - 2.5, 0, 1) * .45); c = mix(c, [40, 34, 29], np.clip(crack + crack2, 0, 1) * .75); c = mix(c, [96, 104, 62], np.clip(b * 4 - 2.55, 0, 1) * np.clip(1 - v * 1.5, 0, 1) * .6)
    c *= .82 + .36 * fine[..., None]; Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f'{D}/rock_a.png'); normal(a * 3 + b * 2 + fine * .35 - np.clip(crack + crack2, 0, 1) * .5, 5).save(f'{D}/rock_n.png')
if __name__ == '__main__': build()
