"""Hand-drawn (scripted) atlas for props_rural: wall ads, posters, cloth, doors, swatches; plus the RGBA grime decal sheet. All text is invented."""
import numpy as np, random, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/user/work/khidki'; F = f'{R}/node_modules/@fontsource'; DIR = f'{R}/blender/materials/props_rural'
def font(lang, size, w=700):
    n = {'en': 'noto-sans/files/noto-sans-latin', 'ta': 'noto-sans-tamil/files/noto-sans-tamil-tamil', 'te': 'noto-sans-telugu/files/noto-sans-telugu-telugu', 'hi': 'noto-sans-devanagari/files/noto-sans-devanagari-devanagari', 'kn': 'noto-sans-kannada/files/noto-sans-kannada-kannada'}[lang]
    return ImageFont.truetype(f'{F}/{n}-{w}-normal.woff', size, layout_engine=ImageFont.Layout.RAQM)
S = 2048
REG = {}; GH = 1280
SW = dict(white='#d9d4c6', cream='#d8c9a2', black='#1c1b1a', grey='#7d7a74', dgrey='#45433f', steel='#9a9b98', rust='#7a4326', brown='#5a3b25', wood='#7b5230', lwood='#a27a4b', red='#a5281f', maroon='#5e1c1c', orange='#c96a1d', yellow='#d6a51e', lime='#8ea53a', green='#2e6b3c', dgreen='#1f4430', teal='#1f7f7c', turq='#43a7a3', sky='#6fa6c9', blue='#21548f', navy='#1d2c52', purple='#5d3a77', pink='#cf7f93', clay='#a4583a', dclay='#6e3a28', straw='#c2a35c', mud='#8a6a48', porcelain='#5a2d1c', copper='#9c5a34', leaf='#55702c', dleaf='#35491f')
def calm(c, k=.24, v=.93):
    q = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; m = .3 * q[0] + .55 * q[1] + .15 * q[2]; d = (150, 134, 112); return '#%02x%02x%02x' % tuple(int(min(255, max(0, ((a * (1 - k) + m * k) * .94 + b * .06) * v))) for a, b in zip(q, d))
