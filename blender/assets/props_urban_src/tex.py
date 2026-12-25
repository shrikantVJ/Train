"""Texture atlases for props_urban (original, procedural). python3 tex.py -> ./atlas/*.png  Owner: props_urban.
wall: 16 m x 16 m, repeats in U, rows are storey bands (near white, tinted per material). misc: signs, doors, murals, swatches. win: panes, day albedo + night emission. mask: grilles."""
import numpy as np, os, math, random, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)) + '/atlas'; os.makedirs(D, exist_ok=True)
rs = np.random.RandomState(7); random.seed(7)
def fbm(h, w, beta=1.6, ax=1., ay=1., seed=0):
    r = np.random.RandomState(seed); fy = np.fft.fftfreq(h)[:, None] * h * ay; fx = np.fft.rfftfreq(w)[None] * w * ax; k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1
    s = (r.normal(size=k.shape) + 1j * r.normal(size=k.shape)) * k ** -beta; s[0, 0] = 0; n = np.fft.irfft2(s, (h, w)); n -= n.min(); return n / n.max()
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(a, n): Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f'{D}/{n}.png')
def blur1(x, k): # periodic box blur
    c = np.zeros_like(x)
    for i in range(-k, k + 1): c += np.roll(x, i)
    return c / (2 * k + 1)

# ---------------- wall atlas: 128 px per metre
S = 2048; P = 128; ROWS = {'heavy': (0, 410), 'patch': (410, 410), 'clean': (820, 410), 'dado': (1230, 410), 'conc': (1640, 204), 'brick': (1844, 204)}
alb = np.ones((S, S, 3), np.float32); hgt = np.zeros((S, S), np.float32); rough = np.full((S, S), .88, np.float32)
grain = fbm(S, S, .7, seed=1); blot = fbm(S, S, 1.7, seed=2); fine = rs.rand(S, S)
def mulc(a, m, col): return a * (1 - m[..., None]) + a * np.array(col, np.float32) * m[..., None]
for ri, (nm, (y0, h)) in enumerate(ROWS.items()):
    y = np.arange(h)[:, None] / h; g = grain[y0:y0 + h]; b = blot[y0:y0 + h]; b = (b - b.min()) / (b.max() - b.min()); a = np.ones((h, S, 3), np.float32) * (.86 + .10 * (b - .5) + .07 * (g - .5))[..., None]; H = g * .35
    a = a * np.array([1, .985, .955], np.float32)
    amt = {'heavy': 1., 'patch': .7, 'clean': .32, 'dado': .45, 'conc': .9, 'brick': .5}[nm]
    # rain streaks: columns of soot and algae running down from the slab above
    m = np.zeros((h, S), np.float32)
    for o, (kx, wt) in enumerate(((1, .26), (4, .55), (12, .75))):
        c = blur1(rs.rand(S), kx); c = (c - c.min()) / (c.max() - c.min()); c = ss(.52, .95, c); L = blur1(rs.rand(S), 12 + 10 * o); L = (L - L.min()) / (L.max() - L.min()) * 1.1 + .12
        m += wt * c[None] * np.clip(1 - y / L[None], 0, 1) ** 1.3
    wob = .55 + .9 * fbm(h, S, 1.1, 1.6, .5, seed=20 + ri); m = np.clip(m * wob * amt * 1.35, 0, .92)
    band = np.clip(1 - y / .1, 0, 1) ** 1.6 * ss(.25, .7, fbm(h, S, 1.4, seed=40 + ri)) * amt; m = np.clip(m + band * .7, 0, .93)
    a = mulc(a, m, (.30, .30, .27)); damp = ss(.55, .85, fbm(h, S, 1.8, seed=60 + ri)) * ss(.55, 1., y) * .55 * amt; a = mulc(a, damp, (.62, .60, .48))
    if nm in ('patch', 'heavy'):
        n = fbm(h, S, 1.5, seed=80 + ri); t = .80 if nm == 'patch' else .87; p = ss(t, t + .012, n); a = a * (1 - p[..., None]) + np.array([.60, .57, .52]) * (.8 + .4 * g[..., None]) * p[..., None]; H = H - p * .8  # fallen plaster
        r = np.zeros((h, S), np.float32)
        for _ in range(9): # cement repair patches
            w_, h_ = random.randint(40, 150), random.randint(30, 110); x_ = random.randint(0, S - w_ - 1); y_ = random.randint(10, h - h_ - 1); r[y_:y_ + h_, x_:x_ + w_] = 1
        r = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; r = ss(.45, .6, r + (g - .5) * .5) * (.75 if nm == 'patch' else .35); a = a * (1 - r[..., None]) + np.array([.66, .65, .62]) * (.85 + .3 * g[..., None]) * r[..., None]; H += r * .3
        im = Image.new('L', (S, h)); d = ImageDraw.Draw(im)
        for _ in range(26):
            x_, y_ = random.uniform(0, S), random.uniform(0, h); an = random.choice((0, math.pi / 2)) + random.uniform(-.5, .5)
            for _ in range(random.randint(8, 30)): nx, ny = x_ + 9 * math.cos(an), y_ + 9 * math.sin(an); d.line((x_, y_, nx, ny), fill=random.randint(120, 230), width=1); x_, y_ = nx, ny; an += random.uniform(-.55, .55)
        c = np.asarray(im, np.float32) / 255; a = mulc(a, c * .75, (.35, .33, .3)); H -= c
    if nm == 'dado': # tiled dado with grout, mud splash
        yy, xx = np.mgrid[0:h, 0:S]; top = int(h * .66); T = 32; gr = ((xx % T < 2) | ((yy - top) % T < 2)) & (yy >= top); tile = yy >= top; tv = rs.rand(h // T + 2, S // T)[(yy - top) // T % (h // T + 2), xx // T] * .12
        c = np.array([.80, .74, .66]) ; ck = ((yy - top) // T == 0) & tile; a[tile] = (c * (.92 + tv[tile][:, None])); a[ck] = np.array([.55, .30, .24]) * (.9 + tv[ck][:, None]); a[gr] *= .55; H = np.where(tile, .6, H); H[gr] = .1; rough[y0:y0 + h][tile & ~gr] = .42
        mud = ss(.3, 1., y ** 2.2 * 1.25 * (.45 + b)); a = mulc(a, mud * .75, (.62, .50, .38)); rough[y0:y0 + h] = np.maximum(rough[y0:y0 + h], mud * .9)
    if nm == 'conc':
        a *= np.array([.80, .79, .77]); yy, xx = np.mgrid[0:h, 0:S]; j = (xx % 154 < 2) | (yy % 77 < 1); a[j] *= .72; H[j] -= .6; holes = ((xx % 154 - 77) ** 2 + (yy % 77 - 38) ** 2) < 9; a[holes] *= .4
        z = np.clip(1 - y / .35, 0, 1) * ss(.3, .7, fbm(h, S, 1.3, 1.5, .4, seed=99)); a = mulc(a, z * .8, (.28, .28, .25))
    if nm == 'brick':
        yy, xx = np.mgrid[0:h, 0:S]; bh, bw = 11, 32; r_ = yy // bh; xo = xx + (r_ % 2) * 16; gr = (yy % bh < 2) | (xo % bw < 2); bv = rs.rand(h // bh + 1, S // bw + 1)[r_, (xo // bw) % (S // bw)]
        col = np.array([.62, .30, .20]) * (.7 + .55 * bv[..., None]); col[gr] = np.array([.58, .54, .48]); pl = ss(.60, .615, fbm(h, S, 1.5, seed=101)); a = col * (.8 + .3 * g[..., None]) * (1 - pl[..., None]) + a * .9 * pl[..., None]; H = np.where(pl > .5, 1.4 + g * .3, np.where(gr, .2, .8)); a = mulc(a, m * .8, (.4, .4, .36))
    alb[y0:y0 + h] = a; hgt[y0:y0 + h] = H
alb *= (1 + (fine - .5) * .06)[..., None]
save(alb, 'wall_a')
hb = (hgt * 2 + np.roll(hgt, 1, 0) + np.roll(hgt, -1, 0) + np.roll(hgt, 1, 1) + np.roll(hgt, -1, 1)) / 6; gx = (np.roll(hb, -1, 1) - np.roll(hb, 1, 1)) * 1.5; gy = (np.roll(hb, 1, 0) - np.roll(hb, -1, 0)) * 1.5; nz = np.ones_like(gx); l = np.sqrt(gx * gx + gy * gy + 1); N = np.stack([-gx / l, -gy / l, nz / l], -1) * .5 + .5
Image.fromarray((N * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(f'{D}/wall_n.png')
orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1); Image.fromarray((orm * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{D}/wall_orm.png')

# ---------------- misc atlas
def F(n, s): return ImageFont.truetype({'i': '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf', 'ii': '/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf', 's': '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 'c': '/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf', 'd': '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'}[n], s)
M = Image.new('RGB', (S, S), '#777'); d = ImageDraw.Draw(M); C = {}
def fit(t, f, maxw, s):
    while s > 8 and d.textlength(t, font=F(f, s)) > maxw: s -= 2
    return F(f, s)
def cell(n, x, y, w, h): C[n] = (x, y, w, h); return x, y, w, h
SIGNS = [('ANANDI KIRANA', 'आनंदी किराणा स्टोअर्स', '#b3261e', '#ffe9b0', 'i'), ('Mauli Medical', 'मौली मेडिकल', '#f4f1e8', '#0c7a43', 'ii'), ('SAI KIRAN MOBILE', 'Repair · Recharge · Covers', '#16325c', '#ffd23c', 'i'), ('Nutan Hair Saloon', 'नूतन हेअर सलून', '#f0c419', '#7a1010', 'c'),
         ('HOTEL PANGAT', 'शुद्ध शाकाहारी · Pure Veg', '#0f5b3b', '#fff3d0', 's'), ('Zari Tailors', 'Suits · Blouse · Alteration', '#f6e7d2', '#5a1747', 'c'), ('OM VASTRA', 'Saree Centre', '#7d1549', '#ffdf8a', 's'), ('RAJHANS HARDWARE', 'Paints · Pipes · Sanitary', '#e9e6df', '#b5271b', 'i'),
         ('Chaitanya Sweets', 'चैतन्य स्वीट्स अँड फरसाण', '#d9531e', '#fff6df', 'c'), ('KAVERI COFFEE BAR', 'Tea · Coffee · Snacks', '#4a2412', '#f7d9a0', 'i'), ('Deepa Electricals', 'Motor Winding · Fans', '#0d4e8a', '#ffffff', 'ii'), ('LAKSHYA XEROX', 'Lamination · Print · Forms', '#efe92b', '#1a1a5e', 'i'),
         ('GANGOTRI FOOTWEAR', 'गंगोत्री फुटवेअर', '#1d7a74', '#fff2b8', 'i'), ('New Monsoon Cycle Mart', 'Sales & Service', '#23407a', '#f4d8c0', 'c'), ('TULIP ACADEMY', 'Std V to XII · Maths · Science', '#f7f7f2', '#8a1f6b', 'i'), ('Ashirwad Jewels', 'आशीर्वाद ज्वेलर्स', '#1a1a1a', '#e2bd63', 's')]
def shade(x, y, w, h, lo=.72, seed=0, edge=.25):
    a = np.asarray(M.crop((x, y, x + w, y + h)), np.float32) / 255; yy = np.linspace(0, 1, h)[:, None]; n = fbm(h, w, 1.3, 1.5, .5, seed=seed + 300); a = a * (1 - (1 - lo) * n[..., None] * 1.1) ; g_ = ss(.75, 1.05, yy + n * .3) * edge; a = a * (1 - g_[..., None]) + np.array([.42, .36, .28]) * g_[..., None]; t = np.clip(1 - yy / .15, 0, 1) * n * .5; a *= (1 - t)[..., None]
    M.paste(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)), (x, y))
for i, (t, u, bg, fg, f) in enumerate(SIGNS):
    x, y, w, h = cell(f'sign{i}', i % 4 * 512, i // 4 * 128, 512, 128); d.rectangle((x, y, x + w, y + h), bg); d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=fg, width=3)
    if i % 3 == 0: d.rectangle((x + 8, y + 92, x + w - 9, y + h - 9), fg)
    ic = i % 4 != 2; ox = 0
    if ic: ox = 84; d.ellipse((x + 18, y + 20, x + 92, y + 94), fg); q = F('i', 44); d.text((x + 55, y + 57), t[0], font=q, fill=bg, anchor='mm')
    cx = x + ox / 2 + 256; d.text((cx, y + 50), t, font=fit(t, f, w - ox - 50, 58), fill=fg, anchor='mm'); dv = any(ord(c) > 0x900 for c in u); d.text((cx, y + 104), u, font=fit(u, 'd' if dv else 'ii', w - ox - 60, 26), fill=bg if i % 3 == 0 else fg, anchor='mm'); shade(x, y, w, h, .75, i)
SH = ['#4c6e87', '#8a8f8f', '#2f6b52', '#7a4a34', '#5d6166', '#94702f', '#6d3c4a', '#35506e'] # shutters
for i, c in enumerate(SH):
    x, y, w, h = cell(f'shut{i}', i * 256, 512, 256, 256); d.rectangle((x, y, x + w, y + h), c); a = np.asarray(M.crop((x, y, x + w, y + h)), np.float32); r = np.sin(np.arange(h) / 8 * 2 * math.pi)[:, None, None]; a = a * (1 + .33 * r); M.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y))
    d.rectangle((x, y + 236, x + w, y + 256), '#3a3a3a'); d.rectangle((x + 118, y + 200, x + 138, y + 214), '#222')
    if i in (0, 2, 5): d.text((x + 128, y + 110), ['SHUTTER', 'KEEP CLEAR', 'NO PARKING'][i // 2 if i < 5 else 2] if i else 'NO PARKING', font=F('i', 26), fill='#e8dfc6', anchor='mm')
    shade(x, y, w, h, .6, 30 + i, .5)
DR = ['#5a3420', '#7b4a2a', '#2f5f6e', '#3f6b46', '#8a8478', '#6e2f2a', '#c2b59a', '#274868']
for i, c in enumerate(DR):
    x, y, w, h = cell(f'door{i}', i * 128, 768, 128, 256); d.rectangle((x, y, x + w, y + h), '#4a3a2c'); d.rectangle((x + 8, y + 8, x + w - 9, y + h), c)
    for (a0, b0, a1, b1) in ((20, 24, 60, 110), (68, 24, 108, 110), (20, 126, 60, 238), (68, 126, 108, 238)) if i % 2 == 0 else ((18, 20, 110, 60), (18, 72, 110, 112), (18, 124, 110, 164), (18, 176, 110, 240)):
        d.rectangle((x + a0, y + b0, x + a1, y + b1), outline='#00000055'); d.line((x + a0, y + b1, x + a1, y + b1), '#ffffff', 1); M.paste(Image.blend(M.crop((x + a0, y + b0, x + a1, y + b1)), Image.new('RGB', (a1 - a0, b1 - b0), '#1a120c'), .22), (x + a0, y + b0))
    d.ellipse((x + 100, y + 128, x + 108, y + 136), '#c9a85a'); d.rectangle((x + 40, y + 12, x + 88, y + 18), '#d8902a'); shade(x, y, w, h, .65, 50 + i, .4)
def ac(x, y, c):
    d.rectangle((x, y, x + 192, y + 128), c); d.ellipse((x + 12, y + 10, x + 120, y + 118), '#20231f')
    for r in range(8, 54, 6): d.ellipse((x + 66 - r, y + 64 - r, x + 66 + r, y + 64 + r), outline='#8c8f88')
    for k in range(12): an = k * math.pi / 6; d.line((x + 66, y + 64, x + 66 + 53 * math.cos(an), y + 64 + 53 * math.sin(an)), '#8c8f88')
    d.ellipse((x + 54, y + 52, x + 78, y + 76), '#a9aba3'); d.rectangle((x + 134, y + 16, x + 180, y + 30), '#5a6f86')
    for k in range(8): d.line((x + 134, y + 50 + k * 8, x + 182, y + 50 + k * 8), '#9d9f97', 2)
for i, c in enumerate(('#d5d3c8', '#c4c0ae')): cell(f'ac{i}', 1024 + i * 192, 768, 192, 128); ac(1024 + i * 192, 768, c); shade(1024 + i * 192, 768, 192, 128, .7, 70 + i, .5)
x, y, w, h = cell('meter', 1408, 768, 128, 128); d.rectangle((x, y, x + w, y + h), '#6f7a78')
for a0 in range(3):
    for b0 in range(3): d.rectangle((x + 8 + a0 * 40, y + 8 + b0 * 40, x + 40 + a0 * 40, y + 38 + b0 * 40), '#2a2d2c'); d.rectangle((x + 14 + a0 * 40, y + 14 + b0 * 40, x + 34 + a0 * 40, y + 22 + b0 * 40), '#b9c4b0')
shade(x, y, w, h, .7, 80)
x, y, w, h = cell('jali', 1536, 768, 256, 256); d.rectangle((x, y, x + w, y + h), '#b9ad97')
for a0 in range(8):
    for b0 in range(8): X, Y = x + a0 * 32, y + b0 * 32; d.polygon([(X + 16, Y + 4), (X + 28, Y + 16), (X + 16, Y + 28), (X + 4, Y + 16)], '#231f1a'); d.polygon([(X + 18, Y + 9), (X + 25, Y + 16), (X + 16, Y + 26), (X + 12, Y + 22)], '#3b342b')
shade(x, y, w, h, .75, 81)
x, y, w, h = cell('goods', 1792, 768, 256, 256); d.rectangle((x, y, x + w, y + h), '#33261b')
for r in range(6):
    X = x + 3
    while X < x + 246: bw = random.randint(8, 22); bh = random.randint(20, 36); d.rectangle((X, y + 40 + r * 42 - bh, X + bw, y + 40 + r * 42), random.choice(['#c43d2b', '#e0b13a', '#2f6fa8', '#3c8a4e', '#e8e2d2', '#b05a8c', '#e07b2f'])); d.rectangle((X + 2, y + 44 + r * 42 - bh + 6, X + bw - 2, y + 44 + r * 42 - bh + 12), '#f3eedd'); X += bw + 2
    d.rectangle((x, y + 40 + r * 42, x + w, y + 44 + r * 42), '#8a6a45')
for i in range(6): # posters / bills 128x128
    x, y, w, h = cell(f'bill{i}', 1024 + i * 85, 896, 85, 128); c = ['#e8c33a', '#d7dde0', '#c33b2e', '#3b7bb0', '#f0ece0', '#6aa05a'][i]; d.rectangle((x, y, x + w, y + h), c); d.rectangle((x + 5, y + 5, x + 79, y + 50), ['#8a1c1c', '#24518a', '#f2e2a0', '#f5f5f5', '#a0302a', '#fff4c0'][i]); d.ellipse((x + 26, y + 12, x + 58, y + 46), c)
    for k in range(6): d.rectangle((x + 8, y + 60 + k * 10, x + random.randint(45, 78), y + 64 + k * 10), '#2a2622')
    shade(x, y, w, h, .6, 90 + i, .4)
# billboards 1024x512
x, y, w, h = cell('bb0', 0, 1024, 1024, 512); a = np.zeros((h, w, 3), np.float32); yy, xx = np.mgrid[0:h, 0:w] / 512.; a[:] = np.array([.05, .09, .20]) * (1 - yy[..., None]) + np.array([.90, .45, .18]) * (yy[..., None] ** 1.6); r = np.hypot(xx - 1.55, yy - .32); a += (np.exp(-r * 5)[..., None] * np.array([.5, .42, .3])); mo = r < .13; a[mo] = np.array([.98, .93, .80]) * (.9 + .1 * fbm(h, w, 1.5, seed=5)[mo][:, None])
for k in range(4): hl = .62 + .09 * k + .06 * np.interp(xx[0], np.linspace(0, 2, 40), np.random.RandomState(k).rand(40)); mm = yy > hl[None]; a[mm] = np.array([.16, .12, .17]) * (1 - k * .2)
M.paste(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)), (x, y)); d.text((x + 60, y + 70), 'KHIDKI CHAI', font=F('i', 104), fill='#ffb23e'); d.text((x + 64, y + 190), 'खिडकी चहा', font=F('d', 66), fill='#fff0d0'); d.text((x + 64, y + 280), 'The window seat brew', font=F('c', 48), fill='#fff4e2')
d.rounded_rectangle((x + 700, y + 330, x + 800, y + 450), 14, fill='#e9e2d2'); d.polygon([(x + 706, y + 350), (x + 794, y + 350), (x + 790, y + 380), (x + 710, y + 380)], '#a5561f'); d.arc((x + 780, y + 350, x + 840, y + 420), -90, 90, '#e9e2d2', 12); shade(x, y, w, h, .82, 110, .15)
x, y, w, h = cell('bb1', 1024, 1024, 1024, 512); d.rectangle((x, y, x + w, y + h), '#f3ead8')
for k, c in enumerate(['#d23c2e', '#e8892b', '#efc437', '#4f9d57', '#2f7fb5', '#45408c', '#9a3f86']): d.polygon([(x + 560 + k * 62, y + 512), (x + 640 + k * 62, y), (x + 702 + k * 62, y), (x + 622 + k * 62, y + 512)], c)
d.text((x + 44, y + 110), 'Varsha', font=F('c', 150), fill='#1f3766'); d.text((x + 50, y + 270), 'PAINTS', font=F('i', 104), fill='#d23c2e'); d.text((x + 52, y + 400), 'Colour that outlasts the rains', font=F('ii', 34), fill='#3b3b3b'); shade(x, y, w, h, .8, 111, .15)
# railway wall murals 6 m x 2 m -> 768x256: warli, waves+sun, slogans, plain old lime wash
def warli(cx, cy, s, c='#f4ead6'):
    d.polygon([(cx - s, cy - s * 1.3), (cx + s, cy - s * 1.3), (cx, cy)], c); d.polygon([(cx - s, cy + s * 1.3), (cx + s, cy + s * 1.3), (cx, cy)], c); d.ellipse((cx - s * .4, cy - s * 2.4, cx + s * .4, cy - s * 1.6), c); an = random.uniform(-.8, .8)
    d.line((cx - s, cy - s * 1.3, cx - s * 2, cy - s * (.4 + an)), c, 2); d.line((cx + s, cy - s * 1.3, cx + s * 2, cy - s * (.4 - an)), c, 2); d.line((cx - s * .5, cy + s * 1.3, cx - s * .8, cy + s * 3), c, 2); d.line((cx + s * .5, cy + s * 1.3, cx + s * .9, cy + s * 3), c, 2)
x, y, w, h = cell('mur0', 0, 1536, 768, 256); d.rectangle((x, y, x + w, y + h), '#8e3b22'); d.rectangle((x, y + 8, x + w, y + 12), '#f4ead6'); d.rectangle((x, y + 230, x + w, y + 234), '#f4ead6')
for k in range(0, w, 24): d.polygon([(x + k, y + 28), (x + k + 12, y + 14), (x + k + 24, y + 28)], '#f4ead6'); d.ellipse((x + k + 9, y + 238, x + k + 14, y + 243), '#f4ead6')
for k in range(11): an = k / 11 * 2 * math.pi; warli(x + 210 + 72 * math.cos(an), y + 128 + 60 * math.sin(an), 8)
d.ellipse((x + 196, y + 114, x + 224, y + 142), outline='#f4ead6', width=3)
for k in range(5): warli(x + 350 + k * 38, y + 175, 11)
for tx, ts in ((590, 1.), (690, .8)):
    d.line((x + tx, y + 225, x + tx, y + 90), '#f4ead6', 4)
    for k in range(7):
        for sg in (-1, 1): d.line((x + tx, y + 90 + k * 16, x + tx + sg * 44 * ts, y + 70 + k * 16), '#f4ead6', 2); [d.line((x + tx + sg * q * 10 * ts, y + 88 + k * 16 - q * 4, x + tx + sg * q * 10 * ts, y + 78 + k * 16 - q * 4), '#f4ead6', 1) for q in range(1, 5)]
shade(x, y, w, h, .6, 120, .6)
x, y, w, h = cell('mur1', 768, 1536, 768, 256); d.rectangle((x, y, x + w, y + h), '#e9b23f'); d.pieslice((x + 300, y + 60, x + 480, y + 240), 180, 360, '#d2432a')
for k in range(13): an = math.pi + k / 12 * math.pi; d.line((x + 390 + 100 * math.cos(an), y + 150 + 100 * math.sin(an), x + 390 + 150 * math.cos(an), y + 150 + 150 * math.sin(an)), '#d2432a', 6)
for r in range(4):
    for k in range(0, 13): X = x + k * 60 + (r % 2) * 30 - 30 * (k > 11 and r % 2); d.pieslice((X, y + 140 + r * 30, X + 60, y + 200 + r * 30), 180, 360, ['#1f6f9b', '#2f93b5', '#145070', '#1f6f9b'][r], outline='#f2ead2', width=3)
M.paste(M.crop((x + 0, y, x + 768, y + 256)), (x, y)); shade(x, y, w, h, .6, 121, .6)
x, y, w, h = cell('mur2', 1536, 1536, 512, 256); d.rectangle((x, y, x + w, y + h), '#d9d2bf'); d.rectangle((x, y + 150, x + w, y + h), '#4f7f93'); d.text((x + 256, y + 60), 'पाणी वाचवा', font=F('d', 66), fill='#b3301f', anchor='mm'); d.text((x + 256, y + 122), 'SAVE WATER', font=F('i', 34), fill='#23467a', anchor='mm'); d.text((x + 256, y + 200), 'Do not cross the track', font=F('ii', 32), fill='#f1ead8', anchor='mm'); shade(x, y, w, h, .55, 122, .7)
FB = ['#c0392b', '#e7dcc8', '#2c5f8a', '#e0a030', '#6b2f63', '#3f7f5f', '#d8d8d8', '#27314f', '#d97a8c', '#8fb7c9', '#7a4a2a', '#f1eee4', '#1f1f24', '#b8c46a', '#c8602c', '#5a4fa0']
for i, c in enumerate(FB):
    x, y, w, h = cell(f'cloth{i}', i * 128, 1792, 128, 128); d.rectangle((x, y, x + w, y + h), c); c2 = FB[(i * 5 + 3) % 16]; k_ = i % 5
    if k_ == 0: [d.rectangle((x, y + q, x + w, y + q + 5), c2) for q in range(0, 128, 24)]
    if k_ == 1: [d.rectangle((x + q, y, x + q + 4, y + h), c2) for q in range(0, 128, 20)]
    if k_ == 2: [d.ellipse((x + p_ * 21 + 5 + (q % 2) * 10, y + q * 21 + 5, x + p_ * 21 + 12 + (q % 2) * 10, y + q * 21 + 12), c2) for p_ in range(6) for q in range(6)]
    if k_ == 3: d.rectangle((x, y + 104, x + w, y + 120), '#d9b24c')
    a = np.asarray(M.crop((x, y, x + w, y + h)), np.float32); f_ = np.sin(np.arange(w) / w * 2 * math.pi * 3 + 1)[None, :, None] * .12 + .93; M.paste(Image.fromarray(np.clip(a * f_, 0, 255).astype(np.uint8)), (x, y))
SW = {'black': '#1b1b1d', 'iron': '#2f3233', 'white': '#d9d5ca', 'grey': '#8d8c87', 'dgrey': '#55565a', 'cream': '#d8c9a3', 'rust': '#6f3d24', 'rust2': '#8f5a34', 'galv': '#a3a8a9', 'alu': '#b9bdc0', 'pvc': '#b8b4a6', 'pvc2': '#7f8581', 'bluedrum': '#1f58a0', 'tarp': '#1f63b4', 'green': '#2f6a4a', 'brown': '#5b3a26', 'wood': '#7c5230', 'red': '#a8301f', 'yellow': '#d9a92a', 'orange': '#cf6a24', 'terra': '#a4532f', 'pot': '#96492b', 'leaf': '#3f6b2c', 'leaf2': '#5c8436', 'soil': '#6b5138', 'asph': '#3a3a3b', 'cement': '#9b978c', 'cem2': '#7d796f', 'tank': '#131416', 'pink': '#c9808a', 'teal': '#2f7f80', 'sky': '#56757c', 'plast': '#c9c3b4', 'lime': '#e0dccd', 'maroon': '#5e1f1f', 'navy': '#26365a', 'silver': '#c9cccd', 'mark': '#d8d4c4', 'marky': '#d8a93a', 'tarp2': '#c7b48a', 'conc': '#8f8c84', 'conc2': '#6f6d67', 'acp1': '#7c8790', 'acp2': '#3b444c', 'acp3': '#b7b2a6', 'acp4': '#8a4a34', 'mint': '#9dbfa8', 'peach': '#d8a27e'}
for i, (n, c) in enumerate(SW.items()): x, y, w, h = cell('s_' + n, i % 32 * 64, 1920 + i // 32 * 64, 64, 64); d.rectangle((x, y, x + 64, y + 64), c)
a = np.asarray(M, np.float32) / 255; nn = fbm(128, S, .8, seed=200); a = a.copy(); a[1920:] *= (.86 + .28 * nn)[..., None]; save(a, 'misc_a')

# ---------------- windows: 2048x1024. left 1024: 8x8 panes of 128 (rows 0-3 dark at night, 4-7 lit). right: 4x4 cells of 256
W = Image.new('RGB', (2048, 1024), '#101418'); E = Image.new('RGB', (2048, 1024), 'black'); dw = ImageDraw.Draw(W); de = ImageDraw.Draw(E)
CUR = ['#7a3b2e', '#b99b62', '#4f6a7e', '#8a5a78', '#56734f', '#c9bfa6', '#a1522b', '#3a4a6b']; LIT = [(255, 178, 92), (232, 242, 255), (255, 214, 150), (214, 236, 232), (255, 150, 70), (240, 246, 255), (255, 196, 120), (170, 200, 255)]
for r in range(8):
    for c in range(8):
        x, y = c * 128, r * 128; lit = r >= 4; k = r % 4 * 8 + c; R = random.Random(k); C[f'w{r * 8 + c}'] = (x, y, 128, 128); g = R.uniform(.8, 1.25)
        for q in range(128): t = q / 127; dw.line((x, y + q, x + 127, y + q), tuple(int(v * g) for v in (46 - 22 * t, 58 - 26 * t, 68 - 30 * t)))
        L = np.array(LIT[(k * 5 + r) % 8], float); 
        if lit:
            for q in range(128): t = q / 127; de.line((x, y + q, x + 127, y + q), tuple(int(v * (1 - .55 * t) * R.uniform(.97, 1)) for v in L))
            de.rectangle((x + 20, y + 14, x + 60, y + 18), (255, 255, 255)) # tube light
            for _ in range(3): a0 = R.randint(8, 100); b0 = R.randint(60, 100); de.rectangle((x + a0, y + b0, x + a0 + R.randint(12, 34), y + 127), tuple(int(v * R.uniform(.12, .4)) for v in L)) # furniture
            if k % 7 == 3: de.ellipse((x + 74, y + 48, x + 92, y + 70), (30, 20, 16)); de.rectangle((x + 66, y + 70, x + 100, y + 127), (38, 26, 20)) # someone at the window
        st = k % 4; cu = CUR[k * 3 % 8]; ex = [(0, 0), (0, 44), (80, 128), (0, 128)][st]
        for px in ([(0, 36), (92, 128)] if st == 0 and k % 3 else [ex] if st else []):
            for X in range(*px):
                f = .72 + .28 * math.sin(X * .55 + k); cc = tuple(int(int(cu[j:j + 2], 16) * f) for j in (1, 3, 5)); dw.line((x + X, y, x + X, y + 127), cc)
                if lit: de.line((x + X, y, x + X, y + 127), tuple(int(min(255, L[j] * (.35 + .9 * int(cu[1 + 2 * j:3 + 2 * j], 16) / 255) * f * .8)) for j in range(3)))
        fr = '#a9adae' if k % 3 else '#5d4630' if k % 2 else '#d8d6cf'
        for bx in ((0, 0, 127, 6), (0, 121, 127, 127), (0, 0, 6, 127), (121, 0, 127, 127), (60, 0, 67, 127)) + (((0, 34, 127, 39),) if k % 2 else ()): dw.rectangle((x + bx[0], y + bx[1], x + bx[2], y + bx[3]), fr); de.rectangle((x + bx[0], y + bx[1], x + bx[2], y + bx[3]), (12, 10, 8) if lit else 'black')
        dw.line((x + 7, y + 7, x + 7, y + 120), '#22262a'); dw.line((x + 7, y + 7, x + 120, y + 7), '#22262a')
def rc(n, i): x, y = 1024 + i % 4 * 256, i // 4 * 256; C[n] = (x, y, 256, 256); return x, y
goods = M.crop((1792, 768, 2048, 1024))
for i in range(4): # open shop interiors
    x, y = rc(f'shop{i}', i); g_ = goods if i % 2 == 0 else goods.transpose(Image.FLIP_LEFT_RIGHT); W.paste(Image.blend(g_, Image.new('RGB', (256, 256), '#1a140e'), .45), (x, y)); L = np.array(LIT[(1, 0, 5, 2)[i]]) / 255.
    a = np.asarray(g_, np.float32) / 255; yy = np.linspace(1.15, .5, 256)[:, None, None]; E.paste(Image.fromarray(np.clip(a * yy * L * 255 * 1.15, 0, 255).astype(np.uint8)), (x, y))
    for im, dd, f in ((W, dw, .4), (E, de, 1)):
        cc = [(150, 110, 60), (190, 190, 180), (60, 100, 120), (160, 60, 50)][i]; dd.rectangle((x, y + 180, x + 256, y + 256), tuple(int(v * f * .8) for v in cc)); dd.rectangle((x, y + 176, x + 256, y + 184), tuple(int(v * f) for v in (230, 220, 200)))
    de.rectangle((x + 60, y + 6, x + 196, y + 12), (255, 255, 255)); de.ellipse((x + 150, y + 96, x + 176, y + 128), (70, 42, 26)); de.rectangle((x + 138, y + 126, x + 190, y + 178), tuple(int(v * .7) for v in [(180, 60, 50), (60, 110, 170), (220, 210, 190), (70, 130, 90)][i]))
for i in range(4): # office floor panes (reflective blue green): dark, cool lit, half lit, warm lit
    x, y = rc(f'off{i}', 4 + i)
    for q in range(256): t = q / 255; dw.line((x, y + q, x + 255, y + q), (int(38 + 20 * (1 - t)), int(60 + 26 * (1 - t)), int(72 + 30 * (1 - t))))
    if i:
        L = [(0, 0, 0), (225, 240, 255), (215, 235, 250), (255, 214, 160)][i]
        for q in range(256): t = q / 255; de.line((x, y + q, x + (255 if i != 2 else 130), y + q), tuple(int(v * (.75 - .5 * t)) for v in L))
        for a0 in range(12, 240, 62):
            if i != 2 or a0 < 120: de.polygon([(x + a0, y + 20), (x + a0 + 40, y + 20), (x + a0 + 34, y + 30), (x + a0 + 6, y + 30)], (255, 255, 255)); de.rectangle((x + a0 + 4, y + 190, x + a0 + 34, y + 214), (26, 34, 44)); de.rectangle((x + a0 - 6, y + 214, x + a0 + 46, y + 256), (40, 40, 42))
    bl = [0, 70, 0, 150][i]
    for q in range(8, bl): v = 120 + 14 * (q // 4 % 2); dw.line((x + 5, y + q, x + 250, y + q), (v - 14, v, v + 2)); i and q % 2 and de.line((x + 5, y + q, x + 250, y + q), (150, 150, 140))
    dw.line((x + 40, y + 255, x + 130, y + 5), (70, 98, 112), 22) # soft sky streak
    dw.rectangle((x, y, x + 4, y + 255), '#8d959a'); dw.rectangle((x, y, x + 255, y + 4), '#8d959a'); de.rectangle((x, y, x + 4, y + 255), 'black')
for i, (nm, cd, ce) in enumerate((('tube', '#e9ecea', (235, 245, 255)), ('bulb', '#e8dcc0', (255, 190, 105)), ('sodium', '#e0c9a0', (255, 150, 60)), ('red', '#8a1010', (255, 30, 16)))): x, y = rc(nm, 8 + i); dw.rectangle((x, y, x + 255, y + 255), cd); de.rectangle((x, y, x + 255, y + 255), ce)
for i, L in enumerate(((255, 196, 120), (232, 242, 255), None, (220, 240, 235))): # balcony sliding doors
    x, y = rc(f'slide{i}', 12 + i)
    for q in range(256): t = q / 255; dw.line((x, y + q, x + 255, y + q), (int(44 - 20 * t), int(58 - 24 * t), int(68 - 28 * t))); L and de.line((x, y + q, x + 255, y + q), tuple(int(v * (1 - .5 * t)) for v in L))
    if L: de.rectangle((x + 20, y + 150, x + 110, y + 255), tuple(int(v * .25) for v in L)); de.rectangle((x + 150, y + 90, x + 200, y + 140), tuple(int(v * .5) for v in (90, 140, 255)))
    cu = CUR[i * 2]
    for X in range(170, 250): f = .7 + .3 * math.sin(X * .4); dw.line((x + X, y, x + X, y + 255), tuple(int(int(cu[j:j + 2], 16) * f) for j in (1, 3, 5))); L and de.line((x + X, y, x + X, y + 255), tuple(int(L[j] * f * .55) for j in range(3)))
    for bx in ((0, 0, 255, 8), (0, 247, 255, 255), (0, 0, 7, 255), (248, 0, 255, 255), (122, 0, 134, 255)): dw.rectangle((x + bx[0], y + bx[1], x + bx[2], y + bx[3]), '#9a9d9c'); de.rectangle((x + bx[0], y + bx[1], x + bx[2], y + bx[3]), (10, 9, 8))
W.save(f'{D}/win_a.png'); E.save(f'{D}/win_e.png')

# ---------------- mask 512: 4 cells of 256: grille, railing, mesh, scroll grille
K = Image.new('RGBA', (512, 512), (52, 54, 54, 0)); dk = ImageDraw.Draw(K); on = (62, 60, 58, 255); on2 = (150, 148, 140, 255)
def kc(n, i, col): C[n] = (i % 2 * 256, i // 2 * 256, 256, 256); return i % 2 * 256, i // 2 * 256
x, y = kc('kgrille', 0, on)
for q in range(0, 257, 32): dk.rectangle((x + max(0, q - 4), y, x + min(255, q + 3), y + 255), on)
for q in range(0, 257, 64): dk.rectangle((x, y + max(0, q - 4), x + 255, y + min(255, q + 3)), on)
x, y = kc('krail', 1, on)
for q in range(0, 257, 25): dk.rectangle((x + max(0, q - 4), y, x + min(255, q + 3), y + 255), on)
dk.rectangle((x, y, x + 255, y + 16), on); dk.rectangle((x, y + 236, x + 255, y + 250), on)
x, y = kc('kmesh', 2, on)
for q in range(-256, 257, 32): dk.line((x + q, y, x + q + 256, y + 256), on2, 6); dk.line((x + q + 256, y, x + q, y + 256), on2, 6)
K.paste((0, 0, 0, 0), (256, 256, 512, 512))
x, y = kc('kleaf', 3, on)
for _ in range(210): a0, b0 = random.gauss(128, 52), random.gauss(140, 56); r_ = random.uniform(8, 20); an = random.uniform(0, 6.3); c = random.choice([(60, 98, 38), (84, 124, 48), (42, 76, 30), (110, 140, 60)]); pts = [(x + max(3, min(252, a0 + r_ * p * math.cos(an) - q * r_ * math.sin(an))), y + max(3, min(252, b0 + r_ * p * math.sin(an) + q * r_ * math.cos(an)))) for p, q in ((-1, 0), (0, .38), (1.1, 0), (0, -.38))]; dk.polygon(pts, c + (255,))
# bleed colour under transparent texels
a = np.asarray(K).copy(); t = a[..., 3] == 0; a[t, :3] = (58, 58, 54); a[256:, 256:][t[256:, 256:], :3] = (62, 92, 40); Image.fromarray(a).save(f'{D}/mask_a.png')
json.dump(C, open(f'{D}/cells.json', 'w')); print('atlas ok')