def noise(w, h, sc, seed=0):
    rs = np.random.RandomState(seed); n = np.zeros((h, w), np.float32); a = 1; t = 0
    for o in range(5):
        k = max(2, int(sc * 2 ** o)); g = (rs.rand(k, k) * 255).astype(np.uint8); g = np.pad(g, 1, 'wrap')
        im = Image.fromarray(g).resize((w + 2 * w // k, h + 2 * h // k), Image.BICUBIC).crop((w // k, h // k, w // k + w, h // k + h)); n += a * np.asarray(im, np.float32) / 255; t += a; a *= .55
    return n / t
def build():
    import json; jp = f'{DIR}/reg.json'
    if os.path.exists(jp) and os.path.getmtime(jp) > os.path.getmtime(__file__): REG.update({k: tuple(v) for k, v in json.load(open(jp)).items()}); return REG
    os.makedirs(DIR, exist_ok=True); rnd = random.Random(4); A = Image.new('RGB', (S, S), '#8a8478'); d = ImageDraw.Draw(A)
    def cell(name, x, y, w, h, bg):
        im = Image.new('RGB', (w, h), bg); REG[name] = (x, y, w, h); return im, ImageDraw.Draw(im)
    def put(name, im, wear=.0, seed=1, show='#c9c0ac'):
        x, y, w, h = REG[name]; im = im.resize((w, h))
        if wear:
            n = noise(w, h, 6, seed); g = noise(w, h, 40, seed + 9); m = np.clip((n * .6 + g * .4 - (1 - wear * .62)) * 9, 0, .9); a = np.asarray(im, np.float32); b = np.asarray(Image.new('RGB', (w, h), show), np.float32)
            a = a * (1 - m[..., None]) + b * m[..., None]; a *= (.86 + .25 * g)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        A.paste(im, (x, y))
    def txt(dr, xy, s, lang, size, fill, w=700, anchor='mm', stroke=0, sf=None, fit=None):
        W = dr.im.size[0]; fit = fit or 2 * min(xy[0], W - xy[0]) - 20
        while font(lang, size, w).getlength(s) > fit: size -= 1
        dr.text(xy, s, font=font(lang, size, w), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)
    # hoarding 1024x512
    im, q = cell('hoarding', 0, 0, 1024, 512, '#f1b81f')
    for i in range(60): a = i * math.pi / 30; q.polygon([(300, 560), (300 + 1400 * math.cos(a), 560 + 1400 * math.sin(a)), (300 + 1400 * math.cos(a + .05), 560 + 1400 * math.sin(a + .05))], fill='#f6cb4a')
    q.rectangle((0, 420, 1024, 512), fill='#7c1420'); q.ellipse((70, 60, 410, 400), fill='#a81c26'); q.ellipse((88, 78, 392, 382), fill='#fff3d6')
    # invented mill mark: a pot of rice with ears of paddy
    q.pieslice((150, 170, 330, 350), 0, 180, fill='#8a4a22'); q.rectangle((140, 246, 340, 266), fill='#6e3817'); q.pieslice((160, 196, 320, 300), 180, 360, fill='#fdfbf2', outline='#c9b98c')
    for s in (-1, 1):
        for k in range(12): t = k / 11; x = 240 + s * (30 + 70 * t); y = 220 - 110 * t + 40 * t * t; q.ellipse((x - 9, y - 14, x + 9, y + 14), fill='#d79a1c', outline='#8c5e0a')
    txt(q, (715, 95), 'பொன்வயல்', 'ta', 128, '#7c1420', stroke=4, sf='#fff3d6'); txt(q, (715, 235), 'PONVAYAL RICE', 'en', 82, '#1c3a24', 900); txt(q, (715, 330), 'வயலிலிருந்து வீட்டிற்கு', 'ta', 48, '#5a1016'); txt(q, (512, 464), 'Ponvayal Modern Rice Mill  •  பொன்வயல் அரிசி ஆலை', 'ta', 40, '#ffe9b0', 400) if False else None
    txt(q, (300, 464), 'பொன்வயல் அரிசி ஆலை', 'ta', 42, '#ffe9b0', fit=420); txt(q, (770, 464), 'Boiled  |  Raw  |  Seeraga Samba', 'en', 32, '#ffe9b0', 400); put('hoarding', im, .32, 3, '#e8dcc0')
    # wall ads 512x256: painted straight on the wall
    im, q = cell('ad_ta', 1024, 0, 512, 256, '#1d4fa0'); q.rectangle((8, 8, 503, 247), outline='#f4efe0', width=5); txt(q, (256, 82), 'வைகறை', 'ta', 92, '#ffd730', stroke=3, sf='#7a0f12'); txt(q, (256, 170), 'VAIGARAI CEMENT', 'en', 44, '#f4efe0', 900); txt(q, (256, 218), 'உறுதியான வீடு', 'ta', 28, '#f4efe0'); put('ad_ta', im, .55, 11)
    im, q = cell('ad_ta2', 1536, 0, 512, 256, '#e9e3d0'); q.rectangle((0, 176, 512, 256), fill='#b3231d'); txt(q, (256, 88), 'கனிமொழி', 'ta', 84, '#b3231d'); txt(q, (256, 214), 'KANI SOAP  Rs.10', 'en', 46, '#fff0c8', 900); put('ad_ta2', im, .5, 12)
    im, q = cell('ad_te', 1024, 256, 512, 256, '#f0c51c'); q.rectangle((0, 0, 512, 22), fill='#14603a'); q.rectangle((0, 234, 512, 256), fill='#14603a'); txt(q, (256, 92), 'నేలతల్లి', 'te', 92, '#14603a'); txt(q, (256, 186), 'NELATALLI SEEDS', 'en', 46, '#98191b', 900); put('ad_te', im, .5, 13)
    im, q = cell('ad_mr', 1536, 256, 512, 256, '#c33a17'); txt(q, (256, 92), 'सह्याद्री चहा', 'hi', 80, '#ffe36b', stroke=2, sf='#5b1206'); q.rectangle((0, 160, 512, 216), fill='#f4efe0'); txt(q, (256, 187), 'SAHYA GOLD TEA', 'en', 42, '#5b1206', 900); put('ad_mr', im, .5, 14)
    # posters 4 x (256x384)
    specs = [('ta', 'வானம்', 'VAANAM', 'டிசம்பர் வெளியீடு', '#16305c', '#ff8a1c'), ('ta', 'திருவிழா', 'VILLAGE FAIR', 'அனைவரும் வருக', '#a11331', '#ffd84a'), ('te', 'పల్లె రాగం', 'PALLE RAAGAM', 'నేటి నుండి', '#0f5a48', '#f7e06a'), ('hi', 'गावची वाट', 'GAAVCHI VAAT', 'सर्वत्र प्रदर्शित', '#54206b', '#ffb547')]
    for i, (lg, a, b, c, bg, fg) in enumerate(specs):
        im, q = cell(f'poster{i}', i * 256, 512, 256, 384, bg)
        for y in range(384): t = y / 384; q.line((0, y, 256, y), fill=tuple(int(int(bg[k:k + 2], 16) * (1 - t) + int(fg[k:k + 2], 16) * t * .9) for k in (1, 3, 5)))
        q.ellipse((78, 60, 178, 160), fill=fg)
        for k in range(5): q.polygon([(k * 64 - 40, 262), (k * 64 + 10, 170 + 17 * ((k * 7) % 4)), (k * 64 + 70, 262)], fill=bg)
        q.rectangle((0, 258, 256, 384), fill=bg)
        if i == 1: [q.ellipse((x, 20 + 8 * math.sin(x / 20), x + 10, 32 + 8 * math.sin(x / 20)), fill=['#ffef9a', '#ff6a6a', '#7be0a0'][(x // 14) % 3]) for x in range(0, 256, 14)]
        txt(q, (128, 292), a, lg, 50, fg); txt(q, (128, 336), b, 'en', 26, '#f6efdc', 900); txt(q, (128, 364), c, lg, 17, '#f6efdc'); q.rectangle((2, 2, 253, 381), outline='#efe8d6', width=4); put(f'poster{i}', im, .62, 20 + i, '#d8d0bc')
    # cloth 4 x (256x512) : sarees, lungi, towel
    def weave(im, s): a = np.asarray(im, np.float32); h, w = a.shape[:2]; a = a * (.88 + .12 * noise(w, h, 90, s))[..., None] * (1 - .05 * (np.indices((h, w)).sum(0) % 3 == 0))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im, q = cell('cloth0', 1024, 512, 256, 512, '#8e1230')
    for y in range(20, 470, 34): [q.regular_polygon((x + (17 if (y // 34) % 2 else 0), y, 5), 4, fill='#d8a531') for x in range(16, 256, 34)]
    q.rectangle((0, 0, 26, 512), fill='#c9971f'); q.rectangle((230, 0, 256, 512), fill='#c9971f'); [q.polygon([(26, y), (42, y + 8), (26, y + 16)], fill='#c9971f') or q.polygon([(230, y), (214, y + 8), (230, y + 16)], fill='#c9971f') for y in range(0, 512, 16)]; put('cloth0', weave(im, 1))
    im, q = cell('cloth1', 1280, 512, 256, 512, '#2b5fa0'); [q.rectangle((x, 0, x + 10, 512), fill='#dfe5ea') for x in range(0, 256, 42)]; [q.line((0, y, 256, y), fill='#17335e', width=5) for y in range(0, 512, 42)]; [q.line((0, y + 14, 256, y + 14), fill='#dfe5ea', width=3) for y in range(0, 512, 42)]; put('cloth1', weave(im, 2))
    im, q = cell('cloth2', 1536, 512, 256, 512, '#d8d3c4'); q.rectangle((0, 0, 256, 16), fill='#a3271f'); q.rectangle((0, 30, 256, 36), fill='#a3271f'); q.rectangle((0, 476, 256, 512), fill='#2c6b44'); [q.line((x, 0, x, 512), fill='#cbc5b4', width=2) for x in range(0, 256, 12)]; put('cloth2', weave(im, 3))
    im, q = cell('cloth3', 1792, 512, 256, 512, '#1d7a66')
    for k in range(120): x, y = rnd.randrange(256), rnd.randrange(512); c = rnd.choice(['#e8c23a', '#e06a8a', '#f1ead6']); [q.ellipse((x + 7 * math.cos(a) - 4, y + 7 * math.sin(a) - 4, x + 7 * math.cos(a) + 4, y + 7 * math.sin(a) + 4), fill=c) for a in np.linspace(0, 6.28, 6)[:-1]]
    q.rectangle((0, 440, 256, 512), fill='#d14a72'); put('cloth3', weave(im, 4))
    # kolam (white rice-flour floor drawing on earth), door leaves, shrine panel, signs
    im, q = cell('kolam', 0, 1024, 384, 384, '#8c7358'); c = 192
    for r0, n, a in ((150, 16, 26), (100, 8, 34), (56, 8, 18)): p = [(c + (r0 + a * math.cos(n * t)) * math.cos(t), c + (r0 + a * math.cos(n * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 400)]; q.line(p, fill='#efe9da', width=5)
    for k in range(8): t = k * math.pi / 4; x, y = c + 78 * math.cos(t), c + 78 * math.sin(t); q.ellipse((x - 5, y - 5, x + 5, y + 5), fill='#efe9da'); q.ellipse((c + 126 * math.cos(t) - 9, c + 126 * math.sin(t) - 9, c + 126 * math.cos(t) + 9, c + 126 * math.sin(t) + 9), fill=['#c2356b', '#d99b21'][k % 2])
    put('kolam', im, .3, 40, '#8c7358')
    for i, (c1, c2) in enumerate((('#2f6b4c', '#24553c'), ('#2c5f8e', '#214a70'), ('#7a4a2a', '#5c361e'))):
        im, q = cell(f'door{i}', 384 + i * 192, 1024, 192, 384, c1)
        for (x0, y0, x1, y1) in ((18, 18, 86, 150), (106, 18, 174, 150), (18, 172, 86, 366), (106, 172, 174, 366)): q.rectangle((x0, y0, x1, y1), fill=c2); q.line((x0, y1, x0, y0, x1, y0), fill='#12140f', width=4); q.line((x0, y1, x1, y1, x1, y0), fill='#b9b7a0', width=2)
        q.rectangle((90, 180, 102, 214), fill='#c5b27a'); put(f'door{i}', im, .42, 50 + i, '#8d7a62')
    im, q = cell('shrine', 960, 1024, 256, 384, '#d8861a')
    for r in range(130, 20, -12): q.ellipse((128 - r, 150 - r, 128 + r, 150 + r), fill=['#f1c232', '#d5611a'][(r // 12) % 2])
    q.polygon([(128, 60), (150, 250), (106, 250)], fill='#c9c9c4'); q.rectangle((122, 250, 134, 350), fill='#6b4a22'); q.ellipse((112, 226, 144, 258), fill='#b3231d')   # vel (spear), a common Tamil shrine emblem
    [q.rectangle((x, 356, x + 16, 384), fill=['#b3231d', '#efe6d0'][(x // 16) % 2]) for x in range(0, 256, 16)]; put('shrine', im, .3, 60)
    im, q = cell('danger', 1216, 1024, 192, 192, '#d8241c'); q.rectangle((6, 6, 185, 185), outline='#f4efe0', width=5); q.ellipse((62, 30, 130, 92), fill='#f4efe0'); q.rectangle((78, 84, 114, 104), fill='#f4efe0'); [q.ellipse((x, 52, x + 16, 70), fill='#d8241c') for x in (76, 100)]; q.line((46, 112, 146, 88), fill='#f4efe0', width=7); q.line((46, 88, 146, 112), fill='#f4efe0', width=7); txt(q, (96, 134), '11000 V', 'en', 32, '#f4efe0', 900); txt(q, (96, 166), 'அபாயம்', 'ta', 24, '#f4efe0'); put('danger', im, .4, 61)
    im, q = cell('plate', 1408, 1024, 128, 64, '#b9b7ae'); [q.rectangle((8, y, 90 + (y * 7) % 30, y + 4), fill='#3a3a38') for y in range(8, 60, 10)]; put('plate', im)
    im, q = cell('house_no', 1408, 1088, 128, 64, '#1f5f9e'); txt(q, (64, 30), '4/112', 'en', 34, '#f4efe0'); put('house_no', im, .3, 62)
    im, q = cell('calendar', 1536, 1024, 128, 192, '#efe6d0'); q.rectangle((0, 0, 128, 100), fill='#c2356b'); q.ellipse((34, 16, 94, 84), fill='#f1c232'); txt(q, (64, 146), '25', 'en', 60, '#a11331', 900); put('calendar', im)
    im, q = cell('mill', 1664, 1024, 384, 192, '#efe9da'); q.rectangle((0, 0, 384, 50), fill='#14603a'); txt(q, (192, 24), 'BORE WELL No. 7', 'en', 32, '#f4efe0'); txt(q, (192, 116), 'நீர் உயிர்', 'ta', 66, '#1d4fa0'); put('mill', im, .5, 63)
    im, q = cell('tank_ta', 1216, 1216, 512, 192, '#d9d4c6'); txt(q, (256, 64), 'குடிநீர் தொட்டி', 'ta', 62, '#1d4fa0'); txt(q, (256, 144), 'DRINKING WATER 60000 L', 'en', 34, '#a11331', 900); put('tank_ta', im, .4, 64, '#d9d4c6')
    im, q = cell('stripe', 1728, 1216, 320, 192, '#d9d4c6'); [q.rectangle((x, 0, x + 20, 192), fill='#a5281f') for x in range(0, 320, 40)]; put('stripe', im, .3, 65)
    # border frieze (AP muggu band) tiles along x
    im, q = cell('frieze', 0, 1440, 1024, 96, '#7a1f1a')
    for x in range(0, 1024, 64): q.polygon([(x + 32, 12), (x + 56, 48), (x + 32, 84), (x + 8, 48)], outline='#f2ead6', width=5); q.ellipse((x + 24, 40, x + 40, 56), fill='#f1c232'); q.ellipse((x - 6, 42, x + 6, 54), fill='#f2ead6')
    q.line((0, 5, 1024, 5), fill='#f2ead6', width=4); q.line((0, 91, 1024, 91), fill='#f2ead6', width=4); put('frieze', im, .3, 66, '#a06a4a')
    # swatches 64 px, 32 columns
    for i, (k, c) in enumerate(SW.items()):
        x, y = (i % 16) * 128, 1600 + (i // 16) * 128; im = Image.new('RGB', (128, 128), calm(c)); a = np.asarray(im, np.float32) * (.82 + .36 * noise(128, 128, 5, 100 + i))[..., None]; A.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y)); REG['sw_' + k] = (x, y, 128, 128)
    a = np.asarray(A, np.float32); m = a @ np.array([.3, .55, .15], np.float32); a[:1600] = (a[:1600] * .86 + m[:1600, :, None] * .14) * .95; A = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); A.save(f'{DIR}/atlas.png')
    # ---- grime RGBA 1024x1024: row0 splash (y 0-255, mud at bottom), row1 streak (256-511, dark from top), row2 single streaks 4x256 (512-767), row3 soot, damp, crack, bird
    W = 1024; G = np.zeros((GH, W, 4), np.float32); yy = np.linspace(1, 0, 256)[:, None]  # 1 top .. 0 bottom
    n = noise(W, 256, 24, 7); m = noise(W, 256, 6, 8); top = .30 + .42 * m; a = np.clip((top - yy) / .28, 0, 1) ** 1.1 * (.55 + .7 * n); G[0:256, :, :3] = (112, 84, 58); G[0:256, :, 3] = np.clip(a, 0, .6)
    rs = np.random.RandomState(5); col = np.zeros(W); ln = np.ones(W) * .1
    for k in range(210): x = rs.randint(W); w = rs.randint(2, 14); s = rs.rand() ** 1.5; L = .15 + .85 * rs.rand() ** 1.6; ix = (np.arange(x - 3 * w, x + 3 * w)) % W; g = np.exp(-((np.arange(-3 * w, 3 * w)) / w) ** 2 * 1.5) * min(1, s * 1.5 + .1); col[ix] = np.maximum(col[ix], g); ln[ix] = np.maximum(ln[ix], g * L)
    dn = 1 - yy; a = np.clip(1 - dn / np.maximum(ln[None], .05), 0, 1) ** .8 * col[None] * (.5 + .8 * n); a = np.maximum(a, np.clip(1 - dn / (.1 + .12 * m), 0, 1) * .8); G[256:512, :, :3] = (38, 34, 29); G[256:512, :, 3] = np.clip(a * 1.15, 0, .88)
    xx = np.linspace(-1, 1, 256)[None]
    for i in range(4):
        n2 = noise(256, 256, 9, 30 + i); c2 = noise(256, 4, 14, 40 + i)[:1]; a = np.clip(1 - dn / (.25 + .8 * c2 ** 1.3), 0, 1) * np.clip((1 - np.abs(xx)) * 5, 0, 1) * np.clip((c2 - .36) * 3.2, 0, 1) * (.5 + .6 * n2); G[512:768, i * 256:(i + 1) * 256, :3] = [(42, 37, 31), (96, 52, 28), (52, 47, 40), (120, 62, 30)][i]; G[512:768, i * 256:(i + 1) * 256, 3] = np.clip(a * 1.3, 0, .85)
    Y, X = np.mgrid[-1:1:256j, -1:1:256j]; r = np.hypot(X, Y)
    soft = np.clip((1 - r) * 1.4 + (noise(256, 256, 7, 50) - .5) * 1.5, 0, 1) * np.clip((1 - r) * 5, 0, 1); G[768:1024, 0:256] = np.dstack([np.full((256, 256, 3), (22, 19, 17)), soft * .8])
    damp = np.clip((1 - r) * 1.3 + (noise(256, 256, 6, 51) - .52) * 3, 0, 1) * np.clip((1 - r) * 6, 0, 1); G[768:1024, 256:512] = np.dstack([np.full((256, 256, 3), (82, 78, 62)), damp * .55])
    peel = np.clip((noise(256, 256, 7, 52) - .53) * 22, 0, 1) * np.clip((1 - r) * 4, 0, 1); br = noise(256, 256, 30, 53); G[768:1024, 512:768] = np.dstack([np.stack([150 + 40 * br, 138 + 38 * br, 118 + 36 * br], -1), peel * .92])
    cr = Image.new('L', (256, 256), 0); q = ImageDraw.Draw(cr)
    for k in range(3):
        x, y = 30 + 80 * k, 10; p = [(x, y)]
        while y < 246: x += rnd.randint(-16, 18); y += rnd.randint(8, 22); p.append((x, y)); 
        q.line(p, fill=200, width=2); j = p[len(p) // 2]; q.line([j, (j[0] + 30, j[1] + 18), (j[0] + 52, j[1] + 50)], fill=170, width=2)
    G[768:1024, 768:, :3] = (45, 40, 34); G[768:1024, 768:, 3] = np.asarray(cr.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255
    kx, ky, kw, kh = REG['kolam']; ka = np.asarray(A.crop((kx, ky, kx + kw, ky + kh)).resize((256, 256), Image.LANCZOS), np.float32); bgc = np.array([0x8c, 0x73, 0x58], np.float32); dist = np.abs(ka - bgc).sum(-1); G[1024:, 0:256] = np.dstack([ka, np.clip((dist - 85) / 90, 0, .92) * (.45 + .75 * noise(256, 256, 9, 70))])
    dust = np.clip((1 - r) * 1.5 + (noise(256, 256, 6, 71) - .5) * 1.3, 0, 1) * np.clip((1 - r) * 4, 0, 1); G[1024:, 256:512] = np.dstack([np.full((256, 256, 3), (150, 122, 92)), dust * .6]); moss = np.clip((noise(256, 256, 12, 72) - .45) * 5, 0, 1) * np.clip((1 - r) * 3, 0, 1); G[1024:, 512:768] = np.dstack([np.full((256, 256, 3), (44, 48, 34)), moss * .6])
    G[..., 3] *= 255; Image.fromarray(np.clip(G, 0, 255).astype(np.uint8), 'RGBA').save(f'{DIR}/grime.png')
    json.dump(REG, open(jp, 'w')); return REG
GR = dict(kolam=(0, 1024, 256, 256), dust=(256, 1024, 256, 256), moss=(512, 1024, 256, 256), splash=(0, 0, 1024, 256), streak=(0, 256, 1024, 256), s0=(0, 512, 256, 256), s1=(256, 512, 256, 256), s2=(512, 512, 256, 256), s3=(768, 512, 256, 256), soot=(0, 768, 256, 256), damp=(256, 768, 256, 256), peel=(512, 768, 256, 256), crack=(768, 768, 256, 256))
if __name__ == '__main__': build(); print('atlas ok', len(REG))
